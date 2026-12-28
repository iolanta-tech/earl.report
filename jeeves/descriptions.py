"""The form of the descriptions of tests that did not pass, which `overrides/report.html` shows."""

import re
from types import MappingProxyType

import typer

from jeeves.shown import RESULTS_KEY

# Each field of a test in a manifest, and its key in a report.
TEXTS = MappingProxyType({
    "name": "mf:name",
    "purpose": "dc:description",
    "expectErrorCode": "jld:expectErrorCode",
    "requires": "jld:requires",
})
FILES = MappingProxyType({
    "input": "mf:action",
    "context": "jld:context",
    "frame": "jld:frame",
    "expect": "mf:result",
})
OPTIONS = "jld:option"
SOURCE = "dc:source"
LINKS = frozenset((SOURCE, *FILES.values()))
_IDENTIFIER = "@id"
_KEYS = LINKS.union((_IDENTIFIER, OPTIONS), TEXTS.values())


def files_address(repository: str, commit: str) -> str:
    """Return the address of the files of a commit."""
    return f"{repository}/blob/{commit}/"


def tests_not_passed(report: dict) -> set[str]:
    """Return the address of each test that a description can be about."""
    others = (assertion for assertion in report[RESULTS_KEY] if not _is_passed(assertion))
    return {str(assertion.get("earl:test")) for assertion in others}


def check_descriptions(report: dict, repository: str, commit: str) -> None:
    """Refuse a description of another test, or one with a link to something else than the test suite."""
    address = re.escape(files_address(repository, commit))
    link = re.compile(rf"{address}tests(/[\w-][\w.-]*)+(#[\w-]+)?", re.ASCII)
    tests = tests_not_passed(report)
    for description in report["@included"][1:]:
        if not _is_expected(description, tests, link):
            raise typer.BadParameter(f"The report has an unexpected description: {description}")


def _is_passed(assertion: dict) -> bool:
    test_result = assertion.get("earl:result")
    return isinstance(test_result, dict) and test_result.get("earl:outcome") == "earl:passed"


def _is_expected(description: object, tests: set[str], link: re.Pattern[str]) -> bool:
    if not isinstance(description, dict) or description.get(_IDENTIFIER) not in tests:
        return False
    # The page lists the options.
    if not isinstance(description.get(OPTIONS, {}), dict):
        return False
    links = [str(description[key]) for key in LINKS if key in description]
    return _KEYS.issuperset(description) and all(map(link.fullmatch, links))
