"""Rotas web."""

from flask import Blueprint, redirect, render_template, request, url_for

from todo import service

bp = Blueprint("web", __name__)


def redirecionar_para_inicio(filtro_bruto):
    return redirect(
        url_for("web.index", filtro=service.normalizar_filtro(filtro_bruto)),
        code=303,
    )


def _renderizar_inicio(filtro, *, erro=None, titulo_digitado="", status=200):
    return (
        render_template(
            "index.html",
            tarefas=service.listar_tarefas(),
            filtro=filtro,
            erro=erro,
            titulo_digitado=titulo_digitado,
        ),
        status,
    )


@bp.get("/")
def index():
    return _renderizar_inicio(service.normalizar_filtro(request.args.get("filtro")))


@bp.post("/tarefas")
def criar():
    titulo = request.form.get("titulo", "")
    filtro = service.normalizar_filtro(request.form.get("filtro"))
    try:
        service.criar_tarefa(titulo)
    except service.ErroValidacao as e:
        return _renderizar_inicio(filtro, erro=e.mensagem, titulo_digitado=titulo, status=400)
    return redirecionar_para_inicio(filtro)
