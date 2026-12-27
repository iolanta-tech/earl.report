"""Run PyLD against a JSON-LD API specification checkout."""

import json
import os
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

import sh
import typer

from jeeves.project import JSON_LD_API, PROJECT, PYLD
from jeeves.revisions import record_run, source

_MANIFEST = Path("tests", "manifest.jsonld")
_EXIT_CODE_COUNT = 256


def pyld(specification: Path = JSON_LD_API, implementation: Path = PYLD) -> None:
    """Run PyLD against the specification and print its EARL report."""
    specification = specification.resolve()
    implementation = implementation.resolve()
    _require_file(specification / _MANIFEST, "Manifest", "--specification")
    _require_file(implementation / "tests" / "test_manifests.py", "PyLD test runner", "--implementation")
    sources = [
        source("Implementation", implementation),
        source("Test suite", specification),
        source("Runner", PROJECT, "jeeves", "pyproject.toml"),
    ]

    report, exit_code = _run_suite(implementation, specification / _MANIFEST)
    sources[0]["schema:runtimePlatform"] = _python_version(implementation)
    record_run(report, sources)
    typer.echo(json.dumps(report, ensure_ascii=False, indent=2))
    if exit_code:
        raise typer.Exit(exit_code)


def _require_file(path: Path, description: str, option: str) -> None:
    if not path.is_file():
        raise typer.BadParameter(f"{description} not found: {path}", param_hint=option)


def _run_suite(implementation: Path, manifest: Path) -> tuple[dict, int]:
    """Return the EARL report of PyLD and the exit code of its tests."""
    with TemporaryDirectory(prefix="earl-report-pyld-") as directory:
        report_file = Path(directory) / "report.jsonld"
        exit_code = _run_pytest(implementation, manifest, report_file)
        if not report_file.is_file():
            typer.echo("PyLD did not produce an EARL report.", err=True)
            raise typer.Exit(exit_code or 1)
        report = json.loads(report_file.read_text(encoding="utf-8"))
    if not report.get("subjectOf"):
        typer.echo("PyLD produced an empty EARL report.", err=True)
        raise typer.Exit(exit_code or 1)
    return report, exit_code


def _run_pytest(implementation: Path, manifest: Path, report_file: Path) -> int:
    command = _python(implementation)(
        "-m", "pytest", "tests/test_manifests.py",
        f"--tests={manifest}", f"--earl={report_file}",
        _return_cmd=True,
        _out=sys.stderr,
        _err=sys.stderr,
        _ok_code=tuple(range(_EXIT_CODE_COUNT)),
    )
    return command.exit_code


def _python_version(implementation: Path) -> str:
    """Return the name and version of the Python that runs the tests."""
    script = "import platform; print(platform.python_implementation(), platform.python_version())"
    return str(_python(implementation)("-c", script, _tty_out=False)).strip()


def _python(implementation: Path) -> sh.Command:
    """Return the Python command in the test environment of PyLD."""
    environment = os.environ.copy()
    environment.pop("VIRTUAL_ENV", None)
    return sh.uv.bake(
        "run", "--locked", "--no-default-groups", "--group", "test", "python",
        _cwd=str(implementation),
        _env=environment,
    )
