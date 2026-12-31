"""Test the list of the decisions."""

from collections.abc import Iterable, Sequence
from typing import cast

from pyoxigraph import Literal
from sparqld import Sparqld

from jeeves.project import DOCUMENTATION


def test_decisions() -> None:
    """The query finds each decision record, so each one has the context and the type."""
    query = DOCUMENTATION.joinpath("queries", "decisions.rq").read_text()
    found = Sparqld(DOCUMENTATION, patterns=("project/**",), watch=False).query(query)
    solutions = cast(Iterable[Sequence[Literal]], found)
    listed = {solution[0].value for solution in solutions}
    records = DOCUMENTATION.joinpath("project", "decisions").glob("**/*.md")
    assert listed == {record.relative_to(DOCUMENTATION).as_posix() for record in records}
