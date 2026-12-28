"""Run jsonld.js against the test suites of its specifications."""

from pathlib import Path

from jeeves.project import CAPTURE, IMPLEMENTATIONS, RUN_REPORTS
from jeeves.run_reports import write_reports
from jeeves.suite import Runner

_CHECKOUT = IMPLEMENTATIONS / "jsonld-js"
# jsonld.js has no lock file, so npm selects the packages that existed on the date of the tested commit.
# Its test runner finds a suite by the name of its folder, and also has tests of its own, which `--grep` leaves out.
# It does not start without all of its suites, so the others get an empty manifest.
# The exit code of Mocha is the number of failed tests, 255 at most. The report must have the same number,
# because it omits a test that never ends.
# The report has milliseconds in its dates, which are always zero.
_SCRIPT = r"""
set -eu
case "$SPECIFICATION" in
    json-ld-api|json-ld-framing) ;;
    *) echo "The folder of the specification must be json-ld-api or json-ld-framing." >&2; exit 2 ;;
esac
tar --extract --no-same-owner --directory=/tmp
cd /tmp/implementation
npm install --before="$COMMIT_DATE" --ignore-scripts --no-audit --no-fund --loglevel=error >&2
for suite in json-ld-api json-ld-framing rdf-canon; do
    mkdir -p "test-suites/$suite/tests"
    echo '{"@type": "mf:Manifest", "name": "Not in this run"}' > "test-suites/$suite/tests/manifest.jsonld"
done
rm -r "test-suites/$SPECIFICATION"
ln -s /tmp/specification "test-suites/$SPECIFICATION"
node --print '`Node.js ${process.versions.node}`'
printf "%s" "$CAPTURE" > /tmp/capture.cjs
failures=0
NODE_ENV=test EARL=/tmp/report.jsonld TEST_ENV=version npx --no-install mocha --require /tmp/capture.cjs --delay --timeout 30000 \
    --check-leaks --reporter dot \
    --grep '^(jsonld\.js jsonld\.js common|Writing EARL report|cleanup) ' tests/test-node.js >&2 || failures=$?
test -f /tmp/report.jsonld || exit 2
reported=$(grep --count '"earl:outcome": "earl:failed"' /tmp/report.jsonld || true)
if test "$failures" -ne "$((reported > 255 ? 255 : reported))"; then
    echo "Mocha ended with $failures, but the report has $reported failed tests." >&2
    exit 2
fi
sed -E 's/("dc:date": "[^".]+)\.000Z"/\1Z"/' /tmp/report.jsonld
test "$failures" -eq 0
"""
_RUNNER = Runner(
    label="jsonld.js",
    checkout=_CHECKOUT,
    test_runner=Path("tests", "test-node.js"),
    # Node.js 24.24.0 and npm 11.21.3, for x86-64 and ARM64.
    image="docker.io/library/node@sha256:57701ab7c5e907b8a28c043c4ae5dad66156fc2016bc05602f07d688cf2c0202",
    script=_SCRIPT,
    variables={},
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
