"""Give a title to everything that EARL requires a title for."""

from pathlib import Path
from types import MappingProxyType

from pyoxigraph import Literal, NamedNode, Quad

from jeeves.shown import EARL, INCLUDED, RESULTS_KEY
from jeeves.suite_tests import suite_tests

TITLE = "dc:title"
TEST_TYPE = "earl:TestCase"
_IDENTIFIER = "@id"
_DUBLIN_CORE = "http://purl.org/dc/terms/"
_RDF_TYPE = NamedNode("http://www.w3.org/1999/02/22-rdf-syntax-ns#type")
_TYPE = "@type"
# The class, the title and the description of each mode and outcome, from https://www.w3.org/TR/EARL10-Schema/.
_TERMS = MappingProxyType({
    "automatic": (
        "TestMode",
        "Automatic",
        "where the test was carried out automatically by the software tool and without any human intervention",
    ),
    "passed": ("Pass", "Passed", "the subject passed the test"),
    "failed": ("Fail", "Failed", "the subject failed the test"),
    "cantTell": ("CannotTell", "Cannot tell", "it is unclear if the subject passed or failed the test"),
    "inapplicable": ("NotApplicable", "Inapplicable", "the test is not applicable to the subject"),
    "untested": ("NotTested", "Untested", "the test has not been carried out"),
})


def add_titles(report: dict, specification: Path) -> None:
    """Add the title of each test in the report, and of the modes and outcomes."""
    # The run is the first one, and the descriptions of tests follow it.
    run, *descriptions = report[INCLUDED]
    described = {description[_IDENTIFIER]: description for description in descriptions}
    for title in _titles(report, specification):
        test = title[_IDENTIFIER]
        described[test] = title | described.get(test, {})
    report[INCLUDED] = [run, *described.values(), *terms()]


def _titles(report: dict, specification: Path) -> list[dict]:
    reported = {str(assertion.get("earl:test")) for assertion in report[RESULTS_KEY]}
    return [
        {_IDENTIFIER: test, _TYPE: TEST_TYPE, TITLE: name}
        for test, name in dict(suite_tests(specification)).items()
        if test in reported
    ]


def terms() -> list[dict]:
    """Describe the modes and outcomes of EARL."""
    return [
        {_IDENTIFIER: f"earl:{name}", _TYPE: f"earl:{kind}", TITLE: title, "dc:description": text}
        for name, (kind, title, text) in _TERMS.items()
    ]


def is_about_term(quad: Quad) -> bool:
    """Tell if this is a part of the description of a mode or an outcome."""
    name = quad.subject.value if isinstance(quad.subject, NamedNode) else ""
    term = _TERMS.get(name.removeprefix(EARL))
    if term is None or not name.startswith(EARL):
        return False
    kind, title, text = term
    return (quad.predicate, quad.object) in {
        (_RDF_TYPE, NamedNode(EARL + kind)),
        (NamedNode(f"{_DUBLIN_CORE}title"), Literal(title)),
        (NamedNode(f"{_DUBLIN_CORE}description"), Literal(text)),
    }
