"""Give `overrides/report.html` functions to show the output and the version of a test, and the languages."""

from pathlib import PurePosixPath
from typing import cast

from jinja2 import Environment
from mkdocs.config.defaults import MkDocsConfig
from mkdocs_macros.plugin import MacrosPlugin

_LANGUAGES = 'docs/queries/languages.rq'


def on_env(env: Environment, config: MkDocsConfig, **_: object) -> Environment:
    """Register the names; MkDocs calls this before it renders the pages."""
    # The macros plugin makes this package available after MkDocs loads this file.
    from docs_macros.code import highlighted_lines, language_of
    from docs_macros.difference import difference
    from docs_macros.old_version import QUERY, read_old_version_tests, report_old_tests
    from docs_macros.results import RESULT_TITLES

    names = cast('dict[str, object]', env.globals)
    names.update(difference=difference, highlighted_lines=highlighted_lines, language_of=language_of)
    names['result_titles'] = RESULT_TITLES
    macros = cast(MacrosPlugin, config.plugins['macros']).macros
    languages = macros.stored_sparql(_LANGUAGES).rows
    names['languages'] = {language['platform']: language for language in languages}
    old_version_tests = read_old_version_tests(macros.stored_sparql(QUERY).rows)
    names['old_version_tests'] = lambda path: report_old_tests(PurePosixPath(path), old_version_tests)
    return env
