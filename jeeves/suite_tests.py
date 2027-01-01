"""Read the tests that the manifests of a suite list."""

import json
from collections.abc import Iterator
from pathlib import Path

_OLD_VERSION = "json-ld-1.0"
# The version that a test applies to, and the mode that it runs in.
_VERSION_OPTIONS = ("specVersion", "processingMode")


def suite_tests(specification: Path) -> Iterator[tuple[str, str]]:
    """Return the address and the name of each test; two tests can have the same address."""
    for address, entry in _entries(specification):
        yield address, entry["name"]


def old_version_tests(specification: Path) -> list[str]:
    """Return the address of each test that applies only to JSON-LD 1.0 or runs in its mode."""
    return [address for address, entry in _entries(specification) if _is_about_old_version(entry)]


def _is_about_old_version(entry: dict) -> bool:
    options = entry.get("option", {})
    return any(options.get(name) == _OLD_VERSION for name in _VERSION_OPTIONS)


def _entries(specification: Path) -> Iterator[tuple[str, dict]]:
    yield from _manifest_tests(specification / "tests" / "manifest.jsonld")


def _manifest_tests(path: Path) -> Iterator[tuple[str, dict]]:
    """Return the tests of a manifest; an entry is a test, or the file name of another manifest."""
    manifest = _read(path)
    # A manifest of other manifests has no address of its own.
    address = manifest.get("baseIri", "") + path.stem
    for entry in manifest["sequence"]:
        if isinstance(entry, str):
            yield from _manifest_tests(path.parent / entry)
        else:
            yield address + entry["@id"], entry


def _read(path: Path) -> dict:
    return json.loads(path.read_text())
