"""Read the outcomes of tests from the output of `jsonld_suite`, the test program of Lean YAML-LD."""

import re
import sys
from itertools import repeat

from lean_suite import Test

# The report shows less than this.
_LIMIT = 50_000
_SUMMARY = re.compile(r"^(\d+) pass, (\d+) fail, (\d+) skipped$", re.MULTILINE)
_FAILURE = re.compile("^FAIL [^:]*: ", re.MULTILINE)
_OUTPUT = re.compile(r"^ got\s+(.*)\n want\s", re.MULTILINE | re.DOTALL)
_NO_ERROR = "got a result"
_NO_NETWORK = "(needs the network)"

type Outcome = dict[str, str]


def read_outcomes(test: Test, output: str) -> list[Outcome] | None:
    """Return an outcome for each test that passed or failed, or nothing if the program did not run to its end."""
    summary = _SUMMARY.search(output)
    if summary is None:
        return None
    passed, failed, skipped = map(int, summary.groups())
    if passed + failed + skipped != test.count:
        sys.exit(f"{test.address} must have {test.count} results, but the program wrote: {output}")
    if _NO_NETWORK in output:
        sys.exit(f"{test.address} could not get a document from the network.")
    failures = _read_failures(test, output)
    if len(failures) != failed:
        sys.exit(f"{test.address} must have {failed} failures, but the program wrote: {output}")
    failures.extend(repeat({"test": test.address, "outcome": "passed"}, passed))
    return failures


def failure(test: Test, reason: str, text: str) -> Outcome:
    """Return a failure with its reason: the `output` of the implementation, or an `error`."""
    return {"test": test.address, "outcome": "failed", reason: text[:_LIMIT]}


def _read_failures(test: Test, output: str) -> list[Outcome]:
    _, *texts = _FAILURE.split(output)
    return [_read_failure(test, text) for text in texts]


def _read_failure(test: Test, text: str) -> Outcome:
    """Return a failure with the output of the implementation, or with the message of the program."""
    shown = _OUTPUT.search(text)
    if shown:
        return failure(test, "output", shown[1])
    message = text.partition("\n")[0]
    return failure(test, "output" if message.endswith(_NO_ERROR) else "error", message)
