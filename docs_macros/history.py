"""Collect the results of the stored EARL reports."""

from collections import Counter, defaultdict
from operator import attrgetter, itemgetter
from pathlib import PurePosixPath
from typing import NamedTuple

from jeeves.outcomes import NO_TEST, SKIPPED, changed_outcomes, outcomes_by_test

_GRAPH_PREFIX = 'sparqld:'
# Reports of these versions of the runner leave out the tests that did not run.
_OLD_RUNNERS = ('bb3e652', 'e6488f5')
_NOT_RUN = frozenset((NO_TEST, SKIPPED))

type Rows = list[dict[str, str]]
type Pair = tuple[str, ...]
type Histories = dict[Pair, list[Report]]


class Report(NamedTuple):
    """One stored report; its path names the pair of commits."""

    path: PurePosixPath
    runner: str
    time: str
    outcomes: dict[str, str]
    passed: int
    failed: int
    # The tests that ran.
    total: int
    # Nothing if the report leaves them out.
    skipped: int | None

    @property
    def date(self) -> str:
        """Return the day of the run."""
        return self.time.partition('T')[0]


def read_histories(rows: Rows) -> Histories:
    """Return the reports, the oldest first, by the names of the implementation and the test suite."""
    rows_by_graph = defaultdict(list)
    for row in rows:
        rows_by_graph[row['report']].append(row)

    histories = defaultdict(list)
    for report in sorted(map(_report, rows_by_graph.values()), key=attrgetter('time')):
        histories[report.path.parts[:2]].append(report)
    return dict(sorted(histories.items()))


def changed_tests(before: Report, after: Report) -> list[tuple[str, str, str]]:
    """Return the address and both outcomes of each test with a new outcome."""
    changes = changed_outcomes(before.outcomes, after.outcomes)
    # An old report can leave out a test that did not run.
    return [change for change in changes if not _NOT_RUN.issuperset(change[1:])]


def _report(rows: Rows) -> Report:
    names = [row['outcome'].rpartition('#')[-1] for row in rows]
    numbers = Counter(names)
    # A run starts with its first test.
    first = min(rows, key=itemgetter('date'))
    return Report(
        path=PurePosixPath(first['report'].removeprefix(_GRAPH_PREFIX)),
        runner=first['runner'],
        time=first['date'],
        outcomes=outcomes_by_test(zip(map(itemgetter('test'), rows), names, strict=True)),
        passed=numbers['passed'],
        failed=numbers['failed'],
        total=len(rows) - numbers[SKIPPED],
        skipped=None if first['runner'].startswith(_OLD_RUNNERS) else numbers[SKIPPED],
    )
