"""Write test results as an EARL report."""

from datetime import UTC, datetime
from types import MappingProxyType

from jeeves.shown import RESULTS_KEY

_IDENTIFIER = "@id"
_TYPE = "@type"
_LINKS = ("doap:homepage", "earl:assertedBy", "earl:mode", "earl:test", "earl:outcome")
# This service runs the tests and reports what they say.
ASSERTOR = "https://earl.report/"
# The page shows this many characters of an output or an error.
_LIMIT = 20000
_REASONS = MappingProxyType({"output": "prov:value", "error": "earl:info"})


def write_report(repository: str, label: str, outcomes: list[dict[str, str]]) -> dict:
    """Return the report of the implementation in a repository."""
    return {
        "@context": {
            "doap": "http://usefulinc.com/ns/doap#",
            "dc": "http://purl.org/dc/terms/",
            "earl": "http://www.w3.org/ns/earl#",
            RESULTS_KEY: {"@reverse": "earl:subject"},
            **{link: {_TYPE: _IDENTIFIER} for link in _LINKS},
        },
        _IDENTIFIER: repository,
        _TYPE: ["doap:Project", "earl:TestSubject", "earl:Software"],
        "doap:name": label,
        "dc:title": label,
        "doap:homepage": repository,
        RESULTS_KEY: [assertion(**test_result) for test_result in outcomes],
    }


def assertion(test: str, outcome: str, **reasons: str) -> dict:
    """Return the assertion that a test has an outcome now, with the reason of a failure."""
    return {
        _TYPE: "earl:Assertion",
        "earl:assertedBy": ASSERTOR,
        "earl:mode": "earl:automatic",
        "earl:test": test,
        "earl:result": {
            _TYPE: "earl:TestResult",
            "dc:date": datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "earl:outcome": f"earl:{outcome}",
            **{_REASONS[reason]: _shorten(text) for reason, text in reasons.items()},
        },
    }


def describe_assertor() -> dict:
    """Describe this service, which EARL requires a name for."""
    return {_IDENTIFIER: ASSERTOR, _TYPE: ["earl:Assertor", "earl:Software"], "doap:name": "earl.report"}


def _shorten(text: str) -> str:
    # JSON can have half of a character, which the check refuses.
    start = text[:_LIMIT].encode("utf-16", "surrogatepass").decode("utf-16", "replace")
    return f"{start}\n…" if len(text) > _LIMIT else start
