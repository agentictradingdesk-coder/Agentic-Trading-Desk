"""Ruling 12: the filled trades per coin and hour, by the tool's own measure stage, against CAUGHT_(D).tsv of a real fill.

Usage: filled_hours.py OUT_ROOT FEED_ROOT DAY. Reads only: the plan and the measure stage of late, trade hours 0 to 23, in this process.
Also counts, straight from the files, the filled trades whose T is not in the hour of their file, the row groups in which every E is
empty, and the largest memory of this process after each hour. Prints; writes filled_hours.parquet beside this file. Exit 1 when not equal."""
import os
import resource
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "src"))

import ffb_late  # noqa: E402
import ffb_store  # noqa: E402
import numpy as np  # noqa: E402
import pyarrow as pa  # noqa: E402
import pyarrow.parquet as pq  # noqa: E402


def caught_of(path):
    """{(coin, hour): trades the fill added}, from the fill's own table."""
    with open(path) as f:
        rows = [line.rstrip("\n").split("\t") for line in f if line.strip()]
    lines = [dict(zip(rows[0], row, strict=True)) for row in rows[1:]]
    return {(x["coin"], int(x["hour"])): int(x["ids_after_fill"]) - int(x["ids_recorder"]) for x in lines}


def straight(path, hour, day_ms):
    """(filled trades, those with T outside the file's hour, filled trades that have an E, row groups with no E at all)."""
    pf, filled, outside, with_e, bare = pq.ParquetFile(path), 0, 0, 0, 0
    for k in range(pf.metadata.num_row_groups):
        tab = pf.read_row_group(k, columns=["E", "T", "recv_wall_ns"], use_threads=False)
        t = tab["T"].to_numpy()
        mark = tab["recv_wall_ns"].to_numpy() == t * 1_000_000
        filled += int(mark.sum())
        outside += int((mark & ((t - day_ms) // 3_600_000 != hour)).sum())
        with_e += int((mark & np.array(tab["E"].is_valid().to_numpy(), dtype=bool)).sum())
        bare += int(tab["E"].null_count == tab.num_rows)
    return filled, outside, with_e, bare


def main():
    out_root, feed, day = sys.argv[1:4]
    start, day_ms = time.monotonic(), ffb_store.day_ms(day)
    fill = os.path.join(out_root, "fill_" + day)
    caught, got, rows = caught_of(os.path.join(fill, "CAUGHT_%s.tsv" % day)), {}, []
    sources = []
    lines = ffb_store.read_manifest(feed, day)[1]
    for hour in range(24):
        name = ffb_store.hour_name("trade", hour)
        main_file = os.path.join(ffb_store.day_folder(os.path.join(fill, "feed"), day), name)
        parts = [os.path.join(feed, "sealed", x["file"]) for x in lines
                 if (x["stream"], x["kind"], x["hour"]) == ("trade", "late", "%s%02d" % (day, hour))]
        sources.append(ffb_store.Source("trade", hour, ffb_store.layout_of(main_file), [ffb_store.layout_of(p) for p in parts]))
    for source in sources:
        hour = source.hour
        cells, _ = ffb_late.measure((ffb_late.near(sources, hour), hour, day_ms, ffb_late.NS_PER_S))
        got.update({(coin, hour): row["filled"] for coin, row in cells.items()})
        filled, outside, with_e, bare = straight(source.main.path, hour, day_ms)
        rows.append({"hour": hour, "rows": sum(row["rows"] for row in cells.values()), "file_rows": source.main.rows,
                     "caught": sum(n for (_, h), n in caught.items() if h == hour),
                     "measured": sum(row["filled"] for row in cells.values()), "straight": filled, "t_outside_hour": outside,
                     "filled_with_e": with_e, "groups_without_e": bare,
                     "largest_gb": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1e9})
        print(rows[-1], flush=True)
    keys = sorted(set(caught) | set(got))
    wrong = [(key, caught.get(key, 0), got.get(key, 0)) for key in keys if caught.get(key, 0) != got.get(key, 0)]
    print("%d cells compared, %d differ; caught %d, measured %d, %.0f s" % (
        len(keys), len(wrong), sum(caught.values()), sum(got.values()), time.monotonic() - start))
    for key, want, have in wrong[:5]:
        print("differs: %s, CAUGHT %d, measured %d" % (key, want, have))
    pq.write_table(pa.Table.from_pylist(rows), os.path.join(HERE, "filled_hours.parquet"))
    return 1 if wrong else 0


if __name__ == "__main__":
    sys.exit(main())
