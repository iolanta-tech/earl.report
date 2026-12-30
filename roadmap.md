# earl.report roadmap guide

This guide tells the `roadmap` skill how this project records its roadmap.

- **Data:** the frontmatter of [`docs/project/roadmap.md`](docs/project/roadmap.md). The goal is in
  [`docs/project/goal.yamlld`](docs/project/goal.yamlld). Query both with sparqld; [`sparqld.toml`](sparqld.toml)
  selects the `docs` directory.
- **Model:** the goal is a `pm:Goal` & each work item is a `pm:Task`. The status is `urn:roadmap:status:open`.
  When a task is done or cancelled, delete it & each `blockedBy` reference to it. Git keeps the history.
- **Relations:** `urn:earl-report:vocabulary:blocks` points from a blocker to the task that it blocks. In the data,
  write its reverse, `blockedBy`. `urn:earl-report:vocabulary:contributesTo` points from a last task to the goal.
- **Diagram query:** [`docs/queries/roadmap.rq`](docs/queries/roadmap.rq).
- **Next candidate query:** [`docs/queries/roadmap-items.rq`](docs/queries/roadmap-items.rq). A row with an empty
  `waits_for` is ready to start.
- **Refresh:** the roadmap has no external source.
