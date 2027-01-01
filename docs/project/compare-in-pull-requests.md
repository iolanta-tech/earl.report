---
title: Compare implementations in pull requests
icon: material/source-pull
---

# :material-source-pull: Compare implementations in pull requests

The [:simple-githubactions: GitHub action](https://docs.github.com/en/actions) of earl.report is for repositories that contain the test suite of a specification. It tests [the implementations that earl.report knows](/index.md) with the suite before & after a pull request, & shows which results are different.

## :material-file-plus-outline: Add the workflow

Create the file `.github/workflows/compare-implementations.yml` in the repository of the specification:

```yaml
name: Compare implementations

on:
  pull_request:
    paths:
      - '.github/workflows/compare-implementations.yml'
      - 'tests/**'

permissions:
  contents: read

jobs:
  compare:
    runs-on: ubuntu-latest
    timeout-minutes: 60
    steps:
      - uses: iolanta-tech/earl.report@v1
        with:
          specification: yaml-ld
```

Change two values:

- **`specification`** is the name of a folder in [:fontawesome-brands-github: `specifications`](https://github.com/iolanta-tech/earl.report/tree/main/specifications). To add a specification, [open an issue](https://github.com/iolanta-tech/earl.report/issues).
- **`paths`** selects the files that change the results. Other pull requests do not start the comparison.

The implementations run in [:simple-docker: Docker](https://www.docker.com/) containers, so a self-hosted runner needs Docker.

The pull request that adds this file already runs the comparison. If it changes no tests, the summary says “Each test has the same result with both versions.”

## :material-table-eye: Read the results

Open the workflow run from the checks of the pull request. The tables are in its summary, below the graph of the jobs. [This run](https://github.com/w3c/yaml-ld/actions/runs/53127491169) shows five new tests.

!!! note "Sign in to GitHub"
    GitHub shows the summary only to signed-in users.

- The tables contain new tests, removed tests & tests with another result. They do not list a test that changed but has the same results.
- A failed test does not fail the run, because a new test can be right even if implementations fail it. The run fails if an implementation gives no results.
- A pull request from a fork can need the [approval of a maintainer](https://docs.github.com/en/actions/how-tos/manage-workflow-runs/approve-runs-from-forks) before it runs.

## :material-tag-outline: Select a version

The version of the action also selects the commits of the implementations.

- `@v1` is a tag that we move to newer commits of earl.report. You get these updates without a change in your file.
- A full commit hash never changes. GitHub [recommends it](https://docs.github.com/en/actions/reference/security/secure-use#using-third-party-actions) for repositories that do not use a [lockfile](https://docs.github.com/en/actions/concepts/security/workflow-dependency-lockfiles) for their workflows, & [:simple-dependabot: Dependabot](https://docs.github.com/en/code-security/how-tos/secure-your-supply-chain/secure-your-dependencies/auto-update-actions) can update it.
