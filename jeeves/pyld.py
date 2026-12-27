"""Run PyLD against a JSON-LD API specification checkout."""

import json
import os
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

import sh
import typer

from .revisions import record_run, source


_PROJECT = Path(__file__).resolve().parent.parent


def pyld(
    specification: Path = _PROJECT / "specifications" / "json-ld-api",
    implementation: Path = _PROJECT / "implementations" / "pyld",
):
    """Run PyLD against the specification and print its EARL report."""
    specification = specification.resolve()
    implementation = implementation.resolve()
    manifest = specification / "tests" / "manifest.jsonld"
    runner = implementation / "tests" / "test_manifests.py"
    if not manifest.is_file():
        raise typer.BadParameter(f"Manifest not found: {manifest}", param_hint="--specification")
    if not runner.is_file():
        raise typer.BadParameter(f"PyLD test runner not found: {runner}", param_hint="--implementation")

    sources = [
        source("Implementation", implementation),
        source("Test suite", specification),
        source("Runner", _PROJECT, "jeeves", "pyproject.toml"),
    ]

    with TemporaryDirectory(prefix="earl-report-pyld-") as directory:
        report = Path(directory) / "report.jsonld"
        environment = os.environ.copy()
        environment.pop("VIRTUAL_ENV", None)
        result = sh.uv(
            "run", "--locked", "--no-default-groups", "--group", "test",
            "python", "-m", "pytest", "tests/test_manifests.py",
            f"--tests={manifest}", f"--earl={report}",
            _cwd=str(implementation),
            _env=environment,
            _return_cmd=True,
            _out=sys.stderr,
            _err=sys.stderr,
            _ok_code=list(range(256)),
        )
        if not report.is_file():
            print("PyLD did not produce an EARL report.", file=sys.stderr)
            raise typer.Exit(result.exit_code or 1)
        with report.open(encoding="utf-8") as stream:
            data = json.load(stream)
        if not data.get("subjectOf"):
            print("PyLD produced an empty EARL report.", file=sys.stderr)
            raise typer.Exit(result.exit_code or 1)
        record_run(data, sources)
        print(json.dumps(data, ensure_ascii=False, indent=2))
        if result.exit_code:
            raise typer.Exit(result.exit_code)
