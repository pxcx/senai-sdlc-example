@US-010
Feature: Contagens por filtro

  @US-010.CA-01
  Scenario: Contagem em cada filtro
    Given que existem 4 tarefas pendentes com o prefixo "Pendente"
    And que existem 3 tarefas concluídas com o prefixo "Concluída"
    When eu acesso a página principal
    Then o link de filtro "Todas" exibe a contagem 7
    And o link de filtro "Pendentes" exibe a contagem 4
    And o link de filtro "Concluídas" exibe a contagem 3

  @US-010.CA-02
  Scenario: Contagens iguais em outro filtro e em outra página
    Given que existem 4 tarefas pendentes com o prefixo "Pendente"
    And que existem 25 tarefas concluídas com o prefixo "Concluída"
    When eu acesso a página principal com o filtro "concluidas" na página 2
    Then a paginação exibe "Página 2 de 2"
    And o link de filtro "Todas" exibe a contagem 29
    And o link de filtro "Pendentes" exibe a contagem 4
    And o link de filtro "Concluídas" exibe a contagem 25

  @US-010.CA-02
  Scenario: Contagens iguais no filtro pendentes
    Given que existem 4 tarefas pendentes com o prefixo "Pendente"
    And que existem 3 tarefas concluídas com o prefixo "Concluída"
    When eu acesso a página principal com o filtro "pendentes"
    Then o link de filtro "Todas" exibe a contagem 7
    And o link de filtro "Concluídas" exibe a contagem 3

  @US-010.CA-03
  Scenario: Contagem zero sem tarefas
    Given que não existem tarefas
    When eu acesso a página principal
    Then o link de filtro "Todas" exibe a contagem 0
    And o link de filtro "Pendentes" exibe a contagem 0
    And o link de filtro "Concluídas" exibe a contagem 0
