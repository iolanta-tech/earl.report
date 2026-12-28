"""Locations in the project."""

from pathlib import Path

PROJECT = Path(__file__).resolve().parent.parent
SPECIFICATIONS = PROJECT / "specifications"
IMPLEMENTATIONS = PROJECT / "implementations"
DOCUMENTATION = PROJECT / "docs"
RUN_REPORTS = PROJECT / "reports"
# These files run in the container with the tests of an implementation.
CAPTURE = Path(__file__).resolve().parent / "capture"


def report_page(implementation: str, specification: str, commit: str, suite_commit: str) -> Path:
    """Return the location of the stored report of an implementation commit and a test suite commit."""
    return DOCUMENTATION / implementation / specification / commit / f"{suite_commit}.md"
