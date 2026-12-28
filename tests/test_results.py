"""Check how a table shows the result of a run."""

import re
from pathlib import PurePosixPath

import pytest

from docs_macros.history import Report
from docs_macros.results import RESULT_TITLES, result_link

type Numbers = tuple[int, int, int, int | None]

_PATH = PurePosixPath("report.md")
# The numbers of passed, failed, run and skipped tests, the text about skipped tests, the bar, and the numbers below it.
_RUNS = (
    ((5, 0, 5, None), "", "passed", "5 passed, unknown skipped"),
    ((5, 0, 5, 0), "0 (−1)", "passed", "5 passed, 0 (−1) skipped"),
    ((0, 5, 5, 2), "2", "failed, skipped", "0 passed, 5 failed, 2 skipped"),
    ((3, 1, 5, 0), "", "passed, failed, other", "3 passed, 1 failed, 1 other"),
)


@pytest.mark.parametrize(("numbers", "skipped", "segments", "texts"), _RUNS)
def test_result(numbers: Numbers, skipped: str, segments: str, texts: str) -> None:
    """Show each kind of result, but no part of the bar for the number zero."""
    report = Report(_PATH, "runner", "2026-12-28", {}, *numbers)
    link = result_link(report, skipped)
    assert ", ".join(re.findall("test-bar__([a-z]+)", link)) == segments
    assert ", ".join(re.findall(">([^<>]+)</span>", link)) == texts


def test_unknown_skipped_title() -> None:
    """Explain why an old report has no number of skipped tests."""
    report = Report(_PATH, "runner", "2026-12-28", {}, 5, 0, 5, None)
    link = result_link(report, "")
    assert f'title="{RESULT_TITLES["unknown"]}">unknown skipped' in link
    assert RESULT_TITLES["skipped"] not in link
