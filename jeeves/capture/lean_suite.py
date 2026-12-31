"""Read the tests of a suite for the test program of Lean YAML-LD."""

import json
from collections import Counter
from collections.abc import Iterator
from pathlib import Path
from typing import NamedTuple


class Test(NamedTuple):
    """The tests of a manifest that have the same name, because the program runs all of them together."""

    manifest: Path
    address: str
    name: str
    count: int


def read_tests(path: Path) -> Iterator[Test]:
    """Return the tests of a manifest; an entry is a test, or the file name of another manifest."""
    manifest = json.loads(path.read_text())
    names: Counter[str] = Counter()
    for entry in manifest["sequence"]:
        if isinstance(entry, str):
            yield from read_tests(path.parent / entry)
        else:
            names[entry["@id"]] += 1
    # A manifest of other manifests has no address of its own.
    address = manifest.get("baseIri", "") + path.stem
    for name in names:
        yield Test(path, address + name, name, names[name])
