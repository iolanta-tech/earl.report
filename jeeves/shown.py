"""Read a report as `overrides/report.html` does, which knows only one form of JSON-LD."""

EARL = "http://www.w3.org/ns/earl#"
RESULTS_KEY = "subjectOf"
INCLUDED = "@included"
_UNEXPECTED_FORM = (AttributeError, KeyError, TypeError, ValueError)


def shown_results(report: dict) -> list[tuple[str, ...]]:
    """Return the test, the outcome and the date of each result; nothing if the form is another one."""
    try:
        return [_shown_result(assertion) for assertion in report[RESULTS_KEY]]
    except _UNEXPECTED_FORM:
        return []


def shown_sources(report: dict) -> list[tuple[str, ...]]:
    """Return the role, the repository and the commit of each source; nothing if the form is another one."""
    try:
        return [_shown_source(used) for used in _used_by_run(report) if "schema:codeRepository" in used]
    except _UNEXPECTED_FORM:
        return []


def shown_images(report: dict) -> list[str]:
    """Return each source that is not a repository, which must be a container image."""
    try:
        return [_shown_image(used) for used in _used_by_run(report) if "schema:codeRepository" not in used]
    except _UNEXPECTED_FORM:
        return []


def _shown_result(assertion: dict) -> tuple[str, ...]:
    test_result = assertion["earl:result"]
    prefix, _, outcome = test_result["earl:outcome"].partition(":")
    if prefix != "earl":
        raise ValueError("The page knows only the short form of an outcome.")
    return assertion["earl:test"], f"{EARL}{outcome}", test_result["dc:date"]


def _used_by_run(report: dict) -> list[dict]:
    # The descriptions of tests, modes and outcomes follow the run.
    run, *others = report[INCLUDED]
    if any("prov:used" in other for other in others):
        raise ValueError("The page shows only one run.")
    return run["prov:used"]


def _shown_source(used: dict) -> tuple[str, ...]:
    return used["schema:name"], used["schema:codeRepository"]["@id"], used["schema:version"]


def _shown_image(used: dict) -> str:
    if used["schema:name"] != "Container image":
        raise ValueError("Each other source must have a repository.")
    return used["schema:identifier"]
