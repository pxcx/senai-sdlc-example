@US-007
Feature: Contador de pendentes

  @US-007.CA-01
  Scenario: Nenhuma pendente
    Given que não existem tarefas
    When eu acesso a página principal
    Then o contador exibe "0 tarefas pendentes"

  @US-007.CA-01
  Scenario: Exatamente uma pendente
    Given que existe a tarefa pendente "Única"
    When eu acesso a página principal
    Then o contador exibe "1 tarefa pendente"

  @US-007.CA-01
  Scenario: Várias pendentes
    Given que existe a tarefa pendente "A"
    And que existe a tarefa pendente "B"
    And que existe a tarefa concluída "C"
    When eu acesso a página principal
    Then o contador exibe "2 tarefas pendentes"

  @US-007.CA-02
  Scenario: Independente do filtro
    Given que existe a tarefa pendente "A"
    And que existe a tarefa pendente "B"
    And que existe a tarefa concluída "C"
    When eu acesso a página principal com o filtro "concluidas"
    Then o contador exibe "2 tarefas pendentes"
