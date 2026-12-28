"""Render the newest result of each implementation against each specification."""

from docs_macros.history import Histories, Report
from docs_macros.repositories import Repositories, repository_link
from docs_macros.runs import section_anchor

_REPORTS_PAGE = 'reports/index.md'


def render_matrix(histories: Histories, repositories: Repositories) -> str:
    """Return a table with a row for each implementation and a column for each specification."""
    specifications = repositories.specifications
    lines = [
        _line('Implementation', *map(repository_link, specifications.values())),
        _line('---', *(':-:' for _ in specifications)),
    ]
    for implementation, address in repositories.implementations.items():
        cells = [_cell(histories, implementation, name) for name in specifications]
        lines.append(_line(repository_link(address), *cells))
    return '\n'.join(lines)


def _line(*cells: str) -> str:
    text = ' | '.join(cells)
    return f'| {text} |'


def _cell(histories: Histories, *pair: str) -> str:
    """Return the newest result, or an empty cell if nothing was tested."""
    reports = histories.get(pair)
    if not reports:
        return ''
    newest = reports[-1]
    link = f'{_REPORTS_PAGE}#{section_anchor(pair)}'
    return f'[{_icon(newest)} {newest.passed} of {newest.total}]({link})'


def _icon(report: Report) -> str:
    if report.passed == report.total:
        return f':white_check_mark:{{ title="Passed all tests on {report.date}" }}'
    if report.passed:
        return f':warning:{{ title="Passed some of the tests on {report.date}" }}'
    return f':x:{{ title="Passed no test on {report.date}" }}'
