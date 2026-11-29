# Changelog

Todas as mudanças relevantes da aplicação. Formato inspirado em [Keep a Changelog](https://keepachangelog.com/pt-BR/1.1.0/).
Cada plano implementado gera uma entrada; PRs de design e de validação entram como "Docs".

<!-- Modelo de entrada (mais recente no topo):

## [0003] <Título do plano> — AAAA-MM-DD

- **Plano:** [docs/plans/done/0003-slug.md](plans/done/0003-slug.md)
- **Cobre:** US-001.CA-01, US-001.CA-02
- **Resumo:** <2–4 linhas sobre o que mudou do ponto de vista do comportamento>

## [Docs] <Título> — AAAA-MM-DD

- **Tipo:** design | validação
- **Resumo:** <o que mudou nos documentos>
-->

## [Docs] Validação 2026-11-29 — 2026-11-29

- **Tipo:** validação
- **Resumo:** APROVADO, 0 bloqueantes, 11 recomendações; planos de correção gerados: 0018, 0019, 0020, 0021.

## [0017] Ações da tarefa com ícones e menu "Mais ações" — 2026-11-29

- **Plano:** [docs/plans/done/0017-acoes-da-tarefa-em-menu.md](plans/done/0017-acoes-da-tarefa-em-menu.md)
- **Cobre:** US-013.CA-02, US-013.CA-03
- **Resumo:** Cada tarefa ganha botão de alternância com ícone e um botão "Mais ações" que abre, via `popovertarget`, um menu nativo com "Editar" e "Excluir" (folha inferior no mobile; em linha no desktop, sem o botão de menu). Os controles de ícone têm nome em texto visualmente oculto e `aria-describedby` apontando para o título. Sem JavaScript e sem mudança na CSP.

## [0016] Cabeçalho com data de hoje e título por filtro — 2026-11-29

- **Plano:** [docs/plans/done/0016-cabecalho-data-e-titulo.md](plans/done/0016-cabecalho-data-e-titulo.md)
- **Cobre:** US-012.CA-01, US-012.CA-02, US-012.CA-03
- **Resumo:** O cabeçalho mostra a data de hoje em pt-BR dentro de `<time datetime>`: completa no desktop e curta no mobile, com tabelas próprias e sem `locale`. A data vem de `app.config["HOJE"]`, injetável nos testes. O `h1` reflete o filtro ativo e mostra "Todas as tarefas" quando não há filtro ou o filtro é inválido.

## [0015] Contagens por filtro e progresso geral — 2026-11-29

- **Plano:** [docs/plans/done/0015-contagens-e-progresso.md](plans/done/0015-contagens-e-progresso.md)
- **Cobre:** US-010.CA-01, US-010.CA-02, US-010.CA-03, US-011.CA-01, US-011.CA-02, US-011.CA-03, US-011.CA-04, US-011.CA-05
- **Resumo:** Cada link de filtro exibe a contagem do seu filtro. A barra lateral ganhou o card "Progresso", que mostra "X de N" e um `<progress>` e inclui o contador de pendentes. No mobile, o cabeçalho mostra o selo compacto "X/N". Os valores reaproveitam as duas consultas COUNT existentes e não dependem do filtro nem da página.

## [0014] Base visual responsiva e acessibilidade estrutural — 2026-11-29

- **Plano:** [docs/plans/done/0014-base-visual-responsiva.md](plans/done/0014-base-visual-responsiva.md)
- **Cobre:** US-006.CA-04, US-012.CA-04, US-013.CA-01, US-013.CA-04, US-013.CA-05
- **Resumo:** Folha de estilos única responsiva (desktop ≥ 768 px, mobile < 768 px) com fontes locais (Inter e Space Grotesk, OFL), sem JavaScript e sem mudar a CSP. Novo esqueleto de `base.html` com meta viewport, marca fora do `h1`, `aria-current` no filtro ativo, `svg` com `aria-hidden` e campo de nova tarefa rotulado.

## [Docs] Adoção dos mockups responsivos — 2026-11-28

- **Tipo:** design
- **Resumo:** Adotados os mockups de `docs/mockups/`. PRD: novas US-010 (contagens por filtro), US-011 (progresso geral), US-012 (cabeçalho com data e título do filtro) e US-013 (interface responsiva); US-006.CA-04 passa a exigir `aria-current`; novos RF-014 a RF-017 e RNF-015 (acessibilidade) e RNF-016 (recursos locais). ARCHITECTURE: seções "Interface e sistema visual" e "Data de hoje", ADR-0010 a ADR-0012. Planos gerados: 0014–0017.

## [0013] Página preservada nas ações de escrita — 2026-11-28

- **Plano:** [docs/plans/done/0013-pagina-preservada-nas-acoes.md](plans/done/0013-pagina-preservada-nas-acoes.md)
- **Cobre:** US-009.CA-06, US-009.CA-07
- **Resumo:** Criar uma tarefa agora leva à última página do filtro ativo. Concluir/reabrir, editar, excluir e limpar concluídas voltam à página em que o usuário estava, e a edição preserva a página mesmo no erro 400. Se a página deixar de existir, a listagem mostra a última página válida.

## [0012] Paginar listagem — 2026-11-28

- **Plano:** [docs/plans/done/0012-paginar-listagem.md](plans/done/0012-paginar-listagem.md)
- **Cobre:** US-009.CA-01, US-009.CA-02, US-009.CA-03, US-009.CA-04, US-009.CA-05
- **Resumo:** A listagem mostra 20 tarefas por página via `?pagina=N`, com "Página X de Y" e links Anterior/Próxima que preservam o filtro. Valores inválidos de página são ajustados para a primeira ou a última página. A paginação considera só o filtro ativo, e o contador de pendentes não depende da página.

## [0011] Endurecimento de segurança: versões, limite de corpo e cabeçalhos — 2026-11-28

- **Plano:** [docs/plans/done/0011-endurecimento-de-seguranca.md](plans/done/0011-endurecimento-de-seguranca.md)
- **Cobre:** RNF-011, RNF-012, RNF-013 (nenhum CA de US)
- **Resumo:** Todas as dependências agora têm teto de versão e `uv audit --locked` não encontra vulnerabilidades. Requisições com corpo acima de 16 KiB recebem 413 e uma página em pt-BR. Toda resposta inclui os cabeçalhos CSP, X-Frame-Options, nosniff e Referrer-Policy (ADR-0008).

## [0010] Cobertura BDD: filtro preservado, fronteiras e ids não numéricos — 2026-11-28

- **Plano:** [docs/plans/done/0010-cobertura-bdd-filtro-fronteiras-e-ids.md](plans/done/0010-cobertura-bdd-filtro-fronteiras-e-ids.md)
- **Cobre:** US-001.CA-01, US-001.CA-06, US-002.CA-03, US-003.CA-03, US-004.CA-02, US-004.CA-03, US-004.CA-04, US-004.CA-05, US-005.CA-02, US-005.CA-03, US-008.CA-03
- **Resumo:** Novos cenários BDD para o filtro preservado ao criar, editar, excluir e limpar, para a lista vazia por filtro, para os títulos de 1 e 200 caracteres, para o título vazio na edição e para ids não numéricos ao alternar e excluir. O cenário de remoção em lote com filtro passa a ter a tag US-008.CA-03. O código de produção não mudou.

## [0009] Extensões e tradução do filtro no serviço — 2026-11-28

- **Plano:** [docs/plans/done/0009-extensoes-e-filtro-no-servico.md](plans/done/0009-extensoes-e-filtro-no-servico.md)
- **Cobre:** — (refatoração sem mudança de comportamento)
- **Resumo:** A instância `CSRFProtect` foi movida para `src/todo/extensions.py`, o que elimina o `noqa: E402`. A tradução do filtro (`todas`/`pendentes`/`concluidas`) para `concluida: bool | None` agora fica no serviço, e o repositório deixou de conhecer o vocabulário de filtros.

## [Docs] Sugestões da validação 2026-11-28 e paginação — 2026-11-28

- **Tipo:** design
- **Resumo:** Endereça as 12 recomendações da validação de 2026-11-28. Novos CAs "Filtro preservado" (US-001.CA-06, US-004.CA-05, US-005.CA-03, US-008.CA-03); US-002.CA-03, US-003.CA-03, US-004.CA-04 e US-005.CA-02 alterados. Nova US-009 (paginação, CA-01 a CA-07), RF-013 novo e RF-010 alterado. Novos RNF-011 (versões e `uv audit`), RNF-012 (limite de 16 KiB / 413), RNF-013 (cabeçalhos de segurança) e RNF-014 (consulta paginada).
  Novas ADR-0007 (testes acessam o SQLite), ADR-0008 (cabeçalhos via `after_request`) e ADR-0009 (paginação `LIMIT`/`OFFSET`); ADR-0006 ajustada para `extensions.py`; comando "Auditoria de dependências" adicionado. Planos gerados: 0009–0013.

## [Docs] Validação 2026-11-28 — 2026-11-28

- **Tipo:** validação
- **Resumo:** APROVADO, 0 bloqueantes, 12 recomendações; nenhum plano de correção gerado.

## [0008] Limpar concluídas — 2026-11-28

- **Plano:** [docs/plans/done/0008-limpar-concluidas.md](plans/done/0008-limpar-concluidas.md)
- **Cobre:** US-008.CA-01, US-008.CA-02
- **Resumo:** Botão "Limpar concluídas" remove em lote, sem confirmação, todas as tarefas concluídas (POST com CSRF, redirect 303 preservando o filtro). O botão só aparece quando há ao menos uma concluída no banco, independente do filtro.

## [0007] Excluir tarefa — 2026-11-28

- **Plano:** [docs/plans/done/0007-excluir-tarefa.md](plans/done/0007-excluir-tarefa.md)
- **Cobre:** US-005.CA-01, US-005.CA-02
- **Resumo:** Cada tarefa ganha o botão "Excluir" (POST com CSRF, sem confirmação e sem JS), que remove a tarefa e redireciona mantendo o filtro. Um id inexistente retorna 404 com "Tarefa não encontrada.". Também foram adicionados os testes de performance de RNF-007 e RNF-008.

## [0006] Editar título da tarefa — 2026-11-28

- **Plano:** [docs/plans/done/0006-editar-titulo-da-tarefa.md](plans/done/0006-editar-titulo-da-tarefa.md)
- **Cobre:** US-004.CA-01, US-004.CA-02, US-004.CA-03, US-004.CA-04
- **Resumo:** Nova página de edição em `/tarefas/<id>/editar`, aberta pelo link "Editar" de cada tarefa e já preenchida com o título atual. O salvamento valida o título com as mesmas regras da criação e mantém a posição, o estado e o filtro da tarefa. Ids inexistentes ou não numéricos respondem 404.

## [0005] Contador de pendentes — 2026-11-28

- **Plano:** [docs/plans/done/0005-contador-de-pendentes.md](plans/done/0005-contador-de-pendentes.md)
- **Cobre:** US-007.CA-01, US-007.CA-02
- **Resumo:** A página principal exibe o número de tarefas pendentes com concordância ("1 tarefa pendente" / "N tarefas pendentes"). A contagem considera todas as tarefas, independentemente do filtro ativo.

## [0004] Filtrar tarefas — 2026-11-28

- **Plano:** [docs/plans/done/0004-filtrar-tarefas.md](plans/done/0004-filtrar-tarefas.md)
- **Cobre:** US-006.CA-01, US-006.CA-02, US-006.CA-03, US-006.CA-04, US-006.CA-05
- **Resumo:** A lista principal passa a ser filtrada pelo parâmetro `filtro` (`todas`, `pendentes`, `concluidas`); valores inválidos valem como `todas`. A página exibe sempre os três links de filtro, com o ativo destacado.

## [0003] Concluir e reabrir tarefa — 2026-11-28

- **Plano:** [docs/plans/done/0003-concluir-e-reabrir-tarefa.md](plans/done/0003-concluir-e-reabrir-tarefa.md)
- **Cobre:** US-003.CA-01, US-003.CA-02, US-003.CA-03, US-003.CA-04, US-002.CA-02
- **Resumo:** Cada tarefa da lista ganha um botão "Concluir"/"Reabrir" (POST com CSRF em `/tarefas/<id>/alternar`) que alterna o estado e redireciona (303) preservando o filtro. A lista mostra visualmente se a tarefa está concluída ou pendente. Ids inexistentes retornam a página 404 "Tarefa não encontrada.".

## [0002] Criar e listar tarefas — 2026-11-28

- **Plano:** [docs/plans/done/0002-criar-e-listar-tarefas.md](plans/done/0002-criar-e-listar-tarefas.md)
- **Cobre:** US-001.CA-01, US-001.CA-02, US-001.CA-03, US-001.CA-04, US-001.CA-05, US-002.CA-01, US-002.CA-03, US-002.CA-04
- **Resumo:** Formulário de nova tarefa com trim e validação de título (erro 400 preservando o texto digitado), POST com redirect 303 que preserva o filtro (RF-010). Listagem em ordem de criação, mensagem de lista vazia e escape de HTML. Testes de CSRF (RNF-003) e SQL injection (RNF-001).

## [0001] Bootstrap do projeto (stack, BDD, testes e lint) — 2026-11-28

- **Plano:** [docs/plans/done/0001-bootstrap.md](plans/done/0001-bootstrap.md)
- **Cobre:** — (bootstrap técnico, cenário `@smoke`)
- **Resumo:** Monta a stack Python 3.12 + uv, Flask (application factory, CSRF global), SQLite com schema inicial, behave, pytest e ruff. GET / responde 200; todos os comandos de `## Comandos` funcionam.

## [Docs] Design inicial do Todo List Web — 2026-11-28

- **Tipo:** design
- **Resumo:** Criados PRD (US-001 a US-008 com 28 CAs, RF-001 a RF-012, RNF-001 a RNF-010), ARCHITECTURE (ADR-0001 a ADR-0006, comandos), AGENTS.md e CLAUDE.md.
  Gerados os planos 0001–0008 (bootstrap, criar/listar, concluir/reabrir, filtros, contador, editar, excluir, limpar concluídas).
