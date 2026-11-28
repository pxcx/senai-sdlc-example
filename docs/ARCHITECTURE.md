# Arquitetura — Todo List Web

> Fonte da verdade sobre **como** a aplicação é construída. Mantido pelo `/projetar`.
> ADRs nunca são apagadas: quando mudam, a antiga recebe `Status: Substituída por ADR-XXXX`.

## Visão geral

Aplicação web monolítica e pequena em Python, com **renderização no servidor** (Flask + Jinja2) e sem JavaScript. O navegador interage apenas por links (`GET`) e formulários HTML (`POST`); toda escrita bem-sucedida responde com **303 See Other** para a página principal, preservando o filtro (padrão POST-redirect-GET).

A aplicação é criada por uma *application factory* (`create_app(config=None)`), o que permite que testes injetem um banco temporário e configuração própria. A persistência é um arquivo **SQLite** acessado com o módulo `sqlite3` da biblioteca padrão por meio de um **repositório** fino (funções/classe com SQL parametrizado). Rotas não contêm SQL: chamam um **serviço** que valida as entradas e delega ao repositório.

```mermaid
flowchart LR
    B[Navegador] -- GET / POST form --> R[Rotas Flask<br/>todo.web]
    R --> S[Serviço / validação<br/>todo.service]
    S --> Repo[Repositório SQL<br/>todo.repository]
    Repo --> DB[(SQLite<br/>TODO_DB_PATH)]
    R --> T[Templates Jinja2<br/>autoescape]
```

Fluxo típico: `POST /tarefas` → valida (trim, 1–200 caracteres) → insere → `303 /?filtro=<atual>`. Em erro de validação, a rota renderiza a página com status 400 e a mensagem, preservando o texto digitado.

### Rotas

| Método e caminho | Ação | US |
|---|---|---|
| `GET /?filtro=todas\|pendentes\|concluidas` | Lista, contador, filtros, formulário de criação | US-002, US-006, US-007 |
| `POST /tarefas` | Cria tarefa | US-001 |
| `POST /tarefas/<int:id>/alternar` | Conclui/reabre | US-003 |
| `GET /tarefas/<int:id>/editar` | Formulário de edição | US-004 |
| `POST /tarefas/<int:id>/editar` | Salva novo título | US-004 |
| `POST /tarefas/<int:id>/excluir` | Exclui | US-005 |
| `POST /tarefas/limpar-concluidas` | Remove concluídas | US-008 |

Os formulários enviam o filtro atual em um campo oculto `filtro` para o redirecionamento. IDs não inteiros não casam com `<int:id>` e resultam em 404.

### Modelo de dados

```sql
CREATE TABLE IF NOT EXISTS tarefas (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    titulo     TEXT    NOT NULL CHECK (length(titulo) BETWEEN 1 AND 200),
    concluida  INTEGER NOT NULL DEFAULT 0 CHECK (concluida IN (0, 1)),
    criada_em  TEXT    NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%f', 'now'))
);
```

Ordenação da listagem: `ORDER BY id ASC` (equivale à ordem de criação). O esquema é aplicado na inicialização da app (`CREATE TABLE IF NOT EXISTS`); o diretório do arquivo é criado se não existir.

### Configuração

| Variável | Padrão | Uso |
|---|---|---|
| `TODO_DB_PATH` | `instance/todo.db` | Caminho do arquivo SQLite |
| `TODO_SECRET_KEY` | gerada com `secrets.token_hex(32)` na inicialização | Chave de sessão/CSRF |

## Stack

| Camada | Tecnologia | ADR |
|---|---|---|
| Linguagem / gerenciador | Python 3.12 + uv (`pyproject.toml`, `uv.lock`) | ADR-0001 |
| Web / templates | Flask 3.x + Jinja2 (SSR, sem JS) | ADR-0002 |
| Persistência | SQLite via `sqlite3` (stdlib) | ADR-0003 |
| Testes BDD | behave + Flask test client + BeautifulSoup4 | ADR-0004 |
| Testes unitários / lint | pytest + ruff | ADR-0005 |
| Segurança de formulários | Flask-WTF (`CSRFProtect`) | ADR-0006 |

## Componentes

| Componente | Responsabilidade | Local no código |
|---|---|---|
| Application factory | `create_app(config=None)`: carrega config/env, registra CSRF, rotas, teardown e esquema | `src/todo/__init__.py` |
| Rotas web | Handlers HTTP, leitura de formulário/query, redirect 303, 400/404 | `src/todo/web.py` |
| Serviço | Validação de título (trim, obrigatório, máx. 200), normalização do filtro, regras de negócio | `src/todo/service.py` |
| Repositório | Conexão por requisição (`flask.g`), SQL parametrizado, fechamento em `teardown_appcontext` | `src/todo/repository.py` |
| Esquema | DDL da tabela `tarefas` | `src/todo/schema.sql` |
| Templates | `base.html`, `index.html`, `editar.html`, `404.html` (pt-BR, autoescape) | `src/todo/templates/` |
| Estilos | CSS estático mínimo (opcional) | `src/todo/static/` |
| Features BDD | Cenários Gherkin | `features/` |
| Steps BDD | Glue behave + `environment.py` (app com banco temporário por cenário) | `features/steps/`, `features/environment.py` |
| Testes unitários | pytest (serviço, repositório, CSRF, performance) | `tests/` |

## Comandos

> Únicos comandos que os agentes usam. Devem funcionar a partir da raiz do repositório.

| Ação | Comando |
|---|---|
| Instalar dependências | `uv sync` |
| Build | `n/a` |
| Testes unitários | `uv run pytest` |
| Suite BDD completa | `uv run behave` |
| Suite BDD por tag | `uv run behave --tags={tag}` |
| Lint / análise estática | `uv run ruff check . && uv run ruff format --check .` |
| Executar a aplicação | `uv run flask --app todo run` |

Arquivos `.feature` ficam em: `features/` · Steps (glue) ficam em: `features/steps/`

## ADRs

### ADR-0001: Python 3.12 gerenciado por uv

- **Status:** Aceita
- **Data:** 2026-11-28
- **Contexto:** Projeto greenfield. O Python do sistema é 3.9.6, fora de suporte. O `uv` está disponível e gerencia interpretador, ambiente virtual e lock de dependências.
- **Decisão:** Usar Python 3.12 (`requires-python = ">=3.12,<3.13"`, `.python-version` = `3.12`) gerenciado por `uv`. Projeto descrito em `pyproject.toml` com *src layout* (`src/todo/`) e build backend (ex.: hatchling) para que `uv sync` instale o pacote `todo` em modo editável. Dependências de desenvolvimento no grupo `dev` (`[dependency-groups]`). `uv.lock` é versionado.
- **Consequências:** Ambiente reprodutível; todos os comandos são prefixados com `uv run`. Exige `uv` instalado. Não usar `pip`/`requirements.txt`.

### ADR-0002: Flask + Jinja2 com renderização no servidor, sem JavaScript

- **Status:** Aceita
- **Data:** 2026-11-28
- **Contexto:** App simples, de usuário único, com interface web em Python e testabilidade alta.
- **Decisão:** Flask 3.x com templates Jinja2. Interações apenas por links e formulários HTML, com POST-redirect-GET (303). *Application factory* `create_app`. Interface em pt-BR.
- **Consequências:** Cada ação recarrega a página (aceitável). O HTML é a interface observável dos testes. Proibido adicionar JavaScript sem nova ADR. Rotas não contêm SQL nem regras de validação (ficam em serviço/repositório). Debug desligado e bind em `127.0.0.1` por padrão (RNF-005).

### ADR-0003: SQLite via `sqlite3` da biblioteca padrão

- **Status:** Aceita
- **Data:** 2026-11-28
- **Contexto:** Dados devem sobreviver a reinícios, sem serviços externos e com poucas dependências.
- **Decisão:** Arquivo SQLite (`TODO_DB_PATH`, padrão `instance/todo.db`) acessado por `sqlite3` com `row_factory = sqlite3.Row`. Uma conexão por requisição guardada em `flask.g` e fechada em `teardown_appcontext`. Esquema aplicado na inicialização com `CREATE TABLE IF NOT EXISTS`. Sem ORM.
- **Consequências:** SQL sempre parametrizado com `?` (RNF-001) — nunca f-strings/format/concatenação. Conexões sempre fechadas, inclusive em erro (RNF-006); fora de requisição usar `contextlib.closing`. Migrações futuras serão manuais. `instance/` entra no `.gitignore`.

### ADR-0004: BDD com behave, Flask test client e BeautifulSoup

- **Status:** Aceita
- **Data:** 2026-11-28
- **Contexto:** É preciso exercitar os CAs pela interface. Sem JavaScript, o HTML retornado é a interface completa; navegador real traria lentidão e instabilidade.
- **Decisão:** behave como framework BDD. Steps usam `app.test_client()` e analisam o HTML com BeautifulSoup4. Em `features/environment.py`, `before_scenario` cria a app com `TODO_DB_PATH` em diretório temporário exclusivo do cenário e `after_scenario` remove-o. O CSRF permanece **habilitado** nos cenários: os steps extraem o token `csrf_token` do formulário renderizado antes de cada POST. Os cenários verificam status, cabeçalho `Location` do redirect (ou seguem o redirect) e conteúdo do HTML via seletores estáveis (classes/ids definidos nos templates, ex.: `.tarefa`, `.concluida`, `.contador`, `.erro`, `.filtro.ativo`). Gherkin com palavras-chave em inglês e passos em pt-BR; tags `@US-XXX` na Feature e `@US-XXX.CA-YY` no Scenario.
- **Consequências:** Suíte rápida e determinística, sem instalar navegadores. CSS e comportamento visual não são testados. Templates devem manter os seletores usados pelos steps.

### ADR-0005: pytest para testes unitários e ruff para lint/format

- **Status:** Aceita
- **Data:** 2026-11-28
- **Contexto:** Validadores precisam de sinal além do BDD (unidade, recursos, performance, estilo).
- **Decisão:** pytest em `tests/` (fixture com app e banco temporário via `tmp_path`); testes de performance (RNF-007/008) medem mediana de 5 execuções com o test client. ruff configurado no `pyproject.toml` (`target-version = "py312"`, `line-length = 100`, regras ao menos `E`, `F`, `I`, `B`, `UP`, `S`) para lint e formatação.
- **Consequências:** Código deve passar em `ruff check` e `ruff format --check`. Sem checagem de tipos estática nesta entrega (mypy pode entrar por nova ADR).

### ADR-0006: Proteção CSRF com Flask-WTF

- **Status:** Aceita
- **Data:** 2026-11-28
- **Contexto:** Mesmo rodando em localhost, páginas de terceiros abertas no navegador podem forjar POSTs para `127.0.0.1:5000` e alterar/excluir dados.
- **Decisão:** Habilitar `flask_wtf.csrf.CSRFProtect` globalmente; todo formulário inclui `<input type="hidden" name="csrf_token" value="{{ csrf_token() }}">`. `SECRET_KEY` vem de `TODO_SECRET_KEY` ou é gerada com `secrets.token_hex(32)` na inicialização.
- **Consequências:** POST sem token válido → 400 sem alteração de dados (RNF-003). Com chave gerada aleatoriamente, tokens de páginas abertas antes de um reinício deixam de valer (aceitável). Testes não desabilitam CSRF, exceto se explicitamente documentado no teste.
