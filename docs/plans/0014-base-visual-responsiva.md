---
id: "0014"
title: "Base visual responsiva e acessibilidade estrutural"
depends_on: []
covers: [US-006.CA-04, US-012.CA-04, US-013.CA-01, US-013.CA-04, US-013.CA-05]
---

# [0014] Base visual responsiva e acessibilidade estrutural

## Contexto

Primeiro passo da adoção dos mockups de `docs/mockups/` (ADR-0010, ADR-0011, RNF-015, RNF-016). Cria a folha de estilos única responsiva, as fontes locais e o novo esqueleto de `base.html`. Reestrutura as páginas principal, de edição, 404 e 413 nos layouts desktop (≥ 768 px) e mobile (< 768 px), sem JavaScript e sem mudar a CSP. Entrega a acessibilidade estrutural: `aria-current` no filtro ativo, marca fora do `h1`, `<svg aria-hidden>` e campo de nova tarefa rotulado.

Ficam para planos seguintes: as contagens e o progresso (0015), a data e o título por filtro (0016, o `h1` continua "Tarefas" por enquanto) e os ícones e o menu `popover` das tarefas (0017, os botões das tarefas continuam com texto visível por enquanto). Toda a suíte existente deve continuar verde.

## Cenários BDD

> Acrescentar o cenário de US-006 em `features/us-006-filtrar-tarefas.feature`, que usa o Background já existente. Arquivos novos: `features/us-012-cabecalho.feature` e `features/us-013-interface-responsiva.feature`.

```gherkin
@US-006
Feature: Filtrar tarefas

  @US-006.CA-04
  Scenario: Filtro ativo marcado com aria-current
    When eu acesso a página principal com o filtro "concluidas"
    Then o filtro ativo é "Concluídas"
    And somente o filtro "Concluídas" tem aria-current "page"
```

```gherkin
@US-012
Feature: Cabeçalho com data e título do filtro

  @US-012.CA-04
  Scenario: Marca da aplicação fora do título principal
    When eu acesso a página principal
    Then a marca "Tarefas" é exibida fora do título principal
```

```gherkin
@US-013
Feature: Interface responsiva

  @US-013.CA-01
  Scenario: Página principal preparada para telas pequenas
    Given que existe a tarefa pendente "Ler"
    When eu acesso a página principal
    Then a página tem a meta viewport "width=device-width, initial-scale=1"
    And a página carrega uma folha de estilos de "/static/"
    And a página não tem atributos style, elementos style nem elementos script

  @US-013.CA-01
  Scenario: Página de edição preparada para telas pequenas
    Given que existe a tarefa pendente "Ler"
    When eu abro a edição da tarefa "Ler"
    Then a resposta tem status 200
    And a página tem a meta viewport "width=device-width, initial-scale=1"
    And a página carrega uma folha de estilos de "/static/"
    And a página não tem atributos style, elementos style nem elementos script

  @US-013.CA-01
  Scenario: Página 404 preparada para telas pequenas
    When eu acesso "/tarefas/999/editar"
    Then a resposta tem status 404
    And a página tem a meta viewport "width=device-width, initial-scale=1"
    And a página carrega uma folha de estilos de "/static/"
    And a página não tem atributos style, elementos style nem elementos script

  @US-013.CA-01
  Scenario: Página 413 preparada para telas pequenas
    When eu crio uma tarefa com título de 20000 caracteres
    Then a resposta tem status 413
    And a página tem a meta viewport "width=device-width, initial-scale=1"
    And a página carrega uma folha de estilos de "/static/"
    And a página não tem atributos style, elementos style nem elementos script

  @US-013.CA-04
  Scenario: Ícones decorativos ignorados por leitores de tela
    Given que existe a tarefa pendente "Ler"
    And que existe a tarefa concluída "Pagar"
    When eu acesso a página principal
    Then a página contém ícones svg
    And todo ícone svg da página tem aria-hidden "true"

  @US-013.CA-05
  Scenario: Campo de nova tarefa rotulado
    When eu acesso a página principal
    Then o campo de nova tarefa tem o rótulo "Nova tarefa"
    And o campo de nova tarefa tem o placeholder "O que você precisa fazer?"
```

## Arquivos a criar ou alterar

| Arquivo | Ação | Motivo |
|---|---|---|
| `src/todo/static/css/app.css` | criar | Folha única: `@font-face`, tokens, layout desktop/mobile, componentes, `.visualmente-oculto` |
| `src/todo/static/fonts/inter-latin.woff2` | criar | Inter variável, subconjunto latino (ADR-0011) |
| `src/todo/static/fonts/space-grotesk-latin.woff2` | criar | Space Grotesk variável, subconjunto latino (ADR-0011) |
| `src/todo/static/fonts/OFL.txt` | criar | Licença SIL OFL 1.1 das duas famílias, com origem, versão e data |
| `src/todo/templates/base.html` | alterar | viewport, `<link rel="stylesheet">`, `body` com classe por página, `.app`, `aside.lateral` com `.marca` |
| `src/todo/templates/index.html` | alterar | Novo esqueleto (`lateral` com filtros, `header.cabecalho`, `main.corpo`), `aria-current`, `.rotulo`, campo rotulado com placeholder, botão "Adicionar" com ícone |
| `src/todo/templates/editar.html`, `404.html`, `413.html` | alterar | Conteúdo dentro de `<main class="corpo">`, classes do sistema visual |
| `features/steps/interface_steps.py` | criar | Steps novos de estrutura e acessibilidade |
| `features/steps/tarefas_steps.py` | alterar | Steps de filtro passam a ler `a.filtro .rotulo` |
| `features/us-006-filtrar-tarefas.feature` | alterar | Cenário de `aria-current` |
| `features/us-012-cabecalho.feature`, `features/us-013-interface-responsiva.feature` | criar | Cenários acima |
| `tests/test_recursos_locais.py` | criar | RNF-016 |

## Passos de implementação

1. **Fontes.** Criar `src/todo/static/fonts/` e baixar os arquivos (a rede é necessária; se não houver acesso, pare e avise, sem inventar arquivos):
   - `curl -fsSL -o src/todo/static/fonts/inter-latin.woff2 "https://cdn.jsdelivr.net/fontsource/fonts/inter:vf@latest/latin-wght-normal.woff2"` (cerca de 48 KB)
   - `curl -fsSL -o src/todo/static/fonts/space-grotesk-latin.woff2 "https://cdn.jsdelivr.net/fontsource/fonts/space-grotesk:vf@latest/latin-wght-normal.woff2"` (cerca de 22 KB)
   - Versões: `curl -s https://api.fontsource.org/v1/fonts/inter` e `.../space-grotesk`, campos `version` e `lastModified` (na data deste plano: Inter v20 de 2025-09-10 e Space Grotesk v22 de 2025-09-05).
   - Montar `OFL.txt` assim: um cabeçalho com, para cada família, a URL do woff2, a versão do Fontsource e a data do download; em seguida o texto de `https://raw.githubusercontent.com/google/fonts/main/ofl/inter/OFL.txt`; depois o de `https://raw.githubusercontent.com/google/fonts/main/ofl/spacegrotesk/OFL.txt`, cada um com sua linha de copyright.
2. **`app.css`.**
   - **Topo:** um comentário com a origem, a versão e a data das fontes.
   - **`@font-face`:** só URLs relativas, `url("../fonts/inter-latin.woff2") format("woff2")` com `font-weight: 100 900`, e `url("../fonts/space-grotesk-latin.woff2")` com `font-weight: 300 700`, ambos com `font-display: swap`.
   - **Tokens em `:root`:** `--destaque: #4F46E5`, `--fundo: #F5F6F8`, `--superficie: #FFFFFF`, `--borda: #E4E6EB`, `--texto: #16181D`, `--texto-secundario: #5B606B`.
   - **Famílias:** `--fonte-texto: "Inter", system-ui, sans-serif` e `--fonte-titulo: "Space Grotesk", system-ui, sans-serif`. Títulos, marca, números e contagens usam `--fonte-titulo`.
   - **`.visualmente-oculto`:** padrão clip (`position:absolute; width:1px; height:1px; margin:-1px; padding:0; overflow:hidden; clip:rect(0 0 0 0); white-space:nowrap; border:0`).
   - **Foco e toque:** `:focus-visible` com `outline: 2px solid var(--destaque)`. Botões, links de filtro e campos com `min-height: 44px`, e os botões de ícone com 44×44 px no mínimo.
   - **Mobile (base, sem media query):**
     - `.app { display:flex; flex-direction:column }`;
     - `.cabecalho { order:-1 }`, porque o cabeçalho vem antes dos filtros;
     - `.pagina-inicio .lateral .marca` e `.lateral .contador` com `display:none`;
     - `nav.filtros` como controle segmentado: três links lado a lado, `.ativo` com fundo `--superficie` e borda;
     - `.pagina-inicio #form-nova-tarefa` com `position:fixed; left:0; right:0; bottom:0`, e `.pagina-inicio .corpo` com `padding-bottom` suficiente para não ficar coberto;
     - o texto "Adicionar" (`.adicionar-texto`) recebe as regras de `.visualmente-oculto` dentro do mobile, e o botão fica só com o ícone;
     - `#form-limpar-concluidas` no fluxo normal, ao fim da lista.
   - **Desktop (`@media (min-width: 768px)`):**
     - `.app { display:grid; grid-template-columns: 260px 1fr; grid-template-rows: auto 1fr; grid-template-areas: "lateral cabecalho" "lateral corpo"; min-height:100vh; position:relative }`;
     - `.lateral { grid-area: lateral }` com fundo `--superficie` e borda direita `--borda`;
     - `.cabecalho { grid-area: cabecalho }` e `.corpo { grid-area: corpo }`;
     - `.pagina-simples .corpo { grid-row: 1 / -1 }`;
     - filtros em coluna;
     - `.pagina-inicio #form-limpar-concluidas { position:absolute; top:<topo do cabeçalho>; right:<margem do conteúdo> }`.
   - **Componentes de tarefa:** linhas como cartões com `--superficie`, borda e raio. `li.concluida .titulo` com `text-decoration: line-through` e cor `--texto-secundario`.
   - **Proibido:** qualquer `url(http…)` ou `url(//…)` e `@import` externo.
3. **`base.html`.**
   - No `<head>`: `<meta charset="utf-8">`, `<meta name="viewport" content="width=device-width, initial-scale=1">`, `<title>` com o bloco atual e `<link rel="stylesheet" href="{{ url_for('static', filename='css/app.css') }}">`.
   - `<body class="{% block classe_pagina %}pagina-simples{% endblock %}">` com `<div class="app">` contendo:
     - `<aside class="lateral">`, com `<div class="marca"><span class="marca-icone"><svg aria-hidden="true" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="#FFFFFF" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"><path d="M5 12l5 5L20 7"></path></svg></span><span class="marca-nome">Tarefas</span></div>` e depois `{% block lateral %}{% endblock %}`;
     - em seguida `{% block conteudo %}{% endblock %}`.
   - Remover o `<main>` do base: cada template define o seu.
4. **`index.html`.**
   - `{% block classe_pagina %}pagina-inicio{% endblock %}`.
   - **Bloco `lateral`:**
     - `<nav class="filtros" aria-label="Filtros">` com cada link `<a class="filtro{{ ' ativo' if filtro == valor }}" href="…"{% if filtro == valor %} aria-current="page"{% endif %}><span class="rotulo">{{ rotulo }}</span></a>`, mantendo `href` e ordem;
     - depois o `p.contador` atual, sem mudança de texto.
   - **Bloco `conteudo`:** `<header class="cabecalho"><h1>Tarefas</h1></header>` seguido de `<main class="corpo">` com, nesta ordem:
     1. `form#form-nova-tarefa`: campos ocultos inalterados; `<label for="titulo" class="visualmente-oculto">Nova tarefa</label>`; `<input type="text" id="titulo" name="titulo" value="…" placeholder="O que você precisa fazer?">`; `<button type="submit" class="adicionar"><svg aria-hidden="true" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round"><path d="M12 5v14M5 12h14"></path></svg><span class="adicionar-texto">Adicionar</span></button>`;
     2. `p.erro`;
     3. `ul.tarefas`, com as linhas inalteradas por enquanto, ou `p.vazia`;
     4. `nav.paginacao`;
     5. `form#form-limpar-concluidas`.
   - Não mudar ids, classes, `action`, campos ocultos nem textos de controles usados pelos steps.
5. **`editar.html`, `404.html` e `413.html`:** envolver o conteúdo atual em `<main class="corpo">` dentro do bloco `conteudo`, mantendo textos, ids e o formulário `#form-editar`. Esses templates não contêm `style`, `<style>` nem `<script>`.
6. **`tarefas_steps.py`:** em `filtro_ativo`, `links_de_filtro` e `link_filtro_leva_a`, trocar `link.get_text(strip=True)` pelo texto de `link.select_one(".rotulo")` (com `strip=True`). Criar um helper local `_rotulo_filtro(link)` que falha com mensagem clara se `.rotulo` não existir.
7. **`features/steps/interface_steps.py`:** novo arquivo que importa de `apoio` e `behave`, com os steps:
   - `somente o filtro "{rotulo}" tem aria-current "{valor}"`: o link de `nav.filtros a.filtro` cujo `.rotulo` é o rótulo tem `aria-current == valor`, e os demais não têm o atributo.
   - `a marca "{texto}" é exibida fora do título principal`: há exatamente um `.marca`, seu texto (`strip`) é igual ao esperado, `marca.find_parent("h1") is None` e `marca.select("h1") == []`.
   - `a página tem a meta viewport "{conteudo}"`: existe `meta[name=viewport]` com `content == conteudo`.
   - `a página carrega uma folha de estilos de "{prefixo}"`: há pelo menos um `link[rel=stylesheet]`; todo `href` começa com o prefixo; `context.cliente.get(href).status_code == 200`.
   - `a página não tem atributos style, elementos style nem elementos script`: `select("[style]")`, `select("style")` e `select("script")` vazios.
   - `a página contém ícones svg`: `len(select("svg")) >= 1`.
   - `todo ícone svg da página tem aria-hidden "{valor}"`.
   - `o campo de nova tarefa tem o rótulo "{texto}"`: pega o `input[name=titulo]` de `form#form-nova-tarefa` e o `label[for=<id do input>]`, cujo texto (`strip`) é o esperado.
   - `o campo de nova tarefa tem o placeholder "{texto}"`.
8. **Features:** acrescentar e criar os cenários acima com as tags indicadas.
9. **`tests/test_recursos_locais.py` (RNF-016):**
   - **Fixture:** usar `client` e `csrf_token` e montar as respostas da página principal com uma tarefa criada, da edição dessa tarefa, de `/tarefas/999/editar` (404) e do POST com título de 20 000 caracteres (413).
   - **Referências do HTML:** para cada resposta, todo `href` de `link` e todo `src` de `img` e `script` começa com `/`, não começa com `//` e não contém `://`. Cada URL de `link[rel=stylesheet]` responde 200.
   - **CSS:** ler `/static/css/app.css` pelo cliente e extrair com regex todos os `url(...)`. Nenhum pode conter `://` nem começar com `//`. Cada um, resolvido relativo a `/static/css/`, responde 200 via `client.get`.
   - **Licença:** `src/todo/static/fonts/OFL.txt` existe e contém "SIL Open Font License".
10. Rodar `uv run behave`, `uv run pytest` e o lint, e corrigir até ficar tudo verde. A revisão visual contra os mockups (1280 px e 390 px) fica registrada como pendente para o `/validar`.

## ADRs aplicáveis

- ADR-0002: sem JavaScript; links e formulários HTML.
- ADR-0004: seletores estáveis preservados (`li.tarefa`, `span.titulo`, `button.alternar`, `a.editar`, `form#form-nova-tarefa`, `form#form-limpar-concluidas`, `nav.filtros a.filtro`, `p.contador`, `p.erro`).
- ADR-0008: CSP inalterada; nenhum `style`, `<style>` ou `<script>`.
- ADR-0010: um único DOM por página, CSS estático com media query de 768 px.
- ADR-0011: fontes woff2 locais, `@font-face` relativo, `font-display: swap`, `OFL.txt`.

## Definição de pronto

- [ ] Cenários acima passando: `uv run behave --tags=@US-006.CA-04`, `uv run behave --tags=@US-012.CA-04`, `uv run behave --tags=@US-013.CA-01`, `uv run behave --tags=@US-013.CA-04`, `uv run behave --tags=@US-013.CA-05`
- [ ] Suite BDD completa passando (`uv run behave`)
- [ ] Testes unitários passando (`uv run pytest`), incluindo `tests/test_recursos_locais.py` e o de performance
- [ ] Lint limpo (`uv run ruff check . && uv run ruff format --check .`)
- [ ] Nenhuma violação das ADRs listadas; `grep -rn "style=\|<style\|<script" src/todo/templates` vazio
- [ ] `OFL.txt` com origem, versão e data de cada fonte; CSS sem URL externa
