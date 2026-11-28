---
id: "0004"
title: "Filtrar tarefas"
depends_on: ["0003"]
covers: [US-006.CA-01, US-006.CA-02, US-006.CA-03, US-006.CA-04, US-006.CA-05]
---

# [0004] Filtrar tarefas

## Contexto

A lista passa a ser restringida pelo `filtro` da query string (`todas`, `pendentes` ou `concluidas`; qualquer outro valor vale como `todas`). A página exibe sempre os três links de filtro, com o ativo destacado. O campo oculto `filtro` e o redirect que o preserva já existem desde os planos 0002 e 0003.

## Cenários BDD

> O `test-implementer` transcreve estes cenários para `.feature`. Texto dos passos em pt-BR, palavras-chave em inglês.

```gherkin
@US-006
Feature: Filtrar tarefas

  Background:
    Given que existe a tarefa pendente "Pendente A"
    And que existe a tarefa concluída "Concluída B"

  @US-006.CA-01
  Scenario: Filtro padrão lista todas
    When eu acesso a página principal
    Then a lista exibe as tarefas, nesta ordem:
      | titulo      |
      | Pendente A  |
      | Concluída B |

  @US-006.CA-01
  Scenario: Filtro "todas" explícito
    When eu acesso a página principal com o filtro "todas"
    Then a lista exibe as tarefas, nesta ordem:
      | titulo      |
      | Pendente A  |
      | Concluída B |

  @US-006.CA-02
  Scenario: Filtro "pendentes"
    When eu acesso a página principal com o filtro "pendentes"
    Then a lista exibe a tarefa "Pendente A"
    And a lista não exibe a tarefa "Concluída B"

  @US-006.CA-03
  Scenario: Filtro "concluídas"
    When eu acesso a página principal com o filtro "concluidas"
    Then a lista exibe a tarefa "Concluída B"
    And a lista não exibe a tarefa "Pendente A"

  @US-006.CA-04
  Scenario: Filtro ativo destacado
    When eu acesso a página principal com o filtro "pendentes"
    Then o filtro ativo é "Pendentes"
    And são exibidos os links de filtro "Todas", "Pendentes" e "Concluídas"

  @US-006.CA-04
  Scenario: Filtro "todas" destacado por padrão
    When eu acesso a página principal
    Then o filtro ativo é "Todas"
    And são exibidos os links de filtro "Todas", "Pendentes" e "Concluídas"

  @US-006.CA-05
  Scenario: Filtro inválido
    When eu acesso a página principal com o filtro "xyz"
    Then a resposta tem status 200
    And a lista exibe as tarefas, nesta ordem:
      | titulo      |
      | Pendente A  |
      | Concluída B |
    And o filtro ativo é "Todas"
```

## Arquivos a criar ou alterar

| Arquivo | Ação | Motivo |
|---|---|---|
| `src/todo/repository.py` | alterar | `listar_tarefas(filtro)` |
| `src/todo/service.py` | alterar | `listar_tarefas(filtro)` e `OPCOES_FILTRO` |
| `src/todo/web.py` | alterar | Passar o filtro para a listagem |
| `src/todo/templates/index.html` | alterar | `nav.filtros` |
| `features/filtrar_tarefas.feature` | criar | Cenários US-006 |
| `features/steps/tarefas_steps.py` | alterar | Steps de filtro e de ausência na lista |
| `tests/test_service.py` | alterar | Listagem filtrada |

## Passos de implementação

1. Em `repository.py`, `listar_tarefas(filtro="todas")`:
   - Para `"todas"`, usa o SELECT atual.
   - Para os outros dois filtros, usa `SELECT id, titulo, concluida FROM tarefas WHERE concluida = ? ORDER BY id ASC`, com `(0,)` para pendentes e `(1,)` para concluídas.
   - Nunca interpolar o filtro no SQL.
2. Em `service.py`:
   - Criar `OPCOES_FILTRO = (("todas", "Todas"), ("pendentes", "Pendentes"), ("concluidas", "Concluídas"))`.
   - `listar_tarefas(filtro=None)`: chama `repository.listar_tarefas(normalizar_filtro(filtro))`.
3. Em `web._renderizar_inicio`, chamar `service.listar_tarefas(filtro)` e passar `opcoes_filtro=service.OPCOES_FILTRO` ao template.
4. Em `index.html`, logo após o `h1`, incluir:
   ```html
   <nav class="filtros">
     {% for valor, rotulo in opcoes_filtro %}
     <a class="filtro{% if filtro == valor %} ativo{% endif %}" href="{{ url_for('web.index', filtro=valor) }}">{{ rotulo }}</a>
     {% endfor %}
   </nav>
   ```
5. Em `tarefas_steps.py`:
   - `@then('a lista não exibe a tarefa "{titulo}"')`: nenhum `span.titulo` tem `get_text() == titulo`.
   - `@then('o filtro ativo é "{rotulo}"')`: existe exatamente um `nav.filtros a.filtro.ativo` e o texto dele, sem espaços nas pontas, é `rotulo`.
   - `@then('são exibidos os links de filtro "{a}", "{b}" e "{c}"')`: os textos de `nav.filtros a.filtro`, em ordem, são `[a, b, c]`.
6. Criar `features/filtrar_tarefas.feature`. Os Givens do `Background` sempre operam em `"/"`.
7. Em `tests/test_service.py`: com 1 tarefa pendente e 1 concluída, cada filtro retorna o conjunto correto e `"xyz"` retorna as duas.
8. Rodar a DoD.

## ADRs aplicáveis

- ADR-0002: só links, sem JS; a normalização do filtro fica no serviço.
- ADR-0003: consulta parametrizada.
- ADR-0004: seletores `nav.filtros`, `a.filtro` e `.ativo`.

## Definição de pronto

- [ ] `uv run behave --tags=@US-006` passando
- [ ] Suite BDD completa passando (`uv run behave`), incluindo US-003.CA-04
- [ ] `uv run pytest` passando
- [ ] `uv run ruff check . && uv run ruff format --check .` sem erros
- [ ] Nenhuma violação das ADRs listadas
