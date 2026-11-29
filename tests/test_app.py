import datetime

from todo import create_app


def test_secret_key_da_variavel(monkeypatch, tmp_path):
    monkeypatch.setenv("TODO_SECRET_KEY", "segredo-de-teste")
    app = create_app({"TODO_DB_PATH": str(tmp_path / "t.db")})
    assert app.config["SECRET_KEY"] == "segredo-de-teste"


def test_secret_key_gerada_diferente(monkeypatch, tmp_path):
    monkeypatch.delenv("TODO_SECRET_KEY", raising=False)
    a = create_app({"TODO_DB_PATH": str(tmp_path / "a.db")})
    b = create_app({"TODO_DB_PATH": str(tmp_path / "b.db")})
    assert a.config["SECRET_KEY"] != b.config["SECRET_KEY"]
    assert len(a.config["SECRET_KEY"]) == 64
    assert len(b.config["SECRET_KEY"]) == 64


def test_debug_desligado(app):
    assert app.debug is False


def test_caminho_padrao_do_banco(monkeypatch, tmp_path):
    monkeypatch.chdir(tmp_path)
    monkeypatch.delenv("TODO_DB_PATH", raising=False)
    app = create_app()
    assert app.config["TODO_DB_PATH"] == "instance/todo.db"
    assert (tmp_path / "instance" / "todo.db").exists()


def test_hoje_padrao(tmp_path):
    app = create_app({"TODO_DB_PATH": str(tmp_path / "todo.db")})
    assert app.config["HOJE"] == datetime.date.today
