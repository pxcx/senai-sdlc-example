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
