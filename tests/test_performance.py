"""Testes de performance (RNF-007 e RNF-008)."""

import statistics
import time

import pytest

from todo import repository

pytestmark = pytest.mark.performance


def mediana_segundos(funcao, n=5):
    funcao()
    tempos = []
    for _ in range(n):
        inicio = time.perf_counter()
        funcao()
        tempos.append(time.perf_counter() - inicio)
    return statistics.median(tempos)


def test_listagem_com_1000_tarefas(app, client):
    with app.app_context():
        db = repository.get_db()
        db.executemany(
            "INSERT INTO tarefas (titulo) VALUES (?)", [(f"Tarefa {i}",) for i in range(1000)]
        )
        db.commit()

    def listar():
        assert client.get("/").status_code == 200

    assert mediana_segundos(listar) < 0.2


def _ids(app):
    with app.app_context():
        return [t["id"] for t in repository.listar_tarefas(None, limite=1000, deslocamento=0)]


def test_operacoes_individuais(app, client, csrf_token):
    def post(url, **dados):
        resposta = client.post(url, data={"csrf_token": csrf_token, **dados})
        assert resposta.status_code == 303

    contador = iter(range(1000))
    criar = mediana_segundos(lambda: post("/tarefas", titulo=f"Nova {next(contador)}"))
    assert criar < 0.1

    alvo = _ids(app)[0]
    assert mediana_segundos(lambda: post(f"/tarefas/{alvo}/alternar")) < 0.1
    assert mediana_segundos(lambda: post(f"/tarefas/{alvo}/editar", titulo="Editada")) < 0.1

    for i in range(6):
        post("/tarefas", titulo=f"Excluir {i}")
    ids = iter(_ids(app)[-6:])
    assert mediana_segundos(lambda: post(f"/tarefas/{next(ids)}/excluir")) < 0.1
