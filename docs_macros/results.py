"""Show the result of a run."""

from docs_macros.history import Report


def result_link(report: Report) -> str:
    """Return the number of passed tests, with an icon and a link to the report.

    `report.css` gives the table cell the color of its class.
    """
    icon, name = _verdict(report)
    text = f':{icon}:{{ title="Tested on {report.date}" }} {report.passed} of {report.total}'
    return f'[{text}](/{report.path}){{ .result--{name} }}'


def _verdict(report: Report) -> tuple[str, str]:
    if report.passed == report.total:
        return 'white_check_mark', 'passed'
    if report.passed:
        return 'warning', 'partly'
    return 'x', 'failed'
