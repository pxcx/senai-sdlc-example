---
id: "0018"
title: "Cobertura BDD: nomes de meses e locale, edição com id não numérico, criação e limpeza conferidas no banco"
depends_on: []
covers: [US-012.CA-02, US-004.CA-04, US-001.CA-01, US-008.CA-03]
---

# [0018] Cobertura BDD: nomes de meses e locale, edição com id não numérico, criação e limpeza conferidas no banco

## Contexto

Fecha as recomendações 1 a 4 da validação de 2026-11-29. Faltam: meses além de novembro, março, dezembro e janeiro, e a independência do `locale` (US-012.CA-02); o POST em `/tarefas/abc/editar` (US-004.CA-04); a conferência no banco de que a tarefa criada fica pendente (US-001.CA-01); e, com filtro ativo, a conferência de que as concluídas saem e "Fica" permanece (US-008.CA-03). O código de produção já deve atender a esses cenários. Se algum falhar, corrija o código de produção sem mudar o cenário.

## Cenários BDD

Só os cenários novos ou alterados. Os demais cenários dos arquivos continuam iguais.

```gherkin
@US-012
Feature: Cabeçalho com data e título do filtro

  @US-012.CA-02
  Scenario Outline: Nomes dos meses em pt-BR
    Given que hoje é "<data>"
    When eu acesso a página principal
    Then a data completa é "<completa>"
    And a data curta é "<curta>"

    Examples:
      | data       | completa                      | curta                |
      | 2026-02-10 | Terça-feira, 10 de fevereiro  | Terça-feira, 10 fev  |
      | 2026-04-10 | Sexta-feira, 10 de abril      | Sexta-feira, 10 abr  |
      | 2026-05-10 | Domingo, 10 de maio           | Domingo, 10 mai      |
      | 2026-06-10 | Quarta-feira, 10 de junho     | Quarta-feira, 10 jun |
      | 2026-07-10 | Sexta-feira, 10 de julho      | Sexta-feira, 10 jul  |
      | 2026-08-10 | Segunda-feira, 10 de agosto   | Segunda-feira, 10 ago |
      | 2026-09-10 | Quinta-feira, 10 de setembro  | Quinta-feira, 10 set |
      | 2026-10-10 | Sábado, 10 de outubro         | Sábado, 10 out       |

  @US-012.CA-02
  Scenario: Nomes independem do locale do sistema
    Given que o locale de datas do sistema não é pt-BR
    And que hoje é "2026-11-28"
    When eu acesso a página principal
    Then a data completa é "Sábado, 28 de novembro"
    And a data curta é "Sábado, 28 nov"
```

```gherkin
@US-004
Feature: Editar título da tarefa

  @US-004.CA-04
  Scenario: Salvar edição com id não numérico
    When eu envio um POST para "/tarefas/abc/editar"
    Then a resposta tem status 404
    And a página exibe a mensagem "Tarefa não encontrada."
```

```gherkin
@US-001
Feature: Criar tarefa

  @US-001.CA-01
  Scenario: Criação com título válido
    Given que não existem tarefas
    When eu crio a tarefa "Comprar leite"
    Then sou redirecionado para "/?filtro=todas"
    And a lista exibe a tarefa "Comprar leite"
    And a tarefa "Comprar leite" é exibida como pendente
    And a tarefa "Comprar leite" está salva no banco como pendente
```

```gherkin
@US-008
Feature: Limpar concluídas

  @US-008.CA-03
  Scenario: Remoção em lote preserva o filtro
    Given que existe a tarefa pendente "Fica"
    And que existe a tarefa concluída "Sai"
    And eu acesso a página principal com o filtro "pendentes"
    When eu limpo as tarefas concluídas
    Then sou redirecionado para "/?filtro=pendentes"
    And a lista exibe as tarefas, nesta ordem:
      | titulo |
      | Fica   |
    And a tarefa "Fica" é exibida como pendente
    And a tarefa "Fica" está salva no banco como pendente
    And o banco não contém tarefa com título "Sai"
```

## Arquivos a criar ou alterar

| Arquivo | Ação | Motivo |
|---|---|---|
| `features/us-012-cabecalho.feature` | alterar | Esquema de meses e cenário de locale |
| `features/us-004-editar-titulo-da-tarefa.feature` | alterar | POST com id não numérico |
| `features/us-001-criar-tarefa.feature` | alterar | Passo de conferência no banco no cenário principal |
| `features/us-008-limpar-concluidas.feature` | alterar | Cenário de filtro preservado confere a remoção e a permanência |
| `features/steps/interface_steps.py` | alterar | Passo `que o locale de datas do sistema não é pt-BR` |
| `features/steps/tarefas_steps.py` | alterar | Passo `a tarefa "{titulo}" está salva no banco como pendente` |

## Passos de implementação

1. Em `features/us-012-cabecalho.feature`, acrescentar depois do `Scenario Outline: Nomes dos dias da semana em pt-BR` o `Scenario Outline: Nomes dos meses em pt-BR` e o `Scenario: Nomes independem do locale do sistema`, exatamente como acima.
2. Em `features/steps/interface_steps.py`, adicionar `import locale` e o passo abaixo. O módulo já importa `date` e `given`; confira:
   ```python
   @given("que o locale de datas do sistema não é pt-BR")
   def locale_nao_pt_br(context):
       anterior = locale.setlocale(locale.LC_TIME)
       context.add_cleanup(locale.setlocale, locale.LC_TIME, anterior)
       for nome in ("en_US.UTF-8", "en_US", "C"):
           try:
               locale.setlocale(locale.LC_TIME, nome)
               break
           except locale.Error:
               continue
       assert date(2026, 11, 28).strftime("%A") != "Sábado", "locale do sistema já está em pt-BR"
   ```
   O `add_cleanup` vem antes da troca para que o locale seja restaurado mesmo se o passo falhar.
3. Em `features/us-004-editar-titulo-da-tarefa.feature`, acrescentar `Scenario: Salvar edição com id não numérico` logo depois do cenário `Id não numérico`. Os passos já existem. `eu envio um POST para` envia um `csrf_token` válido, então o 404 vem do roteamento e não do CSRF.
4. Em `features/steps/tarefas_steps.py`, logo depois de `titulo_salvo`, adicionar:
   ```python
   @then('a tarefa "{titulo}" está salva no banco como pendente')
   def tarefa_salva_pendente(context, titulo):
       linhas = consultar_banco(
           context, "SELECT concluida FROM tarefas WHERE titulo = ?", (titulo,)
       )
       assert linhas == [(0,)], linhas
   ```
5. Em `features/us-001-criar-tarefa.feature`, acrescentar ao fim do cenário `Criação com título válido` a linha `And a tarefa "Comprar leite" está salva no banco como pendente`.
6. Em `features/us-008-limpar-concluidas.feature`, substituir o cenário `Remoção em lote preserva o filtro` pela versão acima. A tag `@US-008.CA-03` não muda.
7. Rodar a Definição de pronto.

## ADRs aplicáveis

- ADR-0004: passos em pt-BR, tags `@US-XXX`/`@US-XXX.CA-YY`, CSRF habilitado.
- ADR-0007: acesso direto ao banco só por `consultar_banco` (`features/steps/apoio.py`), com SQL parametrizado.
- ADR-0012: os nomes vêm das tabelas próprias do serviço, nunca do `locale`.

## Definição de pronto

- [ ] `uv run behave --tags=@US-012.CA-02`, `uv run behave --tags=@US-004.CA-04`, `uv run behave --tags=@US-001.CA-01` e `uv run behave --tags=@US-008.CA-03` passando
- [ ] Suíte BDD completa passando (`uv run behave`)
- [ ] `uv run pytest` passando
- [ ] `uv run ruff check . && uv run ruff format --check .` sem erros
- [ ] O locale `LC_TIME` é restaurado após o cenário (a suíte completa passa em qualquer ordem)
- [ ] Nenhuma violação das ADRs listadas
