from datetime import date

import pytest

from todo import service


def test_validar_titulo_remove_espacos():
    assert service.validar_titulo("  a  ") == "a"


@pytest.mark.parametrize("bruto", ["", "   ", None])
def test_validar_titulo_obrigatorio(bruto):
    with pytest.raises(service.ErroValidacao) as exc:
        service.validar_titulo(bruto)
    assert exc.value.mensagem == "O título é obrigatório."


def test_validar_titulo_200_passa():
    assert service.validar_titulo("a" * 200) == "a" * 200


def test_validar_titulo_201_falha():
    with pytest.raises(service.ErroValidacao) as exc:
        service.validar_titulo("a" * 201)
    assert exc.value.mensagem == "O título deve ter no máximo 200 caracteres."


@pytest.mark.parametrize("valor", ["todas", "pendentes", "concluidas"])
def test_normalizar_filtro_valido(valor):
    assert service.normalizar_filtro(valor) == valor


@pytest.mark.parametrize("valor", [None, "", "xyz"])
def test_normalizar_filtro_invalido(valor):
    assert service.normalizar_filtro(valor) == "todas"


def _valor_concluida(tarefa_id):
    return next(t["concluida"] for t in service.listar_tarefas() if t["id"] == tarefa_id)


def test_alternar_tarefa(app):
    with app.app_context():
        tarefa_id = service.criar_tarefa("a")
        assert service.alternar_tarefa(tarefa_id) is True
        assert _valor_concluida(tarefa_id) == 1
        assert service.alternar_tarefa(tarefa_id) is True
        assert _valor_concluida(tarefa_id) == 0


def test_alternar_tarefa_inexistente(app):
    with app.app_context():
        assert service.alternar_tarefa(999) is False


def test_listar_tarefas_filtradas(app):
    with app.app_context():
        pendente = service.criar_tarefa("pendente")
        concluida = service.criar_tarefa("concluida")
        service.alternar_tarefa(concluida)

        def ids(filtro):
            return [t["id"] for t in service.listar_tarefas(filtro)]

        assert ids("todas") == [pendente, concluida]
        assert ids("pendentes") == [pendente]
        assert ids("concluidas") == [concluida]
        assert ids("xyz") == [pendente, concluida]


def test_contar_pendentes(app):
    with app.app_context():
        assert service.contar_pendentes() == 0
        service.criar_tarefa("a")
        service.criar_tarefa("b")
        concluida = service.criar_tarefa("c")
        service.alternar_tarefa(concluida)
        assert service.contar_pendentes() == 2


def test_editar_titulo_aplica_trim_e_mantem_concluida(app):
    with app.app_context():
        tarefa_id = service.criar_tarefa("a")
        service.alternar_tarefa(tarefa_id)
        assert service.editar_titulo(tarefa_id, "  nova  ") is True
        tarefa = service.obter_tarefa(tarefa_id)
        assert tarefa["titulo"] == "nova"
        assert tarefa["concluida"] == 1


def test_editar_titulo_vazio_nao_altera(app):
    with app.app_context():
        tarefa_id = service.criar_tarefa("a")
        with pytest.raises(service.ErroValidacao):
            service.editar_titulo(tarefa_id, "   ")
        assert service.obter_tarefa(tarefa_id)["titulo"] == "a"


def test_editar_titulo_inexistente(app):
    with app.app_context():
        assert service.editar_titulo(999, "x") is False


def test_limpar_concluidas_em_lote(app):
    with app.app_context():
        service.criar_tarefa("fica")
        for titulo in ("sai 1", "sai 2"):
            service.alternar_tarefa(service.criar_tarefa(titulo))
        assert service.contar_concluidas() == 2
        assert service.limpar_concluidas() == 2
        assert service.contar_concluidas() == 0
        assert [t["titulo"] for t in service.listar_tarefas()] == ["fica"]


@pytest.mark.parametrize(
    ("filtro", "esperado"),
    [
        ("todas", None),
        ("pendentes", False),
        ("concluidas", True),
        ("xyz", None),
        (None, None),
    ],
)
def test_concluida_do_filtro(filtro, esperado):
    assert service.concluida_do_filtro(filtro) is esperado


@pytest.mark.parametrize(
    ("valor", "total", "esperado"),
    [
        (None, 3, 1),
        ("abc", 3, 1),
        ("0", 3, 1),
        ("-3", 3, 1),
        ("1.5", 3, 1),
        ("2", 3, 2),
        ("99", 3, 3),
        ("7", None, 7),
    ],
)
def test_normalizar_pagina(valor, total, esperado):
    assert service.normalizar_pagina(valor, total) == esperado


@pytest.mark.parametrize(
    ("total", "esperado"), [(0, 1), (1, 1), (20, 1), (21, 2), (40, 2), (41, 3)]
)
def test_calcular_total_paginas(total, esperado):
    assert service.calcular_total_paginas(total) == esperado


def test_contagens_por_filtro(app):
    with app.app_context():
        service.criar_tarefa("a")
        service.criar_tarefa("b")
        concluida = service.criar_tarefa("c")
        service.alternar_tarefa(concluida)
        assert service.contagens_por_filtro() == {"todas": 3, "pendentes": 2, "concluidas": 1}


@pytest.mark.parametrize(
    ("contagens", "esperado"),
    [
        ({"todas": 7, "pendentes": 4, "concluidas": 3}, {"concluidas": 3, "total": 7, "maximo": 7}),
        ({"todas": 0, "pendentes": 0, "concluidas": 0}, {"concluidas": 0, "total": 0, "maximo": 1}),
    ],
)
def test_progresso(contagens, esperado):
    assert service.progresso(contagens) == esperado


@pytest.mark.parametrize(
    ("dia", "nome"),
    [
        (23, "Segunda-feira"),
        (24, "Terça-feira"),
        (25, "Quarta-feira"),
        (26, "Quinta-feira"),
        (27, "Sexta-feira"),
        (28, "Sábado"),
        (29, "Domingo"),
    ],
)
def test_formatar_data_dias_da_semana(dia, nome):
    r = service.formatar_data(date(2026, 11, dia))
    assert r["completa"] == f"{nome}, {dia} de novembro"
    assert r["curta"] == f"{nome}, {dia} nov"


@pytest.mark.parametrize(
    ("mes", "nome", "curto"),
    [
        (m, n, c)
        for m, (n, c) in enumerate(zip(service.MESES, service.MESES_CURTOS, strict=True), 1)
    ],
)
def test_formatar_data_meses(mes, nome, curto):
    r = service.formatar_data(date(2026, mes, 1))
    assert r["iso"] == f"2026-{mes:02d}-01"
    assert r["completa"].endswith(f"1 de {nome}")
    assert r["curta"].endswith(f"1 {curto}")


@pytest.mark.parametrize(
    ("filtro", "titulo"),
    [
        ("todas", "Todas as tarefas"),
        ("pendentes", "Tarefas pendentes"),
        ("concluidas", "Tarefas concluídas"),
        ("xyz", "Todas as tarefas"),
        (None, "Todas as tarefas"),
    ],
)
def test_titulo_do_filtro(filtro, titulo):
    assert service.titulo_do_filtro(filtro) == titulo
