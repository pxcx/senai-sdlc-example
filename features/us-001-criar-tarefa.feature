@US-001
Feature: Criar tarefa

  @US-001.CA-01
  Scenario: Criação com título válido
    Given que não existem tarefas
    When eu crio a tarefa "Comprar leite"
    Then sou redirecionado para "/?filtro=todas"
    And a lista exibe a tarefa "Comprar leite"
    And a tarefa "Comprar leite" é exibida como pendente

  @US-001.CA-01
  Scenario: Título com exatamente 200 caracteres é aceito
    Given que não existem tarefas
    When eu crio uma tarefa com título de 200 caracteres
    Then sou redirecionado para "/?filtro=todas"
    And a lista exibe 1 tarefa

  @US-001.CA-02
  Scenario: Espaços nas extremidades são removidos
    Given que não existem tarefas
    When eu crio a tarefa "  Comprar pão  "
    Then a lista exibe a tarefa "Comprar pão"
    And o título salvo no banco é "Comprar pão"

  @US-001.CA-03
  Scenario: Título vazio é rejeitado
    Given que não existem tarefas
    When eu crio uma tarefa com título vazio
    Then a resposta tem status 400
    And a página exibe o erro "O título é obrigatório."
    And nenhuma tarefa está cadastrada

  @US-001.CA-03
  Scenario: Título só com espaços é rejeitado
    Given que não existem tarefas
    When eu crio a tarefa "   "
    Then a resposta tem status 400
    And a página exibe o erro "O título é obrigatório."
    And nenhuma tarefa está cadastrada

  @US-001.CA-04
  Scenario: Título longo é rejeitado
    Given que não existem tarefas
    When eu crio uma tarefa com título de 201 caracteres
    Then a resposta tem status 400
    And a página exibe o erro "O título deve ter no máximo 200 caracteres."
    And o campo de título mantém o texto digitado
    And nenhuma tarefa está cadastrada

  @US-001.CA-05
  Scenario: Persistência entre reinícios
    Given que existe a tarefa pendente "Estudar Flask"
    When a aplicação é reiniciada usando o mesmo arquivo de banco
    And eu acesso a página principal
    Then a lista exibe a tarefa "Estudar Flask"

  @US-001.CA-01
  Scenario: Título com 1 caractere é aceito
    Given que não existem tarefas
    When eu crio a tarefa "X"
    Then sou redirecionado para "/?filtro=todas"
    And a lista exibe a tarefa "X"
    And o título salvo no banco é "X"

  @US-001.CA-06
  Scenario: Filtro preservado
    Given que não existem tarefas
    And eu acesso a página principal com o filtro "pendentes"
    When eu crio a tarefa "Nova"
    Then sou redirecionado para "/?filtro=pendentes"
    And a lista exibe a tarefa "Nova"
