import shutil
import tempfile
from pathlib import Path

from todo import create_app


def before_scenario(context, scenario):
    context.dir_temp = Path(tempfile.mkdtemp(prefix="todo-bdd-"))
    context.db_path = str(context.dir_temp / "todo.db")
    context.app = create_app({"TODO_DB_PATH": context.db_path, "TESTING": True})
    context.cliente = context.app.test_client()
    context.url_atual = "/"
    context.resposta_acao = context.resposta = context.pagina = None


def after_scenario(context, scenario):
    shutil.rmtree(context.dir_temp, ignore_errors=True)
