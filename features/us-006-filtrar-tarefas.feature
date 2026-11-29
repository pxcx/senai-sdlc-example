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

  @US-006.CA-04
  Scenario: Filtro ativo marcado com aria-current
    When eu acesso a página principal com o filtro "concluidas"
    Then o filtro ativo é "Concluídas"
    And somente o filtro "Concluídas" tem aria-current "page"
