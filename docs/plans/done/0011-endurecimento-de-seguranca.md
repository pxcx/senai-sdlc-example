---
id: "0011"
title: "Endurecimento de segurança: versões, limite de corpo e cabeçalhos"
depends_on: ["0009"]
covers: []
---

# [0011] Endurecimento de segurança: versões, limite de corpo e cabeçalhos

## Contexto

Implementa os RNFs de segurança vindos das recomendações 9 a 11 da validação de 2026-11-28:
- RNF-011: teto de versão em todas as dependências e `uv audit --locked` sem achados.
- RNF-012: corpo de requisição limitado a 16 KiB, com resposta 413 e página em pt-BR.
- RNF-013: cabeçalhos CSP, `X-Frame-Options`, `nosniff` e `Referrer-Policy` em toda resposta (ADR-0008).

Nenhum CA de US é afetado e a verificação é feita com pytest. Por isso `covers` fica vazio.

## Cenários BDD

Nenhum cenário novo. Os RNFs deste plano são verificados por testes pytest em `tests/test_seguranca.py`, conforme as colunas "Verificação" do PRD. A suíte BDD existente precisa continuar passando.

## Arquivos a criar ou alterar

| Arquivo | Ação | Motivo |
|---|---|---|
| `pyproject.toml` | alterar | Tetos de versão (RNF-011) |
| `uv.lock` | alterar | Regerado por `uv sync` |
| `src/todo/__init__.py` | alterar | `MAX_CONTENT_LENGTH` e `after_request` com cabeçalhos |
| `src/todo/web.py` | alterar | `app_errorhandler(413)` |
| `src/todo/templates/413.html` | criar | Página "Requisição muito grande." |
| `tests/test_seguranca.py` | alterar | Testes de 413 e de cabeçalhos |

## Passos de implementação

1. Em `pyproject.toml`, adicionar os tetos sem alterar os pisos:
   ```toml
   dependencies = ["flask>=3.0,<4", "flask-wtf>=1.2,<2"]

   [dependency-groups]
   dev = ["behave>=1.2.6,<2", "pytest>=8,<10", "beautifulsoup4>=4.12,<5", "ruff>=0.6,<0.18"]
   ```
   As versões travadas hoje (flask 3.1.3, flask-wtf 1.3.0, behave 1.3.3, pytest 9.2.0, beautifulsoup4 4.15.0, ruff 0.17.6) satisfazem esses limites. No `ruff` o teto é de versão minor.
2. Rodar `uv sync` para atualizar o `uv.lock` com os novos especificadores. As versões não devem mudar. Se mudarem, registre isso no PR.
3. Rodar `uv audit --locked`.
   - Se houver achados, subir o piso da dependência afetada no `pyproject.toml` para a versão corrigida, sem passar do teto, rodar `uv sync` e repetir a auditoria.
   - Se o comando falhar por falta de rede (base OSV), não considere o item aprovado. Registre no PR que a auditoria "não foi executada" e por quê.
4. Em `src/todo/__init__.py`:
   - Adicionar `MAX_CONTENT_LENGTH=16 * 1024` ao `app.config.from_mapping(...)`, antes do `app.config.update(config)`.
   - Definir em nível de módulo:
     ```python
     CABECALHOS_SEGURANCA = {
         "Content-Security-Policy": (
             "default-src 'self'; frame-ancestors 'none'; form-action 'self'; base-uri 'none'"
         ),
         "X-Frame-Options": "DENY",
         "X-Content-Type-Options": "nosniff",
         "Referrer-Policy": "same-origin",
     }


     def _aplicar_cabecalhos_seguranca(resposta):
         resposta.headers.update(CABECALHOS_SEGURANCA)
         return resposta
     ```
   - Em `create_app`, depois de `app.register_blueprint(web.bp)`, registrar `app.after_request(_aplicar_cabecalhos_seguranca)`.
5. Criar `src/todo/templates/413.html` no mesmo formato de `404.html`:
   ```html
   {% extends "base.html" %}
   {% block titulo %}Requisição muito grande{% endblock %}
   {% block conteudo %}
   <h1>Requisição muito grande.</h1>
   <a href="{{ url_for('web.index') }}">Voltar para a lista</a>
   {% endblock %}
   ```
   Não usar `style=` nem `<style>`, porque a CSP bloqueia estilos inline.
6. Em `src/todo/web.py`, ao lado do handler de 404:
   ```python
   @bp.app_errorhandler(413)
   def requisicao_muito_grande(_erro):
       return render_template("413.html"), 413
   ```
   O `RequestEntityTooLarge` pode ser lançado quando o Flask-WTF lê `request.form` no `before_request`, antes da rota. Como o handler é registrado no nível da app, ele trata esse caso também.
7. Em `tests/test_seguranca.py`, adicionar:
   - `test_corpo_grande_retorna_413(client, app, csrf_token)`: faz POST em `/tarefas` com `{"titulo": "a" * 20_000, "csrf_token": csrf_token}`. Verifica status 413, `"Requisição muito grande." in resposta.get_data(as_text=True)` e `_titulos(app) == []`.
   - `test_corpo_grande_sem_token_retorna_413(client, app)`: o mesmo POST sem `csrf_token`. Espera 413, não 400, e nenhuma tarefa criada.
   - `test_corpo_no_limite_e_aceito(client, app, csrf_token)`: POST com título de 200 caracteres. Espera 303, o que mostra que o limite não afeta o uso normal.
   - `test_cabecalhos_de_seguranca` parametrizado pelo tipo de resposta. Use uma função auxiliar que recebe `client` e `csrf_token` e devolve a resposta de cada caso:
     - 200: `GET /`
     - 303: POST `/tarefas` com título válido e token
     - 400: POST `/tarefas` sem token
     - 404: `GET /tarefas/999/editar`
     - 413: POST `/tarefas` com corpo de 20 000 caracteres

     Verificar o status esperado e que `resposta.headers[nome] == valor` para cada item de `CABECALHOS_SEGURANCA`. Importe `from todo import CABECALHOS_SEGURANCA`.
8. Conferir que nenhum template tem `style=`, `<style>` ou `<script>`.
9. Rodar a Definição de pronto.

## ADRs aplicáveis

- ADR-0008: cabeçalhos aplicados por `after_request` próprio, sem Flask-Talisman e sem dependência nova.
- ADR-0006: o CSRF continua habilitado; os testes não o desligam.
- ADR-0001: dependências só via `uv` (`uv sync`); `uv.lock` versionado.
- ADR-0002: sem JavaScript; página de erro renderizada no servidor.

## Definição de pronto

- [ ] Suite BDD completa passando (`uv run behave`)
- [ ] `uv run pytest` passando, incluindo os testes novos de 413 e de cabeçalhos
- [ ] `uv run ruff check . && uv run ruff format --check .` sem erros
- [ ] `uv audit --locked` sem achados (ou registrado como "não executado" no PR, se não houver rede; nesse caso o item fica em aberto)
- [ ] Toda dependência do `pyproject.toml` com limite superior de versão (minor no `ruff`)
- [ ] Nenhuma violação das ADRs listadas
