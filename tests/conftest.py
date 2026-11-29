import datetime

import pytest

from todo import create_app


@pytest.fixture
def app(tmp_path):
    return create_app(
        {
            "TODO_DB_PATH": str(tmp_path / "todo.db"),
            "TESTING": True,
            "HOJE": lambda: datetime.date(2026, 11, 28),
        }
    )


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture
def csrf_token(client):
    from bs4 import BeautifulSoup

    pagina = BeautifulSoup(client.get("/").get_data(as_text=True), "html.parser")
    campo = pagina.select_one('input[name="csrf_token"]')
    assert campo is not None, "campo csrf_token não encontrado"
    return campo["value"]
