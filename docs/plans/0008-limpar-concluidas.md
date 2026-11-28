---
id: "0008"
title: "Limpar concluídas"
depends_on: ["0003"]
covers: [US-008.CA-01, US-008.CA-02]
---

# [0008] Limpar concluídas

## Contexto

Adiciona a remoção em lote de todas as tarefas concluídas, sem confirmação. O botão "Limpar concluídas" só aparece quando existe pelo menos uma tarefa concluída no banco, qualquer que seja o filtro.

## Cenários BDD

> O `test-implementer` transcreve estes cenários para `.feature`. Texto dos passos em pt-BR, palavras-chave em inglês.

```gherkin
@US-008
Feature: Limpar concluídas

  @US-008.CA-01
  Scenario: Remoção em lote
    Given que existe a tarefa pendente "Fica"
    And que existe a tarefa concluída "Sai 1"
    And que existe a tarefa concluída "Sai 2"
    When eu limpo as tarefas concluídas
    Then sou redirecionado para "/?filtro=todas"
    And a lista exibe as tarefas, nesta ordem:
      | titulo |
      | Fica   |
    And a tarefa "Fica" é exibida como pendente

  @US-008.CA-01
  Scenario: Remoção em lote preserva o filtro
    Given que existe a tarefa pendente "Fica"
    And que existe a tarefa concluída "Sai"
    And eu acesso a página principal com o filtro "pendentes"
    When eu limpo as tarefas concluídas
    Then sou redirecionado para "/?filtro=pendentes"

  @US-008.CA-02
  Scenario: Botão oculto sem concluídas
    Given que existe a tarefa pendente "Só pendente"
    When eu acesso a página principal
    Then o botão "Limpar concluídas" não está visível

  @US-008.CA-02
  Scenario: Botão visível com concluídas
    Given que existe a tarefa concluída "Feita"
    When eu acesso a página principal com o filtro "pendentes"
    Then o botão "Limpar concluídas" está visível
```

## Arquivos a criar ou alterar

| Arquivo | Ação | Motivo |
|---|---|---|
| `src/todo/repository.py` | alterar | `contar_concluidas`, `limpar_concluidas` |
| `src/todo/service.py` | alterar | `contar_concluidas`, `limpar_concluidas` |
| `src/todo/web.py` | alterar | `POST /tarefas/limpar-concluidas`; `concluidas` no template |
| `src/todo/templates/index.html` | alterar | Formulário condicional |
| `features/limpar_concluidas.feature` | criar | Cenários US-008 |
| `features/steps/tarefas_steps.py` | alterar | Steps do botão |
| `tests/test_service.py` | alterar | Limpeza em lote |

## Passos de implementação

1. Em `repository.py`:
   - `contar_concluidas() -> int`: executa `SELECT COUNT(*) FROM tarefas WHERE concluida = 1`.
   - `limpar_concluidas() -> int`: executa `DELETE FROM tarefas WHERE concluida = 1`, faz `commit()` e retorna `rowcount`.
2. Em `service.py`, `contar_concluidas()` e `limpar_concluidas()` delegam ao repositório.
3. Em `web.py`:
   - `_renderizar_inicio` passa `concluidas=service.contar_concluidas()` ao template.
   - `@bp.post("/tarefas/limpar-concluidas") def limpar_concluidas()`: chama `service.limpar_concluidas()` e retorna `redirecionar_para_inicio(request.form.get("filtro"))`. Responde sempre 303, mesmo quando nada é removido.
4. Em `index.html`, depois da lista ou de `p.vazia`, incluir:
   ```html
   {% if concluidas > 0 %}
   <form id="form-limpar-concluidas" method="post" action="{{ url_for('web.limpar_concluidas') }}">
     <input type="hidden" name="csrf_token" value="{{ csrf_token() }}">
     <input type="hidden" name="filtro" value="{{ filtro }}">
     <button type="submit">Limpar concluídas</button>
   </form>
   {% endif %}
   ```
5. Em `tarefas_steps.py`:
   - `@when("eu limpo as tarefas concluídas")`: faz GET em `context.url_atual`, pega `form#form-limpar-concluidas` (falha se não existir) e chama `submeter_formulario`.
   - `@then('o botão "Limpar concluídas" está visível')`: existe `form#form-limpar-concluidas button` com o texto "Limpar concluídas".
   - `@then('o botão "Limpar concluídas" não está visível')`: `form#form-limpar-concluidas` não existe em `context.pagina`.
6. Criar `features/limpar_concluidas.feature`.
7. Em `tests/test_service.py`: com 1 tarefa pendente e 2 concluídas, `limpar_concluidas()` retorna 2, a pendente continua no banco e `contar_concluidas()` passa a ser 0.
8. Rodar a DoD.

## ADRs aplicáveis

- ADR-0002: POST sem JS; 303 via helper.
- ADR-0003: SQL fixo.
- ADR-0004: seletor `#form-limpar-concluidas`.
- ADR-0006: o formulário inclui `csrf_token`.

## Definição de pronto

- [ ] `uv run behave --tags=@US-008` passando
- [ ] Suite BDD completa passando (`uv run behave`)
- [ ] `uv run pytest` passando (inclui os testes de performance do 0007)
- [ ] `uv run ruff check . && uv run ruff format --check .` sem erros
- [ ] Nenhuma violação das ADRs listadas
