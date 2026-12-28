"""Format and highlight the texts of tests, which the tested code can write."""

import json
from pathlib import PurePosixPath
from types import MappingProxyType

from markupsafe import Markup, escape
from pygments import highlight
from pygments.formatters.html import HtmlFormatter
from pygments.lexers import get_lexer_by_name

# N-Quads are close enough to Turtle.
_LANGUAGES = MappingProxyType({'.jsonld': 'json', '.json': 'json', '.nq': 'turtle', '.html': 'html'})
# JavaScript writes a larger number in another form.
_LARGEST_INTEGER = 1e15
# Many levels can make a short text very long: such a text keeps its own form.
_MOST_GROWTH = 5
_SHORT_TEXT = 1000
# The highlighter needs minutes for some long HTML texts.
_LONGEST_HTML = 5000


def language_of(address: str) -> str:
    """Return the language of a file for the highlighter."""
    path = PurePosixPath(address.partition('#')[0])
    return _LANGUAGES.get(path.suffix, 'text')


def formatted(text: str, language: str) -> str:
    """Return a text in a form where only real differences are visible, or the same text if that fails."""
    if language == 'turtle':
        # The order of statements has no meaning.
        return '\n'.join(sorted(filter(None, text.split('\n'))))
    if language != 'json':
        return text
    try:
        indented = _formatted_json(text)
    except (RecursionError, ValueError):
        return text
    longest = _MOST_GROWTH * len(text) + _SHORT_TEXT
    return text if len(indented) > longest else indented


def highlighted_lines(text: str, language: str) -> list[Markup]:
    """Return each line as safe HTML."""
    text = text.replace('\r\n', '\n').rstrip('\n')
    if language == 'html' and len(text) > _LONGEST_HTML:
        language = 'text'
    # The formatter closes its elements at the end of each line.
    lines = _highlighted(text, language).removesuffix('\n').split('\n')
    plain = text.split('\n')
    if len(lines) != len(plain):
        return list(map(escape, plain))
    return list(map(Markup, lines))


def _highlighted(text: str, language: str) -> str:
    lexer = get_lexer_by_name(language, stripnl=False, ensurenl=False)
    return highlight(text, lexer, HtmlFormatter(nowrap=True))


def _formatted_json(text: str) -> str:
    parsed = json.loads(text, parse_float=_number)
    return json.dumps(parsed, indent=2, sort_keys=True, ensure_ascii=False)


def _number(text: str) -> float:
    """Return an integer for `1.0`, which is the same number as `1`."""
    number = float(text)
    if number.is_integer() and abs(number) < _LARGEST_INTEGER:
        return int(number)
    return number
