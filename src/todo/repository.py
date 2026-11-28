"""Acesso ao banco SQLite."""

import contextlib
import sqlite3
from importlib import resources
from pathlib import Path

from flask import Flask, current_app, g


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


def listar_tarefas() -> list[sqlite3.Row]:
    return get_db().execute("SELECT id, titulo, concluida FROM tarefas ORDER BY id ASC").fetchall()


def alternar_tarefa(tarefa_id: int) -> bool:
    db = get_db()
    cursor = db.execute("UPDATE tarefas SET concluida = 1 - concluida WHERE id = ?", (tarefa_id,))
    db.commit()
    return cursor.rowcount == 1
