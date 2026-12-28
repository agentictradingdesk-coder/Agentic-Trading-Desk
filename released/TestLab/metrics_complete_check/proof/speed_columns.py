"""Which key columns cost the bytes and the CPU (lab owner ruling 8 d): proof/speed_columns.parquet.

Every 33rd stored day of the speed test. Per key column: compressed bytes in the files, CPU seconds and wall seconds to
read it alone (the second read of the file, so the disk is out of it). Also how many rows have an empty text, since label
and class only matter on those rows, and the raw speed of the disk on the files' bytes.
The kept table was made before the cut, when text was read as a dictionary column; a new run reads it as plain text.
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "src"))

import pyarrow as pa  # noqa: E402
import pyarrow.parquet as pq  # noqa: E402

import mcc_count  # noqa: E402
import mcc_read  # noqa: E402
import speed_parts as sp  # noqa: E402

STEP = 33


def main() -> None:
    """One row per key column, one for all, printed and saved."""
    pa.set_cpu_count(1)
    lst = mcc_read.read_list(sp.LIST)
    layers = {str(y) for k, y in zip(lst.column("kind").to_pylist(), lst.column("layer").to_pylist(), strict=True) if k == "table line"}
    days = sorted(p for p in sp.COIN_DIR.iterdir() if p.name[4:].isdigit() and int(p.name[4:]) <= sp.LAST_DAY)[::STEP]
    files = [f for d in days for f in sorted(d.glob("*.parquet")) if f.stem in layers]
    t0, d0 = time.perf_counter(), sp.disk_bytes()
    size = sum(len(f.read_bytes()) for f in files)
    raw_s, raw_disk = time.perf_counter() - t0, sp.disk_bytes() - d0
    bytes_of: dict[str, int] = dict.fromkeys(mcc_read.KEYS, 0)
    rows_n = groups = text_stats = empties = files_with_empties = 0
    for f in files:
        with pq.ParquetFile(f) as pf:
            md = pf.metadata
            rows_n += md.num_rows
            groups += md.num_row_groups
            for g in range(md.num_row_groups):
                for c in range(md.num_columns):
                    col = md.row_group(g).column(c)
                    if col.path_in_schema in bytes_of:
                        bytes_of[col.path_in_schema] += col.total_compressed_size
                    if col.path_in_schema == "text" and col.statistics is not None and col.statistics.has_min_max:
                        text_stats += 1
        t = mcc_read.read_layer_days([f])
        if t is not None:
            e = int(mcc_count._flags(t.column("text"), "equal", mcc_read.EMPTY_WORD, True).sum())
            empties += e
            files_with_empties += e > 0
    out: list[dict[str, object]] = []
    for name in [*mcc_read.KEYS, "all"]:
        cols = mcc_read.KEYS if name == "all" else [name]
        c0, w0 = sp.cpu_seconds(), time.perf_counter()
        for f in files:
            with pq.ParquetFile(f, read_dictionary=mcc_read.DICT_KEYS, pre_buffer=True) as pf:
                pf.read(columns=cols)
        out.append({"column": name, "compressed_bytes": sum(bytes_of[c] for c in cols), "cpu_s": sp.cpu_seconds() - c0,
                    "wall_s": time.perf_counter() - w0, "days": len(days), "files": len(files), "rows": rows_n,
                    "row_groups": groups, "text_groups_with_min_max": text_stats, "empty_text_rows": empties,
                    "files_with_empty_text": files_with_empties, "file_bytes": size, "raw_read_s": raw_s, "raw_disk_bytes": raw_disk})
    pq.write_table(pa.Table.from_pylist(out), HERE / "speed_columns.parquet")
    for r in out:
        print(json.dumps(r))


if __name__ == "__main__":
    main()
