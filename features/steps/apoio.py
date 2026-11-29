"""Funções de apoio aos steps (não define steps)."""

import sqlite3
from contextlib import closing
from datetime import date
from urllib.parse import urlsplit

from bs4 import BeautifulSoup

REDIRECTS = {301, 302, 303, 307, 308}
HOJE_PADRAO = date(2026, 11, 28)


def config_teste(db_path):
    return {"TODO_DB_PATH": db_path, "TESTING": True, "HOJE": lambda: HOJE_PADRAO}


def sopa(resposta):
    return BeautifulSoup(resposta.get_data(as_text=True), "html.parser")


def registrar_resposta(context, resposta):
    context.resposta_acao = resposta
    if resposta.status_code in REDIRECTS:
        resposta = context.cliente.get(resposta.headers["Location"])
    context.resposta = resposta
    context.pagina = sopa(resposta)


def caminho_redirect(resposta) -> str:
    partes = urlsplit(resposta.headers["Location"])
    return partes.path + (f"?{partes.query}" if partes.query else "")


def extrair_csrf_token(pagina) -> str:
    campo = pagina.select_one('input[name="csrf_token"]')
    assert campo is not None, "campo csrf_token não encontrado na página"
    return campo["value"]


def submeter_formulario(context, formulario, **campos):
    dados = {i["name"]: i.get("value", "") for i in formulario.select("input[name]")}
    dados.update(campos)
    registrar_resposta(context, context.cliente.post(formulario["action"], data=dados))


def consultar_banco(context, sql, params=()):
    with closing(sqlite3.connect(context.db_path)) as conexao:
        return conexao.execute(sql, params).fetchall()


def inserir_tarefas(context, titulos, concluida=False):
    with closing(sqlite3.connect(context.db_path)) as conexao:
        conexao.executemany(
            "INSERT INTO tarefas (titulo, concluida) VALUES (?, ?)",
            [(titulo, int(concluida)) for titulo in titulos],
        )
        conexao.commit()


def encontrar_item_tarefa(pagina, titulo):
    for item in pagina.select("li.tarefa"):
        span = item.select_one("span.titulo")
        if span is not None and span.get_text() == titulo:
            return item
    raise AssertionError(f"tarefa {titulo!r} não encontrada na lista")
