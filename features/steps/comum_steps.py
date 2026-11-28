from apoio import registrar_resposta
from behave import step, then


@step("eu acesso a página principal")
def acessar_pagina_principal(context):
    context.url_atual = "/"
    registrar_resposta(context, context.cliente.get("/"))


@then("a resposta tem status {status:d}")
def verificar_status(context, status):
    assert context.resposta_acao.status_code == status, (
        f"esperado {status}, obtido {context.resposta_acao.status_code}"
    )
