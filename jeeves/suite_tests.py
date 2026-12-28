"""Read the tests that the manifests of a suite list."""

import json
from collections.abc import Iterator
from pathlib import Path


def suite_tests(specification: Path) -> Iterator[tuple[str, str]]:
    """Return the address and the name of each test; two tests can have the same address."""
    folder = specification / "tests"
    for file_name in _read(folder / "manifest.jsonld")["sequence"]:
        yield from _manifest_tests(folder / file_name)


def _manifest_tests(path: Path) -> Iterator[tuple[str, str]]:
    manifest = _read(path)
    address = manifest["baseIri"] + path.stem
    for entry in manifest["sequence"]:
        yield address + entry["@id"], entry["name"]


def _read(path: Path) -> dict:
    return json.loads(path.read_text())
