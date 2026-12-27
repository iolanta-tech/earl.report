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
  - $id: "#project"
    $type: Claim
    statement: earl.report gives readers conformance results that they can trust & repeat.
    evidence:
      - $id: "#manual-try"
        $type: Evidence
        statement: >-
          The reported results agree with the test run, but a reader cannot repeat a run, because the report does not name the versions that it used.
        technique: techniques:manual-try
        results:
          - $type: [Artefact, TestResult]
            link: runs/2026-12-27-manual-try/
            outcome: failed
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
        statement: Ruff finds no problems in the project's Python code.
        technique: techniques:linting
        results:
          - $type: [Artefact, TestResult]
            link: runs/2026-12-27-linting/
            outcome: passed
            date: 2026-12-27
        doubts:
          - $type: Claim
            statement: Ruff checks only for one banned import, so it does not see other defects.
      - $id: "#configuration-checks"
        $type: Evidence
        statement: The strict MkDocs build accepts the site configuration, pages & internal links.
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
    assumptions:
      - $type: Assumption
        statement: The tests in the W3C suite are correct.
    not-planned:
      - $type: Justification
        statement: Unit tests & type checking are not wanted yet, because the runner is one short function that starts another program.
---

# :material-shield-check-outline: Assurance

{% include 'grid.jinja' %}
