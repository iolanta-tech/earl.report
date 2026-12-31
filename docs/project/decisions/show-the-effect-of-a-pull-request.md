---
"@context": urn:earl-report:context:decision
$type: Decision
title: Show pull request authors the changed test results in …
status: undecided
date: 2026-12-31
author: Anatoly Scherbakov
prerequisite:
  title: Run untrusted implementations in Docker containers
  url: /project/decisions/run-untrusted-implementations.md
tags: [decision]
hide: [toc]
---

# Show pull request authors the changed test results in …

{{ adr_metadata(date, status, prerequisite) }}

## :material-text-box-outline: Context

A change to a test suite can change conformance results, & it arrives as a pull request. The command [`j compare`](https://github.com/iolanta-tech/earl.report/blob/main/README.md#compare-two-versions-of-a-test-suite) runs two versions of a test suite on the same implementations & prints Markdown tables of the changed, new & removed tests, but only on our machines. The main audience of these tables is the authors of test suites, such as those of [:fontawesome-brands-github: `w3c/yaml-ld`](https://github.com/w3c/yaml-ld), the [YAML-LD](https://www.w3.org/TR/yaml-ld-10/) suite.

A [`pull_request`](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows#workflows-in-forked-repositories) run from a fork gets a read-only token & no secrets, so it cannot post a comment. Contributors without write access to a repository use forks.

One comparison of `w3c/json-ld-api` with four implementations takes ≈4 minutes on our machine; we have not measured it on a GitHub runner.

On 31 December 2026 we compared, on our machine, the suite before & after [https://github.com/w3c/yaml-ld/pull/271](https://github.com/w3c/yaml-ld/pull/271), which adds five tests. "Before" was commit `64e6203`.

With [:fontawesome-brands-github: `ruby-rdf/yaml-ld`](https://github.com/ruby-rdf/yaml-ld) (Ruby YAML-LD) at `55c8c6e`, no other result changed, & three runs of the version before the change gave identical results:

| New test | Result |
|----------|:------:|
| `#cir-collection-core-1-positive` | :white_check_mark:{ title="Passed" } |
| `#cir-collection-other-1-negative` | :x:{ title="Failed" } |
| `#cir-collection-other-2-negative` | :x:{ title="Failed" } |
| `#cir-collection-other-3-negative` | :x:{ title="Failed" } |
| `#cir-collection-other-4-negative` | :x:{ title="Failed" } |

[:fontawesome-brands-github: `digitalbazaar/pyld`](https://github.com/digitalbazaar/pyld) (PyLD) has its YAML-LD support still in open pull requests, starting with [https://github.com/digitalbazaar/pyld/pull/299](https://github.com/digitalbazaar/pyld/pull/299), so earl.report does not test PyLD against YAML-LD yet.

### Proposed for exclusion

D, a pull request comment from [`pull_request_target`](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows#pull_request_target): one workflow file, & the comment shows in pull requests, also from forks. But the workflow that runs the tests has a write token, & GitHub [warns against running pull request code there](https://docs.github.com/en/actions/reference/security/secure-use#mitigating-the-risks-of-untrusted-code-checkout).

## :material-arrow-decision-outline: Decision

=== ":question: A. Job summary"

    A [reusable workflow](https://docs.github.com/en/actions/how-tos/reuse-automations/reuse-workflows) in earl.report writes the table into the job summary, & a workflow file in the other repository calls it.

    **This is the recommendation.** It needs only `contents: read`, so a run from a fork still shows the table, & the other repository adds only one 10-line workflow file.

    <div class="grid" markdown>
    <div markdown>
    #### Pro

    - One place to maintain
    - The workflow can [check out earl.report at its own commit](https://docs.github.com/en/actions/reference/workflows-and-actions/contexts#job-context)
    - The summary renders [GitHub Markdown, up to 1 MiB for a step](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-commands#step-isolation-and-limits)
    </div>

    <div markdown>
    #### Contra

    - The author must open the workflow run to see the table
    - A run for a pull request from a fork [may require a maintainer's approval](https://docs.github.com/en/actions/how-tos/manage-workflow-runs/approve-runs-from-forks)
    </div>
    </div>

    #### Consequences

    - The workflow run fails only if it produces no report.
    - If authors miss the summary, B can be added later.
    - Each calling repository [pins a commit](https://docs.github.com/en/actions/how-tos/reuse-automations/reuse-workflows#calling-a-reusable-workflow) of earl.report. It gets a new version only through [:simple-dependabot: Dependabot](https://docs.github.com/en/code-security/concepts/supply-chain-security/dependabot-version-updates) or a manual update.

    Proposed file `.github/workflows/compare.yml` for `w3c/yaml-ld`, where `name` is the value of `--specification` of `j compare`:

    ```yaml
    on: pull_request

    permissions:
      contents: read

    jobs:
      compare:
        uses: iolanta-tech/earl.report/.github/workflows/compare.yml@<commit>
        with:
          name: yaml-ld
    ```

    #### Implementation Steps

    - [ ] Add the reusable workflow. "After" is GitHub's merge commit of the pull request & "before" is its first parent; commits come from the calling repository.
    - [ ] Try it in a fork of `w3c/yaml-ld` that we own, with the changes of [https://github.com/w3c/yaml-ld/pull/271](https://github.com/w3c/yaml-ld/pull/271): the table must show the five results above & no other test.
    - [ ] Open a draft pull request that adds the workflow file to `w3c/yaml-ld`. Open it from a fork, to check the fork case. The [JSON-LD Working Group](https://www.w3.org/groups/wg/json-ld/) decides. We infer from GitHub's [workflow triggers](https://docs.github.com/en/actions/concepts/workflows-and-actions/workflows#workflow-triggers) that the draft shows its own result before any merge, because a `pull_request` run uses the workflow file of the pull request.
    - [ ] Do the same for `w3c/json-ld-api`, with its four implementations; its maintainers decide. This is the repository for the [roadmap](/project/roadmap.md) task "Show authors the effect of a suite change before they merge it".

=== ":question: B. Comment from a second workflow"

    A first workflow makes the table, & a second one, started by [`workflow_run`](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows#workflow_run), posts it as a pull request comment.

    <div class="grid" markdown>
    <div markdown>
    #### Pro

    - The author sees the table in the pull request, also from a fork
    - The first workflow only reads, so tested code never runs with a write token
    </div>

    <div markdown>
    #### Contra

    - The second workflow has a write token
    - A run for a pull request from a fork [may require a maintainer's approval](https://docs.github.com/en/actions/how-tos/manage-workflow-runs/approve-runs-from-forks)
    </div>
    </div>

    #### Consequences

    - The workflow run fails only if it produces no report.
    - Each repository keeps two workflow files.
    - It can be tested only [after it is on the default branch](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows#workflow_run).
    - The workflow that comments must [validate the table as untrusted input](https://docs.github.com/en/actions/reference/security/secure-use#mitigating-the-risks-of-untrusted-code-checkout).

=== ":question: C. Comment from an earl.report service"

    An earl.report service watches other repositories & comments on their pull requests.

    <div class="grid" markdown>
    <div markdown>
    #### Pro

    - The other repositories change nothing, neither to start nor to get a new version
    </div>

    <div markdown>
    #### Contra

    - Its credentials can write to pull requests of other repositories
    </div>
    </div>

    #### Consequences

    - We run & secure a server or poller, & the app or account that comments.

## :material-arrow-right-bold-outline: Consequences of every alternative

- Failed tests only appear in the report & never block a merge: a test change can be right even if implementations fail it.
- A test program that gives random results makes the comparison wrong, so each new implementation must first give the same results in repeated runs.

#### Implementation Steps

- [x] Add the YAML-LD suite & Ruby YAML-LD to earl.report. This suite has all tests in one manifest, while the JSON-LD suites have a list of manifests. Ruby gives the tests other addresses than the suite does, so the reports must translate them.
- [ ] Test PyLD against the YAML-LD suite when its support is merged.
