from apoio import extrair_csrf_token, registrar_resposta, sopa
from behave import step, then, when


@step("eu acesso a página principal")
def acessar_pagina_principal(context):
    context.url_atual = "/"
    registrar_resposta(context, context.cliente.get("/"))


@then("a resposta tem status {status:d}")
def verificar_status(context, status):
    assert context.resposta_acao.status_code == status, (
        f"esperado {status}, obtido {context.resposta_acao.status_code}"
    )


@step('eu acesso a página principal com o filtro "{filtro}"')
def acessar_com_filtro(context, filtro):
    context.url_atual = f"/?filtro={filtro}"
    registrar_resposta(context, context.cliente.get(context.url_atual))


@step('eu acesso a página principal com o filtro "{filtro}" na página {pagina:d}')
def acessar_com_filtro_e_pagina(context, filtro, pagina):
    context.url_atual = f"/?filtro={filtro}&pagina={pagina}"
    registrar_resposta(context, context.cliente.get(context.url_atual))


@step('eu acesso "{caminho}"')
def acessar_caminho(context, caminho):
    registrar_resposta(context, context.cliente.get(caminho))


@when('eu envio um POST para "{caminho}"')
def enviar_post(context, caminho):
    token = extrair_csrf_token(sopa(context.cliente.get("/")))
    registrar_resposta(context, context.cliente.post(caminho, data={"csrf_token": token}))
