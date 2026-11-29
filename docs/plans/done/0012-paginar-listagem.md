---
id: "0012"
title: "Paginar listagem"
depends_on: ["0009", "0010"]
covers: [US-009.CA-01, US-009.CA-02, US-009.CA-03, US-009.CA-04, US-009.CA-05]
---

# [0012] Paginar listagem

## Contexto

Entrega a leitura paginada da US-009 (RF-013, RNF-014, ADR-0009):
- 20 tarefas por página via `?pagina=N`;
- texto "Página X de Y" e links "Anterior"/"Próxima" que preservam o filtro;
- valores inválidos de `pagina` ajustados para a página 1 ou para a última;
- paginação calculada só sobre o filtro ativo;
- contador de pendentes que não depende da página.

As ações de escrita ainda não carregam a página e continuam redirecionando para a página 1. A preservação da página nessas ações fica para o plano 0013.

## Cenários BDD

> Arquivo novo: `features/us-009-paginar-listagem.feature`.

```gherkin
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
```

## Arquivos a criar ou alterar

| Arquivo | Ação | Motivo |
|---|---|---|
| `src/todo/repository.py` | alterar | `LIMIT ? OFFSET ?` em `listar_tarefas`; `contar_tarefas` |
| `src/todo/service.py` | alterar | `TAMANHO_PAGINA`, `contar_tarefas`, `calcular_total_paginas`, `total_paginas`, `normalizar_pagina`, `listar_tarefas(filtro, pagina)` |
| `src/todo/web.py` | alterar | `url_inicio` (template global), `_renderizar_inicio` paginado |
| `src/todo/templates/index.html` | alterar | Bloco `nav.paginacao` |
| `features/us-009-paginar-listagem.feature` | criar | Cenários acima |
| `features/steps/apoio.py` | alterar | `inserir_tarefas` (ADR-0007) |
| `features/steps/tarefas_steps.py` | alterar | Steps de preparação em massa, ordem da lista, paginação e links de filtro |
| `tests/test_repositorio.py` | alterar | Ajuste de assinatura; testes de `LIMIT`/`OFFSET` e `contar_tarefas` |
| `tests/test_service.py` | alterar | Testes de `normalizar_pagina` e `calcular_total_paginas` |
| `tests/test_performance.py` | alterar | Só o helper `_ids` (nova assinatura do repositório) |

## Passos de implementação

1. **Repositório** (`src/todo/repository.py`):
   - Acrescentar ` LIMIT ? OFFSET ?` ao final de `_SELECT_TAREFAS` e de `_SELECT_TAREFAS_POR_ESTADO`.
   - Nova assinatura `listar_tarefas(concluida: bool | None, *, limite: int, deslocamento: int) -> list[sqlite3.Row]`, com `limite` e `deslocamento` obrigatórios e keyword-only. Parâmetros: `(limite, deslocamento)` sem estado, `(int(concluida), limite, deslocamento)` com estado.
   - Nova função `contar_tarefas(concluida: bool | None) -> int`, com `SELECT COUNT(*) FROM tarefas` (sem estado) ou `SELECT COUNT(*) FROM tarefas WHERE concluida = ?` com `(int(concluida),)`. Use strings fixas, sem f-string.
2. **Serviço** (`src/todo/service.py`): adicionar `import math` e, junto das constantes, `TAMANHO_PAGINA = 20`. Funções:
   ```python
   def contar_tarefas(filtro=None) -> int:
       return repository.contar_tarefas(concluida_do_filtro(filtro))


   def calcular_total_paginas(total_tarefas: int) -> int:
       return max(1, math.ceil(total_tarefas / TAMANHO_PAGINA))


   def total_paginas(filtro=None) -> int:
       return calcular_total_paginas(contar_tarefas(filtro))


   def normalizar_pagina(valor, total_paginas: int | None = None) -> int:
       try:
           pagina = int(valor)
       except (TypeError, ValueError):
           return 1
       pagina = max(pagina, 1)
       if total_paginas is not None:
           pagina = min(pagina, total_paginas)
       return pagina


   def listar_tarefas(filtro=None, pagina: int = 1):
       return repository.listar_tarefas(
           concluida_do_filtro(filtro),
           limite=TAMANHO_PAGINA,
           deslocamento=(pagina - 1) * TAMANHO_PAGINA,
       )
   ```
   O parâmetro `total_paginas` de `normalizar_pagina` tem o mesmo nome da função `total_paginas`. Se o ruff reclamar, renomeie o parâmetro para `ultima`.
3. **Web** (`src/todo/web.py`):
   - Adicionar o helper e registrá-lo como global de template:
     ```python
     @bp.app_template_global()
     def url_inicio(filtro, pagina=1):
         parametros = {"filtro": filtro}
         if pagina > 1:
             parametros["pagina"] = pagina
         return url_for("web.index", **parametros)
     ```
   - `redirecionar_para_inicio(filtro_bruto)` passa a usar `redirect(url_inicio(service.normalizar_filtro(filtro_bruto)), code=303)`. O comportamento não muda e continua indo para a página 1.
   - `_renderizar_inicio(filtro, pagina_bruta=None, *, erro=None, titulo_digitado="", status=200)`:
     - calcular `total = service.total_paginas(filtro)`;
     - calcular `pagina = service.normalizar_pagina(pagina_bruta, total)`;
     - passar ao template `tarefas=service.listar_tarefas(filtro, pagina)`, `pagina=pagina` e `total_paginas=total`, além do que já passava.
   - `index()` passa `request.args.get("pagina")` como `pagina_bruta`. `criar()` não muda neste plano.
4. **Template** (`src/todo/templates/index.html`): entre o bloco `{% if tarefas %}…{% endif %}` e o formulário de limpar concluídas, inserir:
   ```html
   {% if total_paginas > 1 %}
   <nav class="paginacao">
     {% if pagina > 1 %}<a class="pagina-anterior" href="{{ url_inicio(filtro, pagina - 1) }}">Anterior</a>{% endif %}
     <span class="pagina-atual">Página {{ pagina }} de {{ total_paginas }}</span>
     {% if pagina < total_paginas %}<a class="pagina-proxima" href="{{ url_inicio(filtro, pagina + 1) }}">Próxima</a>{% endif %}
   </nav>
   {% endif %}
   ```
   Os links de filtro (`url_for('web.index', filtro=valor)`) continuam sem `pagina`.
5. **Apoio** (`features/steps/apoio.py`): adicionar
   ```python
   def inserir_tarefas(context, titulos, concluida=False):
       with closing(sqlite3.connect(context.db_path)) as conexao:
           conexao.executemany(
               "INSERT INTO tarefas (titulo, concluida) VALUES (?, ?)",
               [(titulo, int(concluida)) for titulo in titulos],
           )
           conexao.commit()
   ```
6. **Steps** (`features/steps/tarefas_steps.py`):
   - `@given('que existem {n:d} tarefas {estado} com o prefixo "{prefixo}"')`: mapear `estado` com `{"pendentes": False, "concluídas": True}` e falhar com `AssertionError` para outro valor. Chamar `inserir_tarefas(context, [f"{prefixo} {i}" for i in range(1, n + 1)], concluida)`.
   - `@then('a lista começa pela tarefa "{titulo}"')` e `@then('a lista termina pela tarefa "{titulo}"')`: pegar os textos de `li.tarefa span.titulo`, exigir lista não vazia e comparar o primeiro ou o último item.
   - `@then('a paginação exibe "{texto}"')`: `.paginacao .pagina-atual` existe e o texto, com espaços normalizados (`" ".join(get_text().split())`), é igual a `texto`.
   - `@then("a paginação não é exibida")`: `context.pagina.select_one(".paginacao") is None`.
   - `@then('o link "{rotulo}" da paginação leva a "{caminho}"')` e `@then('o link "{rotulo}" da paginação não é exibido')`: mapear `{"Anterior": "a.pagina-anterior", "Próxima": "a.pagina-proxima"}`. No primeiro, o link existe, o texto (`strip=True`) é `rotulo` e `href == caminho`. No segundo, o seletor não casa.
   - `@then('o link de filtro "{rotulo}" leva a "{caminho}"')`: entre `nav.filtros a.filtro`, achar o de texto `rotulo` (falhar se não houver) e comparar `href` com `caminho`.
   - Importar `inserir_tarefas` de `apoio`.
7. Criar `features/us-009-paginar-listagem.feature` com os cenários acima.
8. **Testes unitários**:
   - `tests/test_repositorio.py`: atualizar `test_listar_tarefas_por_estado` (do 0009) para passar `limite=20, deslocamento=0`. Adicionar `test_listar_tarefas_limite_e_deslocamento`: inserir 25 tarefas, então `listar_tarefas(None, limite=20, deslocamento=20)` retorna as 5 últimas em ordem de id e `limite=20, deslocamento=0` retorna 20. Adicionar `test_contar_tarefas`: com 2 pendentes e 1 concluída, `contar_tarefas(None) == 3`, `contar_tarefas(False) == 2` e `contar_tarefas(True) == 1`.
   - `tests/test_service.py`: teste parametrizado de `normalizar_pagina` com
     - `(None, 3) → 1`, `("abc", 3) → 1`, `("0", 3) → 1`, `("-3", 3) → 1`, `("1.5", 3) → 1`, `("2", 3) → 2`, `("99", 3) → 3`;
     - sem total: `("7", None) → 7`.

     Teste de `calcular_total_paginas`: `0 → 1`, `1 → 1`, `20 → 1`, `21 → 2`, `40 → 2`, `41 → 3`. Os testes existentes que chamam `service.listar_tarefas()`/`(filtro)` continuam válidos, porque usam menos de 20 tarefas.
   - `tests/test_performance.py`: alterar só o helper `_ids` para `repository.listar_tarefas(None, limite=1000, deslocamento=0)`. `test_listagem_com_1000_tarefas` (RNF-007) não muda.
9. Rodar a Definição de pronto.

## ADRs aplicáveis

- ADR-0009: página fixa de 20; `COUNT(*)` do filtro ativo; `ORDER BY id ASC LIMIT ? OFFSET ?`; links sem JavaScript; `pagina` omitido quando vale 1.
- ADR-0003: SQL fixo e parametrizado (`?` para `concluida`, `limite` e `deslocamento`).
- ADR-0002: rota sem SQL; normalização e cálculo ficam no serviço.
- ADR-0004: seletores estáveis `.paginacao`, `.pagina-atual`, `.pagina-anterior`, `.pagina-proxima`.
- ADR-0007: preparação de massa via `inserir_tarefas` em `features/steps/apoio.py`, com `contextlib.closing`.
- ADR-0008: CSP restritiva, sem estilo inline no bloco novo.

## Definição de pronto

- [ ] `uv run behave --tags=@US-009` passando (CA-01 a CA-05)
- [ ] Suite BDD completa passando (`uv run behave`), sem alterar cenários existentes
- [ ] `uv run pytest` passando, inclusive `test_listagem_com_1000_tarefas` sem alteração
- [ ] `uv run ruff check . && uv run ruff format --check .` sem erros
- [ ] `listar_tarefas` do repositório sempre executa `LIMIT ? OFFSET ?` (RNF-014)
- [ ] Nenhuma violação das ADRs listadas
