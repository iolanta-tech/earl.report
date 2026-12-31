---
"@context": urn:earl-report:context:decision
$type: Decision
title: Build earl.report
status: decided
date: 2026-12-28
author: Anatoly Scherbakov
tags: [decision]
hide: [toc]
---

# Build earl.report

{{ adr_metadata(date, status) }}

## :material-text-box-outline: Context

A change to a [Resource Description Framework (RDF)](https://www.w3.org/TR/rdf12-concepts/) test suite can change which implementations pass. Specification maintainers need to see that effect before merging. Readers need published results in the [Evaluation and Report Language (EARL)](https://www.w3.org/TR/EARL10-Schema/) with enough information to reproduce the run.

## :material-arrow-decision-outline: Decision

<table data-adr-comparison markdown="1">
  <tr markdown="span">
    <th scope="col">Alternative</th>
    <th scope="col">Outcome</th>
    <th scope="col">Suite scope</th>
    <th scope="col">Changed suite execution</th>
    <th scope="col">Baseline comparison</th>
    <th scope="col">Containers</th>
    <th scope="col">EARL</th>
    <th scope="col">Reproduction</th>
  </tr>
  <tr markdown="span">
    <th scope="row" class="chosen">Build [earl.report](/index.md)</th>
    <td class="chosen">:white_check_mark: Chosen</td>
    <td class="chosen">RDF &amp; Linked Data profiles</td>
    <td class="chosen">Run registered implementations on suite changes</td>
    <td class="chosen">Same pinned implementations for both suite revisions</td>
    <td class="chosen">Required for untrusted implementations</td>
    <td class="chosen">Validated output</td>
    <td class="chosen">Immutable snapshots with pinned inputs</td>
  </tr>
  <tr markdown="span">
    <th scope="row" class="not-selected">Adapt [Bowtie](https://docs.bowtie.report/en/latest/)</th>
    <td class="not-selected">:material-minus-circle-outline: Not selected</td>
    <td class="not-selected">[:simple-json: JSON Schema](https://docs.bowtie.report/en/latest/cli/#suite)</td>
    <td class="not-selected">[Local checkouts or branches across implementations](https://docs.bowtie.report/en/latest/cli/#suite)</td>
    <td class="not-selected">[One suite input per run](https://docs.bowtie.report/en/latest/cli/#suite)</td>
    <td class="not-selected">Containers started from images have networking disabled [:fontawesome-brands-github: `_containers.py`](https://github.com/bowtie-json-schema/bowtie/blob/main/bowtie/_containers.py#L188-L207)</td>
    <td class="not-selected">:simple-json: JSON Lines [:fontawesome-brands-github: `_report.py`](https://github.com/bowtie-json-schema/bowtie/blob/main/bowtie/_report.py#L68-L76)</td>
    <td class="not-selected">Site collection records the downloaded suite commit [:fontawesome-brands-github: `_suite.py`](https://github.com/bowtie-json-schema/bowtie/blob/main/bowtie/_suite.py#L497-L532) and runner version [:fontawesome-brands-github: `_report.py`](https://github.com/bowtie-json-schema/bowtie/blob/main/bowtie/_report.py#L130-L149)</td>
  </tr>
  <tr markdown="span">
    <th scope="row" class="not-selected">Extend [:fontawesome-brands-github: `rubensworks/rdf-test-suite.js`](https://github.com/rubensworks/rdf-test-suite.js)</th>
    <td class="not-selected">:material-minus-circle-outline: Not selected</td>
    <td class="not-selected">[RDF &amp; SPARQL manifests](https://github.com/rubensworks/rdf-test-suite.js#supported-test-suites)</td>
    <td class="not-selected">[Manifest URL overrides for local tests](https://github.com/rubensworks/rdf-test-suite.js#map-urls-to-local-files)</td>
    <td class="not-selected">One engine and manifest per CLI run [:fontawesome-brands-github: `Runner.ts`](https://github.com/rubensworks/rdf-test-suite.js/blob/942a681a88d306e5a08c6307d5a56724240acccb/bin/Runner.ts#L52-L79)</td>
    <td class="not-selected">CLI loads the engine in its own process [:fontawesome-brands-github: `Runner.ts`](https://github.com/rubensworks/rdf-test-suite.js/blob/942a681a88d306e5a08c6307d5a56724240acccb/bin/Runner.ts#L52-L54)</td>
    <td class="not-selected">[EARL in Turtle](https://github.com/rubensworks/rdf-test-suite.js#earl-output)</td>
    <td class="not-selected">Report date and optional implementation version [:fontawesome-brands-github: `TestSuiteRunner.ts`](https://github.com/rubensworks/rdf-test-suite.js/blob/942a681a88d306e5a08c6307d5a56724240acccb/lib/TestSuiteRunner.ts#L263-L287)</td>
  </tr>
  <tr markdown="span">
    <th scope="row" class="not-selected">Adapt the VC JOSE/COSE suite [:fontawesome-brands-github: `w3c/vc-jose-cose-test-suite`](https://github.com/w3c/vc-jose-cose-test-suite)</th>
    <td class="not-selected">:material-minus-circle-outline: Not selected</td>
    <td class="not-selected">[Securing Verifiable Credentials with JOSE and COSE](https://www.w3.org/TR/vc-jose-cose/#abstract)</td>
    <td class="not-selected">[Checkout tests run against configured implementations](https://github.com/w3c/vc-jose-cose-test-suite#running-tests)</td>
    <td class="not-selected">Report workflow runs one suite checkout [:fontawesome-brands-github: `main.yml`](https://github.com/w3c/vc-jose-cose-test-suite/blob/main/.github/workflows/main.yml#L29-L57)</td>
    <td class="not-selected">:fontawesome-brands-docker: Docker Compose starts a container for each implementation test [:fontawesome-brands-github: `test-util.js`](https://github.com/w3c/vc-jose-cose-test-suite/blob/main/tests/test-util.js#L11-L22)</td>
    <td class="not-selected">:simple-json: JSON interoperability report and suite log [:fontawesome-brands-github: `package.json`](https://github.com/w3c/vc-jose-cose-test-suite/blob/main/package.json#L20-L23)</td>
    <td class="not-selected">Several implementation images use mutable `latest` tags [:fontawesome-brands-github: `compose.yml`](https://github.com/w3c/vc-jose-cose-test-suite/blob/main/implementations/compose.yml#L1-L14)</td>
  </tr>
  <tr markdown="span">
    <th scope="row" class="excl">Use [Can I VC?](https://canivc.com/) &amp; its existing suite workflows as-is</th>
    <td class="excl">:x: Existing suite scope falls short of the RDF service</td>
    <td class="excl hot">[Verifiable Credentials &amp; related suites](https://canivc.com/reports/)</td>
    <td class="excl">Rerun script dispatches six suites on `main`, excluding VC JOSE/COSE [:fontawesome-brands-github: `rerun-test-reports.sh`](https://github.com/w3c-oss/canivc/blob/main/scripts/rerun-test-reports.sh#L24-L82)</td>
    <td class="excl">[One local or published report per suite](https://github.com/w3c-oss/canivc#data-source)</td>
    <td class="excl">The [listed VC JOSE/COSE suite](https://canivc.com/reports/) has its own [container runner](https://github.com/w3c/vc-jose-cose-test-suite#docker-integration)</td>
    <td class="excl">Aggregates :simple-json: JSON reports [:fontawesome-brands-github: `results.js`](https://github.com/w3c-oss/canivc/blob/main/src/_data/results.js#L324-L344)</td>
    <td class="excl">Published reports resolve from URLs with a one-week cache [:fontawesome-brands-github: `results.js`](https://github.com/w3c-oss/canivc/blob/main/src/_data/results.js#L318-L329)</td>
  </tr>
</table>

The chosen row states requirements for the proposed service. Pinning implementations isolates suite changes from implementation changes. Each snapshot identifies the runner, profile, suite revisions and implementation artifacts. The reviewed paths do not establish either a paired suite comparison on pinned implementations or immutable snapshots of every run input.

A dedicated service gives the project control of cross-suite profiles and the evidence model. Adapting Bowtie would require new RDF operations in its validator protocol and a conversion to EARL. [:fontawesome-brands-github: `implementers.rst`](https://github.com/bowtie-json-schema/bowtie/blob/main/docs/implementers.rst)

## :material-arrow-right-bold-outline: Consequences

- The project owns the shared runner, implementation registry and report publication. Specification repositories can call the service from their pull requests.
- Untrusted code runs in [Docker containers](/project/decisions/run-untrusted-implementations.md). The supply-chain policy remains open.
- Public reports show demonstrated capabilities. An untested capability remains distinct from a failing test.
