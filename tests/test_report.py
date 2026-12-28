"""Test that the site accepts the report that this service makes from results."""

import json
from pathlib import Path

from jeeves.assertions import write_report
from jeeves.evidence import check_report
from jeeves.manifest import describe_tests
from jeeves.page import render_page
from jeeves.revisions import record_run
from jeeves.skipped import add_skipped
from jeeves.titles import add_titles
from tests.reports import SOURCES, changed_report

_BASE = "https://w3c.github.io/json-ld-framing/tests/"
_USED = changed_report({})["@included"][0]["prov:used"]


def _write_suite(folder: Path) -> None:
    tests = folder / "tests"
    tests.mkdir()
    entries = [{"@id": name, "name": name} for name in ("#t0", "#t1", "#t2")]
    _write(tests / "manifest.jsonld", sequence=["frame-manifest.jsonld"])
    _write(tests / "frame-manifest.jsonld", baseIri=_BASE, sequence=entries)


def _write(path: Path, **fields: object) -> None:
    path.write_text(json.dumps(fields))


def test_accepted(tmp_path: Path) -> None:
    """Accept a report with a passed, a failed and a skipped test."""
    _write_suite(tmp_path)
    test = f"{_BASE}frame-manifest#t"
    report = write_report(SOURCES[0].repository, "PyLD", [
        {"test": f"{test}0", "outcome": "passed"},
        {"test": f"{test}1", "outcome": "failed", "error": "ValueError: <b>"},
    ])
    add_skipped(report, tmp_path)
    record_run(report, _USED)
    describe_tests(report, tmp_path, _USED[1])
    add_titles(report, tmp_path)
    check_report(report, render_page(report, "PyLD 1 against JSON-LD Framing 2"), SOURCES)
    outcomes = [assertion["earl:result"]["earl:outcome"] for assertion in report["subjectOf"]]
    assert outcomes == ["earl:passed", "earl:failed", "earl:untested"]
