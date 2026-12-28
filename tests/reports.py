"""Make reports that differ from a good one in a few places."""

from copy import deepcopy
from pathlib import Path

from ruamel.yaml import YAML

from jeeves.page import Source
from jeeves.project import DOCUMENTATION
from jeeves.shown import INCLUDED, RESULTS_KEY, shown_sources
from jeeves.titles import terms

type Place = tuple[str | int, ...]
type Changes = dict[Place, object]

# This change removes a value.
REMOVED = object()
_PROV = "http://www.w3.org/ns/prov#"
_SCHEMA = "https://schema.org/"
_PAGE_KEYS = ("title", "template", "hide", "search")
_PAGE = Path(
    "pyld",
    "json-ld-framing",
    "c9a68bc3a150504bb0d602a7e71d7ee82619e17b",
    "3bf782ba9a40dd1b143435abe386d38df64f2b47.md",
)


def _read_good_report() -> dict:
    """Return the first two results of a stored report, which makes the tests fast, with the titles of new reports."""
    frontmatter = DOCUMENTATION.joinpath(_PAGE).read_text().split("---\n")[1]
    page = YAML(typ="safe", pure=True).load(frontmatter)
    report = {key: page[key] for key in page if key not in _PAGE_KEYS}
    return _with_titles({**report, RESULTS_KEY: report[RESULTS_KEY][:2]})


def _with_titles(report: dict) -> dict:
    """Add what this old report leaves out: it includes only the run."""
    titles = [
        {"@id": assertion["earl:test"], "@type": "earl:TestCase", "dc:title": "Name"}
        for assertion in report[RESULTS_KEY]
    ]
    included = [*report[INCLUDED], *titles, *terms()]
    context = {**report["@context"], "dc:date": {"@type": "xsd:dateTime"}}
    return {**report, "@context": context, INCLUDED: included}


_GOOD_REPORT = _read_good_report()
SOURCES = tuple(Source(*source) for source in shown_sources(_GOOD_REPORT))


def changed_report(changes: Changes) -> dict:
    """Return the good report with a new value at each place; the end of a list is a place too."""
    report = deepcopy(_GOOD_REPORT)
    for place, new_value in changes.items():
        _change(report, place, REMOVED if new_value is REMOVED else deepcopy(new_value))
    return report


def nested(levels: int) -> dict:
    """Return dictionaries inside each other."""
    inner = {}
    for _ in range(levels):
        inner = {"x": inner}
    return inner


def other_run(**runner: str) -> Changes:
    """Give a failed test a run of its own, whose runner the check could miss."""
    used = {f"{_SCHEMA}{key}": text for key, text in runner.items()}
    used.update({"@type": f"{_SCHEMA}SoftwareSourceCode", f"{_SCHEMA}name": "Runner"})
    assertion = (RESULTS_KEY, 0)
    return {
        (*assertion, "earl:result", "earl:outcome"): "earl:failed",
        # The link that the page shows gets no meaning.
        (*assertion, "@context"): {"prov:wasGeneratedBy": None},
        (*assertion, f"{_PROV}wasGeneratedBy"): {"@id": "_:other", f"{_PROV}used": used},
    }


def _change(report: dict, place: Place, new_value: object) -> None:
    *parents, key = place
    target = report
    for parent in parents:
        target = target[parent]
    if new_value is REMOVED:
        target.pop(key)
    elif isinstance(target, list) and key == len(target):
        target.append(new_value)
    else:
        target[key] = new_value
