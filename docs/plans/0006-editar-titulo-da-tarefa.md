---
id: "0006"
title: "Editar título da tarefa"
depends_on: ["0003"]
covers: [US-004.CA-01, US-004.CA-02, US-004.CA-03, US-004.CA-04]
---

# [0006] Editar título da tarefa

## Contexto

Adiciona uma página própria de edição (`GET /tarefas/<id>/editar`) e o salvamento por `POST` no mesmo caminho, com a mesma validação da criação. A tarefa mantém a posição e o estado depois de editada. Ids inexistentes ou não numéricos respondem 404.

## Cenários BDD

> O `test-implementer` transcreve estes cenários para `.feature`. Texto dos passos em pt-BR, palavras-chave em inglês.

```gherkin
@US-004
Feature: Editar título da tarefa

  @US-004.CA-01
  Scenario: Página de edição
    Given que existe a tarefa pendente "Comprar pão"
    When eu abro a edição da tarefa "Comprar pão"
    Then a resposta tem status 200
    And o campo de título contém "Comprar pão"

  @US-004.CA-02
  Scenario: Edição com título válido
    Given que existe a tarefa pendente "A"
    And que existe a tarefa concluída "B"
    And que existe a tarefa pendente "C"
    When eu altero o título da tarefa "B" para "B editada"
    Then sou redirecionado para "/?filtro=todas"
    And a lista exibe as tarefas, nesta ordem:
      | titulo    |
      | A         |
      | B editada |
      | C         |
    And a tarefa "B editada" é exibida como concluída

  @US-004.CA-03
  Scenario: Título vazio na edição
    Given que existe a tarefa pendente "Original"
    When eu altero o título da tarefa "Original" para "   "
    Then a resposta tem status 400
    And a página exibe o erro "O título é obrigatório."
    And o campo de título mantém o texto digitado
    When eu acesso a página principal
    Then a lista exibe a tarefa "Original"

  @US-004.CA-03
  Scenario: Título longo na edição
    Given que existe a tarefa pendente "Original"
    When eu altero o título da tarefa "Original" para um título de 201 caracteres
    Then a resposta tem status 400
    And a página exibe o erro "O título deve ter no máximo 200 caracteres."
    And o campo de título mantém o texto digitado
    When eu acesso a página principal
    Then a lista exibe a tarefa "Original"

  @US-004.CA-04
  Scenario: Acessar edição de tarefa inexistente
    Given que não existem tarefas
    When eu acesso "/tarefas/999/editar"
    Then a resposta tem status 404
    And a página exibe a mensagem "Tarefa não encontrada."

  @US-004.CA-04
  Scenario: Salvar edição de tarefa inexistente
    Given que não existem tarefas
    When eu envio um POST para "/tarefas/999/editar"
    Then a resposta tem status 404
    And a página exibe a mensagem "Tarefa não encontrada."

  @US-004.CA-04
  Scenario: Id não numérico
    When eu acesso "/tarefas/abc/editar"
    Then a resposta tem status 404
    And a página exibe a mensagem "Tarefa não encontrada."
```

## Arquivos a criar ou alterar

| Arquivo | Ação | Motivo |
|---|---|---|
| `src/todo/repository.py` | alterar | `obter_tarefa`, `atualizar_titulo` |
| `src/todo/service.py` | alterar | `obter_tarefa`, `editar_titulo` |
| `src/todo/web.py` | alterar | Rotas GET e POST de edição |
| `src/todo/templates/editar.html` | criar | Formulário de edição |
| `src/todo/templates/index.html` | alterar | Link "Editar" |
| `features/editar_tarefa.feature` | criar | Cenários US-004 |
| `features/steps/tarefas_steps.py` | alterar | Steps de edição |
| `tests/test_service.py` | alterar | Edição |

## Passos de implementação

1. Em `repository.py`:
   - `obter_tarefa(tarefa_id)`: executa `SELECT id, titulo, concluida FROM tarefas WHERE id = ?` e retorna a `Row` ou `None`.
   - `atualizar_titulo(tarefa_id, titulo) -> bool`: executa `UPDATE tarefas SET titulo = ? WHERE id = ?`, faz `commit()` e retorna `rowcount == 1`.
2. Em `service.py`:
   - `obter_tarefa(tarefa_id)`: delega ao repositório.
   - `editar_titulo(tarefa_id, titulo_bruto) -> bool`: chama `validar_titulo` (que pode levantar `ErroValidacao`) e depois `repository.atualizar_titulo`.
3. Em `web.py`:
   - `@bp.get("/tarefas/<int:tarefa_id>/editar") def editar(tarefa_id)`:
     - Busca a tarefa; se for `None`, chama `abort(404)`.
     - Calcula `filtro = normalizar_filtro(request.args.get("filtro"))`.
     - Retorna `render_template("editar.html", tarefa=tarefa, filtro=filtro, titulo_digitado=tarefa["titulo"], erro=None)`.
   - `@bp.post("/tarefas/<int:tarefa_id>/editar") def salvar_edicao(tarefa_id)`:
     - Verifica primeiro se a tarefa existe; se não, `abort(404)`.
     - Lê `titulo` e `filtro` do formulário, normalizando o filtro.
     - Faz `try: service.editar_titulo(...)`.
     - Em `except ErroValidacao as e`, renderiza `editar.html` com `titulo_digitado=titulo` e `erro=e.mensagem`, com status 400.
     - Em caso de sucesso, retorna `redirecionar_para_inicio(filtro)`.
4. `editar.html` (estende `base.html`):
   - Bloco `titulo` "Editar tarefa" e `<h1>Editar tarefa</h1>`.
   - `<form id="form-editar" method="post" action="{{ url_for('web.salvar_edicao', tarefa_id=tarefa.id) }}">` contendo:
     - campos ocultos `csrf_token` e `filtro`
     - `<label for="titulo">Título</label>`
     - `<input type="text" id="titulo" name="titulo" value="{{ titulo_digitado }}">`
     - `<button type="submit">Salvar</button>`
   - `{% if erro %}<p class="erro" role="alert">{{ erro }}</p>{% endif %}`.
   - `<p><a href="{{ url_for('web.index', filtro=filtro) }}">Cancelar</a></p>`.
5. Em `index.html`, em cada `li` e depois de `form.form-alternar`, incluir `<a class="editar" href="{{ url_for('web.editar', tarefa_id=tarefa.id, filtro=filtro) }}">Editar</a>`.
6. Em `tarefas_steps.py`:
   - Helper `abrir_edicao(context, titulo)`: faz GET em `context.url_atual`, chama `encontrar_tarefa`, faz GET no `href` de `a.editar` e chama `registrar_resposta`.
   - Helper `salvar_edicao(context, titulo, novo)`: chama `abrir_edicao`, define `context.titulo_digitado = novo` e chama `submeter_formulario(context, context.pagina.select_one("form#form-editar"), titulo=novo)`.
   - Steps novos:
     - `@when('eu abro a edição da tarefa "{titulo}"')`
     - `@when('eu altero o título da tarefa "{titulo}" para "{novo}"')`
     - `@when('eu altero o título da tarefa "{titulo}" para um título de {n:d} caracteres')`, que usa `"a" * n`
   - Steps reutilizados dos planos anteriores: `o campo de título contém`, `mantém o texto digitado`, `a página exibe o erro`, `eu acesso "{caminho}"` e `eu envio um POST para "{caminho}"`.
7. Criar `features/editar_tarefa.feature`.
8. Em `tests/test_service.py`:
   - `editar_titulo` aplica trim e mantém o valor de `concluida`.
   - Um título vazio levanta `ErroValidacao` e não altera o banco.
   - `editar_titulo(999, "x")` retorna `False`.
9. Rodar a DoD.

## ADRs aplicáveis

- ADR-0002: página própria, sem JS; validação no serviço; 303 via helper.
- ADR-0003: SQL parametrizado.
- ADR-0004: seletores `#form-editar`, `a.editar` e `.erro`.
- ADR-0006: o formulário inclui `csrf_token`.

## Definição de pronto

- [ ] `uv run behave --tags=@US-004` passando
- [ ] Suite BDD completa passando (`uv run behave`)
- [ ] `uv run pytest` passando
- [ ] `uv run ruff check . && uv run ruff format --check .` sem erros
- [ ] Nenhuma violação das ADRs listadas
