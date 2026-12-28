---
title: Run in a Docker container, 28 December 2026
icon: material/clipboard-text-outline
hide: [toc]
---

# :material-clipboard-text-outline: Run in a Docker container, 28 December 2026

The runs used:

- `earl.report` at `230ab7f`, with the change that runs PyLD in a [Docker container](/project/decisions/run-untrusted-implementations.md)
- PyLD at `c9a68bc`
- the JSON-LD API suite at `fd4f7eb`
- Docker 29.1.3 on Linux, x86-64

Run the commands in the root of the repository, with its virtual environment active.

## Same results as without a container

```sh
j pyld > report.json
```

```text
1258 passed, 26 skipped
```

The report has the same 1258 tests with the same outcomes as the [report from before the change](2026-12-27-repeated-run.md).
The container installed the dependencies of PyLD itself. The report now names the container image:

```sh
jq -r '.["@included"][0]["prov:used"][] | select(.["schema:name"] == "Container image") | .["schema:identifier"]' report.json
```

```text
ghcr.io/astral-sh/uv@sha256:c6596cb2d83b5631eadfed47fc0e764ff04410627982464a773739d93a8a23a6
```

The image also sets the Python version, CPython 3.13.18.

## What hostile code can reach

A clone of PyLD got a `tests/conftest.py` that tries to reach the user's machine, and shows the result:

```python
import os, socket

def attempt(action):
    try:
        action()
    except OSError as error:
        return type(error).__name__
    return "possible"

raise Exception({
    "variables": sorted(os.environ),
    "home folder": attempt(lambda: os.listdir("<home folder of the user>")),
    "Docker socket": attempt(lambda: os.stat("/var/run/docker.sock")),
    "write outside /tmp": attempt(lambda: open("/etc/x", "x")),
    "internet": attempt(lambda: socket.create_connection(("github.com", 443), 5)),
})
```

```sh
j pyld --implementation <path to the clone>
```

A second clone had a false token in `.git/config` and a false password in an ignored `.env` file. Its
`tests/conftest.py` searched the whole container for both.

| Attempt | Blocked |
|---|:---:|
| Read the home folder of the user | :white_check_mark:{ title="The folder does not exist in the container" } |
| Read the environment variables of the user | :white_check_mark:{ title="Only the variables of the image, uv and the runner were visible" } |
| Read the token in `.git/config` and the ignored `.env` file | :white_check_mark:{ title="The container gets neither of these files" } |
| Write outside `/tmp` in the container | :white_check_mark:{ title="The file system is read-only" } |
| Use the Docker socket | :white_check_mark:{ title="The socket does not exist in the container" } |
| Connect to the internet | :x:{ title="Allowed on purpose: tests may use the network" } |

## Failures

| Situation | Exit code | Result |
|---|---:|---|
| `expand` in PyLD returns an empty list | 1 | A report with 413 failed & 845 passed tests |
| The lock file of PyLD is damaged | 2 | No report |
| PyLD writes output without end | 1 | No report; the run stops at 100 MB |
| Docker is not installed, or does not answer | 1 | No report |
| Ctrl+C while the tests are busy | 130 | No report; the container is gone |

These runs did not use a Mac or a GitHub runner.
