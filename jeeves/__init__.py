"""Local project commands."""

from jeeves.documentation import build, serve
from jeeves.jsonld_js import jsonld_js
from jeeves.linting import lint
from jeeves.pyld import pyld
from jeeves.record import record
from jeeves.testing import test

__all__ = ("build", "jsonld_js", "lint", "pyld", "record", "serve", "test")
