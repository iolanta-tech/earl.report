"""Compare the outcomes of two runs of a test suite."""

from collections import defaultdict
from collections.abc import Iterable

NO_TEST = "no test"
SKIPPED = "untested"

type Outcomes = dict[str, str]


def outcomes_by_test(pairs: Iterable[tuple[str, str]]) -> Outcomes:
    """Return the outcomes by test address; two tests of a suite can have the same address."""
    outcomes = defaultdict(list)
    for test, outcome in pairs:
        outcomes[test].append(outcome)
    return {address: ", ".join(sorted(outcomes[address])) for address in outcomes}


def changed_outcomes(before: Outcomes, after: Outcomes) -> list[tuple[str, str, str]]:
    """Return the address and both outcomes of each test with another outcome, also if only one run has the test."""
    changes = []
    for test in sorted(before.keys() | after.keys()):
        old, new = (outcomes.get(test, NO_TEST) for outcomes in (before, after))
        if old != new:
            changes.append((test, old, new))
    return changes
