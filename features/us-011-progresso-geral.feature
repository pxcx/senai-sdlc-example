@US-011
Feature: Progresso geral

  @US-011.CA-01
  Scenario: Progresso "X de N"
    Given que existem 4 tarefas pendentes com o prefixo "Pendente"
    And que existem 3 tarefas concluídas com o prefixo "Concluída"
    When eu acesso a página principal
    Then o bloco de progresso tem o rótulo "Progresso"
    And o bloco de progresso exibe "3 de 7"
    And a barra de progresso tem value "3" e max "7"

  @US-011.CA-02
  Scenario: Resumo compacto
    Given que existem 4 tarefas pendentes com o prefixo "Pendente"
    And que existem 3 tarefas concluídas com o prefixo "Concluída"
    When eu acesso a página principal
    Then o resumo compacto do progresso exibe "3/7"

  @US-011.CA-03
  Scenario: Progresso igual em outro filtro e em outra página
    Given que existem 4 tarefas pendentes com o prefixo "Pendente"
    And que existem 25 tarefas concluídas com o prefixo "Concluída"
    When eu acesso a página principal com o filtro "concluidas" na página 2
    Then o bloco de progresso exibe "25 de 29"
    And a barra de progresso tem value "25" e max "29"
    And o resumo compacto do progresso exibe "25/29"

  @US-011.CA-03
  Scenario: Progresso igual no filtro pendentes
    Given que existem 4 tarefas pendentes com o prefixo "Pendente"
    And que existem 3 tarefas concluídas com o prefixo "Concluída"
    When eu acesso a página principal com o filtro "pendentes"
    Then o bloco de progresso exibe "3 de 7"
    And o resumo compacto do progresso exibe "3/7"

  @US-011.CA-04
  Scenario: Progresso sem tarefas
    Given que não existem tarefas
    When eu acesso a página principal
    Then o bloco de progresso exibe "0 de 0"
    And o resumo compacto do progresso exibe "0/0"
    And a barra de progresso tem value "0" e max "1"

  @US-011.CA-05
  Scenario: Contador de pendentes dentro do bloco de progresso
    Given que existe a tarefa pendente "A"
    And que existe a tarefa pendente "B"
    And que existe a tarefa concluída "C"
    When eu acesso a página principal com o filtro "concluidas"
    Then o contador de pendentes está dentro do bloco de progresso
    And o contador exibe "2 tarefas pendentes"
