"""Check that the site counts the tests of JSON-LD 1.0 separately."""

from pathlib import PurePosixPath

import pytest

from docs_macros.history import read_histories
from docs_macros.old_version import report_old_tests
from jeeves.project import DOCUMENTATION
from tests.old_version_lists import read_lists

_REPORT = "tool/json-ld-api/abc/def.md"
_OUTCOMES = (
    ("old-skipped", "untested"),
    ("old-failed", "failed"),
    ("old-passed", "passed"),
    ("new-passed", "passed"),
    ("new-skipped", "untested"),
)


def _row(test: str, outcome: str) -> dict[str, str]:
    return {
        "report": f"sparqld:{_REPORT}",
        "runner": "abc",
        "date": "2027-01-01T00:00:00Z",
        "test": test,
        "outcome": f"http://www.w3.org/ns/earl#{outcome}",
    }


def test_numbers() -> None:
    """Leave the tests of JSON-LD 1.0 out of the numbers, but keep their outcomes."""
    rows = [_row(*outcome) for outcome in _OUTCOMES]
    histories = read_histories(rows, {"json-ld-api/def": {"old-skipped", "old-failed", "old-passed"}})
    report = histories["tool", "json-ld-api"][0]
    numbers = (report.passed, report.failed, report.total, report.skipped)
    assert numbers == (1, 0, 1, 1)
    assert report.outcomes["old-failed"] == "failed"


def test_missing_list() -> None:
    """Refuse a report whose suite has no list, instead of counting all its tests."""
    with pytest.raises(ValueError, match="def.yamlld is missing"):
        report_old_tests(PurePosixPath(_REPORT), {})


def test_stored_reports() -> None:
    """Each stored report has the list of its suite, also if that suite has no tests of JSON-LD 1.0."""
    lists = read_lists(DOCUMENTATION)
    pages = list(DOCUMENTATION.glob("*/*/*/*.md"))
    assert pages
    for page in pages:
        report = PurePosixPath(page.relative_to(DOCUMENTATION))
        report_old_tests(report, lists)
