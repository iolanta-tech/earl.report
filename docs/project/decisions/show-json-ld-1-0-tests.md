---
"@context": urn:earl-report:context:decision
$type: Decision
title: Show the results of JSON-LD 1.0 tests in a group of their own
status: decided
date: 2027-01-01
author: Anatoly Scherbakov
prerequisite:
  title: Build earl.report
  url: /project/decisions/build-earl-report.md
tags: [decision]
hide: [toc]
---

# Show the results of JSON-LD 1.0 tests in a group of their own

{{ adr_metadata(date, status, prerequisite) }}

## :material-text-box-outline: Context

Before this decision, the bars of the [home page](/index.md) counted all tests of a suite. A test without a result counts as skipped. [:fontawesome-brands-github: `V-Sekai-fire/lean-yaml-ld`](https://github.com/V-Sekai-fire/lean-yaml-ld) (Lean YAML-LD) [supports only JSON-LD 1.1](https://github.com/V-Sekai-fire/lean-yaml-ld/blob/df1e64381f48edf9dc20822ce25e7bf4f3dc2c46/README.md?plain=1#L83). It passes every other [:simple-json: JSON-LD](https://json-ld.org/) [Framing](https://www.w3.org/TR/json-ld11-framing/) test, but its bar there showed 19 skipped tests, & that of [PyLD](/pyld/index.md) showed one.

### Which tests are about JSON-LD 1.0

Two options of a test name a version. [`specVersion`](https://github.com/w3c/json-ld-api/blob/fd4f7eb41f679fb73a54923143c473c3a1d06093/tests/vocab.ttl#L320-L328) is the version that the test applies to; without it, the test is valid for all versions. [`processingMode`](https://github.com/w3c/json-ld-api/blob/fd4f7eb41f679fb73a54923143c473c3a1d06093/tests/vocab.ttl#L205-L213) is the mode that the processor must run in; [without it, the mode is 1.1](https://github.com/w3c/json-ld-api/blob/fd4f7eb41f679fb73a54923143c473c3a1d06093/tests/vocab.ttl#L31-L32).

We counted the tests of [:fontawesome-brands-github: `w3c/json-ld-api`](https://github.com/w3c/json-ld-api) at `fd4f7eb` & [:fontawesome-brands-github: `w3c/json-ld-framing`](https://github.com/w3c/json-ld-framing) at `3bf782b`:

| `specVersion` | `processingMode` | API | Framing | Must a JSON-LD 1.1 processor pass? |
|---|---|--:|--:|---|
| 1.0 | | 26 | 1 | :x:{ title="No: the test applies only to JSON-LD 1.0" } |
| 1.1 | 1.0 | 25 | 5 | :question:{ title="Not stated clearly, see below" } |
| | 1.0 | 3 | 13 | :question:{ title="Not stated clearly, see below" } |
| 1.1 | | 748 | 67 | :white_check_mark:{ title="Yes, except tests of optional features" } |
| | | 482 | 6 | :white_check_mark:{ title="Yes: the test is valid for all versions" } |

No source says clearly for both suites if JSON-LD 1.1 requires 1.0 mode:

- The Framing suite says that passing the tests with `specVersion` 1.1 & 1.0 mode [is not required for JSON-LD 1.1](https://github.com/w3c/json-ld-framing/blob/3bf782ba9a40dd1b143435abe386d38df64f2b47/tests/README.md?plain=1#L43-L46). The API suite has no such sentence.
- The JSON-LD 1.1 API Recommendation says that an implementation in 1.0 mode [must produce the same results as its algorithms](https://www.w3.org/TR/json-ld11-api/#dom-jsonldoptions-processingmode). It does not say that each implementation must offer this mode.

### What the implementations do

In the newest stored reports, **no implementation runs a test with `specVersion` 1.0**. The difference comes only from the tests in 1.0 mode: 28 for API & 18 for Framing.

| Implementation | What it says about 1.0 | `specVersion` 1.0:<br>API, Framing | 1.0 mode:<br>API | 1.0 mode:<br>Framing |
|---|---|:-:|:-:|:-:|
| [PyLD](/pyld/index.md) | The library [has a 1.0 mode](https://github.com/digitalbazaar/pyld/blob/06315c2cd5105d114246e170f561cdcaedf5a5bb/lib/pyld/options.py#L37-L38); its tests [skip `specVersion` 1.0](https://github.com/digitalbazaar/pyld/blob/06315c2cd5105d114246e170f561cdcaedf5a5bb/tests/runtests.py#L964-L966) | All skipped | 28 passed | 18 passed |
| [jsonld.js](/jsonld-js/index.md) | [Aims to conform to 1.0 & 1.1](https://github.com/digitalbazaar/jsonld.js/blob/7a93609e475edeebef372ba17ae8e3508b4a324f/README.md?plain=1#L44-L61); its tests [skip `specVersion` 1.0](https://github.com/digitalbazaar/jsonld.js/blob/7a93609e475edeebef372ba17ae8e3508b4a324f/tests/test.js#L142-L144) | All skipped | 27 passed, 1 skipped | 18 passed |
| [Ruby JSON-LD](/ruby-json-ld/index.md) | [Has a 1.0 mode](https://github.com/ruby-rdf/json-ld/blob/fe7a963fcb3ffeadb906cef0e2acf6a81d51b872/lib/json/ld/api.rb#L48); its test program [skips `specVersion` 1.0](https://github.com/ruby-rdf/json-ld/blob/fe7a963fcb3ffeadb906cef0e2acf6a81d51b872/script/tc#L62-L65) | All skipped | 28 passed | 18 passed |
| [Sophia](/sophia-rs/index.md) | [Has a 1.0 mode](https://github.com/pchampin/sophia_rs/blob/2b5d8474b33b25e7cad46718764e3602599d4f93/jsonld/src/options.rs#L101-L108) | All skipped | 8 passed, 20 skipped | |
| [Lean YAML-LD](/lean-yaml-ld/index.md) | [No 1.0 mode](https://github.com/V-Sekai-fire/lean-yaml-ld/blob/df1e64381f48edf9dc20822ce25e7bf4f3dc2c46/README.md?plain=1#L83) | All skipped | 28 skipped | 18 skipped |

Ruby YAML-LD is not in the table, because the [YAML-LD](https://www.w3.org/TR/yaml-ld-10/) suite names no version. No test about 1.0 failed anywhere.

## :material-arrow-decision-outline: Decision

<table data-adr-comparison markdown="1">
  <tr markdown="span">
    <th scope="col">Alternative</th>
    <th scope="col">Who declares it</th>
    <th scope="col">What proves it</th>
    <th scope="col" title="Can an implementation not use it to hide failures?">Hides no failures</th>
    <th scope="col" title="Does it also work for optional features, such as HTML?">Fits optional features</th>
    <th scope="col">Pro</th>
    <th scope="col">Contra</th>
    <th scope="col">Decision</th>
  </tr>
  <tr markdown="span">
    <th scope="row" class="chosen">A. A group of their own, outside the bar of the home page</th>
    <td class="chosen">The test suite</td>
    <td class="chosen">The manifest of the suite, at the tested commit</td>
    <td class="chosen">:warning:{ title="One rule for all implementations, so none can choose what to hide. But the numbers in the tables do not show a failure in 1.0 mode." }</td>
    <td class="chosen">:white_check_mark:{ title="The API suite also marks HTML & other optional tests" }</td>
    <td class="chosen">Compares all implementations on the same tests</td>
    <td class="chosen">The home page loses the results of 1.0 mode: 28 API & 18 Framing tests, which three implementations pass almost completely</td>
    <td class="chosen">:white_check_mark: Chosen</td>
  </tr>
  <tr markdown="span">
    <th scope="row" class="not-selected">B. Columns of their own on the home page</th>
    <td class="not-selected">The test suite</td>
    <td class="not-selected">The manifest of the suite, at the tested commit</td>
    <td class="not-selected">:white_check_mark:{ title="One rule for all implementations; the home page shows all numbers" }</td>
    <td class="not-selected">:warning:{ title="Each optional feature adds a column" }</td>
    <td class="not-selected">Support for 1.0 shows at once</td>
    <td class="not-selected">Two more columns, where no implementation passes everything</td>
    <td class="not-selected">:material-minus-circle-outline: Not selected</td>
  </tr>
  <tr markdown="span">
    <th scope="row" class="not-selected">C. No reports: leave them out everywhere</th>
    <td class="not-selected">The test suite</td>
    <td class="not-selected">The manifest of the suite, at the tested commit</td>
    <td class="not-selected">:x:{ title="A failure in 1.0 mode would show nowhere" }</td>
    <td class="not-selected">:x:{ title="Results of optional features would show nowhere" }</td>
    <td class="not-selected">The simplest page</td>
    <td class="not-selected">Loses the results of the implementations that pass tests in 1.0 mode</td>
    <td class="not-selected">:material-minus-circle-outline: Not selected</td>
  </tr>
  <tr markdown="span">
    <th scope="row" class="not-selected">D. “Not claimed” instead of “skipped”, for each implementation that declares no support</th>
    <td class="not-selected">The implementation; we copy it to its page</td>
    <td class="not-selected">A link to its documentation</td>
    <td class="not-selected">:warning:{ title="An implementation could declare a feature unsupported after its tests fail. It is safe only if a test that ran keeps its result." }</td>
    <td class="not-selected">:white_check_mark:{ title="Any feature that the documentation names" }</td>
    <td class="not-selected">Tells “not supported” from “not run”</td>
    <td class="not-selected">Documentation & tests can disagree: jsonld.js [aims to conform to 1.0](https://github.com/digitalbazaar/jsonld.js/blob/7a93609e475edeebef372ba17ae8e3508b4a324f/README.md?plain=1#L44-L55), but [skips the tests](https://github.com/digitalbazaar/jsonld.js/blob/7a93609e475edeebef372ba17ae8e3508b4a324f/tests/test.js#L142-L144) with `specVersion` 1.0. We must keep each declaration up to date.</td>
    <td class="not-selected">:material-minus-circle-outline: Not selected</td>
  </tr>
  <tr markdown="span">
    <th scope="row" class="not-selected">E. The same bar, as before</th>
    <td class="not-selected">Nobody</td>
    <td class="not-selected"></td>
    <td class="not-selected">:white_check_mark:{ title="All tests count" }</td>
    <td class="not-selected">:x:{ title="An optional test that did not run counts as skipped" }</td>
    <td class="not-selected">Nothing to build</td>
    <td class="not-selected">A processor for only 1.1 looks incomplete</td>
    <td class="not-selected">:material-minus-circle-outline: Not selected</td>
  </tr>
</table>

A test belongs to the 1.0 group if its `specVersion` or its `processingMode` is 1.0. The home page & the tables of runs count all other tests. Each report page for API & Framing shows both groups, so we still measure compliance with 1.0, for backwards compatibility.

The name of each specification has its version: “JSON-LD 1.1 API”, “JSON-LD 1.1 Framing” & “YAML-LD 1.0”. So the head of each column says what its numbers are about.

- **Why not B:** it hides nothing, but each optional feature would add columns.
- **Why not D:** it needs a judgment about each implementation, & a declaration that can be wrong. The suite already gives the answer for 1.0.

`specVersion` alone is not enough: all implementations skip those tests, so the difference would stay. With both options, Lean YAML-LD equals PyLD in Framing. In API, it still shows the 17 tests that it skips for [other reasons](https://github.com/V-Sekai-fire/lean-yaml-ld/blob/df1e64381f48edf9dc20822ce25e7bf4f3dc2c46/README.md?plain=1#L84-L86):

| Tests | PyLD | Lean YAML-LD |
|---|---|---|
| API, all tests | 1258 passed, 26 skipped | 1213 passed, 71 skipped |
| API, without the 1.0 group | 1230 passed | 1213 passed, 17 skipped |
| API, 1.0 group | 28 passed, 26 skipped | 54 skipped |
| Framing, all tests | 91 passed, 1 skipped | 73 passed, 19 skipped |
| Framing, without the 1.0 group | 73 passed | 73 passed |
| Framing, 1.0 group | 18 passed, 1 skipped | 19 skipped |

D can be added to A later, to explain skipped tests of a feature that no suite marks.

### How other sites show it

- The [W3C JSON-LD report](https://w3c.github.io/json-ld-api/reports/) is like E. It shows a missing result as [`UNTESTED`](https://github.com/gkellogg/earl-report/blob/e532ebfafd424562d5ad0d1c2185bca001a1fa5d/lib/earl_report.rb#L416-L427), & its percentages [count all tests of a manifest](https://github.com/w3c/json-ld-api/blob/fd4f7eb41f679fb73a54923143c473c3a1d06093/reports/template.haml#L335-L341), also those of 1.0.
- The W3C [RDF tests](https://github.com/w3c/rdf-tests/blob/d50a26826f57e04c356d5c30f47fc03125d2a370/rdf/README.md?plain=1#L9) are like B: each version has a suite of its own.
- [Bowtie](https://bowtie.report/) is like B & D. A test harness [lists the versions of :simple-json: JSON Schema that it supports](https://github.com/bowtie-json-schema/bowtie/blob/546a81fecfedd572e71600ddc552de0612d6459b/docs/implementers.rst?plain=1#L399), & each version has its own results. For another version, the site [says “no” & the version](https://github.com/bowtie-json-schema/bowtie/blob/546a81fecfedd572e71600ddc552de0612d6459b/frontend/src/components/ComplianceChip.svelte#L13). But a skipped test of a supported version [lowers the percentage](https://github.com/bowtie-json-schema/bowtie/blob/546a81fecfedd572e71600ddc552de0612d6459b/bowtie/_report.py#L550-L556).
- [`toml-test`](https://github.com/toml-lang/toml-test/blob/96fd088448ec0f4d9f061c730ed7854399c46faf/README.md?plain=1#L239-L257) selects tests as A & B do: the suite lists the tests of each version of [TOML](https://toml.io/).

### What EARL says

The reports use the [Evaluation and Report Language (EARL)](https://www.w3.org/TR/EARL10-Schema/). [`earl:untested`](https://www.w3.org/TR/EARL10-Schema/#untested) means that the test has not been carried out. [`earl:inapplicable`](https://www.w3.org/TR/EARL10-Schema/#inapplicable) means that the test is not applicable to the subject. A run can prove that a test was not carried out. It cannot prove that a test is not applicable: that is a judgment about the implementation, so only D could use it. A, B, C & E keep `earl:untested`, & the stored reports stay valid.

## :material-arrow-right-bold-outline: Consequences

- The home page says that its table leaves out the 1.0 group.
- The results for API & Framing in the tables no longer count the 1.0 group. Those for YAML-LD stayed.
- An implementation that fails tests in 1.0 mode shows it on its report page, & in the changed results of the run where they start to fail.
- The site has no checkout of the suites. So the command that stores a report, [`j record`](https://github.com/iolanta-tech/earl.report/blob/main/jeeves/record.py), lists the 1.0 tests of each suite commit in `docs/<specification>/<suite commit>.yamlld`. It reads the suite & not the report, which the tested implementation could change.
- If the [JSON-LD Working Group](https://www.w3.org/groups/wg/json-ld/) says that JSON-LD 1.1 requires 1.0 mode, those tests return to the tables.
- The manifests can later give more groups, such as the 50 [HTML tests](https://github.com/w3c/json-ld-api/blob/fd4f7eb41f679fb73a54923143c473c3a1d06093/tests/vocab.ttl#L118-L125), which need an [optional feature](https://www.w3.org/TR/json-ld11-api/#html-content-algorithms).
- Such a group can be a part of a profile: see "Agree on the format of profiles" in the [roadmap](/project/roadmap.md). A group with no results is then [`not assessed`, which is not a failure](https://github.com/iolanta-tech/earl.report/blob/main/README.md#evidence-and-presentation).

### Implementation Steps

- [x] Read the version & the mode of each test from the suite at the commit of the report.
- [x] Count the two groups separately.
- [x] Name the version of each specification.
- [ ] Ask the Working Group if JSON-LD 1.1 requires the tests in 1.0 mode.
