---
title: Configuration checks, 27 December 2026
icon: material/clipboard-text-outline
hide: [toc]
---

# :material-clipboard-text-outline: Configuration checks, 27 December 2026

The run used `earl.report` at `db23c03`, with this assurance section added.

```sh
mkdocs build --strict
```

```text
INFO    -  Documentation built
```

The command ended with exit code 0. A broken Markdown link to a page or a heading
makes the build fail. The build does not check the "Evidence" links in the grid, because they are HTML.
