"""Read the EARL reports of a run and check them for the site."""

import json
from collections.abc import Callable, Iterable
from pathlib import Path

import typer

from jeeves.checkout import commit_of, repository_of
from jeeves.evidence import check_report
from jeeves.page import Source, render_page, render_title
from jeeves.project import PROJECT
from jeeves.registry import read_labels, read_repositories
from jeeves.shown import shown_sources

type _Use = Callable[[str, Path], None]


def for_each(folder: Path, names: Iterable[str], use: _Use) -> None:
    """Use the report of each specification; after a problem, use the others too, and then stop."""
    failed = False
    for name in names:
        try:
            use(name, folder / f"{name}.jsonld")
        except (typer.BadParameter, RecursionError) as error:
            typer.echo(f"{name}: {error}", err=True)
            failed = True
    if failed:
        raise typer.Exit(1)


def read_report(path: Path) -> dict:
    """Return the report in a file."""
    try:
        report = json.loads(path.read_text())
    except (OSError, ValueError) as error:
        raise typer.BadParameter(f"The report is not readable: {error}") from None
    if not isinstance(report, dict):
        raise typer.BadParameter("The report is not a JSON object.")
    return report


def checked_page(report: dict, tested: Source, suite: Source, runner: Source) -> str:
    """Return the page of a report, or refuse it."""
    page = render_page(report, render_title(tested, suite, read_labels()))
    check_report(report, page, [tested, suite, runner])
    return page


def runner_source() -> Source:
    """Return the commit of this project."""
    return Source("Runner", repository_of(PROJECT) or "", commit_of(PROJECT))


def submodule_address(submodule: str) -> str:
    """Return the address of a submodule from its path."""
    group, _, name = submodule.partition("/")
    addresses = getattr(read_repositories(), group)
    if name not in addresses:
        raise typer.BadParameter(f"{submodule} is not a submodule.")
    return addresses[name]


def used_source(report: dict, source: Source) -> Source:
    """Return the source with the mark for uncommitted changes, if the report has it."""
    changed = source._replace(commit=f"{source.commit}-dirty")
    return changed if tuple(changed) in shown_sources(report) else source


def changed_roles(used: list[Source], pinned: list[str]) -> str:
    """Return the roles of the sources whose commits are not the pinned ones."""
    changed = []
    for source, commit in zip(used, pinned, strict=True):
        if source.commit != commit:
            changed.append(source.role)
    return ", ".join(changed)
