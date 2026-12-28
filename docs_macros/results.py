"""Show the result of a run."""

from docs_macros.history import Report


def result_link(report: Report) -> str:
    """Return the number of passed tests, with an icon and a link to the report.

    `report.css` gives the table cell the color of its class.
    """
    icon, name, meaning = _verdict(report)
    tooltip = f'{meaning} (tested on {report.date})'
    text = f':{icon}:{{ title="{tooltip}" }} {report.passed} of {report.total}'
    return f'[{text}](/{report.path}){{ .result--{name} }}'


def _verdict(report: Report) -> tuple[str, str, str]:
    """Return the icon of a result, the name of its color and its meaning."""
    if not report.passed:
        return 'x', 'failed', 'No test passed'
    if report.passed == report.total:
        return 'white_check_mark', 'passed', 'All tests passed'
    return 'warning', 'partly', 'Some tests did not pass'
