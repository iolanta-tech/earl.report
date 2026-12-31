link_suite spec "json-ld-api json-ld-framing json-ld-star" "expand-manifest.jsonld compact-manifest.jsonld \
    flatten-manifest.jsonld fromRdf-manifest.jsonld html-manifest.jsonld remote-doc-manifest.jsonld \
    toRdf-manifest.jsonld frame-manifest.jsonld"
export BUNDLE_WITHOUT=debug
install_packages
run_harness
