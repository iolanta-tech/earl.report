# earl.report

## Purpose

This project proposes a shared service for independently executing RDF and Linked Data conformance suites, producing reproducible EARL evidence, and publishing a capability-oriented implementation report.

Today, W3C RDF and JSON-LD implementation reports usually depend on manually submitted EARL. Existing reporting systems for RDF Tests, RDF Dataset Canonicalization, JSON-LD API, and SPARQL can aggregate those submissions and publish scorecards, but generally do not rerun external implementations when a test suite or implementation release changes. The result is useful evidence, but it can become stale and its provenance is uneven.

The service should complement, rather than replace, maintained test suites and submitted evidence. It will provide repeatable, independently generated evidence for explicitly supported profiles and implementations.

## Settled direction

### Ownership and architecture

Test suites remain in their specification repositories. Each specification declares machine-readable conformance profiles that state which suite sets demonstrate a particular claim. A shared service owns:

- runner adapters for supported implementations;
- an implementation registry and version resolution/locking;
- EARL generation, validation, and comparison;
- immutable report snapshots and raw evidence retention; and
- a published capability scorecard.

The service is deliberately cross-specification. YAML-LD conformance combines its own tests with the JSON-LD API and JSON-LD Framing suites; placing complete runner orchestration in the YAML-LD repository would duplicate that work and obscure the cross-suite requirement. CBOR-LD will encounter the same issue.

Separate repository ownership is the desired end state, so that JSON-LD API does not appear to own reporting for other specifications. Incremental extraction into a shared component may happen first; moving all orchestration and report publication can follow once the component boundary is proven.

### Profiles and granularity

Profiles are machine-readable declarations, not assumptions embedded in a runner. Initial examples are:

| Profile | Demonstrated by |
|---|---|
| JSON-LD API | JSON-LD API suite |
| JSON-LD Framing | JSON-LD Framing suite |
| YAML-LD | YAML-LD, JSON-LD API, and JSON-LD Framing suites |
| CBOR-LD (future) | CBOR-LD suite(s) |
| RDF syntax, semantics, canonicalization, SPARQL (future) | Their respective suite sets |

Profiles must also support feature-level subsets rather than only whole standards. Examples include RDF 1.1 versus RDF 1.2, RDF 1.2 triple terms, syntax parsing versus serialization versus semantic entailment, and SPARQL 1.2 triple-term syntax versus evaluation. Each relevant test set retains its standards state: approved/final or unclassified/draft.

### Evidence and presentation

EARL is the interoperable evidence layer. The public report is a capability matrix, not a single overall score. Each displayed result must expose:

- implementation name and version/ref;
- test-suite revision(s);
- profile and feature subset, where applicable;
- runner version;
- timestamp;
- result category; and
- a link to the raw EARL assertion set.

Supported categories are `verified`, `partial`, `failed`, and `not assessed`. Missing or out-of-scope evidence is not a failure. A profile therefore reports precisely what was demonstrated, what was only partly demonstrated, what failed, and what was not run.

### Version policy

Two tracks are required and visibly labelled:

- **Released conformance:** the newest usable released artifact, or a configured maintained release branch.
- **Development monitoring:** immutable commits from an implementation's default branch.

A moving implementation head must not be the sole required pull-request baseline. For pull-request validation, the service pins one implementation revision and runs both the baseline and candidate test-suite revisions against it. This isolates a test-suite change from implementation drift. Scheduled monitoring may separately refresh development heads and released versions.

### Triggering

Specification repositories use thin workflows. A pull request invokes the shared runner with the candidate test checkout and pinned dependent suites, returning immediate regression feedback. The central service runs scheduled jobs that refresh monitored implementation tracks, profiles, and immutable report snapshots.

## Existing foundation

The unmerged JSON-LD API five-pull-request stack is useful prior art:

- https://github.com/w3c/json-ld-api/pull/710
- https://github.com/w3c/json-ld-api/pull/711
- https://github.com/w3c/json-ld-api/pull/712
- https://github.com/w3c/json-ld-api/pull/714
- https://github.com/w3c/json-ld-api/pull/715

It performs implementation conformance checks on pull requests for Ruby RDF JSON-LD, PyLD, and jsonld.js against the candidate JSON-LD API suite. It compares generated EARL with checked-in report baselines, publishes a sticky summary, and fails on passing-to-failing regressions. It is intentionally not the final shared design: its implementation-specific runner machinery and SPARQL comparison tools make it complex. Reuse or extract proven pieces, but do not make that repository the implicit owner of broader RDF reporting.

## Compare two versions of a test suite

`j compare` shows how a change of a test suite changes the results. For example, for https://github.com/w3c/json-ld-api/pull/770:

```sh
j compare --specification json-ld-api --before fd4f7eb --after pull/770/head > comparison.md
```

It runs both versions on the current checkout of each implementation, and prints Markdown tables of the changed results, the new tests, and the removed tests. For a pull request, `--before` is the commit that its branch started from: a newer commit also shows other changes of the suite. `--implementation pyld` tests only PyLD. `--checkout` selects another clone of the test suite; its folder must have the name of the specification.

The repository of a specification can show this comparison in its pull requests. On `pull_request`, it calls [`compare-specification.yml`](.github/workflows/compare-specification.yml), which needs only `contents: read` and shows the tables in the job summary, also for pull requests from forks:

```yaml
on: pull_request

permissions:
  contents: read

jobs:
  compare:
    uses: iolanta-tech/earl.report/.github/workflows/compare-specification.yml@<commit>
    with:
      specification: yaml-ld
```

A failed test does not fail the workflow run, because a change of a test suite can be right even if implementations fail it.

## Compare two versions of an implementation

`j compare-implementation` shows how a change of an implementation changes the results. For example, for https://github.com/digitalbazaar/pyld/pull/422:

```sh
j compare-implementation --implementation pyld --before 5206214 --after pull/422/head > comparison.md
```

It runs both versions on the current checkout of each test suite of the implementation. `--before` is the commit that the branch of the pull request started from. `--checkout` selects another clone of the implementation.

The repository of an implementation can show this comparison in its pull requests, with two workflow files:

1. On `pull_request`, call [`compare-implementation.yml`](.github/workflows/compare-implementation.yml). It needs `contents: read`, tests the pull request and its base, and shows the comparison in the job summary.
2. On `workflow_run`, after the first one, call [`comment-comparison.yml`](.github/workflows/comment-comparison.yml). It needs `actions: read`, `contents: read` and `pull-requests: write`, and adds or updates one comment. It also works for pull requests from forks, whose own runs cannot comment, but only when the file is on the default branch.

Both must use the same commit of earl.report, because the second one accepts only the tests of its own test suites.

## Phased implementation

1. **Define contracts.** Specify profile, implementation-registry, run-request, result, and snapshot schemas; decide how EARL validation and canonical identifiers work. Start with one profile and a small, named implementation set.
2. **Extract a runnable core.** Build the shared runner interface, locked version resolution, EARL production/validation, comparison, and immutable snapshot storage. Port only the JSON-LD API behavior required by the initial profile.
3. **Add pull-request feedback.** Replace or simplify the existing repository-specific workflow with a thin caller. Ensure baseline/candidate runs use identical pinned implementation revisions and record all dependent suite revisions.
4. **Publish reports.** Generate a capability matrix and raw EARL links from snapshots. Clearly separate released-conformance and development-monitoring tracks, including test classification.
5. **Expand deliberately.** Add YAML-LD as a cross-suite profile, then CBOR-LD and RDF/SPARQL profiles. Add adapters and subsets only when their execution and evidence contracts are reproducible.

Each phase should preserve reproducibility: a report snapshot must be sufficient to identify the exact runner, implementation, artifacts/refs, suites, profile, and resulting EARL.

## Decisions still required

An implementation agent must not infer the following:

- the host organization;
- the initial profiles and implementations in scope;
- supply-chain policy;
- registry schema and authoritative release sources for each implementation;
- authentication and cross-repository trigger permissions;
- report retention and reproducibility policy;
- UI design; and
- the review and governance process for profiles, adapters, registry entries, and published reports.

The project is named `earl.report`. Domain availability is unverified, and the name does not itself decide a deployment domain.

## Success criteria for the first usable release

The first release is useful when a named profile can be invoked by a specification pull request and by a central scheduler; both produce validated EARL and an immutable snapshot; the pull-request comparison isolates suite changes by pinning implementation refs; and the public view accurately presents demonstrated capabilities without turning untested scope into failure.
