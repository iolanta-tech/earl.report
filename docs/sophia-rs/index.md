---
"@context":
  title: http://www.w3.org/2000/01/rdf-schema#label
  icon: urn:earl-report:vocabulary:icon
  testedAgainst:
    "@id": urn:earl-report:vocabulary:testedAgainst
    "@type": "@id"
$id: https://github.com/pchampin/sophia_rs
title: Sophia
# `j sophia-rs` runs the tests of these specifications. Their addresses are in `.gitmodules`.
testedAgainst:
  - https://github.com/w3c/json-ld-api
  - https://github.com/w3c/yaml-ld
icon: material/language-rust
hide: [navigation, toc]
---

# :material-language-rust: Sophia

[:fontawesome-brands-github: `pchampin/sophia_rs`](https://github.com/pchampin/sophia_rs) is a toolkit for [RDF](https://www.w3.org/TR/rdf11-primer/) in [:fontawesome-brands-rust: Rust](https://www.rust-lang.org/). It converts [:simple-json: JSON-LD](https://json-ld.org/) to RDF & back, so it skips the tests of the other algorithms.

A test that expects an error passes with any error, because the runs do not compare error codes.

The test program for JSON-LD, [:fontawesome-brands-github: `pchampin/sophia_testing`](https://github.com/pchampin/sophia_testing), affects the results in two more ways:

- The program does not run the 16 `toRdf` tests that only check if Sophia accepts the input.
- The program compares the text of numbers in JSON, so it reports `1.23` as different from `1.23E0`. This site compares their values, & such a test passes.

The library does not read YAML-LD, but its command `sop` from [:fontawesome-brands-github: `pchampin/sophia-cli`](https://github.com/pchampin/sophia-cli) does. This site builds `sop` with the tested version of Sophia & runs the YAML-LD tests that convert to RDF.

{{ report_history(implementation='sophia-rs') }}
