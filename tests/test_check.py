"""Test which changes `j check` reports."""

import pytest

from jeeves.page import Source
from jeeves.reports import changed_roles, used_source
from tests.reports import SOURCES, changed_report

_TESTED = SOURCES[0]
_COMMIT = ("@included", 0, "prov:used", 0, "schema:version")


@pytest.mark.parametrize(("mark", "changed"), [("", ""), ("-dirty", "Implementation")])
def test_uncommitted(mark: str, changed: str) -> None:
    """Accept a report of uncommitted changes, and name what changed."""
    report = changed_report({_COMMIT: f"{_TESTED.commit}{mark}"})
    used = used_source(report, _TESTED)
    assert used == Source(_TESTED.role, _TESTED.repository, f"{_TESTED.commit}{mark}")
    assert changed_roles([used], [_TESTED.commit]) == changed
