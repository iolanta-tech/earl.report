"""Locations in the project."""

from pathlib import Path

PROJECT = Path(__file__).resolve().parent.parent
JSON_LD_API = PROJECT / "specifications" / "json-ld-api"
PYLD = PROJECT / "implementations" / "pyld"
REPORTS = PROJECT / "docs" / "reports"
