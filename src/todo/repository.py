"""Acesso ao banco SQLite."""

import contextlib
import sqlite3
from importlib import resources
from pathlib import Path

from flask import Flask, current_app, g

_SELECT_TAREFAS = "SELECT id, titulo, concluida FROM tarefas ORDER BY id ASC LIMIT ? OFFSET ?"
_SELECT_TAREFAS_POR_ESTADO = (
    "SELECT id, titulo, concluida FROM tarefas WHERE concluida = ? ORDER BY id ASC LIMIT ? OFFSET ?"
)


def init_db(db_path: str) -> None:
    Path(db_path).parent.mkdir(parents=True, exist_ok=True)
    ddl = resources.files("todo").joinpath("schema.sql").read_text(encoding="utf-8")
    with contextlib.closing(sqlite3.connect(db_path)) as conn:
        conn.executescript(ddl)
        conn.commit()


def get_db() -> sqlite3.Connection:
    if "db" not in g:
        conn = sqlite3.connect(current_app.config["TODO_DB_PATH"])
        conn.row_factory = sqlite3.Row
        g.db = conn
    return g.db


def close_db(_exc: BaseException | None = None) -> None:
    conn = g.pop("db", None)
    if conn is not None:
        conn.close()


def init_app(app: Flask) -> None:
    app.teardown_appcontext(close_db)
    init_db(app.config["TODO_DB_PATH"])


def criar_tarefa(titulo: str) -> int:
    db = get_db()
    cursor = db.execute("INSERT INTO tarefas (titulo) VALUES (?)", (titulo,))
    db.commit()
    return cursor.lastrowid


def listar_tarefas(concluida: bool | None, *, limite: int, deslocamento: int) -> list[sqlite3.Row]:
    db = get_db()
    if concluida is None:
        return db.execute(_SELECT_TAREFAS, (limite, deslocamento)).fetchall()
    return db.execute(_SELECT_TAREFAS_POR_ESTADO, (int(concluida), limite, deslocamento)).fetchall()


def contar_tarefas(concluida: bool | None) -> int:
    db = get_db()
    if concluida is None:
        return db.execute("SELECT COUNT(*) FROM tarefas").fetchone()[0]
    return db.execute(
        "SELECT COUNT(*) FROM tarefas WHERE concluida = ?", (int(concluida),)
    ).fetchone()[0]


def alternar_tarefa(tarefa_id: int) -> bool:
    db = get_db()
    cursor = db.execute("UPDATE tarefas SET concluida = 1 - concluida WHERE id = ?", (tarefa_id,))
    db.commit()
    return cursor.rowcount == 1


def contar_pendentes() -> int:
    return get_db().execute("SELECT COUNT(*) FROM tarefas WHERE concluida = 0").fetchone()[0]


def obter_tarefa(tarefa_id: int) -> sqlite3.Row | None:
    return (
        get_db()
        .execute("SELECT id, titulo, concluida FROM tarefas WHERE id = ?", (tarefa_id,))
        .fetchone()
    )


def atualizar_titulo(tarefa_id: int, titulo: str) -> bool:
    db = get_db()
    cursor = db.execute("UPDATE tarefas SET titulo = ? WHERE id = ?", (titulo, tarefa_id))
    db.commit()
    return cursor.rowcount == 1


def excluir_tarefa(tarefa_id: int) -> bool:
    db = get_db()
    cursor = db.execute("DELETE FROM tarefas WHERE id = ?", (tarefa_id,))
    db.commit()
    return cursor.rowcount == 1


def contar_concluidas() -> int:
    return get_db().execute("SELECT COUNT(*) FROM tarefas WHERE concluida = 1").fetchone()[0]


def limpar_concluidas() -> int:
    db = get_db()
    cursor = db.execute("DELETE FROM tarefas WHERE concluida = 1")
    db.commit()
    return cursor.rowcount
