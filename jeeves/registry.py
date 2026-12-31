"""Find what this project tests: the submodules, and the specifications of each implementation."""

from collections.abc import Iterable
from configparser import ConfigParser
from pathlib import Path, PurePosixPath
from typing import NamedTuple, cast

import typer
from pyoxigraph import Literal, NamedNode
from sparqld import Sparqld

from jeeves.project import DOCUMENTATION, PROJECT

# The pages of the implementations and the specifications, without the pages of their reports, and the context that the
# pages of the implementations use.
_PAGES = ("*/index.md", "implementation-context.yamlld")


class Repositories(NamedTuple):
    """The addresses of the tested repositories by their names in this project."""

    implementations: dict[str, str]
    specifications: dict[str, str]


def read_repositories(project: Path = PROJECT) -> Repositories:
    """Read the addresses of the submodules."""
    modules = ConfigParser()
    modules.read(project / ".gitmodules")
    repositories = Repositories({}, {})
    for name in sorted(modules.sections()):
        path = PurePosixPath(modules[name]["path"])
        group = getattr(repositories, path.parts[0])
        group[path.name] = modules[name]["url"].removesuffix(".git")
    return repositories


def tested_specifications(implementation: str) -> list[str]:
    """Return the names of the specifications that an implementation is tested against."""
    repositories = read_repositories()
    addresses = _tested_addresses(repositories.implementations.get(implementation, ""))
    names = [name for name, address in repositories.specifications.items() if address in addresses]
    if not names or len(names) != len(addresses):
        raise typer.BadParameter(f"{implementation} needs specifications that are submodules, not {addresses}")
    return names


def read_labels() -> dict[str, str]:
    """Return the names of the implementations and specifications by their addresses."""
    return {address.value: label.value for address, label in _query("labels.rq")}


def _tested_addresses(implementation: str) -> set[str]:
    pairs = _query("tested-specifications.rq")
    return {specification.value for tested, specification in pairs if tested.value == implementation}


def _query(name: str) -> Iterable[tuple[NamedNode, NamedNode | Literal]]:
    query = DOCUMENTATION.joinpath("queries", name).read_text()
    solutions = Sparqld(DOCUMENTATION, patterns=_PAGES, watch=False).query(query)
    return cast(Iterable[tuple[NamedNode, NamedNode | Literal]], solutions)
