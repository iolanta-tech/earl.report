"""Run jsonld.js against the test suites of its specifications."""

from pathlib import Path

from jeeves.project import IMPLEMENTATIONS, RUN_REPORTS
from jeeves.run_reports import write_reports
from jeeves.runner import Runner

_CHECKOUT = IMPLEMENTATIONS / "jsonld-js"
RUNNER = Runner(
    label="jsonld.js",
    checkout=_CHECKOUT,
    test_runner=Path("tests", "test-node.js"),
    # Node.js 24.24.0 and npm 11.21.3, for x86-64 and ARM64.
    image="docker.io/library/node@sha256:57701ab7c5e907b8a28c043c4ae5dad66156fc2016bc05602f07d688cf2c0202",
    language="node",
)


def jsonld_js(
    specification: Path | None = None,
    implementation: Path = _CHECKOUT,
    output: Path = RUN_REPORTS,
    *,
    skip_stored: bool = False,
) -> None:
    """Run jsonld.js against its specifications, or against one checkout, and write an EARL report for each."""
    write_reports(RUNNER, specification, implementation, output, skip_stored=skip_stored)
