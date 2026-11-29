import re
from pathlib import Path

import pytest
from bs4 import BeautifulSoup

CSS = "/static/css/"
OFL = Path(__file__).parent.parent / "src/todo/static/fonts/OFL.txt"


def _sopa(resposta):
    return BeautifulSoup(resposta.get_data(as_text=True), "html.parser")


@pytest.fixture
def respostas(client, csrf_token):
    client.post("/tarefas", data={"csrf_token": csrf_token, "titulo": "Ler"})
    pagina = client.get("/")
    edicao = client.get("/tarefas/1/editar")
    nao_encontrada = client.get("/tarefas/999/editar")
    grande = client.post("/tarefas", data={"csrf_token": csrf_token, "titulo": "x" * 20000})
    assert (pagina.status_code, edicao.status_code) == (200, 200)
    assert (nao_encontrada.status_code, grande.status_code) == (404, 413)
    return [pagina, edicao, nao_encontrada, grande]


def test_referencias_do_html_sao_locais(client, respostas):
    for resposta in respostas:
        pagina = _sopa(resposta)
        urls = [x["href"] for x in pagina.select("link[href]")]
        urls += [x["src"] for x in pagina.select("img[src], script[src]")]
        for url in urls:
            assert url.startswith("/") and not url.startswith("//"), url
            assert "://" not in url, url
        folhas = pagina.select("link[rel=stylesheet]")
        assert folhas, "a página deve carregar uma folha de estilos"
        for link in folhas:
            with client.get(link["href"]) as r:
                assert r.status_code == 200, link["href"]


def test_css_so_referencia_recursos_locais(client):
    with client.get(f"{CSS}app.css") as resposta:
        assert resposta.status_code == 200
        texto = resposta.get_data(as_text=True)
    urls = re.findall(r"url\(\s*[\"']?([^)\"']+)[\"']?\s*\)", texto)
    assert urls, "o CSS deveria referenciar as fontes"
    for url in urls:
        assert "://" not in url and not url.startswith("//"), url
        destino = Path(CSS + url)
        caminho = "/" + "/".join(_normalizar(destino.parts[1:]))
        with client.get(caminho) as r:
            assert r.status_code == 200, caminho


def _normalizar(partes):
    saida = []
    for parte in partes:
        if parte == "..":
            assert saida, f"url sai de /static/: {partes}"
            saida.pop()
        elif parte != ".":
            saida.append(parte)
    return saida


def test_licenca_das_fontes_presente():
    assert OFL.exists()
    assert "SIL Open Font License" in OFL.read_text(encoding="utf-8")
