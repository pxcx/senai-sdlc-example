---
id: "0010"
title: "Cobertura BDD: filtro preservado, fronteiras e ids não numéricos"
depends_on: ["0009"]
covers: [US-001.CA-01, US-001.CA-06, US-002.CA-03, US-003.CA-03, US-004.CA-02, US-004.CA-03, US-004.CA-04, US-004.CA-05, US-005.CA-02, US-005.CA-03, US-008.CA-03]
---

# [0010] Cobertura BDD: filtro preservado, fronteiras e ids não numéricos

## Contexto

Fecha as lacunas de cobertura apontadas pela validação de 2026-11-28 (recomendações 1 a 6). Os cenários novos cobrem: filtro preservado ao criar, editar, excluir e limpar; lista vazia por filtro; títulos de 1 e 200 caracteres e título `""` na edição; id não numérico ao alternar e ao excluir. O cenário "Remoção em lote preserva o filtro" muda de tag, de `@US-008.CA-01` para `@US-008.CA-03`. O código de produção já deve atender a esses cenários. Se algum falhar, corrija o código de produção sem mudar o cenário. US-004.CA-04 teve só o texto ajustado e o cenário "Id não numérico" já existe.

## Cenários BDD

> Acrescente cada cenário ao final do arquivo `.feature` indicado, sem alterar os cenários existentes (a única exceção é o retag de US-008).

`features/us-001-criar-tarefa.feature`:

```gherkin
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
```

`features/us-002-listar-tarefas.feature`:

```gherkin
  @US-002.CA-03
  Scenario: Lista vazia pelo filtro ativo
    Given que existe a tarefa pendente "Só pendente"
    When eu acesso a página principal com o filtro "concluidas"
    Then a página exibe a mensagem "Nenhuma tarefa por aqui."
    And a lista exibe 0 tarefas
    And o formulário de nova tarefa está disponível
```

`features/us-003-concluir-e-reabrir-tarefa.feature`:

```gherkin
  @US-003.CA-03
  Scenario: Id não numérico
    Given que não existem tarefas
    When eu envio um POST para "/tarefas/abc/alternar"
    Then a resposta tem status 404
    And a página exibe a mensagem "Tarefa não encontrada."
```

`features/us-004-editar-titulo-da-tarefa.feature`:

```gherkin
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
```

`features/us-005-excluir-tarefa.feature`:

```gherkin
  @US-005.CA-02
  Scenario: Id não numérico
    Given que não existem tarefas
    When eu envio um POST para "/tarefas/abc/excluir"
    Then a resposta tem status 404
    And a página exibe a mensagem "Tarefa não encontrada."

  @US-005.CA-03
  Scenario: Filtro preservado
    Given que existe a tarefa pendente "Descartável"
    And eu acesso a página principal com o filtro "pendentes"
    When eu aciono "Excluir" na tarefa "Descartável"
    Then sou redirecionado para "/?filtro=pendentes"
    And a lista não exibe a tarefa "Descartável"
```

`features/us-008-limpar-concluidas.feature` (só troca a tag do cenário existente; os passos continuam os mesmos):

```gherkin
  @US-008.CA-03
  Scenario: Remoção em lote preserva o filtro
    Given que existe a tarefa pendente "Fica"
    And que existe a tarefa concluída "Sai"
    And eu acesso a página principal com o filtro "pendentes"
    When eu limpo as tarefas concluídas
    Then sou redirecionado para "/?filtro=pendentes"
```

## Arquivos a criar ou alterar

| Arquivo | Ação | Motivo |
|---|---|---|
| `features/us-001-criar-tarefa.feature` | alterar | Cenários US-001.CA-01 (1 caractere) e US-001.CA-06 |
| `features/us-002-listar-tarefas.feature` | alterar | Cenário US-002.CA-03 por filtro |
| `features/us-003-concluir-e-reabrir-tarefa.feature` | alterar | Cenário US-003.CA-03 com id não numérico |
| `features/us-004-editar-titulo-da-tarefa.feature` | alterar | Cenários US-004.CA-02, CA-03 e CA-05 |
| `features/us-005-excluir-tarefa.feature` | alterar | Cenários US-005.CA-02 (não numérico) e US-005.CA-03 |
| `features/us-008-limpar-concluidas.feature` | alterar | Retag `@US-008.CA-01` → `@US-008.CA-03` |
| `features/steps/tarefas_steps.py` | alterar | Dois steps novos |

## Passos de implementação

1. Em `features/steps/tarefas_steps.py`, adicionar:
   - `@when('eu altero o título da tarefa "{titulo}" para um título vazio')`, que chama `salvar_edicao(context, titulo, "")`. Este step é necessário porque o padrão `"{novo}"` do parse não casa com string vazia.
   - `@then("o título salvo no banco tem {n:d} caracteres")`, que lê `consultar_banco(context, "SELECT titulo FROM tarefas")`, exige exatamente 1 linha e verifica `len(linhas[0][0]) == n`, com mensagem de erro que mostre o tamanho obtido.
2. Acrescentar os cenários acima aos `.feature` indicados, mantendo a indentação de 2 espaços dos arquivos existentes.
3. Em `features/us-008-limpar-concluidas.feature`, trocar só a linha de tag do cenário "Remoção em lote preserva o filtro" para `@US-008.CA-03`.
4. Rodar cada tag nova (ver Definição de pronto). Os cenários com id não numérico usam o step existente `eu envio um POST para`, que já envia um `csrf_token` válido, então o resultado esperado é 404 e não o 400 do CSRF. Se algum deles responder 400, verifique a ordem entre CSRF e roteamento (com rota inexistente, `request.endpoint` é `None` e o Flask-WTF não valida) e corrija o código de produção, sem desabilitar o CSRF.
5. Se qualquer outro cenário falhar, corrija o código em `src/todo/` sem mudar o cenário, e registre a correção na descrição do PR.

## ADRs aplicáveis

- ADR-0004: steps usam o test client e seletores estáveis; o CSRF continua habilitado.
- ADR-0006: os POSTs dos steps enviam `csrf_token` válido.
- ADR-0007: verificação de persistência via `consultar_banco` em `features/steps/apoio.py`.

## Definição de pronto

- [ ] `uv run behave --tags=@US-001.CA-01`, `--tags=@US-001.CA-06`, `--tags=@US-002.CA-03`, `--tags=@US-003.CA-03`, `--tags=@US-004.CA-02`, `--tags=@US-004.CA-03`, `--tags=@US-004.CA-04`, `--tags=@US-004.CA-05`, `--tags=@US-005.CA-02`, `--tags=@US-005.CA-03` e `--tags=@US-008.CA-03` passando (formato `uv run behave --tags={tag}`)
- [ ] `uv run behave --tags=@US-008.CA-01` executa só "Remoção em lote" (o cenário retagueado não aparece mais)
- [ ] Suite BDD completa passando (`uv run behave`)
- [ ] `uv run pytest` passando
- [ ] `uv run ruff check . && uv run ruff format --check .` sem erros
- [ ] Nenhuma violação das ADRs listadas
