---
id: "0001"
title: "Bootstrap do projeto (stack, BDD, testes e lint)"
depends_on: []
covers: []
---

# [0001] Bootstrap do projeto (stack, BDD, testes e lint)

## Contexto

Projeto greenfield: ainda não existe código nem runner BDD. Este plano monta a stack das ADRs 0001–0006 (Python 3.12 + uv, Flask, SQLite, behave, pytest, ruff, Flask-WTF) e faz todos os comandos de `## Comandos` funcionarem. Entrega também um cenário `@smoke` (GET / → 200) e a infraestrutura de testes que os planos seguintes vão usar.

## Cenários BDD

> O `test-implementer` transcreve estes cenários para `.feature`. Texto dos passos em pt-BR, palavras-chave em inglês.

```gherkin
@smoke
Feature: Verificação técnica da aplicação

  @smoke
  Scenario: Página principal responde
    When eu acesso a página principal
    Then a resposta tem status 200
```

## Arquivos a criar ou alterar

| Arquivo | Ação | Motivo |
|---|---|---|
| `pyproject.toml` | criar | Projeto, dependências, grupo `dev`, hatchling, ruff, pytest |
| `.python-version` | criar | Fixar Python 3.12 (ADR-0001) |
| `.gitignore` | criar | Ignorar `.venv/`, `instance/` e caches |
| `uv.lock` | criar (gerado) | Gerado por `uv sync`; versionado |
| `src/todo/__init__.py` | criar | `create_app` (application factory) |
| `src/todo/repository.py` | criar | Conexão por requisição, `init_db`, teardown |
| `src/todo/schema.sql` | criar | DDL da tabela `tarefas` |
| `src/todo/service.py` | criar | Módulo de serviço (só a docstring por enquanto) |
| `src/todo/web.py` | criar | Blueprint `web` com `GET /` |
| `src/todo/templates/base.html` | criar | Layout base pt-BR |
| `src/todo/templates/index.html` | criar | Página principal mínima |
| `features/smoke.feature` | criar | Cenário `@smoke` |
| `features/environment.py` | criar | App com banco temporário por cenário |
| `features/steps/apoio.py` | criar | Funções de apoio aos steps (não define steps) |
| `features/steps/comum_steps.py` | criar | Steps genéricos de navegação e status |
| `tests/conftest.py` | criar | Fixtures `app` e `client` com `tmp_path` |
| `tests/test_app.py` | criar | Configuração (RNF-005) |
| `tests/test_repositorio.py` | criar | Esquema e fechamento de conexão (RNF-006) |

## Passos de implementação

1. Criar `.python-version` com o conteúdo `3.12`.
2. Criar `.gitignore` com as linhas `.venv/`, `instance/`, `__pycache__/`, `*.pyc`, `.pytest_cache/` e `.ruff_cache/`.
3. Criar `pyproject.toml` exatamente com:
   ```toml
   [project]
   name = "todo"
   version = "0.1.0"
   description = "Todo List web local, em pt-BR"
   requires-python = ">=3.12,<3.13"
   dependencies = ["flask>=3.0,<4", "flask-wtf>=1.2"]

   [dependency-groups]
   dev = ["behave>=1.2.6", "pytest>=8", "beautifulsoup4>=4.12", "ruff>=0.6"]

   [build-system]
   requires = ["hatchling"]
   build-backend = "hatchling.build"

   [tool.hatch.build.targets.wheel]
   packages = ["src/todo"]

   [tool.ruff]
   target-version = "py312"
   line-length = 100

   [tool.ruff.lint]
   select = ["E", "F", "I", "B", "UP", "S"]

   [tool.ruff.lint.per-file-ignores]
   "tests/**" = ["S101", "S105", "S106"]
   "features/**" = ["S101"]

   [tool.pytest.ini_options]
   testpaths = ["tests"]
   markers = ["performance: testes de tempo de resposta (RNF-007/RNF-008)"]
   ```
4. Criar `src/todo/schema.sql` com o DDL de "Modelo de dados" do ARCHITECTURE, sem alterações.
5. Criar `src/todo/repository.py` com estas funções:
   - `init_db(db_path: str) -> None`:
     - Faz `Path(db_path).parent.mkdir(parents=True, exist_ok=True)`.
     - Lê o DDL com `importlib.resources.files("todo").joinpath("schema.sql").read_text(encoding="utf-8")`.
     - Aplica com `with contextlib.closing(sqlite3.connect(db_path)) as conn: conn.executescript(ddl); conn.commit()`.
   - `get_db() -> sqlite3.Connection`: se `"db" not in g`, conecta em `current_app.config["TODO_DB_PATH"]`, define `row_factory = sqlite3.Row` e guarda em `g.db`. Retorna `g.db`.
   - `close_db(_exc: BaseException | None = None) -> None`: faz `conn = g.pop("db", None)` e chama `conn.close()` se ela não for `None`.
   - `init_app(app: Flask) -> None`: registra `app.teardown_appcontext(close_db)` e chama `init_db(app.config["TODO_DB_PATH"])`.
6. Criar `src/todo/service.py` só com a docstring `"""Regras de negócio e validação das tarefas."""`.
7. Criar `src/todo/web.py` com `bp = Blueprint("web", __name__)` e `@bp.get("/") def index(): return render_template("index.html")`.
8. Criar `src/todo/__init__.py`:
   - No nível do módulo: `csrf = CSRFProtect()` e `from . import repository, web`.
   - `create_app(config: Mapping[str, Any] | None = None) -> Flask` faz, nesta ordem:
     - `app = Flask(__name__)`.
     - `app.config.from_mapping(SECRET_KEY=os.environ.get("TODO_SECRET_KEY") or secrets.token_hex(32), TODO_DB_PATH=os.environ.get("TODO_DB_PATH", "instance/todo.db"))`.
     - `if config: app.config.update(config)`.
     - `csrf.init_app(app)`, `repository.init_app(app)`, `app.register_blueprint(web.bp)`.
     - `return app`.
   - Não definir `DEBUG` nem `host`: os padrões do Flask já atendem a RNF-005.
9. Criar `templates/base.html` com:
   - `<!doctype html>` e `<html lang="pt-BR">`.
   - `<meta charset="utf-8">`.
   - `<title>{% block titulo %}Tarefas{% endblock %}</title>`.
   - `<main>{% block conteudo %}{% endblock %}</main>`.
10. Criar `templates/index.html`: estende `base.html` e contém `<h1>Tarefas</h1>`.
11. Criar `features/environment.py`:
    - `before_scenario(context, scenario)`:
      - `context.dir_temp = Path(tempfile.mkdtemp(prefix="todo-bdd-"))`.
      - `context.db_path = str(context.dir_temp / "todo.db")`.
      - `context.app = create_app({"TODO_DB_PATH": context.db_path, "TESTING": True})`.
      - `context.cliente = context.app.test_client()`.
      - `context.url_atual = "/"`.
      - `context.resposta_acao = context.resposta = context.pagina = None`.
    - `after_scenario`: `shutil.rmtree(context.dir_temp, ignore_errors=True)`.
    - Não desabilitar o CSRF.
12. Criar `features/steps/apoio.py` (não define steps):
    - `REDIRECTS = {301, 302, 303, 307, 308}`.
    - `sopa(resposta)`: retorna `BeautifulSoup(resposta.get_data(as_text=True), "html.parser")`.
    - `registrar_resposta(context, resposta)`:
      - Guarda `context.resposta_acao = resposta`.
      - Se o status estiver em `REDIRECTS`, segue com `context.cliente.get(resposta.headers["Location"])`.
      - Guarda o resultado final em `context.resposta` e `context.pagina = sopa(...)`.
    - `caminho_redirect(resposta) -> str`: aplica `urlsplit` ao `Location` e retorna `path`, mais `"?" + query` se houver query.
    - `extrair_csrf_token(pagina) -> str`: retorna o `value` de `input[name="csrf_token"]`; falha com `assert` se o campo não existir.
    - `submeter_formulario(context, formulario, **campos)`:
      - Monta `dados = {i["name"]: i.get("value", "") for i in formulario.select("input[name]")}` e aplica `dados.update(campos)`.
      - Faz `context.cliente.post(formulario["action"], data=dados)` e passa o resultado a `registrar_resposta`.
13. Criar `features/steps/comum_steps.py`:
    - Importa `from behave import step, then` e `from apoio import ...`.
    - Cada função de step precisa de um nome único (senão o ruff acusa F811).
    - `@step("eu acesso a página principal")`: define `context.url_atual = "/"` e chama `registrar_resposta(context, context.cliente.get("/"))`.
    - `@then("a resposta tem status {status:d}")`: verifica `context.resposta_acao.status_code == status`.
14. Criar `features/smoke.feature` com o cenário acima.
15. Criar `tests/conftest.py`:
    - Fixture `app(tmp_path)`: retorna `create_app({"TODO_DB_PATH": str(tmp_path / "todo.db"), "TESTING": True})`.
    - Fixture `client(app)`: retorna `app.test_client()`.
16. Criar `tests/test_app.py`:
    - Com `TODO_SECRET_KEY` definida via `monkeypatch.setenv`, ela vira `SECRET_KEY`.
    - Sem a variável (`delenv(..., raising=False)`), duas apps diferentes recebem chaves diferentes, cada uma com 64 caracteres.
    - `app.debug is False`.
    - Com `monkeypatch.chdir(tmp_path)` e sem `TODO_DB_PATH`, `create_app()` usa `"instance/todo.db"` e cria o arquivo `tmp_path/"instance"/"todo.db"`.
17. Criar `tests/test_repositorio.py`:
    - A tabela `tarefas` aparece em `sqlite_master`. Consultar com `contextlib.closing(sqlite3.connect(...))`.
    - O diretório pai `tmp_path/"a"/"b"` é criado quando não existe.
    - Dentro de `app.app_context()`, `get_db()` retorna sempre a mesma conexão. Ao sair do contexto, `conn.execute("SELECT 1")` levanta `sqlite3.ProgrammingError`.
    - O mesmo vale quando um `RuntimeError` é levantado dentro do contexto (capturado com `pytest.raises`).
18. Rodar `uv sync` (precisa de rede) e confirmar que `uv.lock` foi gerado.
19. Rodar a DoD e corrigir o que o ruff apontar.

## ADRs aplicáveis

- ADR-0001: Python 3.12 via uv, src layout, grupo `dev`, `uv.lock` versionado; não usar pip nem `requirements.txt`.
- ADR-0002: application factory; debug desligado e bind em 127.0.0.1 por padrão.
- ADR-0003: `sqlite3` com `row_factory = sqlite3.Row`, conexão em `g`, fechada em `teardown_appcontext`; `contextlib.closing` fora de requisição.
- ADR-0004: behave + test client + BeautifulSoup, banco temporário por cenário, CSRF habilitado.
- ADR-0005: pytest com `tmp_path`; ruff com as regras `E,F,I,B,UP,S` e `line-length = 100`.
- ADR-0006: `CSRFProtect` global; `SECRET_KEY` vem de `TODO_SECRET_KEY` ou de `secrets.token_hex(32)`.

## Definição de pronto

- [ ] `uv sync` conclui sem erros e `uv.lock` existe
- [ ] `uv run behave --tags=@smoke` passa
- [ ] Suite BDD completa passando (`uv run behave`)
- [ ] `uv run pytest` passa
- [ ] `uv run ruff check . && uv run ruff format --check .` sem erros
- [ ] `uv run flask --app todo run` sobe e responde 200 em `http://127.0.0.1:5000/` (verificar e encerrar o processo)
- [ ] Nenhuma violação das ADRs listadas
