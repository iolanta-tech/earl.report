---
icon: material/folder-outline
hide: [toc]
---

# :material-folder-outline: Project

The [roadmap](roadmap.md) shows what must be done to reach the project’s goal.

Decisions:

{% for decision in stored_sparql('docs/queries/decisions.rq').rows %}
- [{{ decision.title }}](/{{ decision.path }})
{%- endfor %}
