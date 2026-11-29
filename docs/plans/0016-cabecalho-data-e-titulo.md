---
id: "0016"
title: "Cabeçalho com data de hoje e título por filtro"
depends_on: ["0014"]
covers: [US-012.CA-01, US-012.CA-02, US-012.CA-03]
---

# [0016] Cabeçalho com data de hoje e título por filtro

## Contexto

Entrega a US-012.CA-01 a CA-03 (RF-016, ADR-0012). O cabeçalho passa a mostrar a data de hoje em pt-BR, completa no desktop e curta no mobile, dentro de `<time datetime>`. O `h1` passa a refletir o filtro ativo. A data vem de `app.config["HOJE"]`, injetável nos testes. A formatação usa tabelas próprias, sem `locale`.

## Cenários BDD

> Acrescentar em `features/us-012-cabecalho.feature`, criado no 0014. O ambiente de teste fixa hoje em 2026-11-28 por padrão.

```gherkin
@US-012
Feature: Cabeçalho com data e título do filtro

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
      | data       | completa                     | curta                  |
      | 2026-11-22 | Domingo, 22 de novembro      | Domingo, 22 nov        |
      | 2026-11-24 | Terça-feira, 24 de novembro  | Terça-feira, 24 nov    |
      | 2026-11-25 | Quarta-feira, 25 de novembro | Quarta-feira, 25 nov   |
      | 2026-11-26 | Quinta-feira, 26 de novembro | Quinta-feira, 26 nov   |
      | 2026-11-27 | Sexta-feira, 27 de novembro  | Sexta-feira, 27 nov    |
      | 2026-12-31 | Quinta-feira, 31 de dezembro | Quinta-feira, 31 dez   |
      | 2026-01-05 | Segunda-feira, 5 de janeiro  | Segunda-feira, 5 jan   |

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
```

## Arquivos a criar ou alterar

| Arquivo | Ação | Motivo |
|---|---|---|
| `src/todo/__init__.py` | alterar | Padrão `HOJE=datetime.date.today` em `from_mapping` |
| `src/todo/service.py` | alterar | Tabelas pt-BR, `formatar_data`, `hoje()`, `titulo_do_filtro` |
| `src/todo/web.py` | alterar | Passar `data_hoje` e `titulo_pagina` para `index.html` |
| `src/todo/templates/index.html` | alterar | `<time>` com as duas formas; `h1` dinâmico |
| `src/todo/static/css/app.css` | alterar | `.data-curta` escondida no desktop, `.data-completa` escondida no mobile; estilo da data |
| `features/steps/apoio.py` | alterar | `HOJE_PADRAO` e `config_teste(db_path)` |
| `features/environment.py` | alterar | `create_app(config_teste(...))` |
| `features/steps/tarefas_steps.py` | alterar | `reiniciar_aplicacao` usa `config_teste` |
| `features/steps/interface_steps.py` | alterar | Steps de data e título |
| `features/us-012-cabecalho.feature` | alterar | Cenários acima |
| `tests/conftest.py` | alterar | Fixture `app` com `HOJE` fixo |
| `tests/test_service.py`, `tests/test_app.py` | alterar | Testes da formatação e do padrão de `HOJE` |

## Passos de implementação

1. **`service.py`:** importar `from datetime import date` e `from flask import current_app`.
   - **Tabelas:**
     - `DIAS_DA_SEMANA = ("Segunda-feira", "Terça-feira", "Quarta-feira", "Quinta-feira", "Sexta-feira", "Sábado", "Domingo")`, indexada por `date.weekday()`;
     - `MESES = ("janeiro", "fevereiro", "março", "abril", "maio", "junho", "julho", "agosto", "setembro", "outubro", "novembro", "dezembro")`;
     - `MESES_CURTOS = ("jan", "fev", "mar", "abr", "mai", "jun", "jul", "ago", "set", "out", "nov", "dez")`;
     - `TITULOS_FILTRO = {"todas": "Todas as tarefas", "pendentes": "Tarefas pendentes", "concluidas": "Tarefas concluídas"}`.
   - **Funções:**
     - `formatar_data(data: date) -> dict[str, str]`: retorna `{"iso": data.isoformat(), "completa": f"{dia}, {data.day} de {MESES[data.month - 1]}", "curta": f"{dia}, {data.day} {MESES_CURTOS[data.month - 1]}"}`;
     - `hoje() -> date`: retorna `current_app.config["HOJE"]()`;
     - `titulo_do_filtro(filtro) -> str`: retorna `TITULOS_FILTRO[normalizar_filtro(filtro)]`.
   - Não usar `locale` nem `strftime`.
2. **`create_app`:** `import datetime` e `HOJE=datetime.date.today` em `from_mapping`, antes de `config.update`, para que o teste possa sobrescrever.
3. **`web._renderizar_inicio`:** passar `data_hoje=service.formatar_data(service.hoje())` e `titulo_pagina=service.titulo_do_filtro(filtro)`.
4. **`index.html`:** `header.cabecalho` passa a ser:
   ```html
   <header class="cabecalho">
     <div class="cabecalho-textos">
       <time datetime="{{ data_hoje.iso }}"><span class="data-completa">{{ data_hoje.completa }}</span><span class="data-curta">{{ data_hoje.curta }}</span></time>
       <h1>{{ titulo_pagina }}</h1>
     </div>
     <span class="progresso-compacto">…</span>   {# mantém, se o 0015 já tiver sido feito #}
   </header>
   ```
   Se o 0015 ainda não tiver sido mergeado, não criar `.progresso-compacto`.
5. **`app.css`:** `time` com cor `--texto-secundario` e tamanho menor. `.data-curta { display:none }` dentro da media query do desktop e `.data-completa { display:none }` fora dela.
6. **Testes:**
   - **`apoio.py`:** `HOJE_PADRAO = date(2026, 11, 28)` e `config_teste(db_path)`, que retorna `{"TODO_DB_PATH": db_path, "TESTING": True, "HOJE": lambda: HOJE_PADRAO}`.
   - **`environment.py`:** usa `create_app(config_teste(context.db_path))`. O import de `apoio` exige `features/steps` no caminho; se o import falhar no `environment.py`, mova `HOJE_PADRAO` e `config_teste` para o próprio `environment.py` e importe de lá no step.
   - **`reiniciar_aplicacao`** em `tarefas_steps.py:` também usa `config_teste`.
   - **`tests/conftest.py`:** a fixture `app` acrescenta `"HOJE": lambda: date(2026, 11, 28)`.
7. **`interface_steps.py`:**
   - `que hoje é "{data}"`: `dia = date.fromisoformat(data)` e `context.app.config["HOJE"] = lambda: dia`;
   - `o cabeçalho exibe a data "{iso}"`: existe `header.cabecalho time[datetime="{iso}"]`;
   - `a data completa é "{texto}"`: `time .data-completa`;
   - `a data curta é "{texto}"`: `time .data-curta`;
   - `o título principal é "{texto}"`: exatamente um `h1`, com texto `strip` igual.
8. **`tests/test_service.py`:**
   - `test_formatar_data_dias_da_semana`, parametrizado de 2026-11-23 (segunda) a 2026-11-29 (domingo);
   - `test_formatar_data_meses`, parametrizado com o dia 1 de cada mês de 2026, conferindo `completa` e `curta`;
   - `test_titulo_do_filtro` (incluindo `"xyz"` e `None`).
   
   **`tests/test_app.py`:** `test_hoje_padrao` com `create_app({"TODO_DB_PATH": ...}).config["HOJE"] is datetime.date.today`.
9. O cenário de US-012.CA-04 (marca fora do `h1`) continua verde.

## ADRs aplicáveis

- ADR-0012: relógio injetável via `app.config["HOJE"]`; nomes pt-BR próprios, sem `locale`.
- ADR-0010: um único DOM; `.data-completa` e `.data-curta` alternadas só por CSS.
- ADR-0004: `h1` e `time` passam a ser seletores estáveis.

## Definição de pronto

- [ ] Cenários passando: `uv run behave --tags=@US-012`
- [ ] Suite BDD completa passando (`uv run behave`)
- [ ] `uv run pytest` passando
- [ ] Lint limpo (`uv run ruff check . && uv run ruff format --check .`)
- [ ] Nenhuma violação das ADRs listadas; `grep -n "locale\|strftime" src/todo` vazio
