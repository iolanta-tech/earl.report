"""Test which reports the check accepts.

The code of an implementation can write anything into its report. Each hostile report here
would hide a failed test, change another page of the site or put HTML into a page.
"""

import pytest
import typer

from jeeves.evidence import check_report
from jeeves.page import render_page
from tests.reports import REMOVED, SOURCES, Changes, changed_report, nested, other_run

_FIRST = ("subjectOf", 0)
_TEST_RESULT = (*_FIRST, "earl:result")
_OUTCOME = (*_TEST_RESULT, "earl:outcome")
_DATE = (*_TEST_RESULT, "dc:date")
_TEST = (*_FIRST, "earl:test")
_RUN_LINK = (*_FIRST, "prov:wasGeneratedBy")
_USED = ("@included", 0, "prov:used")
# The check reads the data at these places but does not expect anything special there.
_DEVELOPER = ("doap:developer",)
_EXTRA = ("doap:release", "ignored")

_LABEL = "http://www.w3.org/2000/01/rdf-schema#label"
_PROCESS = "https://vocab.methodandstructure.com/process-model#"
_GOAL = "urn:earl-report:goal"
_TEST_ADDRESS = "https://w3c.github.io/json-ld-framing/tests/frame-manifest#t0001"

_CODE = "{{ 7 * 7 }}"

_KEYS = "unexpected keys"
_SUBJECT = "unexpected subject"
_TERM = "unexpected term"
_GRAPH = "outside its own graph"
_SOURCES = "other sources"
_UNEXPECTED_RESULT = "unexpected result"
_IMAGE = "container image"
_PLATFORM = "unexpected platform"
_FORM = "does not list its results in the form"


def _check(changes: Changes) -> None:
    report = changed_report(changes)
    check_report(report, render_page(report, "PyLD 1 against JSON-LD Framing 2"), SOURCES)


@pytest.mark.parametrize("changes", [
    pytest.param({}, id="unchanged"),
    pytest.param({_OUTCOME: "earl:failed"}, id="failed test"),
    pytest.param({_DATE: "2026-01-01T00:00:00Z"}, id="old date"),
    pytest.param({("doap:name",): _CODE, ("dc:title",): _CODE}, id="template code as a text"),
    pytest.param({_EXTRA: "x\n---\ny"}, id="end of the frontmatter in a text"),
    pytest.param({("@context", "title"): "@type"}, id="title as a type"),
])
def test_accepted(changes: Changes) -> None:
    """Accept a report that shows its own results only."""
    _check(changes)


@pytest.mark.parametrize(("changes", "message"), [
    pytest.param({_RUN_LINK: REMOVED}, _UNEXPECTED_RESULT, id="result without a run"),
    pytest.param(other_run(), _UNEXPECTED_RESULT, id="run with a runner without a version"),
    pytest.param(other_run(version="abc"), _SOURCES, id="run with another runner"),
    pytest.param({_TEST_RESULT: REMOVED}, _UNEXPECTED_RESULT, id="assertion without a result"),
    pytest.param({("subjectOf",): []}, "no results", id="no results"),
    pytest.param({_OUTCOME: "http://www.w3.org/ns/earl#passed"}, _FORM, id="outcome as an address"),
    pytest.param({_TEST: {"@id": _TEST_ADDRESS}}, _FORM, id="test as an object"),
    pytest.param({("@context", "earl:test"): {}}, _UNEXPECTED_RESULT, id="test as a text"),
    pytest.param(
        {_DEVELOPER: {"@type": "earl:Assertion", "earl:test": {"@id": _TEST_ADDRESS}}},
        _UNEXPECTED_RESULT,
        id="assertion that the page does not show",
    ),
    pytest.param({_DATE: "9999-99-99T99:99:99Z"}, "does not exist", id="impossible date"),
    pytest.param({_DATE: "2026-02-30T10:00:00Z"}, "does not exist", id="missing day"),
    pytest.param({_DATE: "2999-01-01T00:00:00Z"}, "in the future", id="future date"),
])
def test_hidden_results(changes: Changes, message: str) -> None:
    """Refuse a report whose results the site would miss, or would show in the wrong order."""
    with pytest.raises(typer.BadParameter, match=message):
        _check(changes)


@pytest.mark.parametrize(("changes", "message"), [
    pytest.param({(*_USED, 0, "schema:version"): "abc"}, _SOURCES, id="other commit"),
    pytest.param(
        {(*_USED, 0, "schema:codeRepository"): {"@id": "javascript:alert(1)"}},
        _SOURCES,
        id="script as a repository",
    ),
    pytest.param(
        {(*_USED, 4): {"schema:name": "Test suite", "schema:identifier": "fake"}},
        _IMAGE,
        id="fifth source",
    ),
    pytest.param({("@included", 1): {"prov:used": []}}, _SOURCES, id="second run"),
    pytest.param(
        {_DEVELOPER: {"prov:used": {
            "@type": "schema:SoftwareSourceCode", "schema:name": "Runner", "schema:version": "x",
        }}},
        _SOURCES,
        id="runner that the page does not show",
    ),
    pytest.param({(*_USED, 0, "schema:runtimePlatform"): 3}, _PLATFORM, id="platform that is not a text"),
    pytest.param({(*_USED, 0, "schema:runtimePlatform"): "Ruby 4\n"}, _PLATFORM, id="platform with a new line"),
    pytest.param({(*_USED, 3, "schema:identifier"): "uv:latest"}, _IMAGE, id="image without a digest"),
])
def test_other_sources(changes: Changes, message: str) -> None:
    """Refuse a report that names other sources than its run used."""
    with pytest.raises(typer.BadParameter, match=message):
        _check(changes)


@pytest.mark.parametrize(("changes", "message"), [
    pytest.param({("template",): "main.html"}, _KEYS, id="template"),
    pytest.param({("title",): "<script>"}, _KEYS, id="title"),
    pytest.param({("@context", "title"): _LABEL}, _TERM, id="title as a label"),
    pytest.param({("@context", "hide"): _LABEL}, _TERM, id="hide as a label"),
    pytest.param(
        {("@id",): REMOVED, ("@context", "template"): "@id"},
        _SUBJECT,
        id="template as an address",
    ),
    pytest.param({_TEST: "https://w3c.github.io/x#'onclick=alert(1)"}, _UNEXPECTED_RESULT, id="script in a test"),
    pytest.param({_DEVELOPER: {"@id": _GOAL, _LABEL: "x"}}, _SUBJECT, id="goal of the project"),
    pytest.param({_DEVELOPER: {"$id": _GOAL, "doap:name": "x"}}, _SUBJECT, id="goal with a dollar key"),
    pytest.param({_DEVELOPER: {"@id": "x", _LABEL: "x"}}, _SUBJECT, id="relative address"),
    pytest.param({_DEVELOPER: {"@type": f"{_PROCESS}Goal"}}, _TERM, id="type of the roadmap"),
    pytest.param({_DEVELOPER: {"$type": f"{_PROCESS}Goal"}}, _TERM, id="type with a dollar key"),
    pytest.param(
        {_DEVELOPER: {"@id": "https://x", "@graph": [{"@id": "https://y", "doap:name": "z"}]}},
        _GRAPH,
        id="other graph",
    ),
    pytest.param(
        {_DEVELOPER: {"@id": "sparqld:", "@graph": [{"@id": "sparqld:pyld/index.md", "doap:name": "z"}]}},
        _GRAPH,
        id="data about another page",
    ),
])
def test_other_pages(changes: Changes, message: str) -> None:
    """Refuse a report that could change its template or another page."""
    with pytest.raises(typer.BadParameter, match=message):
        _check(changes)


@pytest.mark.parametrize("changes", [
    pytest.param({("@context",): "https://example.org/context"}, id="remote context"),
    pytest.param({_EXTRA: 10**400}, id="huge number"),
    pytest.param({_EXTRA: nested(200)}, id="many levels"),
    pytest.param({_EXTRA: "\ud800"}, id="half of a character"),
])
def test_unreadable(changes: Changes) -> None:
    """Refuse a report that the site cannot read."""
    with pytest.raises(typer.BadParameter):
        _check(changes)
