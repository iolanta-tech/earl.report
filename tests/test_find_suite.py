"""Test which checkout of a test suite the commands use."""

from pathlib import Path

import pytest
import typer

from jeeves.run_reports import MANIFEST, find_suite


def test_checkout(tmp_path: Path) -> None:
    """Use another checkout only if its name selects the same specification."""
    manifest = tmp_path / "json-ld-api" / MANIFEST
    manifest.parent.mkdir(parents=True)
    manifest.touch()
    checkout = tmp_path / "json-ld-api"
    assert find_suite("json-ld-api", checkout) == checkout.resolve()
    with pytest.raises(typer.BadParameter):
        find_suite("json-ld-framing", checkout)
