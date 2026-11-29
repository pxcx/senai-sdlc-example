@US-005
Feature: Excluir tarefa

  @US-005.CA-01
  Scenario: Exclusão
    Given que existe a tarefa pendente "Descartável"
    And que existe a tarefa pendente "Importante"
    When eu aciono "Excluir" na tarefa "Descartável"
    Then sou redirecionado para "/?filtro=todas"
    And a lista não exibe a tarefa "Descartável"
    And a lista exibe a tarefa "Importante"
    And o banco não contém tarefa com título "Descartável"

  @US-005.CA-02
  Scenario: Tarefa inexistente
    Given que não existem tarefas
    When eu envio um POST para "/tarefas/999/excluir"
    Then a resposta tem status 404
    And a página exibe a mensagem "Tarefa não encontrada."

  @US-005.CA-02
  Scenario: Id não numérico
    Given que não existem tarefas
    When eu envio um POST para "/tarefas/abc/excluir"
    Then a resposta tem status 404
    And a página exibe a mensagem "Tarefa não encontrada."

  @US-005.CA-03
  Scenario: Filtro preservado
    Given que existe a tarefa pendente "Descartável"
    And eu acesso a página principal com o filtro "pendentes"
    When eu aciono "Excluir" na tarefa "Descartável"
    Then sou redirecionado para "/?filtro=pendentes"
    And a lista não exibe a tarefa "Descartável"
