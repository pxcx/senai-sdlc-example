"""Extensões Flask compartilhadas pela aplicação."""

from flask_wtf import CSRFProtect

csrf = CSRFProtect()
