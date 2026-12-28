"""Check how the site shows skipped tests."""

from pathlib import PurePosixPath

import pytest

from docs_macros.history import Report, changed_tests
from docs_macros.skipped import skipped_change, skipped_difference

_DIFFERENCE = "The number of skipped API tests differs: A skips 26, B skips 99."
# The numbers of two runs, and the text about the second one.
_CHANGES = (
    (26, 99, "99 (+73)"),
    (99, 26, "26 (−73)"),
    (26, 26, "26"),
    (26, 0, "0 (−26)"),
    (0, 26, "26 (+26)"),
    (None, 26, "26"),
    (None, None, ""),
)


def _stored(skipped: int | None, **outcomes: str) -> Report:
    return Report(PurePosixPath("report.md"), "runner", "2026-12-28T00:00:00Z", outcomes, 1, 0, 1, skipped)


def test_changed_tests() -> None:
    """Report a test that is skipped now, but not one that an older report only left out."""
    before = _stored(None, first="passed")
    after = _stored(2, first="untested", second="untested")
    assert changed_tests(before, after) == [("first", "passed", "untested")]


@pytest.mark.parametrize(
    ("before", "after", "text"),
    _CHANGES,
)
def test_skipped_change(before: int | None, after: int | None, text: str) -> None:
    """Show the difference only if both reports count their skipped tests."""
    assert skipped_change(_stored(before), _stored(after)) == text


@pytest.mark.parametrize(
    ("other", "text"),
    [(99, _DIFFERENCE), (26, ""), (None, "")],
)
def test_skipped_difference(other: int | None, text: str) -> None:
    """Name the numbers only if two implementations have different ones."""
    reports = {"A": _stored(26), "B": _stored(other)}
    assert skipped_difference("API", reports) == text
