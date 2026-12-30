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
  - $id: roadmap:formats
    $type: pm:Task
    label: Agree on the format of profiles
    description: >-
      A profile states which test suites, or which parts of them, prove that an implementation supports a
      specification. YAML-LD needs one, because its profile also includes the JSON-LD suites.
    status: open

  - $id: roadmap:automated-tests
    $type: pm:Task
    label: Test the reports automatically on each change
    description: >-
      Each change already runs the tests of the report code & all implementations. Still missing are tests with
      a correct & a broken implementation, & a review by someone other than the author.
    status: open

  - $id: roadmap:suite-comparison
    $type: pm:Task
    label: Compare two versions of a test suite
    description: >-
      Run both versions on the same implementation, then show only the results that the change of the suite caused.
      The run history already shows changed results, but only between stored reports.
    status: open

  - $id: roadmap:pull-requests
    $type: pm:Task
    label: Show authors the effect of a suite change before they merge it
    description: A pull request to a specification receives the comparison as feedback.
    blockedBy: roadmap:suite-comparison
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
    description: Start with YAML-LD. CBOR-LD, RDF & SPARQL follow.
    blockedBy: [roadmap:formats, roadmap:automated-tests]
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
