"""Register the macros of the site."""

from pathlib import Path

from mkdocs_macros.plugin import MacrosPlugin

from docs_macros.adr import adr_metadata
from docs_macros.history import Histories, read_histories
from docs_macros.matrix import render_matrix
from docs_macros.repositories import Repositories, read_repositories
from docs_macros.runs import render_history

_QUERY = 'docs/queries/report-results.rq'


class ReportMacros:
    """Macros about the stored reports, bound to one MkDocs environment."""

    def __init__(self, env: MacrosPlugin) -> None:
        """Keep the environment, which has the macros of sparqld."""
        self._env = env

    def report_history(self) -> str:
        """Return a table of runs for each implementation and test suite."""
        return render_history(self._histories(), self._repositories())

    def report_matrix(self) -> str:
        """Return the newest result of each implementation against each specification."""
        return render_matrix(self._histories(), self._repositories())

    def _histories(self) -> Histories:
        return read_histories(self._env.macros.stored_sparql(_QUERY).rows)

    def _repositories(self) -> Repositories:
        return read_repositories(Path(self._env.project_dir))


def define_env(env: MacrosPlugin) -> None:
    """Register the macros with mkdocs-macros-plugin."""
    reports = ReportMacros(env)
    env.macro(adr_metadata)
    env.macro(reports.report_history)
    env.macro(reports.report_matrix)
