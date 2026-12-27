"""Read the state of a Git checkout."""

import os
import re
from pathlib import Path
from urllib.parse import SplitResult, urlsplit

import sh
import typer

_WEB_SCHEMES = frozenset(("https", "http"))
_SCHEMES = _WEB_SCHEMES | {"ssh", "git"}


def public_url(remote: str) -> str | None:
    """Return the HTTPS address of a remote, without credentials, or None if it has no public form."""
    if "::" in remote:  # The address belongs to a Git remote helper.
        return None
    scp_style = re.fullmatch(r"(?:[^@/]+@)?(?P<host>[^:/]+):(?!//)(?P<repository>.+)", remote)
    if scp_style:
        host, repository = scp_style.group("host", "repository")
    else:
        address = urlsplit(remote)
        host, repository = _host(address), address.path
    if "." not in host:  # An alias from the SSH configuration, or a local host.
        return None
    repository = repository.strip("/").removesuffix(".git")
    return f"https://{host}/{repository}"


def _host(address: SplitResult) -> str:
    if address.scheme not in _SCHEMES:
        return ""
    host = address.hostname or ""
    if address.port and address.scheme in _WEB_SCHEMES:
        return f"{host}:{address.port}"
    return host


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


def git(checkout: Path, *arguments: str) -> str:
    """Return the output of a Git command in a checkout."""
    environment = _environment()
    command = sh.git.bake(_cwd=str(checkout), _tty_out=False, _env=environment)
    output = command(*arguments)
    return str(output).strip()


def _environment() -> dict[str, str]:
    """Drop GIT_DIR and similar variables: Git sets them for hooks, and they select another repository."""
    environment = os.environ.copy()
    for name in tuple(environment):
        if name.startswith("GIT_"):
            environment.pop(name)
    return environment
