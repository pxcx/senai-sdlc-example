---
id: "0002"
title: "Criar e listar tarefas"
depends_on: ["0001"]
covers: [US-001.CA-01, US-001.CA-02, US-001.CA-03, US-001.CA-04, US-001.CA-05, US-002.CA-01, US-002.CA-03, US-002.CA-04]
---

# [0002] Criar e listar tarefas

## Contexto

Criar e listar dependem um do outro para serem observados, por isso vêm juntos. Este plano entrega o formulário de nova tarefa (validação, trim, erros 400), a listagem em ordem de criação, a mensagem de lista vazia e o escape de HTML. Também cria o helper único de redirect 303 que preserva o filtro (RF-010) e os testes de CSRF (RNF-003) e de SQL injection (RNF-001).

## Cenários BDD

> O `test-implementer` transcreve estes cenários para `.feature`. Texto dos passos em pt-BR, palavras-chave em inglês.

```gherkin
@US-001
Feature: Criar tarefa

  @US-001.CA-01
  Scenario: Criação com título válido
    Given que não existem tarefas
    When eu crio a tarefa "Comprar leite"
    Then sou redirecionado para "/?filtro=todas"
    And a lista exibe a tarefa "Comprar leite"
    And a tarefa "Comprar leite" é exibida como pendente

  @US-001.CA-01
  Scenario: Título com exatamente 200 caracteres é aceito
    Given que não existem tarefas
    When eu crio uma tarefa com título de 200 caracteres
    Then sou redirecionado para "/?filtro=todas"
    And a lista exibe 1 tarefa

  @US-001.CA-02
  Scenario: Espaços nas extremidades são removidos
    Given que não existem tarefas
    When eu crio a tarefa "  Comprar pão  "
    Then a lista exibe a tarefa "Comprar pão"
    And o título salvo no banco é "Comprar pão"

  @US-001.CA-03
  Scenario: Título vazio é rejeitado
    Given que não existem tarefas
    When eu crio uma tarefa com título vazio
    Then a resposta tem status 400
    And a página exibe o erro "O título é obrigatório."
    And nenhuma tarefa está cadastrada

  @US-001.CA-03
  Scenario: Título só com espaços é rejeitado
    Given que não existem tarefas
    When eu crio a tarefa "   "
    Then a resposta tem status 400
    And a página exibe o erro "O título é obrigatório."
    And nenhuma tarefa está cadastrada

  @US-001.CA-04
  Scenario: Título longo é rejeitado
    Given que não existem tarefas
    When eu crio uma tarefa com título de 201 caracteres
    Then a resposta tem status 400
    And a página exibe o erro "O título deve ter no máximo 200 caracteres."
    And o campo de título mantém o texto digitado
    And nenhuma tarefa está cadastrada

  @US-001.CA-05
  Scenario: Persistência entre reinícios
    Given que existe a tarefa pendente "Estudar Flask"
    When a aplicação é reiniciada usando o mesmo arquivo de banco
    And eu acesso a página principal
    Then a lista exibe a tarefa "Estudar Flask"
```

```gherkin
@US-002
Feature: Listar tarefas

  @US-002.CA-01
  Scenario: Ordem de criação
    Given que existe a tarefa pendente "Primeira"
    And que existe a tarefa pendente "Segunda"
    And que existe a tarefa pendente "Terceira"
    When eu acesso a página principal
    Then a lista exibe as tarefas, nesta ordem:
      | titulo   |
      | Primeira |
      | Segunda  |
      | Terceira |

  @US-002.CA-03
  Scenario: Lista vazia
    Given que não existem tarefas
    When eu acesso a página principal
    Then a página exibe a mensagem "Nenhuma tarefa por aqui."
    And o formulário de nova tarefa está disponível

  @US-002.CA-04
  Scenario: Conteúdo é exibido como texto
    Given que existe a tarefa pendente "<script>alert(1)</script>"
    When eu acesso a página principal
    Then o título "<script>alert(1)</script>" é exibido como texto escapado
```

## Arquivos a criar ou alterar

| Arquivo | Ação | Motivo |
|---|---|---|
| `src/todo/repository.py` | alterar | `criar_tarefa`, `listar_tarefas` |
| `src/todo/service.py` | alterar | Validação de título e normalização do filtro |
| `src/todo/web.py` | alterar | `POST /tarefas`, renderização da página principal, helper de redirect |
| `src/todo/templates/index.html` | alterar | Formulário, erro, lista e mensagem de lista vazia |
| `features/criar_tarefa.feature` | criar | Cenários US-001 |
| `features/listar_tarefas.feature` | criar | Cenários US-002 |
| `features/steps/apoio.py` | alterar | `consultar_banco` |
| `features/steps/tarefas_steps.py` | criar | Steps de tarefas |
| `tests/conftest.py` | alterar | Fixture `csrf_token` |
| `tests/test_service.py` | criar | Validação de título e filtro |
| `tests/test_seguranca.py` | criar | RNF-001 e RNF-003 |

## Passos de implementação

1. Em `repository.py`, sempre com `?` e nunca com f-string:
   - `criar_tarefa(titulo: str) -> int`: executa `INSERT INTO tarefas (titulo) VALUES (?)`, faz `commit()` e retorna `lastrowid`.
   - `listar_tarefas() -> list[sqlite3.Row]`: executa `SELECT id, titulo, concluida FROM tarefas ORDER BY id ASC`.
2. Em `service.py`:
   - Constantes:
     - `TAMANHO_MAXIMO_TITULO = 200`
     - `MSG_TITULO_OBRIGATORIO = "O título é obrigatório."`
     - `MSG_TITULO_LONGO = "O título deve ter no máximo 200 caracteres."`
     - `FILTROS = ("todas", "pendentes", "concluidas")`
   - `class ErroValidacao(ValueError)`: o `__init__(self, mensagem)` chama `super().__init__(mensagem)` e guarda `self.mensagem`.
   - `validar_titulo(bruto: str | None) -> str`:
     - Calcula `titulo = (bruto or "").strip()`.
     - Se ficar vazio, levanta `ErroValidacao(MSG_TITULO_OBRIGATORIO)`.
     - Se `len > 200`, levanta `ErroValidacao(MSG_TITULO_LONGO)`.
     - Caso contrário, retorna `titulo`.
   - `normalizar_filtro(valor) -> str`: retorna o valor se ele estiver em `FILTROS`; senão retorna `"todas"`.
   - `criar_tarefa(titulo_bruto) -> int`: valida e chama o repositório.
   - `listar_tarefas()`: delega ao repositório.
3. Em `web.py`:
   - `redirecionar_para_inicio(filtro_bruto)`: retorna `redirect(url_for("web.index", filtro=service.normalizar_filtro(filtro_bruto)), code=303)`. É o único lugar que gera redirect de escrita.
   - `_renderizar_inicio(filtro, *, erro=None, titulo_digitado="", status=200)`: retorna `render_template("index.html", tarefas=service.listar_tarefas(), filtro=filtro, erro=erro, titulo_digitado=titulo_digitado), status`.
   - `index()`: retorna `_renderizar_inicio(service.normalizar_filtro(request.args.get("filtro")))`. O filtro ainda não restringe a lista; isso entra no 0004.
   - `@bp.post("/tarefas") def criar()`:
     - Lê `titulo = request.form.get("titulo", "")` e `filtro = service.normalizar_filtro(request.form.get("filtro"))`.
     - Faz `try: service.criar_tarefa(titulo)`.
     - Em `except service.ErroValidacao as e`, retorna `_renderizar_inicio(filtro, erro=e.mensagem, titulo_digitado=titulo, status=400)`.
     - Em caso de sucesso, retorna `redirecionar_para_inicio(filtro)`.
   - Nenhum SQL nas rotas.
4. `index.html` (estende `base.html`), nesta ordem:
   - `<h1>Tarefas</h1>`.
   - `<form id="form-nova-tarefa" method="post" action="{{ url_for('web.criar') }}">` contendo:
     - `<input type="hidden" name="csrf_token" value="{{ csrf_token() }}">`
     - `<input type="hidden" name="filtro" value="{{ filtro }}">`
     - `<label for="titulo">Nova tarefa</label>`
     - `<input type="text" id="titulo" name="titulo" value="{{ titulo_digitado }}">`, sem `maxlength`
     - `<button type="submit">Adicionar</button>`
   - `{% if erro %}<p class="erro" role="alert">{{ erro }}</p>{% endif %}`.
   - Se houver tarefas: `<ul class="tarefas">` com um `<li class="tarefa {{ 'concluida' if tarefa.concluida else 'pendente' }}" id="tarefa-{{ tarefa.id }}">` por tarefa, contendo `<span class="titulo">{{ tarefa.titulo }}</span>`. Não deixar espaços nem quebras de linha dentro do `span`.
   - Se não houver: `<p class="vazia">Nenhuma tarefa por aqui.</p>`.
   - Proibido `|safe`, `Markup` e `autoescape false`.
5. Em `apoio.py`, adicionar `consultar_banco(context, sql, params=())`: abre `contextlib.closing(sqlite3.connect(context.db_path))` e retorna `fetchall()`.
6. Criar `features/steps/tarefas_steps.py` (funções com nomes únicos).

   Helpers:
   - `criar_pela_interface(context, titulo, url="/")`: faz GET em `url`, pega `form#form-nova-tarefa`, chama `submeter_formulario(..., titulo=titulo)` e guarda `context.titulo_digitado = titulo`.
   - `encontrar_tarefa(pagina, titulo)`: retorna o `li.tarefa` cujo `span.titulo.get_text()` (sem strip) é igual a `titulo`; falha se não achar.

   Steps de preparação e ação:
   - `@given("que não existem tarefas")`: `COUNT(*)` da tabela é 0.
   - `@given('que existe a tarefa pendente "{titulo}"')`: chama `criar_pela_interface(context, titulo)` e exige 303.
   - `@when('eu crio a tarefa "{titulo}"')`: chama `criar_pela_interface(context, titulo, context.url_atual)`.
   - `@when("eu crio uma tarefa com título vazio")`: igual, com `""`.
   - `@when("eu crio uma tarefa com título de {n:d} caracteres")`: igual, com `"a" * n`.
   - `@when("a aplicação é reiniciada usando o mesmo arquivo de banco")`: recria `context.app` com o mesmo `TODO_DB_PATH` e `TESTING`, e cria um novo `context.cliente`.

   Steps de verificação:
   - `@then('sou redirecionado para "{caminho}"')`: `resposta_acao` tem status 303 e `caminho_redirect(...) == caminho`.
   - `@then('a lista exibe a tarefa "{titulo}"')`: `encontrar_tarefa(context.pagina, titulo)`.
   - `@then("a lista exibe {n:d} tarefa")` e `@then("a lista exibe {n:d} tarefas")`: contam os `li.tarefa`. São duas funções separadas.
   - `@then("a lista exibe as tarefas, nesta ordem:")`: os textos de `li.tarefa span.titulo`, em ordem, são iguais a `[linha["titulo"] for linha in context.table]`.
   - `@then('a tarefa "{titulo}" é exibida como pendente')`: o `li` tem a classe `pendente` e não tem `concluida`.
   - `@then('o título salvo no banco é "{titulo}"')`: `SELECT titulo FROM tarefas` retorna exatamente `[(titulo,)]`.
   - `@then('a página exibe o erro "{mensagem}"')`: `p.erro` existe e `get_text(strip=True) == mensagem`.
   - `@then('a página exibe a mensagem "{mensagem}"')`: `mensagem in " ".join(context.pagina.get_text().split())`.
   - `@then("o campo de título mantém o texto digitado")`: o `value` de `input[name="titulo"]` é igual a `context.titulo_digitado`.
   - `@then('o campo de título contém "{texto}"')`: o `value` do mesmo campo é igual a `texto`.
   - `@then("nenhuma tarefa está cadastrada")`: `COUNT(*)` é 0, consultado via `consultar_banco`, sem alterar `context.pagina`.
   - `@then("o formulário de nova tarefa está disponível")`: existe `form#form-nova-tarefa input[name="titulo"]`.
   - `@then('o título "{titulo}" é exibido como texto escapado')`: `encontrar_tarefa` acha o título, e o HTML bruto da resposta contém `&lt;script&gt;` mas não contém `titulo` literal.
7. Criar `features/criar_tarefa.feature` e `features/listar_tarefas.feature` com os cenários acima.
8. Em `tests/conftest.py`, adicionar a fixture `csrf_token(client)`: faz GET `/`, extrai `input[name="csrf_token"]` com BeautifulSoup e retorna o `value`.
9. `tests/test_service.py`:
   - `validar_titulo`:
     - `"  a  "` vira `"a"`.
     - `""`, `"   "` e `None` levantam o erro de obrigatório.
     - 200 caracteres passa.
     - 201 caracteres levanta o erro de tamanho.
   - `normalizar_filtro`: os três valores válidos são mantidos; `None`, `""` e `"xyz"` viram `"todas"`.
10. `tests/test_seguranca.py`:
    - RNF-003: um POST em `/tarefas` sem token retorna 400 e a tabela continua vazia. Com `csrf_token="invalido"`, também retorna 400 e nada é criado.
    - RNF-001: com token válido, criar o título `"'); DROP TABLE tarefas; --"` retorna 303, a tabela continua existindo e o título fica gravado literalmente.
11. Rodar a DoD.

## ADRs aplicáveis

- ADR-0002: rotas sem SQL nem validação; PRG com 303.
- ADR-0003: SQL parametrizado; conexão via `get_db()`.
- ADR-0004: seletores estáveis; CSRF habilitado nos cenários.
- ADR-0005: pytest com `tmp_path`; ruff limpo.
- ADR-0006: todo formulário inclui `csrf_token`.

## Definição de pronto

- [ ] `uv run behave --tags=@US-001` e `uv run behave --tags=@US-002` passando
- [ ] Suite BDD completa passando (`uv run behave`)
- [ ] `uv run pytest` passando (inclui RNF-001 e RNF-003)
- [ ] `uv run ruff check . && uv run ruff format --check .` sem erros
- [ ] Nenhum `|safe`/`Markup` nos templates; nenhum SQL fora de `repository.py`
- [ ] Nenhuma violação das ADRs listadas
