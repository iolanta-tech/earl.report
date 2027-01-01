"""Test `j compare` without its containers and its checkouts."""

import json
from collections.abc import Callable
from contextlib import nullcontext
from importlib import import_module
from pathlib import Path

import pytest
import typer

from jeeves import suite_runs
from jeeves.assertions import write_report
from jeeves.revisions import record_run
from jeeves.runner import Runner
from jeeves.runners import select_runners

_TEST = "https://w3c.github.io/json-ld-api/tests/expand-manifest#t0001"
_REPOSITORY = "https://github.com/x/y"


def _source(role: str, version: str) -> dict:
    return {"schema:name": role, "schema:codeRepository": {"@id": _REPOSITORY}, "schema:version": version}


def _fake_run(runner: Runner, _implementation: Path, version: Path) -> str:
    """Return a report whose only outcome is the name of the version; Sophia gives none for the second one."""
    if runner.label == "Sophia" and version.name == "failed":
        raise typer.Exit(1)
    report = write_report(_REPOSITORY, runner.label, [{"test": _TEST, "outcome": version.name}])
    record_run(report, [_source("Implementation", "123456789-dirty"), _source("Test suite", "0")])
    return json.dumps(report)


@pytest.fixture(name="run")
def _run(monkeypatch: pytest.MonkeyPatch) -> Callable[..., None]:
    versions = [Path("passed"), Path("failed")]
    # The command has the name of its module, and hides it in the package.
    module = import_module("jeeves.compare")
    monkeypatch.setattr(suite_runs, "run_suite", _fake_run)
    monkeypatch.setattr(module, "find_commits", lambda *_: ["a", "b"])
    monkeypatch.setattr(module, "checked_out", lambda *_: nullcontext(versions))
    monkeypatch.setattr(module, "find_suite", lambda *_: Path("suite"))
    monkeypatch.setattr(module, "clean_up_on_termination", lambda: None)
    monkeypatch.setattr("jeeves.runners.require_file", lambda *_: None)
    return module.compare


def test_result(run: Callable[..., None], capsys: pytest.CaptureFixture[str]) -> None:
    """A failed test is a result; the table names the tested commit."""
    run("json-ld-api", "a", "b", "pyld")
    written = capsys.readouterr().out
    assert f"| Test | PyLD [`1234567`]({_REPOSITORY}/commit/123456789) with uncommitted changes |" in written
    assert f"| [expand-manifest#t0001]({_TEST}) | passed → failed |" in written


def test_missing(run: Callable[..., None], capsys: pytest.CaptureFixture[str]) -> None:
    """Show the other implementations when one gives no report, and then fail."""
    with pytest.raises(typer.Exit):
        run("json-ld-api", "a", "b")
    written = capsys.readouterr().out
    assert "passed → failed | passed → failed | passed → failed |\n" in written
    assert written.endswith("\nNo results: Sophia\n")


@pytest.mark.parametrize(("specification", "implementation"), [
    ("json-ld-framing", "sophia-rs"),
    ("json-ld-api", "x"),
    ("x", None),
])
def test_not_tested(specification: str, implementation: str | None) -> None:
    """Refuse a pair that this project does not test."""
    with pytest.raises(typer.BadParameter):
        select_runners(specification, implementation)
