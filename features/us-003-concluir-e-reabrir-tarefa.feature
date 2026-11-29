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

  @US-003.CA-03
  Scenario: Id não numérico
    Given que não existem tarefas
    When eu envio um POST para "/tarefas/abc/alternar"
    Then a resposta tem status 404
    And a página exibe a mensagem "Tarefa não encontrada."
