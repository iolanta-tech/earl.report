"""Check EARL reports, which the tested implementation could change."""

import re
from collections.abc import Iterable, Sequence
from typing import cast

import typer
from pyoxigraph import Store

from jeeves.conformance import check_conformance
from jeeves.descriptions import check_descriptions
from jeeves.platforms import check_platforms
from jeeves.results import RESULT_QUERY, check_results
from jeeves.shown import RESULTS_KEY, shown_images, shown_sources
from jeeves.site import read_page
from jeeves.statements import check_statement

# All files of the largest suite together have less than one million characters.
_LONGEST_PAGE = 5_000_000
_IMAGE = re.compile(r"[\w./-]+@sha256:[0-9a-f]{64}", re.ASCII)
_SOURCE_QUERY = """
PREFIX prov: <http://www.w3.org/ns/prov#>
PREFIX schema: <https://schema.org/>
SELECT ?role ?repository ?commit WHERE {
  ?run prov:used ?source .
  ?source a schema:SoftwareSourceCode ; schema:name ?role ; schema:version ?commit .
  OPTIONAL { ?source schema:codeRepository ?repository }
}
"""


def check_report(report: dict, page: str, expected_sources: Sequence[tuple[str, str, str]]) -> None:
    """Refuse a report that is not only about this run.

    The site reads the `page` of the report, and `sparqld` finds more in it than JSON-LD has: `$id`, for example.
    An expected source has a role, a repository and a commit.
    """
    if len(page) > _LONGEST_PAGE:
        raise typer.BadParameter(f"The report is too long: {len(page)} characters")
    _check_keys(report)
    graph = read_page(page)
    for quad in graph:
        check_statement(quad)

    # The page shows the sources as the report lists them, and a query finds them anywhere in it.
    for sources in (_select(graph, _SOURCE_QUERY), shown_sources(report)):
        if sorted(sources, key=repr) != sorted(expected_sources):
            raise typer.BadParameter(f"The report names other sources than this run: {sources}")
    images = shown_images(report)
    if len(images) != 1 or not _IMAGE.fullmatch(images[0]):
        raise typer.BadParameter(f"The report does not name one container image: {images}")
    check_platforms(report)
    check_results(report, _select(graph, RESULT_QUERY))
    _check_descriptions(report, expected_sources)
    check_conformance(graph)


def _check_descriptions(report: dict, expected_sources: Sequence[tuple[str, str, str]]) -> None:
    for role, repository, commit in expected_sources:
        if role == "Test suite":
            check_descriptions(report, repository, commit)


def _check_keys(report: dict) -> None:
    """Refuse the keys of MkDocs, which JSON-LD ignores: `template` is one of them."""
    # The other keys of a report are keywords of JSON-LD or have a prefix.
    keys = [key for key in report if not re.search("^@|:", key)]
    if keys != [RESULTS_KEY]:
        raise typer.BadParameter(f"The report has unexpected keys: {keys}")


def _select(graph: Store, query: str) -> list[tuple[str, ...]]:
    """Return the text of each term, which is empty for a missing or a blank one."""
    rows = cast(Iterable[Iterable[object]], graph.query(query))
    return [tuple(map(_text, row)) for row in rows]


def _text(term: object) -> str:
    return str(getattr(term, "value", ""))
