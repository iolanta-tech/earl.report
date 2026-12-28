"""Check the name and the version of the language that ran an implementation."""

import re

import typer

from jeeves.shown import INCLUDED

_KEY = "schema:runtimePlatform"
_PLATFORM = re.compile(r"[A-Za-z.]{1,40} [\w.+-]{1,40}", re.ASCII)


def is_platform(platform: object) -> bool:
    """Tell if this is the name and the version of a language, such as `Ruby 4.0.10`."""
    return isinstance(platform, str) and _PLATFORM.fullmatch(platform) is not None


def check_platforms(report: dict) -> None:
    """Refuse an unexpected platform, which the page of the report could not show."""
    for used in report[INCLUDED][0]["prov:used"]:
        if _KEY in used and not is_platform(used[_KEY]):
            raise typer.BadParameter("The report has an unexpected platform.")
