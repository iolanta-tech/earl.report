---
title: Linting & type checking, 27 December 2026
icon: material/clipboard-text-outline
hide: [toc]
---

# :material-clipboard-text-outline: Linting & type checking, 27 December 2026

The run used `earl.report` at `dc6d6ae`, with the change that adds these checks. The tools were Ruff 0.17.6,
wemake-python-styleguide 1.9.1 and ty 1.5.0.

Run the command in the root of the repository, with its virtual environment active.

```sh
j lint
```

```text
All checks passed!
All checks passed!
```

The two lines come from Ruff and ty. wemake-python-styleguide prints nothing when it finds nothing.

## Findings before the change

- wemake-python-styleguide reported 28 problems with the new `.flake8`, all about style or complexity.
- ty reported one problem: a commit that could be missing went to a function that needs one. The function was never
  called in that case.

The code no longer has these problems. One rule is off for `jeeves/__init__.py`: `WPS412`, because Jeeves finds the
commands through the imports in that file.

## Planted defects

`j lint` stops at the first tool that finds a problem. With one of these defects at a time, it ended with exit code 1:

| Defect | Reported by |
|---|---|
| `import subprocess` | Ruff |
| A function without declared types | Ruff |
| A number added to a text | ty |
| A variable with the name `value`, and a call to `print` | wemake-python-styleguide |

## Out of scope

These tools check the Python code, not the EARL report that it writes. A misspelled term in the report passes them.
