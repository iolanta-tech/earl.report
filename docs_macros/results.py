"""Show the result of a run."""

from collections.abc import Iterator
from typing import NamedTuple

from docs_macros.history import Report


class _Part(NamedTuple):
    """All tests of a run with one kind of result."""

    kind: str
    number: int
    text: str


def result_link(report: Report, skipped: str) -> str:
    """Return a bar with a part for each kind of result, and their numbers, with a link to the report.

    The number of skipped tests is a text, because it can have the difference from the run before.
    """
    parts = list(_parts(report, skipped))
    segments = ''.join(map(_segment, parts))
    numbers = ' '.join(map(_number, parts))
    text = f'<span class="test-bar" aria-hidden="true">{segments}</span>{numbers}'
    return f'[{text}](/{report.path}){{ .result title="Tested on {report.date}" }}'


def _parts(report: Report, skipped: str) -> Iterator[_Part]:
    # A report where no test passed says so.
    yield _Part('passed', report.passed, str(report.passed))
    other = report.total - report.passed - report.failed
    for kind, number in (('failed', report.failed), ('other', other)):
        if number:
            yield _Part(kind, number, str(number))
    if report.skipped is None:
        # An older report does not have these tests.
        yield _Part('skipped', 0, 'unknown')
    elif skipped:
        yield _Part('skipped', report.skipped or 0, skipped)


def _segment(part: _Part) -> str:
    if not part.number:
        return ''
    return f'<span class="test-bar__{part.kind}" style="flex-grow: {part.number}"></span>'


def _number(part: _Part) -> str:
    return f'<span class="result__number result__number--{part.kind}">{part.text} {part.kind}</span>'
