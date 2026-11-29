@US-004
Feature: Editar título da tarefa

  @US-004.CA-01
  Scenario: Página de edição
    Given que existe a tarefa pendente "Comprar pão"
    When eu abro a edição da tarefa "Comprar pão"
    Then a resposta tem status 200
    And o campo de título contém "Comprar pão"

  @US-004.CA-02
  Scenario: Edição com título válido
    Given que existe a tarefa pendente "A"
    And que existe a tarefa concluída "B"
    And que existe a tarefa pendente "C"
    When eu altero o título da tarefa "B" para "B editada"
    Then sou redirecionado para "/?filtro=todas"
    And a lista exibe as tarefas, nesta ordem:
      | titulo    |
      | A         |
      | B editada |
      | C         |
    And a tarefa "B editada" é exibida como concluída

  @US-004.CA-03
  Scenario: Título vazio na edição
    Given que existe a tarefa pendente "Original"
    When eu altero o título da tarefa "Original" para "   "
    Then a resposta tem status 400
    And a página exibe o erro "O título é obrigatório."
    And o campo de título mantém o texto digitado
    When eu acesso a página principal
    Then a lista exibe a tarefa "Original"

  @US-004.CA-03
  Scenario: Título longo na edição
    Given que existe a tarefa pendente "Original"
    When eu altero o título da tarefa "Original" para um título de 201 caracteres
    Then a resposta tem status 400
    And a página exibe o erro "O título deve ter no máximo 200 caracteres."
    And o campo de título mantém o texto digitado
    When eu acesso a página principal
    Then a lista exibe a tarefa "Original"

  @US-004.CA-04
  Scenario: Acessar edição de tarefa inexistente
    Given que não existem tarefas
    When eu acesso "/tarefas/999/editar"
    Then a resposta tem status 404
    And a página exibe a mensagem "Tarefa não encontrada."

  @US-004.CA-04
  Scenario: Salvar edição de tarefa inexistente
    Given que não existem tarefas
    When eu envio um POST para "/tarefas/999/editar"
    Then a resposta tem status 404
    And a página exibe a mensagem "Tarefa não encontrada."

  @US-004.CA-04
  Scenario: Id não numérico
    When eu acesso "/tarefas/abc/editar"
    Then a resposta tem status 404
    And a página exibe a mensagem "Tarefa não encontrada."

  @US-004.CA-02
  Scenario: Título com 1 caractere na edição
    Given que existe a tarefa pendente "Original"
    When eu altero o título da tarefa "Original" para "X"
    Then sou redirecionado para "/?filtro=todas"
    And a lista exibe a tarefa "X"
    And o título salvo no banco é "X"

  @US-004.CA-02
  Scenario: Título com exatamente 200 caracteres na edição
    Given que existe a tarefa pendente "Original"
    When eu altero o título da tarefa "Original" para um título de 200 caracteres
    Then sou redirecionado para "/?filtro=todas"
    And a lista exibe 1 tarefa
    And o título salvo no banco tem 200 caracteres

  @US-004.CA-03
  Scenario: Título totalmente vazio na edição
    Given que existe a tarefa pendente "Original"
    When eu altero o título da tarefa "Original" para um título vazio
    Then a resposta tem status 400
    And a página exibe o erro "O título é obrigatório."
    And o campo de título mantém o texto digitado
    When eu acesso a página principal
    Then a lista exibe a tarefa "Original"

  @US-004.CA-05
  Scenario: Filtro preservado
    Given que existe a tarefa pendente "Ler"
    And eu acesso a página principal com o filtro "pendentes"
    When eu altero o título da tarefa "Ler" para "Ler livro"
    Then sou redirecionado para "/?filtro=pendentes"
    And a lista exibe a tarefa "Ler livro"
