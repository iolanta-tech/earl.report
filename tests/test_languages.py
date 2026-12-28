"""Test the languages that the pages of the reports show."""

import re
from collections.abc import Iterable, Sequence
from typing import cast

from pyoxigraph import Literal
from sparqld import Sparqld

from jeeves.project import DOCUMENTATION

_PLATFORM = re.compile("^    schema:runtimePlatform: (?P<name>[^ ]+) ", re.MULTILINE)


def _known_platforms() -> list[str]:
    query = DOCUMENTATION.joinpath("queries", "languages.rq").read_text()
    found = Sparqld(DOCUMENTATION, patterns=("languages.yamlld",), watch=False).query(query)
    solutions = cast(Iterable[Sequence[Literal]], found)
    return [solution[0].value for solution in solutions]


def _used_platforms() -> set[str]:
    pages = [page.read_text() for page in DOCUMENTATION.glob("*/*/*/*.md")]
    return set(_PLATFORM.findall("\n".join(pages)))


def test_languages() -> None:
    """Each language in a stored report has one name and one icon."""
    known, used = _known_platforms(), _used_platforms()
    assert used
    assert used <= set(known)
    assert len(known) == len(set(known))
