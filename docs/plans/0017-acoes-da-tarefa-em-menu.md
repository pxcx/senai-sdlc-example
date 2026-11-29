---
id: "0017"
title: "Ações da tarefa com ícones e menu \"Mais ações\""
depends_on: ["0014"]
covers: [US-013.CA-02, US-013.CA-03]
---

# [0017] Ações da tarefa com ícones e menu "Mais ações"

## Contexto

Entrega a US-013.CA-02 e CA-03 (RF-017, RNF-015, ADR-0010). Cada linha de tarefa passa a ter:
- botão de alternância de ícone, sempre visível;
- título com id próprio;
- botão "Mais ações", que abre por `popovertarget` um `div[popover]` com "Editar" e "Excluir".

No desktop, o CSS exibe esse bloco em linha e esconde "Mais ações". Todos os controles de ícone têm o nome em texto visualmente oculto e `aria-describedby` apontando para o título. Sem JavaScript e sem mudar a CSP.

## Cenários BDD

> Acrescentar em `features/us-013-interface-responsiva.feature`, criado no 0014.

```gherkin
@US-013
Feature: Interface responsiva

  @US-013.CA-02
  Scenario: Editar e excluir agrupados no menu da tarefa
    Given que existe a tarefa pendente "Ler"
    And que existe a tarefa concluída "Pagar"
    When eu acesso a página principal
    Then a tarefa "Ler" tem o botão "Mais ações" ligado ao menu de ações da própria tarefa
    And o menu de ações da tarefa "Ler" contém o link "Editar" e o botão "Excluir"
    And a tarefa "Pagar" tem o botão "Mais ações" ligado ao menu de ações da própria tarefa
    And o menu de ações da tarefa "Pagar" contém o link "Editar" e o botão "Excluir"
    And os ids da página são únicos

  @US-013.CA-02
  Scenario: Excluir pelo menu de ações
    Given que existe a tarefa pendente "Ler"
    And que existe a tarefa pendente "Manter"
    When eu aciono "Excluir" na tarefa "Ler"
    Then sou redirecionado para "/?filtro=todas"
    And a lista não exibe a tarefa "Ler"
    And a lista exibe a tarefa "Manter"

  @US-013.CA-03
  Scenario: Controles de tarefa pendente com nome acessível
    Given que existe a tarefa pendente "Ler"
    When eu acesso a página principal
    Then os controles da tarefa "Ler" têm nome acessível em texto oculto:
      | controle          | texto      |
      | button.alternar   | Concluir   |
      | a.editar          | Editar     |
      | button.excluir    | Excluir    |
      | button.mais-acoes | Mais ações |

  @US-013.CA-03
  Scenario: Controles de tarefa concluída com nome acessível
    Given que existe a tarefa concluída "Pagar"
    When eu acesso a página principal
    Then os controles da tarefa "Pagar" têm nome acessível em texto oculto:
      | controle          | texto      |
      | button.alternar   | Reabrir    |
      | a.editar          | Editar     |
      | button.excluir    | Excluir    |
      | button.mais-acoes | Mais ações |
```

## Arquivos a criar ou alterar

| Arquivo | Ação | Motivo |
|---|---|---|
| `src/todo/templates/index.html` | alterar | Nova linha de tarefa (ícones, título com id, `mais-acoes`, `div[popover]`) |
| `src/todo/static/css/app.css` | alterar | Botões de ícone, popover como folha inferior no mobile e em linha no desktop |
| `features/steps/interface_steps.py` | alterar | Steps de menu, nome acessível e ids únicos |
| `features/us-013-interface-responsiva.feature` | alterar | Cenários acima |

## Passos de implementação

1. **`index.html`:** cada `li.tarefa` (mantendo `class` e `id="tarefa-{{ tarefa.id }}"`) passa a conter, nesta ordem (com `{id}` = `tarefa.id` e campos ocultos `csrf_token`, `filtro` e `pagina` iguais aos atuais):
   ```html
   <form class="form-alternar" method="post" action="{{ url_for('web.alternar', tarefa_id=tarefa.id) }}">
     …campos ocultos…
     <button type="submit" class="alternar" aria-describedby="titulo-tarefa-{id}">
       {% if tarefa.concluida %}<svg aria-hidden="true" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="#FFFFFF" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"><path d="M5 12l5 5L20 7"></path></svg>{% endif %}
       <span class="visualmente-oculto">{{ 'Reabrir' if tarefa.concluida else 'Concluir' }}</span>
     </button>
   </form>
   <span class="titulo" id="titulo-tarefa-{id}">{{ tarefa.titulo }}</span>
   <button type="button" class="mais-acoes" popovertarget="acoes-tarefa-{id}" aria-describedby="titulo-tarefa-{id}">
     <svg aria-hidden="true" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round"><path d="M12 5h.01M12 12h.01M12 19h.01"></path></svg>
     <span class="visualmente-oculto">Mais ações</span>
   </button>
   <div class="acoes-tarefa" id="acoes-tarefa-{id}" popover>
     <a class="editar" href="{{ url_edicao(tarefa.id, filtro, pagina) }}" aria-describedby="titulo-tarefa-{id}">
       <svg aria-hidden="true" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M4 20h4L19 9l-4-4L4 16v4z"></path></svg>
       <span class="visualmente-oculto">Editar</span>
     </a>
     <form class="form-excluir" method="post" action="{{ url_for('web.excluir', tarefa_id=tarefa.id) }}">
       …campos ocultos…
       <button type="submit" class="excluir" aria-describedby="titulo-tarefa-{id}">
         <svg aria-hidden="true" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M4 7h16M10 11v6M14 11v6M6 7l1 13h10l1-13M9 7V4h6v3"></path></svg>
         <span class="visualmente-oculto">Excluir</span>
       </button>
     </form>
   </div>
   ```
   - **Sem texto extra nos controles:** além do `.visualmente-oculto`, nenhum outro texto dentro de cada controle, porque os steps comparam `get_text(strip=True)` com "Concluir", "Reabrir" e "Excluir".
   - **Sem `aria-label`.**
2. **`app.css`.**
   - **Linha:** flex com `button.alternar` como círculo de 24 px de borda `--borda` dentro de um alvo de 44×44 px. Quando concluída, fundo `--destaque` com o check branco. O título ocupa o espaço restante.
   - **Mobile (base):**
     - `.mais-acoes` visível, com 44×44 px;
     - `.acoes-tarefa[popover]` como folha inferior: `position:fixed; inset:auto 0 0 0; margin:0; width:auto; border:0; border-top:1px solid var(--borda); padding:16px; background:var(--superficie)`;
     - dentro dela, `.acoes-tarefa .visualmente-oculto` volta a ser visível (`position:static; width:auto; height:auto; margin:0; overflow:visible; clip:auto; white-space:normal`) para que os itens do menu mostrem ícone e texto;
     - itens com `min-height:44px`;
     - `::backdrop` com leve escurecimento.
   - **Desktop (`@media (min-width: 768px)`):**
     - `.mais-acoes { display:none }`;
     - `.acoes-tarefa[popover], .acoes-tarefa[popover]:not(:popover-open) { display:flex; position:static; inset:auto; margin:0; padding:0; border:0; background:transparent; overflow:visible; width:auto; height:auto; color:inherit }`. A regra de autor sobrescreve o `display:none` do UA.
     - "Editar" e "Excluir" como botões de ícone de 44×44 px com cor `--texto-secundario` e hover `--texto`; o texto permanece oculto.
3. **`interface_steps.py`:** steps novos, todos usando um helper que acha o `li` pelo título com `encontrar_tarefa` (importar de `tarefas_steps`, ou duplicar a lógica em `apoio.py` se o import entre módulos de steps der problema) e extrai `N` de `li["id"]` (`tarefa-N`).
   - `a tarefa "{titulo}" tem o botão "Mais ações" ligado ao menu de ações da própria tarefa`, que verifica:
     - existe `li > button.mais-acoes` com `type="button"`, texto (`strip`) "Mais ações" e `popovertarget == f"acoes-tarefa-{N}"`;
     - `li.select_one(f"#acoes-tarefa-{N}")` existe e tem o atributo `popover`.
   - `o menu de ações da tarefa "{titulo}" contém o link "Editar" e o botão "Excluir"`: dentro de `#acoes-tarefa-{N}` há `a.editar` com texto "Editar" e `form.form-excluir button.excluir` com texto "Excluir".
   - `os controles da tarefa "{titulo}" têm nome acessível em texto oculto:` (com tabela). Para cada linha:
     - `el = li.select_one(controle)` existe;
     - `el.select_one(".visualmente-oculto")` tem o texto esperado e `el.get_text(strip=True)` também;
     - `"aria-label" not in el.attrs`;
     - `el["aria-describedby"] == f"titulo-tarefa-{N}"`;
     - `li.select_one("span.titulo")["id"] == f"titulo-tarefa-{N}"`.
   - `os ids da página são únicos`: a lista de `[t["id"] for t in select("[id]")]` não tem repetidos.
4. **Regressão:** rodar `uv run behave` completo. Os cenários de US-003, US-004, US-005, US-008 e US-009 acionam "Concluir", "Reabrir" e "Excluir" e seguem `a.editar`, e precisam continuar verdes sem mudança nos steps. O cenário de US-013.CA-04 passa a cobrir os novos ícones das linhas.

## ADRs aplicáveis

- ADR-0002: sem JavaScript; o menu usa só `popover` e `popovertarget` (HTML).
- ADR-0004: seletores `li.tarefa`, `span.titulo`, `button.alternar`, `a.editar`, `form-excluir` e os textos dos controles preservados.
- ADR-0008: sem `style` inline; CSP inalterada.
- ADR-0010: `div[popover]` em linha no desktop por CSS; sem suporte a `popover`, as ações ficam visíveis.

## Definição de pronto

- [ ] Cenários passando: `uv run behave --tags=@US-013.CA-02` e `uv run behave --tags=@US-013.CA-03`
- [ ] Suite BDD completa passando (`uv run behave`), incluindo `@US-013.CA-04` e todos os cenários de ações existentes
- [ ] `uv run pytest` passando
- [ ] Lint limpo (`uv run ruff check . && uv run ruff format --check .`)
- [ ] Nenhuma violação das ADRs listadas; `grep -rn "aria-label" src/todo/templates` sem uso em botões de ícone
