"""Run each test of a suite with `jsonld_suite`, the test program of Lean YAML-LD, and write the results.

The program is the first argument, and the folder of the suite is the second one. The tests that the program skips get
no result.
"""

import json
import os
import subprocess  # noqa: TID251 -- the container does not have the package `sh`
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from lean_outcomes import Outcome, failure, read_outcomes
from lean_suite import Test, read_tests

PROGRAM = sys.argv[1]
SUITE = Path(sys.argv[2])
_SECONDS = 60
_USAGE_ERRORS = ("usage:", "no manifest", "bad manifest")


def main() -> None:
    """Write the outcome of each test to `$RESULTS`."""
    outcomes = []
    with ThreadPoolExecutor(os.cpu_count()) as pool:
        for group in pool.map(_run_test, read_tests(SUITE / "manifest.jsonld")):
            outcomes.extend(group)
    Path(os.environ["RESULTS"]).write_text(json.dumps(outcomes))


def _run_test(test: Test) -> list[Outcome]:
    """Return the outcomes of the tests with one name, in a process that can crash without the others."""
    try:
        run = _start(test)
    except subprocess.TimeoutExpired:
        return _stopped(test, f"The test did not end in {_SECONDS} seconds.")
    if run.stderr.startswith(_USAGE_ERRORS):
        # This is a mistake in the command, not an outcome of the test.
        sys.exit(run.stderr)
    outcomes = read_outcomes(test, run.stdout)
    if outcomes is None:
        return _stopped(test, run.stderr or f"The program stopped with code {run.returncode}.")
    return outcomes


def _stopped(test: Test, message: str) -> list[Outcome]:
    return [failure(test, "error", message) for _ in range(test.count)]


def _start(test: Test) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [PROGRAM, str(SUITE), str(test.manifest), test.name],
        env={**os.environ, "JSONLD_SHOW_SKIPS": "1"},
        capture_output=True,
        text=True,
        errors="replace",
        check=False,
        timeout=_SECONDS,
    )


if __name__ == "__main__":
    main()
