"""Store the EARL reports of test runs in the repository."""

import json
from pathlib import Path
from typing import Annotated

import typer

from jeeves.checkout import commit_of, git, repository_of
from jeeves.evidence import check_report
from jeeves.page import Source, render_page, render_title
from jeeves.project import PROJECT, RUN_REPORTS, report_page
from jeeves.registry import read_labels, read_repositories, tested_specifications


def record(
    implementation: Annotated[str, typer.Option()],
    specification: Path | None = None,
    reports: Path = RUN_REPORTS,
) -> None:
    """Write the page of each report, or of one specification, unless the commits pinned here have one."""
    names = [specification.resolve().name] if specification else tested_specifications(implementation)
    failed = False
    for name in names:
        try:
            _store(reports / f"{name}.jsonld", name, implementation)
        except (typer.BadParameter, RecursionError) as error:
            # The other reports can still be good.
            typer.echo(f"{name}: {error}", err=True)
            failed = True
    if failed:
        raise typer.Exit(1)


def _store(source: Path, specification: str, implementation: str) -> None:
    suite = _pinned_source("Test suite", f"specifications/{specification}")
    tested = _pinned_source("Implementation", f"implementations/{implementation}")
    target = report_page(implementation, specification, tested.commit, suite.commit)
    if target.exists() and not source.exists():
        # The run skipped these commits.
        _write("", target)
        return
    report = _read(source)
    page = render_page(report, render_title(tested, suite, read_labels()))
    check_report(report, page, [tested, suite, _runner()])
    _write(page, target)


def _runner() -> Source:
    return Source("Runner", repository_of(PROJECT) or "", commit_of(PROJECT))


def _write(page: str, target: Path) -> None:
    if target.exists():
        typer.echo(f"These commits already have a report: {target.relative_to(PROJECT)}")
        return
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(page)
    typer.echo(target.relative_to(PROJECT))


def _read(source: Path) -> dict:
    try:
        report = json.loads(source.read_text())
    except (OSError, ValueError) as error:
        raise typer.BadParameter(f"The report is not readable: {error}") from None
    if not isinstance(report, dict):
        raise typer.BadParameter("The report is not a JSON object.")
    return report


def _pinned_source(role: str, submodule: str) -> Source:
    """Return the commit of a submodule in the current commit, which needs no checkout of the submodule."""
    group, _, name = submodule.partition("/")
    addresses = getattr(read_repositories(), group)
    if name not in addresses:
        raise typer.BadParameter(f"{submodule} is not a submodule.")
    commit = git(PROJECT, "rev-parse", "--verify", f"HEAD:{submodule}")
    return Source(role, addresses[name], commit)
