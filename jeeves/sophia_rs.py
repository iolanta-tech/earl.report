"""Run Sophia, a Rust toolkit for RDF, against the test suites of its specifications."""

from pathlib import Path

from jeeves.project import IMPLEMENTATIONS, RUN_REPORTS
from jeeves.run_reports import write_reports
from jeeves.runner import Runner

_CHECKOUT = IMPLEMENTATIONS / "sophia-rs"
RUNNER = Runner(
    label="Sophia",
    checkout=_CHECKOUT,
    test_runner=Path("sophia", "Cargo.toml"),
    # Rust 1.100.1, for x86-64 and ARM64.
    image="docker.io/library/rust@sha256:d8efef4176c256ac3b3a94cb964ce570e37906df5a818b4e8a0993a886b5932f",
    language="rust",
)


def sophia_rs(
    specification: Path | None = None,
    implementation: Path = _CHECKOUT,
    output: Path = RUN_REPORTS,
    *,
    skip_stored: bool = False,
) -> None:
    """Run Sophia against its specifications, or against one checkout, and write an EARL report for each."""
    write_reports(RUNNER, specification, implementation, output, skip_stored=skip_stored)
