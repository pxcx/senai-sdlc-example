---
id: "0020"
title: "Cookie de sessão com SameSite=Lax e TODO_SECRET_KEY documentada no README"
depends_on: []
covers: []
---

# [0020] Cookie de sessão com SameSite=Lax e TODO_SECRET_KEY documentada no README

## Contexto

Atende as recomendações 10 e 11 da validação de 2026-11-29. O cookie de sessão, que guarda o token CSRF, sai sem o atributo `SameSite`. `SameSite=Lax` reforça o RNF-003 como defesa em profundidade (CWE-1275). Além disso, sem `TODO_SECRET_KEY` a chave muda a cada reinício e formulários abertos antes dele falham com 400 (RNF-005, ADR-0006). O README não explica isso. O comportamento observável dos CAs não muda e `covers` fica vazio.

## Cenários BDD

Nenhum cenário novo. A verificação é feita por pytest em `tests/test_seguranca.py`. A suíte BDD existente precisa continuar passando.

## Arquivos a criar ou alterar

| Arquivo | Ação | Motivo |
|---|---|---|
| `src/todo/__init__.py` | alterar | `SESSION_COOKIE_SAMESITE="Lax"` na configuração padrão |
| `tests/test_seguranca.py` | alterar | Teste do atributo `SameSite=Lax` no `Set-Cookie` |
| `README.md` | alterar | Seção "Configuração" com `TODO_DB_PATH` e `TODO_SECRET_KEY` |
| `docs/ARCHITECTURE.md` | alterar | Registrar o atributo do cookie em "Cabeçalhos de segurança e limites" |

## Passos de implementação

1. Em `src/todo/__init__.py`, em `app.config.from_mapping(...)`, acrescentar `SESSION_COOKIE_SAMESITE="Lax",` depois de `SECRET_KEY=...`. Ele fica antes de `app.config.update(config)` para que os testes ainda possam sobrescrevê-lo.
2. Em `tests/test_seguranca.py`, adicionar:
   ```python
   def test_cookie_de_sessao_samesite_lax(client):
       resposta = client.get("/")
       cookies = resposta.headers.getlist("Set-Cookie")
       sessao = [c for c in cookies if c.startswith("session=")]
       assert sessao, cookies
       assert "SameSite=Lax" in sessao[0], sessao[0]
   ```
   O Flask-WTF grava o token CSRF na sessão ao renderizar `csrf_token()`, então o `GET /` emite o cookie.
3. Em `README.md`, depois de "Como executar", adicionar a seção `## Configuração` com uma tabela das variáveis `TODO_DB_PATH` (padrão `instance/todo.db`) e `TODO_SECRET_KEY`. Incluir um aviso: sem `TODO_SECRET_KEY` a chave é gerada a cada inicialização, e formulários abertos antes de um reinício passam a ser recusados com status 400. Basta recarregar a página. Para uma chave estável, mostrar:
   ```bash
   export TODO_SECRET_KEY="$(uv run python -c 'import secrets; print(secrets.token_hex(32))')"
   uv run flask --app todo run
   ```
   Avisar também que a chave não deve ser versionada.
4. Em `docs/ARCHITECTURE.md`, seção "Cabeçalhos de segurança e limites", acrescentar o item: "Cookie de sessão (token CSRF) com `SESSION_COOKIE_SAMESITE = "Lax"` (defesa em profundidade, RNF-003); `HttpOnly` é o padrão do Flask." Na tabela "Configuração", completar a linha de `TODO_SECRET_KEY` com: "sem ela, tokens de páginas abertas antes de um reinício falham com 400 (ver README)".
5. Rodar a Definição de pronto.

## ADRs aplicáveis

- ADR-0006: o CSRF continua habilitado e a `SECRET_KEY` continua vindo de `TODO_SECRET_KEY` ou sendo gerada. Nada fica fixo no código.
- ADR-0008: nenhuma dependência nova. A configuração é feita na factory.

## Definição de pronto

- [ ] `uv run pytest` passando, incluindo `test_cookie_de_sessao_samesite_lax`
- [ ] Suíte BDD completa passando (`uv run behave`)
- [ ] `uv run ruff check . && uv run ruff format --check .` sem erros
- [ ] O README explica `TODO_SECRET_KEY` e o efeito do 400 após reinício
- [ ] Nenhuma violação das ADRs listadas
