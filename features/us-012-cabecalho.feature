@US-012
Feature: Cabeçalho com data e título do filtro

  @US-012.CA-04
  Scenario: Marca da aplicação fora do título principal
    When eu acesso a página principal
    Then a marca "Tarefas" é exibida fora do título principal
