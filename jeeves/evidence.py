"""Check EARL reports, which the tested implementation could change."""

import re
from collections.abc import Iterable
from typing import cast

import typer
from pyoxigraph import (
    DefaultGraph,
    Literal,
    NamedNode,
    Quad,
    QuerySolutions,
    RdfFormat,
    Store,
)

_EARL = "http://www.w3.org/ns/earl#"
_TYPE = NamedNode("http://www.w3.org/1999/02/22-rdf-syntax-ns#type")
# The site queries its own data and the reports together: other vocabularies could change its pages.
_VOCABULARIES = (
    _EARL,
    "http://purl.org/dc/terms/",
    "http://usefulinc.com/ns/doap#",
    "http://www.w3.org/ns/prov#",
    "http://xmlns.com/foaf/0.1/",
    "https://schema.org/",
)
# The test, the outcome and the date of a result.
_RESULT_PATTERNS = (
    re.compile(r"https://w3c\.github\.io/[\w./-]+#[\w.-]+", re.ASCII),
    re.compile(rf"{re.escape(_EARL)}(passed|failed|cantTell|inapplicable|untested)"),
    re.compile(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ", re.ASCII),
)
_RESULT_QUERY = """
PREFIX dc: <http://purl.org/dc/terms/>
PREFIX earl: <http://www.w3.org/ns/earl#>
SELECT ?test ?outcome ?date WHERE {
  { ?assertion a earl:Assertion } UNION { ?assertion earl:test ?any }
  OPTIONAL { ?assertion earl:test ?test }
  OPTIONAL { ?assertion earl:result ?result . ?result earl:outcome ?outcome ; dc:date ?date }
}
"""
_SOURCE_QUERY = """
PREFIX prov: <http://www.w3.org/ns/prov#>
PREFIX schema: <https://schema.org/>
SELECT ?role ?commit WHERE {
  ?run prov:used ?source .
  ?source a schema:SoftwareSourceCode ; schema:name ?role ; schema:version ?commit .
}
"""

type _Row = tuple[NamedNode | Literal | None, ...]


def check_report(text: str, commits: dict[str, str]) -> None:
    """Refuse a report that is not only about this run; `commits` has the commit of each source."""
    graph = _parse(text)
    for quad in graph:
        _check_place(quad)
        _check_term(quad)

    sources = [_texts(row) for row in _select(graph, _SOURCE_QUERY)]
    if sorted(sources) != sorted(commits.items()):
        raise typer.BadParameter(f"The report names other sources than this run: {sources}")

    test_results = [_texts(row) for row in _select(graph, _RESULT_QUERY)]
    if not test_results:
        raise typer.BadParameter("The report has no results.")
    for test_result in test_results:
        _check_result(test_result)


def _parse(text: str) -> Store:
    graph = Store()
    try:
        graph.load(text.encode(), format=RdfFormat.JSON_LD)
    except (SyntaxError, ValueError) as error:
        raise typer.BadParameter(f"The report is not JSON-LD: {error}") from None
    return graph


def _check_place(quad: Quad) -> None:
    """Refuse data outside the main graph, which no later check reads, and data about the project itself."""
    if quad.graph_name != DefaultGraph():
        raise typer.BadParameter(f"The report has a named graph: {quad.graph_name}")
    if isinstance(quad.subject, NamedNode) and not quad.subject.value.startswith("https://"):
        raise typer.BadParameter(f"The report describes an unexpected subject: {quad.subject}")


def _check_term(quad: Quad) -> None:
    term = quad.object if quad.predicate == _TYPE else quad.predicate
    if not isinstance(term, NamedNode) or not term.value.startswith(_VOCABULARIES):
        raise typer.BadParameter(f"The report uses an unexpected term: {term}")


def _select(graph: Store, query: str) -> Iterable[_Row]:
    return cast(Iterable[_Row], cast(QuerySolutions, graph.query(query)))


def _texts(row: _Row) -> tuple[str, ...]:
    """Return the text of each term, which is empty for a missing or a blank one."""
    return tuple(str(getattr(term, "value", "")) for term in row)


def _check_result(test_result: tuple[str, ...]) -> None:
    for pattern, text in zip(_RESULT_PATTERNS, test_result, strict=True):
        if not pattern.fullmatch(text):
            raise typer.BadParameter(f"The report has an unexpected result: {test_result}")
