"""Render the tests with new outcomes as HTML."""

from html import escape
from itertools import pairwise

from docs_macros.history import Report, changed_tests


def render_changes(reports: list[Report]) -> list[str]:
    """Return the changes in each report; the oldest one has nothing to compare with."""
    changes = [_changes(*neighbours) for neighbours in pairwise(reports)]
    return ['', *changes]


def _changes(before: Report, after: Report) -> str:
    changes = [_change(*test) for test in changed_tests(before, after)]
    if not changes:
        return '0'
    summary = f'<summary>{len(changes)}</summary>'
    details = '<br>'.join(changes)
    return f'<details>{summary}{details}</details>'


def _change(test: str, before: str, after: str) -> str:
    name = test.rpartition('/')[-1]
    return f'<a href="{escape(test)}">{escape(name)}</a>: {before} → {after}'
