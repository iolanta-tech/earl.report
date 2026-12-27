---
title: Repeated run, 27 December 2026
icon: material/clipboard-text-outline
hide: [toc]
---

# :material-clipboard-text-outline: Repeated run, 27 December 2026

The runs used:

- `earl.report` at `dbe52bd`, with the change that adds the revisions to the report
- PyLD at `c9a68bc`
- the JSON-LD API suite at `fd4f7eb`

Run the commands in the root of the repository, with its virtual environment active.

## Revisions in the report

```sh
j pyld > report.json
```

```text
1258 passed, 26 skipped
```

```sh
jq -r '.["@included"][0]["prov:used"][] | [.["schema:name"], .["schema:codeRepository"]["@id"], .["schema:version"]] | join(" ")' report.json
```

```text
Implementation https://github.com/digitalbazaar/pyld c9a68bc3a150504bb0d602a7e71d7ee82619e17b
Test suite https://github.com/w3c/json-ld-api fd4f7eb41f679fb73a54923143c473c3a1d06093
Runner https://github.com/iolanta-tech/earl.report dbe52bd43796c17cd4236c378cd041b3c952b04c-dirty
```

`-dirty` means that the source had uncommitted changes. Nobody can check out such a revision.

## Run repeated from the report

For this run, a separate clone held the change to the runner as a commit, so no revision was `-dirty`.
For each source in the report, a script then created a new directory, set the repository as its `origin`, fetched
the revision & checked it out. It ran `j pyld` there. PyLD and the suite came from GitHub, and the runner came
from the separate clone.

The new report had the same 1258 tests with the same outcomes, and it named the same repositories & revisions.

## Run repeated from GitHub

After the change to the runner was on GitHub as `dc6d6ae`, the same script fetched all three sources from the
repositories in the report. The new report again had the same 1258 tests with the same outcomes, and it named the
same repositories & revisions.

## Python version in the report

The runs above did not all use the same Python: the first runs used 3.13.9, and the repeated runs used 3.14.0. The
outcomes were the same, but the reports did not show the difference. A later change to the runner added the version:

```sh
jq -r '.["@included"][0]["prov:used"][0]["schema:runtimePlatform"]' report.json
```

```text
CPython 3.13.9
```

The same script then repeated a run of the changed runner twice. The runner came from a separate clone again.

| Python for the repeated run | Version in the new report | Outcomes |
|---|---|---|
| The version from the report, set with `UV_PYTHON=3.13.9` | CPython 3.13.9 | the same 1258 |
| The version that uv chose | CPython 3.14.0 | the same 1258 |

## Sources without a revision

`j pyld` stopped with exit code 2 and wrote no report when the implementation was:

- a directory that is not a Git checkout
- a directory inside another Git repository

## Remaining gaps

- The report does not mention the 26 skipped tests.
- Its 1258 assertions have 1257 different test IDs, because two suite tests share `expand-manifest#t0133`.
