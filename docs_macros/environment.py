"""Register the macros of the site."""

from pathlib import Path

from mkdocs_macros.plugin import MacrosPlugin

from docs_macros.adr import adr_metadata
from docs_macros.fragment import render_markdown
from docs_macros.history import Histories, read_histories
from docs_macros.matrix import Matrix
from docs_macros.old_version import QUERY as OLD_VERSION_QUERY
from docs_macros.old_version import read_old_version_tests
from docs_macros.runs import History
from jeeves.registry import Repositories, read_repositories

_OUTCOMES = 'docs/queries/report-results.rq'
_TESTED = 'docs/queries/tested-specifications.rq'
_LABELS = 'docs/queries/labels.rq'
_ICONS = 'docs/queries/implementation-icons.rq'


class ReportMacros:
    """Macros about the stored reports, bound to one MkDocs environment."""

    def __init__(self, env: MacrosPlugin) -> None:
        """Keep the environment, which has the macros of sparqld."""
        self._env = env

    def report_history(self, implementation: str = '', specification: str = '') -> str:
        """Return the runs of an implementation, against a specification, or of both together."""
        history = History(self._histories(), self._repositories(), self._labels())
        return history.render(implementation, specification)

    def report_matrix(self) -> str:
        """Return the newest result of each implementation against each specification."""
        rows = self._env.macros.stored_sparql(_TESTED).rows
        tested = {(row['implementation'], row['specification']) for row in rows}
        labels = self._labels()
        icons = self._icons()
        return Matrix(self._histories(), self._repositories(), tested, labels, icons).render()

    def _histories(self) -> Histories:
        stored_sparql = self._env.macros.stored_sparql
        old_version_tests = read_old_version_tests(stored_sparql(OLD_VERSION_QUERY).rows)
        return read_histories(stored_sparql(_OUTCOMES).rows, old_version_tests)

    def _labels(self) -> dict[str, str]:
        rows = self._env.macros.stored_sparql(_LABELS).rows
        return {row['address']: row['label'] for row in rows}

    def _icons(self) -> dict[str, str]:
        rows = self._env.macros.stored_sparql(_ICONS).rows
        return {row['implementation']: row['icon'] for row in rows}

    def _repositories(self) -> Repositories:
        return read_repositories(Path(self._env.project_dir))


def define_env(env: MacrosPlugin) -> None:
    """Register the macros with mkdocs-macros-plugin."""
    reports = ReportMacros(env)
    env.macro(adr_metadata)
    env.macro(render_markdown)
    env.macro(reports.report_history)
    env.macro(reports.report_matrix)
