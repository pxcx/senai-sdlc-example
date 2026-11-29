import shutil
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "steps"))

from apoio import config_teste  # noqa: E402

from todo import create_app  # noqa: E402


def before_scenario(context, scenario):
    context.dir_temp = Path(tempfile.mkdtemp(prefix="todo-bdd-"))
    context.db_path = str(context.dir_temp / "todo.db")
    context.app = create_app(config_teste(context.db_path))
    context.cliente = context.app.test_client()
    context.url_atual = "/"
    context.resposta_acao = context.resposta = context.pagina = None


def after_scenario(context, scenario):
    shutil.rmtree(context.dir_temp, ignore_errors=True)
