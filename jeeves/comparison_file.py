"""Keep the comparison of two versions of an implementation in a file.

The run that writes the file is not trusted: a pull request can change its workflow. So the reader accepts only
the tests of the suites, known outcomes and commit identifiers.
"""

import json
import re
from collections import Counter
from pathlib import Path

from jeeves.comparison import Comparison
from jeeves.implementation_comparison import ImplementationComparison
from jeeves.limits import fail
from jeeves.outcomes import SKIPPED, Outcomes
from jeeves.project import SPECIFICATIONS
from jeeves.registry import tested_specifications
from jeeves.suite_tests import suite_tests

_COMMIT = re.compile("[0-9a-f]{40}")
_OUTCOMES = frozenset(("passed", "failed", SKIPPED))
_MOST_BYTES = 10_000_000
_UNEXPECTED_FORM = (AttributeError, KeyError, RecursionError, TypeError, ValueError)


def write_comparison(comparison: ImplementationComparison, path: Path) -> None:
    """Write the commits and all outcomes as JSON."""
    outcomes = {}
    for name, versions in comparison.comparisons.items():
        outcomes[name] = [versions.before, versions.after]
    path.write_text(json.dumps({"commits": comparison.commits, "outcomes": outcomes}))


def read_comparison(implementation: str, path: Path) -> ImplementationComparison:
    """Read an untrusted file, or stop."""
    if path.stat().st_size > _MOST_BYTES:
        fail("The comparison is too large.")
    try:
        return _checked(implementation, json.loads(path.read_bytes()))
    except _UNEXPECTED_FORM as error:
        fail(f"The comparison has an unexpected form: {error!r}")


def _checked(implementation: str, written: dict) -> ImplementationComparison:
    commits = list(written["commits"])
    if [bool(_COMMIT.fullmatch(commit)) for commit in commits] != [True, True]:
        raise ValueError("The commits are not two full identifiers.")
    outcomes = written["outcomes"]
    names = [name for name in tested_specifications(implementation) if name in outcomes]
    comparisons = {name: _comparison(name, *outcomes[name]) for name in names}
    return ImplementationComparison(implementation, commits, comparisons)


def _comparison(specification: str, before: Outcomes, after: Outcomes) -> Comparison:
    return Comparison("Result", _outcomes(specification, before), _outcomes(specification, after))


def _outcomes(specification: str, written: Outcomes) -> Outcomes:
    tests = Counter(address for address, _ in suite_tests(SPECIFICATIONS / specification))
    if written.keys() != tests.keys():
        raise ValueError(f"The tests are not those of {specification}.")
    for test, number in tests.items():
        # Two tests with the same address have both outcomes.
        outcomes = written[test].split(", ")
        if len(outcomes) != number or not _OUTCOMES.issuperset(outcomes):
            raise ValueError("An outcome is unknown.")
    return written
