"""Test what `j compare` shows."""

import pytest

from jeeves.comparison import Comparison
from jeeves.comparison_tables import render_comparisons
from jeeves.outcomes import Outcomes, outcomes_by_test

_SUITE = "https://w3c.github.io/json-ld-api/tests/"


def _rows(*outcomes: tuple[Outcomes, Outcomes]) -> list[str]:
    """Return the titles and the rows of the tables, without their headers."""
    comparisons = [Comparison("X", before, after) for before, after in outcomes]
    lines = render_comparisons(comparisons).splitlines()
    return [line for line in lines if line and not line.startswith(("| Test", "| ---"))]


@pytest.mark.parametrize(("before", "after", "expected"), [
    pytest.param({"a": "passed"}, {"a": "failed"}, ["## Changed results", "| [a](a) | passed → failed |"], id="changed"),
    pytest.param({}, {"a": "failed"}, ["## New tests", "| [a](a) | failed |"], id="new"),
    pytest.param({}, {"a": "untested"}, ["## New tests", "| [a](a) | skipped |"], id="new and skipped"),
    pytest.param({"a": "passed"}, {}, ["## Removed tests", "| [a](a) | passed |"], id="removed"),
    pytest.param({"a": "failed"}, {"a": "failed"}, ["Each test has the same result with both versions."], id="same"),
])
def test_table(before: Outcomes, after: Outcomes, expected: list[str]) -> None:
    """Show each kind of difference, but no test with the same result."""
    assert _rows((before, after)) == expected


def test_order() -> None:
    """Start with the tests that an implementation no longer passes, and show the results of the others too."""
    first = ({"a": "failed", "b": "passed"}, {"a": "passed", "b": "passed"})
    second = ({"a": "failed", "b": "passed"}, {"a": "failed", "b": "failed"})
    assert _rows(first, second)[1:] == [
        "| [b](b) | passed | passed → failed |",
        "| [a](a) | failed → passed | failed |",
    ]


def test_same_address() -> None:
    """Notice that one of two tests with the same address fails now."""
    before = outcomes_by_test([("a", "failed"), ("b", "passed"), ("b", "passed")])
    after = outcomes_by_test([("a", "passed"), ("b", "passed"), ("b", "failed")])
    assert _rows((before, after))[1:] == [
        "| [b](b) | passed, passed → failed, passed |",
        "| [a](a) | failed → passed |",
    ]


@pytest.mark.parametrize(("name", "expected"), [
    ("expand-manifest#t0001", "expand-manifest#t0001"),
    ("x|y\n[z](q)<b>", "x%7Cy%0A%5Bz%5D%28q%29%3Cb%3E"),
    ("\ud800", "%3F"),
])
def test_address(name: str, expected: str) -> None:
    """Link to a test, but let its address change nothing else in the table."""
    after = {f"{_SUITE}{name}": "passed"}
    row = f"| [{expected}]({_SUITE}{expected}) | passed |"
    assert _rows(({}, after))[1:] == [row]
