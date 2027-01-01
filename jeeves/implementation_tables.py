"""Show the comparison of two versions of an implementation as Markdown."""

from collections import Counter
from typing import NamedTuple

from jeeves.address import commit_link
from jeeves.checkout import commit_of
from jeeves.comparison import Comparison
from jeeves.comparison_tables import changed_tests, render_rows
from jeeves.implementation_comparison import ImplementationComparison
from jeeves.project import SPECIFICATIONS
from jeeves.registry import read_labels, read_repositories, tested_specifications


class Limit(NamedTuple):
    """The number of rows to show for each test suite, and where to find the others."""

    rows: int
    remaining: str


def render(comparison: ImplementationComparison, limit: Limit | None = None) -> str:
    """Return the number of changed results for each test suite, and tables of the changed tests."""
    address = read_repositories().implementations[comparison.implementation]
    label = read_labels()[address]
    versions = " → ".join(commit_link(address, commit) for commit in comparison.commits)
    parts = (
        f"## Conformance of {label}: {versions}",
        _summary(comparison),
        "This comparison covers no other test suites.",
        *(_details(name, comparison.comparisons[name], limit) for name in comparison.comparisons),
    )
    return "\n\n".join(filter(None, parts))


def _summary(comparison: ImplementationComparison) -> str:
    lines = ["| Test suite | Changed tests |", "| --- | --- |"]
    for name in tested_specifications(comparison.implementation):
        changes = _changes(comparison.comparisons.get(name))
        lines.append(f"| {_suite(name)} | {changes} |")
    return "\n".join(lines)


def _suite(name: str) -> str:
    commit = commit_link(read_repositories().specifications[name], commit_of(SPECIFICATIONS / name))
    label = read_labels()[read_repositories().specifications[name]]
    return f"{label} {commit}"


def _changes(comparison: Comparison | None) -> str:
    if comparison is None:
        return "**No results:** the tests did not finish"
    counts = Counter(map(comparison.change, _changed(comparison)))
    shown = [f"{counts[change]} {change}" for change in counts]
    return "; ".join(shown) or "None"


def _details(name: str, comparison: Comparison, limit: Limit | None) -> str:
    tests = _changed(comparison)
    if not tests:
        return ""
    shown = tests[:limit.rows] if limit else tests
    table = render_rows([comparison], shown, Comparison.change)
    hidden = len(tests) - len(shown)
    note = f"\n\n{hidden} more: {limit.remaining}" if limit and hidden else ""
    return f"### {_suite(name)}\n\n{table}{note}"


def _changed(comparison: Comparison) -> list[str]:
    # The tests that fail only now are first.
    return changed_tests([comparison], comparison.changed())
