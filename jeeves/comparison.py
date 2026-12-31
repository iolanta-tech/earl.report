"""Compare the outcomes of implementations with two versions of a test suite."""

from collections.abc import Iterable
from typing import NamedTuple

from jeeves.outcomes import NO_TEST, SKIPPED, Outcomes, changed_outcomes


class Comparison(NamedTuple):
    """The outcomes of an implementation with two versions of a test suite."""

    # The name and the commit of the implementation, as Markdown.
    title: str
    before: Outcomes
    after: Outcomes

    def old(self, test: str) -> str:
        """Return the outcome of a test with the first version of the suite."""
        return _shown(self.before.get(test, NO_TEST))

    def new(self, test: str) -> str:
        """Return the outcome of a test with the second version of the suite."""
        return _shown(self.after.get(test, NO_TEST))

    def change(self, test: str) -> str:
        """Return both outcomes of a test, or only one if they are the same."""
        old, new = self.old(test), self.new(test)
        return new if old == new else f"{old} → {new}"

    def changed(self) -> set[str]:
        """Return the tests with another outcome, also if only one version has the test."""
        return {change[0] for change in changed_outcomes(self.before, self.after)}

    def regressions(self) -> set[str]:
        """Return the tests that fail now but did not fail before; two tests can have the same address."""
        failed = {test for test in self.after if "failed" in self.after[test]}
        return {test for test in failed if "failed" not in self.before.get(test, "failed")}


def union(groups: Iterable[Iterable[str]]) -> set[str]:
    """Return the tests that are in at least one group."""
    return set().union(*groups)


def _shown(outcome: str) -> str:
    # The site also calls these tests skipped.
    return outcome.replace(SKIPPED, "skipped")
