"""Run two versions of a test suite on several implementations."""

import json
from functools import partial
from pathlib import Path

import typer

from jeeves.address import commit_link
from jeeves.comparison import Comparison
from jeeves.outcomes import Outcomes, outcomes_by_test
from jeeves.parallel import run_parallel
from jeeves.runner import Runner
from jeeves.shown import EARL, INCLUDED, shown_results
from jeeves.suite import run_suite


def run_versions(runners: list[Runner], versions: list[Path]) -> dict[str, Comparison]:
    """Compare the results of the implementations, and leave out the ones without a report.

    The implementations run at the same time. Each one has a process, because only the main thread of a process can
    handle the signal that removes its container.
    """
    comparisons = run_parallel(partial(_run_both, versions), runners)
    labels = [runner.label for runner in runners]
    return {label: comparison for label, comparison in zip(labels, comparisons, strict=True) if comparison}


def _run_both(versions: list[Path], runner: Runner) -> Comparison | None:
    # One after the other, because both together would need twice the memory.
    first, second = versions
    try:
        reports = [_run(runner, "first", first), _run(runner, "second", second)]
    except typer.Exit:
        return None
    title = f"{runner.label} {_commit(reports[0])}"
    return Comparison(title, *map(_outcomes, reports))


def _run(runner: Runner, name: str, version: Path) -> dict:
    try:
        return json.loads(run_suite(runner, runner.checkout, version))
    except typer.Exit:
        typer.echo(f"{runner.label}: no report with the {name} version of the test suite.", err=True)
        raise


def _commit(report: dict) -> str:
    run = report[INCLUDED][0]
    version = run["prov:used"][0]["schema:version"]
    link = commit_link(report["@id"], version.removesuffix("-dirty"))
    return f"{link} with uncommitted changes" if version.endswith("-dirty") else link


def run_outcomes(runner: Runner, implementation: Path, suite: Path) -> Outcomes:
    """Run a test suite on a checkout of an implementation, and return the outcomes."""
    return _outcomes(json.loads(run_suite(runner, implementation, suite)))


def _outcomes(report: dict) -> Outcomes:
    tests, outcomes, _ = zip(*shown_results(report), strict=True)
    names = [outcome.removeprefix(EARL) for outcome in outcomes]
    return outcomes_by_test(zip(tests, names, strict=True))
