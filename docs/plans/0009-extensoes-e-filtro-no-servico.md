---
id: "0009"
title: "Extensões e tradução do filtro no serviço"
depends_on: ["0008"]
covers: []
---

# [0009] Extensões e tradução do filtro no serviço

## Contexto

Refatoração sem mudança de comportamento, vinda das recomendações 7 e 8 da validação de 2026-11-28. A instância `CSRFProtect` vai para `src/todo/extensions.py`, o que elimina o `noqa: E402`. A tradução do filtro (`todas`/`pendentes`/`concluidas`) para `concluida: bool | None` passa para o serviço, e o repositório deixa de conhecer o vocabulário de filtros. Não há CA novo: a suíte BDD atual precisa continuar passando sem alteração. A ADR-0007 é só documental e não exige código neste plano.

## Cenários BDD

Nenhum cenário novo. Os cenários existentes de `features/` (em especial `@US-006` e `@US-008`) são a rede de segurança e não podem ser alterados neste plano.

## Arquivos a criar ou alterar

| Arquivo | Ação | Motivo |
|---|---|---|
| `src/todo/extensions.py` | criar | Instância global `csrf = CSRFProtect()` (ADR-0006) |
| `src/todo/__init__.py` | alterar | Importar `csrf` de `extensions`; imports no topo, sem `noqa` |
| `src/todo/service.py` | alterar | `concluida_do_filtro`; `listar_tarefas` traduz o filtro |
| `src/todo/repository.py` | alterar | `listar_tarefas(concluida: bool \| None = None)` |
| `tests/test_repositorio.py` | alterar | Testes de `listar_tarefas` por estado |
| `tests/test_service.py` | alterar | Teste de `concluida_do_filtro` |

## Passos de implementação

1. Criar `src/todo/extensions.py`:
   ```python
   """Extensões Flask compartilhadas pela aplicação."""

   from flask_wtf import CSRFProtect

   csrf = CSRFProtect()
   ```
2. Em `src/todo/__init__.py`, remover `from flask_wtf import CSRFProtect`, a linha `csrf = CSRFProtect()` e o `# noqa: E402`. Deixar todos os imports no topo, nesta ordem:
   ```python
   import os
   import secrets
   from collections.abc import Mapping
   from typing import Any

   from flask import Flask

   from . import repository, web
   from .extensions import csrf
   ```
   O corpo de `create_app` não muda (continua chamando `csrf.init_app(app)`). Se o `ruff check` acusar `I001`, reordene os imports como a mensagem indicar.
3. Em `src/todo/repository.py`:
   - Trocar `_SELECT_FILTRADO` por duas constantes:
     ```python
     _SELECT_TAREFAS = "SELECT id, titulo, concluida FROM tarefas ORDER BY id ASC"
     _SELECT_TAREFAS_POR_ESTADO = (
         "SELECT id, titulo, concluida FROM tarefas WHERE concluida = ? ORDER BY id ASC"
     )
     ```
   - Reescrever `listar_tarefas`:
     ```python
     def listar_tarefas(concluida: bool | None = None) -> list[sqlite3.Row]:
         db = get_db()
         if concluida is None:
             return db.execute(_SELECT_TAREFAS).fetchall()
         return db.execute(_SELECT_TAREFAS_POR_ESTADO, (int(concluida),)).fetchall()
     ```
   - Conferir que não sobra nenhum literal `"todas"`, `"pendentes"` ou `"concluidas"` no arquivo.
4. Em `src/todo/service.py`, logo depois de `OPCOES_FILTRO`, adicionar:
   ```python
   _CONCLUIDA_POR_FILTRO = {"todas": None, "pendentes": False, "concluidas": True}
   ```
   e a função (depois de `normalizar_filtro`):
   ```python
   def concluida_do_filtro(filtro) -> bool | None:
       return _CONCLUIDA_POR_FILTRO[normalizar_filtro(filtro)]
   ```
   Reescrever `listar_tarefas(filtro=None)` como `return repository.listar_tarefas(concluida_do_filtro(filtro))`.
5. Em `tests/test_repositorio.py`, adicionar `test_listar_tarefas_por_estado(app)`: dentro de `app.app_context()`, criar 2 tarefas com `repository.criar_tarefa`, concluir a segunda com `repository.alternar_tarefa` e verificar que `listar_tarefas(None)` retorna os 2 ids em ordem, `listar_tarefas(False)` só o primeiro e `listar_tarefas(True)` só o segundo. Importar `from todo import repository` (manter o import existente de `get_db`).
6. Em `tests/test_service.py`, adicionar um teste parametrizado `test_concluida_do_filtro` com os pares `("todas", None)`, `("pendentes", False)`, `("concluidas", True)`, `("xyz", None)` e `(None, None)`, comparando com `is`.
7. Rodar a Definição de pronto. Nenhum arquivo de `features/` muda.

## ADRs aplicáveis

- ADR-0006: `CSRFProtect` definido em `src/todo/extensions.py` e inicializado na factory com `csrf.init_app(app)`.
- ADR-0003: SQL fixo e parametrizado com `?`; sem f-strings.
- ADR-0002: rotas sem SQL e sem regra de negócio; a tradução do filtro fica no serviço.
- ADR-0005: ruff sem `noqa` novo.

## Definição de pronto

- [ ] Suite BDD completa passando sem alterar arquivos de `features/` (`uv run behave`)
- [ ] `uv run pytest` passando
- [ ] `uv run ruff check . && uv run ruff format --check .` sem erros
- [ ] `src/todo/__init__.py` sem `noqa` e com `csrf` importado de `todo.extensions`
- [ ] `src/todo/repository.py` sem os literais `"todas"`, `"pendentes"` e `"concluidas"`
- [ ] Nenhuma violação das ADRs listadas
