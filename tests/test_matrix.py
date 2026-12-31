"""Check the table of the newest results."""

from docs_macros.matrix import Matrix
from jeeves.registry import Repositories

_TOOL = "https://example.org/tool"
_TESTED = "https://example.org/tested"
_OTHER = "https://example.org/other"


def test_cells() -> None:
    """Tell a specification without support from one without a report."""
    matrix = Matrix(
        histories={},
        repositories=Repositories({"tool": _TOOL}, {"other": _OTHER, "tested": _TESTED}),
        tested={(_TOOL, _TESTED)},
        labels={_TOOL: "Tool", _TESTED: "Tested", _OTHER: "Other"},
        icons={_TOOL: "material/tools"},
    )
    row = matrix.render().splitlines()[-1]
    assert row.endswith('| unsupported | :question:{ title="No report yet" } |')
