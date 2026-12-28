"""Run Sophia, a Rust toolkit for RDF, against the test suites of its specifications."""

from pathlib import Path

from jeeves.project import CAPTURE, IMPLEMENTATIONS, RUN_REPORTS
from jeeves.run_reports import write_reports
from jeeves.runner import Runner

_CHECKOUT = IMPLEMENTATIONS / "sophia-rs"
# Sophia has its test program in another repository. That program gets Sophia from the tested checkout.
_SCRIPT = r"""
git init --quiet /tmp/harness
cd /tmp/harness
git fetch --quiet --depth=1 https://github.com/pchampin/sophia_testing.git b633b97eec48a4f1f3749409c9b741bc425d184c
git checkout --quiet FETCH_HEAD
cp /tmp/capture/sophia_results.rs bin/src/earl_report.rs
install_packages --config 'patch.crates-io.sophia.path="/tmp/implementation/sophia"'
# If the versions differ, Cargo takes Sophia from crates.io.
if grep --after-context=2 '^name = "sophia' Cargo.lock | grep --quiet '^source'; then
    echo "The test program does not use the tested version of Sophia." >&2
    exit 2
fi
cat > /tmp/tests.yml <<'TESTS'
project: https://github.com/pchampin/sophia_rs
assertor: https://earl.report/
manifests:
  - https://w3c.github.io/json-ld-api/tests/toRdf-manifest.jsonld
  - https://w3c.github.io/json-ld-api/tests/fromRdf-manifest.jsonld
proxies:
  - ns: https://w3c.github.io/json-ld-api/
    path: /tmp/specification/
TESTS
export MESSAGES=/tmp/messages.txt
if ! target/debug/sophia-tests --config /tmp/tests.yml 2> "$MESSAGES"; then
    tail --lines=20 "$MESSAGES" >&2
    exit 2
fi
"""
_RUNNER = Runner(
    label="Sophia",
    checkout=_CHECKOUT,
    test_runner=Path("sophia", "Cargo.toml"),
    # Rust 1.100.1, for x86-64 and ARM64.
    image="docker.io/library/rust@sha256:d8efef4176c256ac3b3a94cb964ce570e37906df5a818b4e8a0993a886b5932f",
    language="rust",
    script=_SCRIPT,
    capture=CAPTURE / "sophia_results.rs",
)


def sophia_rs(
    specification: Path | None = None,
    implementation: Path = _CHECKOUT,
    output: Path = RUN_REPORTS,
    *,
    skip_stored: bool = False,
) -> None:
    """Run Sophia against its specifications, or against one checkout, and write an EARL report for each."""
    write_reports(_RUNNER, specification, implementation, output, skip_stored=skip_stored)
