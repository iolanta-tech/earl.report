"""Check each statement of a report, which the tested implementation could change."""

import typer
from pyoxigraph import Literal, NamedNode, Quad

from jeeves.titles import is_about_term

_TYPE = NamedNode("http://www.w3.org/1999/02/22-rdf-syntax-ns#type")
# The site queries its own data and the reports together: other vocabularies could change its pages.
_VOCABULARIES = (
    "http://www.w3.org/ns/earl#",
    "http://purl.org/dc/terms/",
    "http://usefulinc.com/ns/doap#",
    "http://www.w3.org/ns/prov#",
    "http://xmlns.com/foaf/0.1/",
    "https://schema.org/",
    # The descriptions of tests use these two.
    "http://www.w3.org/2001/sw/DataAccess/tests/test-manifest#",
    "https://w3c.github.io/json-ld-api/tests/vocab#",
)
# `rdflib` parses the text of some other types, such as HTML, which can take hours.
_DATATYPES = (
    "http://www.w3.org/1999/02/22-rdf-syntax-ns#langString",
    "http://www.w3.org/2001/XMLSchema#boolean",
    "http://www.w3.org/2001/XMLSchema#date",
    "http://www.w3.org/2001/XMLSchema#dateTime",
    "http://www.w3.org/2001/XMLSchema#double",
    "http://www.w3.org/2001/XMLSchema#integer",
    "http://www.w3.org/2001/XMLSchema#string",
)


def check_statement(quad: Quad) -> None:
    """Refuse a statement that could change other pages of the site, or delay the check."""
    _check_subject(quad)
    _check_term(quad)
    _check_datatype(quad)


def _check_subject(quad: Quad) -> None:
    """Refuse data about the project itself and its pages."""
    if is_about_term(quad):
        return
    if isinstance(quad.subject, NamedNode) and not quad.subject.value.startswith("https://"):
        raise typer.BadParameter(f"The report describes an unexpected subject: {quad.subject}")


def _check_term(quad: Quad) -> None:
    term = quad.object if quad.predicate == _TYPE else quad.predicate
    if not isinstance(term, NamedNode) or not term.value.startswith(_VOCABULARIES):
        raise typer.BadParameter(f"The report uses an unexpected term: {term}")


def _check_datatype(quad: Quad) -> None:
    datatype = quad.object.datatype.value if isinstance(quad.object, Literal) else None
    if datatype not in {None, *_DATATYPES}:
        raise typer.BadParameter(f"The report uses an unexpected datatype: {datatype}")
