"""Read the lists of JSON-LD 1.0 tests as the macros do."""

from collections.abc import Iterable
from pathlib import Path
from typing import cast

from pyoxigraph import NamedNode
from sparqld import Sparqld

from docs_macros.old_version import OldVersionTests, read_old_version_tests
from jeeves.project import DOCUMENTATION


def read_lists(folder: Path) -> OldVersionTests:
    """Return the tests in the lists of a documentation folder."""
    query = DOCUMENTATION.joinpath("queries", "old-version-tests.rq").read_text()
    found = Sparqld(folder, patterns=("*/*.yamlld",), watch=False).query(query)
    solutions = cast(Iterable[tuple[NamedNode, NamedNode | None]], found)
    return read_old_version_tests([_row(*solution) for solution in solutions])


def _row(suite: NamedNode, test: NamedNode | None) -> dict[str, str]:
    return {"suite": suite.value, "test": test.value if test else ""}
