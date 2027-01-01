"""Store the EARL reports of test runs in the repository."""

from functools import partial
from pathlib import Path
from typing import Annotated

import typer

from jeeves.checkout import git
from jeeves.old_version import store_old_version_tests
from jeeves.page import Source
from jeeves.project import PROJECT, RUN_REPORTS, SPECIFICATIONS, report_page
from jeeves.registry import tested_specifications
from jeeves.reports import (
    checked_page,
    for_each,
    read_report,
    runner_source,
    submodule_address,
)


def record(
    implementation: Annotated[str, typer.Option()],
    specification: Path | None = None,
    reports: Path = RUN_REPORTS,
) -> None:
    """Write the page of each report, or of one specification, unless the commits pinned here have one."""
    names = [specification.resolve().name] if specification else tested_specifications(implementation)
    for_each(reports, names, partial(_store, implementation))


def _store(implementation: str, specification: str, source: Path) -> None:
    suite = _pinned_source("Test suite", f"specifications/{specification}")
    tested = _pinned_source("Implementation", f"implementations/{implementation}")
    target = report_page(implementation, specification, tested.commit, suite.commit)
    if target.exists() and not source.exists():
        # The run skipped these commits.
        _write("", target)
        return
    page = checked_page(read_report(source), tested, suite, runner_source())
    store_old_version_tests(suite, SPECIFICATIONS / specification)
    _write(page, target)


def _write(page: str, target: Path) -> None:
    if target.exists():
        typer.echo(f"These commits already have a report: {target.relative_to(PROJECT)}")
        return
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(page)
    typer.echo(target.relative_to(PROJECT))


def _pinned_source(role: str, submodule: str) -> Source:
    """Return the commit of a submodule in the current commit, which needs no checkout of the submodule."""
    address = submodule_address(submodule)
    return Source(role, address, git(PROJECT, "rev-parse", "--verify", f"HEAD:{submodule}"))
