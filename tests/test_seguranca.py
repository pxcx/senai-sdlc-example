import sqlite3
from contextlib import closing


def _titulos(app):
    with closing(sqlite3.connect(app.config["TODO_DB_PATH"])) as con:
        return [r[0] for r in con.execute("SELECT titulo FROM tarefas")]


def test_post_sem_token_retorna_400(client, app):
    resposta = client.post("/tarefas", data={"titulo": "x"})
    assert resposta.status_code == 400
    assert _titulos(app) == []


def test_post_com_token_invalido_retorna_400(client, app):
    resposta = client.post("/tarefas", data={"titulo": "x", "csrf_token": "invalido"})
    assert resposta.status_code == 400
    assert _titulos(app) == []


def test_sql_injection_gravado_literalmente(client, app, csrf_token):
    titulo = "'); DROP TABLE tarefas; --"
    resposta = client.post("/tarefas", data={"titulo": titulo, "csrf_token": csrf_token})
    assert resposta.status_code == 303
    assert _titulos(app) == [titulo]
