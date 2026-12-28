"""L2: the newest output time of a job, one reader per kind. Read only; a bad file is an answer, never an error."""

import datetime as dt
import json
import os
import re
from collections.abc import Callable
from pathlib import Path
from typing import IO, NamedTuple

import pyarrow as pa
import pyarrow.parquet as pq
from lja_jobs import Job

DAY = 86400
TAIL = 64 * 1024  # decisions.toml, how much of a log is read
SILENT_TAIL = 1024 * 1024  # the same: only for a log with no tick in its last 64 KB
TICK = re.compile(rb"\btick (\d+)\s")  # a job may write its tick in the middle of a line
START = re.compile(rb"^start\b", re.IGNORECASE | re.MULTILINE)


class Reading(NamedTuple):
    """output_t: unix s UTC, or None with the reason. started: a START line follows the last tick."""

    output_t: float | None
    reason: str = ""
    started: bool = False


def _known(unix_s: float, started: bool = False) -> Reading:
    """A reading cut to whole microseconds, so that its age and its written time agree. Raises on an impossible time."""
    return Reading(dt.datetime.fromtimestamp(unix_s, dt.UTC).timestamp(), "", started)


def _tail(f: IO[bytes], size: int) -> bytes:
    """The whole lines in the last size bytes: a last line still being written is left out."""
    f.seek(max(0, f.seek(0, 2) - size))
    data = f.read(size)
    return data[: data.rfind(b"\n") + 1]


def _tick_log(path: Path) -> Reading:
    """The END of the minute of the last tick; a tick carries the START of its minute in microseconds."""
    data, ticks = b"", []
    with path.open("rb") as f:
        for size in (TAIL, SILENT_TAIL):
            data = _tail(f, size)
            ticks = list(TICK.finditer(data))
            if ticks:
                break
    started = START.search(data, ticks[-1].end() if ticks else 0) is not None
    return _known(int(ticks[-1][1]) / 1e6 + 60, started) if ticks else Reading(None, "NO_OUTPUT", started)


def _health_jsonl(path: Path) -> Reading:
    """The utc of the last whole line."""
    with path.open("rb") as f:
        line = _tail(f, TAIL).rstrip().rpartition(b"\n")[2]
    if not line:
        return Reading(None, "NO_OUTPUT")
    t = dt.datetime.fromisoformat(json.loads(line)["utc"])
    return _known((t if t.tzinfo else t.replace(tzinfo=dt.UTC)).timestamp())


def _health_parquet(path: Path) -> Reading:
    """Column t of the last row, from the last row group only."""
    with pq.ParquetFile(path) as f:
        if f.metadata.num_rows == 0:
            return Reading(None, "NO_OUTPUT")
        return _known(float(f.read_row_group(f.num_row_groups - 1, columns=["t"]).column("t")[-1].as_py()))


def _file_mtime(path: Path) -> Reading:
    """The write time, for an output that carries no minute."""
    with path.open("rb"):
        return _known(path.stat().st_mtime)


KINDS: dict[str, Callable[[Path], Reading]] = {
    "health_jsonl": _health_jsonl,
    "health_parquet": _health_parquet,
    "tick_log": _tick_log,
    "file_mtime": _file_mtime,
}


def _read(kind: str, path: Path) -> Reading:
    """NO_OUTPUT: no file in a folder that exists, or no row in it. NOT_READABLE: no folder, or a file that cannot be read."""
    try:
        if path.parent.is_dir():
            return KINDS[kind](path)
    except FileNotFoundError:
        return Reading(None, "NO_OUTPUT")
    except (OSError, ValueError, LookupError, TypeError, OverflowError, pa.ArrowException):
        return Reading(None, "NOT_READABLE")
    return Reading(None, "NOT_READABLE")


def newest(job: Job, check_t: int) -> Reading:
    """The job's newest output. A dated path is the file of the check's UTC day, or the day before's when it has no row yet."""
    reading = Reading(None, "NO_OUTPUT")
    for t in (check_t, check_t - DAY):
        path = Path(dt.datetime.fromtimestamp(t, dt.UTC).strftime(job.path))
        reading = _read(job.kind, path)
        broken = reading.reason == "NOT_READABLE" and os.path.exists(path)
        if reading.output_t is not None or broken or str(path) == job.path:
            break
    return reading
