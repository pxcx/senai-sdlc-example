# Arquitetura — Todo List Web

> Fonte da verdade sobre **como** a aplicação é construída. Mantido pelo `/projetar`.
> ADRs nunca são apagadas: quando mudam, a antiga recebe `Status: Substituída por ADR-XXXX`.

## Visão geral

Aplicação web monolítica e pequena em Python, com **renderização no servidor** (Flask + Jinja2) e sem JavaScript. O navegador interage apenas por links (`GET`) e formulários HTML (`POST`); toda escrita bem-sucedida responde com **303 See Other** para a página principal, preservando o filtro (padrão POST-redirect-GET).

A aplicação é criada por uma *application factory* (`create_app(config=None)`), o que permite que testes injetem um banco temporário e configuração própria. A persistência é um arquivo **SQLite** acessado com o módulo `sqlite3` da biblioteca padrão por meio de um **repositório** fino (funções/classe com SQL parametrizado). Rotas não contêm SQL: chamam um **serviço** que valida as entradas e delega ao repositório.

```mermaid
flowchart LR
    B[Navegador] -- GET / POST form --> R[Rotas Flask<br/>todo.web]
    R --> S[Serviço / validação<br/>todo.service]
    S --> Repo[Repositório SQL<br/>todo.repository]
    Repo --> DB[(SQLite<br/>TODO_DB_PATH)]
    R --> T[Templates Jinja2<br/>autoescape]
```

Fluxo típico: `POST /tarefas` → valida (trim, 1–200 caracteres) → insere → `303 /?filtro=<atual>&pagina=<última>` (com `pagina` omitido quando vale 1). Em erro de validação, a rota renderiza a página com status 400 e a mensagem, preservando o texto digitado.

### Rotas

| Método e caminho | Ação | US |
|---|---|---|
| `GET /?filtro=todas\|pendentes\|concluidas&pagina=N` | Lista paginada, contador, filtros, navegação de páginas, formulário de criação | US-002, US-006, US-007, US-009 |
| `POST /tarefas` | Cria tarefa | US-001 |
| `POST /tarefas/<int:id>/alternar` | Conclui/reabre | US-003 |
| `GET /tarefas/<int:id>/editar` | Formulário de edição | US-004 |
| `POST /tarefas/<int:id>/editar` | Salva novo título | US-004 |
| `POST /tarefas/<int:id>/excluir` | Exclui | US-005 |
| `POST /tarefas/limpar-concluidas` | Remove concluídas | US-008 |

Os formulários enviam o filtro e a página atuais em campos ocultos `filtro` e `pagina` para o redirecionamento; o link "Editar" leva `filtro`/`pagina` na query string e a página de edição os repassa (inclusive ao re-renderizar com erro 400). IDs não inteiros não casam com `<int:id>` e resultam em 404.

### Paginação

- Tamanho fixo: `TAMANHO_PAGINA = 20` (constante em `todo.service`).
- O serviço normaliza `pagina` (não numérico ou < 1 → 1; > total de páginas → última; com zero tarefas, total de páginas = 1) e calcula `total_paginas = max(1, ceil(total / 20))` a partir de `COUNT(*)` do filtro ativo.
- O repositório recebe `concluida: bool | None`, `limite` e `deslocamento` e executa `... ORDER BY id ASC LIMIT ? OFFSET ?` (RNF-014).
- Redirect após escrita: criação → última página do filtro ativo, calculada após o insert; demais ações → `pagina` enviada no formulário (o `GET` ajusta para a última válida se ela deixou de existir).
- URLs geradas omitem `pagina` quando vale 1; links de filtro nunca levam `pagina`.
- Seletores estáveis do template: `.paginacao`, `.pagina-atual` ("Página X de Y"), `.pagina-anterior`, `.pagina-proxima`.

### Interface e sistema visual

Referência visual: `docs/mockups/desktop.dc.html` (1280×820) e `docs/mockups/mobile.dc.html` (390×844). Os arquivos `.dc.html` são referência, não código: nada deles é copiado para produção (usam `style` inline, Google Fonts e JS do editor, proibidos pela CSP).

- **Um único DOM por página** (ADR-0010), estilizado por `src/todo/static/css/app.css`. Media query em `768px`: a partir dela, layout desktop (barra lateral de 260 px com marca, filtros com contagens e card de progresso; conteúdo com cabeçalho, formulário e lista); abaixo, layout mobile (cabeçalho com data, `h1` e selo `X/N`; filtros como controle segmentado; lista; "Limpar concluídas" ao fim da lista; formulário de nova tarefa fixo no rodapé). Elementos exclusivos de um layout (ex.: card de progresso × selo `.progresso-compacto`, `.data-completa` × `.data-curta`, contagens dos filtros no mobile) são renderizados uma vez cada e escondidos por CSS no outro layout.
- **Sem estilos inline:** a CSP (RNF-013) bloqueia `style=""` e `<style>`; a barra de progresso é um `<progress value max>` estilizado por CSS, nunca uma `div` com `width`.
- **Ações por tarefa:** o botão de alternância fica sempre visível; "Editar" e "Excluir" ficam num `<div popover id="acoes-tarefa-<id>">` aberto por `<button class="mais-acoes" popovertarget="acoes-tarefa-<id>">`. No desktop o CSS exibe esse bloco em linha (sobrescreve o `display:none` do popover fechado) e esconde o botão "Mais ações". Sem suporte a `popover`, o navegador ignora o atributo e as ações ficam visíveis (degradação aceitável).
- **Filtros:** continuam links `a.filtro` (com `.ativo` e `aria-current="page"`), não `role="tab"`; o conteúdo do link é `<span class="rotulo">` + `<span class="contagem">`.
- **Acessibilidade (RNF-015):** classe utilitária `.visualmente-oculto` para textos de botões de ícone; `aria-describedby="titulo-tarefa-<id>"` nos controles da tarefa; `<svg aria-hidden="true">`; alvos de toque ≥ 44 px.
- **Tokens:** variáveis CSS em `:root` (cor de destaque `--destaque: #4F46E5`, superfícies `#F5F6F8`/`#FFFFFF`, bordas `#E4E6EB`, texto `#16181D`/`#5B606B`), conforme os mockups. Fontes Inter (texto) e Space Grotesk (títulos e números) via `@font-face` locais (ADR-0011).
- **Telas sem mockup** (edição, 404, 413, paginação, lista vazia, erro de validação) reutilizam o mesmo `base.html`, tokens e componentes; a paginação fica abaixo da lista e o erro logo abaixo do formulário de nova tarefa.

Seletores estáveis adicionados (além dos da ADR-0004 e da paginação): `.marca`, `h1`, `time` com `.data-completa`/`.data-curta`, `a.filtro .rotulo`, `a.filtro .contagem`, `.progresso`, `.progresso progress`, `.progresso-compacto`, `span.titulo#titulo-tarefa-<id>`, `button.mais-acoes`, `#acoes-tarefa-<id>[popover]`, `.visualmente-oculto`. Os textos "Concluir", "Reabrir", "Excluir", "Editar", "Mais ações" e "Limpar concluídas" continuam no conteúdo dos controles.

### Data de hoje

- O serviço obtém "hoje" de uma função configurável: `app.config["HOJE"]` (callable sem argumentos que retorna `datetime.date`; padrão `datetime.date.today`, horário local do servidor). Testes injetam uma data fixa via `create_app({"HOJE": lambda: date(2026, 11, 28)})` (ADR-0012).
- A formatação em pt-BR usa tabelas próprias de dias e meses em `todo.service` (nada de `locale`/`strftime("%A")`).

### Cabeçalhos de segurança e limites

- `MAX_CONTENT_LENGTH = 16 * 1024`; `RequestEntityTooLarge` é tratado por um `errorhandler(413)` que renderiza `413.html` ("Requisição muito grande.") — RNF-012.
- Um `after_request` aplica a toda resposta (ADR-0008, RNF-013):

| Cabeçalho | Valor |
|---|---|
| `Content-Security-Policy` | `default-src 'self'; frame-ancestors 'none'; form-action 'self'; base-uri 'none'` |
| `X-Frame-Options` | `DENY` |
| `X-Content-Type-Options` | `nosniff` |
| `Referrer-Policy` | `same-origin` |

### Modelo de dados

```sql
CREATE TABLE IF NOT EXISTS tarefas (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    titulo     TEXT    NOT NULL CHECK (length(titulo) BETWEEN 1 AND 200),
    concluida  INTEGER NOT NULL DEFAULT 0 CHECK (concluida IN (0, 1)),
    criada_em  TEXT    NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%f', 'now'))
);
```

Ordenação da listagem: `ORDER BY id ASC` (equivale à ordem de criação), paginada com `LIMIT ? OFFSET ?`. O esquema é aplicado na inicialização da app (`CREATE TABLE IF NOT EXISTS`); o diretório do arquivo é criado se não existir.

### Configuração

| Variável | Padrão | Uso |
|---|---|---|
| `TODO_DB_PATH` | `instance/todo.db` | Caminho do arquivo SQLite |
| `TODO_SECRET_KEY` | gerada com `secrets.token_hex(32)` na inicialização | Chave de sessão/CSRF |

Configuração apenas programática (via `create_app(config)`, sem variável de ambiente): `HOJE` — callable que retorna a data de hoje (padrão `datetime.date.today`), usado pelos testes (ADR-0012).

## Stack

| Camada | Tecnologia | ADR |
|---|---|---|
| Linguagem / gerenciador | Python 3.12 + uv (`pyproject.toml`, `uv.lock`) | ADR-0001 |
| Web / templates | Flask 3.x + Jinja2 (SSR, sem JS) | ADR-0002 |
| Persistência | SQLite via `sqlite3` (stdlib) | ADR-0003 |
| Testes BDD | behave + Flask test client + BeautifulSoup4 | ADR-0004 |
| Testes unitários / lint | pytest + ruff | ADR-0005 |
| Segurança de formulários | Flask-WTF (`CSRFProtect`) | ADR-0006 |
| Cabeçalhos de segurança | `after_request` próprio (sem Flask-Talisman) | ADR-0008 |
| Paginação | `LIMIT`/`OFFSET` no SQLite, links sem JS | ADR-0009 |
| Interface responsiva | CSS estático único, media query 768 px, `popover` e `<progress>` sem JS | ADR-0010 |
| Fontes | Inter e Space Grotesk auto-hospedadas (woff2, OFL) | ADR-0011 |
| Data de hoje | Relógio injetável via config, nomes pt-BR próprios | ADR-0012 |

## Componentes

| Componente | Responsabilidade | Local no código |
|---|---|---|
| Application factory | `create_app(config=None)`: carrega config/env (incl. `MAX_CONTENT_LENGTH`), inicializa extensões, rotas, teardown, esquema e cabeçalhos de segurança | `src/todo/__init__.py` |
| Extensões | Instância global `csrf = CSRFProtect()`, inicializada na factory (evita import circular) | `src/todo/extensions.py` |
| Rotas web | Handlers HTTP, leitura de formulário/query, redirect 303, 400/404/413 | `src/todo/web.py` |
| Serviço | Validação de título (trim, obrigatório, máx. 200), normalização do filtro e tradução para `concluida: bool \| None`, normalização da página e cálculo de paginação, contagens por filtro e progresso, título por filtro, data de hoje formatada em pt-BR, regras de negócio | `src/todo/service.py` |
| Repositório | Conexão por requisição (`flask.g`), SQL parametrizado (recebe `concluida: bool \| None`, `limite`, `deslocamento`; não conhece o vocabulário de filtros), fechamento em `teardown_appcontext` | `src/todo/repository.py` |
| Esquema | DDL da tabela `tarefas` | `src/todo/schema.sql` |
| Templates | `base.html` (viewport, folha de estilos, marca), `index.html`, `editar.html`, `404.html`, `413.html` (pt-BR, autoescape, sem `style`/`<style>`/`<script>`) | `src/todo/templates/` |
| Estilos | Folha de estilos única responsiva (tokens, layouts desktop/mobile) | `src/todo/static/css/app.css` |
| Fontes | Inter e Space Grotesk em woff2 (subconjunto latino) + `OFL.txt` | `src/todo/static/fonts/` |
| Features BDD | Cenários Gherkin | `features/` |
| Steps BDD | Glue behave + `environment.py` (app com banco temporário por cenário) | `features/steps/`, `features/environment.py` |
| Apoio aos steps | Funções auxiliares sem steps: parsing HTML, CSRF, submissão de formulários, redirects e acesso direto ao SQLite de teste (ADR-0007) | `features/steps/apoio.py` |
| Testes unitários | pytest (serviço, repositório, CSRF, cabeçalhos, limite de corpo, performance) | `tests/` |

## Comandos

> Únicos comandos que os agentes usam. Devem funcionar a partir da raiz do repositório.

| Ação | Comando |
|---|---|
| Instalar dependências | `uv sync` |
| Build | `n/a` |
| Testes unitários | `uv run pytest` |
| Suite BDD completa | `uv run behave` |
| Suite BDD por tag | `uv run behave --tags={tag}` |
| Lint / análise estática | `uv run ruff check . && uv run ruff format --check .` |
| Auditoria de dependências | `uv audit --locked` |
| Executar a aplicação | `uv run flask --app todo run` |

Arquivos `.feature` ficam em: `features/` · Steps (glue) ficam em: `features/steps/`

## ADRs

### ADR-0001: Python 3.12 gerenciado por uv

- **Status:** Aceita
- **Data:** 2026-11-28
- **Contexto:** Projeto greenfield. O Python do sistema é 3.9.6, fora de suporte. O `uv` está disponível e gerencia interpretador, ambiente virtual e lock de dependências.
- **Decisão:** Usar Python 3.12 (`requires-python = ">=3.12,<3.13"`, `.python-version` = `3.12`) gerenciado por `uv`. Projeto descrito em `pyproject.toml` com *src layout* (`src/todo/`) e build backend (ex.: hatchling) para que `uv sync` instale o pacote `todo` em modo editável. Dependências de desenvolvimento no grupo `dev` (`[dependency-groups]`). `uv.lock` é versionado.
- **Consequências:** Ambiente reprodutível; todos os comandos são prefixados com `uv run`. Exige `uv` instalado. Não usar `pip`/`requirements.txt`.

### ADR-0002: Flask + Jinja2 com renderização no servidor, sem JavaScript

- **Status:** Aceita
- **Data:** 2026-11-28
- **Contexto:** App simples, de usuário único, com interface web em Python e testabilidade alta.
- **Decisão:** Flask 3.x com templates Jinja2. Interações apenas por links e formulários HTML, com POST-redirect-GET (303). *Application factory* `create_app`. Interface em pt-BR.
- **Consequências:** Cada ação recarrega a página (aceitável). O HTML é a interface observável dos testes. Proibido adicionar JavaScript sem nova ADR. Rotas não contêm SQL nem regras de validação (ficam em serviço/repositório). Debug desligado e bind em `127.0.0.1` por padrão (RNF-005).

### ADR-0003: SQLite via `sqlite3` da biblioteca padrão

- **Status:** Aceita
- **Data:** 2026-11-28
- **Contexto:** Dados devem sobreviver a reinícios, sem serviços externos e com poucas dependências.
- **Decisão:** Arquivo SQLite (`TODO_DB_PATH`, padrão `instance/todo.db`) acessado por `sqlite3` com `row_factory = sqlite3.Row`. Uma conexão por requisição guardada em `flask.g` e fechada em `teardown_appcontext`. Esquema aplicado na inicialização com `CREATE TABLE IF NOT EXISTS`. Sem ORM.
- **Consequências:** SQL sempre parametrizado com `?` (RNF-001) — nunca f-strings/format/concatenação. Conexões sempre fechadas, inclusive em erro (RNF-006); fora de requisição usar `contextlib.closing`. Migrações futuras serão manuais. `instance/` entra no `.gitignore`.

### ADR-0004: BDD com behave, Flask test client e BeautifulSoup

- **Status:** Aceita
- **Data:** 2026-11-28
- **Contexto:** É preciso exercitar os CAs pela interface. Sem JavaScript, o HTML retornado é a interface completa; navegador real traria lentidão e instabilidade.
- **Decisão:** behave como framework BDD. Steps usam `app.test_client()` e analisam o HTML com BeautifulSoup4. Em `features/environment.py`, `before_scenario` cria a app com `TODO_DB_PATH` em diretório temporário exclusivo do cenário e `after_scenario` remove-o. O CSRF permanece **habilitado** nos cenários: os steps extraem o token `csrf_token` do formulário renderizado antes de cada POST. Os cenários verificam status, cabeçalho `Location` do redirect (ou seguem o redirect) e conteúdo do HTML via seletores estáveis (classes/ids definidos nos templates, ex.: `.tarefa`, `.concluida`, `.contador`, `.erro`, `.filtro.ativo`). Gherkin com palavras-chave em inglês e passos em pt-BR; tags `@US-XXX` na Feature e `@US-XXX.CA-YY` no Scenario.
- **Consequências:** Suíte rápida e determinística, sem instalar navegadores. CSS e comportamento visual não são testados. Templates devem manter os seletores usados pelos steps.

### ADR-0005: pytest para testes unitários e ruff para lint/format

- **Status:** Aceita
- **Data:** 2026-11-28
- **Contexto:** Validadores precisam de sinal além do BDD (unidade, recursos, performance, estilo).
- **Decisão:** pytest em `tests/` (fixture com app e banco temporário via `tmp_path`); testes de performance (RNF-007/008) medem mediana de 5 execuções com o test client. ruff configurado no `pyproject.toml` (`target-version = "py312"`, `line-length = 100`, regras ao menos `E`, `F`, `I`, `B`, `UP`, `S`) para lint e formatação.
- **Consequências:** Código deve passar em `ruff check` e `ruff format --check`. Sem checagem de tipos estática nesta entrega (mypy pode entrar por nova ADR).

### ADR-0006: Proteção CSRF com Flask-WTF

- **Status:** Aceita
- **Data:** 2026-11-28
- **Contexto:** Mesmo rodando em localhost, páginas de terceiros abertas no navegador podem forjar POSTs para `127.0.0.1:5000` e alterar/excluir dados.
- **Decisão:** Habilitar `flask_wtf.csrf.CSRFProtect` globalmente, com a instância definida em `src/todo/extensions.py` e inicializada na factory via `csrf.init_app(app)`; todo formulário inclui `<input type="hidden" name="csrf_token" value="{{ csrf_token() }}">`. `SECRET_KEY` vem de `TODO_SECRET_KEY` ou é gerada com `secrets.token_hex(32)` na inicialização.
- **Consequências:** POST sem token válido → 400 sem alteração de dados (RNF-003). Com chave gerada aleatoriamente, tokens de páginas abertas antes de um reinício deixam de valer (aceitável). Testes não desabilitam CSRF, exceto se explicitamente documentado no teste.

### ADR-0007: Testes podem acessar o SQLite diretamente

- **Status:** Aceita
- **Data:** 2026-11-28
- **Contexto:** Steps BDD (`features/steps/apoio.py`) e testes pytest abrem o arquivo SQLite de teste para preparar estado (ex.: tarefas concluídas em massa) e verificar persistência (ex.: US-001.CA-02, "persistido com"). A validação de 2026-11-28 apontou que essa prática não estava documentada.
- **Decisão:** Permitir que código de teste (`features/` e `tests/`) acesse diretamente o banco temporário do cenário/teste com `sqlite3`, sempre via `contextlib.closing` e SQL parametrizado. Código de produção acessa o banco somente pelo repositório. Funções de acesso ao banco nos steps ficam centralizadas em `features/steps/apoio.py`.
- **Consequências:** Testes ficam acoplados ao esquema da tabela `tarefas`; mudanças de esquema exigem ajustar `apoio.py` e `tests/`. Verificações de comportamento visível continuam sendo feitas pelo HTML; o acesso direto serve para preparar estado e verificar persistência.

### ADR-0008: Cabeçalhos de segurança via `after_request`, sem Flask-Talisman

- **Status:** Aceita
- **Data:** 2026-11-28
- **Contexto:** Sem `X-Frame-Options`/CSP a aplicação pode ser embutida em iframes de terceiros (clickjacking, CWE-1021). A interface não usa JavaScript, o que permite uma CSP restritiva. Flask-Talisman força HTTPS por padrão, inadequado para `127.0.0.1` sem TLS.
- **Decisão:** Registrar na factory um `after_request` que define em toda resposta os cabeçalhos do RNF-013 (CSP `default-src 'self'; frame-ancestors 'none'; form-action 'self'; base-uri 'none'`, `X-Frame-Options: DENY`, `X-Content-Type-Options: nosniff`, `Referrer-Policy: same-origin`). Sem nova dependência.
- **Consequências:** Scripts e estilos inline são bloqueados pela CSP; CSS só por arquivo em `static/`. Qualquer JavaScript futuro exige nova ADR (reforça ADR-0002). Os cabeçalhos são verificados por teste pytest.

### ADR-0009: Paginação no servidor com `LIMIT`/`OFFSET`

- **Status:** Aceita
- **Data:** 2026-11-28
- **Contexto:** A listagem carregava todas as tarefas com `fetchall()` (recomendação 12 da validação de 2026-11-28). Decidiu-se paginar (US-009). Complementa a ADR-0003, sem substituí-la.
- **Decisão:** Páginas de tamanho fixo (20) via query string `pagina`. O serviço normaliza a página e calcula o total de páginas com `COUNT(*)` do filtro ativo; o repositório consulta com `ORDER BY id ASC LIMIT ? OFFSET ?` parametrizados. Navegação por links "Anterior"/"Próxima" e "Página X de Y", sem JavaScript. Criação redireciona para a última página do filtro; demais escritas preservam a página enviada no formulário.
- **Consequências:** Cada `GET /` faz até três consultas (lista paginada, contagem do filtro, contadores de pendentes/concluídas). `OFFSET` é adequado ao volume das premissas (milhares de tarefas); paginação por cursor fica fora de escopo. Todos os formulários e o link de edição passam a carregar `pagina`.

### ADR-0010: Interface responsiva com CSS estático e um único DOM, sem JavaScript

- **Status:** Aceita
- **Data:** 2026-11-28
- **Contexto:** Decidiu-se adotar os mockups de `docs/mockups/` (desktop e mobile). Eles usam estilos inline, Google Fonts, `role="tablist"` com botões e um menu "⋯", o que conflita com a CSP (ADR-0008, RNF-013) e com a regra de não usar JavaScript (ADR-0002). Complementa ADR-0002, ADR-0004 e ADR-0008, sem substituí-las.
- **Decisão:** Cada página tem um único HTML, estilizado por uma folha `src/todo/static/css/app.css` com media query em 768 px (desktop a partir dela, mobile abaixo); não há detecção de User-Agent nem templates separados. Proibidos atributos `style`, `<style>` e `<script>` nos templates. Barra de progresso com `<progress>`. Filtros continuam links com `aria-current="page"`. Ações "Editar"/"Excluir" de cada tarefa num elemento `popover` aberto por `popovertarget` (HTML puro), exibido em linha no desktop por CSS. Cor de destaque fixa `#4F46E5` em variável CSS. Fidelidade visual verificada por revisão manual contra os mockups; testes automatizados verificam só a estrutura do HTML (sem screenshots).
- **Consequências:** A CSP não muda. Alguns elementos existem para um só layout e são escondidos por CSS no outro. O menu exige navegador com `popover` (2024+); sem suporte, as ações ficam sempre visíveis. Steps BDD que comparam o texto dos links de filtro passam a ler `.rotulo`. Regressões puramente visuais não são detectadas automaticamente.

### ADR-0011: Fontes auto-hospedadas (Inter e Space Grotesk)

- **Status:** Aceita
- **Data:** 2026-11-28
- **Contexto:** Os mockups usam Inter e Space Grotesk via Google Fonts, bloqueado pela CSP `default-src 'self'` e contrário à restrição de não depender de serviços externos (RNF-016).
- **Decisão:** Versionar em `src/todo/static/fonts/` arquivos woff2 com subconjunto latino (Inter 400/500/600 e Space Grotesk 500/700, ou as versões variáveis equivalentes), obtidos dos builds do Google Fonts distribuídos pelo Fontsource (jsDelivr; URL, versão e data registradas em `OFL.txt` e em comentário no CSS), com o texto da licença SIL OFL 1.1 em `src/todo/static/fonts/OFL.txt`. Declaradas por `@font-face` com URLs relativas e `font-display: swap`, com fallback `system-ui, sans-serif`.
- **Consequências:** Cerca de 100–200 KB de binários no repositório. Atualizar as fontes é manual. Nenhuma requisição sai da origem da aplicação.

### ADR-0012: Data de hoje por relógio injetável e nomes pt-BR próprios

- **Status:** Aceita
- **Data:** 2026-11-28
- **Contexto:** O cabeçalho exibe a data de hoje (US-012). Testes precisam de resultado determinístico, e o `locale` do sistema varia entre máquinas (nomes em inglês ou ausência de `pt_BR`).
- **Decisão:** A data vem de `app.config["HOJE"]` (callable; padrão `datetime.date.today`, horário local do servidor). A formatação usa tabelas próprias de dias da semana e meses em pt-BR no serviço, sem `locale` nem `strftime` com nomes.
- **Consequências:** Testes injetam a data por `create_app({"HOJE": ...})`. Sem fuso horário configurável (o servidor roda na máquina do usuário). Nenhuma dependência nova.
