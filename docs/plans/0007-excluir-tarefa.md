---
id: "0007"
title: "Excluir tarefa"
depends_on: ["0006"]
covers: [US-005.CA-01, US-005.CA-02]
---

# [0007] Excluir tarefa

## Contexto

Adiciona a exclusão individual de tarefas, sem confirmação, com 404 para id inexistente. Com todas as operações individuais já prontas, este plano também adiciona os testes de performance de RNF-007 e RNF-008.

## Cenários BDD

> O `test-implementer` transcreve estes cenários para `.feature`. Texto dos passos em pt-BR, palavras-chave em inglês.

```gherkin
@US-005
Feature: Excluir tarefa

  @US-005.CA-01
  Scenario: Exclusão
    Given que existe a tarefa pendente "Descartável"
    And que existe a tarefa pendente "Importante"
    When eu aciono "Excluir" na tarefa "Descartável"
    Then sou redirecionado para "/?filtro=todas"
    And a lista não exibe a tarefa "Descartável"
    And a lista exibe a tarefa "Importante"
    And o banco não contém tarefa com título "Descartável"

  @US-005.CA-02
  Scenario: Tarefa inexistente
    Given que não existem tarefas
    When eu envio um POST para "/tarefas/999/excluir"
    Then a resposta tem status 404
    And a página exibe a mensagem "Tarefa não encontrada."
```

## Arquivos a criar ou alterar

| Arquivo | Ação | Motivo |
|---|---|---|
| `src/todo/repository.py` | alterar | `excluir_tarefa` |
| `src/todo/service.py` | alterar | `excluir_tarefa` |
| `src/todo/web.py` | alterar | `POST /tarefas/<int:tarefa_id>/excluir` |
| `src/todo/templates/index.html` | alterar | Formulário "Excluir" |
| `features/excluir_tarefa.feature` | criar | Cenários US-005 |
| `features/steps/tarefas_steps.py` | alterar | Step de verificação no banco |
| `tests/test_performance.py` | criar | RNF-007 e RNF-008 |

## Passos de implementação

1. Em `repository.py`, `excluir_tarefa(tarefa_id) -> bool`: executa `DELETE FROM tarefas WHERE id = ?`, faz `commit()` e retorna `rowcount == 1`.
2. Em `service.py`, `excluir_tarefa(tarefa_id)`: delega ao repositório.
3. Em `web.py`, `@bp.post("/tarefas/<int:tarefa_id>/excluir") def excluir(tarefa_id)`: se a exclusão falhar, chama `abort(404)`; senão retorna `redirecionar_para_inicio(request.form.get("filtro"))`.
4. Em `index.html`, em cada `li` e depois de `a.editar`, incluir:
   ```html
   <form class="form-excluir" method="post" action="{{ url_for('web.excluir', tarefa_id=tarefa.id) }}">
     <input type="hidden" name="csrf_token" value="{{ csrf_token() }}">
     <input type="hidden" name="filtro" value="{{ filtro }}">
     <button type="submit" class="excluir">Excluir</button>
   </form>
   ```
5. Em `tarefas_steps.py`, `@then('o banco não contém tarefa com título "{titulo}"')`: `consultar_banco(context, "SELECT COUNT(*) FROM tarefas WHERE titulo = ?", (titulo,))` retorna `[(0,)]`.
6. Criar `features/excluir_tarefa.feature`. A ação usa o step `eu aciono "{botao}" na tarefa "{titulo}"`, que já existe.
7. Criar `tests/test_performance.py`, com todos os testes marcados `@pytest.mark.performance`:
   - Helper `mediana_segundos(funcao, n=5)`: faz 1 chamada de aquecimento sem medir, depois mede `n` chamadas com `time.perf_counter()` e retorna `statistics.median`.
   - RNF-007:
     - Dentro de `app.app_context()`, inserir 1000 tarefas com `db.executemany("INSERT INTO tarefas (titulo) VALUES (?)", ...)` e `commit()`.
     - Medir `client.get("/")`; cada chamada deve retornar 200.
     - A mediana deve ser `< 0.2`.
   - RNF-008, usando as fixtures `client` e `csrf_token`:
     - Medir criar, alternar, editar e excluir; cada medição deve ter mediana `< 0.1`.
     - Cada POST deve retornar 303.
     - Alternar e editar repetem a operação sobre a mesma tarefa.
     - Para excluir, criar 6 tarefas antes (1 de aquecimento + 5) e excluir um id diferente em cada chamada.
     - Obter os ids com `repository.listar_tarefas()` dentro de `app.app_context()`.
8. Rodar a DoD.

## ADRs aplicáveis

- ADR-0002: exclusão por POST, sem confirmação e sem JS.
- ADR-0003: SQL parametrizado.
- ADR-0004: seletores `form.form-excluir` e `button.excluir`.
- ADR-0005: performance medida pela mediana de 5 execuções com o test client.
- ADR-0006: o formulário inclui `csrf_token`; os testes de performance usam token real.

## Definição de pronto

- [ ] `uv run behave --tags=@US-005` passando
- [ ] Suite BDD completa passando (`uv run behave`)
- [ ] `uv run pytest` passando, incluindo os testes `performance`
- [ ] `uv run ruff check . && uv run ruff format --check .` sem erros
- [ ] Nenhuma violação das ADRs listadas
