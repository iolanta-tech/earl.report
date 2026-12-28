"""Check the reasons of failed tests in a report."""

import pytest
import typer

from jeeves.evidence import check_report
from jeeves.page import render_page
from tests.reports import SOURCES, changed_report

_KEYS = ("prov:value", "earl:info")
_LONG_TEXT = "x" * 100001


@pytest.mark.parametrize("key", _KEYS)
def test_reason(key: str) -> None:
    """Accept the reason of a failure as a text."""
    report = changed_report({("subjectOf", 0, "earl:result", key): "<b>x</b>"})
    check_report(report, render_page(report, "PyLD 1 against JSON-LD Framing 2"), SOURCES)


@pytest.mark.parametrize("key", _KEYS)
@pytest.mark.parametrize("reason", [["x"], _LONG_TEXT], ids=["list", "long"])
def test_unexpected_reason(key: str, reason: object) -> None:
    """Refuse another kind of reason, or a long one."""
    report = changed_report({("subjectOf", 0, "earl:result", key): reason})
    page = render_page(report, "PyLD 1 against JSON-LD Framing 2")
    with pytest.raises(typer.BadParameter, match="not a text"):
        check_report(report, page, SOURCES)
