---
id: "0003"
title: "Concluir e reabrir tarefa"
depends_on: ["0002"]
covers: [US-003.CA-01, US-003.CA-02, US-003.CA-03, US-003.CA-04, US-002.CA-02]
---

# [0003] Concluir e reabrir tarefa

## Contexto

Este plano entrega a alternância entre pendente e concluída, o estado visível na lista (US-002.CA-02) e a página 404 "Tarefa não encontrada." (RF-011). Também cria steps genéricos para acionar um botão de uma tarefa e para enviar um POST direto.

## Cenários BDD

> O `test-implementer` transcreve estes cenários para `.feature`. Texto dos passos em pt-BR, palavras-chave em inglês.

```gherkin
@US-003
Feature: Concluir e reabrir tarefa

  @US-003.CA-01
  Scenario: Concluir tarefa pendente
    Given que existe a tarefa pendente "Lavar louça"
    When eu aciono "Concluir" na tarefa "Lavar louça"
    Then sou redirecionado para "/?filtro=todas"
    And a tarefa "Lavar louça" é exibida como concluída

  @US-003.CA-02
  Scenario: Reabrir tarefa concluída
    Given que existe a tarefa concluída "Lavar louça"
    When eu aciono "Reabrir" na tarefa "Lavar louça"
    Then sou redirecionado para "/?filtro=todas"
    And a tarefa "Lavar louça" é exibida como pendente

  @US-003.CA-03
  Scenario: Tarefa inexistente
    Given que não existem tarefas
    When eu envio um POST para "/tarefas/999/alternar"
    Then a resposta tem status 404
    And a página exibe a mensagem "Tarefa não encontrada."

  @US-003.CA-04
  Scenario: Filtro preservado
    Given que existe a tarefa pendente "Ler livro"
    And eu acesso a página principal com o filtro "pendentes"
    When eu aciono "Concluir" na tarefa "Ler livro"
    Then sou redirecionado para "/?filtro=pendentes"
```

```gherkin
@US-002
Feature: Listar tarefas

  @US-002.CA-02
  Scenario: Estado visível
    Given que existe a tarefa pendente "Pagar conta"
    And que existe a tarefa concluída "Regar plantas"
    When eu acesso a página principal
    Then a tarefa "Pagar conta" é exibida como pendente
    And a tarefa "Regar plantas" é exibida como concluída
```

(Acrescentar este cenário ao arquivo existente `features/listar_tarefas.feature`.)

## Arquivos a criar ou alterar

| Arquivo | Ação | Motivo |
|---|---|---|
| `src/todo/repository.py` | alterar | `alternar_tarefa` |
| `src/todo/service.py` | alterar | `alternar_tarefa` |
| `src/todo/web.py` | alterar | `POST /tarefas/<int:tarefa_id>/alternar` e handler 404 |
| `src/todo/templates/index.html` | alterar | Formulário de alternância |
| `src/todo/templates/404.html` | criar | Página "Tarefa não encontrada." |
| `features/concluir_tarefa.feature` | criar | Cenários US-003 |
| `features/listar_tarefas.feature` | alterar | Cenário US-002.CA-02 |
| `features/steps/comum_steps.py` | alterar | Steps de filtro na URL, GET por caminho e POST direto |
| `features/steps/tarefas_steps.py` | alterar | Steps de ação e de estado |
| `tests/test_service.py` | alterar | Alternância |

## Passos de implementação

1. Em `repository.py`, `alternar_tarefa(tarefa_id) -> bool`: executa `UPDATE tarefas SET concluida = 1 - concluida WHERE id = ?`, faz `commit()` e retorna `rowcount == 1`.
2. Em `service.py`, `alternar_tarefa(tarefa_id) -> bool`: delega ao repositório.
3. Em `web.py`:
   - `@bp.post("/tarefas/<int:tarefa_id>/alternar") def alternar(tarefa_id)`: se a alternância falhar, chama `abort(404)`; senão retorna `redirecionar_para_inicio(request.form.get("filtro"))`.
   - `@bp.app_errorhandler(404) def nao_encontrada(_erro)`: retorna `render_template("404.html"), 404`.
4. `404.html` (estende `base.html`):
   - Bloco `titulo`: "Tarefa não encontrada".
   - `<h1>Tarefa não encontrada.</h1>`.
   - `<a href="{{ url_for('web.index') }}">Voltar para a lista</a>`.
5. Em `index.html`, dentro de cada `li.tarefa` e depois do `span.titulo`, incluir:
   ```html
   <form class="form-alternar" method="post" action="{{ url_for('web.alternar', tarefa_id=tarefa.id) }}">
     <input type="hidden" name="csrf_token" value="{{ csrf_token() }}">
     <input type="hidden" name="filtro" value="{{ filtro }}">
     <button type="submit" class="alternar">{{ 'Reabrir' if tarefa.concluida else 'Concluir' }}</button>
   </form>
   ```
6. Em `comum_steps.py`:
   - `@step('eu acesso a página principal com o filtro "{filtro}"')`: define `context.url_atual = f"/?filtro={filtro}"`, faz GET e chama `registrar_resposta`.
   - `@step('eu acesso "{caminho}"')`: faz GET em `caminho` e chama `registrar_resposta`. Não altera `url_atual`.
   - `@when('eu envio um POST para "{caminho}"')`:
     - Pega o token com `extrair_csrf_token(sopa(context.cliente.get("/")))`.
     - Faz `context.cliente.post(caminho, data={"csrf_token": token})` e chama `registrar_resposta`.
7. Em `tarefas_steps.py`:
   - Helper `acionar_na_tarefa(context, botao, titulo, url="/")`:
     - Faz GET em `url` e chama `encontrar_tarefa`.
     - No `li` encontrado, pega o `button` cujo `get_text(strip=True) == botao`.
     - Chama `submeter_formulario(context, button.find_parent("form"))`.
   - `@given('que existe a tarefa concluída "{titulo}"')`: chama `criar_pela_interface(context, titulo)` e depois `acionar_na_tarefa(context, "Concluir", titulo)`, sempre em `"/"`. Exige 303 nas duas chamadas.
   - `@when('eu aciono "{botao}" na tarefa "{titulo}"')`: chama `acionar_na_tarefa(context, botao, titulo, context.url_atual)`.
   - `@then('a tarefa "{titulo}" é exibida como concluída')`: o `li` tem a classe `concluida` e `button.alternar` tem o texto "Reabrir".
   - Alterar o step `é exibida como pendente` para também exigir que `button.alternar` tenha o texto "Concluir".
8. Criar `features/concluir_tarefa.feature` e acrescentar o cenário de US-002.CA-02 a `features/listar_tarefas.feature`.
9. Em `tests/test_service.py`, dentro de `app.app_context()`:
   - Alternar uma tarefa uma vez deixa `concluida == 1`.
   - Alternar de novo volta para 0.
   - `alternar_tarefa(999)` retorna `False`.
10. Rodar a DoD.

## ADRs aplicáveis

- ADR-0002: 303 via `redirecionar_para_inicio`; ids não inteiros não casam com `<int:tarefa_id>` e viram 404.
- ADR-0003: SQL parametrizado.
- ADR-0004: seletores `form.form-alternar`, `button.alternar`, `li.concluida` e `li.pendente`.
- ADR-0006: o formulário inclui `csrf_token`.

## Definição de pronto

- [ ] `uv run behave --tags=@US-003` e `uv run behave --tags=@US-002.CA-02` passando
- [ ] Suite BDD completa passando (`uv run behave`)
- [ ] `uv run pytest` passando
- [ ] `uv run ruff check . && uv run ruff format --check .` sem erros
- [ ] Nenhuma violação das ADRs listadas
