---
title: Fault injection, 27 December 2026
icon: material/clipboard-text-outline
hide: [toc]
---

# :material-clipboard-text-outline: Fault injection, 27 December 2026

The runs used:

- `earl.report` at `db23c03`
- PyLD at `c9a68bc`
- the JSON-LD API suite at `fd4f7eb`

Run the commands in the root of the repository, with its virtual environment active.

## Defect in PyLD

In a copy of `implementations/pyld`, this line became the first statement of `JsonLdProcessor.flatten`
in `lib/pyld/jsonld.py`:

```python
raise RuntimeError('injected')
```

```sh
j pyld --implementation <path to the copy> > report.json
```

```text
60 failed, 1198 passed, 26 skipped
```

```sh
jq '[.subjectOf[]["earl:result"]["earl:outcome"]] | group_by(.) | map({(.[0]): length}) | add' report.json
```

```json
{"earl:failed":60,"earl:passed":1198}
```

The report shows as many failures as pytest: 55 flattening tests & 5 HTML tests. The command ended with exit code 1.

## No network

```sh
unshare -rn .venv/bin/j pyld > report.json
```

```text
2 failed, 1256 passed, 26 skipped
```

```sh
jq '[.subjectOf[]["earl:result"]["earl:outcome"]] | group_by(.) | map({(.[0]): length}) | add' report.json
```

```json
{"earl:failed":2,"earl:passed":1256}
```

PyLD had not changed. `remote-doc-manifest#t0001` & `#t0002` failed because they read their input from
`w3c.github.io`, and the report records them as `earl:failed`.
