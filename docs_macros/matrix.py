"""Render the newest result of each implementation against each specification."""

from typing import NamedTuple

from docs_macros.history import Histories
from docs_macros.repositories import page_link
from docs_macros.results import result_link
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
        header = _line('Implementation', *links)
        alignment = _line('---', *(':-:' for _ in specifications))
        rows = map(self._row, self.repositories.implementations)
        return '\n'.join((header, alignment, *rows))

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
        return result_link(reports[-1]) if reports else ':question:{ title="No report yet" }'


def _line(*cells: str) -> str:
    text = ' | '.join(cells)
    return f'| {text} |'
