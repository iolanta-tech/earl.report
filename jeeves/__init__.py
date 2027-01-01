"""Local project commands."""

from jeeves.check import check
from jeeves.compare import compare
from jeeves.documentation import build, serve
from jeeves.implementation_commands import compare_implementation, comparison_comment
from jeeves.jsonld_js import jsonld_js
from jeeves.lean_yaml_ld import lean_yaml_ld
from jeeves.linting import lint
from jeeves.pyld import pyld
from jeeves.record import record
from jeeves.ruby_json_ld import ruby_json_ld
from jeeves.ruby_yaml_ld import ruby_yaml_ld
from jeeves.sophia_rs import sophia_rs
from jeeves.testing import test

__all__ = (
    "build",
    "check",
    "compare",
    "compare_implementation",
    "comparison_comment",
    "jsonld_js",
    "lean_yaml_ld",
    "lint",
    "pyld",
    "record",
    "ruby_json_ld",
    "ruby_yaml_ld",
    "serve",
    "sophia_rs",
    "test",
)
