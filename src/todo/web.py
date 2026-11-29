"""Rotas web."""

from flask import Blueprint, abort, redirect, render_template, request, url_for

from todo import service

bp = Blueprint("web", __name__)


@bp.app_template_global()
def url_inicio(filtro, pagina=1):
    parametros = {"filtro": filtro}
    if pagina > 1:
        parametros["pagina"] = pagina
    return url_for("web.index", **parametros)


def redirecionar_para_inicio(filtro_bruto):
    return redirect(url_inicio(service.normalizar_filtro(filtro_bruto)), code=303)


def _renderizar_inicio(filtro, pagina_bruta=None, *, erro=None, titulo_digitado="", status=200):
    total = service.total_paginas(filtro)
    pagina = service.normalizar_pagina(pagina_bruta, total)
    return (
        render_template(
            "index.html",
            tarefas=service.listar_tarefas(filtro, pagina),
            pagina=pagina,
            total_paginas=total,
            opcoes_filtro=service.OPCOES_FILTRO,
            filtro=filtro,
            pendentes=service.contar_pendentes(),
            concluidas=service.contar_concluidas(),
            erro=erro,
            titulo_digitado=titulo_digitado,
        ),
        status,
    )


@bp.get("/")
def index():
    return _renderizar_inicio(
        service.normalizar_filtro(request.args.get("filtro")), request.args.get("pagina")
    )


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


@bp.get("/tarefas/<int:tarefa_id>/editar")
def editar(tarefa_id):
    tarefa = service.obter_tarefa(tarefa_id)
    if tarefa is None:
        abort(404)
    filtro = service.normalizar_filtro(request.args.get("filtro"))
    return render_template(
        "editar.html", tarefa=tarefa, filtro=filtro, titulo_digitado=tarefa["titulo"], erro=None
    )


@bp.post("/tarefas/<int:tarefa_id>/editar")
def salvar_edicao(tarefa_id):
    tarefa = service.obter_tarefa(tarefa_id)
    if tarefa is None:
        abort(404)
    titulo = request.form.get("titulo", "")
    filtro = service.normalizar_filtro(request.form.get("filtro"))
    try:
        service.editar_titulo(tarefa_id, titulo)
    except service.ErroValidacao as e:
        return (
            render_template(
                "editar.html", tarefa=tarefa, filtro=filtro, titulo_digitado=titulo, erro=e.mensagem
            ),
            400,
        )
    return redirecionar_para_inicio(filtro)


@bp.post("/tarefas/<int:tarefa_id>/excluir")
def excluir(tarefa_id):
    if not service.excluir_tarefa(tarefa_id):
        abort(404)
    return redirecionar_para_inicio(request.form.get("filtro"))


@bp.post("/tarefas/limpar-concluidas")
def limpar_concluidas():
    service.limpar_concluidas()
    return redirecionar_para_inicio(request.form.get("filtro"))


@bp.app_errorhandler(404)
def nao_encontrada(_erro):
    return render_template("404.html"), 404


@bp.app_errorhandler(413)
def requisicao_muito_grande(_erro):
    return render_template("413.html"), 413
