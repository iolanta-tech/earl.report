link_suite test-suites "json-ld-api json-ld-framing rdf-canon" manifest.jsonld
install_packages
# The test runner of jsonld.js also has tests of its own, which `--grep` leaves out.
failures=0
NODE_ENV=test EARL="$RESULTS" npx --no-install mocha --require /tmp/capture/mocha_results.cjs --delay --timeout 30000 \
    --check-leaks --reporter dot \
    --grep '^(jsonld\.js jsonld\.js common|Writing EARL report|cleanup) ' tests/test-node.js >&2 || failures=$?
node /tmp/capture/check_mocha_results.cjs "$failures"
