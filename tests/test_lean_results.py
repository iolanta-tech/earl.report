"""Test which outcome a test gets from the output of the test program of Lean YAML-LD."""

import json
import os
import sys
from collections.abc import Iterable
from pathlib import Path

import pytest
import sh

from jeeves.project import CAPTURE

type _Outcome = dict[str, str]

_NAMES = ("#t1",)
_BASE = "https://example.org/tests/"
# This program takes the place of `jsonld_suite`. The file `output` has its output, and `exit` has its exit code.
_PROGRAM = """#!/bin/sh
cat "$1/output"
exit "$(cat "$1/exit")"
"""


def _write_suite(folder: Path, names: Iterable[str]) -> None:
    tests = [{"@id": name} for name in names]
    manifest = {"baseIri": _BASE, "sequence": tests}
    folder.joinpath("manifest.jsonld").write_text(json.dumps({"sequence": ["expand-manifest.jsonld"]}))
    folder.joinpath("expand-manifest.jsonld").write_text(json.dumps(manifest))


def _run(
    folder: Path,
    output: str,
    exit_code: int = 0,
    names: Iterable[str] = _NAMES,
) -> list[_Outcome]:
    """Return the results of a suite that has tests with these names."""
    _write_suite(folder, names)
    folder.joinpath("output").write_text(output)
    folder.joinpath("exit").write_text(str(exit_code))
    program = folder / "jsonld_suite"
    program.write_text(_PROGRAM)
    program.chmod(0o700)
    written = folder / "written.json"
    environment = {**os.environ, "RESULTS": str(written)}
    sh.Command(sys.executable)(CAPTURE / "lean_results.py", program, folder, _env=environment)
    return json.loads(written.read_text())


def _failure(reason: str, text: str) -> dict[str, str]:
    return {"test": f"{_BASE}expand-manifest#t1", "outcome": "failed", reason: text}


@pytest.mark.parametrize(("output", "expected"), [
    pytest.param(
        "FAIL #t1: differs\n got  [1]\n want [2]\n0 pass, 1 fail, 0 skipped\n",
        _failure("output", "[1]"),
        id="other JSON",
    ),
    pytest.param(
        "FAIL #t1: differs\n got\n<a> <b> <c> .\n<a> <b> <d> .\n want\n\n0 pass, 1 fail, 0 skipped\n",
        _failure("output", "<a> <b> <c> .\n<a> <b> <d> ."),
        id="other quads",
    ),
    pytest.param(
        "FAIL #t1: error 'invalid IRI mapping'\n0 pass, 1 fail, 0 skipped\n",
        _failure("error", "error 'invalid IRI mapping'"),
        id="unexpected error",
    ),
    pytest.param(
        "FAIL #t1: want error 'x', got a result\n0 pass, 1 fail, 0 skipped\n",
        _failure("output", "want error 'x', got a result"),
        id="no error",
    ),
    pytest.param("", _failure("error", "The program stopped with code 1."), id="crash"),
])
def test_failure(tmp_path: Path, output: str, expected: dict[str, str]) -> None:
    """A failed test has the output of the implementation, or its error."""
    assert _run(tmp_path, output, 1) == [expected]


@pytest.mark.parametrize(("output", "count"), [
    pytest.param("2 pass, 0 fail, 0 skipped\n", 2, id="passed"),
    pytest.param("SKIP #t1 (option)\n1 pass, 0 fail, 1 skipped\n", 1, id="skipped"),
])
def test_same_name(tmp_path: Path, output: str, count: int) -> None:
    """Each test with the same name has a result, unless the program skipped it."""
    outcomes = _run(tmp_path, output, names=("#t1", "#t1"))
    assert [outcome["outcome"] for outcome in outcomes] == ["passed" for _ in range(count)]


def test_failures_with_same_name(tmp_path: Path) -> None:
    """Each failure with the same name has only its own output."""
    failures = "FAIL #t1: differs\n got  [1]\n want [9]\nFAIL #t1: differs\n got  [2]\n want [9]\n"
    outcomes = _run(tmp_path, f"{failures}0 pass, 2 fail, 0 skipped\n", 1, ("#t1", "#t1"))
    assert outcomes == [_failure("output", "[1]"), _failure("output", "[2]")]


@pytest.mark.parametrize("output", [
    pytest.param("0 pass, 0 fail, 0 skipped\n", id="missing result"),
    pytest.param("SKIP #t1 (needs the network)\n0 pass, 0 fail, 1 skipped\n", id="no network"),
])
def test_incomplete_run(tmp_path: Path, output: str) -> None:
    """The run stops if it cannot give each test its true result."""
    with pytest.raises(sh.ErrorReturnCode):
        _run(tmp_path, output)
