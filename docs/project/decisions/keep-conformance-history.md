---
"@context": urn:earl-report:context:decision
$type: Decision
title: Keep the report of each Dependabot update in the repository
status: decided
date: 2026-12-28
author: Anatoly Scherbakov
prerequisite:
  title: Run untrusted implementations in Docker containers
  url: /project/decisions/run-untrusted-implementations.md
tags: [decision]
---

# Keep the report of each Dependabot update in the repository

{{ adr_metadata(date, status, prerequisite) }}

## :material-text-box-outline: Context

Readers need the history of an implementation's compliance: reports in the [Evaluation and Report Language (EARL)](https://www.w3.org/TR/EARL10-Schema/) that stay published & name their exact inputs.

Before this decision, the workflow [:fontawesome-brands-github: `test-pyld.yml`](https://github.com/iolanta-tech/earl.report/blob/e6488f58c090a9f2d45df7eb798a8c538ae9602f/.github/workflows/test-pyld.yml) ran the commits pinned as [:simple-git: Git submodules](https://git-scm.com/book/en/v2/Git-Tools-Submodules) & kept each report only as a workflow artifact. The site showed none. [:simple-dependabot: Dependabot](https://docs.github.com/en/code-security/concepts/supply-chain-security/dependabot-version-updates) proposed new commits weekly. Its [update merged on 28 December 2026](https://github.com/iolanta-tech/earl.report/pull/2) moved [:fontawesome-brands-github: `digitalbazaar/pyld`](https://github.com/digitalbazaar/pyld) by 30 commits.

## :material-arrow-decision-outline: Decision

<table data-adr-comparison markdown="1">
  <tr markdown="span">
    <th scope="col">Alternative</th>
    <th scope="col" title="Does every upstream commit get a report?">Every commit</th>
    <th scope="col" title="Are reports kept, not deleted or expired?">Reports stay</th>
    <th scope="col" title="Does it work without a server or account outside GitHub?">GitHub only</th>
    <th scope="col">Pro</th>
    <th scope="col">Contra</th>
    <th scope="col">Decision</th>
  </tr>
  <tr markdown="span">
    <th scope="row" class="chosen">Each Dependabot update, reports in `main`</th>
    <td class="chosen">:warning:{ title="Only the newest commit at each update" }</td>
    <td class="chosen">:white_check_mark:{ title="Files in Git stay unless someone removes them" }</td>
    <td class="chosen">:white_check_mark:{ title="Dependabot, Actions and Git" }</td>
    <td class="chosen">No queue or poller; seven-day delay stays; one checkout</td>
    <td class="chosen">Skips commits (acceptable); a CI job can write to `main`</td>
    <td class="chosen">:white_check_mark: Chosen</td>
  </tr>
  <tr markdown="span">
    <th scope="row" class="not-selected">Hourly job polls every commit, reports in a `reports` branch</th>
    <td class="not-selected">:white_check_mark:{ title="By design; not built" }</td>
    <td class="not-selected">:white_check_mark:{ title="Files in Git stay unless someone rewrites the branch" }</td>
    <td class="not-selected">:white_check_mark:{ title="Actions and Git" }</td>
    <td class="not-selected"></td>
    <td class="not-selected">We write a queue; second checkout; no seven-day delay; ≈1400 runs a year</td>
    <td class="not-selected">:material-minus-circle-outline: Not selected</td>
  </tr>
  <tr markdown="span">
    <th scope="row" class="not-selected">Database or object storage outside GitHub</th>
    <td class="not-selected">:question:{ title="Depends on what starts the runs" }</td>
    <td class="not-selected">:warning:{ title="Only while we keep the account and the data" }</td>
    <td class="not-selected">:x:{ title="Needs an account and credentials outside GitHub" }</td>
    <td class="not-selected">Queries over all results; no repository growth</td>
    <td class="not-selected">Account, credentials & cost; a reader cannot clone the evidence</td>
    <td class="not-selected">:material-minus-circle-outline: Not selected</td>
  </tr>
  <tr markdown="span">
    <th scope="row" class="excl">:simple-githubactions: GitHub Actions artifacts only</th>
    <td class="excl">:warning:{ title="Only the commits that a workflow run tests" }</td>
    <td class="excl hot">[:x:{ title="Public repositories keep artifacts for 90 days at most" }](https://docs.github.com/en/organizations/managing-organization-settings/configuring-the-retention-period-for-github-actions-artifacts-and-logs-in-your-organization "Public repositories keep artifacts for 90 days at most")</td>
    <td class="excl">:white_check_mark:{ title="Part of GitHub" }</td>
    <td class="excl">Nothing to add</td>
    <td class="excl"></td>
    <td class="excl">:x: Reports expire</td>
  </tr>
</table>

Dependabot proposes the newest commit of each implementation & specification weekly, after the seven-day cooldown set in [:fontawesome-brands-github: `dependabot.yml`](https://github.com/iolanta-tech/earl.report/blob/main/.github/dependabot.yml). A maintainer merges it. Then:

<div class="diagram" style="--diagram-width: 680px" markdown>

```mermaid
flowchart LR
  DependabotUpdate["Dependabot update"] --> MergeUpdate["Merge"]
  MergeUpdate --> RunPair["Run in Docker"]
  RunPair --> CommitReport["Check & commit"]
  CommitReport --> PublishSite["Publish"]
```

</div>

- The push to `main` runs the tests with a read-only token. The command of an implementation, such as `j pyld`, runs every specification in the frontmatter of `docs/<implementation>/index.md`, so CI names none. With `--skip-stored`, it skips the commits that already have a report. A pull request tests them again, because it can change the runner.
- A separate job checks the report as untrusted data, commits it to `main` as `docs/<implementation>/<specification>/<implementation commit>/<suite commit>.md` & starts the publication of the site. That file is both the evidence & its page: the frontmatter is the EARL report as [YAML-LD](https://www.w3.org/community/reports/json-ld/CG-FINAL-yaml-ld-20231206/), rendered by `overrides/report.html`. For a new suite commit, the job also stores [the list of its JSON-LD 1.0 tests](/project/decisions/show-json-ld-1-0-tests.md).
- The site builds from those files with [SPARQL](https://www.w3.org/TR/sparql11-query/): the home page, Reports in the menu, shows a matrix of the latest run of each implementation (rows) against each specification (columns), & each implementation, specification & pair has a page with its history, such as [PyLD](/pyld/index.md). Both link to the report pages. Each report page ends with a Replay block: the exact commands for its commits.

Each report names the commit of this repository that ran it. That commit pins the inputs as submodules, so `git checkout` of it, with its submodules, repeats the run.

## :material-arrow-right-bold-outline: Consequences

- Dependabot opens one pull request for each submodule, so neighbouring reports normally differ in one input.
- Each pair of an implementation & a specification adds at most ≈100 reports a year: one for each weekly update of either.
- The test program of Sophia & its command `sop` are in repositories of their own, & `jeeves/shell/implementations/sophia-rs.sh` pins their commits. Dependabot does not update those commits. When Sophia gets a version that one of these programs does not accept, its runs fail until we change the commit.
- History starts with PyLD `c9a68bc`, [:fontawesome-brands-github: `digitalbazaar/jsonld.js`](https://github.com/digitalbazaar/jsonld.js) `7a93609`, [:fontawesome-brands-github: `ruby-rdf/json-ld`](https://github.com/ruby-rdf/json-ld) `fe7a963` & [:fontawesome-brands-github: `pchampin/sophia_rs`](https://github.com/pchampin/sophia_rs) `2b5d847`.
- Only runs on `main` are stored: a pull request run names GitHub's temporary merge commit as the runner version, which others may not find later.
- A push with `GITHUB_TOKEN` [starts no workflow](https://docs.github.com/en/actions/concepts/security/github_token), so the recording job starts the publication with `workflow_dispatch`.
- The recording job loads the page with [:fontawesome-brands-github: `iolanta-tech/sparqld`](https://github.com/iolanta-tech/sparqld), exactly as the site does. It accepts only expected vocabularies, test addresses, outcomes & source commits, & refuses data outside the page's own graph or about the project itself, & page keys such as `template`. It cannot detect a forged result.
- A later run does not replace a stored report. The tests run as written, so a test that fails because of a lost network connection is stored as a failed test. To run the tests again, delete the file in a commit: for the commits pinned now, that push to `main` starts the tests again. For older commits, re-run the workflow run of that time, which GitHub allows [for 30 days](https://docs.github.com/en/actions/how-tos/manage-workflow-runs/re-run-workflows-and-jobs). A re-run restores only reports that the workflow stored: the two of PyLD `c9a68bc` came from a CI run without a recording job, & Git history has them.
- A run without a usable report stores nothing & fails the workflow.
