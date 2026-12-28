"""Write the results of PyLD's tests; Pytest loads this plugin in the container."""

import json
import os
from collections.abc import Generator
from pathlib import Path
from typing import Any, cast

import pytest
from pluggy import Result

type _Hook = Generator[None, Result]
# The report shows less than this.
_LIMIT = 50000
_KEY = pytest.StashKey[list[dict[str, str]]]()


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(
    item: pytest.Function,  # noqa: WPS110 (the name that pytest gives)
    call: pytest.CallInfo,
) -> _Hook:
    """Keep the result of a test, and the reason if it failed."""
    finished = yield
    outcome = finished.get_result().outcome
    # A skipped test has no result.
    if call.when == "call" and outcome != "skipped":
        entry = cast(Any, item.funcargs["manifest_test"]).data
        test_result = {"test": entry.get("id", entry.get("@id")), "outcome": outcome}
        if call.excinfo is not None:
            test_result.update(_reason(call.excinfo))
        item.config.stash.setdefault(_KEY, []).append(test_result)


@pytest.hookimpl(hookwrapper=True)
def pytest_runtestloop(session: pytest.Session) -> _Hook:
    """Write the results after the last test, but not when something stops Pytest early."""
    loop = yield
    if loop.excinfo is None:
        test_results = session.config.stash.get(_KEY, [])
        Path(os.environ["RESULTS"]).write_text(json.dumps(test_results))


def _reason(failure: pytest.ExceptionInfo) -> dict[str, str]:
    # An assertion that fails deeper than `runTest` is an error of the implementation.
    last = failure.traceback[-1]
    if last.name == "runTest" and failure.errisinstance(AssertionError):
        return {"output": _to_text(last.frame.f_locals.get("result"))[:_LIMIT]}
    return {"error": failure.exconly()[:_LIMIT]}


def _to_text(returned: object) -> str:
    if isinstance(returned, str):
        return returned
    return json.dumps(returned, indent=2, default=str)
