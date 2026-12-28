"""Run PyLD against a JSON-LD API specification checkout."""

import json
from pathlib import Path

import typer

from jeeves.container import Container, run
from jeeves.project import JSON_LD_API, PROJECT, PYLD
from jeeves.revisions import image_source, record_run, source

_MANIFEST = Path("tests", "manifest.jsonld")
# Python 3.13.18 and uv 0.14.0, for x86-64 and ARM64.
_IMAGE = "ghcr.io/astral-sh/uv@sha256:c6596cb2d83b5631eadfed47fc0e764ff04410627982464a773739d93a8a23a6"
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


def pyld(specification: Path = JSON_LD_API, implementation: Path = PYLD) -> None:
    """Run PyLD against the specification and print its EARL report."""
    specification = specification.resolve()
    implementation = implementation.resolve()
    _require_file(specification / _MANIFEST, "Manifest", "--specification")
    _require_file(implementation / "tests" / "test_manifests.py", "PyLD test runner", "--implementation")
    sources = _sources(implementation, specification)

    report, exit_code = _run_suite(implementation, specification, sources)
    typer.echo(json.dumps(report, ensure_ascii=False, indent=2))
    if exit_code:
        raise typer.Exit(exit_code)


def _sources(implementation: Path, specification: Path) -> list[dict]:
    return [
        source("Implementation", implementation),
        source("Test suite", specification),
        source("Runner", PROJECT, "jeeves", "pyproject.toml"),
        image_source(_IMAGE),
    ]


def _require_file(path: Path, description: str, option: str) -> None:
    if not path.is_file():
        raise typer.BadParameter(f"{description} not found: {path}", param_hint=option)


def _run_suite(implementation: Path, specification: Path, sources: list[dict]) -> tuple[dict, int]:
    """Return the EARL report of PyLD, which names the sources, and the exit code of its tests."""
    output, exit_code = run(_container(implementation, specification), _SCRIPT)
    python_version, _, report_text = output.partition("\n")
    sources[0]["schema:runtimePlatform"] = python_version
    report = _parse_report(report_text, exit_code)
    record_run(report, sources)
    return report, exit_code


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
    except json.JSONDecodeError:
        typer.echo("PyLD produced a report that is not JSON.", err=True)
        raise typer.Exit(exit_code or 1) from None
    if not report.get("subjectOf"):
        typer.echo("PyLD produced an empty EARL report.", err=True)
        raise typer.Exit(exit_code or 1)
    return report
