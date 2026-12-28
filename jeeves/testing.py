"""Test the code of the project."""

import sh


def test() -> None:
    """Run the tests of the project."""
    sh.pytest(_fg=True)
