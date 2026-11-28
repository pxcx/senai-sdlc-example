"""Rotas web."""

from flask import Blueprint, abort, redirect, render_template, request, url_for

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
            tarefas=service.listar_tarefas(filtro),
            opcoes_filtro=service.OPCOES_FILTRO,
            filtro=filtro,
            pendentes=service.contar_pendentes(),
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


@bp.post("/tarefas/<int:tarefa_id>/alternar")
def alternar(tarefa_id):
    if not service.alternar_tarefa(tarefa_id):
        abort(404)
    return redirecionar_para_inicio(request.form.get("filtro"))


@bp.app_errorhandler(404)
def nao_encontrada(_erro):
    return render_template("404.html"), 404
