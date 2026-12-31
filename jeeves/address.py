"""Find the public addresses of Git repositories."""

import re
from urllib.parse import SplitResult, urlsplit

_WEB_SCHEMES = frozenset(("https", "http"))
_SCHEMES = _WEB_SCHEMES | {"ssh", "git"}
_SHORT_COMMIT = 7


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


def commit_link(repository: str, commit: str) -> str:
    """Return a Markdown link to a commit of a repository."""
    short_commit = commit[:_SHORT_COMMIT]
    return f"[`{short_commit}`]({repository}/commit/{commit})"


def _host(address: SplitResult) -> str:
    if address.scheme not in _SCHEMES:
        return ""
    host = address.hostname or ""
    if address.port and address.scheme in _WEB_SCHEMES:
        return f"{host}:{address.port}"
    return host
