"""Run Ruby's JSON-LD implementation against the test suites of its specifications."""

from pathlib import Path

from jeeves.project import CAPTURE, IMPLEMENTATIONS, RUN_REPORTS
from jeeves.run_reports import write_reports
from jeeves.runner import Runner

_CHECKOUT = IMPLEMENTATIONS / "ruby-json-ld"
# The results must have the same numbers as the report that the test harness writes itself.
_SCRIPT = r"""
link_suite spec "json-ld-api json-ld-framing json-ld-star" "expand-manifest.jsonld compact-manifest.jsonld \
    flatten-manifest.jsonld fromRdf-manifest.jsonld html-manifest.jsonld remote-doc-manifest.jsonld \
    toRdf-manifest.jsonld frame-manifest.jsonld"
export BUNDLE_WITHOUT=debug
install_packages
bundle exec ruby -r/tmp/capture/tc_results.rb script/tc --earl --output /tmp/report.ttl >/dev/null
for outcome in passed failed; do
    expected=$(grep --count "earl:outcome earl:$outcome;" /tmp/report.ttl || true)
    reported=$(grep --only-matching "\"outcome\":\"$outcome\"" "$RESULTS" | wc -l)
    if test "$expected" -ne "$reported"; then
        echo "The harness has $expected results \"$outcome\", but this run has $reported." >&2
        exit 2
    fi
done
"""
_RUNNER = Runner(
    label="Ruby JSON-LD",
    checkout=_CHECKOUT,
    test_runner=Path("script", "tc"),
    # Ruby 4.0.10 and Bundler 4.0.20, for x86-64 and ARM64.
    image="docker.io/library/ruby@sha256:cac7ef0b451e3e19621bc7991f8dd0dd045f4ee57fe208ffbd2e23a9cfc38d49",
    language="ruby",
    script=_SCRIPT,
    capture=CAPTURE / "tc_results.rb",
)


def ruby_json_ld(
    specification: Path | None = None,
    implementation: Path = _CHECKOUT,
    output: Path = RUN_REPORTS,
    *,
    skip_stored: bool = False,
) -> None:
    """Run Ruby's JSON-LD against its specifications, or against one checkout, and write an EARL report for each."""
    write_reports(_RUNNER, specification, implementation, output, skip_stored=skip_stored)
