"""Describe how to test an implementation in a container."""

from pathlib import Path
from typing import NamedTuple

from jeeves.checkout import git
from jeeves.container import Container
from jeeves.project import CAPTURE, SHELL


class Runner(NamedTuple):
    """How to test an implementation in a container.

    The script in `shell/implementations`, which has the name of the checkout, comes after `shell/start.sh` and the file
    of the language. It calls `install_packages`, and starts the tests, usually with a file of the folder `capture`,
    which is in `/tmp/capture`. The results go to `$RESULTS`, and `run_results.py` describes their form. A script fails
    only if some tests did not run to their end.
    """

    label: str
    checkout: Path
    # A file of the implementation that the script needs.
    test_runner: Path
    image: str
    # The name of a file in `shell`.
    language: str


def full_script(runner: Runner) -> str:
    """Return the script with the steps that implementations share."""
    parts = [
        _read_shell("start"),
        _read_shell(runner.language),
        _read_shell(runner.checkout.name, SHELL / "implementations"),
        _read_shell("end"),
    ]
    return "\n".join(parts)


def container(runner: Runner, implementation: Path, specification: Path) -> Container:
    """Return the container that gets an implementation, a specification and the files that capture results."""
    variables = {
        "HOME": "/tmp",
        "SPECIFICATION": specification.name,
        "COMMIT_DATE": git(implementation, "log", "-1", "--format=%cI"),
    }
    folders = {"implementation": implementation, "specification": specification, "capture": CAPTURE}
    return Container(runner.image, folders, variables)


def _read_shell(name: str, folder: Path = SHELL) -> str:
    return folder.joinpath(f"{name}.sh").read_text()
