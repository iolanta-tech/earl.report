"""Show the comparisons of implementations as Markdown."""

from collections.abc import Callable
from urllib.parse import quote

from jeeves.comparison import Comparison, union


def render_comparisons(comparisons: list[Comparison]) -> str:
    """Return tables of the tests with another result, the new tests and the removed tests."""
    before = union(comparison.before for comparison in comparisons)
    after = union(comparison.after for comparison in comparisons)
    changed = changed_tests(comparisons, before & after)
    tables = (
        _table("Changed results", comparisons, changed, Comparison.change),
        _table("New tests", comparisons, sorted(after - before), Comparison.new),
        _table("Removed tests", comparisons, sorted(before - after), Comparison.old),
    )
    return "\n\n".join(filter(None, tables)) or "Each test has the same result with both versions."


def changed_tests(comparisons: list[Comparison], tests: set[str]) -> list[str]:
    """Return the tests with another result; the ones that fail only now are first."""
    changed = tests & union(map(Comparison.changed, comparisons))
    regressions = changed & union(map(Comparison.regressions, comparisons))
    others = changed - regressions
    return sorted(regressions) + sorted(others)


def _table(
    title: str,
    comparisons: list[Comparison],
    tests: list[str],
    outcome: Callable[[Comparison, str], str],
) -> str:
    """Return a table under its title; nothing without tests."""
    if not tests:
        return ""
    rows = render_rows(comparisons, tests, outcome)
    return f"## {title}\n\n{rows}"


def render_rows(
    comparisons: list[Comparison],
    tests: list[str],
    outcome: Callable[[Comparison, str], str],
) -> str:
    """Return a table with a row for each test and a column for each comparison."""
    header = ["Test", *(comparison.title for comparison in comparisons)]
    separator = ["---" for _ in header]
    lines = [_row(header), _row(separator)]
    for test in tests:
        outcomes = [outcome(comparison, test) for comparison in comparisons]
        lines.append(_row([_link(test), *outcomes]))
    return "\n".join(lines)


def _row(cells: list[str]) -> str:
    text = " | ".join(cells)
    return f"| {text} |"


def _link(test: str) -> str:
    # The tested code wrote the address, so it could contain Markdown.
    address = quote(test, safe=":/#%", errors="replace")
    name = address.rpartition("/")[-1]
    return f"[{name}]({address})"
