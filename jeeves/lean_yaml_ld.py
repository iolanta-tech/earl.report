"""Run Lean YAML-LD, an implementation in Lean, against the test suites of its specifications."""

from pathlib import Path

from jeeves.project import IMPLEMENTATIONS, RUN_REPORTS
from jeeves.run_reports import write_reports
from jeeves.runner import Runner

_CHECKOUT = IMPLEMENTATIONS / "lean-yaml-ld"
RUNNER = Runner(
    label="Lean YAML-LD",
    checkout=_CHECKOUT,
    test_runner=Path("JsonLdSuite.lean"),
    # Python 3.14.11, for x86-64 and ARM64. No maintained image has Lean, so the script downloads it.
    image="docker.io/library/python@sha256:bc8edbf3f626229631e7e47125380d510ac0388948aba83a9bfa0da98d4452a8",
    language="lean",
)


def lean_yaml_ld(
    specification: Path | None = None,
    implementation: Path = _CHECKOUT,
    output: Path = RUN_REPORTS,
    *,
    skip_stored: bool = False,
) -> None:
    """Run Lean YAML-LD against its specifications, or against one checkout, and write an EARL report for each."""
    write_reports(RUNNER, specification, implementation, output, skip_stored=skip_stored)
