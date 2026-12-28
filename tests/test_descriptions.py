"""Test which descriptions of failed tests the check accepts."""

import pytest
import typer

from jeeves.evidence import check_report
from jeeves.page import render_page
from tests.reports import SOURCES, Changes, changed_report

_NAMESPACE = "http://www.w3.org/2001/sw/DataAccess/tests/test-manifest#"
_SUITE_NAMESPACE = "https://w3c.github.io/json-ld-api/tests/vocab#"
_OUTCOME = ("subjectOf", 0, "earl:result", "earl:outcome")
_PLACE = ("@included", 1)
_TEST = changed_report({})["subjectOf"][0]["earl:test"]
_SUITE = next(suite for suite in SOURCES if suite.role == "Test suite")
_FILES = f"{_SUITE.repository}/blob/{_SUITE.commit}"


def _check(description: object, outcome: str = "earl:failed") -> None:
    changes: Changes = {
        _OUTCOME: outcome,
        ("@context", "mf"): _NAMESPACE,
        ("@context", "jld"): _SUITE_NAMESPACE,
        ("@context", "mf:action"): {"@type": "@id"},
        _PLACE: description,
    }
    report = changed_report(changes)
    check_report(report, render_page(report, "PyLD 1 against JSON-LD Framing 2"), SOURCES)


def _describe(key: str = "mf:name", text: str = "<b>Name</b>") -> dict:
    return {"@id": _TEST, "mf:action": f"{_FILES}/tests/frame/0001-in.jsonld", key: text}


def test_failed() -> None:
    """Accept the description of a failed test."""
    _check(_describe())


def test_passed() -> None:
    """Refuse the description of a passed test."""
    with pytest.raises(typer.BadParameter, match="unexpected description"):
        _check(_describe(), "earl:passed")


@pytest.mark.parametrize("description", [
    pytest.param(_describe("@id", "https://w3c.github.io/x#y"), id="unknown test"),
    pytest.param(_describe("mf:action", "https://example.org/tests/x"), id="another site"),
    pytest.param(_describe("mf:action", f"{_FILES}/tests/../../x"), id="folder outside the suite"),
    pytest.param(_describe("dc:title", "x"), id="unknown key"),
    pytest.param(_describe("jld:option", "x"), id="options as a text"),
])
def test_unexpected(description: dict) -> None:
    """Refuse a description that is not only about a failed test and its files."""
    with pytest.raises(typer.BadParameter, match="unexpected description"):
        _check(description)
