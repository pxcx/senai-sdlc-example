---
id: "0013"
title: "Página preservada nas ações de escrita"
depends_on: ["0012"]
covers: [US-009.CA-06, US-009.CA-07]
---

# [0013] Página preservada nas ações de escrita

## Contexto

Completa a US-009 e o RF-010 alterado. A criação passa a redirecionar para a última página do filtro ativo, calculada depois do insert. Concluir/reabrir, editar, excluir e limpar concluídas passam a voltar para a página em que o usuário estava. Para isso, todos os formulários e o link "Editar" carregam `pagina`, e a página de edição repassa esse valor, inclusive ao re-renderizar com erro 400. Se a página deixar de existir depois da ação, o `GET /` já mostra a última página válida (plano 0012).

## Cenários BDD

> Acrescente os cenários ao final de `features/us-009-paginar-listagem.feature`.

```gherkin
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
```

## Arquivos a criar ou alterar

| Arquivo | Ação | Motivo |
|---|---|---|
| `src/todo/web.py` | alterar | `_parametros_inicio`, `url_edicao`; `pagina` em todos os redirects e na edição |
| `src/todo/templates/index.html` | alterar | Campo oculto `pagina` nos 4 formulários; link "Editar" com `pagina` |
| `src/todo/templates/editar.html` | alterar | Campo oculto `pagina`; "Cancelar" com `pagina` |
| `features/us-009-paginar-listagem.feature` | alterar | Cenários CA-06 e CA-07 |
| `features/steps/comum_steps.py` | alterar | Step de acesso com filtro e página |
| `features/steps/tarefas_steps.py` | alterar | Step do formulário de edição |

## Passos de implementação

1. **Web** (`src/todo/web.py`):
   - Extrair o montador de parâmetros e criar o helper de edição:
     ```python
     def _parametros_inicio(filtro, pagina):
         parametros = {"filtro": filtro}
         if pagina > 1:
             parametros["pagina"] = pagina
         return parametros


     @bp.app_template_global()
     def url_inicio(filtro, pagina=1):
         return url_for("web.index", **_parametros_inicio(filtro, pagina))


     @bp.app_template_global()
     def url_edicao(tarefa_id, filtro, pagina=1):
         return url_for("web.editar", tarefa_id=tarefa_id, **_parametros_inicio(filtro, pagina))
     ```
   - `redirecionar_para_inicio(filtro_bruto, pagina=1)` → `redirect(url_inicio(service.normalizar_filtro(filtro_bruto), pagina), code=303)`.
   - `criar()`:
     - sucesso → `return redirecionar_para_inicio(filtro, service.total_paginas(filtro))`, com o total calculado depois de `service.criar_tarefa`;
     - erro 400 → `_renderizar_inicio(filtro, request.form.get("pagina"), erro=..., titulo_digitado=titulo, status=400)`.
   - `alternar`, `excluir` e `limpar_concluidas` → `redirecionar_para_inicio(request.form.get("filtro"), service.normalizar_pagina(request.form.get("pagina")))`.
   - `editar` (GET): `pagina = service.normalizar_pagina(request.args.get("pagina"))` e passar `pagina=pagina` ao `editar.html`.
   - `salvar_edicao` (POST): `pagina = service.normalizar_pagina(request.form.get("pagina"))`. Passar `pagina=pagina` na re-renderização 400 e redirecionar com `redirecionar_para_inicio(filtro, pagina)` no sucesso.
   - O redirect não limita `pagina` ao total. Quem ajusta para a última página válida é o `GET /`, como diz a ADR-0009.
2. **`index.html`**:
   - Nos formulários `#form-nova-tarefa`, `.form-alternar`, `.form-excluir` e `#form-limpar-concluidas`, adicionar logo após o campo oculto `filtro`:
     ```html
     <input type="hidden" name="pagina" value="{{ pagina }}">
     ```
   - Trocar o `href` do link "Editar" por `{{ url_edicao(tarefa.id, filtro, pagina) }}`.
3. **`editar.html`**: adicionar o campo oculto `pagina` (mesmo HTML acima) depois do campo `filtro`. Trocar o link "Cancelar" por `{{ url_inicio(filtro, pagina) }}`.
4. **Steps**:
   - Em `features/steps/comum_steps.py`: `@step('eu acesso a página principal com o filtro "{filtro}" na página {pagina:d}')`, que define `context.url_atual = f"/?filtro={filtro}&pagina={pagina}"` e chama `registrar_resposta(context, context.cliente.get(context.url_atual))`.
   - Em `features/steps/tarefas_steps.py`: `@then('o formulário de edição mantém o filtro "{filtro}" e a página {pagina:d}')`, que verifica em `form#form-editar` os campos ocultos `input[name="filtro"]` com valor `filtro` e `input[name="pagina"]` com valor `str(pagina)`.
5. Acrescentar os cenários acima a `features/us-009-paginar-listagem.feature`.
6. Confirmar que os cenários existentes com `"/?filtro=todas"` e `"/?filtro=pendentes"` continuam passando. Neles `pagina` vale 1 e é omitido.
7. Rodar a Definição de pronto.

## ADRs aplicáveis

- ADR-0009: criação vai para a última página do filtro (após o insert); as demais escritas preservam a `pagina` do formulário; `pagina` omitido quando vale 1.
- ADR-0002: POST-redirect-GET com 303; sem JavaScript.
- ADR-0006: os formulários mantêm o `csrf_token`.
- ADR-0004: seletores estáveis existentes preservados.
- ADR-0008: sem estilo ou script inline.

## Definição de pronto

- [ ] `uv run behave --tags=@US-009.CA-06` e `uv run behave --tags=@US-009.CA-07` passando
- [ ] `uv run behave --tags=@US-009` passando
- [ ] Suite BDD completa passando (`uv run behave`), sem alterar cenários existentes
- [ ] `uv run pytest` passando (inclui RNF-007/RNF-008)
- [ ] `uv run ruff check . && uv run ruff format --check .` sem erros
- [ ] Nenhuma violação das ADRs listadas
