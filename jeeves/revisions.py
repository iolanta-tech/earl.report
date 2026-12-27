"""Name the exact sources of a test run in its EARL report."""

import os
from pathlib import Path
import re
import sys
from urllib.parse import urlsplit

import sh
import typer


_RUN = "_:run"


def _git(checkout: Path, *arguments: str) -> str:
    # GIT_DIR and similar variables, which Git sets for hooks, would select another repository.
    environment = {name: value for name, value in os.environ.items() if not name.startswith("GIT_")}
    return str(sh.git("-C", str(checkout), *arguments, _tty_out=False, _env=environment)).strip()


def _public_url(remote: str) -> str | None:
    """Return the HTTPS address of a remote, without credentials, or None if it has no public form."""
    if "::" in remote:  # The address belongs to a Git remote helper.
        return None
    scp_style = re.fullmatch(r"(?:[^@/]+@)?([^:/]+):(?!//)(.+)", remote)
    if scp_style:
        host, repository = scp_style.groups()
    else:
        address = urlsplit(remote)
        if address.scheme not in {"https", "http", "ssh", "git"}:
            return None
        host, repository = address.hostname, address.path
        if address.port and address.scheme in {"https", "http"}:
            host = f"{host}:{address.port}"
    if not host or "." not in host:  # An alias from the SSH configuration, or a local host.
        return None
    return f"https://{host}/{repository.strip('/').removesuffix('.git')}"


def source(role: str, checkout: Path, *code: str) -> dict:
    """Describe the commit of a checkout; `-dirty` marks uncommitted changes, in the `code` paths if given."""
    try:
        root = Path(_git(checkout, "rev-parse", "--show-toplevel"))
        commit = _git(checkout, "rev-parse", "HEAD")
    except sh.ErrorReturnCode:
        root = commit = None
    # A plain directory inside another repository would get that repository's commit.
    if root != checkout:
        raise typer.BadParameter(
            f"The report cannot name the revision of {checkout}, because it is not the root of a Git checkout with a commit."
        )
    changes = _git(
        checkout, "status", "--porcelain", "--untracked-files=normal", "--ignore-submodules=none", "--", *code,
    )
    if not _git(checkout, "branch", "--remotes", "--contains", commit):
        print(f"{role}: commit {commit} is on no known remote branch, so others may not find it.", file=sys.stderr)

    description = {
        "@type": ["prov:Entity", "schema:SoftwareSourceCode"],
        "schema:name": role,
        "schema:version": f"{commit}-dirty" if changes else commit,
    }
    repository = None
    if "origin" in _git(checkout, "remote").split():
        repository = _public_url(_git(checkout, "remote", "get-url", "origin"))
    if repository:
        description["schema:codeRepository"] = {"@id": repository}
    else:
        print(f"{role}: no public repository address, so the report does not name one.", file=sys.stderr)
    return description


def record_run(report: dict, sources: list[dict]) -> None:
    """Add the run and its sources to the report, and link each assertion to the run."""
    report["@context"] |= {
        "prov": "http://www.w3.org/ns/prov#",
        "schema": "https://schema.org/",
        "prov:wasGeneratedBy": {"@type": "@id"},
    }
    for assertion in report["subjectOf"]:
        assertion["prov:wasGeneratedBy"] = _RUN
    report["@included"] = [{"@id": _RUN, "@type": "prov:Activity", "prov:used": sources}]
