"""Render the history of test runs as Markdown."""

from functools import partial
from itertools import product
from typing import NamedTuple

from docs_macros.changes import render_changes
from docs_macros.history import Histories, Pair, Report
from docs_macros.repositories import OWN_REPOSITORY, page_link
from docs_macros.results import result_link
from docs_macros.skipped import skipped_change
from jeeves.address import commit_link
from jeeves.registry import Repositories

_HEADER = (
    (
        '| Date :material-arrow-down:{ title="The newest run is first" } '
        '| <span title="A skipped test is in the suite but did not run. Its number can show the difference '
        'from the run before. The numbers leave out the tests of JSON-LD 1.0, which the page of the report shows.">Results</span> '
        '| Implementation commit | Test suite commit '
        '| <span title="The code of this site that ran the tests">Test runner</span> '
        '| <span title="Tests with another result than in the run before, also those of JSON-LD 1.0">Changed results</span> |'
    ),
    '|---|---|---|---|---|---|',
)


class History(NamedTuple):
    """The runs of each implementation against each specification."""

    histories: Histories
    repositories: Repositories
    # The names of the implementations and specifications by their addresses.
    labels: dict[str, str]

    def render(self, implementation: str, specification: str) -> str:
        """Return a table of runs, the newest first, for each pair; an empty name selects all."""
        implementations = [implementation] if implementation else list(self.repositories.implementations)
        specifications = [specification] if specification else list(self.repositories.specifications)
        pairs = [pair for pair in product(implementations, specifications) if pair in self.histories]
        if implementation and specification:
            return '\n\n'.join(map(self._table, pairs)) or 'No report yet.'
        # The title of the page names one side of the pair, and the heading names the other one.
        other_side = 1 if implementation else 0
        sections = [self._section(pair, pair[other_side]) for pair in pairs]
        return '\n\n'.join(sections) or 'No report yet.'

    def _section(self, pair: Pair, name: str) -> str:
        address = (self.repositories.implementations | self.repositories.specifications)[name]
        link = page_link('/'.join(pair), self.labels[address])
        return f'## {link}\n\n{self._table(pair)}'

    def _table(self, pair: Pair) -> str:
        reports = self.histories[pair]
        row = partial(
            _row,
            self.repositories.implementations[pair[0]],
            self.repositories.specifications[pair[1]],
        )
        skipped = list(map(skipped_change, (None, *reports), reports))
        rows = map(row, reports, skipped, render_changes(reports))
        return '\n'.join((*_HEADER, *reversed(list(rows))))


def _row(implementation: str, suite: str, report: Report, skipped: str, change: str) -> str:
    cells = ' | '.join((
        report.date,
        result_link(report, skipped),
        commit_link(implementation, report.path.parts[2]),
        commit_link(suite, report.path.stem),
        commit_link(OWN_REPOSITORY, report.runner),
        change,
    ))
    return f'| {cells} |'
