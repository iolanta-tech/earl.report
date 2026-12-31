"""Run code that we do not trust in a Docker container."""

from contextlib import ExitStack
from pathlib import Path
from tempfile import TemporaryFile
from typing import NamedTuple
from uuid import uuid4

import sh

from jeeves.archive import write_archive
from jeeves.limits import (
    ANY_EXIT_CODE,
    TIME_LIMIT,
    clean_up_on_termination,
    fail,
    run_with_limits,
)

_OPTIONS = (
    "--rm",
    "--init",
    "--interactive",
    "--read-only",
    "--tmpfs=/tmp:rw,exec,nosuid,nodev,mode=1777,size=4g",
    "--user=65534:65534",
    "--cap-drop=ALL",
    "--security-opt=no-new-privileges",
    "--pids-limit=512",
    "--memory=6g",
    "--log-driver=none",  # Docker would keep a copy of the output on the disk.
)
# The limit in the container works even if this process is gone, but hostile code can stop it.
_SHELL = ("timeout", str(TIME_LIMIT), "sh", "-c")


class Container(NamedTuple):
    """An image, the folders in Git checkouts that it gets by their name in `/tmp`, and its environment variables."""

    image: str
    folders: dict[str, Path]
    variables: dict[str, str]


def run(container: Container, script: str) -> tuple[str, int]:
    """Run a shell script in a new container and return its standard output and exit code.

    The script gets a tar archive of the folders as its standard input. It can write only to `/tmp`,
    and it can use the network.
    """
    docker = _docker()
    clean_up_on_termination()
    name = f"earl-report-{uuid4()}"
    with ExitStack() as cleanup, TemporaryFile() as archive:
        write_archive(archive, container.folders)
        archive.seek(0)
        # The container can outlive the Docker command, for example after Ctrl+C.
        cleanup.callback(docker, "rm", "--force", name, _ok_code=ANY_EXIT_CODE)
        start = docker.bake("run", f"--name={name}", *_options(container.variables))
        return run_with_limits(start.bake(container.image, *_SHELL, script), archive)


def _options(variables: dict[str, str]) -> list[str]:
    options = [f"--env={name}={setting}" for name, setting in variables.items()]
    return [*_OPTIONS, *options]


def _docker() -> sh.Command:
    try:
        return sh.Command("docker")
    except sh.CommandNotFound:
        fail("Docker is required, because the implementation runs in a container.")
