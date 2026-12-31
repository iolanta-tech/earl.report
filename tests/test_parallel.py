"""Test how several processes run and stop."""

import os
import signal
from collections.abc import Generator
from contextlib import ExitStack
from functools import partial
from pathlib import Path
from time import monotonic, sleep

import pytest

from jeeves.limits import clean_up_on_termination
from jeeves.parallel import run_parallel


@pytest.fixture(name="terminate_as_exception")
def _terminate_as_exception() -> Generator[None]:
    before = signal.getsignal(signal.SIGTERM)
    clean_up_on_termination()
    yield
    signal.signal(signal.SIGTERM, before)


def _interrupt(folder: Path) -> None:
    """End at once, or interrupt the first process and leave a file as the cleanup."""
    if folder.name == "done":
        return
    with ExitStack() as cleanup:
        cleanup.callback(folder.touch)
        cleanup.callback(sleep, 0.2)
        # The other process must be able to end before this.
        sleep(0.5)
        os.kill(os.getppid(), signal.SIGTERM)
        sleep(30)


def test_answers() -> None:
    """Keep the order of the tasks, and give nothing for a process that fails."""
    answers = run_parallel(partial(divmod, 7), [2, 0, 7])
    assert answers == [(3, 1), None, (1, 0)]


@pytest.mark.usefixtures("terminate_as_exception")
def test_stop(tmp_path: Path) -> None:
    """After a signal, let the other processes clean up, but do not wait for their tasks."""
    start = monotonic()
    with pytest.raises(SystemExit):
        run_parallel(_interrupt, [tmp_path / "done", tmp_path / "busy"])
    assert tmp_path.joinpath("busy").exists()
    assert monotonic() - start < 10
