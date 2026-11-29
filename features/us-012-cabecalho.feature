@US-012
Feature: Cabeçalho com data e título do filtro

  @US-012.CA-04
  Scenario: Marca da aplicação fora do título principal
    When eu acesso a página principal
    Then a marca "Tarefas" é exibida fora do título principal

  @US-012.CA-01
  Scenario: Data de hoje por extenso
    Given que hoje é "2026-11-28"
    When eu acesso a página principal
    Then o cabeçalho exibe a data "2026-11-28"
    And a data completa é "Sábado, 28 de novembro"
    And a data curta é "Sábado, 28 nov"

  @US-012.CA-02
  Scenario: Dia sem zero à esquerda e mês em pt-BR
    Given que hoje é "2026-03-02"
    When eu acesso a página principal
    Then o cabeçalho exibe a data "2026-03-02"
    And a data completa é "Segunda-feira, 2 de março"
    And a data curta é "Segunda-feira, 2 mar"

  @US-012.CA-02
  Scenario Outline: Nomes dos dias da semana em pt-BR
    Given que hoje é "<data>"
    When eu acesso a página principal
    Then a data completa é "<completa>"
    And a data curta é "<curta>"

    Examples:
      | data       | completa                     | curta                |
      | 2026-11-22 | Domingo, 22 de novembro      | Domingo, 22 nov      |
      | 2026-11-24 | Terça-feira, 24 de novembro  | Terça-feira, 24 nov  |
      | 2026-11-25 | Quarta-feira, 25 de novembro | Quarta-feira, 25 nov |
      | 2026-11-26 | Quinta-feira, 26 de novembro | Quinta-feira, 26 nov |
      | 2026-11-27 | Sexta-feira, 27 de novembro  | Sexta-feira, 27 nov  |
      | 2026-12-31 | Quinta-feira, 31 de dezembro | Quinta-feira, 31 dez |
      | 2026-01-05 | Segunda-feira, 5 de janeiro  | Segunda-feira, 5 jan |

  @US-012.CA-03
  Scenario Outline: Título segue o filtro
    When eu acesso a página principal com o filtro "<filtro>"
    Then o título principal é "<titulo>"

    Examples:
      | filtro     | titulo             |
      | todas      | Todas as tarefas   |
      | pendentes  | Tarefas pendentes  |
      | concluidas | Tarefas concluídas |
      | xyz        | Todas as tarefas   |

  @US-012.CA-03
  Scenario: Título sem filtro
    When eu acesso a página principal
    Then o título principal é "Todas as tarefas"
