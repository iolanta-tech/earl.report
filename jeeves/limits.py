"""Run commands that we do not trust to end or to keep their output short."""

import signal
import sys
from contextlib import suppress
from typing import IO, NoReturn, Protocol

import sh
import typer

TIME_LIMIT = 1800
_EXIT_CODE_COUNT = 256
ANY_EXIT_CODE = tuple(range(_EXIT_CODE_COUNT))
_SIGNAL_EXIT_CODE = 128
_CHUNK_SIZE = 65536
_OUTPUT_LIMIT = 100_000_000


class _Process(Protocol):
    def kill(self) -> None:
        """Stop the process at once."""


class _Output:
    """The standard output of a container, up to a limit."""

    def __init__(self) -> None:
        self.received = bytearray()

    def receive(self, chunk: str | bytes, _stdin: object, process: _Process) -> bool:
        """Add a chunk; at the limit, stop the process and the reading."""
        self.received += chunk.encode() if isinstance(chunk, str) else chunk
        if self.is_full():
            with suppress(ProcessLookupError):
                process.kill()
        return self.is_full()

    def is_full(self) -> bool:
        """Tell if the container wrote more than the limit."""
        return len(self.received) > _OUTPUT_LIMIT


def run_with_limits(command: sh.Command, script_input: IO[bytes]) -> tuple[str, int]:
    """Run a command and return its standard output and exit code; stop it after too much time or output."""
    output = _Output()
    try:
        exit_code = command(
            _in=script_input,
            _out=output.receive,
            _out_bufsize=_CHUNK_SIZE,
            _err=sys.stderr,
            _tty_out=False,
            _return_cmd=True,
            _timeout=TIME_LIMIT,
            _ok_code=ANY_EXIT_CODE,
        ).exit_code
    except sh.TimeoutException:
        fail("The container ran for too long.")
    except sh.SignalException_SIGKILL:
        exit_code = 1
    if output.is_full():
        fail("The container wrote too much output.")
    return output.received.decode(errors="replace"), exit_code


def fail(message: str) -> NoReturn:
    """Show a message and stop with exit code 1."""
    typer.echo(message, err=True)
    raise typer.Exit(1)


def clean_up_on_termination() -> None:
    """Make SIGTERM end Python as an exception, because by default Python would end without any cleanup."""
    signal.signal(signal.SIGTERM, _exit)


def _exit(signal_number: int, _frame: object) -> NoReturn:
    # A second signal must not interrupt the cleanup.
    signal.signal(signal_number, signal.SIG_IGN)
    sys.exit(_SIGNAL_EXIT_CODE + signal_number)
