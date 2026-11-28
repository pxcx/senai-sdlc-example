---
id: "0005"
title: "Contador de pendentes"
depends_on: ["0004"]
covers: [US-007.CA-01, US-007.CA-02]
---

# [0005] Contador de pendentes

## Contexto

A página principal passa a mostrar quantas tarefas estão pendentes, com concordância de número ("1 tarefa pendente" ou "N tarefas pendentes"). A contagem considera sempre todas as tarefas, qualquer que seja o filtro ativo.

## Cenários BDD

> O `test-implementer` transcreve estes cenários para `.feature`. Texto dos passos em pt-BR, palavras-chave em inglês.

```gherkin
@US-007
Feature: Contador de pendentes

  @US-007.CA-01
  Scenario: Nenhuma pendente
    Given que não existem tarefas
    When eu acesso a página principal
    Then o contador exibe "0 tarefas pendentes"

  @US-007.CA-01
  Scenario: Exatamente uma pendente
    Given que existe a tarefa pendente "Única"
    When eu acesso a página principal
    Then o contador exibe "1 tarefa pendente"

  @US-007.CA-01
  Scenario: Várias pendentes
    Given que existe a tarefa pendente "A"
    And que existe a tarefa pendente "B"
    And que existe a tarefa concluída "C"
    When eu acesso a página principal
    Then o contador exibe "2 tarefas pendentes"

  @US-007.CA-02
  Scenario: Independente do filtro
    Given que existe a tarefa pendente "A"
    And que existe a tarefa pendente "B"
    And que existe a tarefa concluída "C"
    When eu acesso a página principal com o filtro "concluidas"
    Then o contador exibe "2 tarefas pendentes"
```

## Arquivos a criar ou alterar

| Arquivo | Ação | Motivo |
|---|---|---|
| `src/todo/repository.py` | alterar | `contar_pendentes` |
| `src/todo/service.py` | alterar | `contar_pendentes` |
| `src/todo/web.py` | alterar | Passar `pendentes` ao template |
| `src/todo/templates/index.html` | alterar | `p.contador` |
| `features/contador_pendentes.feature` | criar | Cenários US-007 |
| `features/steps/tarefas_steps.py` | alterar | Step do contador |
| `tests/test_service.py` | alterar | Contagem |

## Passos de implementação

1. Em `repository.py`, `contar_pendentes() -> int`: executa `SELECT COUNT(*) FROM tarefas WHERE concluida = 0` e retorna `fetchone()[0]`.
2. Em `service.py`, `contar_pendentes()`: delega ao repositório.
3. Em `web._renderizar_inicio`, passar `pendentes=service.contar_pendentes()` ao template. O valor não depende do filtro.
4. Em `index.html`, logo após `nav.filtros`, incluir `<p class="contador">{{ pendentes }} {{ 'tarefa pendente' if pendentes == 1 else 'tarefas pendentes' }}</p>`.
5. Em `tarefas_steps.py`, `@then('o contador exibe "{texto}"')`: verifica `" ".join(pagina.select_one("p.contador").get_text().split()) == texto`.
6. Criar `features/contador_pendentes.feature`.
7. Em `tests/test_service.py`: a contagem é 0 com o banco vazio e 2 com duas pendentes e uma concluída.
8. Rodar a DoD.

## ADRs aplicáveis

- ADR-0002: texto em pt-BR; a lógica fica fora da rota.
- ADR-0003: SQL fixo.
- ADR-0004: seletor `p.contador`.

## Definição de pronto

- [ ] `uv run behave --tags=@US-007` passando
- [ ] Suite BDD completa passando (`uv run behave`)
- [ ] `uv run pytest` passando
- [ ] `uv run ruff check . && uv run ruff format --check .` sem erros
- [ ] Nenhuma violação das ADRs listadas
