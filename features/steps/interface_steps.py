from datetime import date

from apoio import encontrar_item_tarefa
from behave import given, then


@then('somente o filtro "{rotulo}" tem aria-current "{valor}"')
def somente_filtro_aria_current(context, rotulo, valor):
    links = context.pagina.select("nav.filtros a.filtro")
    assert links, "nenhum link de filtro encontrado"
    encontrado = False
    for link in links:
        nome = link.select_one(".rotulo")
        assert nome is not None, "link de filtro sem elemento .rotulo"
        if nome.get_text(strip=True) == rotulo:
            encontrado = True
            assert link.get("aria-current") == valor, link.get("aria-current")
        else:
            assert not link.has_attr("aria-current"), (
                f"filtro {nome.get_text(strip=True)!r} não deveria ter aria-current"
            )
    assert encontrado, f"filtro {rotulo!r} não encontrado"


@then('a marca "{texto}" é exibida fora do título principal')
def marca_fora_do_h1(context, texto):
    marcas = context.pagina.select(".marca")
    assert len(marcas) == 1, f"esperada 1 .marca, obtidas {len(marcas)}"
    marca = marcas[0]
    assert marca.get_text(strip=True) == texto, marca.get_text(strip=True)
    assert marca.find_parent("h1") is None, "a marca está dentro do h1"
    assert marca.select("h1") == [], "a marca contém um h1"


@then('a página tem a meta viewport "{conteudo}"')
def meta_viewport(context, conteudo):
    meta = context.pagina.select_one("meta[name=viewport]")
    assert meta is not None, "meta viewport não encontrada"
    assert meta.get("content") == conteudo, meta.get("content")


@then('a página carrega uma folha de estilos de "{prefixo}"')
def folha_de_estilos(context, prefixo):
    links = context.pagina.select("link[rel=stylesheet]")
    assert links, "nenhuma folha de estilos encontrada"
    for link in links:
        href = link["href"]
        assert href.startswith(prefixo), href
        with context.cliente.get(href) as r:
            status = r.status_code
        assert status == 200, f"{href} respondeu {status}"


@then("a página não tem atributos style, elementos style nem elementos script")
def sem_style_nem_script(context):
    assert context.pagina.select("[style]") == [], "há atributos style"
    assert context.pagina.select("style") == [], "há elementos style"
    assert context.pagina.select("script") == [], "há elementos script"


@then("a página contém ícones svg")
def contem_svg(context):
    assert len(context.pagina.select("svg")) >= 1, "nenhum svg na página"


@then('todo ícone svg da página tem aria-hidden "{valor}"')
def svg_aria_hidden(context, valor):
    for svg in context.pagina.select("svg"):
        assert svg.get("aria-hidden") == valor, f"svg sem aria-hidden={valor!r}"


def _campo_nova_tarefa(context):
    campo = context.pagina.select_one("form#form-nova-tarefa input[name=titulo]")
    assert campo is not None, "campo de nova tarefa não encontrado"
    return campo


@then('o campo de nova tarefa tem o rótulo "{texto}"')
def campo_rotulo(context, texto):
    campo = _campo_nova_tarefa(context)
    assert campo.get("id"), "campo sem id"
    rotulo = context.pagina.select_one(f'label[for="{campo["id"]}"]')
    assert rotulo is not None, "rótulo do campo não encontrado"
    assert rotulo.get_text(strip=True) == texto, rotulo.get_text(strip=True)


@then('o campo de nova tarefa tem o placeholder "{texto}"')
def campo_placeholder(context, texto):
    assert _campo_nova_tarefa(context).get("placeholder") == texto


def _texto(elemento):
    return " ".join(elemento.get_text().split())


@then('o link de filtro "{rotulo}" exibe a contagem {n:d}')
def link_filtro_contagem(context, rotulo, n):
    for link in context.pagina.select("nav.filtros a.filtro"):
        nome = link.select_one(".rotulo")
        if nome is not None and nome.get_text(strip=True) == rotulo:
            contagem = link.select_one(".contagem")
            assert contagem is not None, f"filtro {rotulo!r} sem elemento .contagem"
            assert contagem.get_text(strip=True) == str(n), contagem.get_text(strip=True)
            return
    raise AssertionError(f"link de filtro {rotulo!r} não encontrado")


def _elemento(context, seletor):
    elemento = context.pagina.select_one(seletor)
    assert elemento is not None, f"elemento {seletor!r} não encontrado"
    return elemento


@then('o bloco de progresso tem o rótulo "{texto}"')
def progresso_rotulo(context, texto):
    assert _texto(_elemento(context, ".progresso .progresso-rotulo")) == texto


@then('o bloco de progresso exibe "{texto}"')
def progresso_exibe(context, texto):
    atual = _texto(_elemento(context, ".progresso .progresso-valor"))
    assert atual == texto, atual


@then('a barra de progresso tem value "{v}" e max "{m}"')
def progresso_barra(context, v, m):
    barra = _elemento(context, ".progresso progress")
    assert barra.get("value") == v, barra.get("value")
    assert barra.get("max") == m, barra.get("max")


@then('o resumo compacto do progresso exibe "{texto}"')
def progresso_compacto(context, texto):
    atual = _texto(_elemento(context, ".progresso-compacto"))
    assert atual == texto, atual


@then("o contador de pendentes está dentro do bloco de progresso")
def contador_dentro_do_progresso(context):
    assert context.pagina.select_one(".progresso p.contador") is not None
    assert len(context.pagina.select("p.contador")) == 1


@given('que hoje é "{data}"')
def definir_hoje(context, data):
    dia = date.fromisoformat(data)
    context.app.config["HOJE"] = lambda: dia


@then('o cabeçalho exibe a data "{iso}"')
def cabecalho_data(context, iso):
    assert context.pagina.select_one(f'header.cabecalho time[datetime="{iso}"]') is not None, (
        f"time[datetime={iso!r}] não encontrado no cabeçalho"
    )


@then('a data completa é "{texto}"')
def data_completa(context, texto):
    atual = _texto(_elemento(context, "time .data-completa"))
    assert atual == texto, atual


@then('a data curta é "{texto}"')
def data_curta(context, texto):
    atual = _texto(_elemento(context, "time .data-curta"))
    assert atual == texto, atual


@then('o título principal é "{texto}"')
def titulo_principal(context, texto):
    titulos = context.pagina.select("h1")
    assert len(titulos) == 1, f"esperado 1 h1, obtidos {len(titulos)}"
    assert titulos[0].get_text(strip=True) == texto, titulos[0].get_text(strip=True)


def _item_e_id(context, titulo):
    item = encontrar_item_tarefa(context.pagina, titulo)
    return item, item["id"].removeprefix("tarefa-")


@then('a tarefa "{titulo}" tem o botão "Mais ações" ligado ao menu de ações da própria tarefa')
def tarefa_botao_mais_acoes(context, titulo):
    item, n = _item_e_id(context, titulo)
    botao = item.select_one("button.mais-acoes")
    assert botao is not None and botao.parent is item, "li > button.mais-acoes não encontrado"
    assert botao.get("type") == "button", botao.get("type")
    assert botao.get_text(strip=True) == "Mais ações", botao.get_text(strip=True)
    assert botao.get("popovertarget") == f"acoes-tarefa-{n}", botao.get("popovertarget")
    menu = item.select_one(f"#acoes-tarefa-{n}")
    assert menu is not None, f"menu #acoes-tarefa-{n} não encontrado"
    assert menu.has_attr("popover"), "menu sem atributo popover"


@then('o menu de ações da tarefa "{titulo}" contém o link "Editar" e o botão "Excluir"')
def menu_contem_acoes(context, titulo):
    item, n = _item_e_id(context, titulo)
    menu = item.select_one(f"#acoes-tarefa-{n}")
    assert menu is not None, f"menu #acoes-tarefa-{n} não encontrado"
    editar = menu.select_one("a.editar")
    assert editar is not None, "a.editar não encontrado no menu"
    assert editar.get_text(strip=True) == "Editar", editar.get_text(strip=True)
    excluir = menu.select_one("form.form-excluir button.excluir")
    assert excluir is not None, "form.form-excluir button.excluir não encontrado no menu"
    assert excluir.get_text(strip=True) == "Excluir", excluir.get_text(strip=True)


@then('os controles da tarefa "{titulo}" têm nome acessível em texto oculto:')
def controles_nome_acessivel(context, titulo):
    item, n = _item_e_id(context, titulo)
    titulo_el = item.select_one("span.titulo")
    assert titulo_el.get("id") == f"titulo-tarefa-{n}", titulo_el.get("id")
    for linha in context.table:
        seletor, esperado = linha["controle"], linha["texto"]
        el = item.select_one(seletor)
        assert el is not None, f"controle {seletor!r} não encontrado"
        oculto = el.select_one(".visualmente-oculto")
        assert oculto is not None, f"{seletor}: sem .visualmente-oculto"
        assert oculto.get_text(strip=True) == esperado, oculto.get_text(strip=True)
        assert el.get_text(strip=True) == esperado, el.get_text(strip=True)
        assert "aria-label" not in el.attrs, f"{seletor}: usa aria-label"
        assert el.get("aria-describedby") == f"titulo-tarefa-{n}", el.get("aria-describedby")


@then("os ids da página são únicos")
def ids_unicos(context):
    ids = [e["id"] for e in context.pagina.select("[id]")]
    repetidos = sorted({i for i in ids if ids.count(i) > 1})
    assert not repetidos, f"ids repetidos: {repetidos}"
