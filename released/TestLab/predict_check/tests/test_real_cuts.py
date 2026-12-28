"""T2 real-case tests for predict_check on the keeper's real cuts (tester5, 8 Dec 2026; REAL GATE).

The cuts are made by testlab/keeper/make_real_cut.py (TESTLAB 8 Dec 00:05Z), one coin-day each, read only through
guard_v9g. Columns as stored: coin (text), t (UTC timestamp, minute END), minute_t (int64 unix s), move_1m_pct
(100 x log price change over the minute; the first minute empty), cost_buy_10k, cost_sell_10k, <store>.<reading>.
The caller's input is made from them exactly: coin, minute_t int64 s, move = move_1m_pct / 100 (a fraction, as the
contract asks), one real reading, the real per-minute costs. The real_sample is CUT_SOL_20251014.parquet.
The forward return at horizon h of the reading at minute t is the sum of the moves of minutes t+60 .. t+60h.
"""

import calendar
import subprocess
import time
from pathlib import Path

import numpy as np
import pyarrow as pa
import pyarrow.parquet as pq
from scipy.stats import spearmanr

HOME = Path(__file__).resolve().parent.parent
LAB = next(p for p in HOME.parents if (p / "testlab" / "keeper" / "keeper.py").exists())
PY = LAB / "testlab" / ".venv_analysis" / "bin" / "python"
SRC = HOME / "src" / "predict_check.py"
REAL_GUARD = Path("${HOME_DIR}/volat_release/TestLab/day_guard/current/src"
                  "/guard_v9g.py")
CUTS = LAB / "testlab" / "real_cases" / "cuts"
REAL_SAMPLE = CUTS / "CUT_SOL_20251014.parquet"  # testlab/k set real_sample
REAL_DAY = "20251014"
OTHER_SAMPLES = [CUTS / "CUT_BTC_20251125.parquet", CUTS / "CUT_ETH_20260309.parquet",
                 CUTS / "CUT_HYPE_20260101.parquet"]


def run_tool(root, table, horizons, quantiles, out, extra=None):
    args = [str(PY), "-B", str(SRC), "--input", str(table), "--reading", "reading", "--move", "move",
            "--horizons", horizons, "--grid", "5", "--coin", "coin", "--time", "minute_t",
            "--guard", str(REAL_GUARD), "--out", str(out), "--quantiles", str(quantiles)]
    return subprocess.run(args + (extra or []), capture_output=True, text=True, timeout=900, cwd=root)


def ok(r):
    assert r.returncode == 0, (r.returncode, r.stdout[-2000:], r.stderr[-4000:])


def rows_of(path):
    return pq.ParquetFile(path).read().to_pylist()


def real_reading(paths):
    """The first <store>.<reading> column, by name, that is float, never empty and not flat in every cut."""
    files = [pq.ParquetFile(p) for p in paths]
    for name in sorted(set.intersection(*[set(f.schema_arrow.names) for f in files])):
        if "." not in name:
            continue
        cols = [f.read(columns=[name]).column(0) for f in files]
        if all(pa.types.is_floating(c.type) and c.null_count == 0 and len(set(c.to_pylist())) > 1 for c in cols):
            return name
    raise AssertionError(f"no common numeric reading in {paths}")


def real_table(paths, out):
    name = real_reading(paths)
    keep = ["coin", "minute_t", "move_1m_pct", name, "cost_buy_10k", "cost_sell_10k"]
    parts = [pq.ParquetFile(p).read(columns=keep) for p in paths]
    for t in parts:
        assert t.schema.field("minute_t").type == pa.int64(), t.schema
    rows = [r for t in parts for r in t.to_pylist() if r["move_1m_pct"] is not None]
    pq.write_table(pa.table({"coin": pa.array([r["coin"] for r in rows], pa.string()),
                             "minute_t": pa.array([r["minute_t"] for r in rows], pa.int64()),
                             "move": pa.array([r["move_1m_pct"] / 100 for r in rows], pa.float64()),
                             "reading": pa.array([r[name] for r in rows], pa.float64()),
                             "cbuy": pa.array([r["cost_buy_10k"] for r in rows], pa.float64()),
                             "csell": pa.array([r["cost_sell_10k"] for r in rows], pa.float64())}), out)
    return out


def same_day_cuts():
    """Every real cut of the real_sample's day: the coins of that day are the cross-section."""
    found = sorted(CUTS.glob(f"CUT_*_{REAL_DAY}.parquet"))
    assert REAL_SAMPLE in found, found
    assert len(found) >= 2, ("a cross-section needs real cuts of 2 or more coins on one day: "
                             f"ask TESTLAB for more {REAL_DAY} cuts", found)
    return found


def fwd_returns(rows, h):
    """Separate code: {(coin, t): sum of moves t+60..t+60h}, only when every one of those minutes is there."""
    move = {(r["coin"], r["minute_t"]): r["move"] for r in rows}
    out = {}
    for r in rows:
        keys = [(r["coin"], r["minute_t"] + 60 * j) for j in range(1, h + 1)]
        if all(k in move for k in keys):
            out[(r["coin"], r["minute_t"])] = sum(move[k] for k in keys)
    return out


def recount(rows, h, cost=False):
    """Per date (grid 5) the cross-section Spearman IC, and per coin (rho, n)."""
    fwd = fwd_returns(rows, h)
    buy = {(r["coin"], r["minute_t"]): r["cbuy"] for r in rows}
    sell = {(r["coin"], r["minute_t"]): r["csell"] for r in rows}
    dates, per = {}, {}
    for r in rows:
        key, exit_key = (r["coin"], r["minute_t"]), (r["coin"], r["minute_t"] + 60 * h)
        if (r["minute_t"] // 60) % 5 != 0 or key not in fwd:
            continue
        # Dispute 8 Dec 18:28Z: real cuts hold empty cost cells; a net return with an empty cost is missing, so the
        # row is dropped, never filled (ARCHITECTURE.md 5.4: forward return missing, the row is dropped).
        if cost and (buy[key] is None or sell[exit_key] is None):
            continue
        ret =fwd[key] - ((buy[key] + sell[exit_key]) / 10000 if cost else 0.0)
        dates.setdefault(r["minute_t"], []).append((r["reading"], ret))
        per.setdefault(r["coin"], []).append((r["reading"], ret))
    ics = [spearmanr([a for a, _ in v], [b for _, b in v])[0] for _, v in sorted(dates.items()) if len(v) > 1]
    coins = {c: (spearmanr([a for a, _ in v], [b for _, b in v])[0], len(v)) for c, v in per.items()}
    return ics, coins


def check_by_coin(out, h, want):
    got = {x["coin"]: (x["rho"], x["n"]) for x in rows_of(out / "by_coin.parquet") if x["horizon"] == h}
    assert set(got) == set(want), (got, want)
    for c, (rho, n) in want.items():
        assert got[c][1] == n and abs(got[c][0] - rho) <= 1e-9, (c, got[c], rho, n)


def test_real_one_allowed_day_of_the_real_cuts(tmp_path):
    cuts = same_day_cuts()
    path = real_table(cuts, tmp_path / "real.parquet")
    rows = rows_of(path)
    d0 = calendar.timegm(time.strptime(REAL_DAY, "%Y%m%d"))
    assert d0 < min(r["minute_t"] for r in rows) and max(r["minute_t"] for r in rows) <= d0 + 86400
    q = min(len(cuts), 5)
    out = tmp_path / "out"
    ok(run_tool(tmp_path, path, "1,5", q, out))
    by_q = rows_of(out / "by_quantile.parquet")
    assert sorted((x["horizon"], x["quantile"]) for x in by_q) == [(h, k) for h in (1, 5) for k in range(1, q + 1)]
    for h in (1, 5):
        ics, coins = recount(rows, h)
        row = next(x for x in by_q if x["horizon"] == h)
        assert row["n_dates"] == len(ics) and abs(row["ic_mean"] - float(np.mean(ics))) <= 1e-9, (row, len(ics))
        check_by_coin(out, h, coins)
    found = sorted(out.rglob("receipt*.parquet"))
    assert len(found) == 1, found
    rc = rows_of(found[0])[0]
    assert rc["result"] == "PASS" and rc["n_cases"] == 2 and rc["n_pass"] == 2, rc


def test_real_cost_table_from_the_real_costs(tmp_path):
    cuts = same_day_cuts()
    path = real_table(cuts, tmp_path / "real.parquet")
    out = tmp_path / "out"
    ok(run_tool(tmp_path, path, "5", min(len(cuts), 5), out, ["--cost", "table", "--cost-buy", "cbuy",
                                                              "--cost-sell", "csell"]))
    _, coins = recount(rows_of(path), 5, cost=True)
    check_by_coin(out, 5, coins)


def test_real_input_never_changed_and_only_allowed_days(tmp_path):
    """The other real samples are allowed coin-days in both halves: each cut file is only read, never changed."""
    before = {p: p.read_bytes() for p in [REAL_SAMPLE, *OTHER_SAMPLES]}
    cuts = same_day_cuts()
    ok(run_tool(tmp_path, real_table(cuts, tmp_path / "real.parquet"), "1", min(len(cuts), 5), tmp_path / "out"))
    for p, b in before.items():
        assert p.read_bytes() == b, p
