---
"@context": urn:earl-report:context:implementation
$id: https://github.com/ruby-rdf/json-ld
title: Ruby JSON-LD
# `j ruby-json-ld` runs the tests of these specifications. Their addresses are in `.gitmodules`.
testedAgainst:
  - https://github.com/w3c/json-ld-api
  - https://github.com/w3c/json-ld-framing
icon: material/language-ruby
template: implementation.html
hide: [navigation, toc]
---

# :material-language-ruby: Ruby JSON-LD

[:fontawesome-brands-github: `ruby-rdf/json-ld`](https://github.com/ruby-rdf/json-ld) is an implementation of [:simple-json: JSON-LD](https://json-ld.org/) in [:simple-ruby: Ruby](https://www.ruby-lang.org/).

The result of the test `toRdf te075` says less than the others: its [:fontawesome-brands-github: test harness](https://github.com/ruby-rdf/json-ld/blob/fe7a963fcb3ffeadb906cef0e2acf6a81d51b872/script/tc#L129-L130) reports it as passed for any output, with the comment "hard to test, but verified manually".
