"""Link to the pages and commits of the tested repositories."""

OWN_REPOSITORY = 'https://github.com/iolanta-tech/earl.report'
_SHORT_COMMIT = 7


def page_link(folder: str, label: str) -> str:
    """Return a link to the page of an implementation, of a specification or of both."""
    return f'[{label}](/{folder}/index.md)'


def commit_link(address: str, commit: str) -> str:
    """Return a link to a commit of a repository."""
    short_commit = commit[:_SHORT_COMMIT]
    return f'[`{short_commit}`]({address}/commit/{commit})'
