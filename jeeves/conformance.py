"""Check that a report conforms to EARL 1.0."""

from pathlib import Path

import rdflib
import typer
from pyoxigraph import RdfFormat, Store, serialize
from pyshacl import validate
from rdflib.exceptions import ParserError

_SHAPES = Path(__file__).resolve().parent / "earl.ttl"
_SHOWN_PROBLEMS = 5


def check_conformance(store: Store) -> None:
    """Refuse a report that breaks a rule or a strong recommendation of EARL."""
    triples = serialize((quad.triple for quad in store), format=RdfFormat.N_TRIPLES)
    # Otherwise `rdflib` removes the time from an `xsd:date`, and the check misses that mistake.
    # `validate` changes this setting back.
    rdflib.NORMALIZE_LITERALS = False  # ty: ignore[invalid-assignment]
    try:
        report = rdflib.Graph().parse(data=triples, format="nt")
    except ParserError as error:
        # `rdflib` accepts fewer names of blank nodes than `pyoxigraph`.
        raise typer.BadParameter(f"The EARL check cannot read the report: {error}") from None
    shapes = rdflib.Graph().parse(_SHAPES)
    is_conforming, found, _ = validate(report, shacl_graph=shapes)
    if not is_conforming:
        raise typer.BadParameter(f"The report does not conform to EARL 1.0: {_problems(found)}")


def _problems(found: rdflib.Graph) -> str:
    """Return the first problems; each one names a node and what is wrong with it."""
    problems = [
        _problem(found, problem)
        for problem in found.subjects(rdflib.RDF.type, rdflib.SH.ValidationResult)
    ]
    return "; ".join(sorted(problems)[:_SHOWN_PROBLEMS])


def _problem(found: rdflib.Graph, problem: rdflib.term.Node) -> str:
    node = found.value(problem, rdflib.SH.focusNode)
    message = found.value(problem, rdflib.SH.resultMessage)
    return f"{node}: {message}"
