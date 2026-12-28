"""Run the test suite of a specification on an implementation in a container."""

import json
from pathlib import Path
from typing import NamedTuple

import typer

from jeeves.checkout import git
from jeeves.container import Container, run
from jeeves.manifest import describe_tests
from jeeves.project import PROJECT
from jeeves.revisions import image_source, record_run, source
from jeeves.skipped import add_skipped
from jeeves.titles import add_titles

# A script ends with 0 when all tests pass, and with 1 when some tests fail.
_FINISHED = (0, 1)


class Runner(NamedTuple):
    """How to test an implementation in a container.

    The script gets the variables `SPECIFICATION`, the name of the test suite, and `COMMIT_DATE`, the date of the
    implementation. Only the version of the language and then the report go to its standard output.
    """

    label: str
    checkout: Path
    # A file of the implementation that the script needs.
    test_runner: Path
    image: str
    script: str
    variables: dict[str, str]
    # This file adds the result of a failed test to the report. The script gets its text as `CAPTURE`.
    capture: Path


def run_suite(runner: Runner, implementation: Path, specification: Path) -> str:
    """Return the EARL report of an implementation, which names the sources."""
    sources = _sources(runner, implementation, specification)
    output, exit_code = run(_container(runner, implementation, specification), runner.script)
    if exit_code not in _FINISHED:
        typer.echo(f"The tests of {runner.label} did not finish.", err=True)
        raise typer.Exit(exit_code)
    # The first line is the version of the language.
    lines = output.partition("\n")
    sources[0]["schema:runtimePlatform"] = lines[0]
    report = _parse_report(runner.label, lines[-1])
    add_skipped(report, specification)
    record_run(report, sources)
    describe_tests(report, specification, sources[1])
    add_titles(report, specification)
    return _dump(runner.label, report)


def _dump(label: str, report: dict) -> str:
    try:
        return json.dumps(report, indent=2)
    except RecursionError:
        typer.echo(f"{label} produced a report with too many levels.", err=True)
        raise typer.Exit(1) from None


def _container(runner: Runner, implementation: Path, specification: Path) -> Container:
    variables = {
        "HOME": "/tmp",
        "SPECIFICATION": specification.name,
        "COMMIT_DATE": git(implementation, "log", "-1", "--format=%cI"),
        "CAPTURE": runner.capture.read_text(),
    }
    return Container(
        runner.image,
        {"implementation": implementation, "specification": specification},
        variables | runner.variables,
    )


def _parse_report(label: str, text: str) -> dict:
    """Return a report with results, or stop."""
    if not text.strip():
        typer.echo(f"{label} did not produce an EARL report.", err=True)
        raise typer.Exit(1)
    try:
        report = json.loads(text)
    except (json.JSONDecodeError, RecursionError):
        typer.echo(f"{label} produced a report that is not JSON.", err=True)
        raise typer.Exit(1) from None
    if not _has_results(report):
        typer.echo(f"{label} produced an EARL report without results.", err=True)
        raise typer.Exit(1)
    return report


def _has_results(report: object) -> bool:
    if not isinstance(report, dict):
        return False
    context, assertions = report.get("@context"), report.get("subjectOf")
    if not isinstance(context, dict):
        return False
    if not assertions or not isinstance(assertions, list):
        return False
    return all(isinstance(assertion, dict) for assertion in assertions)


def _sources(runner: Runner, implementation: Path, specification: Path) -> list[dict]:
    return [
        source("Implementation", implementation),
        source("Test suite", specification),
        source("Runner", PROJECT, "jeeves", "pyproject.toml"),
        image_source(runner.image),
    ]
