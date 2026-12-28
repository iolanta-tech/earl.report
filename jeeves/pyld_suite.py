"""Run the test suite of a specification on PyLD in a container."""

import json
from pathlib import Path

import typer

from jeeves.container import Container, run
from jeeves.project import PROJECT
from jeeves.revisions import image_source, record_run, source

# Python 3.13.18 and uv 0.14.0, for x86-64 and ARM64.
_IMAGE = "ghcr.io/astral-sh/uv@sha256:c6596cb2d83b5631eadfed47fc0e764ff04410627982464a773739d93a8a23a6"
# pytest ends with 0 when all tests pass, and with 1 when some tests fail.
_FINISHED = (0, 1)
# Only the first line and the report go to the standard output.
_SCRIPT = """
set -eu
tar --extract --no-same-owner --directory=/tmp
cd /tmp/implementation
uv sync --quiet --locked --no-default-groups --group test >&2
uv run --no-sync python -c \\
    'import platform; print(platform.python_implementation(), platform.python_version())'
exit_code=0
uv run --no-sync python -m pytest tests/test_manifests.py \\
    --tests=/tmp/specification/tests/manifest.jsonld --earl=/tmp/report.jsonld >&2 || exit_code=$?
test ! -f /tmp/report.jsonld || cat /tmp/report.jsonld
exit $exit_code
"""


def run_suite(implementation: Path, specification: Path) -> tuple[str, int]:
    """Return the EARL report of PyLD, which names the sources, and the exit code of its tests."""
    sources = _sources(implementation, specification)
    output, exit_code = run(_container(implementation, specification), _SCRIPT)
    if exit_code not in _FINISHED:
        typer.echo("The tests of PyLD did not finish.", err=True)
        raise typer.Exit(exit_code)
    # The first line is the version of Python.
    lines = output.partition("\n")
    sources[0]["schema:runtimePlatform"] = lines[0]
    report = _parse_report(lines[-1], exit_code)
    record_run(report, sources)
    return _dump(report), exit_code


def _dump(report: dict) -> str:
    try:
        return json.dumps(report, indent=2)
    except RecursionError:
        typer.echo("PyLD produced a report with too many levels.", err=True)
        raise typer.Exit(1) from None


def _container(implementation: Path, specification: Path) -> Container:
    return Container(
        _IMAGE,
        {"implementation": implementation, "specification": specification},
        {"HOME": "/tmp", "UV_PYTHON": "/usr/local/bin/python"},
    )


def _parse_report(text: str, exit_code: int) -> dict:
    """Return a report with results, or stop with the exit code of the tests."""
    if not text.strip():
        typer.echo("PyLD did not produce an EARL report.", err=True)
        raise typer.Exit(exit_code or 1)
    try:
        report = json.loads(text)
    except (json.JSONDecodeError, RecursionError):
        typer.echo("PyLD produced a report that is not JSON.", err=True)
        raise typer.Exit(exit_code or 1) from None
    if not _has_results(report):
        typer.echo("PyLD produced an EARL report without results.", err=True)
        raise typer.Exit(exit_code or 1)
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


def _sources(implementation: Path, specification: Path) -> list[dict]:
    return [
        source("Implementation", implementation),
        source("Test suite", specification),
        source("Runner", PROJECT, "jeeves", "pyproject.toml"),
        image_source(_IMAGE),
    ]
