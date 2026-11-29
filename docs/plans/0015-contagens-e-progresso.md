---
id: "0015"
title: "Contagens por filtro e progresso geral"
depends_on: ["0014"]
covers: [US-010.CA-01, US-010.CA-02, US-010.CA-03, US-011.CA-01, US-011.CA-02, US-011.CA-03, US-011.CA-04, US-011.CA-05]
---

# [0015] Contagens por filtro e progresso geral

## Contexto

Entrega as US-010 e US-011 (RF-014, RF-015):
- cada link de filtro mostra a contagem do seu filtro;
- a barra lateral ganha o card "Progresso" com "X de N" e `<progress>`, com o contador de pendentes (US-007) dentro dele;
- o cabeçalho mostra o selo compacto "X/N" do mobile.

Os valores consideram todas as tarefas e independem do filtro e da página. Reaproveitam as duas consultas `COUNT` que já existem (`contar_pendentes` e `contar_concluidas`), sem nova consulta e sem carregar a tabela (RNF-007, RNF-014).

## Cenários BDD

> Arquivos novos: `features/us-010-contagens-por-filtro.feature` e `features/us-011-progresso-geral.feature`.

```gherkin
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
```

```gherkin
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
```

## Arquivos a criar ou alterar

| Arquivo | Ação | Motivo |
|---|---|---|
| `src/todo/service.py` | alterar | `contagens_por_filtro()` e `progresso(contagens)` |
| `src/todo/web.py` | alterar | `_renderizar_inicio` passa `contagens` e `progresso` |
| `src/todo/templates/index.html` | alterar | `.contagem` nos filtros, `section.progresso`, `.progresso-compacto` no cabeçalho |
| `src/todo/static/css/app.css` | alterar | Estilo das contagens, do card e do `<progress>`, e do selo compacto; visibilidade por layout |
| `features/steps/interface_steps.py` | alterar | Steps de contagem e progresso |
| `features/us-010-contagens-por-filtro.feature`, `features/us-011-progresso-geral.feature` | criar | Cenários acima |
| `tests/test_service.py` | alterar | Testes unitários das funções novas |

## Passos de implementação

1. **`service.py`.**
   - `contagens_por_filtro() -> dict[str, int]`: chama `contar_pendentes()` e `contar_concluidas()` uma vez cada e retorna `{"todas": p + c, "pendentes": p, "concluidas": c}`.
   - `progresso(contagens) -> dict[str, int]`: retorna `{"concluidas": c, "total": t, "maximo": max(t, 1)}`, sem consultar o banco.
2. **`web._renderizar_inicio`:** `contagens = service.contagens_por_filtro()`. Passar `contagens=contagens`, `progresso=service.progresso(contagens)`, `pendentes=contagens["pendentes"]` e `concluidas=contagens["concluidas"]`, e remover as chamadas diretas a `contar_pendentes` e `contar_concluidas`. O número de consultas por `GET /` não muda.
3. **`index.html`.**
   - **Filtros:** em cada link, depois de `.rotulo`, acrescentar `<span class="contagem">{{ contagens[valor] }}</span>`.
   - **Bloco `lateral`, depois de `nav.filtros`:** substituir o `p.contador` solto por:
     ```html
     <section class="progresso" aria-labelledby="progresso-rotulo">
       <span class="progresso-rotulo" id="progresso-rotulo">Progresso</span>
       <span class="progresso-valor">{{ progresso.concluidas }} de {{ progresso.total }}</span>
       <progress value="{{ progresso.concluidas }}" max="{{ progresso.maximo }}" aria-labelledby="progresso-rotulo"></progress>
       <p class="contador">…texto atual da US-007…</p>
     </section>
     ```
   - **Cabeçalho:** em `header.cabecalho`, depois do `h1`, acrescentar `<span class="progresso-compacto">{{ progresso.concluidas }}/{{ progresso.total }}</span>`.
4. **`app.css`.**
   - **Contagem:** `.contagem` com `--fonte-titulo`, alinhada à direita no link do desktop e `display:none` no mobile.
   - **Progresso no mobile:** `.progresso` com `display:none` (remover a regra do 0014 que escondia `.lateral .contador`, que agora fica dentro do card) e `.progresso-compacto` visível como selo.
   - **Progresso no desktop:** `.progresso` como card ao fim da barra lateral e `.progresso-compacto` com `display:none`.
   - **`<progress>`:** `appearance:none; -webkit-appearance:none; width:100%; height:8px; border:0; border-radius:999px; background:var(--borda)`, com `::-webkit-progress-bar { background:var(--borda); border-radius:999px }`, `::-webkit-progress-value { background:var(--destaque); border-radius:999px }` e `::-moz-progress-bar { background:var(--destaque); border-radius:999px }`.
5. **`interface_steps.py`:** novos steps.
   - `o link de filtro "{rotulo}" exibe a contagem {n:d}`: localizar o `a.filtro` pelo `.rotulo`; o `.contagem` tem texto (`strip`) `== str(n)`.
   - `o bloco de progresso tem o rótulo "{texto}"`: texto de `.progresso .progresso-rotulo`.
   - `o bloco de progresso exibe "{texto}"`: `.progresso .progresso-valor`, com espaços normalizados.
   - `a barra de progresso tem value "{v}" e max "{m}"`: `.progresso progress` com os atributos `value` e `max` iguais.
   - `o resumo compacto do progresso exibe "{texto}"`: `.progresso-compacto`.
   - `o contador de pendentes está dentro do bloco de progresso`: `select_one(".progresso p.contador")` não é `None` e há só um `p.contador` na página.
6. **`tests/test_service.py`:** `test_contagens_por_filtro(app)` insere 2 pendentes e 1 concluída e verifica o dicionário, dentro de `app.app_context()`, como nos testes existentes. `test_progresso` é parametrizado com `{"todas":7,"pendentes":4,"concluidas":3}` → `{"concluidas":3,"total":7,"maximo":7}` e com zeros → `maximo` 1.
7. Criar as features e rodar a suíte completa. Os cenários da US-007 precisam continuar verdes.

## ADRs aplicáveis

- ADR-0003 / ADR-0009: as contagens usam `COUNT(*)`; nenhuma consulta carrega a tabela inteira.
- ADR-0004: `p.contador` mantém seletor e texto.
- ADR-0008 / ADR-0010: barra via `<progress>`, nunca `div` com `width` inline; elementos de um só layout escondidos por CSS.

## Definição de pronto

- [ ] Cenários passando: `uv run behave --tags=@US-010` e `uv run behave --tags=@US-011`
- [ ] Suite BDD completa passando (`uv run behave`)
- [ ] `uv run pytest` passando, incluindo `tests/test_performance.py` (RNF-007)
- [ ] Lint limpo (`uv run ruff check . && uv run ruff format --check .`)
- [ ] Nenhuma violação das ADRs listadas; `GET /` continua com as mesmas consultas `COUNT` (lista, total do filtro, pendentes, concluídas)
