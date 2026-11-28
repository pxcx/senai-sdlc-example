import pytest

from todo import create_app


@pytest.fixture
def app(tmp_path):
    return create_app({"TODO_DB_PATH": str(tmp_path / "todo.db"), "TESTING": True})


@pytest.fixture
def client(app):
    return app.test_client()
