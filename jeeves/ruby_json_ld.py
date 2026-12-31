"""Run Ruby's JSON-LD implementation against the test suites of its specifications."""

from pathlib import Path

from jeeves.project import IMPLEMENTATIONS, RUN_REPORTS
from jeeves.run_reports import write_reports
from jeeves.runner import Runner

_CHECKOUT = IMPLEMENTATIONS / "ruby-json-ld"
RUNNER = Runner(
    label="Ruby JSON-LD",
    checkout=_CHECKOUT,
    test_runner=Path("script", "tc"),
    # Ruby 4.0.10 and Bundler 4.0.20, for x86-64 and ARM64.
    image="docker.io/library/ruby@sha256:cac7ef0b451e3e19621bc7991f8dd0dd045f4ee57fe208ffbd2e23a9cfc38d49",
    language="ruby",
)


def ruby_json_ld(
    specification: Path | None = None,
    implementation: Path = _CHECKOUT,
    output: Path = RUN_REPORTS,
    *,
    skip_stored: bool = False,
) -> None:
    """Run Ruby's JSON-LD against its specifications, or against one checkout, and write an EARL report for each."""
    write_reports(RUNNER, specification, implementation, output, skip_stored=skip_stored)
