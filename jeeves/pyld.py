"""Run PyLD against the test suites of its specifications."""

from pathlib import Path

import typer

from jeeves.project import PYLD, RUN_REPORTS, SPECIFICATIONS
from jeeves.pyld_suite import run_suite
from jeeves.registry import tested_specifications

_MANIFEST = Path("tests", "manifest.jsonld")


def pyld(
    specification: Path | None = None,
    implementation: Path = PYLD,
    output: Path = RUN_REPORTS,
) -> None:
    """Run PyLD against its specifications, or against one checkout, and write an EARL report for each."""
    implementation = implementation.resolve()
    _require_file(implementation / "tests" / "test_manifests.py", "PyLD test runner", "--implementation")
    specifications = [specification.resolve()] if specification else _registered_specifications()
    for checkout in specifications:
        _require_file(checkout / _MANIFEST, "Manifest", "--specification")

    output.mkdir(parents=True, exist_ok=True)
    exit_codes = [_write_report(implementation, tested, output) for tested in specifications]
    if any(exit_codes):
        raise typer.Exit(1)


def _registered_specifications() -> list[Path]:
    return [SPECIFICATIONS / name for name in tested_specifications(PYLD.name)]


def _write_report(implementation: Path, specification: Path, output: Path) -> int:
    """Write the report of a specification and return the exit code of its tests."""
    target = output / f"{specification.name}.jsonld"
    # The report of an earlier run must not look like the report of this one.
    target.unlink(missing_ok=True)
    try:
        text, exit_code = run_suite(implementation, specification)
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
