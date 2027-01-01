"""Test the file that carries a comparison from an untrusted run to a pull request comment."""

import json
from pathlib import Path
from types import MappingProxyType

import pytest
import typer

from jeeves import comparison_file
from jeeves.comparison import Comparison
from jeeves.implementation_comparison import ImplementationComparison

_API = "json-ld-api"
_COMMIT = "0123456789abcdef0123456789abcdef01234567"
_TEST = "https://w3c.github.io/x/tests/expand-manifest#t1"
_TWICE = "https://w3c.github.io/x/tests/expand-manifest#t2"
_OTHER = MappingProxyType({_TWICE: "failed, passed"})


@pytest.fixture(name="path")
def _path(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> Path:
    """Return the place of the file, for a suite with three tests; two have the same address."""
    tests = [(address, "Name") for address in (_TEST, _TWICE, _TWICE)]
    monkeypatch.setattr(comparison_file, "suite_tests", lambda _: tests)
    return tmp_path / "comparison.json"


@pytest.mark.parametrize("outcome", ["passed", "failed", "untested"])
def test_copy(path: Path, outcome: str) -> None:
    """Read what the command wrote."""
    changes = Comparison("Result", {**_OTHER, _TEST: "passed"}, {**_OTHER, _TEST: outcome})
    comparison = ImplementationComparison("pyld", [_COMMIT, _COMMIT], {_API: changes})
    comparison_file.write_comparison(comparison, path)
    assert comparison_file.read_comparison("pyld", path) == comparison


@pytest.mark.parametrize(("commits", "outcomes"), [
    pytest.param([_COMMIT, "[x](y)"], {**_OTHER, _TEST: "passed"}, id="commit"),
    pytest.param([_COMMIT, f"{_COMMIT}\n"], {**_OTHER, _TEST: "passed"}, id="line after a commit"),
    pytest.param([_COMMIT], {**_OTHER, _TEST: "passed"}, id="one commit"),
    pytest.param([_COMMIT, _COMMIT], {**_OTHER, _TEST: "passed", "@x": "passed"}, id="other test"),
    pytest.param([_COMMIT, _COMMIT], {**_OTHER}, id="missing test"),
    pytest.param([_COMMIT, _COMMIT], {**_OTHER, _TEST: "@x"}, id="outcome"),
    pytest.param([_COMMIT, _COMMIT], {**_OTHER, _TEST: "passed, passed"}, id="too many outcomes"),
    pytest.param([_COMMIT, _COMMIT], {**_OTHER, _TEST: 1}, id="number"),
    pytest.param([_COMMIT, _COMMIT], [], id="form"),
])
def test_untrusted(path: Path, commits: list[str], outcomes: object) -> None:
    """Refuse what the command would not write, because a pull request can change the file."""
    written = {"commits": commits, "outcomes": {_API: [{**_OTHER, _TEST: "passed"}, outcomes]}}
    path.write_text(json.dumps(written))
    with pytest.raises(typer.Exit):
        comparison_file.read_comparison("pyld", path)
