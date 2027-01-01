"""Write the EARL reports of an implementation."""

from pathlib import Path

import typer

from jeeves.checkout import commit_of, git
from jeeves.project import PROJECT, SPECIFICATIONS, report_page
from jeeves.registry import tested_specifications
from jeeves.runner import Runner
from jeeves.suite import run_suite

MANIFEST = Path("tests", "manifest.jsonld")


def write_reports(
    runner: Runner,
    specification: Path | None,
    implementation: Path,
    output: Path,
    *,
    skip_stored: bool,
) -> None:
    """Test an implementation against its specifications, or against one checkout, and write each report.

    A failed test is a result, so only a missing report is an error.
    """
    implementation = implementation.resolve()
    require_file(implementation / runner.test_runner, f"{runner.label} test runner", "--implementation")
    specifications = [specification.resolve()] if specification else _registered_specifications(runner)
    for checkout in specifications:
        require_file(checkout / MANIFEST, "Manifest", "--specification")

    if skip_stored:
        specifications = [tested for tested in specifications if not _is_stored(runner, implementation, tested)]
    output.mkdir(parents=True, exist_ok=True)
    are_written = [_write_report(runner, implementation, tested, output) for tested in specifications]
    if not all(are_written):
        raise typer.Exit(1)


def _registered_specifications(runner: Runner) -> list[Path]:
    return [SPECIFICATIONS / name for name in tested_specifications(runner.checkout.name)]


def _is_stored(runner: Runner, implementation: Path, specification: Path) -> bool:
    """Tell if the commits of two checkouts without changes have a stored report."""
    checkouts = (implementation, specification)
    if any(git(checkout, "status", "--porcelain") for checkout in checkouts):
        return False
    page = report_page(runner.checkout.name, specification.name, *map(commit_of, checkouts))
    if page.exists():
        typer.echo(f"These commits already have a report: {page.relative_to(PROJECT)}")
    return page.exists()


def _write_report(runner: Runner, implementation: Path, specification: Path, output: Path) -> bool:
    """Write the report of a specification and tell if there is one."""
    target = output / f"{specification.name}.jsonld"
    # The report of an earlier run must not look like the report of this one.
    target.unlink(missing_ok=True)
    try:
        text = run_suite(runner, implementation, specification)
    except typer.Exit:
        # The other specifications can still get their reports.
        typer.echo(f"{specification.name}: no report.", err=True)
        return False
    target.write_text(text)
    typer.echo(target)
    return True


def find_suite(specification: str, checkout: Path | None) -> Path:
    """Return the checkout of a test suite: the given one, or else the submodule."""
    suite = checkout.resolve() if checkout else SPECIFICATIONS / specification
    if suite.name != specification:  # The runners find out from this name which specification they test.
        raise typer.BadParameter(f"The folder must have the name {specification}: {suite}", param_hint="--checkout")
    # In an empty folder of a submodule, Git would read the commits of this project.
    require_file(suite / MANIFEST, "Manifest", "--checkout" if checkout else "--specification")
    return suite


def require_file(path: Path, description: str, option: str) -> None:
    """Refuse the value of an option if it leads to no file."""
    if not path.is_file():
        raise typer.BadParameter(f"{description} not found: {path}", param_hint=option)
