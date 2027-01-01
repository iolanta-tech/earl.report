"""Check how `j record` lists the tests of JSON-LD 1.0."""

import json
from pathlib import Path

import pytest
import sh
import typer

from jeeves import old_version
from jeeves.page import Source
from jeeves.suite_tests import old_version_tests
from tests.old_version_lists import read_lists

_BASE = "https://w3c.github.io/json-ld-api/tests/"
_OLD = "json-ld-1.0"
_NEW = "json-ld-1.1"
_OPTIONS = (
    ("#only-old", {"specVersion": _OLD}),
    ("#old-mode", {"specVersion": _NEW, "processingMode": _OLD}),
    ("#old-mode-any-version", {"processingMode": _OLD}),
    ("#new", {"specVersion": _NEW}),
    ("#new-mode", {"processingMode": _NEW}),
    ("#any-version", {"normative": False}),
)
_MANIFEST = f"{_BASE}manifest"
_OLD_TESTS = (f"{_MANIFEST}#only-old", f"{_MANIFEST}#old-mode", f"{_MANIFEST}#old-mode-any-version")


@pytest.fixture
def suite(tmp_path: Path) -> Path:
    """Return a suite with several combinations of the version and the mode, and a test without options."""
    tests = tmp_path / "json-ld-api" / "tests"
    tests.mkdir(parents=True)
    entries = [_entry(name, option=options) for name, options in _OPTIONS]
    entries.append(_entry("#no-options"))
    manifest = {"baseIri": _BASE, "sequence": entries}
    tests.joinpath("manifest.jsonld").write_text(json.dumps(manifest))
    return tests.parent


def _entry(name: str, **fields: object) -> dict:
    return {"@id": name, "name": name, **fields}


def _commit(suite: Path) -> Source:
    git = sh.git.bake("-c", "user.name=Test", "-c", "user.email=test@example.org", _cwd=str(suite))
    git("init", "--quiet")
    git("add", ".")
    git("commit", "--quiet", "--no-gpg-sign", "--message", "Add tests")
    commit = git("rev-parse", "HEAD", _tty_out=False).strip()
    return Source("Test suite", "https://github.com/w3c/json-ld-api", commit)


def test_selection(suite: Path) -> None:
    """Select a test by its version or its mode."""
    assert tuple(old_version_tests(suite)) == _OLD_TESTS


def test_list(suite: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Write a list that the query finds under the name of the suite and its commit."""
    source = _commit(suite)
    documentation = tmp_path / "docs"
    target = documentation / "json-ld-api" / f"{source.commit}.yamlld"
    target.parent.mkdir(parents=True)
    monkeypatch.setattr(old_version, "old_version_list", lambda *_: target)
    monkeypatch.setattr(old_version, "PROJECT", tmp_path)
    old_version.store_old_version_tests(source, suite)
    assert read_lists(documentation) == {f"json-ld-api/{source.commit}": set(_OLD_TESTS)}


def test_changed_suite(suite: Path) -> None:
    """Refuse to list the tests of a suite at another commit, or with changes."""
    source = _commit(suite)
    with pytest.raises(typer.BadParameter):
        old_version.store_old_version_tests(source._replace(commit="0" * 40), suite)
    suite.joinpath("tests", "manifest.jsonld").write_text("{}")
    with pytest.raises(typer.BadParameter):
        old_version.store_old_version_tests(source, suite)
