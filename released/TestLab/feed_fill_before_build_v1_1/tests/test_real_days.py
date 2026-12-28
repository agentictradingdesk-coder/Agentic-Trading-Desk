"""late on real rows of the recorder: 20261211 and hour 23 of 20261210, linked or cut from FEED, never copied whole.

FEED is the root unpacked from the day tars, ruling 6 point 4.
Real sample: 20261211 hour 17 of the six streams and the late parts of that hour, the hour the line was slow.
The trade hours of the fill are the recorder's (nothing filled), so no Binance zip is needed here."""
import os
import shutil
import subprocess
import sys
import time

import ffb_world as w
import numpy as np
import pyarrow.parquet as pq
import pytest

FEED = "${DATA_DRIVE}/judge_scratch/latefill_raw_20261213/feed_v2"
REAL_SAMPLE = [FEED + "/sealed/day=20261211/%s/hour=17.parquet" % s for s in w.STREAMS] + [
    FEED + "/sealed/day=20261211/bookTicker/hour=17.late_by_2026121118.parquet"]
P, D = "20261210", "20261211"
CUT = {"trade": ("SUNUSDT", "JSTUSDT"), "bookTicker": ("SUNUSDT", "JSTUSDT"), "depth": ("SUNUSDT", "JSTUSDT"),
       "depth5": ("BTCUSDT",)}


def rows_in(feed, stream, day, hour):
    return pq.ParquetFile("%s/sealed/day=%s/%s/hour=%02d.parquet" % (feed, day, stream, hour)).metadata.num_rows


def cut(source, coins, path):
    """The row groups of a few coins of a real hour, as stored."""
    pf = pq.ParquetFile(source)
    at = pf.schema_arrow.get_field_index("symbol")
    first = [pf.metadata.row_group(k).column(at).statistics.min for k in range(pf.metadata.num_row_groups)]
    with pq.ParquetWriter(path, pf.schema_arrow, compression="zstd", use_dictionary=False) as out:
        for k in [k for k, sym in enumerate(first) if sym in coins]:
            out.write_table(pf.read_row_group(k))


def real_root(base, whole):
    """A recorder root of real rows: forceOrder and markPrice whole; of the four big streams a few coins, or, when whole is an
    hour, that hour whole and the others without rows. The marks are links, MANIFEST.tsv keeps the real lines of these files."""
    feed, out = os.path.join(base, "feed_v2"), os.path.join(base, "out")
    for day, hours in ((P, [23]), (D, range(24))):
        folder = os.path.join(feed, "sealed", "day=" + day)
        lines = []
        head, real = w.manifest("%s/sealed/day=%s/MANIFEST.tsv" % (FEED, day))
        for ln in real:
            hour = int(ln["hour"][-2:])
            if ln["stream"] not in w.STREAMS or hour not in hours or (ln["kind"] == "late" and whole not in (None, hour)):
                continue
            path = os.path.join(feed, "sealed", ln["file"])
            os.makedirs(os.path.dirname(path), exist_ok=True)
            linked = ln["kind"] == "late" or (whole is None and ln["stream"] not in CUT) or (whole == hour and day == D)
            if linked:
                os.symlink(os.path.join(FEED, "sealed", ln["file"]), path)
            else:
                cut(os.path.join(FEED, "sealed", ln["file"]), CUT.get(ln["stream"], ()) if whole is None else (), path)
                ln.update(sha16=w.sha16(path), rows=str(pq.ParquetFile(path).metadata.num_rows))
            lines.append(ln)
        for hour in hours:
            name = "SEALED_%s%02d.ok" % (day, hour)
            os.symlink("%s/sealed/day=%s/%s" % (FEED, day, name), os.path.join(folder, name))
        with open(os.path.join(folder, "MANIFEST.tsv"), "w") as f:
            f.write("".join("\t".join(row) + "\n" for row in [head] + [[ln[c] for c in head] for ln in lines]))
    root = os.path.join(out, "fill_" + D)
    marks = []
    for top, _, files in os.walk(os.path.join(feed, "sealed", "day=" + D)):
        for name in files:
            rel = os.path.relpath(os.path.join(top, name), feed)
            os.makedirs(os.path.dirname(os.path.join(root, "feed", rel)), exist_ok=True)
            os.symlink(os.path.join(top, name), os.path.join(root, "feed", rel))
            if "/trade/" in rel:
                marks.append("%s  feed/%s" % (w.sha16(os.path.join(top, name)), rel))
    with open(os.path.join(root, "CAUGHT_%s.tsv" % D), "w") as f:
        f.write("coin\thour\tids_binance\tids_recorder\tids_after_fill\tpct_after_fill\n")
    marks.append("%s  CAUGHT_%s.tsv" % (w.sha16(os.path.join(root, "CAUGHT_%s.tsv" % D)), D))
    with open(os.path.join(root, "FILLED_%s.ok" % D), "w") as f:
        f.write("\n".join(sorted(marks)) + "\n")
    return feed, out


@pytest.fixture(scope="module")
def real_day(tmp_path_factory):
    """One run of late on the cut day; None when there is no code yet."""
    base = str(tmp_path_factory.mktemp("real"))
    feed, out = real_root(base, None)
    try:
        result = w.run("late", D, "--out-root", out, "--feed", feed)
    except AssertionError:
        result = None
    yield feed, out, result
    shutil.rmtree(base)


def test_real_day_equals_the_recount(real_day):
    """Real 20261211: every file, LATE_ROWS and LATE_(D).parquet equal the recount, with the late parts of hours 17 and 18 in."""
    feed, out, result = real_day
    assert result is not None and result[0] == 0, result
    assert w.check_day(feed, out, D) > 100_000
    rows = w.load_rows(os.path.join(out, "late_" + D, "LATE_%s.parquet" % D), ["stream", "folded"]).to_pylist()
    folded = {s: sum(r["folded"] for r in rows if r["stream"] == s) for s in w.STREAMS}
    assert folded["markPrice"] == 378 and folded["bookTicker"] == 23_786 + 984


def test_real_slow_hour_comes_back_to_a_normal_lag(real_day):
    """Hour 17 of markPrice, when rows came up to 67.7 s late: the recorder's lags shrink, and no row comes later than it did."""
    _, out, result = real_day
    assert result is not None and result[0] == 0, result
    cells = [r for r in w.load_rows(os.path.join(out, "late_" + D, "LATE_%s.parquet" % D)).to_pylist()
             if (r["stream"], r["hour"]) == ("markPrice", 17)]
    before, after = (np.array([r[w.lag_name(r, "worst", when)] for r in cells]) for when in ("before", "after"))
    assert len(cells) == 85 and before.max() > 60_000 and (after <= before).all() and after.max() <= 1000.0


def test_real_guard_day_edge_hour_23(real_day):
    """The day edge of this tool is ruling 3 point 2: hour 23 of either day is its file and nothing else. (The guard's edge,
    (d0, d0 + 86400], is for minute ends; this tool makes no minutes.) Real rows on both sides of midnight, each in one cell."""
    feed, out, result = real_day
    assert result is not None and result[0] == 0, result
    rows = w.load_rows(os.path.join(out, "late_" + D, "LATE_%s.parquet" % D), ["stream", "hour", "rows"]).to_pylist()
    for stream in w.STREAMS:
        total = 0
        for cell, day, hour in ((-1, P, 23), (23, D, 23)):
            n = rows_in(feed, stream, day, hour)
            assert sum(r["rows"] for r in rows if (r["stream"], r["hour"]) == (stream, cell)) == n > 0, (stream, cell)
            total += n
        rest = [rows_in(feed, stream, D, h) for h in range(24)]
        folded = {"bookTicker": 24_770, "markPrice": 378}.get(stream, 0)
        assert sum(r["rows"] for r in rows if r["stream"] == stream) == total + sum(rest[:23]) + folded, stream


def test_speed_one_whole_real_hour(tmp_path):
    """Hour 17 of 20261211 whole, all coins, six streams, written anew, as its own command at a shell: under 50 s.

    Ruling 1 point 5 gives 300 s for 24 hours on 4 workers: 6 rounds of 4 hours, so 50 s for one hour. The whole day is the judge's."""
    script = w.script()
    feed, out = real_root(str(tmp_path), 17)
    start = time.monotonic()
    try:
        done = subprocess.run([sys.executable, "-B", script, "late", D, "--out-root", out, "--feed", feed],
                              capture_output=True, text=True, timeout=280, check=False)
        seconds = time.monotonic() - start
        assert done.returncode == 0, done.stderr[-2000:]
        path = os.path.join(out, "late_" + D, "feed", "sealed", "day=" + D, "bookTicker", "hour=17.parquet")
        assert pq.ParquetFile(path).metadata.num_rows == 12_558_819 + 23_786
        print("late on one whole real hour: %.1f s" % seconds)
        assert seconds < 50, "%.1f s" % seconds
    finally:
        shutil.rmtree(str(tmp_path))
