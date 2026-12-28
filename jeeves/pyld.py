"""Run PyLD against the test suites of its specifications."""

from pathlib import Path

from jeeves.project import CAPTURE, IMPLEMENTATIONS, RUN_REPORTS
from jeeves.run_reports import write_reports
from jeeves.runner import Runner

_CHECKOUT = IMPLEMENTATIONS / "pyld"
# Pytest ends with 1 when some tests fail.
_SCRIPT = """
install_packages --no-default-groups --group test
PYTHONPATH=/tmp/capture uv run --no-sync python -m pytest -p pytest_results tests/test_manifests.py \\
    --tests=/tmp/specification/tests/manifest.jsonld >&2 || test $? -eq 1
"""
_RUNNER = Runner(
    label="PyLD",
    checkout=_CHECKOUT,
    test_runner=Path("tests", "test_manifests.py"),
    # Python 3.13.18 and uv 0.14.0, for x86-64 and ARM64.
    image="ghcr.io/astral-sh/uv@sha256:c6596cb2d83b5631eadfed47fc0e764ff04410627982464a773739d93a8a23a6",
    language="python",
    script=_SCRIPT,
    capture=CAPTURE / "pytest_results.py",
)


def pyld(
    specification: Path | None = None,
    implementation: Path = _CHECKOUT,
    output: Path = RUN_REPORTS,
    *,
    skip_stored: bool = False,
) -> None:
    """Run PyLD against its specifications, or against one checkout, and write an EARL report for each."""
    write_reports(_RUNNER, specification, implementation, output, skip_stored=skip_stored)
