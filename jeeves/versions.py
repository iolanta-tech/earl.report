"""Check out several commits of a repository at the same time."""

from collections.abc import Generator
from contextlib import ExitStack, contextmanager
from pathlib import Path
from tempfile import TemporaryDirectory

import sh
import typer

from jeeves.checkout import git
from jeeves.run_reports import require_file


def find_commits(repository: Path, before: str, after: str) -> list[str]:
    """Return the full identifiers of two commits."""
    return [_find_commit(repository, before, "--before"), _find_commit(repository, after, "--after")]


def _find_commit(repository: Path, name: str, option: str) -> str:
    """Get the commit from the `origin` of the repository if it is not here."""
    if not name:  # Git would fetch the main branch.
        raise typer.BadParameter("The name of the commit is empty.", param_hint=option)
    try:
        return _read_commit(repository, name)
    except sh.ErrorReturnCode:
        typer.echo(f"Fetching {name}", err=True)
    try:
        git(repository, "fetch", "--no-tags", "--end-of-options", "origin", name)
    except sh.ErrorReturnCode:
        raise typer.BadParameter(f"Neither {repository} nor its origin gives the commit {name}.", param_hint=option) from None
    return _read_commit(repository, "FETCH_HEAD")


@contextmanager
def checked_out(repository: Path, commits: list[str], required: Path) -> Generator[list[Path]]:
    """Give a temporary checkout of each commit; each one has the name of the repository, as a run needs.

    A commit without the required file is an error.
    """
    with TemporaryDirectory(prefix="earl-report-") as folder, ExitStack() as cleanup:
        yield [
            cleanup.enter_context(_worktree(repository, commit, Path(folder, str(number)), required))
            for number, commit in enumerate(commits)
        ]


@contextmanager
def _worktree(repository: Path, commit: str, folder: Path, required: Path) -> Generator[Path]:
    # Git reports the location of a checkout without symbolic links.
    checkout = folder.resolve() / repository.name
    with ExitStack() as cleanup:
        git(repository, "worktree", "add", "--detach", str(checkout), commit)
        cleanup.callback(git, repository, "worktree", "remove", "--force", str(checkout))
        require_file(checkout / required, f"{required.name} of {commit}", "--before or --after")
        yield checkout


def _read_commit(repository: Path, name: str) -> str:
    return git(repository, "rev-parse", "--verify", "--quiet", "--end-of-options", f"{name}^{{commit}}")
