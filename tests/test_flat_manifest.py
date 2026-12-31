"""Check a suite whose only manifest has the tests themselves, as the suite of YAML-LD."""

import json
from pathlib import Path

from jeeves.manifest import describe_tests
from jeeves.shown import RESULTS_KEY
from jeeves.suite_tests import suite_tests

_MANIFEST = "https://w3c.github.io/yaml-ld/tests/manifest"
_REPOSITORY = "https://github.com/w3c/yaml-ld"


def _write_suite(folder: Path) -> Path:
    tests = folder / "tests"
    tests.mkdir()
    entry = {"@id": "#yes", "name": "Yes", "input": "yes.yamlld"}
    manifest = {"baseIri": "https://w3c.github.io/yaml-ld/tests/", "sequence": [entry]}
    tests.joinpath("manifest.jsonld").write_text(json.dumps(manifest))
    tests.joinpath("yes.yamlld").write_text("a: yes")
    return folder


def test_addresses(tmp_path: Path) -> None:
    """Give each test the address that its page on the web site of the suite has."""
    addresses = dict(suite_tests(_write_suite(tmp_path)))
    assert addresses == {f"{_MANIFEST}#yes": "Yes"}


def test_description(tmp_path: Path) -> None:
    """Describe a failed test with its input."""
    failed = {"earl:test": f"{_MANIFEST}#yes", "earl:result": {"earl:outcome": "earl:failed"}}
    report = {"@context": {}, "@included": [], RESULTS_KEY: [failed]}
    suite = {"schema:codeRepository": {"@id": _REPOSITORY}, "schema:version": "abc"}
    describe_tests(report, _write_suite(tmp_path), suite)
    described = report["@included"][0]
    assert described["@id"] == f"{_MANIFEST}#yes"
    assert described["mf:action"]["@id"] == f"{_REPOSITORY}/blob/abc/tests/yes.yamlld"
