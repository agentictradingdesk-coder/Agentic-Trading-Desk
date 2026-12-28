"""open_log_hook V0.1: the small module a run imports first; it logs every file the run opens.

Import route: import open_log_hook first with OPEN_LOG_RUN_ID and OPEN_LOG_DIR in the environment (it starts itself),
or call start(run_id, log_dir). Start route: open_log.py run starts this file as
python -B open_log_hook.py RUN_ID LOG_DIR PROGRAM ARGS, which runs PROGRAM as __main__ under the log.
Opens are seen through a PEP 578 audit hook on the "open" event; readers the hook cannot see declare their path with
logged(path, mode), which records it and returns the path unchanged. Rows are kept in memory and written once, at the
end of the run, to LOG_DIR/RUN_ID.parquet (run_id, opened_utc, path, mode); recording stops before that write.
"""
import atexit
import datetime
import os
import runpy
import sys
from typing import Any

import pyarrow as pa
import pyarrow.parquet as pq

UTC = datetime.timezone.utc
ENV_RUN = "OPEN_LOG_RUN_ID"
ENV_DIR = "OPEN_LOG_DIR"
LOG_SCHEMA = pa.schema([("run_id", pa.string()), ("opened_utc", pa.timestamp("us", tz="UTC")),
                        ("path", pa.string()), ("mode", pa.string())])


class RunLog:
    """The one log of this process: its run id, its folder, whether it records, and the rows so far."""

    def __init__(self) -> None:
        self.run_id = ""
        self.log_dir = ""
        self.on = False
        self.hooked = False
        self.rows: list[tuple[str, datetime.datetime, str, str]] = []


LOG = RunLog()


def path_text(path: Any) -> str:
    """The opened path as absolute text; a file descriptor is written fd:N."""
    if isinstance(path, int):
        return f"fd:{path}"
    try:
        text = os.fsdecode(path)
    except TypeError:
        return str(path)
    try:
        return os.path.abspath(text)
    except OSError:
        return text


def mode_of(mode: Any, flags: Any) -> str:
    """The mode text of the event; for os.open (no mode text) read from its flags."""
    if isinstance(mode, str) and mode:
        return mode
    if not isinstance(flags, int):
        return "r"
    access = flags & (os.O_RDONLY | os.O_WRONLY | os.O_RDWR)
    text = {os.O_WRONLY: "w", os.O_RDWR: "r+"}.get(access, "r")
    if flags & os.O_APPEND:
        text = "a+" if "+" in text else "a"
    return text


def record(path: Any, mode: Any, flags: Any = None) -> None:
    LOG.rows.append((LOG.run_id, datetime.datetime.now(UTC), path_text(path), mode_of(mode, flags)))


def audit(event: str, args: tuple[Any, ...]) -> None:
    """The audit hook: one row per "open" event while recording; nothing else."""
    if event != "open" or not LOG.on:
        return
    path, mode, flags = (*args, None, None, None)[:3]
    record(path, mode, flags)


def logged(path: Any, mode: str = "r") -> Any:
    """The logged route: record an open the hook cannot see and give the path back unchanged."""
    if LOG.on:
        record(path, mode)
    return path


def log_table(rows: list[tuple[str, datetime.datetime, str, str]]) -> pa.Table:
    data = {"run_id": [r[0] for r in rows], "opened_utc": [r[1] for r in rows],
            "path": [r[2] for r in rows], "mode": [r[3] for r in rows]}
    return pa.table(data, schema=LOG_SCHEMA)


def write_log() -> None:
    """Write the rows once to LOG_DIR/RUN_ID.parquet; recording stops first, so this write is not logged."""
    if not LOG.on:
        return
    LOG.on = False
    with open(os.path.join(LOG.log_dir, f"{LOG.run_id}.parquet"), "wb") as fh:
        pq.write_table(log_table(LOG.rows), fh)


def warm_up() -> None:
    """One write into memory before recording: pyarrow loads what its writer needs now, since nothing new can
    register at the interpreter's end (where write_log runs)."""
    pq.write_table(log_table([("", datetime.datetime.now(UTC), "", "")]), pa.BufferOutputStream())


def start(run_id: str, log_dir: str) -> None:
    """Start recording under run_id; the log is written into log_dir when the interpreter ends."""
    if not run_id or not log_dir:
        raise ValueError("start needs a run id and a log folder")
    LOG.run_id = run_id
    LOG.log_dir = os.path.abspath(log_dir)
    if not LOG.hooked:
        warm_up()
        sys.addaudithook(audit)
        atexit.register(write_log)
        LOG.hooked = True
    LOG.on = True


def run_program(argv: list[str]) -> None:
    """argv = RUN_ID LOG_DIR PROGRAM ARGS: run PROGRAM as __main__ under the log."""
    run_id, log_dir, program, *rest = argv
    program = os.path.abspath(program)
    sys.argv = [program, *rest]
    sys.path[0] = os.path.dirname(program)
    start(run_id, log_dir)
    runpy.run_path(program, run_name="__main__")


if os.environ.get(ENV_RUN) and os.environ.get(ENV_DIR) and __name__ != "__main__":
    start(os.environ[ENV_RUN], os.environ[ENV_DIR])

if __name__ == "__main__":  # pragma: no cover - runs only in the child process of open_log.py run
    import open_log_hook

    open_log_hook.run_program(sys.argv[1:])
