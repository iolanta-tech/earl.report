---
title: Reports
icon: material/clipboard-check-outline
hide: [toc]
---

# :material-clipboard-check-outline: Reports

:simple-dependabot: [Dependabot](https://docs.github.com/en/code-security/concepts/supply-chain-security/dependabot-version-updates) proposes a new commit of an implementation or a test suite, and the run follows when we accept it.

{{ report_history() }}

## Repeat a run

You need [:simple-git: Git](https://git-scm.com/), [:fontawesome-brands-docker: Docker](https://docs.docker.com/get-started/get-docker/) & [:simple-uv: uv](https://docs.astral.sh/uv/). Replace `COMMIT` with a commit from the **Run by** column: it selects the commits of the implementation & the test suite too.

```shell
git clone https://github.com/iolanta-tech/earl.report.git
cd earl.report
git checkout COMMIT
git submodule update --init
uv run j pyld --specification specifications/json-ld-api > report.json
```

For the Framing suite, use `specifications/json-ld-framing`.
