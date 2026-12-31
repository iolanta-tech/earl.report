"""Check the project's Python code and shell scripts."""

import sh

from jeeves.project import PROJECT, SHELL

_CODE = ("docs_macros", "jeeves", "tests")


def lint() -> None:
    """Check the Python code with Ruff, wemake-python-styleguide and ty, and the shell scripts with ShellCheck."""
    sh.ruff("check", *_CODE, _cwd=str(PROJECT), _fg=True)
    sh.flake8(*_CODE, _cwd=str(PROJECT), _fg=True)
    sh.ty("check", *_CODE, _cwd=str(PROJECT), _fg=True)
    scripts = sorted(SHELL.rglob("*.sh"))
    sh.shellcheck("--shell=sh", *scripts, _cwd=str(PROJECT), _fg=True)
