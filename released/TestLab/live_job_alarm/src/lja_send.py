"""L4: the sends. The programs of one check run side by side and are cut at the limit; a failed send is a result, not an error."""

import contextlib
import os
import signal
import subprocess
import sys
import time
from pathlib import Path
from typing import NamedTuple

TITLE = "Live job alarm"
SHOW = ("on run argv", "display notification (item 2 of argv) with title (item 1 of argv)", "end run")
POLL_S = 0.02


class Result(NamedTuple):
    """How a send ended: ok, or failed with the reason; when (unix s UTC) and after how many seconds."""

    result: str
    sent_t: float
    seconds: float


def _program(name: str) -> list[str]:
    """The words that start a program: a Python file is run by this same Python."""
    return [sys.executable, "-B", name] if name.endswith(".py") else [name]


def inbox_command(inbox: str, sender: str, receiver: str, text: str) -> list[str]:
    """The command that sends one message to one member."""
    return [*_program(inbox), "send", sender, receiver, f"{TITLE}: {text.partition(';')[0]}", "--text", text]


def notify_command(notify: str, text: str) -> list[str]:
    """The command that shows one notification. The text is passed as an argument, never as script text."""
    script = [w for line in SHOW for w in ("-e", line)] if Path(notify).name == "osascript" else []
    return [*_program(notify), *script, TITLE, text]


def _start(command: list[str]) -> subprocess.Popen[bytes] | str:
    """The started program in its own session, or why it did not start."""
    try:
        return subprocess.Popen(command, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, start_new_session=True)
    except OSError as e:
        return f"failed: not started, {e.strerror}"


def _end(child: subprocess.Popen[bytes] | str, cut: bool) -> str | None:
    """The result of a program that has ended, or None while it runs. With cut, a running one is killed with its session."""
    if isinstance(child, str):
        return child
    code = child.poll()
    if code is None and cut:
        with contextlib.suppress(ProcessLookupError, PermissionError):
            os.killpg(child.pid, signal.SIGKILL)
        child.wait()
        return "failed: timeout"
    if code is None:
        return None
    return "ok" if code == 0 else f"failed: exit {code}"


def send_all(commands: list[list[str]], cut_at: float) -> list[Result]:
    """One result per command, in their order. cut_at: the time.monotonic() at which those still running are killed."""
    start = time.monotonic()
    waiting = dict(enumerate([_start(c) for c in commands]))
    results: dict[int, Result] = {}
    while waiting:
        cut = time.monotonic() >= cut_at
        for i, child in list(waiting.items()):
            result = _end(child, cut)
            if result is not None:
                results[i] = Result(result, time.time(), time.monotonic() - start)
                del waiting[i]
        if waiting:
            time.sleep(POLL_S)
    return [results[i] for i in range(len(commands))]
