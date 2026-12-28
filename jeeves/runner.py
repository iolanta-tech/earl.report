"""Describe how to test an implementation in a container."""

from pathlib import Path
from typing import NamedTuple

from jeeves.checkout import git
from jeeves.container import Container
from jeeves.project import SHELL


class Runner(NamedTuple):
    """How to test an implementation in a container.

    The script comes after `shell/start.sh` and the file of its language. It calls `install_packages`, and starts the
    tests with the file `capture`, which is in `/tmp/capture`. That file writes the results to `$RESULTS`, and
    `run_results.py` describes their form. A script fails only if some tests did not run to their end.
    """

    label: str
    checkout: Path
    # A file of the implementation that the script needs.
    test_runner: Path
    image: str
    # The name of a file in `shell`.
    language: str
    script: str
    capture: Path


def full_script(runner: Runner) -> str:
    """Return the script with the steps that implementations share."""
    parts = [
        _read_shell("start"),
        _read_shell(runner.language),
        runner.script,
        _read_shell("end"),
    ]
    return "\n".join(parts)


def container(runner: Runner, implementation: Path, specification: Path) -> Container:
    """Return the container that gets the checkouts of an implementation and a specification."""
    variables = {
        "HOME": "/tmp",
        "SPECIFICATION": specification.name,
        "COMMIT_DATE": git(implementation, "log", "-1", "--format=%cI"),
        "CAPTURE_NAME": runner.capture.name,
        "CAPTURE": runner.capture.read_text(),
    }
    checkouts = {"implementation": implementation, "specification": specification}
    return Container(runner.image, checkouts, variables)


def _read_shell(name: str) -> str:
    return SHELL.joinpath(f"{name}.sh").read_text()
