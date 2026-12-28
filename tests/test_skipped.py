"""Check how the runner finds skipped tests."""

import json
from pathlib import Path

import pytest

from jeeves.shown import RESULTS_KEY
from jeeves.skipped import add_skipped

_BASE = "https://w3c.github.io/json-ld-framing/tests/"
_MANIFEST = f"{_BASE}frame-manifest"


def _assertion(test: str, outcome: str) -> dict:
    return {"earl:test": f"{_MANIFEST}{test}", "earl:result": {"earl:outcome": outcome}}


def _write_manifest(path: Path, **fields: object) -> None:
    path.write_text(json.dumps(fields))


@pytest.fixture
def specification(tmp_path: Path) -> Path:
    """Return a suite whose last two tests have the same address."""
    tests = tmp_path / "tests"
    tests.mkdir()
    entries = [{"@id": name, "name": name} for name in ("#t1", "#t2", "#t3", "#t3")]
    _write_manifest(tests / "manifest.jsonld", sequence=["frame-manifest.jsonld"])
    _write_manifest(tests / "frame-manifest.jsonld", baseIri=_BASE, sequence=entries)
    return tmp_path


def test_add_skipped(specification: Path) -> None:
    """Add only the tests without a result, and count tests with the same address one by one."""
    ran = [_assertion("#t1", "earl:failed"), _assertion("#t3", "earl:passed")]
    report = {RESULTS_KEY: list(ran)}
    add_skipped(report, specification)
    added = report[RESULTS_KEY][len(ran):]
    tests = [assertion["earl:test"] for assertion in added]
    assert tests == [f"{_MANIFEST}#t2", f"{_MANIFEST}#t3"]
    outcomes = [assertion["earl:result"]["earl:outcome"] for assertion in added]
    assert outcomes == ["earl:untested", "earl:untested"]
