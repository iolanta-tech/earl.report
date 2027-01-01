"""Write an EARL report as a page of the site."""

import sys
from io import StringIO
from typing import NamedTuple

from ruamel.yaml import YAML, SafeRepresenter, ScalarNode

_SHORT_COMMIT = 7
# MkDocs reads the page as YAML 1.1, where these words are booleans.
_OLD_BOOLEANS = frozenset(("y", "n", "yes", "no", "on", "off"))


class _Representer(SafeRepresenter):
    """Quote each text that a parser of YAML 1.1 or 1.2 could read as another type, such as the commit `1e5`."""

    def represent_text(self, text: str) -> ScalarNode:
        """Quote a text unless it starts with a letter and has only printable characters."""
        is_word = text[:1].isalpha() and text.isprintable()
        style = None if is_word and text.lower() not in _OLD_BOOLEANS else '"'
        return self.represent_scalar("tag:yaml.org,2002:str", text, style=style)


_Representer.add_representer(str, _Representer.represent_text)


class Source(NamedTuple):
    """A repository that a run used."""

    role: str
    repository: str
    commit: str


def render_page(report: dict, title: str) -> str:
    """Return a Markdown page with the report as YAML-LD; `overrides/report.html` shows its results."""
    frontmatter = {
        "title": title,
        "template": "report.html",
        "hide": ["navigation", "toc"],
        "search": {"exclude": True},
        **report,
    }
    return f"---\n{dump_yaml(frontmatter)}---\n"


def render_title(implementation: Source, suite: Source, labels: dict[str, str]) -> str:
    """Return a title with the names and the short commits of both sources."""
    return " against ".join(_name(source, labels) for source in (implementation, suite))


def _name(source: Source, labels: dict[str, str]) -> str:
    return " ".join((labels[source.repository], source.commit[:_SHORT_COMMIT]))


def dump_yaml(fields: dict) -> str:
    """Return YAML that parsers of YAML 1.1 and 1.2 read in the same way."""
    yaml = YAML(typ="safe", pure=True)
    yaml.Representer = _Representer
    yaml.default_flow_style = False
    yaml.sort_base_mapping_type_on_output = False
    # A long text stays on one line.
    yaml.width = sys.maxsize
    text = StringIO()
    yaml.dump(fields, text)
    return text.getvalue()
