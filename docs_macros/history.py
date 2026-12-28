"""Collect the results of the stored EARL reports."""

from collections import Counter, defaultdict
from itertools import chain
from operator import attrgetter, itemgetter
from pathlib import PurePosixPath
from typing import NamedTuple

_GRAPH_PREFIX = 'sparqld:'
_NO_TEST = 'no test'
SKIPPED = 'untested'
# Reports of these versions of the runner leave out the tests that did not run.
_OLD_RUNNERS = ('bb3e652', 'e6488f5')
_NOT_RUN = frozenset((_NO_TEST, SKIPPED))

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
    tests = sorted(before.outcomes.keys() | after.outcomes.keys())
    pairs = [
        (test, before.outcomes.get(test, _NO_TEST), after.outcomes.get(test, _NO_TEST))
        for test in tests
    ]
    return [pair for pair in pairs if _is_changed(*pair[1:])]


def _is_changed(before: str, after: str) -> bool:
    return before != after and not _NOT_RUN.issuperset((before, after))


def _report(rows: Rows) -> Report:
    outcomes = _outcomes(rows)
    numbers = Counter(chain.from_iterable(outcomes.values()))
    # A run starts with its first test.
    first = min(rows, key=itemgetter('date'))
    return Report(
        path=PurePosixPath(first['report'].removeprefix(_GRAPH_PREFIX)),
        runner=first['runner'],
        time=first['date'],
        outcomes={test: _joined(names) for test, names in outcomes.items()},
        passed=numbers['passed'],
        failed=numbers['failed'],
        total=len(rows) - numbers[SKIPPED],
        skipped=None if first['runner'].startswith(_OLD_RUNNERS) else numbers[SKIPPED],
    )


def _outcomes(rows: Rows) -> dict[str, list[str]]:
    """Return the outcomes by test address, because two tests of a suite can have the same address."""
    outcomes = defaultdict(list)
    for row in rows:
        name = row['outcome'].rpartition('#')[-1]
        outcomes[row['test']].append(name)
    return outcomes


def _joined(names: list[str]) -> str:
    return ', '.join(sorted(names))
