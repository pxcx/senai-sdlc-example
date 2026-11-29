@US-002
Feature: Listar tarefas

  @US-002.CA-01
  Scenario: Ordem de criação
    Given que existe a tarefa pendente "Primeira"
    And que existe a tarefa pendente "Segunda"
    And que existe a tarefa pendente "Terceira"
    When eu acesso a página principal
    Then a lista exibe as tarefas, nesta ordem:
      | titulo   |
      | Primeira |
      | Segunda  |
      | Terceira |

  @US-002.CA-03
  Scenario: Lista vazia
    Given que não existem tarefas
    When eu acesso a página principal
    Then a página exibe a mensagem "Nenhuma tarefa por aqui."
    And o formulário de nova tarefa está disponível

  @US-002.CA-04
  Scenario: Conteúdo é exibido como texto
    Given que existe a tarefa pendente "<script>alert(1)</script>"
    When eu acesso a página principal
    Then o título "<script>alert(1)</script>" é exibido como texto escapado

  @US-002.CA-02
  Scenario: Estado visível
    Given que existe a tarefa pendente "Pagar conta"
    And que existe a tarefa concluída "Regar plantas"
    When eu acesso a página principal
    Then a tarefa "Pagar conta" é exibida como pendente
    And a tarefa "Regar plantas" é exibida como concluída

  @US-002.CA-03
  Scenario: Lista vazia pelo filtro ativo
    Given que existe a tarefa pendente "Só pendente"
    When eu acesso a página principal com o filtro "concluidas"
    Then a página exibe a mensagem "Nenhuma tarefa por aqui."
    And a lista exibe 0 tarefas
    And o formulário de nova tarefa está disponível
