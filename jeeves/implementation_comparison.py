"""Describe the comparison of two versions of an implementation."""

from typing import NamedTuple

from jeeves.comparison import Comparison
from jeeves.registry import tested_specifications


class ImplementationComparison(NamedTuple):
    """The outcomes with two commits of an implementation, by the names of the specifications."""

    # The name of the checkout.
    implementation: str
    commits: list[str]
    # A specification without a report is not here.
    comparisons: dict[str, Comparison]

    def missing(self) -> list[str]:
        """Return the specifications without results."""
        return [name for name in tested_specifications(self.implementation) if name not in self.comparisons]
