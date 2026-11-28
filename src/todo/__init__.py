"""Aplicação Todo List."""

import os
import secrets
from collections.abc import Mapping
from typing import Any

from flask import Flask
from flask_wtf import CSRFProtect

csrf = CSRFProtect()

from . import repository, web  # noqa: E402


def create_app(config: Mapping[str, Any] | None = None) -> Flask:
    app = Flask(__name__)
    app.config.from_mapping(
        SECRET_KEY=os.environ.get("TODO_SECRET_KEY") or secrets.token_hex(32),
        TODO_DB_PATH=os.environ.get("TODO_DB_PATH", "instance/todo.db"),
    )
    if config:
        app.config.update(config)
    csrf.init_app(app)
    repository.init_app(app)
    app.register_blueprint(web.bp)
    return app
