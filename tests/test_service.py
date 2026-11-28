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
