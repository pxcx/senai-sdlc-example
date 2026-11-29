# PRD — Todo List Web

> Fonte da verdade sobre **o que** a aplicação faz. Mantido pelo `/projetar`.
> Regras de IDs: `US-XXX`, `CA-XX` (por US), `RF-XXX` e `RNF-XXX` são **imutáveis** — nunca renumere nem reaproveite.
> Itens removidos permanecem no documento marcados com `(deprecated)` e o título riscado (`~~título~~`).
> USs inferidas a partir de código existente levam a marca `[inferida]` até serem confirmadas.

## 1. Objetivo e problema

- **Problema:** quem quer organizar tarefas pessoais precisa de uma ferramenta simples, local e sem cadastro; as alternativas existentes exigem conta, nuvem ou trazem funcionalidades em excesso.
- **Objetivo:** oferecer uma lista de tarefas web, em pt-BR, executada localmente, para um único usuário, com as operações essenciais no estilo TodoMVC (criar, listar, concluir/reabrir, editar, excluir, filtrar, contar pendentes e limpar concluídas).
- **Metas de negócio:**
  - Todas as operações do escopo disponíveis e cobertas por cenários BDD (100% dos CAs com cenário tagueado).
  - Aplicação instalável e executável com dois comandos (`uv sync` e `uv run flask --app todo run`).
  - Servir como projeto de estudo de referência: código simples, testável e sem dependências desnecessárias.
- **Alinhamento estratégico:** uso pessoal e de estudo; demonstra o fluxo PRD → ARCHITECTURE → planos → BDD do harness `senai-sdlc`.

## 2. Público-alvo

| Perfil | Descrição | Necessidades principais |
|---|---|---|
| Usuário local | Pessoa que executa o app na própria máquina e acessa via navegador em `http://127.0.0.1:5000` | Registrar e acompanhar tarefas rapidamente, sem login, com os dados preservados entre reinícios |
| Estudante/desenvolvedor | Quem estuda o código como exemplo de app Python web testado com BDD | Código legível, comandos simples, testes determinísticos |

## 3. Histórias de usuário

> Convenções observáveis usadas nos CAs:
> - A página principal é `GET /`. O filtro ativo é passado pela query string `filtro` com os valores `todas` (padrão), `pendentes` e `concluidas`.
> - A listagem é paginada com 20 tarefas por página; a página é passada pela query string `pagina` (inteiro a partir de 1, padrão 1). Quando a página é 1, o parâmetro `pagina` é omitido das URLs geradas pela aplicação (ex.: `/?filtro=todas`).
> - Toda ação de escrita é um formulário HTML `POST` que, em caso de sucesso, responde com redirecionamento (HTTP 303) para a página principal preservando o filtro ativo e a página (padrão POST-redirect-GET); a criação é a exceção quanto à página e leva à última página do filtro ativo (US-009.CA-06).
> - Mensagens de erro de validação são exibidas na própria página, com status HTTP 400.

### [US-001] Criar tarefa

**Narrativa:**
- **Como** usuário local,
- **Quero** adicionar uma tarefa informando seu título,
- **Para** registrar algo que preciso fazer.

**Critérios de Aceitação:**
- **[CA-01] Criação com título válido:** dado um título com 1 a 200 caracteres (após remover espaços nas extremidades), ao enviar o formulário de nova tarefa o sistema persiste a tarefa como pendente, redireciona para a página principal e a tarefa aparece na lista com o título informado.
- **[CA-02] Espaços nas extremidades são removidos:** ao criar uma tarefa com o título `"  Comprar pão  "`, a tarefa é exibida e persistida com o título `"Comprar pão"`.
- **[CA-03] Título vazio é rejeitado:** ao enviar um título vazio ou composto apenas por espaços, nenhuma tarefa é criada, a resposta tem status 400 e a página exibe a mensagem "O título é obrigatório.".
- **[CA-04] Título longo é rejeitado:** ao enviar um título com mais de 200 caracteres (após o trim), nenhuma tarefa é criada, a resposta tem status 400, a página exibe a mensagem "O título deve ter no máximo 200 caracteres." e o campo de título mantém o texto digitado.
- **[CA-05] Persistência entre reinícios:** uma tarefa criada continua listada após a aplicação ser reiniciada usando o mesmo arquivo de banco.
- **[CA-06] Filtro preservado:** ao criar uma tarefa estando com o filtro `pendentes` ativo, o redirecionamento volta para `/?filtro=pendentes`.

### [US-002] Listar tarefas

**Narrativa:**
- **Como** usuário local,
- **Quero** ver minhas tarefas na página principal,
- **Para** saber o que está pendente e o que já fiz.

**Critérios de Aceitação:**
- **[CA-01] Ordem de criação:** a página principal lista as tarefas na ordem em que foram criadas, da mais antiga (topo) para a mais nova.
- **[CA-02] Estado visível:** cada tarefa exibe seu título e indica de forma distinguível no HTML se está pendente ou concluída (ex.: classe CSS `concluida` no item e rótulo do botão de alternância).
- **[CA-03] Lista vazia:** quando não há tarefas a exibir, seja porque não há tarefas cadastradas, seja porque nenhuma tarefa corresponde ao filtro ativo (ex.: `GET /?filtro=concluidas` havendo apenas tarefas pendentes), a página mostra a mensagem "Nenhuma tarefa por aqui." e o formulário de nova tarefa continua disponível.
- **[CA-04] Conteúdo é exibido como texto:** um título contendo marcação HTML (ex.: `<script>alert(1)</script>`) é exibido literalmente como texto, escapado, sem ser interpretado como HTML.

### [US-003] Concluir e reabrir tarefa

**Narrativa:**
- **Como** usuário local,
- **Quero** marcar uma tarefa como concluída e, se necessário, voltá-la para pendente,
- **Para** acompanhar meu progresso.

**Critérios de Aceitação:**
- **[CA-01] Concluir tarefa pendente:** ao acionar "Concluir" em uma tarefa pendente, ela passa a ser exibida como concluída após o redirecionamento.
- **[CA-02] Reabrir tarefa concluída:** ao acionar "Reabrir" em uma tarefa concluída, ela passa a ser exibida como pendente após o redirecionamento.
- **[CA-03] Tarefa inexistente:** ao tentar alternar o estado de uma tarefa cujo id não existe ou não é numérico (ex.: `/tarefas/abc/alternar`), a resposta tem status 404 e exibe a página "Tarefa não encontrada.".
- **[CA-04] Filtro preservado:** ao alternar uma tarefa estando com o filtro `pendentes` ativo, o redirecionamento volta para `/?filtro=pendentes`.

### [US-004] Editar título da tarefa

**Narrativa:**
- **Como** usuário local,
- **Quero** corrigir o título de uma tarefa,
- **Para** manter a lista precisa.

**Critérios de Aceitação:**
- **[CA-01] Página de edição:** `GET /tarefas/<id>/editar` exibe um formulário com o título atual da tarefa preenchido.
- **[CA-02] Edição com título válido:** ao salvar um novo título válido (1 a 200 caracteres após o trim), o sistema persiste a alteração, redireciona para a página principal e a tarefa aparece com o novo título, na mesma posição e com o mesmo estado (pendente/concluída).
- **[CA-03] Validação na edição:** ao salvar um título vazio/só espaços ou com mais de 200 caracteres, o título não é alterado, a resposta tem status 400, a página de edição exibe a mesma mensagem de erro da US-001 (CA-03/CA-04) e o campo mantém o texto digitado.
- **[CA-04] Tarefa inexistente:** acessar ou salvar a edição de um id inexistente ou não numérico (ex.: `/tarefas/abc/editar`) responde com status 404 e a página "Tarefa não encontrada.".
- **[CA-05] Filtro preservado:** ao salvar a edição de uma tarefa estando com o filtro `pendentes` ativo, o redirecionamento volta para `/?filtro=pendentes`.

### [US-005] Excluir tarefa

**Narrativa:**
- **Como** usuário local,
- **Quero** excluir uma tarefa,
- **Para** remover o que não faz mais sentido.

**Critérios de Aceitação:**
- **[CA-01] Exclusão:** ao acionar "Excluir" em uma tarefa, ela é removida do banco sem pedir confirmação e não aparece mais na lista após o redirecionamento.
- **[CA-02] Tarefa inexistente:** ao tentar excluir um id inexistente ou não numérico (ex.: `/tarefas/abc/excluir`), a resposta tem status 404 e exibe a página "Tarefa não encontrada.".
- **[CA-03] Filtro preservado:** ao excluir uma tarefa estando com o filtro `pendentes` ativo, o redirecionamento volta para `/?filtro=pendentes`.

### [US-006] Filtrar tarefas

**Narrativa:**
- **Como** usuário local,
- **Quero** ver apenas as tarefas pendentes ou apenas as concluídas,
- **Para** focar no que importa no momento.

**Critérios de Aceitação:**
- **[CA-01] Filtro "todas":** `GET /` ou `GET /?filtro=todas` lista todas as tarefas.
- **[CA-02] Filtro "pendentes":** `GET /?filtro=pendentes` lista somente as tarefas pendentes.
- **[CA-03] Filtro "concluídas":** `GET /?filtro=concluidas` lista somente as tarefas concluídas.
- **[CA-04] Filtro ativo destacado:** o link do filtro ativo é marcado no HTML (ex.: classe `ativo`), e os três links de filtro estão sempre presentes.
- **[CA-05] Filtro inválido:** um valor de `filtro` desconhecido é tratado como `todas` (status 200, todas as tarefas listadas).

### [US-007] Contador de pendentes

**Narrativa:**
- **Como** usuário local,
- **Quero** ver quantas tarefas ainda estão pendentes,
- **Para** ter noção rápida do que falta.

**Critérios de Aceitação:**
- **[CA-01] Contagem com plural:** a página principal exibe "1 tarefa pendente" quando há exatamente uma pendente e "N tarefas pendentes" quando há N ≠ 1 (inclusive "0 tarefas pendentes").
- **[CA-02] Independente do filtro:** o contador mostra o total de pendentes independentemente do filtro ativo.

### [US-008] Limpar concluídas

**Narrativa:**
- **Como** usuário local,
- **Quero** remover de uma vez todas as tarefas concluídas,
- **Para** manter a lista enxuta.

**Critérios de Aceitação:**
- **[CA-01] Remoção em lote:** ao acionar "Limpar concluídas", todas as tarefas concluídas são removidas sem confirmação e as pendentes permanecem inalteradas.
- **[CA-02] Botão condicional:** o botão "Limpar concluídas" só é exibido quando existe ao menos uma tarefa concluída.
- **[CA-03] Filtro preservado:** ao acionar "Limpar concluídas" estando com o filtro `pendentes` ativo, o redirecionamento volta para `/?filtro=pendentes`.

### [US-009] Paginar listagem

**Narrativa:**
- **Como** usuário local,
- **Quero** ver a lista de tarefas dividida em páginas,
- **Para** navegar com conforto mesmo quando acumulo muitas tarefas.

**Critérios de Aceitação:**
- **[CA-01] Página de 20 tarefas:** com 21 ou mais tarefas no filtro ativo, `GET /` exibe somente as 20 primeiras na ordem de criação, e `GET /?pagina=2` exibe as tarefas da 21ª à 40ª.
- **[CA-02] Navegação entre páginas:** quando o filtro ativo tem mais de uma página, a página principal exibe o texto "Página X de Y", o link "Anterior" (ausente na primeira página) e o link "Próxima" (ausente na última página); os links levam à página vizinha preservando o filtro ativo. Com uma página só (inclusive lista vazia), nenhum desses elementos é exibido.
- **[CA-03] Página inválida:** um valor de `pagina` não numérico ou menor que 1 é tratado como página 1, e um valor maior que o total de páginas é tratado como a última página; em todos os casos a resposta tem status 200.
- **[CA-04] Paginação respeita o filtro:** o total de páginas e as tarefas de cada página consideram apenas as tarefas do filtro ativo, e os links de filtro levam sempre à página 1 do filtro escolhido.
- **[CA-05] Contador independente da página:** o contador de pendentes (US-007) mostra o total de pendentes independentemente da página exibida.
- **[CA-06] Criar leva à última página:** ao criar uma tarefa, o redirecionamento vai para a última página do filtro ativo (ex.: com 20 tarefas e o filtro `todas`, criar a 21ª redireciona para `/?filtro=todas&pagina=2`), onde a nova tarefa é exibida quando o filtro é `todas` ou `pendentes`.
- **[CA-07] Página preservada nas demais ações:** ao concluir/reabrir, editar, excluir ou limpar concluídas estando na página P > 1, o redirecionamento volta para o mesmo filtro e para `pagina=P`; se, após a ação, a página P deixar de existir, é exibida a última página válida (conforme CA-03).

## 4. Requisitos funcionais

| ID | Descrição | USs relacionadas |
|---|---|---|
| RF-001 | O sistema deve permitir criar tarefas com título de 1 a 200 caracteres (após trim), iniciando como pendentes. | US-001 |
| RF-002 | O sistema deve persistir as tarefas em banco SQLite em arquivo, cujo caminho é configurável por `TODO_DB_PATH` (padrão `instance/todo.db`), criando o banco e o esquema automaticamente se não existirem. | US-001 |
| RF-003 | O sistema deve listar as tarefas em ordem de criação (mais antiga primeiro), exibindo título e estado. | US-002 |
| RF-004 | O sistema deve permitir alternar o estado de uma tarefa entre pendente e concluída. | US-003 |
| RF-005 | O sistema deve permitir editar o título de uma tarefa com as mesmas regras de validação da criação. | US-004 |
| RF-006 | O sistema deve permitir excluir uma tarefa individualmente, sem confirmação. | US-005 |
| RF-007 | O sistema deve filtrar a listagem por `todas`, `pendentes` ou `concluidas` via query string `filtro`, tratando valores desconhecidos como `todas`. | US-006 |
| RF-008 | O sistema deve exibir o total de tarefas pendentes com concordância de número. | US-007 |
| RF-009 | O sistema deve permitir remover todas as tarefas concluídas em uma única ação. | US-008 |
| RF-010 | Toda ação de escrita bem-sucedida deve responder com redirecionamento 303 para a página principal preservando o filtro ativo e a página; a criação redireciona para a última página do filtro ativo. O parâmetro `pagina` é omitido quando vale 1. | US-001, US-003, US-004, US-005, US-008, US-009 |
| RF-011 | Operações sobre id inexistente devem responder 404 com a página "Tarefa não encontrada.". | US-003, US-004, US-005 |
| RF-012 | A interface deve funcionar integralmente sem JavaScript, apenas com links e formulários HTML, em pt-BR. | todas |
| RF-013 | O sistema deve paginar a listagem com 20 tarefas por página via query string `pagina` (a partir de 1), com links "Anterior"/"Próxima" e o texto "Página X de Y", ajustando valores inválidos para a página 1 ou para a última página. | US-009 |

## 5. Requisitos não funcionais

> Critérios usados pelos validadores de segurança e de vazamento de recursos.

| ID | Categoria | Requisito | Como verificar |
|---|---|---|---|
| RNF-001 | Segurança | Todo acesso ao SQLite usa consultas parametrizadas (`?`); nenhuma entrada do usuário é concatenada/interpolada em SQL. | Revisão de código; teste com título contendo `'); DROP TABLE tarefas; --` persistido literalmente |
| RNF-002 | Segurança | Autoescape do Jinja2 permanece ativo; é proibido usar `|safe`, `Markup` ou `autoescape false` sobre dados do usuário. | Revisão; cenário US-002.CA-04 |
| RNF-003 | Segurança | Todos os formulários `POST` exigem token CSRF válido (Flask-WTF `CSRFProtect`); requisição sem token ou com token inválido responde 400 e não altera dados. | Teste unitário/BDD com CSRF habilitado enviando POST sem token |
| RNF-004 | Segurança | Entradas são validadas no servidor (trim, obrigatório, máx. 200 caracteres; id inteiro); ids não numéricos resultam em 404. | Testes BDD/unitários |
| RNF-005 | Segurança | O servidor de desenvolvimento escuta apenas em `127.0.0.1` por padrão; modo debug desligado por padrão; `SECRET_KEY` lida de `TODO_SECRET_KEY` ou gerada aleatoriamente na inicialização (nunca fixa no código). | Revisão de configuração |
| RNF-006 | Recursos | Cada requisição abre no máximo uma conexão SQLite, fechada obrigatoriamente ao fim da requisição (`teardown_appcontext`), inclusive em caso de erro; arquivos e cursores nunca ficam abertos. | Revisão; teste unitário verificando fechamento |
| RNF-007 | Performance | Com 1000 tarefas no banco, `GET /` responde em < 200 ms (mediana de 5 execuções) em máquina local. | Teste pytest de tempo |
| RNF-008 | Performance | Criar, alternar, editar e excluir uma tarefa respondem em < 100 ms (mediana de 5 execuções) em máquina local. | Teste pytest de tempo |
| RNF-009 | Qualidade | O código passa em `ruff check` e `ruff format --check` sem erros. | Comando de lint |
| RNF-010 | Testabilidade | Testes usam banco SQLite temporário isolado por cenário/teste; nenhum teste depende de estado de outro. | Revisão; execução da suíte em ordem qualquer |
| RNF-011 | Segurança | Toda dependência declarada no `pyproject.toml` tem limite superior de versão maior (no `ruff`, de versão minor), e as dependências travadas no `uv.lock` não têm vulnerabilidades conhecidas. | Comando "Auditoria de dependências" (`uv audit --locked`) sem achados; revisão do `pyproject.toml` |
| RNF-012 | Segurança / Recursos | O corpo de qualquer requisição é limitado a 16 KiB (`MAX_CONTENT_LENGTH`); corpo maior responde 413 com a página em pt-BR "Requisição muito grande." e não altera dados. | Teste pytest enviando POST com corpo > 16 KiB |
| RNF-013 | Segurança | Toda resposta HTTP inclui os cabeçalhos `Content-Security-Policy: default-src 'self'; frame-ancestors 'none'; form-action 'self'; base-uri 'none'`, `X-Frame-Options: DENY`, `X-Content-Type-Options: nosniff` e `Referrer-Policy: same-origin` (inclusive em respostas 303, 400, 404 e 413). | Teste pytest verificando os cabeçalhos em respostas de cada tipo |
| RNF-014 | Recursos / Performance | A listagem lê do banco no máximo uma página de tarefas (20 linhas), com `LIMIT ? OFFSET ?` parametrizados, e obtém o total com `COUNT(*)`; nenhuma consulta carrega a tabela inteira para paginar em memória. | Revisão de código; teste unitário do repositório; RNF-007 continua valendo |

## 6. Premissas, restrições e dependências

- **Premissas:** uso por um único usuário, na própria máquina; navegador moderno qualquer; volume de até alguns milhares de tarefas.
- **Restrições:** Python 3.12 gerenciado por `uv`; sem JavaScript; sem serviços externos; textos da interface em pt-BR.
- **Dependências:** Flask, Jinja2 (via Flask), Flask-WTF; dev: behave, pytest, beautifulsoup4, ruff. SQLite via biblioteca padrão (`sqlite3`). Todas com limite superior de versão (RNF-011). A auditoria de dependências (`uv audit`) consulta a base OSV e exige acesso à rede.

## 7. Fora de escopo

- Login, cadastro e múltiplos usuários.
- Datas de vencimento, prioridades, descrição, tags.
- Múltiplas listas e ordenação manual (arrastar e soltar).
- API REST pública / JSON.
- JavaScript, SPA ou atualizações parciais de página.
- Internacionalização (somente pt-BR).
- Desfazer exclusão e confirmação de exclusão.
- Deploy, empacotamento para produção ou exposição na internet.
- Links numerados de página e tamanho de página configurável pelo usuário.
