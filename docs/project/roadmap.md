---
title: Roadmap
icon: material/map-marker-path
hide: [toc]
"@context":
  - pm: https://vocab.methodandstructure.com/process-model#
    rdfs: http://www.w3.org/2000/01/rdf-schema#
    dcterms: http://purl.org/dc/terms/
    roadmap: "urn:earl-report:roadmap:"
    vocabulary: "urn:earl-report:vocabulary:"
    title: null
    icon: null
    hide: null
    label: rdfs:label
    description: dcterms:description
    status:
      "@id": pm:status
      "@type": "@vocab"
      "@context":
        "@vocab": "urn:roadmap:status:"
    blockedBy:
      "@reverse": vocabulary:blocks
      "@type": "@id"
    contributesTo:
      "@id": vocabulary:contributesTo
      "@type": "@id"

$included:
  - $id: roadmap:exact-versions
    $type: pm:Task
    label: Name the exact versions in each report
    description: >-
      A reader can repeat a run only with the same inputs. The report must name the revisions of the
      implementation, the test suite & the runner, and the Python version.
    status: closed

  - $id: roadmap:honest-outcomes
    $type: pm:Task
    label: Keep other problems apart from failures of an implementation
    description: >-
      Today, a lost network connection looks like a defect in the implementation. The report must show it as
      what it is. It must also tell two tests with the same ID apart.
    status: open

  - $id: roadmap:formats
    $type: pm:Task
    label: Agree on the formats of profiles & reports
    description: >-
      Specifications, runners & report pages need one shared description of what was tested & what came out.
    status: open

  - $id: roadmap:isolation
    $type: pm:Task
    label: Decide how to run code that we do not trust
    description: >-
      The service runs implementations that other people wrote. Choose how to isolate them before it runs
      without a person present.
    status: closed

  - $id: roadmap:automated-tests
    $type: pm:Task
    label: Test the reports automatically on each change
    description: >-
      Automated tests with a correct & a broken implementation, together with a review by someone other than
      the author, show that the reports stay right.
    blockedBy: [roadmap:exact-versions, roadmap:honest-outcomes]
    status: open

  - $id: roadmap:suite-comparison
    $type: pm:Task
    label: Compare two versions of a test suite
    description: >-
      Run both versions on the same implementation, then show only the results that the change of the suite caused.
    blockedBy: [roadmap:exact-versions, roadmap:honest-outcomes]
    status: open

  - $id: roadmap:publication
    $type: pm:Task
    label: Publish reports that never change
    description: >-
      Readers see what each implementation can do, and they can open the evidence behind each result.
      A published report stays as it was.
    blockedBy: [roadmap:formats, roadmap:automated-tests]
    status: open

  - $id: roadmap:pull-requests
    $type: pm:Task
    label: Show authors the effect of a suite change before they merge it
    description: A pull request to a specification receives the comparison as feedback.
    blockedBy: [roadmap:suite-comparison, roadmap:isolation]
    status: open

  - $id: roadmap:scheduled-runs
    $type: pm:Task
    label: Keep the published results current
    description: Run the suites again when a suite or an implementation has a new version.
    blockedBy: [roadmap:publication, roadmap:isolation]
    contributesTo: urn:earl-report:goal
    status: open

  - $id: roadmap:field-trial
    $type: pm:Task
    label: Try the reports with the maintainers of a specification
    description: Only people who use the reports for real work can say if they trust them.
    blockedBy: roadmap:pull-requests
    contributesTo: urn:earl-report:goal
    status: open

  - $id: roadmap:more-specifications
    $type: pm:Task
    label: Add more specifications & implementations
    description: Start with YAML-LD, because it also needs the JSON-LD suites. CBOR-LD, RDF & SPARQL follow.
    blockedBy: roadmap:publication
    contributesTo: urn:earl-report:goal
    status: open
---

# :material-map-marker-path: Roadmap

<div class="diagram" style="--diagram-width: 938px" markdown>

{{ roadmap_mermaid('docs/queries/roadmap.rq', 'urn:earl-report:goal') }}

</div>

An arrow points from a task to the tasks or the goal that need it.

## Open tasks

{% for task in stored_sparql('docs/queries/roadmap-items.rq').rows %}
- **{{ task.title }}.** {{ task.description }}
{% endfor %}
