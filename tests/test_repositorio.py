import contextlib
import sqlite3

import pytest

from todo import create_app, repository
from todo.repository import get_db


def test_tabela_tarefas_existe(tmp_path, app):
    with contextlib.closing(sqlite3.connect(app.config["TODO_DB_PATH"])) as conn:
        linhas = conn.execute(
            "SELECT name FROM sqlite_master WHERE type='table' AND name='tarefas'"
        ).fetchall()
    assert linhas == [("tarefas",)]


def test_cria_diretorio_pai(tmp_path):
    caminho = tmp_path / "a" / "b" / "todo.db"
    create_app({"TODO_DB_PATH": str(caminho), "TESTING": True})
    assert caminho.exists()


def test_conexao_unica_e_fechada(app):
    with app.app_context():
        conn = get_db()
        assert get_db() is conn
    with pytest.raises(sqlite3.ProgrammingError):
        conn.execute("SELECT 1")


def test_conexao_fechada_com_erro(app):
    with pytest.raises(RuntimeError), app.app_context():
        conn = get_db()
        raise RuntimeError("falha")
    with pytest.raises(sqlite3.ProgrammingError):
        conn.execute("SELECT 1")


def test_listar_tarefas_por_estado(app):
    with app.app_context():
        a = repository.criar_tarefa("a")
        b = repository.criar_tarefa("b")
        repository.alternar_tarefa(b)
        assert [t["id"] for t in repository.listar_tarefas(None)] == [a, b]
        assert [t["id"] for t in repository.listar_tarefas(False)] == [a]
        assert [t["id"] for t in repository.listar_tarefas(True)] == [b]
