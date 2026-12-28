"""Add what a failed test returned to the EARL report of PyLD.

Pytest loads this plugin in the container. The test harness adds an assertion without the reason of a failure.
"""

import json
from collections.abc import Iterator
from typing import Any

import pytest

_LIMIT = 20000


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(
    item: pytest.Item,  # noqa: WPS110 (the name that pytest gives)
    call: pytest.CallInfo,
) -> Iterator[None]:
    """Before the harness adds the assertion of a failed test, prepare its report to add the reason too."""
    report = getattr(item.config, "_earl_report", None)
    if report is not None and call.when == "call":
        report.__dict__.pop("add_assertion", None)
        if call.excinfo is not None:
            report.add_assertion = _Addition(report, _reason(call.excinfo))
    yield


class _Addition:
    """Add an assertion to a report, with the reason of its failure."""

    def __init__(self, report: Any, reason: dict[str, str]) -> None:
        self._add = report.add_assertion
        self._assertions = report.report["subjectOf"]
        self._reason = reason

    def __call__(self, test: object, success: bool) -> None:
        self._add(test, success)
        self._assertions[-1]["earl:result"].update(self._reason)


def _reason(failure: pytest.ExceptionInfo) -> dict[str, str]:
    # An assertion that fails deeper than `runTest` is an error of the implementation.
    last = failure.traceback[-1]
    if last.name == "runTest" and failure.errisinstance(AssertionError):
        return {"prov:value": _shorten(_to_text(last.frame.f_locals.get("result")))}
    return {"earl:info": _shorten(failure.exconly())}


def _to_text(returned: object) -> str:
    if isinstance(returned, str):
        return returned
    return json.dumps(returned, indent=2, default=str)


def _shorten(text: str) -> str:
    if len(text) <= _LIMIT:
        return text
    start = text[:_LIMIT]
    return f"{start}\n…"
