---
"@context": urn:earl-report:context:decision
$type: Decision
title: Show pull request authors the changed test results in the job summary
status: decided
date: 2027-01-01
author: Anatoly Scherbakov
prerequisite:
  title: Run untrusted implementations in Docker containers
  url: /project/decisions/run-untrusted-implementations.md
tags: [decision]
hide: [toc]
---

# Show pull request authors the changed test results in the job summary

{{ adr_metadata(date, status, prerequisite) }}

## :material-text-box-outline: Context

A change to a test suite can change conformance results, & it arrives as a pull request. The command [`j compare`](https://github.com/iolanta-tech/earl.report/blob/main/README.md#compare-two-versions-of-a-test-suite) runs two versions of a test suite on the same implementations & prints Markdown tables of the changed, new & removed tests. Before this decision, it ran only on our machines. The main audience of these tables is the authors of test suites, such as those of [:fontawesome-brands-github: `w3c/yaml-ld`](https://github.com/w3c/yaml-ld), the [YAML-LD](https://www.w3.org/TR/yaml-ld-10/) suite.

A [`pull_request`](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows#workflows-in-forked-repositories) run from a fork gets a read-only token & no secrets, so it cannot post a comment. Contributors without write access to a repository use forks.

One comparison of `w3c/json-ld-api` with four implementations takes ≈4 minutes on our machine; we have not measured it on a GitHub runner. On a GitHub runner, [the comparison of `w3c/yaml-ld`](https://github.com/w3c/yaml-ld/actions/runs/53127491169) for [https://github.com/w3c/yaml-ld/pull/271](https://github.com/w3c/yaml-ld/pull/271) with three implementations took 3.5 minutes.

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

### Excluded

D, a pull request comment from [`pull_request_target`](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows#pull_request_target): one workflow file, & the comment shows in pull requests, also from forks. But the workflow that runs the tests has a write token, & GitHub [warns against running pull request code there](https://docs.github.com/en/actions/reference/security/secure-use#mitigating-the-risks-of-untrusted-code-checkout).

## :material-arrow-decision-outline: Decision

=== ":white_check_mark: A. Job summary"

    A [GitHub action](https://docs.github.com/en/actions/how-tos/reuse-automations) of earl.report, [:fontawesome-brands-github: `action.yml`](https://github.com/iolanta-tech/earl.report/blob/main/action.yml), writes the tables into the job summary, & a workflow of the other repository uses it as a step, `iolanta-tech/earl.report@v1`, with the input `specification`. [Compare implementations in pull requests](/project/compare-in-pull-requests.md) describes the setup.

    **Chosen.** It needs only `contents: read`, so a run from a fork should still show the tables, & the other repository adds only one short workflow file.

    <div class="grid" markdown>
    <div markdown>
    #### Pro

    - One place to maintain
    - The reference is shorter than the `owner/repo/.github/workflows/file@ref` that [a reusable workflow requires](https://docs.github.com/en/actions/how-tos/reuse-automations/reuse-workflows#calling-a-reusable-workflow)
    - The action can [check out earl.report at its own version](https://docs.github.com/en/actions/reference/workflows-and-actions/contexts#github-context)
    - The summary renders [GitHub Markdown, up to 1 MiB for a step](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-commands#step-isolation-and-limits)
    </div>

    <div markdown>
    #### Contra

    - The author must open the workflow run to see the tables
    - The other repository names the runner & adds `steps`: two more lines than a call of a reusable workflow
    - GitHub shows the summary only to signed-in users (observed on 1 January 2027 on [a run page](https://github.com/w3c/yaml-ld/actions/runs/53125878273) opened without signing in)
    - A run for a pull request from a fork [may require a maintainer's approval](https://docs.github.com/en/actions/how-tos/manage-workflow-runs/approve-runs-from-forks)
    </div>
    </div>

    #### Consequences

    - Each calling repository [pins a tag or a commit](/project/compare-in-pull-requests.md#select-a-version) of earl.report.
    - We move `v1` by hand after a change in earl.report that callers must get, or callers with `@v1` test old versions.

    #### Implementation Steps

    - [x] Add a [reusable workflow](https://github.com/iolanta-tech/earl.report/blob/434eeebd3c2a43decb1f721ad6df4574e8361b20/.github/workflows/compare-specification.yml), merged in [https://github.com/iolanta-tech/earl.report/pull/9](https://github.com/iolanta-tech/earl.report/pull/9). The action replaces it; a caller of that commit keeps working. "After" is GitHub's merge commit of the pull request & "before" is its first parent; commits come from the calling repository.
    - [x] Add the calling file to `w3c/yaml-ld` in [https://github.com/w3c/yaml-ld/pull/282](https://github.com/w3c/yaml-ld/pull/282): it ran for the first time there & was merged on 1 January 2027.
    - [x] Check the tables of [the run for https://github.com/w3c/yaml-ld/pull/271](https://github.com/w3c/yaml-ld/actions/runs/53127491169): on 1 January 2027 they showed only the five new tests, with the Ruby YAML-LD results above.
    - [ ] Release the action with the tag `v1`.
    - [ ] Change [the calling file of `w3c/yaml-ld`](https://github.com/w3c/yaml-ld/blob/main/.github/workflows/compare-implementations.yml) from the reusable workflow to the action.
    - [ ] Check the fork case: [https://github.com/w3c/yaml-ld/pull/282](https://github.com/w3c/yaml-ld/pull/282) did not come from a fork.
    - [ ] Do the same for `w3c/json-ld-api`, with its four implementations; its maintainers decide. This is the repository for the [roadmap](/project/roadmap.md) task "Show authors the effect of a suite change before they merge it".

=== ":x: B. Comment from a second workflow"

    For authors of test suites the run page is enough, so a second workflow with a write token is not needed; it can be added later.

=== ":x: C. Comment from an earl.report service"

    We would have to run & secure a server or poller with credentials that can write to pull requests of other repositories.

## :material-arrow-right-bold-outline: Consequences of every alternative

- Failed tests only appear in the report & never block a merge: a test change can be right even if implementations fail it.
- A test program that gives random results makes the comparison wrong, so each new implementation must first give the same results in repeated runs.

#### Implementation Steps

- [x] Add the YAML-LD suite & Ruby YAML-LD to earl.report. This suite has all tests in one manifest, while the JSON-LD suites have a list of manifests. Ruby gives the tests other addresses than the suite does, so the reports must translate them.
- [ ] Test PyLD against the YAML-LD suite when its support is merged.
