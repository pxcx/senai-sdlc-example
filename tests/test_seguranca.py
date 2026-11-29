import sqlite3
from contextlib import closing

import pytest

from todo import CABECALHOS_SEGURANCA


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


def test_corpo_grande_retorna_413(client, app, csrf_token):
    resposta = client.post("/tarefas", data={"titulo": "a" * 20_000, "csrf_token": csrf_token})
    assert resposta.status_code == 413
    assert "Requisição muito grande." in resposta.get_data(as_text=True)
    assert _titulos(app) == []


def test_corpo_grande_sem_token_retorna_413(client, app):
    resposta = client.post("/tarefas", data={"titulo": "a" * 20_000})
    assert resposta.status_code == 413
    assert _titulos(app) == []


def test_corpo_no_limite_e_aceito(client, app, csrf_token):
    resposta = client.post("/tarefas", data={"titulo": "a" * 200, "csrf_token": csrf_token})
    assert resposta.status_code == 303


def _resp_200(client, _token):
    return client.get("/")


def _resp_303(client, token):
    return client.post("/tarefas", data={"titulo": "ok", "csrf_token": token})


def _resp_400(client, _token):
    return client.post("/tarefas", data={"titulo": "ok"})


def _resp_404(client, _token):
    return client.get("/tarefas/999/editar")


def _resp_413(client, token):
    return client.post("/tarefas", data={"titulo": "a" * 20_000, "csrf_token": token})


@pytest.mark.parametrize(
    ("funcao", "status"),
    [(_resp_200, 200), (_resp_303, 303), (_resp_400, 400), (_resp_404, 404), (_resp_413, 413)],
)
def test_cabecalhos_de_seguranca(client, csrf_token, funcao, status):
    resposta = funcao(client, csrf_token)
    assert resposta.status_code == status
    for nome, valor in CABECALHOS_SEGURANCA.items():
        assert resposta.headers[nome] == valor
