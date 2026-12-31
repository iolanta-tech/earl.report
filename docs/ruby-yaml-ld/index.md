---
"@context":
  title: http://www.w3.org/2000/01/rdf-schema#label
  icon: urn:earl-report:vocabulary:icon
  testedAgainst:
    "@id": urn:earl-report:vocabulary:testedAgainst
    "@type": "@id"
$id: https://github.com/ruby-rdf/yaml-ld
title: Ruby YAML-LD
# `j ruby-yaml-ld` runs the tests of this specification. Its address is in `.gitmodules`.
testedAgainst:
  - https://github.com/w3c/yaml-ld
icon: material/language-ruby
hide: [navigation, toc]
---

# :material-language-ruby: Ruby YAML-LD

[:fontawesome-brands-github: `ruby-rdf/yaml-ld`](https://github.com/ruby-rdf/yaml-ld) is an implementation of [YAML-LD](https://www.w3.org/TR/yaml-ld-10/) in [:simple-ruby: Ruby](https://www.ruby-lang.org/). It uses [Ruby JSON-LD](../ruby-json-ld/index.md) to process the data.

{{ report_history(implementation='ruby-yaml-ld') }}
