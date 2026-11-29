@US-009
Feature: Paginar listagem

  @US-009.CA-01
  Scenario: Primeira página mostra 20 tarefas
    Given que existem 45 tarefas pendentes com o prefixo "Tarefa"
    When eu acesso a página principal
    Then a lista exibe 20 tarefas
    And a lista começa pela tarefa "Tarefa 1"
    And a lista termina pela tarefa "Tarefa 20"

  @US-009.CA-01
  Scenario: Segunda página mostra da 21ª à 40ª tarefa
    Given que existem 45 tarefas pendentes com o prefixo "Tarefa"
    When eu acesso "/?pagina=2"
    Then a resposta tem status 200
    And a lista exibe 20 tarefas
    And a lista começa pela tarefa "Tarefa 21"
    And a lista termina pela tarefa "Tarefa 40"

  @US-009.CA-02
  Scenario: Navegação na primeira página
    Given que existem 45 tarefas pendentes com o prefixo "Tarefa"
    When eu acesso a página principal
    Then a paginação exibe "Página 1 de 3"
    And o link "Anterior" da paginação não é exibido
    And o link "Próxima" da paginação leva a "/?filtro=todas&pagina=2"

  @US-009.CA-02
  Scenario: Navegação em uma página intermediária
    Given que existem 45 tarefas pendentes com o prefixo "Tarefa"
    When eu acesso "/?pagina=2"
    Then a paginação exibe "Página 2 de 3"
    And o link "Anterior" da paginação leva a "/?filtro=todas"
    And o link "Próxima" da paginação leva a "/?filtro=todas&pagina=3"

  @US-009.CA-02
  Scenario: Navegação na última página
    Given que existem 45 tarefas pendentes com o prefixo "Tarefa"
    When eu acesso "/?pagina=3"
    Then a paginação exibe "Página 3 de 3"
    And a lista exibe 5 tarefas
    And o link "Anterior" da paginação leva a "/?filtro=todas&pagina=2"
    And o link "Próxima" da paginação não é exibido

  @US-009.CA-02
  Scenario: Links da paginação preservam o filtro
    Given que existem 25 tarefas pendentes com o prefixo "Tarefa"
    When eu acesso a página principal com o filtro "pendentes"
    Then o link "Próxima" da paginação leva a "/?filtro=pendentes&pagina=2"

  @US-009.CA-02
  Scenario: Uma página só não exibe paginação
    Given que existem 20 tarefas pendentes com o prefixo "Tarefa"
    When eu acesso a página principal
    Then a lista exibe 20 tarefas
    And a paginação não é exibida

  @US-009.CA-02
  Scenario: Lista vazia não exibe paginação
    Given que não existem tarefas
    When eu acesso a página principal
    Then a paginação não é exibida

  @US-009.CA-03
  Scenario Outline: Página inválida ou menor que 1 vira a página 1
    Given que existem 25 tarefas pendentes com o prefixo "Tarefa"
    When eu acesso "/?pagina=<pagina>"
    Then a resposta tem status 200
    And a paginação exibe "Página 1 de 2"
    And a lista começa pela tarefa "Tarefa 1"

    Examples:
      | pagina |
      | abc    |
      | 0      |
      | -3     |
      | 1.5    |

  @US-009.CA-03
  Scenario: Página maior que o total vira a última
    Given que existem 25 tarefas pendentes com o prefixo "Tarefa"
    When eu acesso "/?pagina=99"
    Then a resposta tem status 200
    And a paginação exibe "Página 2 de 2"
    And a lista exibe 5 tarefas
    And a lista começa pela tarefa "Tarefa 21"

  @US-009.CA-04
  Scenario: Paginação considera só o filtro ativo
    Given que existem 25 tarefas pendentes com o prefixo "Pendente"
    And que existem 3 tarefas concluídas com o prefixo "Concluída"
    When eu acesso a página principal com o filtro "concluidas"
    Then a lista exibe 3 tarefas
    And a paginação não é exibida
    When eu acesso "/?filtro=pendentes&pagina=2"
    Then a paginação exibe "Página 2 de 2"
    And a lista exibe 5 tarefas
    And a lista começa pela tarefa "Pendente 21"
    And a lista termina pela tarefa "Pendente 25"

  @US-009.CA-04
  Scenario: Links de filtro levam à página 1
    Given que existem 25 tarefas pendentes com o prefixo "Tarefa"
    When eu acesso "/?filtro=pendentes&pagina=2"
    Then o link de filtro "Todas" leva a "/?filtro=todas"
    And o link de filtro "Pendentes" leva a "/?filtro=pendentes"
    And o link de filtro "Concluídas" leva a "/?filtro=concluidas"

  @US-009.CA-05
  Scenario: Contador independe da página
    Given que existem 25 tarefas pendentes com o prefixo "Tarefa"
    And que existem 2 tarefas concluídas com o prefixo "Feita"
    When eu acesso "/?pagina=2"
    Then o contador exibe "25 tarefas pendentes"

  @US-009.CA-06
  Scenario: Criar leva à última página
    Given que existem 20 tarefas pendentes com o prefixo "Tarefa"
    And eu acesso a página principal
    When eu crio a tarefa "Nova"
    Then sou redirecionado para "/?filtro=todas&pagina=2"
    And a paginação exibe "Página 2 de 2"
    And a lista exibe a tarefa "Nova"

  @US-009.CA-06
  Scenario: Criar com filtro pendentes leva à última página do filtro
    Given que existem 20 tarefas pendentes com o prefixo "Pendente"
    And que existem 5 tarefas concluídas com o prefixo "Feita"
    And eu acesso a página principal com o filtro "pendentes"
    When eu crio a tarefa "Nova"
    Then sou redirecionado para "/?filtro=pendentes&pagina=2"
    And a lista exibe a tarefa "Nova"

  @US-009.CA-06
  Scenario: Criar com filtro concluídas não exibe a nova tarefa
    Given que existem 3 tarefas concluídas com o prefixo "Feita"
    And eu acesso a página principal com o filtro "concluidas"
    When eu crio a tarefa "Nova"
    Then sou redirecionado para "/?filtro=concluidas"
    And a lista não exibe a tarefa "Nova"

  @US-009.CA-07
  Scenario: Concluir preserva a página
    Given que existem 25 tarefas pendentes com o prefixo "Tarefa"
    And eu acesso a página principal com o filtro "todas" na página 2
    When eu aciono "Concluir" na tarefa "Tarefa 21"
    Then sou redirecionado para "/?filtro=todas&pagina=2"
    And a tarefa "Tarefa 21" é exibida como concluída

  @US-009.CA-07
  Scenario: Reabrir preserva a página e o filtro
    Given que existem 25 tarefas concluídas com o prefixo "Feita"
    And eu acesso a página principal com o filtro "concluidas" na página 2
    When eu aciono "Reabrir" na tarefa "Feita 22"
    Then sou redirecionado para "/?filtro=concluidas&pagina=2"
    And a lista não exibe a tarefa "Feita 22"

  @US-009.CA-07
  Scenario: Editar preserva a página
    Given que existem 25 tarefas pendentes com o prefixo "Tarefa"
    And eu acesso a página principal com o filtro "todas" na página 2
    When eu altero o título da tarefa "Tarefa 22" para "Editada"
    Then sou redirecionado para "/?filtro=todas&pagina=2"
    And a lista exibe a tarefa "Editada"

  @US-009.CA-07
  Scenario: Erro na edição mantém a página
    Given que existem 25 tarefas pendentes com o prefixo "Tarefa"
    And eu acesso a página principal com o filtro "todas" na página 2
    When eu altero o título da tarefa "Tarefa 22" para "   "
    Then a resposta tem status 400
    And o formulário de edição mantém o filtro "todas" e a página 2

  @US-009.CA-07
  Scenario: Excluir preserva a página
    Given que existem 25 tarefas pendentes com o prefixo "Tarefa"
    And eu acesso a página principal com o filtro "todas" na página 2
    When eu aciono "Excluir" na tarefa "Tarefa 21"
    Then sou redirecionado para "/?filtro=todas&pagina=2"
    And a lista não exibe a tarefa "Tarefa 21"
    And a paginação exibe "Página 2 de 2"

  @US-009.CA-07
  Scenario: Página extinta após excluir mostra a última válida
    Given que existem 21 tarefas pendentes com o prefixo "Tarefa"
    And eu acesso a página principal com o filtro "todas" na página 2
    When eu aciono "Excluir" na tarefa "Tarefa 21"
    Then sou redirecionado para "/?filtro=todas&pagina=2"
    And a lista exibe 20 tarefas
    And a paginação não é exibida

  @US-009.CA-07
  Scenario: Limpar concluídas preserva a página
    Given que existem 45 tarefas pendentes com o prefixo "Tarefa"
    And que existem 2 tarefas concluídas com o prefixo "Feita"
    And eu acesso a página principal com o filtro "todas" na página 2
    When eu limpo as tarefas concluídas
    Then sou redirecionado para "/?filtro=todas&pagina=2"
    And a paginação exibe "Página 2 de 3"
