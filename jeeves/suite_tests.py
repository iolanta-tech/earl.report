"""Read the tests that the manifests of a suite list."""

import json
from collections.abc import Iterator
from pathlib import Path


def suite_tests(specification: Path) -> Iterator[tuple[str, str]]:
    """Return the address and the name of each test; two tests can have the same address."""
    yield from _manifest_tests(specification / "tests" / "manifest.jsonld")


def _manifest_tests(path: Path) -> Iterator[tuple[str, str]]:
    """Return the tests of a manifest; an entry is a test, or the file name of another manifest."""
    manifest = _read(path)
    # A manifest of other manifests has no address of its own.
    address = manifest.get("baseIri", "") + path.stem
    for entry in manifest["sequence"]:
        if isinstance(entry, str):
            yield from _manifest_tests(path.parent / entry)
        else:
            yield address + entry["@id"], entry["name"]


def _read(path: Path) -> dict:
    return json.loads(path.read_text())
