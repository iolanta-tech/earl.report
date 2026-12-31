"""Check that every place that names an implementation names all of them."""

from pathlib import Path

import pytest
from ruamel.yaml import YAML

from jeeves import __all__ as commands
from jeeves import registry
from jeeves.project import DOCUMENTATION, PROJECT
from jeeves.runners import RUNNERS

_WORKFLOW = Path(".github", "workflows", "test-implementations.yml")
_IMPLEMENTATIONS = tuple(registry.read_repositories().implementations)


@pytest.mark.parametrize("name", _IMPLEMENTATIONS)
def test_command(name: str) -> None:
    """Each implementation has a command."""
    assert name.replace("-", "_") in commands


def test_runners() -> None:
    """`j compare` runs each implementation."""
    assert sorted(RUNNERS) == sorted(_IMPLEMENTATIONS)


@pytest.mark.parametrize("name", _IMPLEMENTATIONS)
def test_pages(name: str) -> None:
    """Each implementation has a page for each of its specifications."""
    folders = [DOCUMENTATION / name / specification for specification in registry.tested_specifications(name)]
    assert [folder for folder in folders if not (folder / "index.md").is_file()] == []


@pytest.mark.parametrize("job", ["implementation", "record"])
def test_workflow(job: str) -> None:
    """CI tests each implementation, and stores its reports."""
    workflow = YAML(typ="safe").load(PROJECT / _WORKFLOW)
    strategy = workflow["jobs"][job]["strategy"]
    names = [entry["name"] for entry in strategy["matrix"]["include"]]
    assert sorted(names) == sorted(_IMPLEMENTATIONS)
