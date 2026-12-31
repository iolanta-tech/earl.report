"""Run the YAML-LD tests that convert to RDF with `sop`, the command of Sophia, and write their results.

The other tests need algorithms that Sophia does not have. `sop` is the first argument, and the suite is the second one.
"""

import json
import os
import subprocess  # noqa: TID251 -- the container does not have the package `sh`
import sys
from collections.abc import Mapping
from pathlib import Path
from types import MappingProxyType

SOP = sys.argv[1]
SUITE = Path(sys.argv[2])
_PASSED = MappingProxyType({"outcome": "passed"})
# The report shows less than this.
_LIMIT = 50_000
# `sop` stops with this code after an error, and with others if it crashes or does not understand its options.
_ERROR = 1
_USAGE_ERROR = 2


def main() -> None:
    """Write the outcome of each test to `$RESULTS`."""
    manifest = json.loads((SUITE / "manifest.jsonld").read_text())
    base = manifest["baseIri"]
    outcomes = []
    for test in manifest["sequence"]:
        if "jld:ToRDFTest" in test["@type"]:
            address = f"{base}manifest{test['@id']}"
            outcomes.append({"test": address, **_run_test(base, test)})
    Path(os.environ["RESULTS"]).write_text(json.dumps(outcomes))


def _run_test(base: str, test: dict) -> Mapping[str, str]:
    """Return the outcome of a test, and the reason if it failed."""
    source = test["input"]
    run = _canonicalize(source, "--format=yaml-ld", f"--base={base}{source}")
    is_negative = "jld:NegativeEvaluationTest" in test["@type"]
    if run.returncode:
        # `sop` does not name the error of the specification, so each error is the expected one.
        is_passed = is_negative and run.returncode == _ERROR
        return _PASSED if is_passed else _failure("error", run.stderr)
    if not is_negative and run.stdout == _expected(test):
        return _PASSED
    return _failure("output", run.stdout)


def _expected(test: dict) -> str:
    run = _canonicalize(test["expect"], "--format=nquads")
    run.check_returncode()
    return run.stdout


def _canonicalize(name: str, *options: str) -> subprocess.CompletedProcess[str]:
    """Convert a file of the suite to canonical N-Quads: two datasets are isomorphic if these are equal."""
    command = [SOP, "parse", *options, str(SUITE / name), "!", "canonicalize"]
    run = subprocess.run(command, capture_output=True, text=True, check=False)
    if run.returncode == _USAGE_ERROR:
        # This is a mistake in the command, not an outcome of the test.
        sys.exit(run.stderr)
    return run


def _failure(reason: str, text: str) -> dict[str, str]:
    return {"outcome": "failed", reason: text[:_LIMIT]}


if __name__ == "__main__":
    main()
