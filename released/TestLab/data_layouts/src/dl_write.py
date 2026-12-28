"""L4 writers of data_layouts: the four Parquet tables and receipts/run.parquet, each written whole, at the end of a build.

Inputs: rows (dicts) and the out folder. Outputs: Parquet files in the out folder only (lab owner ruling 10: every output
is Parquet, no text file). Rows are written in the order given (sorted by the entry). Each column has a fixed type, so a
re-run over the same disk writes the same bytes. Each file is closed inside the same try as its write.
"""
import json
import os

import pyarrow as pa
import pyarrow.compute as pc
import pyarrow.parquet as pq

LAYOUTS = ["store", "first_day", "last_day", "days", "parts", "part_names", "layout_id", "reader", "open", "aside_dirs",
           "coins", "coin_list", "note"]
COVERAGE = ["store", "coin", "first_day", "last_day", "days"]
GAPS = ["store", "root", "first_day", "last_day", "days", "note"]
PROOF = ["day", "layout_id", "row", "code", "present", "source"]
INT_COLUMNS = {"first_day", "last_day", "days", "parts", "aside_dirs", "coins", "day"}
FLAG_COLUMNS = {"present"}


def column_type(name: str) -> pa.DataType:
    """The fixed Parquet type of a table column: day numbers and counts int64, flags int8 0/1, the rest text."""
    if name in INT_COLUMNS:
        return pa.int64()
    if name in FLAG_COLUMNS:
        return pa.int8()
    return pa.string()


def _cell(v: object, typ: pa.DataType) -> object:
    if v is None or v == "":
        return None
    if pa.types.is_integer(typ):
        return int(str(v))
    return str(v)


def write_table(path: str, header: list[str], rows: list[dict[str, object]]) -> None:
    """Write rows as a Parquet table with the header's columns in order, each of its fixed type."""
    schema = pa.schema([(c, column_type(c)) for c in header])
    cols = [pa.array([_cell(r.get(c), column_type(c)) for r in rows], column_type(c)) for c in header]
    pq.write_table(pa.Table.from_arrays(cols, schema=schema), path)


def read_rows(path: str, columns: list[str]) -> list[dict[str, str]]:
    """A table written by write_table -> rows as dicts of text (a missing cell is '')."""
    rows = pq.ParquetFile(path).read(columns=columns).to_pylist()
    return [{k: "" if v is None else str(v) for k, v in r.items()} for r in rows]


def utc_text(epoch: float) -> str:
    """Unix seconds -> ISO 8601 UTC text (YYYY-MM-DDTHH:MM:SSZ)."""
    arr = pa.array([int(epoch)], pa.timestamp("s", tz="UTC"))
    got = pc.call_function("strftime", [arr], pc.StrftimeOptions("%Y-%m-%dT%H:%M:%SZ"))
    return str(got[0].as_py())


def write_receipt(path: str, data: dict[str, object]) -> None:
    """Write the run receipt as a one-row Parquet table: numbers and text as they are, a per-store dict or a list as
    JSON text in its cell (its values mix counts and 'unknown')."""
    names = sorted(data)
    cols = []
    for k in names:
        v = data[k]
        if isinstance(v, (dict, list)):
            cols.append(pa.array([json.dumps(v, sort_keys=True)], pa.string()))
        elif isinstance(v, bool) or isinstance(v, int):
            cols.append(pa.array([int(v)], pa.int64()))
        elif isinstance(v, float):
            cols.append(pa.array([v], pa.float64()))
        elif v is None:
            cols.append(pa.array([None], pa.int64()))
        else:
            cols.append(pa.array([str(v)], pa.string()))
    pq.write_table(pa.Table.from_arrays(cols, names=names), path)


def write_all(out: str, tables: dict[str, tuple[list[str], list[dict[str, object]]]]) -> float:
    """Write every table into out (made if missing) and return the unix time of the last write, from the file clock."""
    os.makedirs(os.path.join(out, "receipts"), exist_ok=True)
    last = ""
    for name, (header, rows) in tables.items():
        last = os.path.join(out, name)
        write_table(last, header, rows)
    return os.stat(last).st_mtime if last else 0.0
