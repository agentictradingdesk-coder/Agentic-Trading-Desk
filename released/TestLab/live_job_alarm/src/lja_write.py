"""L4: the four files of the out folder, each written to a temporary name and renamed, and the tool's own record read back.

A write that fails raises and loses nothing: the rows stay in memory, and the same call made again writes them.
"""

import datetime as dt
import itertools
import json
import os
from pathlib import Path

import pyarrow as pa
import pyarrow.compute as pc
import pyarrow.parquet as pq
from lja_judge import Age, Sent

INT, REAL, TEXT = pa.int64(), pa.float64(), pa.string()
AGES = pa.schema(
    [
        *(("check_t", INT), ("job", TEXT), ("newest_output_time", TEXT), ("age_s", REAL), ("limit_s", INT)),
        *(("late", TEXT), ("reason", TEXT), ("warming_since", TEXT), ("alarm_sent_to", TEXT)),
    ]
)
SENT = pa.schema(
    [
        *(("check_t", INT), ("job", TEXT), ("event", TEXT), ("receiver", TEXT)),
        *(("sent_t", REAL), ("seconds", REAL), ("result", TEXT), ("message", TEXT)),
    ]
)
HEARTBEAT = pa.schema([("check_t", INT)])


class BadRecord(Exception):
    """The tool's own record is there but cannot be read, so nothing may be written over it."""


def _replace(path: Path, table: pa.Table) -> None:
    """Writes the table in the place of path, so that a reader never sees half a file."""
    part = path.with_name(f".{path.name}.part")
    pq.write_table(table, part)
    os.replace(part, path)


def _record(path: Path, schema: pa.Schema) -> pa.Table:
    """The record at path, empty when there is none. Raises BadRecord when it is unreadable or has other columns."""
    if not path.exists():
        return schema.empty_table()
    try:
        with pq.ParquetFile(path) as f:
            table = f.read(columns=schema.names)
    except (OSError, pa.ArrowException) as e:
        raise BadRecord(f"the record {path} cannot be read: {e}") from e
    if not table.schema.equals(schema):
        raise BadRecord(f"the record {path} has other columns than this tool writes")
    return table


def _joined(table: pa.Table, rows: list[Age] | list[Sent]) -> pa.Table:
    """The table with the rows behind it."""
    return pa.concat_tables([table, pa.Table.from_pylist([r._asdict() for r in rows], table.schema)]).combine_chunks()


class AgesDay:
    """The AGES file of one UTC day: its rows so far, and those held until the next write."""

    def __init__(self, out: Path, check_t: int) -> None:
        """check_t: the first check that goes in. No file is opened yet, so a new day can start when none can be."""
        self.check_t = check_t
        self.path = out / f"AGES_{dt.datetime.fromtimestamp(check_t, dt.UTC):%Y%m%d}.parquet"
        self.table: pa.Table | None = None
        self.held: list[Age] = []

    def read(self) -> pa.Table:
        """The day's rows, read back once. Rows of this same check, left by an earlier run, are replaced by the new ones."""
        if self.table is None:
            table = _record(self.path, AGES)
            self.table = table.filter(pc.call_function("not_equal", [table["check_t"], self.check_t]))
        return self.table

    def warming(self) -> dict[str, str | None]:
        """Per job the warming_since of its last row."""
        table = self.read()
        return dict(zip(table["job"].to_pylist(), table["warming_since"].to_pylist(), strict=True))

    def checks(self) -> list[list[Age]]:
        """The rows of each check of the day before this one, in order."""
        rows = [Age(**r) for r in self.read().to_pylist() if r["check_t"] < self.check_t]
        return [list(of_check) for _, of_check in itertools.groupby(rows, key=lambda r: r.check_t)]

    def write(self) -> None:
        """Writes the day's rows, sorted by check_t then job."""
        table, self.held = _joined(self.read(), self.held), []
        keys = pc.SortOptions(sort_keys=[("check_t", "ascending"), ("job", "ascending")])
        self.table = table.take(pc.call_function("sort_indices", [table], keys))
        _replace(self.path, self.table)


class SentLog:
    """The SENT file, and whether it lacks rows that are only in memory."""

    def __init__(self, out: Path) -> None:
        """Reads back the file, so that a restart tells nobody twice."""
        self.path = out / "SENT.parquet"
        self.table = _record(self.path, SENT)
        self.unsaved = False

    def rows(self) -> list[Sent]:
        """Every send so far, in the order they were added."""
        return [Sent(**r) for r in self.table.to_pylist()]

    def add(self, rows: list[Sent]) -> None:
        """Takes in the sends of a check; write puts them in the file."""
        self.table = _joined(self.table, rows)
        self.unsaved = True

    def write(self) -> None:
        """Writes every send so far."""
        _replace(self.path, self.table)
        self.unsaved = False


def heartbeat(out: Path, check_t: int) -> None:
    """One row: the time of the last check."""
    _replace(out / "HEARTBEAT.parquet", pa.table({"check_t": [check_t]}, schema=HEARTBEAT))


def state(out: Path, check_t: int, rows: list[Age], line: str) -> None:
    """The screens' file with their top line, the one that is not parquet (ASK.md, Rules that apply)."""
    part = out / ".STATE.json.part"
    part.write_text(json.dumps({"check_t": check_t, "top_line": line, "jobs": [r._asdict() for r in rows]}))
    os.replace(part, out / "STATE.json")
