from apoio import (
    caminho_redirect,
    consultar_banco,
    registrar_resposta,
    submeter_formulario,
)
from behave import given, then, when

from todo import create_app


def criar_pela_interface(context, titulo, url="/"):
    registrar_resposta(context, context.cliente.get(url))
    formulario = context.pagina.select_one("form#form-nova-tarefa")
    assert formulario is not None, "formulário de nova tarefa não encontrado"
    submeter_formulario(context, formulario, titulo=titulo)
    context.titulo_digitado = titulo


def encontrar_tarefa(pagina, titulo):
    for item in pagina.select("li.tarefa"):
        span = item.select_one("span.titulo")
        if span is not None and span.get_text() == titulo:
            return item
    raise AssertionError(f"tarefa {titulo!r} não encontrada na lista")


@given("que não existem tarefas")
def sem_tarefas(context):
    assert consultar_banco(context, "SELECT COUNT(*) FROM tarefas")[0][0] == 0


@given('que existe a tarefa pendente "{titulo}"')
def existe_tarefa_pendente(context, titulo):
    criar_pela_interface(context, titulo)
    assert context.resposta_acao.status_code == 303, context.resposta_acao.status_code


@when('eu crio a tarefa "{titulo}"')
def criar_tarefa_titulo(context, titulo):
    criar_pela_interface(context, titulo, context.url_atual)


@when("eu crio uma tarefa com título vazio")
def criar_tarefa_vazia(context):
    criar_pela_interface(context, "", context.url_atual)


@when("eu crio uma tarefa com título de {n:d} caracteres")
def criar_tarefa_n_caracteres(context, n):
    criar_pela_interface(context, "a" * n, context.url_atual)


@when("a aplicação é reiniciada usando o mesmo arquivo de banco")
def reiniciar_aplicacao(context):
    context.app = create_app({"TODO_DB_PATH": context.db_path, "TESTING": True})
    context.cliente = context.app.test_client()


@then('sou redirecionado para "{caminho}"')
def verificar_redirect(context, caminho):
    assert context.resposta_acao.status_code == 303, context.resposta_acao.status_code
    assert caminho_redirect(context.resposta_acao) == caminho


@then('a lista exibe a tarefa "{titulo}"')
def lista_exibe_tarefa(context, titulo):
    encontrar_tarefa(context.pagina, titulo)


def _contar(context, n):
    total = len(context.pagina.select("li.tarefa"))
    assert total == n, f"esperado {n} tarefa(s), obtido {total}"


@then("a lista exibe {n:d} tarefa")
def lista_exibe_n_tarefa(context, n):
    _contar(context, n)


@then("a lista exibe {n:d} tarefas")
def lista_exibe_n_tarefas(context, n):
    _contar(context, n)


@then("a lista exibe as tarefas, nesta ordem:")
def lista_exibe_ordem(context):
    atuais = [s.get_text() for s in context.pagina.select("li.tarefa span.titulo")]
    esperados = [linha["titulo"] for linha in context.table]
    assert atuais == esperados, f"{atuais} != {esperados}"


@then('a tarefa "{titulo}" é exibida como pendente')
def tarefa_pendente(context, titulo):
    classes = encontrar_tarefa(context.pagina, titulo).get("class", [])
    assert "pendente" in classes and "concluida" not in classes, classes


@then('o título salvo no banco é "{titulo}"')
def titulo_salvo(context, titulo):
    assert consultar_banco(context, "SELECT titulo FROM tarefas") == [(titulo,)]


@then('a página exibe o erro "{mensagem}"')
def pagina_exibe_erro(context, mensagem):
    erro = context.pagina.select_one("p.erro")
    assert erro is not None, "elemento p.erro não encontrado"
    assert erro.get_text(strip=True) == mensagem, erro.get_text(strip=True)


@then('a página exibe a mensagem "{mensagem}"')
def pagina_exibe_mensagem(context, mensagem):
    texto = " ".join(context.pagina.get_text().split())
    assert mensagem in texto, texto


def _valor_campo_titulo(context):
    campo = context.pagina.select_one('input[name="titulo"]')
    assert campo is not None, "campo de título não encontrado"
    return campo.get("value", "")


@then("o campo de título mantém o texto digitado")
def campo_mantem_texto(context):
    assert _valor_campo_titulo(context) == context.titulo_digitado


@then('o campo de título contém "{texto}"')
def campo_contem(context, texto):
    assert _valor_campo_titulo(context) == texto


@then("nenhuma tarefa está cadastrada")
def nenhuma_tarefa(context):
    assert consultar_banco(context, "SELECT COUNT(*) FROM tarefas")[0][0] == 0


@then("o formulário de nova tarefa está disponível")
def formulario_disponivel(context):
    assert context.pagina.select_one('form#form-nova-tarefa input[name="titulo"]') is not None


@then('o título "{titulo}" é exibido como texto escapado')
def titulo_escapado(context, titulo):
    encontrar_tarefa(context.pagina, titulo)
    bruto = context.resposta.get_data(as_text=True)
    assert "&lt;script&gt;" in bruto
    assert titulo not in bruto
