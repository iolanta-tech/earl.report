"""Store which tests of a suite are about JSON-LD 1.0, because the site has no checkout of the suite."""

from pathlib import Path

import typer

from jeeves.checkout import commit_of, git
from jeeves.page import Source, dump_yaml
from jeeves.project import PROJECT, old_version_list
from jeeves.run_reports import MANIFEST
from jeeves.suite_tests import old_version_tests

_CONTEXT = "@context"
_IDENTIFIER = "@id"


def store_old_version_tests(suite: Source, checkout: Path) -> None:
    """Write the list for the commit of a suite, unless it has one.

    The list comes from the suite and not from a report, which the tested implementation could change.
    """
    target = old_version_list(checkout.name, suite.commit)
    if target.exists():
        return
    _require_commit(checkout, suite.commit)
    target.write_text(render_list(suite, old_version_tests(checkout)))
    typer.echo(target.relative_to(PROJECT))


def render_list(suite: Source, tests: list[str]) -> str:
    """Return the list as YAML-LD; `docs/queries/old-version-tests.rq` reads it."""
    return dump_yaml({
        _CONTEXT: {
            "vocabulary": "urn:earl-report:vocabulary:",
            "jsonLd10Test": {_IDENTIFIER: "vocabulary:jsonLd10Test", "@type": _IDENTIFIER},
        },
        _IDENTIFIER: f"{suite.repository}/commit/{suite.commit}",
        "@type": "vocabulary:TestSuiteCommit",
        "jsonLd10Test": tests,
    })


def _require_commit(checkout: Path, commit: str) -> None:
    """Refuse a suite that is absent, at another commit or changed."""
    is_present = checkout.joinpath(MANIFEST).is_file()
    if not is_present or commit_of(checkout) != commit or git(checkout, "status", "--porcelain"):
        raise typer.BadParameter(
            f"{checkout} must be a checkout of {commit} without changes, to find its tests of JSON-LD 1.0.",
        )
