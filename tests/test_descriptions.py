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
        _PLACE: description,
    }
    report = changed_report(changes)
    check_report(report, render_page(report, "PyLD 1 against JSON-LD Framing 2"), SOURCES)


def _suite_file(address: str = "/tests/frame/0001-in.jsonld", text: object = "</code>") -> dict:
    return {"@id": f"{_FILES}{address}", "prov:value": text}


def _describe(key: str = "dc:title", described: object = "<b>Name</b>") -> dict:
    source = f"{_FILES}/tests/frame-manifest.jsonld#L1"
    return {
        "@id": _TEST,
        "@type": "earl:TestCase",
        "dc:title": "Name",
        "dc:source": source,
        "mf:action": _suite_file(),
        key: described,
    }


def test_failed() -> None:
    """Accept the description of a failed test."""
    _check(_describe())


def test_passed() -> None:
    """Refuse the description of a passed test."""
    with pytest.raises(typer.BadParameter, match="unexpected description"):
        _check(_describe(), "earl:passed")


@pytest.mark.parametrize("description", [
    pytest.param(_describe("@id", "https://w3c.github.io/x#y"), id="unknown test"),
    pytest.param(_describe("dc:source", "https://example.org/tests/x"), id="another site"),
    pytest.param(_describe("mf:action", _suite_file("/tests/../../x")), id="folder outside the suite"),
    pytest.param(_describe("mf:action", _suite_file(text=["x"])), id="file without a text"),
    pytest.param(_describe("mf:action", _suite_file(text="x" * 100001)), id="file with a long text"),
    pytest.param(_describe("mf:action", f"{_FILES}/tests/x"), id="file as an address"),
    pytest.param(_describe("mf:name", "x"), id="unknown key"),
    pytest.param(_describe("dc:title", ["x"]), id="title that is not a text"),
    pytest.param(_describe("jld:option", "x"), id="options as a text"),
])
def test_unexpected(description: dict) -> None:
    """Refuse a description that is not only about a failed test and its files."""
    with pytest.raises(typer.BadParameter, match="unexpected description"):
        _check(description)
