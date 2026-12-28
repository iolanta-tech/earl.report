"""The texts of files and of results, which `overrides/report.html` shows in tabs."""

import typer

from jeeves.shown import RESULTS_KEY

# The text of a file, or what a failed test returned.
FILE_TEXT = "prov:value"
# What a failed test returned, or its error.
_REASONS = (FILE_TEXT, "earl:info")
# The longest file of a suite has less than 30,000 characters, and the runner cuts a longer result.
_LONGEST = 100000


def check_reasons(report: dict) -> None:
    """Refuse a reason of a failure that the page cannot show."""
    for assertion in report[RESULTS_KEY]:
        reasons = [assertion["earl:result"].get(key, "") for key in _REASONS]
        if not all(map(is_text, reasons)):
            raise typer.BadParameter("The report has a reason that is not a text or is too long.")


def is_text(found: object) -> bool:
    """Tell if this is a text that a page can show."""
    return isinstance(found, str) and len(found) <= _LONGEST
