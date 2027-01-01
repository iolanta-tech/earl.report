"""Read the state of a Git checkout."""

import os
from pathlib import Path

import sh
import typer

from jeeves.address import public_url


def commit_of(checkout: Path) -> str:
    """Return the current commit of a checkout, given its root."""
    try:
        revision = git(checkout, "rev-parse", "--show-toplevel", "HEAD")
    except sh.ErrorReturnCode:
        revision = ""
    root, _, commit = revision.partition("\n")
    # A plain directory inside another repository would get that repository's commit.
    if Path(root) != checkout:
        raise typer.BadParameter(
            f"The report cannot name the revision of {checkout}, "
            + "because it is not the root of a Git checkout with a commit.",
        )
    return commit


def repository_of(checkout: Path) -> str | None:
    """Return the public address of the `origin` of a checkout."""
    if "origin" in git(checkout, "remote").split():
        return public_url(git(checkout, "remote", "get-url", "origin"))
    return None


def files_of(checkout: Path) -> list[str]:
    """Return the relative paths of the tracked files and the new files, without the ignored ones."""
    listing = _run(checkout, "ls-files", "-z", "--cached", "--others", "--exclude-standard", "--deduplicate")
    return [os.fsdecode(path) for path in listing.split(b"\0") if path]


def git(checkout: Path, *arguments: str) -> str:
    """Return the output of a Git command in a checkout."""
    return _run(checkout, *arguments).decode().strip()


def _run(checkout: Path, *arguments: str) -> bytes:
    # The configuration can name a program for `core.fsmonitor`, or a folder of hooks inside the checkout.
    # Git would run them.
    safe_git = sh.git.bake("-c", "core.fsmonitor=false", "-c", "core.hooksPath=/dev/null")
    command = safe_git.bake(_cwd=str(checkout), _env=_environment())
    return command(*arguments, _tty_out=False, _return_cmd=True).stdout


def _environment() -> dict[str, str]:
    """Drop GIT_DIR and similar variables: Git sets them for hooks, and they select another repository."""
    environment = os.environ.copy()
    for name in tuple(environment):
        if name.startswith("GIT_"):
            environment.pop(name)
    return environment
