"""The form of the descriptions of tests that did not pass, which `overrides/report.html` shows."""

import re
from types import MappingProxyType

import typer

from jeeves.shown import RESULTS_KEY
from jeeves.texts import FILE_TEXT, check_reasons, is_text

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
_IDENTIFIER = "@id"
_OTHER_KEYS = frozenset((_IDENTIFIER, SOURCE, OPTIONS))
_KEYS = _OTHER_KEYS.union(TEXTS.values(), FILES.values())
_FILE_KEYS = frozenset((_IDENTIFIER, FILE_TEXT))
# The page lists tests with these outcomes without a description.
_NOT_DESCRIBED = ("earl:passed", "earl:untested")


def files_address(repository: str, commit: str) -> str:
    """Return the address of the files of a commit."""
    return f"{repository}/blob/{commit}/"


def tests_not_passed(report: dict) -> set[str]:
    """Return the address of each test that a description can be about."""
    others = (assertion for assertion in report[RESULTS_KEY] if _has_description(assertion))
    return {str(assertion.get("earl:test")) for assertion in others}


def check_descriptions(report: dict, repository: str, commit: str) -> None:
    """Refuse a description of another test, or one with a link to something else than the test suite."""
    address = re.escape(files_address(repository, commit))
    link = re.compile(rf"{address}tests(/[\w-][\w.-]*)+(#[\w-]+)?", re.ASCII)
    tests = tests_not_passed(report)
    check_reasons(report)
    for description in report["@included"][1:]:
        if not _is_expected(description, tests, link):
            raise typer.BadParameter(f"The report has an unexpected description: {description}")


def _has_description(assertion: dict) -> bool:
    test_result = assertion.get("earl:result")
    return not isinstance(test_result, dict) or test_result.get("earl:outcome") not in _NOT_DESCRIBED


def _is_expected(description: object, tests: set[str], link: re.Pattern[str]) -> bool:
    if not isinstance(description, dict) or description.get(_IDENTIFIER) not in tests:
        return False
    # The page lists the options.
    if not isinstance(description.get(OPTIONS, {}), dict):
        return False
    files = [description[key] for key in FILES.values() if key in description]
    if not _KEYS.issuperset(description) or not all(map(_is_file, files)):
        return False
    links = [described[_IDENTIFIER] for described in files]
    links.append(description.get(SOURCE))
    return all(link.fullmatch(str(address)) for address in links)


def _is_file(description: object) -> bool:
    """Tell if this describes a file of the test suite with its address and its text."""
    if not isinstance(description, dict) or description.keys() != _FILE_KEYS:
        return False
    return is_text(description[FILE_TEXT])
