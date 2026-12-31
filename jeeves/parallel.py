"""Run a function in several processes at the same time."""

import signal
from collections.abc import Callable
from contextlib import ExitStack
from multiprocessing import get_context
from multiprocessing.connection import Connection
from multiprocessing.context import ForkProcess

# A process that is not a fork does not find this package.
_FORK = get_context("fork")
# Enough to remove a container.
_CLEANUP_SECONDS = 60


def run_parallel[Task, Answer](
    function: Callable[[Task], Answer],
    tasks: list[Task],
) -> list[Answer | None]:
    """Return the answer for each task, or nothing if its process fails; an exception here stops all processes.

    `ProcessPoolExecutor` would wait for its processes instead of stopping them.
    """
    with ExitStack() as cleanup:
        answers = [_start(cleanup, function, task) for task in tasks]
        return [_receive(answer) for answer in answers]


def _start[Task, Answer](cleanup: ExitStack, function: Callable[[Task], Answer], task: Task) -> Connection:
    receiver, sender = _FORK.Pipe(duplex=False)
    process = _FORK.Process(target=_send, args=(sender, function, task))
    process.start()
    # Otherwise the end of the process would not close the pipe.
    sender.close()
    cleanup.callback(_stop, process)
    return receiver


def _send[Task, Answer](sender: Connection, function: Callable[[Task], Answer], task: Task) -> None:
    # Ctrl+C reaches all processes, but the first one stops the others.
    signal.signal(signal.SIGINT, signal.SIG_IGN)
    sender.send(function(task))


def _receive[Answer](receiver: Connection) -> Answer | None:
    try:
        return receiver.recv()
    except EOFError:
        return None


def _stop(process: ForkProcess) -> None:
    process.terminate()
    process.join(_CLEANUP_SECONDS)
    # A thread of `sh` can keep an interrupted process alive.
    process.kill()
