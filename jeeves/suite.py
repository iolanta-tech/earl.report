"""Run the test suite of a specification on an implementation in a container."""

import json
from pathlib import Path

import typer

from jeeves.assertions import write_report
from jeeves.container import run
from jeeves.manifest import describe_tests
from jeeves.registry import read_repositories
from jeeves.revisions import record_run, run_sources
from jeeves.run_results import RunResults, read_results
from jeeves.runner import Runner, container, full_script
from jeeves.skipped import add_skipped
from jeeves.titles import add_titles


def run_suite(runner: Runner, implementation: Path, specification: Path) -> str:
    """Return the EARL report of an implementation, which names the sources."""
    sources = run_sources(runner.image, implementation, specification)
    run_results = _run(runner, implementation, specification)
    sources[0]["schema:runtimePlatform"] = run_results.platform
    address = read_repositories().implementations[runner.checkout.name]
    report = write_report(address, runner.label, run_results.outcomes)
    add_skipped(report, specification)
    record_run(report, sources)
    describe_tests(report, specification, sources[1])
    add_titles(report, specification)
    return json.dumps(report, indent=2)


def _run(runner: Runner, implementation: Path, specification: Path) -> RunResults:
    written, exit_code = run(container(runner, implementation, specification), full_script(runner))
    if exit_code:
        typer.echo(f"The tests of {runner.label} did not finish.", err=True)
        raise typer.Exit(exit_code)
    return read_results(runner.label, written)
