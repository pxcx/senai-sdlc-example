@US-013
Feature: Interface responsiva

  @US-013.CA-01
  Scenario: Página principal preparada para telas pequenas
    Given que existe a tarefa pendente "Ler"
    When eu acesso a página principal
    Then a página tem a meta viewport "width=device-width, initial-scale=1"
    And a página carrega uma folha de estilos de "/static/"
    And a página não tem atributos style, elementos style nem elementos script

  @US-013.CA-01
  Scenario: Página de edição preparada para telas pequenas
    Given que existe a tarefa pendente "Ler"
    When eu abro a edição da tarefa "Ler"
    Then a resposta tem status 200
    And a página tem a meta viewport "width=device-width, initial-scale=1"
    And a página carrega uma folha de estilos de "/static/"
    And a página não tem atributos style, elementos style nem elementos script

  @US-013.CA-01
  Scenario: Página 404 preparada para telas pequenas
    When eu acesso "/tarefas/999/editar"
    Then a resposta tem status 404
    And a página tem a meta viewport "width=device-width, initial-scale=1"
    And a página carrega uma folha de estilos de "/static/"
    And a página não tem atributos style, elementos style nem elementos script

  @US-013.CA-01
  Scenario: Página 413 preparada para telas pequenas
    When eu crio uma tarefa com título de 20000 caracteres
    Then a resposta tem status 413
    And a página tem a meta viewport "width=device-width, initial-scale=1"
    And a página carrega uma folha de estilos de "/static/"
    And a página não tem atributos style, elementos style nem elementos script

  @US-013.CA-04
  Scenario: Ícones decorativos ignorados por leitores de tela
    Given que existe a tarefa pendente "Ler"
    And que existe a tarefa concluída "Pagar"
    When eu acesso a página principal
    Then a página contém ícones svg
    And todo ícone svg da página tem aria-hidden "true"

  @US-013.CA-05
  Scenario: Campo de nova tarefa rotulado
    When eu acesso a página principal
    Then o campo de nova tarefa tem o rótulo "Nova tarefa"
    And o campo de nova tarefa tem o placeholder "O que você precisa fazer?"
