"""Check out several commits of a test suite at the same time."""

from collections.abc import Generator
from contextlib import ExitStack, contextmanager
from pathlib import Path
from tempfile import TemporaryDirectory

import sh
import typer

from jeeves.checkout import git
from jeeves.run_reports import MANIFEST, require_file


def find_commits(suite: Path, before: str, after: str) -> list[str]:
    """Return the full identifiers of two commits."""
    return [_find_commit(suite, before, "--before"), _find_commit(suite, after, "--after")]


def _find_commit(suite: Path, name: str, option: str) -> str:
    """Get the commit from the `origin` of the suite if it is not here."""
    if not name:  # Git would fetch the main branch.
        raise typer.BadParameter("The name of the commit is empty.", param_hint=option)
    try:
        return _read_commit(suite, name)
    except sh.ErrorReturnCode:
        typer.echo(f"Fetching {name}", err=True)
    try:
        git(suite, "fetch", "--no-tags", "--end-of-options", "origin", name)
    except sh.ErrorReturnCode:
        raise typer.BadParameter(f"Neither {suite} nor its origin gives the commit {name}.", param_hint=option) from None
    return _read_commit(suite, "FETCH_HEAD")


@contextmanager
def checked_out(suite: Path, commits: list[str]) -> Generator[list[Path]]:
    """Give a temporary checkout of each commit; each one has the name of the suite, as a run needs."""
    with TemporaryDirectory(prefix="earl-report-") as folder, ExitStack() as cleanup:
        yield [
            cleanup.enter_context(_worktree(suite, commit, Path(folder, str(number))))
            for number, commit in enumerate(commits)
        ]


@contextmanager
def _worktree(suite: Path, commit: str, folder: Path) -> Generator[Path]:
    # Git reports the location of a checkout without symbolic links.
    checkout = folder.resolve() / suite.name
    with ExitStack() as cleanup:
        git(suite, "worktree", "add", "--detach", str(checkout), commit)
        cleanup.callback(git, suite, "worktree", "remove", "--force", str(checkout))
        require_file(checkout / MANIFEST, f"Manifest of {commit}", "--before or --after")
        yield checkout


def _read_commit(suite: Path, name: str) -> str:
    return git(suite, "rev-parse", "--verify", "--quiet", "--end-of-options", f"{name}^{{commit}}")
