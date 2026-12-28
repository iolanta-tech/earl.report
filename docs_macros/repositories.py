"""Link to the repositories and commits of the test runs."""

from configparser import ConfigParser
from pathlib import Path, PurePosixPath
from typing import NamedTuple

_GITHUB = 'https://github.com/'
OWN_REPOSITORY = f'{_GITHUB}iolanta-tech/earl.report'
_SHORT_COMMIT = 7


class Repositories(NamedTuple):
    """The addresses of the tested repositories by their names in this project."""

    implementations: dict[str, str]
    specifications: dict[str, str]


def read_repositories(project: Path) -> Repositories:
    """Read the addresses of the submodules."""
    modules = ConfigParser()
    modules.read(project / '.gitmodules')
    repositories = Repositories({}, {})
    for name in sorted(modules.sections()):
        path = PurePosixPath(modules[name]['path'])
        group = getattr(repositories, path.parts[0])
        group[path.name] = modules[name]['url'].removesuffix('.git')
    return repositories


def repository_link(address: str) -> str:
    """Return a link to a repository."""
    name = address.removeprefix(_GITHUB)
    return f'[:fontawesome-brands-github: `{name}`]({address})'


def commit_link(address: str, commit: str) -> str:
    """Return a link to a commit of a repository."""
    short_commit = commit[:_SHORT_COMMIT]
    return f'[`{short_commit}`]({address}/commit/{commit})'
