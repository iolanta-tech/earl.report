# The test program recognizes the YAML-LD suite by the word `yaml` in the path of the manifest.
case "$SPECIFICATION" in
    json-ld-api | json-ld-framing | yaml-ld) ;;
    *)
        echo "The folder of the specification must have one of these names: json-ld-api json-ld-framing yaml-ld" >&2
        exit 2
        ;;
esac
suite="/tmp/suites/$SPECIFICATION"
mkdir /tmp/suites
ln -s /tmp/specification "$suite"
install_packages jsonld_suite
python3 /tmp/capture/lean_results.py .lake/build/bin/jsonld_suite "$suite/tests"
