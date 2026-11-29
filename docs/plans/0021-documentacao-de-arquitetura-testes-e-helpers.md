---
id: "0021"
title: "Documentação de arquitetura: testes unitários, helpers de URL e sys.path do behave"
depends_on: ["0019"]
covers: []
---

# [0021] Documentação de arquitetura: testes unitários, helpers de URL e sys.path do behave

## Contexto

Atende as recomendações 7, 8 e 9 da validação de 2026-11-29, que apontam drift documental no `docs/ARCHITECTURE.md`. A linha "Testes unitários" omite `test_app.py` e `test_recursos_locais.py`. A regra "URLs omitem `pagina` quando 1" fica centralizada em helpers de template não documentados. `features/environment.py` manipula o `sys.path` sem que isso esteja registrado. Só documentação muda. Depende do 0019 porque ambos editam `docs/ARCHITECTURE.md`.

## Cenários BDD

Nenhum. O plano muda só documentação, e as suítes existentes precisam continuar passando.

## Arquivos a criar ou alterar

| Arquivo | Ação | Motivo |
|---|---|---|
| `docs/ARCHITECTURE.md` | alterar | Seções "Paginação" e "Componentes" |

## Passos de implementação

1. Seção "Paginação": substituir o item "URLs geradas omitem `pagina` quando vale 1; links de filtro nunca levam `pagina`." por:
   "URLs geradas omitem `pagina` quando vale 1; links de filtro nunca levam `pagina`. A regra é centralizada em `todo.web`: `_parametros_inicio(filtro, pagina)` monta os parâmetros, e os globais de template `url_inicio(filtro, pagina=1)` e `url_edicao(tarefa_id, filtro, pagina=1)` (registrados com `@bp.app_template_global()`) são usados pelos templates e por `redirecionar_para_inicio`. Templates e rotas não montam `pagina` manualmente."
   Antes, conferir em `src/todo/web.py` e `src/todo/templates/*.html` que é assim mesmo.
2. Tabela "Componentes", linha "Rotas web": acrescentar ao texto "helpers de URL `url_inicio`/`url_edicao` (globais de template)".
3. Tabela "Componentes", linha "Testes unitários": substituir a responsabilidade por "pytest: `test_service.py` (regras e formatação), `test_repositorio.py` (SQL, conexões, contagens e número de consultas), `test_seguranca.py` (CSRF, cabeçalhos, limite de corpo, cookie), `test_app.py` (configuração da factory: `SECRET_KEY`, debug, caminho padrão do banco, `HOJE`), `test_recursos_locais.py` (HTML/CSS só com recursos locais, licença das fontes), `test_performance.py` (RNF-007/008); fixtures em `conftest.py`". Antes, confirmar os nomes com `ls tests/`.
4. Tabela "Componentes", linha "Apoio aos steps": acrescentar "`features/environment.py` insere `features/steps/` no início do `sys.path` para importar `apoio` (o behave não adiciona esse diretório antes de carregar o `environment.py`); por isso os imports seguintes levam `# noqa: E402`. `apoio.py` não define steps".
5. Não alterar o texto de nenhuma ADR.
6. Rodar a Definição de pronto.

## ADRs aplicáveis

- ADR-0004 e ADR-0007: a organização de `features/steps/apoio.py` e do `environment.py` fica documentada sem mudar.
- ADR-0009: a regra de omitir `pagina` quando vale 1 fica documentada no código e na arquitetura.

## Definição de pronto

- [ ] Suíte BDD completa passando (`uv run behave`)
- [ ] `uv run pytest` passando
- [ ] `uv run ruff check . && uv run ruff format --check .` sem erros
- [ ] `docs/ARCHITECTURE.md` cita os seis arquivos de `tests/`, os helpers `url_inicio`/`url_edicao` e a manipulação de `sys.path`
- [ ] Nenhuma ADR alterada
