"""Can the footer prove a file holds no empty text, so the text column need not be read? proof/speed_text.parquet.

A row group holds no empty text when its null count is 0 and neither "" nor EMPTY lies between its stored min and max.
Same files as speed_columns.py. Per layer: text bytes, the bytes the footers prove free of empty text, the same files
read as a dictionary column (now) and as a plain string column (CPU seconds), and one file's min and max.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "src"))

import pyarrow as pa  # noqa: E402
import pyarrow.parquet as pq  # noqa: E402

import mcc_read  # noqa: E402
import speed_parts as sp  # noqa: E402

STEP = 33


def main() -> None:
    """One row per layer, printed and saved."""
    pa.set_cpu_count(1)
    lst = mcc_read.read_list(sp.LIST)
    layers = sorted({str(y) for k, y in zip(lst.column("kind").to_pylist(), lst.column("layer").to_pylist(), strict=True) if k == "table line"})
    days = sorted(p for p in sp.COIN_DIR.iterdir() if p.name[4:].isdigit() and int(p.name[4:]) <= sp.LAST_DAY)[::STEP]
    out: list[dict[str, object]] = []
    for layer in layers:
        files = [d / f"{layer}.parquet" for d in days if (d / f"{layer}.parquet").is_file()]
        total = proven = groups = 0
        seen = ""
        with pq.ParquetFile(files[-1]) as pf:  # each row group of the newest file, for the layers not proven whole
            at = pf.schema.names.index("text")
            for g in range(pf.metadata.num_row_groups):
                rg = pf.metadata.row_group(g)
                s = rg.column(at).statistics
                print(f"{layer} group {g}: rows {rg.num_rows}, text bytes {rg.column(at).total_compressed_size}, {str(s.min)[:30]!r} to {str(s.max)[:30]!r}")
        for f in files:
            with pq.ParquetFile(f) as pf:
                md = pf.metadata
                at = [md.row_group(0).column(c).path_in_schema for c in range(md.num_columns)].index("text")
                for g in range(md.num_row_groups):
                    col = md.row_group(g).column(at)
                    s = col.statistics
                    total += col.total_compressed_size
                    groups += 1
                    if s is None or not s.has_min_max or not s.has_null_count:
                        seen = "no statistics"
                        continue
                    seen = f"{str(s.min)[:40]!r} to {str(s.max)[:40]!r}, nulls {s.null_count}"
                    if s.null_count == 0 and not any(s.min <= w <= s.max for w in ("", "EMPTY")):
                        proven += col.total_compressed_size
        cpu = []
        for words in (["text"], []):
            c0 = sp.cpu_seconds()
            for f in files:
                with pq.ParquetFile(f, read_dictionary=words, pre_buffer=True) as pf:
                    pf.read(columns=["text"])
            cpu.append(sp.cpu_seconds() - c0)
        out.append({"layer": layer, "files": len(files), "row_groups": groups, "text_bytes": total, "proven_bytes": proven,
                    "cpu_dict_s": cpu[0], "cpu_plain_s": cpu[1], "last_min_max": seen})
    pq.write_table(pa.Table.from_pylist(out), HERE / "speed_text.parquet")
    for r in out:
        print(json.dumps(r))


if __name__ == "__main__":
    main()
