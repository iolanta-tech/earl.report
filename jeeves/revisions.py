"""Name the exact sources of a test run in its EARL report."""

from pathlib import Path

import typer

from jeeves.assertions import describe_assertor
from jeeves.checkout import commit_of, git, repository_of
from jeeves.project import PROJECT

_RUN = "_:run"
_TYPE = "@type"


def source(role: str, checkout: Path, *code: str) -> dict:
    """Describe the commit of a checkout; `-dirty` marks uncommitted changes, in the `code` paths if given."""
    commit = commit_of(checkout)
    changes = git(
        checkout, "status", "--porcelain", "--untracked-files=normal", "--ignore-submodules=none", "--", *code,
    )
    if not git(checkout, "branch", "--remotes", "--contains", commit):
        typer.echo(f"{role}: commit {commit} is on no known remote branch, so others may not find it.", err=True)

    description: dict = {
        _TYPE: ["prov:Entity", "schema:SoftwareSourceCode"],
        "schema:name": role,
        "schema:version": f"{commit}-dirty" if changes else commit,
    }
    repository = repository_of(checkout)
    if repository:
        description["schema:codeRepository"] = {"@id": repository}
    else:
        typer.echo(f"{role}: no public repository address, so the report does not name one.", err=True)
    return description


def run_sources(image: str, implementation: Path, specification: Path) -> list[dict]:
    """Describe everything that a run uses."""
    return [
        source("Implementation", implementation),
        source("Test suite", specification),
        source("Runner", PROJECT, "jeeves", "pyproject.toml"),
        image_source(image),
    ]


def image_source(image: str) -> dict:
    """Describe the container image of the run by its digest."""
    return {
        _TYPE: ["prov:Entity", "schema:SoftwareApplication"],
        "schema:name": "Container image",
        "schema:identifier": image,
    }


def record_run(report: dict, sources: list[dict]) -> None:
    """Add the run and its sources to the report, and link each assertion to the run."""
    report["@context"] |= {
        "prov": "http://www.w3.org/ns/prov#",
        "schema": "https://schema.org/",
        "prov:wasGeneratedBy": {_TYPE: "@id"},
        "xsd": "http://www.w3.org/2001/XMLSchema#",
        "dc:date": {_TYPE: "xsd:dateTime"},
    }
    for assertion in report["subjectOf"]:
        assertion["prov:wasGeneratedBy"] = _RUN
    run = {
        "@id": _RUN,
        _TYPE: "prov:Activity",
        "prov:wasAssociatedWith": describe_assertor(),
        "prov:used": sources,
    }
    report["@included"] = [run]
