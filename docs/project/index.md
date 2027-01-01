---
icon: material/folder-outline
hide: [toc]
---

# :material-folder-outline: Project

The [roadmap](roadmap.md) shows what must be done to reach the project’s goal.

Do you maintain a test suite? [Compare implementations in pull requests](compare-in-pull-requests.md) describes how to see the effect of a change before you merge it.

Decisions:

{% for decision in stored_sparql('docs/queries/decisions.rq').rows %}
- [{{ decision.title }}](/{{ decision.path }})
{%- endfor %}
