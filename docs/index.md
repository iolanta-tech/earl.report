---
title: Reports
hide: [navigation, toc]
icon: material/clipboard-check-outline
---

# earl.report

**Goal:** {{ stored_sparql('docs/queries/goal.rq').rows[0].goal }}

{{ report_matrix() }}

Select a result to see its exact versions & the commands that replay it.

The reports are in the [Evaluation and Report Language (EARL)](https://www.w3.org/TR/EARL10-Schema/). [Read why we build this service](project/decisions/build-earl-report.md).
