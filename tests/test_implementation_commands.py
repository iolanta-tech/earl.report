"""Test the commands that compare two versions of an implementation, without containers."""

from pathlib import Path

import pytest
import typer

from jeeves import implementation_commands
from jeeves.implementation_comparison import ImplementationComparison


def test_no_results(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    """Fail without results, but still write the file for the comment."""
    comparison = ImplementationComparison("pyld", ["a", "b"], {})
    monkeypatch.setattr(implementation_commands, "compare_versions", lambda *_: comparison)
    monkeypatch.setattr(implementation_commands, "clean_up_on_termination", lambda: None)
    monkeypatch.setattr(implementation_commands, "render", lambda _: "")
    output = tmp_path / "comparison.json"
    with pytest.raises(typer.Exit):
        implementation_commands.compare_implementation("pyld", "a", "b", output=output)
    assert output.exists()


def test_unknown_implementation() -> None:
    """Refuse an implementation that this project does not test."""
    with pytest.raises(typer.BadParameter):
        implementation_commands.compare_implementation("x", "a", "b")
