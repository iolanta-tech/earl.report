"""Run Ruby's YAML-LD implementation against the test suites of its specifications."""

from pathlib import Path

from jeeves.project import IMPLEMENTATIONS, RUN_REPORTS
from jeeves.ruby_json_ld import RUNNER as RUBY_JSON_LD
from jeeves.run_reports import write_reports

_CHECKOUT = IMPLEMENTATIONS / "ruby-yaml-ld"
# The test harness finds the suite in this folder next to its own repository.
_SCRIPT = r"""
ln -s /tmp/specification /tmp/w3c-yaml-ld
export BUNDLE_WITHOUT=debug GEM_HOME=/tmp/bundle
# `install_packages` needs a newer Bundler than the one that comes with this Ruby.
gem install bundler --version 4.0.20 --no-document >&2
install_packages
run_harness
"""
RUNNER = RUBY_JSON_LD._replace(
    label="Ruby YAML-LD",
    checkout=_CHECKOUT,
    # Ruby 3.3.14, for x86-64 and ARM64. This is the newest version in the tests of the implementation itself.
    # The packages from the time of the tested commit do not compile with Ruby 4.
    image="docker.io/library/ruby@sha256:8a8d748085995df984541049220191b95ee4cdf295dca02fef2dfaaeba4b3cd8",
    script=_SCRIPT,
)


def ruby_yaml_ld(
    specification: Path | None = None,
    implementation: Path = _CHECKOUT,
    output: Path = RUN_REPORTS,
    *,
    skip_stored: bool = False,
) -> None:
    """Run Ruby's YAML-LD against its specifications, or against one checkout, and write an EARL report for each."""
    write_reports(RUNNER, specification, implementation, output, skip_stored=skip_stored)
