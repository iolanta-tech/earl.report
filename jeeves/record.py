"""Store the EARL reports of test runs in the repository."""

from pathlib import Path

import typer

from jeeves.checkout import commit_of, git
from jeeves.evidence import check_report
from jeeves.project import PROJECT, REPORTS


def record(report: Path, specification: str, implementation: str = "pyld") -> None:
    """Store a report under the commits that this repository pins, unless they already have one."""
    suite_commit = _pinned_commit(f"specifications/{specification}")
    implementation_commit = _pinned_commit(f"implementations/{implementation}")
    target = REPORTS / implementation / specification / implementation_commit / f"{suite_commit}.jsonld"
    if target.exists():
        typer.echo(f"These commits already have a report: {target.relative_to(PROJECT)}")
        return
    if not report.is_file():
        raise typer.BadParameter(f"Report not found: {report}")

    text = report.read_text()
    check_report(text, {
        "Implementation": implementation_commit,
        "Test suite": suite_commit,
        "Runner": commit_of(PROJECT),
    })
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(text)
    typer.echo(target.relative_to(PROJECT))


def _pinned_commit(submodule: str) -> str:
    """Return the commit of a submodule in the current commit, which needs no checkout of the submodule."""
    return git(PROJECT, "rev-parse", "--verify", f"HEAD:{submodule}")
