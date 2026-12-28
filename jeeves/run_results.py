"""Read what a container writes: the version of the language, and then the results of the tests as JSON.

The results are a list. Each one has the address of a `test` and its `outcome`. A failed test also has a text:
the `output` of the implementation, or the `error` that stopped it.
"""

import json
from typing import NamedTuple, NoReturn

import typer

from jeeves.platforms import is_platform

# These outcomes have the same names in EARL.
_OUTCOMES = ("passed", "failed")
_REASONS = frozenset(("output", "error"))
_REQUIRED = frozenset(("test", "outcome"))
_SHOWN_LENGTH = 200
_MOST_RESULTS = 100_000


class RunResults(NamedTuple):
    """The version of the language that ran the implementation, and the results of the tests."""

    platform: str
    outcomes: list[dict[str, str]]


def read_results(label: str, written: str) -> RunResults:
    """Return the results that a container wrote, or stop."""
    platform, _, text = written.partition("\n")
    if not is_platform(platform):
        _stop(f"{label} did not start with the version of its language.")
    try:
        outcomes = json.loads(text)
    except (ValueError, RecursionError):
        _stop(f"{label} produced results that are not JSON.")
    if not outcomes or not isinstance(outcomes, list):
        _stop(f"{label} produced no results.")
    if len(outcomes) > _MOST_RESULTS:
        _stop(f"{label} produced too many results: {len(outcomes)}")
    for test_result in outcomes:
        if not _is_result(test_result):
            shown = str(test_result)[:_SHOWN_LENGTH]
            _stop(f"{label} produced an unexpected result: {shown}")
    return RunResults(platform, outcomes)


def _is_result(test_result: object) -> bool:
    if not isinstance(test_result, dict) or test_result.get("outcome") not in _OUTCOMES:
        return False
    reasons = test_result.keys() - _REQUIRED
    if "test" not in test_result or not reasons <= _REASONS:
        return False
    if len(reasons) != (test_result["outcome"] == "failed"):
        return False
    return all(isinstance(text, str) for text in test_result.values())


def _stop(message: str) -> NoReturn:
    typer.echo(message, err=True)
    raise typer.Exit(1)
