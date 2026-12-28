"""Find the tests of a suite that an implementation did not run."""

import json
from collections import Counter
from collections.abc import Iterator
from datetime import UTC, datetime
from pathlib import Path
from types import MappingProxyType

from jeeves.shown import RESULTS_KEY

# This service found that a test did not run; the implementation did not say it.
_ASSERTOR = MappingProxyType({
    "@id": "https://earl.report/",
    "@type": ["earl:Assertor", "earl:Software"],
    "doap:name": "earl.report",
})


def add_skipped(report: dict, specification: Path) -> None:
    """Add an untested result for each test of the suite that the report leaves out."""
    assertions = report[RESULTS_KEY]
    # Two tests of a suite can have the same address.
    skipped = Counter(_suite_tests(specification / "tests"))
    skipped.subtract(str(assertion.get("earl:test")) for assertion in assertions)
    date = datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")
    # Tests with a result have the number zero.
    assertions.extend(_untested(test, date) for test in skipped.elements())


def _suite_tests(folder: Path) -> Iterator[str]:
    """Return the address of each test in the manifests of a suite."""
    for name in _sequence(folder / "manifest.jsonld"):
        path = folder / name
        manifest = json.loads(path.read_text())
        for entry in manifest["sequence"]:
            yield f"{manifest['baseIri']}{path.stem}{entry['@id']}"


def _sequence(path: Path) -> list[str]:
    return json.loads(path.read_text())["sequence"]


def _untested(test: str, date: str) -> dict:
    return {
        "@type": "earl:Assertion",
        "earl:assertedBy": dict(_ASSERTOR),
        "earl:mode": "earl:automatic",
        "earl:test": test,
        "earl:result": {"@type": "earl:TestResult", "dc:date": date, "earl:outcome": "earl:untested"},
    }
