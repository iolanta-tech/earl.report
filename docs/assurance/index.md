---
title: Assurance
icon: material/shield-check-outline
hide: [toc]
"@context":
  - urn:assurance:context
  - "@base": urn:earl-report:assurance

$id: "#argument"
$type: Argument
claims:
  - $id: urn:earl-report:goal
    evidence:
      - $id: "#manual-try"
        $type: Evidence
        statement: >-
          The reported results agree with the test run, and a reader can repeat the run from the versions that the report names.
        technique: techniques:manual-try
        results:
          - $type: [Artefact, TestResult]
            link: runs/2026-12-27-repeated-run/
            outcome: passed
            date: 2026-12-27
        doubts:
          - $type: Claim
            statement: The report omits skipped tests & cannot tell two tests with the same ID apart.
      - $id: "#fault-injection"
        $type: Evidence
        statement: >-
          The report shows a defect in an implementation, but it also blames the implementation when the network fails.
        technique: techniques:fault-injection
        results:
          - $type: [Artefact, TestResult]
            link: runs/2026-12-27-fault-injection/
            outcome: failed
            date: 2026-12-27
      - $id: "#linting"
        $type: Evidence
        statement: Two linters find no known bad patterns in the project's Python code.
        technique: techniques:linting
        results:
          - $type: [Artefact, TestResult]
            link: runs/2026-12-27-linting-and-types/
            outcome: passed
            date: 2026-12-27
      - $id: "#type-checking"
        $type: Evidence
        statement: The project's Python code uses each value as its declared type permits.
        technique: techniques:type-checking
        results:
          - $type: [Artefact, TestResult]
            link: runs/2026-12-27-linting-and-types/
            outcome: passed
            date: 2026-12-27
      - $id: "#configuration-checks"
        $type: Evidence
        statement: The strict MkDocs build accepts the site configuration & the Markdown links between pages.
        technique: techniques:configuration-checks
        results:
          - $type: [Artefact, TestResult]
            link: runs/2026-12-27-configuration-checks/
            outcome: passed
            date: 2026-12-27
      - $id: "#code-review"
        $type: Evidence
        statement: No review of the code that produces the reports is on record. An error in it could give wrong results unseen.
        technique: techniques:code-review
      - $id: "#end-to-end-tests"
        $type: Evidence
        statement: No automated test checks the reports, so a change can make them wrong unseen.
        technique: techniques:end-to-end-tests
      - $id: "#field-trial"
        $type: Evidence
        statement: No maintainer of a specification has used a report yet, so its value in real work is unknown.
        technique: techniques:field-trial
    doubts:
      - $type: Claim
        statement: No continuous integration repeats these checks, so a later change can break them unseen.
      - $type: Claim
        statement: Nothing checks that a report has the right terms & no missing fields, so an incomplete report stays unseen.
    assumptions:
      - $type: Assumption
        statement: The tests in the W3C suite are correct.
    not-planned:
      - $type: Justification
        statement: Unit tests are not wanted yet, because the runner is small & each run uses most of it.
---

# :material-shield-check-outline: Assurance

{% include 'grid.jinja' %}
