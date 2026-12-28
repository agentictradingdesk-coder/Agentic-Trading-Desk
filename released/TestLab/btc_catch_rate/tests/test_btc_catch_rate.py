"""T2 tests for btc_catch_rate, written from answers.toml, SCOPE.md and ASK.md (never from src/).

Every rule names its source beside it. The tool is imported as `import btc_catch_rate` (the keeper's
conftest puts src/ on the path); it is imported lazily so the tester's own recount is checked first.
Planted tables copy the real recorder schema by reading the real_sample files' schema (REAL GATE).
"""

import importlib
import inspect
import os
import subprocess
import sys
import tempfile
import time
from functools import lru_cache
from pathlib import Path

import numpy as np
import pyarrow as pa
import pyarrow.compute as pc
import pyarrow.parquet as pq
import pytest
from hypothesis import HealthCheck, given, settings
from hypothesis import strategies as st

# The recorder's sealed store (answers.toml real_sample, real_days; ASK.md "Data it reads").
REAL_ROOT = Path("${HOME_DIR}/dev/TradingPlatform/volat-agent/forensics/_feed_ssd/feed_v2/sealed")
REAL_AGG = REAL_ROOT / "day=20261207" / "aggTrade" / "hour=16.parquet"
REAL_TRADE = REAL_ROOT / "day=20261207" / "trade" / "hour=16.parquet"
LINE_KEYS = ["made", "caught", "missed", "pct", "late", "late_files"]


# ---------------------------------------------------------------- helpers


def tool():
    """The tool module, imported only when a test needs it."""
    return importlib.import_module("btc_catch_rate")


def run_tool(argv, capsys):
    """Run the tool's main in-process; returns (exit code, stdout)."""
    mod = tool()
    old = sys.argv
    sys.argv = ["btc_catch_rate.py", *argv]
    try:
        params = inspect.signature(mod.main).parameters
        rc = mod.main(argv) if params else mod.main()
    except SystemExit as stop:
        rc = stop.code
    finally:
        sys.argv = old
    out = capsys.readouterr().out
    return (0 if rc is None else rc), out


def parse_line(out):
    """Split the one printed line (answers.toml output_row) into its parts."""
    lines = [x for x in out.splitlines() if x.strip()]
    assert len(lines) == 1, f"one line expected, got {lines!r}"  # ask Not its job: "it prints one line"
    parts = lines[0].split()
    assert len(parts) == 8, parts
    found = dict(p.split("=", 1) for p in parts[2:])
    assert list(found) == LINE_KEYS, parts  # Design step 6: the order of the fields
    return parts[0], int(parts[1]), found


@lru_cache(maxsize=None)
def real_columns(path, cols):
    """Read the needed columns of one real file, as stored."""
    return pq.ParquetFile(str(path)).read(columns=list(cols))


def ids_of(table, symbol, col):
    """One int64 id column of one symbol's rows."""
    rows = table.filter(pc.equal(table.column("symbol").cast(pa.string()), symbol))
    return rows.column(col).to_numpy().astype(np.int64)


def recount(agg_tables, trade_tables, symbol):
    """The tester's separate recount: expand each unique aggregate into its ids, then exact set membership.

    made = sum of l - f + 1 over unique a; caught = unique t inside some kept [f, l] (ASK.md Design steps 3, 4;
    Meanings decided 2; ruling btc_catch_rate_2). Different code from the tool's sort-and-search design.
    """
    a = np.concatenate([ids_of(t, symbol, "a") for t in agg_tables])
    f = np.concatenate([ids_of(t, symbol, "f") for t in agg_tables])
    last = np.concatenate([ids_of(t, symbol, "l") for t in agg_tables])
    pairs = {}
    for ai, fi, li in zip(a.tolist(), f.tolist(), last.tolist()):
        pairs[ai] = (fi, li)
    if not pairs:
        return 0, 0
    fs = np.array([p[0] for p in pairs.values()], dtype=np.int64)
    ls = np.array([p[1] for p in pairs.values()], dtype=np.int64)
    sizes = ls - fs + 1
    made = int(sizes.sum())
    starts = np.repeat(fs, sizes)
    offsets = np.arange(made, dtype=np.int64) - np.repeat(np.cumsum(sizes) - sizes, sizes)
    made_ids = starts + offsets
    t = np.unique(np.concatenate([ids_of(x, symbol, "t") for x in trade_tables]))
    caught = int(np.isin(t, made_ids).sum())
    return made, caught


def pct_text(made, caught):
    """100 * caught / made, one decimal (Meanings decided 4)."""
    return f"{100 * caught / made:.1f}"


@lru_cache(maxsize=None)
def real_schema(kind):
    """The real recorder schema of one stream (REAL GATE: made-up tables copy it exactly)."""
    path = REAL_AGG if kind == "aggTrade" else REAL_TRADE
    return pq.ParquetFile(str(path)).schema_arrow


@lru_cache(maxsize=None)
def real_template(kind):
    """One real row of one stream, to fill the columns a planted table does not set."""
    path = REAL_AGG if kind == "aggTrade" else REAL_TRADE
    batch = next(pq.ParquetFile(str(path)).iter_batches(batch_size=1))
    return pa.Table.from_batches([batch])


def make_table(kind, values):
    """A planted table with the real schema; values maps column -> list (symbol, a, f, l or symbol, t)."""
    schema = real_schema(kind)
    n = len(next(iter(values.values())))
    template = real_template(kind)
    arrays = []
    for field in schema:
        if field.name in values:
            arrays.append(pa.array(values[field.name], type=field.type))
        else:
            arrays.append(template.column(field.name).take(pa.array([0] * n)).combine_chunks())
    return pa.Table.from_arrays(arrays, schema=schema)


def plant_hour(root, day, hour, aggs, trades, sealed=True):
    """Write one planted sealed hour: day=D/aggTrade/hour=HH.parquet, day=D/trade/hour=HH.parquet, seal mark."""
    folder = Path(root) / f"day={day}"
    (folder / "aggTrade").mkdir(parents=True, exist_ok=True)
    (folder / "trade").mkdir(parents=True, exist_ok=True)
    if aggs is not None:
        pq.write_table(make_table("aggTrade", aggs), str(folder / "aggTrade" / f"hour={hour:02d}.parquet"))
    if trades is not None:
        pq.write_table(make_table("trade", trades), str(folder / "trade" / f"hour={hour:02d}.parquet"))
    if sealed:
        # The real mark holds one line: stamp, hash, "all 16 streams"; the tool checks existence only.
        (folder / f"SEALED_{day}{hour:02d}.ok").write_text("2026-01-01T00:10:00Z\t0000\tall 16 streams\n")
    return folder


def aggs_of(symbol_rows):
    """Columns symbol, a, f, l from a list of (symbol, a, f, l)."""
    return {
        "symbol": [r[0] for r in symbol_rows],
        "a": [r[1] for r in symbol_rows],
        "f": [r[2] for r in symbol_rows],
        "l": [r[3] for r in symbol_rows],
    }


def trades_of(symbol_rows):
    """Columns symbol, t from a list of (symbol, t)."""
    return {"symbol": [r[0] for r in symbol_rows], "t": [r[1] for r in symbol_rows]}


# The small known hour: BTCUSDT made 3 + 1 + 5 = 9; caught 10 11 13 20 21 22 = 6 (22 twice, 15 and 30 outside).
# ETHUSDT rows overlap the ids and must be left out (Design steps 3, 4: rows kept where symbol == SYMBOL).
KNOWN_AGGS = [
    ("BTCUSDT", 1, 10, 12),
    ("BTCUSDT", 2, 13, 13),
    ("BTCUSDT", 3, 20, 24),
    ("ETHUSDT", 1, 10, 100),
]
KNOWN_TRADES = [
    ("BTCUSDT", 10), ("BTCUSDT", 11), ("BTCUSDT", 13), ("BTCUSDT", 20), ("BTCUSDT", 21),
    ("BTCUSDT", 22), ("BTCUSDT", 22), ("BTCUSDT", 15), ("BTCUSDT", 30), ("ETHUSDT", 12), ("ETHUSDT", 24),
]


def planted_root(tmp_path, aggs=KNOWN_AGGS, trades=KNOWN_TRADES, sealed=True):
    """A planted sealed root with one hour 20260101 14."""
    root = tmp_path / "sealed"
    plant_hour(root, "20260101", 14, aggs_of(aggs), trades_of(trades), sealed=sealed)
    return root


def tree(root):
    """Every file under root with its size and mtime."""
    return sorted((str(p), p.stat().st_size, p.stat().st_mtime_ns) for p in Path(root).rglob("*"))


# ---------------------------------------------------------------- real (REAL GATE)


def test_real_known_hour14_example1(capsys):
    """ask Example 1, ruling btc_catch_rate_1 point 1: the exact line for 20261207 14 BTCUSDT."""
    agg = real_columns(REAL_ROOT / "day=20261207" / "aggTrade" / "hour=14.parquet", ("symbol", "a", "f", "l"))
    trd = real_columns(REAL_ROOT / "day=20261207" / "trade" / "hour=14.parquet", ("symbol", "t"))
    assert recount([agg], [trd], "BTCUSDT") == (770580, 768441)  # ruling btc_catch_rate_1 point 4: my recount
    rc, out = run_tool(["--root", str(REAL_ROOT), "--symbol", "BTCUSDT", "20261207", "14"], capsys)
    assert rc == 0
    assert out.strip() == "20261207 14 made=770580 caught=768441 missed=2139 pct=99.7 late=no late_files=0"


def test_real_known_hour16_example2(capsys):
    """ask Example 2, ruling btc_catch_rate_1 point 1: the exact line for 20261207 16 BTCUSDT, one late file."""
    agg = real_columns(REAL_AGG, ("symbol", "a", "f", "l"))
    trd = real_columns(REAL_TRADE, ("symbol", "t"))
    assert recount([agg], [trd], "BTCUSDT") == (702565, 307460)  # ruling btc_catch_rate_1 point 4: my recount
    rc, out = run_tool(["--root", str(REAL_ROOT), "--symbol", "BTCUSDT", "20261207", "16"], capsys)
    assert rc == 0
    assert out.strip() == "20261207 16 made=702565 caught=307460 missed=395105 pct=43.8 late=no late_files=1"


def test_real_recount_late_hour16(capsys):
    """Meanings decided 1, ruling btc_catch_rate_2: --late adds every late file of the hour to both sides."""
    day = REAL_ROOT / "day=20261207"
    agg_late = sorted((day / "aggTrade").glob("hour=16.late_by_*.parquet"))
    trd_late = sorted((day / "trade").glob("hour=16.late_by_*.parquet"))
    assert len(agg_late) == 1  # ruling btc_catch_rate_1: late_files=1 at 16Z
    aggs = [real_columns(p, ("symbol", "a", "f", "l")) for p in [REAL_AGG, *agg_late]]
    trds = [real_columns(p, ("symbol", "t")) for p in [REAL_TRADE, *trd_late]]
    made, caught = recount(aggs, trds, "BTCUSDT")
    rc, out = run_tool(["--root", str(REAL_ROOT), "--symbol", "BTCUSDT", "20261207", "16", "--late"], capsys)
    assert rc == 0
    d, h, got = parse_line(out)
    assert (d, h) == ("20261207", 16)
    assert (int(got["made"]), int(got["caught"]), int(got["missed"])) == (made, caught, made - caught)
    assert got["pct"] == pct_text(made, caught)
    assert got["late"] == "yes" and got["late_files"] == "1"


def test_real_recount_second_symbol_other_hour(capsys):
    """Design Generic, claims 3: a second symbol on a sealed hour not in the examples (first half, ruling 3)."""
    day = REAL_ROOT / "day=20261123"
    assert (day / "SEALED_2026112316.ok").exists()
    agg = real_columns(day / "aggTrade" / "hour=16.parquet", ("symbol", "a", "f", "l"))
    trd = real_columns(day / "trade" / "hour=16.parquet", ("symbol", "t"))
    symbols = pc.value_counts(agg.column("symbol").cast(pa.string())).to_pylist()
    others = sorted((s for s in symbols if s["values"] != "BTCUSDT"), key=lambda s: -s["counts"])
    assert others, "the real hour holds a second symbol"
    symbol = others[0]["values"]
    made, caught = recount([agg], [trd], symbol)
    late_n = len(list((day / "aggTrade").glob("hour=16.late_by_*.parquet")))
    rc, out = run_tool(["--root", str(REAL_ROOT), "--symbol", symbol, "20261123", "16"], capsys)
    assert rc == 0
    assert out.strip() == (
        f"20261123 16 made={made} caught={caught} missed={made - caught} "
        f"pct={pct_text(made, caught)} late=no late_files={late_n}"
    )


def test_real_day_edge_hours_00_and_23(capsys):
    """The guard's day edge, as this tool cuts it: hour 0 and hour 23 of 20261207 are read from day=20261207
    (hour=00.parquet, hour=23.parquet), never from the next or the day before (answers.toml real_days, input;
    Meanings decided 3: each side its own hour file)."""
    day = REAL_ROOT / "day=20261207"
    for hour in (0, 23):
        agg = real_columns(day / "aggTrade" / f"hour={hour:02d}.parquet", ("symbol", "a", "f", "l"))
        trd = real_columns(day / "trade" / f"hour={hour:02d}.parquet", ("symbol", "t"))
        made, caught = recount([agg], [trd], "BTCUSDT")
        rc, out = run_tool(["--root", str(REAL_ROOT), "--symbol", "BTCUSDT", "20261207", str(hour)], capsys)
        assert rc == 0
        d, h, got = parse_line(out)
        assert (d, h) == ("20261207", hour)
        assert (int(got["made"]), int(got["caught"])) == (made, caught)
    rc, out = run_tool(["--root", str(REAL_ROOT), "--symbol", "BTCUSDT", "20261207", "24"], capsys)
    assert rc == 2 and out.startswith("unknown: bad argument")  # Design step 2: hour 0-23 only


# ---------------------------------------------------------------- known answers


def test_known_small_hour(tmp_path, capsys):
    """Design steps 3-6: made 9, caught 6 (dup t once, t outside every range left out, other symbol left out)."""
    root = planted_root(tmp_path)
    rc, out = run_tool(["--root", str(root), "--symbol", "BTCUSDT", "20260101", "14"], capsys)
    assert rc == 0
    assert out.strip() == "20260101 14 made=9 caught=6 missed=3 pct=66.7 late=no late_files=0"


def test_known_other_symbol_same_files(tmp_path, capsys):
    """Design Generic: the symbol comes from the argument; ETHUSDT made 91, caught 12 and 24 = 2."""
    root = planted_root(tmp_path)
    rc, out = run_tool(["--root", str(root), "--symbol", "ETHUSDT", "20260101", "14"], capsys)
    assert rc == 0
    assert out.strip() == "20260101 14 made=91 caught=2 missed=89 pct=2.2 late=no late_files=0"


def test_known_full_catch_prints_100(tmp_path, capsys):
    """Meanings decided 4: every trade caught prints missed=0 pct=100.0."""
    root = planted_root(tmp_path, aggs=[("BTCUSDT", 7, 1, 3)], trades=[("BTCUSDT", 1), ("BTCUSDT", 2), ("BTCUSDT", 3)])
    rc, out = run_tool(["--root", str(root), "--symbol", "BTCUSDT", "20260101", "14"], capsys)
    assert rc == 0
    assert out.strip() == "20260101 14 made=3 caught=3 missed=0 pct=100.0 late=no late_files=0"


def test_known_near_full_not_rounded_away(tmp_path, capsys):
    """Meanings decided 4: 9999 of 10000 prints pct=100.0 but missed=1, so the loss stays visible."""
    trades = [("BTCUSDT", t) for t in range(1, 10000)]
    root = planted_root(tmp_path, aggs=[("BTCUSDT", 1, 1, 10000)], trades=trades)
    rc, out = run_tool(["--root", str(root), "--symbol", "BTCUSDT", "20260101", "14"], capsys)
    assert rc == 0
    assert out.strip() == "20260101 14 made=10000 caught=9999 missed=1 pct=100.0 late=no late_files=0"


def test_known_late_files(tmp_path, capsys):
    """Meanings decided 1, ruling btc_catch_rate_1 point 2 and _2: late files counted in aggTrade/ only for the hour;
    off by default, on --late added to both sides before de-duplication."""
    root = planted_root(tmp_path)
    folder = root / "day=20260101"
    late_aggs = aggs_of([("BTCUSDT", 3, 20, 24), ("BTCUSDT", 4, 30, 31)])  # a=3 again, same f l; a=4 new: made +2
    late_trds = trades_of([("BTCUSDT", 31), ("BTCUSDT", 22)])  # 31 new caught; 30 already in the hour file
    pq.write_table(make_table("aggTrade", late_aggs), str(folder / "aggTrade" / "hour=14.late_by_2026010115.parquet"))
    pq.write_table(make_table("trade", late_trds), str(folder / "trade" / "hour=14.late_by_2026010115.parquet"))
    # another hour's late file is not this hour's
    pq.write_table(make_table("aggTrade", late_aggs), str(folder / "aggTrade" / "hour=15.late_by_2026010116.parquet"))
    rc, out = run_tool(["--root", str(root), "--symbol", "BTCUSDT", "20260101", "14"], capsys)
    assert rc == 0
    assert out.strip() == "20260101 14 made=9 caught=6 missed=3 pct=66.7 late=no late_files=1"
    rc, out = run_tool(["--root", str(root), "--symbol", "BTCUSDT", "20260101", "14", "--late"], capsys)
    assert rc == 0
    # made 9 + 2 = 11; caught 6 + 30 + 31 = 8
    assert out.strip() == "20260101 14 made=11 caught=8 missed=3 pct=72.7 late=yes late_files=1"


def test_known_late_files_never_opened_without_flag(tmp_path, capsys):
    """answers.toml input (4): without --late the late files are only counted, never opened."""
    root = planted_root(tmp_path)
    agg_dir = root / "day=20260101" / "aggTrade"
    (agg_dir / "hour=14.late_by_2026010115.parquet").write_bytes(b"not a parquet file")
    (agg_dir / "hour=14.late_by_2026010116.parquet").write_bytes(b"not a parquet file")
    (root / "day=20260101" / "trade" / "hour=14.late_by_2026010115.parquet").write_bytes(b"not parquet")
    rc, out = run_tool(["--root", str(root), "--symbol", "BTCUSDT", "20260101", "14"], capsys)
    assert rc == 0
    assert out.strip() == "20260101 14 made=9 caught=6 missed=3 pct=66.7 late=no late_files=2"


# ---------------------------------------------------------------- planted faults


def test_planted_unsealed_hour(tmp_path, capsys):
    """ask Example 3, Design step 2: no seal mark -> unknown: hour not sealed, exit 2, no number."""
    root = planted_root(tmp_path, sealed=False)
    rc, out = run_tool(["--root", str(root), "--symbol", "BTCUSDT", "20260101", "14"], capsys)
    assert rc == 2
    assert out.strip() == "unknown: hour not sealed"


def test_planted_other_hour_sealed_only(tmp_path, capsys):
    """Design step 2: the mark must be this hour's own SEALED_DAYHH.ok; another hour's mark does not open it."""
    root = planted_root(tmp_path, sealed=False)
    (root / "day=20260101" / "SEALED_2026010113.ok").write_text("x\n")
    rc, out = run_tool(["--root", str(root), "--symbol", "BTCUSDT", "20260101", "14"], capsys)
    assert rc == 2
    assert out.strip() == "unknown: hour not sealed"


@pytest.mark.parametrize("stream", ["aggTrade", "trade"])
def test_planted_missing_hour_file(tmp_path, capsys, stream):
    """Design step 2: a missing hour file -> unknown: missing FILE (its path), exit 2, no number."""
    root = planted_root(tmp_path)
    gone = root / "day=20260101" / stream / "hour=14.parquet"
    gone.unlink()
    rc, out = run_tool(["--root", str(root), "--symbol", "BTCUSDT", "20260101", "14"], capsys)
    assert rc == 2
    assert out.startswith("unknown: missing ")
    assert f"{stream}/hour=14.parquet" in out
    assert "made=" not in out


@pytest.mark.parametrize(
    "day,hour",
    [("2026-01-01", "14"), ("202601", "14"), ("20261301", "14"), ("20260101", "24"), ("20260101", "-1"),
     ("20260101", "x")],
)
def test_planted_bad_argument(tmp_path, capsys, day, hour):
    """Design step 2, ask Input (DAY YYYYMMDD, HOUR 0-23): unknown: bad argument WHAT, exit 2, no number."""
    root = planted_root(tmp_path)
    rc, out = run_tool(["--root", str(root), "--symbol", "BTCUSDT", day, hour], capsys)
    assert rc == 2
    assert out.startswith("unknown: bad argument")
    assert "made=" not in out


def test_planted_symbol_without_aggregates(tmp_path, capsys):
    """Design step 5: made = 0 -> unknown: no SYMBOL aggregates in the hour, exit 2, never pct of 0."""
    root = planted_root(tmp_path)
    rc, out = run_tool(["--root", str(root), "--symbol", "SOLUSDT", "20260101", "14"], capsys)
    assert rc == 2
    assert out.strip() == "unknown: no SOLUSDT aggregates in the hour"


def test_planted_repeated_identical_aggregate(tmp_path, capsys):
    """Design step 3, ASK Generic: a repeated identical aggregate is counted once."""
    root = planted_root(tmp_path, aggs=KNOWN_AGGS + [("BTCUSDT", 3, 20, 24), ("BTCUSDT", 1, 10, 12)])
    rc, out = run_tool(["--root", str(root), "--symbol", "BTCUSDT", "20260101", "14"], capsys)
    assert rc == 0
    assert out.strip() == "20260101 14 made=9 caught=6 missed=3 pct=66.7 late=no late_files=0"


@pytest.mark.parametrize("bad", [("BTCUSDT", 3, 20, 25), ("BTCUSDT", 3, 19, 24)])
def test_planted_differing_aggregate(tmp_path, capsys, bad):
    """Design step 3: one a with a different l or f -> unknown: aggregate A differs between rows, exit 3."""
    root = planted_root(tmp_path, aggs=KNOWN_AGGS + [bad])
    rc, out = run_tool(["--root", str(root), "--symbol", "BTCUSDT", "20260101", "14"], capsys)
    assert rc == 3
    assert out.strip() == "unknown: aggregate 3 differs between rows"


def test_planted_same_a_other_symbol_not_a_clash(tmp_path, capsys):
    """Design step 3: rows are kept where symbol == SYMBOL first, so ETHUSDT's a=1 with other f, l is no clash."""
    root = planted_root(tmp_path)
    rc, out = run_tool(["--root", str(root), "--symbol", "BTCUSDT", "20260101", "14"], capsys)
    assert rc == 0
    assert out.startswith("20260101 14 made=9 ")


def test_planted_trade_outside_every_range(tmp_path, capsys):
    """Meanings decided 2: trade ids outside every kept range never count, so caught <= made, pct <= 100."""
    trades = [("BTCUSDT", t) for t in (10, 11, 12, 13, 20, 21, 22, 23, 24, 1, 2, 14, 19, 25, 99)]
    root = planted_root(tmp_path, trades=trades)
    rc, out = run_tool(["--root", str(root), "--symbol", "BTCUSDT", "20260101", "14"], capsys)
    assert rc == 0
    assert out.strip() == "20260101 14 made=9 caught=9 missed=0 pct=100.0 late=no late_files=0"


def test_planted_writes_no_file(tmp_path, capsys):
    """ask Not its job, Design Never recompute: it writes no file anywhere and prints one line."""
    root = planted_root(tmp_path)
    cwd = Path.cwd()
    work = tmp_path / "cwd"
    work.mkdir()
    before = tree(root)
    os.chdir(work)
    try:
        rc, out = run_tool(["--root", str(root), "--symbol", "BTCUSDT", "20260101", "14"], capsys)
    finally:
        os.chdir(cwd)
    assert rc == 0
    assert len(out.splitlines()) == 1
    assert tree(root) == before
    assert list(work.iterdir()) == []


# ---------------------------------------------------------------- cut-off


def test_cutoff_next_hour_never_read(tmp_path, capsys):
    """Meanings decided 3: each side is its own hour file; the next hour is never read. A caught trade sitting in
    hour 15's trade file counts as missed for hour 14, and a broken hour 15 does not stop hour 14."""
    root = planted_root(tmp_path)
    folder = root / "day=20260101"
    (folder / "trade" / "hour=15.parquet").write_bytes(b"broken next hour")
    (folder / "aggTrade" / "hour=15.parquet").write_bytes(b"broken next hour")
    rc, out = run_tool(["--root", str(root), "--symbol", "BTCUSDT", "20260101", "14"], capsys)
    assert rc == 0
    assert out.strip() == "20260101 14 made=9 caught=6 missed=3 pct=66.7 late=no late_files=0"


def test_cutoff_next_day_hour00_not_this_day(tmp_path, capsys):
    """answers.toml input: DAY HOUR names day=DAY/hour=HH only; 20260102 00 is never read for 20260101 23."""
    root = tmp_path / "sealed"
    plant_hour(root, "20260101", 23, aggs_of([("BTCUSDT", 1, 1, 4)]), trades_of([("BTCUSDT", 1), ("BTCUSDT", 2)]))
    plant_hour(root, "20260102", 0, aggs_of([("BTCUSDT", 2, 5, 9)]), trades_of([("BTCUSDT", 3), ("BTCUSDT", 5)]))
    rc, out = run_tool(["--root", str(root), "--symbol", "BTCUSDT", "20260101", "23"], capsys)
    assert rc == 0
    assert out.strip() == "20260101 23 made=4 caught=2 missed=2 pct=50.0 late=no late_files=0"
    rc, out = run_tool(["--root", str(root), "--symbol", "BTCUSDT", "20260102", "0"], capsys)
    assert rc == 0
    d, h, got = parse_line(out)
    assert (d, h) == ("20260102", 0)
    assert (got["made"], got["caught"]) == ("5", "1")


# ---------------------------------------------------------------- property and recount


@st.composite
def hour_case(draw):
    """Random non-overlapping aggregates (trade ids are sequential, B3 outside row), with repeats, and random t."""
    n = draw(st.integers(min_value=1, max_value=25))
    gaps = draw(st.lists(st.integers(0, 4), min_size=n, max_size=n))
    sizes = draw(st.lists(st.integers(1, 6), min_size=n, max_size=n))
    start = draw(st.integers(0, 10**12))
    rows, cur = [], start
    for i in range(n):
        cur += gaps[i]
        rows.append(("BTCUSDT", 1000 + i, cur, cur + sizes[i] - 1))
        cur += sizes[i]
    repeats = draw(st.lists(st.sampled_from(rows), max_size=5))
    other = [("ETHUSDT", 1000, start, start + 50)]
    span = list(range(start - 3, cur + 3))
    ts = draw(st.lists(st.sampled_from(span), max_size=60))
    trades = [("BTCUSDT", t) for t in ts] + [("ETHUSDT", start + 1)]
    return rows + repeats + other, trades


@settings(max_examples=40, deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture])
@given(case=hour_case())
def test_property_counts_rules(capsys, case):
    """Meanings decided 2 and 4: caught <= made, missed = made - caught, pct = 100*caught/made one decimal,
    pct <= 100, late=no, late_files=0; and the tool equals the separate recount."""
    aggs, trades = case
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp) / "sealed"
        plant_hour(root, "20260101", 14, aggs_of(aggs), trades_of(trades))
        rc, out = run_tool(["--root", str(root), "--symbol", "BTCUSDT", "20260101", "14"], capsys)
        agg_t = make_table("aggTrade", aggs_of(aggs))
        trd_t = make_table("trade", trades_of(trades))
    assert rc == 0
    d, h, got = parse_line(out)
    made, caught = int(got["made"]), int(got["caught"])
    assert (made, caught) == recount([agg_t], [trd_t], "BTCUSDT")
    assert 0 <= caught <= made
    assert int(got["missed"]) == made - caught
    assert got["pct"] == pct_text(made, caught)
    assert float(got["pct"]) <= 100.0
    assert (got["late"], got["late_files"]) == ("no", "0")


@settings(max_examples=15, deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture])
@given(case=hour_case())
def test_property_same_line_every_run(capsys, case):
    """ARCHITECTURE N5 and 6.7: the line depends only on the files and arguments; a re-run prints the same."""
    aggs, trades = case
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp) / "sealed"
        plant_hour(root, "20260101", 14, aggs_of(aggs), trades_of(trades))
        argv = ["--root", str(root), "--symbol", "BTCUSDT", "20260101", "14"]
        first = run_tool(argv, capsys)
        second = run_tool(argv, capsys)
    assert first == second


def test_recount_real_hour16_by_other_code(capsys):
    """measure: made, caught, missed and pct equal the tester's separate pyarrow recount (ruling btc_catch_rate_1
    point 4), here by a pyarrow-only route: group_by a for made, is_in on expanded ids for caught."""
    agg = real_columns(REAL_AGG, ("symbol", "a", "f", "l"))
    trd = real_columns(REAL_TRADE, ("symbol", "t"))
    btc = agg.filter(pc.equal(agg.column("symbol").cast(pa.string()), "BTCUSDT"))
    grouped = btc.group_by("a").aggregate([("f", "min"), ("f", "max"), ("l", "min"), ("l", "max")])
    assert pc.all(pc.equal(grouped.column("f_min"), grouped.column("f_max"))).as_py()
    assert pc.all(pc.equal(grouped.column("l_min"), grouped.column("l_max"))).as_py()
    sizes = pc.add(pc.subtract(grouped.column("l_min"), grouped.column("f_min")), 1)
    made = pc.sum(sizes).as_py()
    t = pc.unique(trd.filter(pc.equal(trd.column("symbol").cast(pa.string()), "BTCUSDT")).column("t"))
    made_ids = pa.array(np.concatenate([
        np.arange(f, l_ + 1, dtype=np.int64)
        for f, l_ in zip(grouped.column("f_min").to_pylist(), grouped.column("l_min").to_pylist())
    ]))
    caught = pc.sum(pc.is_in(t.cast(pa.int64()), value_set=made_ids)).as_py()
    assert (made, caught) == (702565, 307460)  # ruling btc_catch_rate_1 point 1
    rc, out = run_tool(["--root", str(REAL_ROOT), "--symbol", "BTCUSDT", "20261207", "16"], capsys)
    assert rc == 0
    d, h, got = parse_line(out)
    assert (int(got["made"]), int(got["caught"]), int(got["missed"])) == (made, caught, made - caught)
    assert got["pct"] == pct_text(made, caught)


# ---------------------------------------------------------------- speed


def lab_python():
    """Scribe's python, testlab/.venv_analysis/bin/python (answers.toml command), found by walking up."""
    for parent in Path(__file__).resolve().parents:
        cand = parent / "testlab" / ".venv_analysis" / "bin" / "python"
        if cand.exists():
            return str(cand)
    return sys.executable


def test_speed_one_hour_under_5s():
    """Design Speed budget: BTCUSDT 20261207 16 under 5 s, measured on the whole command as with time."""
    src = Path(tool().__file__).resolve()
    argv = [lab_python(), "-B", str(src), "--root", str(REAL_ROOT), "--symbol", "BTCUSDT", "20261207", "16"]
    start = time.perf_counter()
    done = subprocess.run(argv, capture_output=True, text=True, timeout=60, check=False)
    took = time.perf_counter() - start
    assert done.returncode == 0, done.stderr
    assert done.stdout.strip().startswith("20261207 16 made=702565 caught=307460")
    assert took < 5.0, f"{took:.2f} s"
