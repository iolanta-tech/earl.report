"""Test what this service makes of the results that a container writes."""

import json

import pytest
import typer

from jeeves.assertions import write_report
from jeeves.run_results import read_results

_TEST = "https://w3c.github.io/json-ld-api/tests/expand-manifest#t0001"
_LONG_TEXT = "x" * 20000


def _read(*outcomes: object) -> list[dict[str, str]]:
    written = json.dumps(outcomes)
    return read_results("PyLD", f"CPython 3.13.18\n{written}").outcomes


def _failed(**reason: object) -> dict[str, object]:
    return {"test": _TEST, "outcome": "failed", **reason}


@pytest.mark.parametrize("expected", [
    {"test": _TEST, "outcome": "passed"},
    _failed(output="{}"),
    _failed(error="ValueError: x"),
])
def test_accepted(expected: dict[str, object]) -> None:
    """Accept the results that the implementations write."""
    assert _read(expected) == [expected]


@pytest.mark.parametrize("unexpected", [
    pytest.param("passed", id="text"),
    pytest.param({"outcome": "passed"}, id="no test"),
    pytest.param({"test": _TEST}, id="no outcome"),
    pytest.param({"test": _TEST, "outcome": "untested"}, id="skipped test"),
    pytest.param({"test": _TEST, "outcome": ["passed"]}, id="outcome as a list"),
    pytest.param({"test": _TEST, "outcome": "passed", "error": "x"}, id="passed test with an error"),
    pytest.param({"test": _TEST, "outcome": "passed", "@id": "https://x"}, id="other key"),
    pytest.param(_failed(), id="failure without a reason"),
    pytest.param(_failed(output="x", error="x"), id="two reasons"),
    pytest.param(_failed(output={}), id="output that is not a text"),
])
def test_unexpected(unexpected: object) -> None:
    """Refuse a result in another form, also after a good one."""
    with pytest.raises(typer.Exit):
        _read({"test": _TEST, "outcome": "passed"}, unexpected)


@pytest.mark.parametrize("written", ["", "[]", "\x00 1\n[]", "Ruby 4.0.10", "Ruby 4.0.10\n[]", "Ruby 4.0.10\n{}", "Ruby 4.0.10\n[{"])
def test_no_results(written: str) -> None:
    """Refuse an incomplete output, and one without results."""
    with pytest.raises(typer.Exit):
        read_results("Ruby JSON-LD", written)


@pytest.mark.parametrize(("output", "expected"), [
    (_LONG_TEXT, _LONG_TEXT),
    (f"{_LONG_TEXT}x", f"{_LONG_TEXT}\n…"),
    ("\ud800", "\ufffd"),
    ("😀", "😀"),
])
def test_output(output: str, expected: str) -> None:
    """Shorten a long output, and replace half of a character."""
    report = write_report("https://github.com/x/y", "Y", _read(_failed(output=output)))
    assert report["subjectOf"][0]["earl:result"]["prov:value"] == expected
