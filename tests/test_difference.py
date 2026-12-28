"""Test how a page compares the outputs of a test."""

import json

import pytest

from docs_macros.code import highlighted_lines
from docs_macros.difference import Block, difference

_ONE = 'expected 1, actual 1'
_MANY = ', '.join(map(str, range(15000)))
_OPEN = '['.ljust(900, '[')
_CLOSE = ']'.ljust(900, ']')
_DEEP = f'{_OPEN}{_MANY}{_CLOSE}'
_NUMBERS = tuple(range(20))
_HOSTILE = '"<script>alert(1)</script>"\r\n<img src=x onerror=alert(1)>'
_STATEMENTS = '<a> <b> <c> .\n<d> <e> <f> .\n'
_REORDERED = '<d> <e> <f> .\n<a> <b> <c> .'


def _describe(blocks: list[Block]) -> str:
    return ', '.join(map(_describe_block, blocks))


def _describe_block(block: Block) -> str:
    state = 'folded' if block.is_folded else block.state
    return f'{state} {len(block.lines)}'


@pytest.mark.parametrize(('expected', 'actual', 'language', 'blocks'), [
    pytest.param('{"a": 1, "b": 2}', '{"b": 2.0, "a": 1}', 'json', 'equal 4', id='other form of JSON'),
    pytest.param(_STATEMENTS, _REORDERED, 'turtle', 'equal 2', id='order of statements'),
    pytest.param('[1, 2, 3]', '[1, 4, 3]', 'json', f'equal 2, {_ONE}, equal 2', id='other number'),
    pytest.param('[' * 100000, '1', 'json', _ONE, id='too many levels'),
    pytest.param('a code', 'null', 'text', _ONE, id='text'),
    pytest.param('a\r\nb', 'a\nb', 'html', 'equal 2', id='line breaks of Windows'),
    pytest.param('<a> "p\u2028q"', '<a> "q\u2028p"', 'turtle', _ONE, id='line separator in a literal'),
])
def test_difference(expected: str, actual: str, language: str, blocks: str) -> None:
    """Show only real differences, with the expected lines before the actual ones."""
    assert _describe(difference(expected, actual, language)) == blocks


def test_folded() -> None:
    """Fold equal lines far from the difference."""
    expected = json.dumps(_NUMBERS)
    blocks = difference(expected, expected.replace('19', '0'), 'json')
    assert _describe(blocks) == f'folded 17, equal 3, {_ONE}, equal 1'


@pytest.mark.parametrize('language', ['json', 'turtle', 'html', 'text'])
def test_escaped(language: str) -> None:
    """Never return an element of the tested code."""
    blocks = difference(_HOSTILE, f'{_HOSTILE}\n[', language)
    html = ''.join(''.join(block.lines) for block in blocks)
    assert '<script' not in html
    assert '<img' not in html


@pytest.mark.parametrize('end', ['', '\n', '\r\n'])
def test_highlighted(end: str) -> None:
    """Highlight a file with any end."""
    assert '<span' in highlighted_lines(f'{{}}{end}', 'json')[0]


@pytest.mark.parametrize(('text', 'language'), [
    pytest.param(_DEEP, 'json', id='many levels'),
    pytest.param('&' * 100000, 'html', id='many entities'),
])
def test_bounded(text: str, language: str) -> None:
    """Show a hostile text without a much longer page."""
    blocks = difference(text, 'x', language)
    assert _describe(blocks) == _ONE
    lengths = [sum(map(len, block.lines)) for block in blocks]
    assert sum(lengths) < 50 * len(text)
