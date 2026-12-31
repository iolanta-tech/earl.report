"""Describe tests with the manifests of their test suite."""

import json
import re
from collections.abc import Iterator
from pathlib import Path

from jeeves.descriptions import (
    FILES,
    OPTIONS,
    SOURCE,
    TEXTS,
    files_address,
    tests_not_passed,
)
from jeeves.texts import FILE_TEXT

_IDENTIFIER = "@id"
_TEST = re.compile(r"https://w3c\.github\.io/[\w.-]+/(?P<manifest>tests/(?:[\w-]{1,40}-)?manifest)(?P<name>#[\w.-]+)", re.ASCII)


def describe_tests(report: dict, specification: Path, suite: dict) -> None:
    """Add a description of each test that did not pass, with links to the commit of its `suite`."""
    repository = suite.get("schema:codeRepository")
    if repository is None:
        return
    report["@context"] |= {
        "mf": "http://www.w3.org/2001/sw/DataAccess/tests/test-manifest#",
        "jld": "https://w3c.github.io/json-ld-api/tests/vocab#",
        SOURCE: {"@type": _IDENTIFIER},
    }
    files = files_address(repository[_IDENTIFIER], suite["schema:version"])
    for test in sorted(tests_not_passed(report)):
        report["@included"].extend(_describe(test, specification, files))


def _describe(test: str, specification: Path, files: str) -> Iterator[dict]:
    """Describe a test unless its manifest does not have it, or has several tests with this name."""
    # The tested code wrote the address of the test.
    address = _TEST.fullmatch(test)
    if address is None:
        return
    manifest = f"{address['manifest']}.jsonld"
    entries = _read_entries(specification / manifest, address["name"])
    if len(entries) == 1:
        line, entry = entries[0]
        yield {
            _IDENTIFIER: test,
            SOURCE: f"{files}{manifest}#L{line}",
            **_texts(entry),
            **_files(entry, specification, files),
        }


def _read_entries(path: Path, name: str) -> list[tuple[int, dict]]:
    """Return the tests with this name in a manifest, and the line of the first one."""
    if not path.is_file():
        return []
    manifest = path.read_text()
    before, _, _ = manifest.partition(f'"{name}"')
    line = before.count("\n") + 1
    entries = json.loads(manifest)["sequence"]
    return [(line, entry) for entry in entries if _name(entry) == name]


def _name(entry: object) -> str | None:
    return entry.get(_IDENTIFIER) if isinstance(entry, dict) else None


def _texts(entry: dict) -> dict:
    texts = {TEXTS[field]: entry[field] for field in TEXTS if field in entry}
    return {**texts, OPTIONS: _prefixed(entry.get("option", {}))}


def _files(entry: dict, specification: Path, address: str) -> dict:
    """Return the address and the text of each file; some files exist only on the server of the test suite."""
    files = {}
    for field in sorted(FILES.keys() & entry.keys()):
        path = f"tests/{entry[field]}"
        location = specification / path.partition("#")[0]
        if location.is_file():
            text = location.read_text(errors="replace")
            files[FILES[field]] = {_IDENTIFIER: address + path, FILE_TEXT: text}
    return files


def _prefixed(options: dict) -> dict:
    return {f"jld:{option}": options[option] for option in options}
