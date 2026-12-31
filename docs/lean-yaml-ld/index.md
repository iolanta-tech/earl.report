---
"@context": urn:earl-report:context:implementation
$id: https://github.com/V-Sekai-fire/lean-yaml-ld
title: Lean YAML-LD
# `j lean-yaml-ld` runs the tests of these specifications. Their addresses are in `.gitmodules`.
testedAgainst:
  - https://github.com/w3c/json-ld-api
  - https://github.com/w3c/json-ld-framing
  - https://github.com/w3c/yaml-ld
icon: material/lambda
template: implementation.html
hide: [navigation, toc]
---

# :material-lambda: Lean YAML-LD

[:fontawesome-brands-github: `V-Sekai-fire/lean-yaml-ld`](https://github.com/V-Sekai-fire/lean-yaml-ld) is an implementation of [YAML-LD](https://www.w3.org/TR/yaml-ld-10/) & [:simple-json: JSON-LD](https://json-ld.org/) in [Lean](https://lean-lang.org/), a programming language & proof assistant.

This site runs the test program of the implementation, [:fontawesome-brands-github: `JsonLdSuite.lean`](https://github.com/V-Sekai-fire/lean-yaml-ld/blob/main/JsonLdSuite.lean). The program affects the results:

- The program [skips some tests](https://github.com/V-Sekai-fire/lean-yaml-ld#the-w3c-test-suites), such as those of JSON-LD 1.0 & of the YAML-LD Extended Profile.
- The program reports most errors of the YAML-LD reader as `loading document failed`, so a test that expects this error can pass with another one.
- The program ignores the order of JSON arrays, except in `@list`.
- The library does not read [:simple-html5: HTML](https://html.spec.whatwg.org/) or use the network. The program does both for it, so the HTML & remote document tests also test the program.
