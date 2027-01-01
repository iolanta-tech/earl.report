"""Test what `j compare-implementation` shows."""

import re

import pytest

from jeeves import implementation_tables
from jeeves.comparison import Comparison
from jeeves.implementation_comparison import ImplementationComparison

_ADDRESS = "https://w3c.github.io/x/tests/expand-manifest#t"
_BEFORE = ("passed", "failed", "passed", "passed")
_AFTER = ("untested", "passed", "failed", "passed")


@pytest.fixture(name="comparison")
def _comparison(monkeypatch: pytest.MonkeyPatch) -> ImplementationComparison:
    """Return three changes in one of the two suites; the other one has no results."""
    monkeypatch.setattr(implementation_tables, "commit_of", lambda _: "c")
    changes = Comparison("Result", _outcomes(_BEFORE), _outcomes(_AFTER))
    return ImplementationComparison("pyld", ["a", "b"], {"json-ld-api": changes})


def _outcomes(outcomes: tuple[str, ...]) -> dict[str, str]:
    return {f"{_ADDRESS}{number}": outcome for number, outcome in enumerate(outcomes)}


def test_changes(comparison: ImplementationComparison) -> None:
    """Count each kind of change, and start the table with the test that fails only now."""
    text = implementation_tables.render(comparison)
    assert "| 1 passed → failed; 1 passed → skipped; 1 failed → passed |" in text
    assert re.findall(r"^\| \[expand-manifest#t(\d)", text, re.MULTILINE) == ["2", "0", "1"]


def test_no_results(comparison: ImplementationComparison) -> None:
    """Never show a suite without results as a suite without changes."""
    assert comparison.missing() == ["json-ld-framing"]
    assert "**No results:** the tests did not finish" in implementation_tables.render(comparison)


def test_limit(comparison: ImplementationComparison) -> None:
    """Show only some rows, and tell where the others are."""
    text = implementation_tables.render(comparison, implementation_tables.Limit(1, "elsewhere"))
    assert text.count("\n| [") == 1
    assert text.endswith("\n\n2 more: elsewhere")
