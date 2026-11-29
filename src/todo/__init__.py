"""Aplicação Todo List."""

import datetime
import os
import secrets
from collections.abc import Mapping
from typing import Any

from flask import Flask

from . import repository, web
from .extensions import csrf

CABECALHOS_SEGURANCA = {
    "Content-Security-Policy": (
        "default-src 'self'; frame-ancestors 'none'; form-action 'self'; base-uri 'none'"
    ),
    "X-Frame-Options": "DENY",
    "X-Content-Type-Options": "nosniff",
    "Referrer-Policy": "same-origin",
}


def _aplicar_cabecalhos_seguranca(resposta):
    resposta.headers.update(CABECALHOS_SEGURANCA)
    return resposta


def create_app(config: Mapping[str, Any] | None = None) -> Flask:
    app = Flask(__name__)
    app.config.from_mapping(
        SECRET_KEY=os.environ.get("TODO_SECRET_KEY") or secrets.token_hex(32),
        MAX_CONTENT_LENGTH=16 * 1024,
        HOJE=datetime.date.today,
        TODO_DB_PATH=os.environ.get("TODO_DB_PATH", "instance/todo.db"),
    )
    if config:
        app.config.update(config)
    csrf.init_app(app)
    repository.init_app(app)
    app.register_blueprint(web.bp)
    app.after_request(_aplicar_cabecalhos_seguranca)
    return app
