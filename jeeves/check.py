"""Check the EARL reports of a run before its code is in a commit."""

from functools import partial
from pathlib import Path
from typing import Annotated

import typer

from jeeves.checkout import commit_of, git
from jeeves.page import Source
from jeeves.project import PROJECT, RUN_REPORTS, report_page
from jeeves.registry import tested_specifications
from jeeves.reports import (
    changed_roles,
    checked_page,
    for_each,
    read_report,
    runner_source,
    submodule_address,
    used_source,
)


def check(
    implementation: Annotated[str, typer.Option()],
    specification: Path | None = None,
    reports: Path = RUN_REPORTS,
) -> None:
    """Check each report as `j record` does, but accept uncommitted changes and store nothing."""
    names = [specification.resolve().name] if specification else tested_specifications(implementation)
    for_each(reports, names, partial(_check, implementation))


def _check(implementation: str, specification: str, path: Path) -> None:
    sources = _current_sources(implementation, specification)
    commits = [source.commit for source in sources[:2]]
    if not path.exists() and report_page(implementation, specification, *commits).exists():
        # The run skipped these commits.
        typer.echo(f"{specification}: these commits already have a report.")
        return
    report = read_report(path)
    used = [used_source(report, source) for source in sources]
    checked_page(report, *used)
    typer.echo(f"{specification}: the report is good.")
    changed = changed_roles(used, _pinned_commits(implementation, specification))
    if changed:
        typer.echo(f"{specification}: to store a report, commit this and run the tests again: {changed}", err=True)


def _current_sources(implementation: str, specification: str) -> list[Source]:
    """Return the commits of the checkouts, which can be new ones, and of this project."""
    submodules = {
        "Implementation": f"implementations/{implementation}",
        "Test suite": f"specifications/{specification}",
    }
    sources = [
        Source(role, submodule_address(submodule), commit_of(PROJECT / submodule))
        for role, submodule in submodules.items()
    ]
    return [*sources, runner_source()]


def _pinned_commits(implementation: str, specification: str) -> list[str]:
    """Return the commits that `j record` expects; a submodule that is not in a commit yet has an empty one."""
    submodules = (f"implementations/{implementation}", f"specifications/{specification}")
    pinned = [git(PROJECT, "ls-tree", "--object-only", "HEAD", submodule) for submodule in submodules]
    return [*pinned, commit_of(PROJECT)]
