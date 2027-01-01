"""Locations in the project."""

from pathlib import Path

PROJECT = Path(__file__).resolve().parent.parent
SPECIFICATIONS = PROJECT / "specifications"
IMPLEMENTATIONS = PROJECT / "implementations"
DOCUMENTATION = PROJECT / "docs"
RUN_REPORTS = PROJECT / "reports"
# The files in these two folders run in the container.
CAPTURE = Path(__file__).resolve().parent / "capture"
SHELL = Path(__file__).resolve().parent / "shell"


def old_version_list(specification: str, suite_commit: str) -> Path:
    """Return the location of the list of JSON-LD 1.0 tests in a test suite commit."""
    return DOCUMENTATION / specification / f"{suite_commit}.yamlld"


def report_page(implementation: str, specification: str, commit: str, suite_commit: str) -> Path:
    """Return the location of the stored report of an implementation commit and a test suite commit."""
    return DOCUMENTATION / implementation / specification / commit / f"{suite_commit}.md"
