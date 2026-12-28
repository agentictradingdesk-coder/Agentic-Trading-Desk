"""Ruling 2, B7 first: what one real hour costs, and what one whole day of late would cost on 4 workers.

Usage: time_one_hour.py FEED_ROOT. One process. Prints its numbers and writes them to time_one_hour.parquet beside this file."""
import os
import sys
import tempfile
import time

import numpy as np
import pyarrow as pa
import pyarrow.parquet as pq

DAY = "20261211"
STREAMS = ("trade", "bookTicker", "depth", "depth5", "markPrice", "forceOrder")
LIGHT = ["symbol", "E", "recv_wall_ns", "arrival_seq"]
rows = []


def note(what, wall, cpu, size, late=None):
    rows.append({"what": what, "seconds": wall, "cpu_seconds": cpu, "bytes": size, "hours_with_late": late})
    print("%-28s %8.1f s %8.1f cpu s %14d bytes  %s" % (what, wall, cpu, size, "" if late is None else late), flush=True)


def light(path):
    """Reads the light columns one row group at a time; True when a row is later than 1 s."""
    late, pf = False, pq.ParquetFile(path)
    for k in range(pf.metadata.num_row_groups):
        tab = pf.read_row_group(k, columns=LIGHT, use_threads=False)
        lag = tab["recv_wall_ns"].to_numpy() - tab["E"].to_numpy() * 1_000_000
        late = late or bool((lag > 1_000_000_000).any())
    return late


def whole(path, out):
    """Reads an hour whole, then writes it, one row group per symbol; returns the two (wall, cpu) pairs."""
    pf = pq.ParquetFile(path)
    spent = np.zeros(4)
    with pq.ParquetWriter(out, pf.schema_arrow, compression="zstd", compression_level=3, use_dictionary=False) as w:
        for k in range(pf.metadata.num_row_groups):
            a, b = time.perf_counter(), time.process_time()
            tab = pf.read_row_group(k, use_threads=False)
            c, d = time.perf_counter(), time.process_time()
            w.write_table(tab)
            spent += (c - a, d - b, time.perf_counter() - c, time.process_time() - d)
    return spent


def main():
    pa.set_cpu_count(1)
    base = os.path.join(sys.argv[1], "sealed", "day=" + DAY)
    print("load at start", os.getloadavg(), flush=True)
    cost = {}
    for stream, hour in (("depth", 15), ("bookTicker", 14)):
        path = os.path.join(base, stream, "hour=%02d.parquet" % hour)
        size = os.path.getsize(path)
        a, b = time.perf_counter(), time.process_time()
        light(path)
        note("%s %d light" % (stream, hour), time.perf_counter() - a, time.process_time() - b, size)
        with tempfile.TemporaryDirectory() as folder:
            out = os.path.join(folder, "hour.parquet")
            r, rc, w, wc = whole(path, out)
            note("%s %d read whole" % (stream, hour), r, rc, size)
            note("%s %d write whole" % (stream, hour), w, wc, os.path.getsize(out))
        cost[stream] = (r + w) / size
    total, again = 0.0, 0.0
    for stream in STREAMS:
        a, b, late, size = time.perf_counter(), time.process_time(), [], 0
        for hour in range(24):
            path = os.path.join(base, stream, "hour=%02d.parquet" % hour)
            size += os.path.getsize(path)
            if light(path):
                late.append(os.path.getsize(path))
        wall = time.perf_counter() - a
        note(stream + " light, 24 hours", wall, time.process_time() - b, size, len(late))
        total += wall
        again += sum(late) * cost.get(stream, cost["depth"])
    print("load at end", os.getloadavg())
    note("day: light pass", total, 0.0, 0)
    note("day: hours read and written", again, 0.0, 0)
    note("day: on 4 workers", (total + again) / 4, 0.0, 0)
    pq.write_table(pa.Table.from_pylist(rows), os.path.join(os.path.dirname(os.path.abspath(__file__)), "time_one_hour.parquet"))


if __name__ == "__main__":
    main()
