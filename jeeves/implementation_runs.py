"""Run two versions of an implementation on its test suites."""

from functools import partial
from pathlib import Path

import typer

from jeeves.comparison import Comparison
from jeeves.implementation_comparison import ImplementationComparison
from jeeves.parallel import run_parallel
from jeeves.project import SPECIFICATIONS
from jeeves.registry import tested_specifications
from jeeves.runner import Runner
from jeeves.runners import select_runners
from jeeves.suite_runs import run_outcomes
from jeeves.versions import checked_out, find_commits


def compare_versions(implementation: str, checkout: Path | None, versions: tuple[str, str]) -> ImplementationComparison:
    """Compare the results of two commits, and leave out the specifications without a report."""
    specification = tested_specifications(implementation)[0]
    runner = select_runners(specification, implementation)[0]
    repository = (checkout or runner.checkout).resolve()
    commits = find_commits(repository, *versions)
    return ImplementationComparison(implementation, commits, _run_all(runner, repository, commits))


def _run_all(runner: Runner, repository: Path, commits: list[str]) -> dict[str, Comparison]:
    """Test the specifications at the same time.

    Each one has a process, because only the main thread of a process can handle the signal that removes its container.
    """
    names = tested_specifications(runner.checkout.name)
    with checked_out(repository, commits, runner.test_runner) as versions:
        answers = run_parallel(partial(_run_both, runner, versions), names)
    return {name: comparison for name, comparison in zip(names, answers, strict=True) if comparison}


def _run_both(runner: Runner, versions: list[Path], specification: str) -> Comparison | None:
    suite = SPECIFICATIONS / specification
    try:
        # One after the other, because both together would need twice the memory.
        outcomes = [run_outcomes(runner, version, suite) for version in versions]
    except typer.Exit:
        typer.echo(f"{specification}: no comparison.", err=True)
        return None
    return Comparison("Result", *outcomes)
