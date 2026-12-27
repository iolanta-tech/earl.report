---
title: Manual try, 27 December 2026
icon: material/clipboard-text-outline
hide: [toc]
---

# :material-clipboard-text-outline: Manual try, 27 December 2026

The runs used:

- `earl.report` at `db23c03`
- PyLD at `c9a68bc`
- the JSON-LD API suite at `fd4f7eb`

Run the commands in the root of the repository, with its virtual environment active.

## Normal run

```sh
j pyld > report.json
```

```text
1258 passed, 26 skipped
```

```sh
jq '[.subjectOf[]["earl:result"]["earl:outcome"]] | group_by(.) | map({(.[0]): length}) | add' report.json
```

```json
{"earl:passed":1258}
```

The report has as many passed assertions as pytest passed tests. A second run gave the same outcomes.

- The report does not mention the 26 skipped tests.
- Its 1258 assertions have 1257 different test IDs, because two suite tests share `expand-manifest#t0133`.

## Named revisions

```sh
jq '.["doap:release"]' report.json
```

```json
{"doap:name":"PyLD 4.0.0-dev","doap:revision":"4.0.0-dev","doap:created":"2026-12-27"}
```

A text search of the report found neither the PyLD commit, the suite revision nor the runner revision.
