# Other repositories have the test program of Sophia, and its command `sop`, which reads YAML-LD. Both programs get
# Sophia from the tested checkout.

# Build a commit of a program in the folder `/tmp/harness`: build_program REPOSITORY COMMIT SOURCE_OF_SOPHIA
build_program() {
    git init --quiet /tmp/harness
    cd /tmp/harness || exit
    git fetch --quiet --depth=1 "https://github.com/pchampin/$1.git" "$2"
    git checkout --quiet FETCH_HEAD
    if test "$1" = sophia_testing; then
        cp /tmp/capture/sophia_results.rs bin/src/earl_report.rs
    fi
    install_packages --config "patch.'$3'.sophia.path='/tmp/implementation/sophia'"
    # Cargo ignores a `patch` that it cannot use.
    if grep --after-context=2 '^name = "sophia' Cargo.lock | grep --quiet '^source'; then
        echo "The program does not use the tested version of Sophia." >&2
        exit 2
    fi
}

test_json_ld() {
    build_program sophia_testing b633b97eec48a4f1f3749409c9b741bc425d184c crates-io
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
}

test_yaml_ld() {
    build_program sophia-cli 7149a11b89852a95986fa6e8c35153b5e3292105 https://github.com/pchampin/sophia_rs.git
    python3 /tmp/capture/sop_results.py target/debug/sop /tmp/specification/tests
}

case "$SPECIFICATION" in
    json-ld-api) test_json_ld ;;
    yaml-ld) test_yaml_ld ;;
    *)
        echo "The folder of the specification must have one of these names: json-ld-api yaml-ld" >&2
        exit 2
        ;;
esac
