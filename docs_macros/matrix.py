"""Render the newest result of each implementation against each specification."""

from collections.abc import Iterator
from typing import NamedTuple

from docs_macros.history import Histories, Report
from docs_macros.repositories import page_link
from docs_macros.results import result_link
from docs_macros.skipped import skipped_difference
from jeeves.registry import Repositories


class Matrix(NamedTuple):
    """A table with a row for each implementation and a column for each specification."""

    histories: Histories
    repositories: Repositories
    # The addresses of each implementation and a specification that it is tested against.
    tested: set[tuple[str, str]]
    # The names of the implementations and specifications by their addresses.
    labels: dict[str, str]
    # The names of the icons of the implementations by their addresses.
    icons: dict[str, str]

    def render(self) -> str:
        """Return the table as Markdown."""
        specifications = self.repositories.specifications
        links = [self._link(*specification) for specification in specifications.items()]
        table = '\n'.join((
            _line('Implementation', *links),
            _line('---', *(':-:' for _ in specifications)),
            *map(self._row, self.repositories.implementations),
        ))
        return '\n\n'.join((table, *self._differences()))

    def _row(self, implementation: str) -> str:
        address = self.repositories.implementations[implementation]
        cells = [self._cell(implementation, name) for name in self.repositories.specifications]
        icon = self.icons[address].replace('/', '-')
        return _line(f':{icon}: {self._link(implementation, address)}', *cells)

    def _link(self, name: str, address: str) -> str:
        return page_link(name, self.labels[address])

    def _cell(self, implementation: str, specification: str) -> str:
        """Return the newest result, or an empty cell if the specification does not apply."""
        addresses = (
            self.repositories.implementations[implementation],
            self.repositories.specifications[specification],
        )
        if addresses not in self.tested:
            return ''
        reports = self.histories.get((implementation, specification))
        return _with_skipped(reports[-1]) if reports else ':question:{ title="No report yet" }'

    def _differences(self) -> Iterator[str]:
        """Name each specification whose implementations skip different numbers of tests."""
        for specification, address in self.repositories.specifications.items():
            difference = skipped_difference(self.labels[address], self._newest(specification))
            if difference:
                yield difference

    def _newest(self, specification: str) -> dict[str, Report]:
        """Return the newest report of each implementation, by the name of the implementation."""
        return {
            self.labels[address]: self.histories[name, specification][-1]
            for name, address in self.repositories.implementations.items()
            if (name, specification) in self.histories
        }


def _with_skipped(report: Report) -> str:
    skipped = f'<br><small>{report.skipped} skipped</small>' if report.skipped else ''
    return result_link(report) + skipped


def _line(*cells: str) -> str:
    text = ' | '.join(cells)
    return f'| {text} |'
