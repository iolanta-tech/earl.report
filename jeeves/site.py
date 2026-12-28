"""Read a page as the site does."""

from collections.abc import Iterable
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import cast

import typer
from pyoxigraph import DefaultGraph, NamedNode, Quad, Store
from sparqld import Sparqld

_PAGE = "report.md"
_PAGE_GRAPH = f"sparqld:{_PAGE}"
# This page has only the data about its file.
_EMPTY_PAGE = "---\ntitle: Empty\n---\n"
_QUERY = "SELECT ?subject ?predicate ?object ?graph WHERE { GRAPH ?graph { ?subject ?predicate ?object } }"


def read_page(page: str) -> Store:
    """Return the data that `sparqld` reads from a page; refuse data outside the graph of the page."""
    quads = _load(page)
    own_quads = {quad for quad in quads if quad.graph_name == NamedNode(_PAGE_GRAPH)}
    others = quads - own_quads - _load(_EMPTY_PAGE)
    if others:
        raise typer.BadParameter(f"The report has data outside its own graph: {min(map(str, others))}")
    graph = Store()
    graph.extend(Quad(*quad.triple, DefaultGraph()) for quad in own_quads)
    return graph


def _load(page: str) -> set[Quad]:
    with TemporaryDirectory(prefix="earl-report-") as folder:
        # The name of the folder is a part of the data.
        documents = Path(folder, "docs")
        documents.mkdir()
        documents.joinpath(_PAGE).write_text(page)
        site = Sparqld(documents, watch=False)
        rows = cast(Iterable[Iterable], site.query(_QUERY))
        return {Quad(*row) for row in rows}
