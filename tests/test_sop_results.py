"""Test which outcome a YAML-LD test gets from the exit code and the output of `sop`."""

import json
import os
import sys
from pathlib import Path

import pytest
import sh

from jeeves.project import CAPTURE

_BASE = "https://example.org/tests/"
# This program takes the place of `sop`. The name of the input is the exit code, and the file is the output.
_SOP = """#!/bin/sh
for argument; do
    case "$argument" in
        *.yamlld | *.nq) file="$argument" ;;
    esac
done
cat "$file"
exit "$(basename "$file" | cut --delimiter=. --fields=1)"
"""


def _write_suite(folder: Path, kind: str, source: str) -> None:
    """Write a suite with a test that expects the output `same`, and a test that Sophia does not support."""
    tests = [
        {"@id": "#t1", "@type": ["jld:ToRDFTest", kind], "input": source, "expect": "0.nq"},
        {"@id": "#t2", "@type": ["jld:ExpandTest", kind], "input": source},
    ]
    manifest = {"baseIri": _BASE, "sequence": tests}
    folder.joinpath("manifest.jsonld").write_text(json.dumps(manifest))
    folder.joinpath("0.nq").write_text("same")


def _run(folder: Path, kind: str, exit_code: int, output: str = "same") -> str:
    """Return the outcome of the only supported test."""
    _write_suite(folder, kind, f"{exit_code}.yamlld")
    folder.joinpath(f"{exit_code}.yamlld").write_text(output)
    program = folder / "sop"
    program.write_text(_SOP)
    program.chmod(0o700)
    written = folder / "written.json"
    environment = {**os.environ, "RESULTS": str(written)}
    sh.Command(sys.executable)(CAPTURE / "sop_results.py", program, folder, _env=environment)
    outcomes = json.loads(written.read_text())
    assert [outcome["test"] for outcome in outcomes] == [f"{_BASE}manifest#t1"]
    return outcomes[0]["outcome"]


@pytest.mark.parametrize(("kind", "exit_code", "output", "outcome"), [
    pytest.param("jld:PositiveEvaluationTest", 0, "same", "passed", id="expected output"),
    pytest.param("jld:PositiveEvaluationTest", 0, "other", "failed", id="other output"),
    pytest.param("jld:PositiveEvaluationTest", 1, "same", "failed", id="unexpected error"),
    pytest.param("jld:NegativeEvaluationTest", 1, "same", "passed", id="expected error"),
    pytest.param("jld:NegativeEvaluationTest", 0, "same", "failed", id="no error"),
    pytest.param("jld:NegativeEvaluationTest", 101, "same", "failed", id="crash"),
])
def test_outcome(tmp_path: Path, kind: str, exit_code: int, output: str, outcome: str) -> None:
    """A test that expects an error passes only if `sop` reports one."""
    assert _run(tmp_path, kind, exit_code, output) == outcome


def test_usage_error(tmp_path: Path) -> None:
    """The run stops if `sop` does not understand its options."""
    with pytest.raises(sh.ErrorReturnCode):
        _run(tmp_path, "jld:PositiveEvaluationTest", 2)
