"""Test which reports break the rules of EARL 1.0."""

from types import MappingProxyType

import pytest
import typer

from jeeves.evidence import check_report
from jeeves.page import render_page
from tests.reports import REMOVED, SOURCES, Changes, changed_report

_ASSERTION = ("subjectOf", 0)
_TEST_RESULT = (*_ASSERTION, "earl:result")
_TITLE = ("@included", 1)
_MODE = ("@included", 3)
_ASSERTOR = ("doap:developer",)
_ASSERTED_BY = (*_ASSERTION, "earl:assertedBy")
_EXTRA = ("doap:release",)
_HTML = MappingProxyType({"@type": "http://www.w3.org/1999/02/22-rdf-syntax-ns#HTML", "@value": "<b>"})
_DATE_TYPE = ("@context", "dc:date")


@pytest.mark.parametrize("changes", [
    pytest.param({_ASSERTED_BY: REMOVED}, id="no assertor"),
    pytest.param({_ASSERTED_BY: ["https://a", "https://b"]}, id="two assertors"),
    pytest.param({_ASSERTOR: REMOVED}, id="assertor without a name"),
    pytest.param({(*_ASSERTION, "earl:mode"): "https://x"}, id="unknown mode"),
    pytest.param({("doap:name",): REMOVED}, id="software without a name"),
    pytest.param({("dc:title",): "Another name"}, id="subject with two names"),
    pytest.param({_TITLE: REMOVED}, id="test without a title"),
    pytest.param({_MODE: REMOVED}, id="mode without a title"),
    pytest.param({_DATE_TYPE: {"@type": "xsd:date"}}, id="date with a time"),
    pytest.param({("dc:date",): "2026-01-01"}, id="subject with only the day"),
    pytest.param({(*_TEST_RESULT, "dc:title"): ["x", "y"]}, id="result with two titles"),
])
def test_not_conforming(changes: Changes) -> None:
    """Refuse a report that breaks a rule or a strong recommendation."""
    report = changed_report(changes)
    page = render_page(report, "PyLD 1 against JSON-LD Framing 2")
    with pytest.raises(typer.BadParameter, match="does not conform to EARL"):
        check_report(report, page, SOURCES)


@pytest.mark.parametrize(("changes", "message"), [
    pytest.param({_EXTRA: dict(_HTML)}, "unexpected datatype", id="HTML"),
    pytest.param({_EXTRA: {"@id": "_:\u00e9", "doap:name": "x"}}, "cannot read", id="blank node"),
    pytest.param({_EXTRA: "x" * 5_000_000}, "too long", id="long report"),
    pytest.param({(*_MODE, "doap:name"): "Automatic"}, "unexpected subject", id="other statement about a mode"),
])
def test_hostile(changes: Changes, message: str) -> None:
    """Refuse a report that would stop or delay the check."""
    report = changed_report(changes)
    with pytest.raises(typer.BadParameter, match=message):
        check_report(report, render_page(report, "PyLD 1 against JSON-LD Framing 2"), SOURCES)
