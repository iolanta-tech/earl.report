"""Render the history of test runs as Markdown."""

from functools import partial

from docs_macros.changes import render_changes
from docs_macros.history import Histories, Pair, Report
from docs_macros.repositories import (
    OWN_REPOSITORY,
    Repositories,
    commit_link,
    repository_link,
)

_HEADER = (
    '| Date | Implementation | Test suite | Run by | Passed | Changed results | EARL |',
    '|---|---|---|---|--:|---|---|',
)


def render_history(histories: Histories, repositories: Repositories) -> str:
    """Return a table of runs, the newest first, for each implementation and test suite."""
    sections = [_section(repositories, *history) for history in histories.items()]
    return '\n\n'.join(sections) or 'No report is stored yet.'


def section_anchor(pair: Pair) -> str:
    """Return the anchor of the table of an implementation and a test suite."""
    return '-'.join(pair)


def _section(repositories: Repositories, pair: Pair, reports: list[Report]) -> str:
    implementation, suite = pair
    addresses = (repositories.implementations[implementation], repositories.specifications[suite])
    row = partial(_row, *addresses)
    rows = map(row, reversed(reports), reversed(render_changes(reports)))
    return '\n'.join((_heading(addresses, pair), '', *_HEADER, *rows))


def _heading(addresses: tuple[str, str], pair: Pair) -> str:
    title = ' against '.join(map(repository_link, addresses))
    return f'## {title} {{ #{section_anchor(pair)} }}'


def _row(implementation: str, suite: str, report: Report, change: str) -> str:
    cells = ' | '.join((
        report.date,
        commit_link(implementation, report.path.parts[2]),
        commit_link(suite, report.path.stem),
        commit_link(OWN_REPOSITORY, report.runner),
        f'{report.passed} of {report.total}',
        change,
        f'[Report]({report.path})',
    ))
    return f'| {cells} |'
