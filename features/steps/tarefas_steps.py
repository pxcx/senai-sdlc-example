from apoio import (
    caminho_redirect,
    consultar_banco,
    inserir_tarefas,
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


def _verificar_botao(item, texto):
    botao = item.select_one("button.alternar")
    assert botao is not None, "button.alternar não encontrado"
    assert botao.get_text(strip=True) == texto, botao.get_text(strip=True)


def acionar_na_tarefa(context, botao, titulo, url="/"):
    registrar_resposta(context, context.cliente.get(url))
    item = encontrar_tarefa(context.pagina, titulo)
    alvo = next((b for b in item.select("button") if b.get_text(strip=True) == botao), None)
    assert alvo is not None, f"botão {botao!r} não encontrado na tarefa {titulo!r}"
    submeter_formulario(context, alvo.find_parent("form"))


@given("que não existem tarefas")
def sem_tarefas(context):
    assert consultar_banco(context, "SELECT COUNT(*) FROM tarefas")[0][0] == 0


@given('que existe a tarefa pendente "{titulo}"')
def existe_tarefa_pendente(context, titulo):
    criar_pela_interface(context, titulo)
    assert context.resposta_acao.status_code == 303, context.resposta_acao.status_code


@given('que existe a tarefa concluída "{titulo}"')
def existe_tarefa_concluida(context, titulo):
    criar_pela_interface(context, titulo)
    assert context.resposta_acao.status_code == 303, context.resposta_acao.status_code
    acionar_na_tarefa(context, "Concluir", titulo)
    assert context.resposta_acao.status_code == 303, context.resposta_acao.status_code


@when('eu aciono "{botao}" na tarefa "{titulo}"')
def acionar_botao(context, botao, titulo):
    acionar_na_tarefa(context, botao, titulo, context.url_atual)


@then('a tarefa "{titulo}" é exibida como concluída')
def tarefa_concluida(context, titulo):
    item = encontrar_tarefa(context.pagina, titulo)
    assert "concluida" in item.get("class", []), item.get("class")
    _verificar_botao(item, "Reabrir")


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
    item = encontrar_tarefa(context.pagina, titulo)
    classes = item.get("class", [])
    assert "pendente" in classes and "concluida" not in classes, classes
    _verificar_botao(item, "Concluir")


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


@then('a lista não exibe a tarefa "{titulo}"')
def lista_nao_exibe_tarefa(context, titulo):
    for span in context.pagina.select("li.tarefa span.titulo"):
        assert span.get_text() != titulo, f"tarefa {titulo!r} não deveria estar na lista"


def _rotulo_filtro(link):
    rotulo = link.select_one(".rotulo")
    assert rotulo is not None, "link de filtro sem elemento .rotulo"
    return rotulo.get_text(strip=True)


@then('o filtro ativo é "{rotulo}"')
def filtro_ativo(context, rotulo):
    ativos = context.pagina.select("nav.filtros a.filtro.ativo")
    assert len(ativos) == 1, f"esperado 1 filtro ativo, obtido {len(ativos)}"
    assert _rotulo_filtro(ativos[0]) == rotulo, _rotulo_filtro(ativos[0])


@then('são exibidos os links de filtro "{a}", "{b}" e "{c}"')
def links_de_filtro(context, a, b, c):
    textos = [_rotulo_filtro(x) for x in context.pagina.select("nav.filtros a.filtro")]
    assert textos == [a, b, c], textos


@then('o contador exibe "{texto}"')
def contador_exibe(context, texto):
    contador = context.pagina.select_one("p.contador")
    assert contador is not None, "elemento p.contador não encontrado"
    atual = " ".join(contador.get_text().split())
    assert atual == texto, atual


def abrir_edicao(context, titulo):
    registrar_resposta(context, context.cliente.get(context.url_atual))
    item = encontrar_tarefa(context.pagina, titulo)
    link = item.select_one("a.editar")
    assert link is not None, f"link a.editar não encontrado na tarefa {titulo!r}"
    registrar_resposta(context, context.cliente.get(link["href"]))


def salvar_edicao(context, titulo, novo):
    abrir_edicao(context, titulo)
    context.titulo_digitado = novo
    formulario = context.pagina.select_one("form#form-editar")
    assert formulario is not None, "formulário de edição não encontrado"
    submeter_formulario(context, formulario, titulo=novo)


@when('eu abro a edição da tarefa "{titulo}"')
def abrir_edicao_step(context, titulo):
    abrir_edicao(context, titulo)


@when('eu altero o título da tarefa "{titulo}" para "{novo}"')
def alterar_titulo(context, titulo, novo):
    salvar_edicao(context, titulo, novo)


@when('eu altero o título da tarefa "{titulo}" para um título de {n:d} caracteres')
def alterar_titulo_n(context, titulo, n):
    salvar_edicao(context, titulo, "a" * n)


@when('eu altero o título da tarefa "{titulo}" para um título vazio')
def alterar_titulo_vazio(context, titulo):
    salvar_edicao(context, titulo, "")


@then("o título salvo no banco tem {n:d} caracteres")
def titulo_salvo_n(context, n):
    linhas = consultar_banco(context, "SELECT titulo FROM tarefas")
    assert len(linhas) == 1, f"esperada 1 linha, obtidas {len(linhas)}"
    assert len(linhas[0][0]) == n, f"tamanho obtido: {len(linhas[0][0])}"


@then('o banco não contém tarefa com título "{titulo}"')
def banco_sem_tarefa(context, titulo):
    resultado = consultar_banco(context, "SELECT COUNT(*) FROM tarefas WHERE titulo = ?", (titulo,))
    assert resultado == [(0,)], resultado


@when("eu limpo as tarefas concluídas")
def limpar_concluidas(context):
    registrar_resposta(context, context.cliente.get(context.url_atual))
    formulario = context.pagina.select_one("form#form-limpar-concluidas")
    assert formulario is not None, "formulário de limpar concluídas não encontrado"
    submeter_formulario(context, formulario)


@then('o botão "Limpar concluídas" está visível')
def botao_limpar_visivel(context):
    botao = context.pagina.select_one("form#form-limpar-concluidas button")
    assert botao is not None, "botão de limpar concluídas não encontrado"
    assert botao.get_text(strip=True) == "Limpar concluídas", botao.get_text(strip=True)


@then('o botão "Limpar concluídas" não está visível')
def botao_limpar_oculto(context):
    assert context.pagina.select_one("form#form-limpar-concluidas") is None


@given('que existem {n:d} tarefas {estado} com o prefixo "{prefixo}"')
def existem_tarefas_em_massa(context, n, estado, prefixo):
    estados = {"pendentes": False, "concluídas": True}
    assert estado in estados, f"estado desconhecido: {estado!r}"
    inserir_tarefas(context, [f"{prefixo} {i}" for i in range(1, n + 1)], estados[estado])


def _titulos_da_lista(context):
    titulos = [s.get_text() for s in context.pagina.select("li.tarefa span.titulo")]
    assert titulos, "a lista está vazia"
    return titulos


@then('a lista começa pela tarefa "{titulo}"')
def lista_comeca_por(context, titulo):
    assert _titulos_da_lista(context)[0] == titulo, _titulos_da_lista(context)[0]


@then('a lista termina pela tarefa "{titulo}"')
def lista_termina_por(context, titulo):
    assert _titulos_da_lista(context)[-1] == titulo, _titulos_da_lista(context)[-1]


@then('a paginação exibe "{texto}"')
def paginacao_exibe(context, texto):
    atual = context.pagina.select_one(".paginacao .pagina-atual")
    assert atual is not None, "elemento .paginacao .pagina-atual não encontrado"
    assert " ".join(atual.get_text().split()) == texto, atual.get_text()


@then("a paginação não é exibida")
def paginacao_oculta(context):
    assert context.pagina.select_one(".paginacao") is None


_LINKS_PAGINACAO = {"Anterior": "a.pagina-anterior", "Próxima": "a.pagina-proxima"}


@then('o link "{rotulo}" da paginação leva a "{caminho}"')
def link_paginacao_leva_a(context, rotulo, caminho):
    link = context.pagina.select_one(_LINKS_PAGINACAO[rotulo])
    assert link is not None, f"link {rotulo!r} não encontrado"
    assert link.get_text(strip=True) == rotulo, link.get_text(strip=True)
    assert link["href"] == caminho, link["href"]


@then('o link "{rotulo}" da paginação não é exibido')
def link_paginacao_oculto(context, rotulo):
    assert context.pagina.select_one(_LINKS_PAGINACAO[rotulo]) is None


@then('o link de filtro "{rotulo}" leva a "{caminho}"')
def link_filtro_leva_a(context, rotulo, caminho):
    for link in context.pagina.select("nav.filtros a.filtro"):
        if _rotulo_filtro(link) == rotulo:
            assert link["href"] == caminho, link["href"]
            return
    raise AssertionError(f"link de filtro {rotulo!r} não encontrado")


@then('o formulário de edição mantém o filtro "{filtro}" e a página {pagina:d}')
def formulario_edicao_mantem(context, filtro, pagina):
    formulario = context.pagina.select_one("form#form-editar")
    assert formulario is not None, "formulário de edição não encontrado"
    campo_filtro = formulario.select_one('input[name="filtro"]')
    campo_pagina = formulario.select_one('input[name="pagina"]')
    assert campo_filtro is not None and campo_filtro.get("value") == filtro, campo_filtro
    assert campo_pagina is not None and campo_pagina.get("value") == str(pagina), campo_pagina
