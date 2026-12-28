"""T2 day-edge test for btc_catch_rate, from lab owner ruling btc_catch_rate_6 (testlab/rulings/btc_catch_rate_6.md).

The day edge of this tool is the 00:00 UTC midnight between ROOT/day=D/.../hour=23.parquet and
ROOT/day=D+1/.../hour=00.parquet: the recorder files a trade by its trade time T (ruling 6). Written from the ruling,
answers.toml and ASK.md, never from src/. The tool is imported lazily, so the tester's recount runs first.
"""

import importlib
import inspect
import sys
from pathlib import Path

import numpy as np
import pyarrow as pa
import pyarrow.compute as pc
import pyarrow.parquet as pq

# The recorder's sealed store (answers.toml real_sample, real_days).
REAL_ROOT = Path("${HOME_DIR}/dev/TradingPlatform/volat-agent/forensics/_feed_ssd/feed_v2/sealed")
# ruling btc_catch_rate_6: both sides of the 00:00 midnight are sealed (SEALED_2026120723.ok, SEALED_2026120800.ok)
SIDES = [("20261207", 23), ("20261208", 0)]
LINE_KEYS = ["made", "caught", "missed", "pct", "late", "late_files"]


def run_tool(argv, capsys):
    """Run the tool's main in-process; returns (exit code, stdout)."""
    mod = importlib.import_module("btc_catch_rate")
    old = sys.argv
    sys.argv = ["btc_catch_rate.py", *argv]
    try:
        rc = mod.main(argv) if inspect.signature(mod.main).parameters else mod.main()
    except SystemExit as stop:
        rc = stop.code
    finally:
        sys.argv = old
    return (0 if rc is None else rc), capsys.readouterr().out


def parse_line(out):
    """The one printed line (answers.toml output_row): DAY HOUR made= caught= missed= pct= late= late_files=."""
    lines = [x for x in out.splitlines() if x.strip()]
    assert len(lines) == 1, lines  # ask Not its job: "it prints one line"
    parts = lines[0].split()
    found = dict(p.split("=", 1) for p in parts[2:])
    assert list(found) == LINE_KEYS, parts  # Design step 6
    return parts[0], int(parts[1]), found


def ids_of(table, symbol, col):
    """One int64 id column of one symbol's rows."""
    rows = table.filter(pc.equal(table.column("symbol").cast(pa.string()), symbol))
    return rows.column(col).to_numpy().astype(np.int64)


def ranges_of(table, symbol):
    """Unique (f, l) per aggregate id a, sorted by f (Design step 3: each a kept once)."""
    pairs = {}
    a = ids_of(table, symbol, "a").tolist()
    f = ids_of(table, symbol, "f").tolist()
    last = ids_of(table, symbol, "l").tolist()
    for ai, fi, li in zip(a, f, last):
        pairs[ai] = (fi, li)
    return sorted(pairs.values())


def inside(ids, ranges):
    """The ids inside some [f, l] of the sorted ranges (tester's own searchsorted code)."""
    if not ranges or len(ids) == 0:
        return np.array([], dtype=np.int64)
    fs = np.array([r[0] for r in ranges], dtype=np.int64)
    ls = np.array([r[1] for r in ranges], dtype=np.int64)
    pos = np.searchsorted(fs, ids, side="right") - 1
    ok = (pos >= 0) & (ids <= ls[np.clip(pos, 0, None)])
    return ids[ok]


def count_hour(agg, trd, symbol):
    """made = sum of l - f + 1 over unique a; caught = unique t inside a kept range (Design steps 3, 4)."""
    ranges = ranges_of(agg, symbol)
    made = int(sum(li - fi + 1 for fi, li in ranges))
    caught = int(len(inside(np.unique(ids_of(trd, symbol, "t")), ranges)))
    return made, caught


def read_side(day, hour):
    """One side's real sealed hour files, only the needed columns (answers.toml input)."""
    folder = REAL_ROOT / f"day={day}"
    assert (folder / f"SEALED_{day}{hour:02d}.ok").exists(), f"{day} {hour} is not sealed"
    agg = pq.ParquetFile(str(folder / "aggTrade" / f"hour={hour:02d}.parquet")).read(columns=["symbol", "a", "f", "l"])
    trd = pq.ParquetFile(str(folder / "trade" / f"hour={hour:02d}.parquet")).read(columns=["symbol", "t"])
    return agg, trd


MAX_CROSSED = 10  # ruling btc_catch_rate_7 point 2: at most 10 ids across the 00:00 edge (meaning 3's handful)


def test_real_day_edge_midnight_00_00(capsys):
    """rulings btc_catch_rate_6 and _7, the day edge 00:00 UTC between 20261207 hour 23 and 20261208 hour 0:
    1. each side prints its own DAY HOUR, made and caught equal to the recount of that hour's files only (ruling 6);
    2. the ids of one side's trade file inside an f..l range of the other side are counted and named, and pass at
       most 10 across 00:00 (ruling 7 points 1-2; on 8 Dec: 8475872785-87, in 00Z of 20261208 inside 23Z of 20261207);
    3. those ids are missed in 20261207 23 and caught in neither hour (ruling 7 point 3);
    4. hour 24 is refused (Design step 2: hour 0-23)."""
    files = {day: read_side(day, hour) for day, hour in SIDES}
    ranges = {day: ranges_of(files[day][0], "BTCUSDT") for day, _ in SIDES}
    trades = {day: np.unique(ids_of(files[day][1], "BTCUSDT", "t")) for day, _ in SIDES}
    # ruling 7 points 1-2: the 00:00 edge, from the files alone
    crossed = {this: inside(trades[this], ranges[other]) for this, other in (("20261207", "20261208"),
                                                                             ("20261208", "20261207"))}
    n_crossed = sum(len(v) for v in crossed.values())
    named = {k: v.tolist()[:20] for k, v in crossed.items()}
    assert n_crossed <= MAX_CROSSED, f"00:00 edge: {n_crossed} ids crossed, more than {MAX_CROSSED}: {named}"
    # ruling 7 point 3: a 00Z id inside a 23Z range is missed in 23Z and caught in neither hour
    late_ids = crossed["20261208"]
    assert len(inside(late_ids, ranges["20261208"])) == 0, f"00:00 edge ids inside 00Z ranges too: {named}"
    assert not np.isin(late_ids, trades["20261207"]).any(), f"00:00 edge ids also in the 23Z trade file: {named}"
    early_ids = crossed["20261207"]
    assert len(inside(early_ids, ranges["20261207"])) == 0, f"00:00 edge ids inside 23Z ranges too: {named}"
    # ruling 6 point 1: each side its own line, equal to the recount of that hour's files only
    for day, hour in SIDES:
        made, caught = count_hour(*files[day], "BTCUSDT")
        rc, out = run_tool(["--root", str(REAL_ROOT), "--symbol", "BTCUSDT", day, str(hour)], capsys)
        assert rc == 0
        d, h, got = parse_line(out)
        assert (d, h) == (day, hour)  # ruling 6 point 1: "20261207 23" and "20261208 0"
        assert (int(got["made"]), int(got["caught"])) == (made, caught), named
        assert int(got["missed"]) == made - caught  # ruling 7 point 3: the edge ids sit in 23Z's missed
    # point 3: the hour 24 refusal stays
    rc, out = run_tool(["--root", str(REAL_ROOT), "--symbol", "BTCUSDT", "20261207", "24"], capsys)
    assert rc == 2 and out.startswith("unknown: bad argument")
