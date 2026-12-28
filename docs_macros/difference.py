"""Compare the expected and the actual output of a test, in one column."""

from collections.abc import Iterator
from difflib import SequenceMatcher
from typing import NamedTuple

from markupsafe import Markup

from docs_macros.code import formatted, highlighted_lines

# The page shows this number of equal lines around a difference, and folds the others.
_CONTEXT = 3
# The line that unfolds the others needs a place too.
_FEWEST_FOLDED = 3
# A comparison of longer texts takes too long.
_MOST_LINES = 5000
# An exact comparison of longer texts takes too long; the other one can miss equal lines.
_MOST_EXACT_LINES = 600
_EQUAL = 'equal'

type Lines = list[Markup]


class Block(NamedTuple):
    """Lines next to each other that are only in one output, or in both."""

    # One of `equal`, `expected` and `actual`.
    state: str
    lines: Lines
    is_folded: bool = False


class _Output(NamedTuple):
    plain: list[str]
    highlighted: Lines


def difference(expected: str, actual: str, language: str) -> list[Block]:
    """Return the lines of both outputs; the expected ones are before the actual ones."""
    before, after = (_read(text, language) for text in (expected, actual))
    if len(before.plain) + len(after.plain) > _MOST_LINES:
        return [Block('expected', before.highlighted), Block('actual', after.highlighted)]
    return [block for block in _compare(before, after) if block.lines]


def _read(text: str, language: str) -> _Output:
    text = formatted(text.replace('\r\n', '\n'), language).rstrip('\n')
    return _Output(text.split('\n'), highlighted_lines(text, language))


def _compare(before: _Output, after: _Output) -> Iterator[Block]:
    for tag, *places in _matcher(before.plain, after.plain).get_opcodes():
        expected = slice(*places[:2])
        actual = slice(*places[2:])
        if tag == _EQUAL:
            yield from _fold(before.highlighted, *places[:2])
        else:
            yield Block('expected', before.highlighted[expected])
            yield Block('actual', after.highlighted[actual])


def _matcher(before: list[str], after: list[str]) -> SequenceMatcher:
    is_long = len(before) + len(after) > _MOST_EXACT_LINES
    return SequenceMatcher(None, before, after, autojunk=is_long)


def _fold(lines: Lines, first: int, last: int) -> Iterator[Block]:
    """Fold the equal lines that are far from a difference."""
    # The first and the last lines of an output have a difference on one side only.
    start = first + _CONTEXT if first else 0
    end = last if last == len(lines) else last - _CONTEXT
    if not _FEWEST_FOLDED <= end - start < len(lines):
        yield Block(_EQUAL, lines[first:last])
        return
    yield Block(_EQUAL, lines[first:start])
    yield Block(_EQUAL, lines[start:end], is_folded=True)
    yield Block(_EQUAL, lines[end:last])
