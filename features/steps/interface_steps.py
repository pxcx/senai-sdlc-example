from behave import then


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
