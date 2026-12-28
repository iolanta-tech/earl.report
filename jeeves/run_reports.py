"""Write the EARL reports of an implementation."""

from pathlib import Path

import typer

from jeeves.project import SPECIFICATIONS
from jeeves.registry import tested_specifications
from jeeves.suite import Runner, run_suite

_MANIFEST = Path("tests", "manifest.jsonld")


def write_reports(runner: Runner, specification: Path | None, implementation: Path, output: Path) -> None:
    """Test an implementation against its specifications, or against one checkout, and write each report."""
    implementation = implementation.resolve()
    _require_file(implementation / runner.test_runner, f"{runner.label} test runner", "--implementation")
    specifications = [specification.resolve()] if specification else _registered_specifications(runner)
    for checkout in specifications:
        _require_file(checkout / _MANIFEST, "Manifest", "--specification")

    output.mkdir(parents=True, exist_ok=True)
    exit_codes = [_write_report(runner, implementation, tested, output) for tested in specifications]
    if any(exit_codes):
        raise typer.Exit(1)


def _registered_specifications(runner: Runner) -> list[Path]:
    return [SPECIFICATIONS / name for name in tested_specifications(runner.checkout.name)]


def _write_report(runner: Runner, implementation: Path, specification: Path, output: Path) -> int:
    """Write the report of a specification and return the exit code of its tests."""
    target = output / f"{specification.name}.jsonld"
    # The report of an earlier run must not look like the report of this one.
    target.unlink(missing_ok=True)
    try:
        text, exit_code = run_suite(runner, implementation, specification)
    except typer.Exit as failure:
        # The other specifications can still get their reports.
        typer.echo(f"{specification.name}: no report.", err=True)
        return failure.exit_code
    target.write_text(text)
    typer.echo(target)
    return exit_code


def _require_file(path: Path, description: str, option: str) -> None:
    if not path.is_file():
        raise typer.BadParameter(f"{description} not found: {path}", param_hint=option)
