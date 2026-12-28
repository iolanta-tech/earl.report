"""Check the project's Python code."""

import sh

from jeeves.project import PROJECT

_CODE = ("docs_macros", "jeeves", "tests")


def lint() -> None:
    """Check the Python code with Ruff, wemake-python-styleguide and ty."""
    sh.ruff("check", *_CODE, _cwd=str(PROJECT), _fg=True)
    sh.flake8(*_CODE, _cwd=str(PROJECT), _fg=True)
    sh.ty("check", *_CODE, _cwd=str(PROJECT), _fg=True)
