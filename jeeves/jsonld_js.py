"""Run jsonld.js against the test suites of its specifications."""

from pathlib import Path

from jeeves.project import CAPTURE, IMPLEMENTATIONS, RUN_REPORTS
from jeeves.run_reports import write_reports
from jeeves.runner import Runner

_CHECKOUT = IMPLEMENTATIONS / "jsonld-js"
# The test runner of jsonld.js also has tests of its own, which `--grep` leaves out.
# The exit code of Mocha is the number of failed tests, 255 at most. The results must have the same number,
# because they omit a test that never ends.
_SCRIPT = r"""
link_suite test-suites "json-ld-api json-ld-framing rdf-canon" manifest.jsonld
install_packages
failures=0
NODE_ENV=test EARL="$RESULTS" npx --no-install mocha --require /tmp/capture/mocha_results.cjs --delay --timeout 30000 \
    --check-leaks --reporter dot \
    --grep '^(jsonld\.js jsonld\.js common|Writing EARL report|cleanup) ' tests/test-node.js >&2 || failures=$?
node - "$failures" <<'CHECK'
const failures = Number(process.argv[2]);
const reported = require(process.env.RESULTS).filter(({outcome}) => outcome === 'failed').length;
if(failures !== Math.min(reported, 255)) {
  console.error(`Mocha ended with ${failures}, but the results have ${reported} failed tests.`);
  process.exit(2);
}
CHECK
"""
_RUNNER = Runner(
    label="jsonld.js",
    checkout=_CHECKOUT,
    test_runner=Path("tests", "test-node.js"),
    # Node.js 24.24.0 and npm 11.21.3, for x86-64 and ARM64.
    image="docker.io/library/node@sha256:57701ab7c5e907b8a28c043c4ae5dad66156fc2016bc05602f07d688cf2c0202",
    language="node",
    script=_SCRIPT,
    capture=CAPTURE / "mocha_results.cjs",
)


def jsonld_js(
    specification: Path | None = None,
    implementation: Path = _CHECKOUT,
    output: Path = RUN_REPORTS,
    *,
    skip_stored: bool = False,
) -> None:
    """Run jsonld.js against its specifications, or against one checkout, and write an EARL report for each."""
    write_reports(_RUNNER, specification, implementation, output, skip_stored=skip_stored)
