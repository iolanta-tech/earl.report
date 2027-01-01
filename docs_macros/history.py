"""Collect the results of the stored EARL reports."""

from collections import Counter, defaultdict
from operator import attrgetter, itemgetter
from pathlib import PurePosixPath
from typing import NamedTuple

from docs_macros.old_version import OldVersionTests, report_old_tests
from jeeves.outcomes import NO_TEST, SKIPPED, changed_outcomes, outcomes_by_test

_GRAPH_PREFIX = 'sparqld:'
# Reports of these versions of the runner leave out the tests that did not run.
_OLD_RUNNERS = ('bb3e652', 'e6488f5')
_NOT_RUN = frozenset((NO_TEST, SKIPPED))

type Rows = list[dict[str, str]]
type Pair = tuple[str, ...]
type Histories = dict[Pair, list[Report]]


class Report(NamedTuple):
    """One stored report; its path names the pair of commits.

    The numbers leave out the tests of JSON-LD 1.0, which `overrides/report.html` counts separately.
    """

    path: PurePosixPath
    runner: str
    time: str
    # Of all tests, also those of JSON-LD 1.0.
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


def read_histories(rows: Rows, old_version_tests: OldVersionTests) -> Histories:
    """Return the reports, the oldest first, by the names of the implementation and the test suite."""
    rows_by_graph = defaultdict(list)
    for row in rows:
        rows_by_graph[row['report']].append(row)

    histories = defaultdict(list)
    reports = [_report(report_rows, old_version_tests) for report_rows in rows_by_graph.values()]
    for report in sorted(reports, key=attrgetter('time')):
        histories[report.path.parts[:2]].append(report)
    return dict(sorted(histories.items()))


def changed_tests(before: Report, after: Report) -> list[tuple[str, str, str]]:
    """Return the address and both outcomes of each test with a new outcome."""
    changes = changed_outcomes(before.outcomes, after.outcomes)
    # An old report can leave out a test that did not run.
    return [change for change in changes if not _NOT_RUN.issuperset(change[1:])]


def _report(rows: Rows, old_version_tests: OldVersionTests) -> Report:
    # A run starts with its first test.
    first = min(rows, key=itemgetter('date'))
    path = PurePosixPath(first['report'].removeprefix(_GRAPH_PREFIX))
    not_counted = report_old_tests(path, old_version_tests)
    counted = [row for row in rows if row['test'] not in not_counted]
    numbers = Counter(map(_outcome, counted))
    return Report(
        path=path,
        runner=first['runner'],
        time=first['date'],
        outcomes=outcomes_by_test((row['test'], _outcome(row)) for row in rows),
        passed=numbers['passed'],
        failed=numbers['failed'],
        total=numbers.total() - numbers[SKIPPED],
        skipped=_skipped(first['runner'], numbers),
    )


def _skipped(runner: str, numbers: Counter[str]) -> int | None:
    return None if runner.startswith(_OLD_RUNNERS) else numbers[SKIPPED]


def _outcome(row: dict[str, str]) -> str:
    return row['outcome'].rpartition('#')[-1]
