---
id: "0019"
title: "Contagens por estado numa única consulta"
depends_on: []
covers: []
---

# [0019] Contagens por estado numa única consulta

## Contexto

Atende as recomendações 5 e 6 da validação de 2026-11-29. Hoje o `GET /` faz 4 consultas (contagem do filtro, pendentes, concluídas e lista), mas a ADR-0009 fala em "até três". `contar_pendentes()` e `contar_concluidas()` do repositório duplicam `contar_tarefas(concluida)`. Este plano agrega as contagens numa consulta, deriva dela o total de páginas e remove as funções duplicadas. Assim o `GET /` passa a fazer 2 consultas. O comportamento visível não muda e `covers` fica vazio.

## Cenários BDD

Nenhum cenário novo. As suítes `@US-007`, `@US-009`, `@US-010` e `@US-011` já cobrem contagens, paginação e progresso e precisam continuar passando.

## Arquivos a criar ou alterar

| Arquivo | Ação | Motivo |
|---|---|---|
| `src/todo/repository.py` | alterar | Criar `contar_por_estado()`, remover `contar_pendentes()`/`contar_concluidas()` |
| `src/todo/service.py` | alterar | `contagens_por_filtro()` usa a consulta agregada; remover os wrappers `contar_pendentes`/`contar_concluidas` |
| `src/todo/web.py` | alterar | `_renderizar_inicio` deriva o total de páginas das contagens |
| `tests/test_service.py` | alterar | Ajustar testes que usavam os wrappers removidos |
| `tests/test_repositorio.py` | alterar | Teste de `contar_por_estado` e teste de número de consultas do `GET /` |
| `docs/ARCHITECTURE.md` | alterar | Seção "Paginação": total de páginas calculado a partir das contagens agregadas |

## Passos de implementação

1. Em `src/todo/repository.py`, remover `contar_pendentes()` e `contar_concluidas()` e adicionar:
   ```python
   def contar_por_estado() -> tuple[int, int]:
       """Retorna (pendentes, concluidas) numa única consulta."""
       linha = (
           get_db()
           .execute(
               "SELECT COALESCE(SUM(concluida = 0), 0), COALESCE(SUM(concluida = 1), 0) "
               "FROM tarefas"
           )
           .fetchone()
       )
       return linha[0], linha[1]
   ```
   Manter `contar_tarefas(concluida)`, que `service.total_paginas` usa no redirect da criação.
2. Em `src/todo/service.py`:
   - Remover `contar_pendentes()` e `contar_concluidas()`.
   - Reescrever:
     ```python
     def contagens_por_filtro() -> dict[str, int]:
         pendentes, concluidas = repository.contar_por_estado()
         return {"todas": pendentes + concluidas, "pendentes": pendentes, "concluidas": concluidas}
     ```
   - Rodar `grep -rn "contar_pendentes\|contar_concluidas" src features tests` e confirmar que não sobrou nenhum uso.
3. Em `src/todo/web.py`, na função `_renderizar_inicio`, trocar as duas primeiras linhas por:
   ```python
   contagens = service.contagens_por_filtro()
   total = service.calcular_total_paginas(contagens[service.normalizar_filtro(filtro)])
   ```
   O resto da função não muda. `criar()` continua usando `service.total_paginas(filtro)` no redirect.
4. Em `tests/test_service.py`:
   - Em `test_contar_pendentes`, trocar `service.contar_pendentes()` por `service.contagens_por_filtro()["pendentes"]`.
   - Em `test_limpar_concluidas_em_lote`, trocar `service.contar_concluidas()` por `service.contagens_por_filtro()["concluidas"]`.
5. Em `tests/test_repositorio.py`, adicionar:
   - `test_contar_por_estado(app)`: com banco vazio, `repository.contar_por_estado() == (0, 0)`. Depois de criar 3 tarefas e alternar 1, o resultado é `(2, 1)`.
   - `test_index_faz_duas_consultas(app, client, monkeypatch)`:
     ```python
     def test_index_faz_duas_consultas(app, client, monkeypatch):
         with app.app_context():
             for i in range(3):
                 repository.criar_tarefa(f"t{i}")
         consultas = []
         original = repository.get_db

         def get_db_rastreado():
             conn = original()
             conn.set_trace_callback(consultas.append)
             return conn

         monkeypatch.setattr(repository, "get_db", get_db_rastreado)
         assert client.get("/?filtro=pendentes").status_code == 200
         selects = [c for c in consultas if c.lstrip().upper().startswith("SELECT")]
         assert len(selects) == 2, selects
     ```
6. Em `docs/ARCHITECTURE.md`, seção "Paginação", segundo item: trocar "a partir de `COUNT(*)` do filtro ativo" por "a partir das contagens por estado, obtidas numa única consulta agregada (`repository.contar_por_estado()`), que também alimentam os filtros e o progresso; o `GET /` faz 2 consultas (contagens e lista paginada). O redirect da criação usa `COUNT(*)` do filtro ativo". Não alterar o texto da ADR-0009, que segue válido ("até três").
7. Rodar a Definição de pronto.

## ADRs aplicáveis

- ADR-0003: SQL parametrizado, sem f-strings. A consulta nova não tem parâmetros e é literal.
- ADR-0009: no máximo três consultas por `GET /`. Ficam duas.
- ADR-0002: rotas sem SQL. O SQL fica no repositório e as regras no serviço.

## Definição de pronto

- [ ] Suíte BDD completa passando (`uv run behave`)
- [ ] `uv run pytest` passando, incluindo `test_contar_por_estado` e `test_index_faz_duas_consultas`
- [ ] `uv run ruff check . && uv run ruff format --check .` sem erros
- [ ] Nenhuma referência a `contar_pendentes`/`contar_concluidas` em `src/`, `features/` ou `tests/`
- [ ] Nenhuma violação das ADRs listadas
