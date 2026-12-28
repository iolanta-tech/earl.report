"""Check the test results in an EARL report."""

import re
from datetime import UTC, datetime, timedelta

import typer

from jeeves.shown import EARL, shown_results

# An assertion without the run is absent from the tables of the site, so it gets no outcome here.
RESULT_QUERY = """
PREFIX dc: <http://purl.org/dc/terms/>
PREFIX earl: <http://www.w3.org/ns/earl#>
PREFIX prov: <http://www.w3.org/ns/prov#>
PREFIX schema: <https://schema.org/>
SELECT ?test ?outcome ?date WHERE {
  { SELECT DISTINCT ?assertion WHERE { { ?assertion a earl:Assertion } UNION { ?assertion earl:test ?any } } }
  OPTIONAL { ?assertion earl:test ?test FILTER(isIRI(?test)) }
  OPTIONAL {
    ?assertion earl:result ?result ; prov:wasGeneratedBy ?run .
    ?result earl:outcome ?outcome ; dc:date ?date .
    ?run prov:used ?runner .
    ?runner a schema:SoftwareSourceCode ; schema:name "Runner" ; schema:version ?version .
  }
}
"""
# The test, the outcome and the date of a result.
_PATTERNS = (
    re.compile(r"https://w3c\.github\.io/[\w./-]+#[\w.-]+", re.ASCII),
    re.compile(rf"{re.escape(EARL)}(passed|failed|cantTell|inapplicable|untested)"),
    re.compile(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ", re.ASCII),
)
# The clock of the computer that ran the tests can be a little fast.
_CLOCK_ERROR = timedelta(hours=1)


def check_results(report: dict, queried: list[tuple[str, ...]]) -> None:
    """Refuse unexpected results, and a report whose page would show other results than a query of it."""
    if not queried:
        raise typer.BadParameter("The report has no results.")
    for test_result in queried:
        _check_result(test_result)
    if sorted(shown_results(report), key=repr) != sorted(queried, key=repr):
        raise typer.BadParameter("The report does not list its results in the form that its page shows.")


def _check_result(test_result: tuple[str, ...]) -> None:
    for pattern, text in zip(_PATTERNS, test_result, strict=True):
        if not pattern.fullmatch(text):
            raise typer.BadParameter(f"The report has an unexpected result: {test_result}")
    _check_date(test_result[-1])


def _check_date(text: str) -> None:
    """Refuse a date in the future, which would keep a report the newest one after later runs."""
    try:
        date = datetime.fromisoformat(text)
    except ValueError:
        raise typer.BadParameter(f"The report has a date that does not exist: {text}") from None
    if date > datetime.now(UTC) + _CLOCK_ERROR:
        raise typer.BadParameter(f"The report has a date in the future: {text}")
