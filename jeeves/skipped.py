"""Find the tests of a suite that an implementation did not run."""

from collections import Counter
from pathlib import Path

from jeeves.assertions import assertion
from jeeves.shown import RESULTS_KEY
from jeeves.suite_tests import suite_tests


def add_skipped(report: dict, specification: Path) -> None:
    """Add an untested result for each test of the suite that the report leaves out."""
    assertions = report[RESULTS_KEY]
    # Two tests of a suite can have the same address.
    skipped = Counter(address for address, _ in suite_tests(specification))
    skipped.subtract(reported["earl:test"] for reported in assertions)
    # Tests with a result have the number zero.
    assertions.extend(assertion(test, "untested") for test in skipped.elements())
