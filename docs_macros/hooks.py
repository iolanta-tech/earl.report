"""Give `overrides/report.html` functions to show the output of a test."""

from typing import cast

from jinja2 import Environment


def on_env(env: Environment, **_: object) -> Environment:
    """Register the functions; MkDocs calls this before it renders the pages."""
    # The macros plugin makes this package available after MkDocs loads this file.
    from docs_macros.code import highlighted_lines, language_of
    from docs_macros.difference import difference
    from docs_macros.results import RESULT_TITLES

    names = cast('dict[str, object]', env.globals)
    names.update(difference=difference, highlighted_lines=highlighted_lines, language_of=language_of)
    names['result_titles'] = RESULT_TITLES
    return env
