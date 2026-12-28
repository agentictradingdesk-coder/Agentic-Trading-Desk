"""Tests for rule_sweep, written at T2 from SCOPE.md, answers.toml (claims C1-C12), decisions.toml (D1-D9) and
ARCHITECTURE.md only, before the code. Each test names the claims it proves.

Where the B5 contract and the later decisions differ, these tests follow decisions.toml and ARCHITECTURE.md, which
section 19 of ARCHITECTURE.md hands to the tester: no --allowed-days argument, and every rule run long and short with
rules.parquet one row per rule_id and side (D2). Lab owner ruling rule_sweep_1 (end of ASK.md): the allowed list is
ALLOWED_DAYS.parquet in the folder of the required --guard GUARD_V9G.py (D8), and the cost comes from --round-trip
(default 0.0017) and --round-trip-coin COIN=FRACTION (D4); the code holds no path and no coin name.
Command: python -B src/rule_sweep.py --prices P --rules R --price-col COL --guard G --out OUT [--cost-from-table]
         [--round-trip F] [--round-trip-coin COIN=F ...]
Made-up price tables copy the real cut's types for coin, t, minute_t and the cost columns (REAL DATA rule), and use
coin-days the guard allows. One-minute move = price(t) / price(t-1) - 1 (ARCHITECTURE.md section 18).
vectorbt 1.2.2 with close prices only enters at the signal minute's close and exits at the close of the first minute
whose close reaches the target or stop, or at the exit minute of a time limit; the hand paths below are worked that way.
"""
import datetime
import math
import pathlib
import shutil
import subprocess
import sys
import tempfile
import time

import numpy as np
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq
import vectorbt as vbt
from hypothesis import HealthCheck, given, settings
from hypothesis import strategies as st

HOME = pathlib.Path(__file__).resolve().parent.parent
SCRIPT = HOME / "src" / "rule_sweep.py"
UTC = datetime.timezone.utc
GUARD_DIR = pathlib.Path("${HOME_DIR}/volat_release/TestLab/day_guard/current/src"
                         "")
GUARD = GUARD_DIR / "guard_v9g.py"  # ruling rule_sweep_1 point 1: given to the tool only as --guard
ALLOWED_FILE = GUARD_DIR / "ALLOWED_DAYS.parquet"  # decisions D8: the list in the folder of --guard (tests pick days)
COST = 0.0017  # decisions D4: measured round trip, the --round-trip default (ruling rule_sweep_1 point 2)
COST_HYPE = 0.0013  # decisions D4: HYPE round trip, passed as --round-trip-coin HYPE=0.0013 (ruling rule_sweep_1)
CUTOFF = datetime.date(2026, 6, 1)  # decisions D7: nothing on or after 1 Jun 2026
R11_LIMIT_S = 300.0  # testlab/keeper/RULES.md R11: seconds; over 5 minutes means redesign
TOL = 1e-9
TRADE_COLS = ["rule_id", "coin", "side", "entry_t", "exit_t", "entry_price", "exit_price", "worst_against",
              "best_for", "time_to_target_min", "first", "net_after_cost"]
RECEIPT_FIELDS = ["tool", "tool_fp", "check", "input_fp", "pass_line", "pass_line_utc", "started_utc", "result",
                  "n_cases", "n_pass", "n_fail", "run_s", "written_utc"]


def lab_root():
    """The first folder above the tests that holds testlab/real_cases (never a fixed depth: the notebook)."""
    for p in HOME.parents:
        if (p / "testlab" / "real_cases" / "cuts").is_dir():
            return p
    return HOME.parents[2]


LAB = lab_root()
REAL_CUT = LAB / "testlab" / "real_cases" / "cuts" / "CUT_SOL_20251014.parquet"  # keeper's cut through guard_v9g
REAL_SCHEMA = pq.read_schema(REAL_CUT)


def allowed_set():
    """(coin, date) pairs of the guard's list, read by separate code."""
    df = pq.ParquetFile(ALLOWED_FILE).read(columns=["coin", "day"]).to_pandas()
    days = pd.to_datetime(df["day"].astype(str)).dt.date
    return set(zip(df["coin"].astype(str), days))


ALLOWED = allowed_set()


def lab_day(ts):
    """decisions D9: a minute ending at t belongs to the UTC date of t minus 1 second."""
    return (ts - pd.Timedelta(seconds=1)).date()


def minutes(day, n, start=1):
    """n minute ends from day 00:{start} on, UTC."""
    d0 = pd.Timestamp(day, tz="UTC")
    return [d0 + pd.Timedelta(minutes=start + i) for i in range(n)]


def prices_table(coin, ts, px, sig, buy=None, sell=None, extra=None):
    """A price table in the real cut's types: coin, t, minute_t as stored, the price, one reading, cost columns."""
    n = len(ts)
    secs = [int(x.timestamp()) for x in ts]
    cols = {
        "coin": pa.array([coin] * n).cast(REAL_SCHEMA.field("coin").type),
        "t": pa.array(pd.DatetimeIndex(ts)).cast(REAL_SCHEMA.field("t").type),
        "minute_t": pa.array(secs, type=pa.int64()).cast(REAL_SCHEMA.field("minute_t").type),
        "px": pa.array(px, type=pa.float64()),
        "sig": pa.array(sig, type=pa.float64()),
        "cost_buy_10k": pa.array(buy if buy is not None else [0.0] * n).cast(REAL_SCHEMA.field("cost_buy_10k").type),
        "cost_sell_10k": pa.array(sell if sell is not None else [0.0] * n).cast(REAL_SCHEMA.field("cost_sell_10k").type),
    }
    if extra:
        cols.update(extra)
    return pa.table(cols)


def rules_table(rows):
    keys = ["rule_id", "entry_reading", "entry_op", "entry_level", "side", "target_pct", "stop_pct", "time_limit_min"]
    data = {k: [r[k] for r in rows] for k in keys}
    return pa.table({
        "rule_id": pa.array(data["rule_id"], type=pa.string()),
        "entry_reading": pa.array(data["entry_reading"], type=pa.string()),
        "entry_op": pa.array(data["entry_op"], type=pa.string()),
        "entry_level": pa.array(data["entry_level"], type=pa.float64()),
        "side": pa.array(data["side"], type=pa.string()),
        "target_pct": pa.array(data["target_pct"], type=pa.float64()),
        "stop_pct": pa.array(data["stop_pct"], type=pa.float64()),
        "time_limit_min": pa.array(data["time_limit_min"], type=pa.int64()),
    })


def rule(rid, tp, sl, limit, reading="sig", op=">=", level=1.0):
    return dict(rule_id=rid, entry_reading=reading, entry_op=op, entry_level=level, side="long", target_pct=tp,
                stop_pct=sl, time_limit_min=limit)


def to_ts(v):
    if v is None:
        return None
    if isinstance(v, (int, np.integer)):
        return pd.Timestamp(int(v), unit="s", tz="UTC")
    t = pd.Timestamp(v)
    return t.tz_localize("UTC") if t.tzinfo is None else t.tz_convert("UTC")


class Case:
    def __init__(self, prices, rules):
        self.dir = pathlib.Path(tempfile.mkdtemp(prefix="rule_sweep_case_"))
        (self.dir / "in").mkdir()
        self.prices = self.dir / "in" / "prices.parquet"
        self.rules = self.dir / "in" / "rules.parquet"
        pq.write_table(prices, self.prices)
        pq.write_table(rules_table(rules), self.rules)
        self.out = self.dir / "out"
        self.out.mkdir()

    def run(self, price_col="px", cost_from_table=False, guard=GUARD, cost_args=()):
        args = ["--prices", self.prices, "--rules", self.rules, "--price-col", price_col, "--guard", guard,
                "--out", self.out, *cost_args]
        if cost_from_table:
            args.append("--cost-from-table")
        return subprocess.run([sys.executable, "-B", str(SCRIPT), *map(str, args)], capture_output=True, text=True,
                              timeout=900, cwd=str(LAB))

    def trades(self):
        return pq.ParquetFile(self.out / "trades.parquet").read().to_pylist()

    def rule_rows(self):
        return pq.ParquetFile(self.out / "rules.parquet").read().to_pylist()

    def trade(self, rid, side):
        got = [r for r in self.trades() if r["rule_id"] == rid and r["side"] == side]
        assert len(got) == 1, got
        return got[0]

    def receipts(self):
        return [pq.ParquetFile(f).read().to_pylist()[0] for f in sorted(self.out.rglob("receipt_*.parquet"))]

    def done(self):
        shutil.rmtree(self.dir, ignore_errors=True)


def recount_path(px, i, j, sign):
    """Separate code: worst, best (signed fractions of entry price over minutes i+1..j, worst capped at 0 from above,
    best at 0 from below) and the signed sum of one-minute moves i+1..j."""
    moves = [sign * (px[k] / px[i] - 1) for k in range(i + 1, j + 1)]
    worst = min([0.0] + moves)
    best = max([0.0] + moves)
    gross = sign * sum(px[k] / px[k - 1] - 1 for k in range(i + 1, j + 1))
    return worst, best, gross


def refused(c, r):
    assert r.returncode != 0
    assert not (c.out / "trades.parquet").exists()
    assert not (c.out / "rules.parquet").exists()
    assert all(x["result"] != "PASS" for x in c.receipts())


SOL_DAY = datetime.date(2025, 10, 14)  # the keeper's real cut coin-day (message 20261207T225419Z_keeper_142b44)


# ---------------------------------------------------------------- known answers, worked by hand


def test_known_target_long_stop_short_c2_c4_c5_c6():
    """C2 C4 C5 C6: long hits the 1% target at minute 2 (103), short hits its 2% stop at the same minute."""
    assert ("SOL", SOL_DAY) in ALLOWED
    px = [100, 99.5, 103, 104, 104, 104, 104, 104]
    sig = [1, 0, 0, 0, 0, 0, 0, 0]
    ts = minutes(SOL_DAY, len(px))
    c = Case(prices_table("SOL", ts, px, sig), [rule("A", 0.01, 0.02, 5)])
    try:
        r = c.run()
        assert r.returncode == 0, r.stderr
        assert list(c.trades()[0].keys()) == TRADE_COLS
        gross = (99.5 / 100 - 1) + (103 / 99.5 - 1)
        lg = c.trade("A", "long")
        assert lg["first"] == "target"
        assert to_ts(lg["entry_t"]) == ts[0] and to_ts(lg["exit_t"]) == ts[2]
        assert lg["entry_price"] == 100 and lg["exit_price"] == 103
        assert abs(lg["worst_against"] - (-0.005)) < TOL and abs(lg["best_for"] - 0.03) < TOL
        assert lg["time_to_target_min"] == 2
        assert abs(lg["net_after_cost"] - (gross - COST)) < TOL
        sh = c.trade("A", "short")
        assert sh["first"] == "stop"
        assert to_ts(sh["exit_t"]) == ts[2] and sh["exit_price"] == 103
        assert abs(sh["worst_against"] - (-0.03)) < TOL and abs(sh["best_for"] - 0.005) < TOL
        assert sh["time_to_target_min"] is None
        assert abs(sh["net_after_cost"] - (-gross - COST)) < TOL
    finally:
        c.done()


def test_known_target_short_stop_long_c2():
    """C2: the mirror path: short reaches its 1% target at 97, long its 2% stop."""
    px = [100, 100.5, 97, 96, 96, 96]
    ts = minutes(SOL_DAY, len(px))
    c = Case(prices_table("SOL", ts, px, [1, 0, 0, 0, 0, 0]), [rule("D", 0.01, 0.02, 4)])
    try:
        r = c.run()
        assert r.returncode == 0, r.stderr
        sh = c.trade("D", "short")
        assert sh["first"] == "target" and to_ts(sh["exit_t"]) == ts[2] and sh["exit_price"] == 97
        assert sh["time_to_target_min"] == 2
        lg = c.trade("D", "long")
        assert lg["first"] == "stop" and to_ts(lg["exit_t"]) == ts[2] and lg["exit_price"] == 97
    finally:
        c.done()


def test_known_time_limit_and_open_c2_c4():
    """C2 C4: wide target and stop: a 3-minute limit ends the trade at entry plus 3 minutes; a 10-minute limit on a
    4-minute path leaves the trade open at the last minute."""
    px = [100, 100.2, 99.9, 100.3, 100.1, 100.0, 100.2, 100.1]
    ts = minutes(SOL_DAY, len(px))
    c = Case(prices_table("SOL", ts, px, [1, 0, 0, 0, 0, 0, 0, 0]),
             [rule("B", 0.05, 0.05, 3), rule("C", 0.05, 0.05, 30)])
    try:
        r = c.run()
        assert r.returncode == 0, r.stderr
        for side, sign in (("long", 1), ("short", -1)):
            b = c.trade("B", side)
            assert b["first"] == "time_limit"
            assert to_ts(b["exit_t"]) == ts[0] + pd.Timedelta(minutes=3) and b["exit_price"] == 100.3
            worst, best, gross = recount_path(px, 0, 3, sign)
            assert abs(b["worst_against"] - worst) < TOL and abs(b["best_for"] - best) < TOL
            assert abs(b["net_after_cost"] - (gross - COST)) < TOL
            assert b["time_to_target_min"] is None
            o = c.trade("C", side)
            assert o["first"] == "open" and to_ts(o["exit_t"]) == ts[-1] and o["exit_price"] == px[-1]
        lw, lb, _ = recount_path(px, 0, 3, 1)
        assert abs(lw - (-0.001)) < TOL and abs(lb - 0.003) < TOL  # the hand values the recount must give
    finally:
        c.done()


def test_known_hype_cost_c6():
    """C6: on a HYPE coin-day, with the lab's --round-trip-coin HYPE=0.0013, the round trip is 0.13 percent."""
    days = sorted(d for c, d in ALLOWED if c == "HYPE")
    assert days
    px = [100, 99.5, 103, 104]
    ts = minutes(days[0], len(px))
    c = Case(prices_table("HYPE", ts, px, [1, 0, 0, 0]), [rule("H", 0.01, 0.02, 3)])
    try:
        r = c.run(cost_args=("--round-trip-coin", f"HYPE={COST_HYPE}"))
        assert r.returncode == 0, r.stderr
        gross = (99.5 / 100 - 1) + (103 / 99.5 - 1)
        assert abs(c.trade("H", "long")["net_after_cost"] - (gross - COST_HYPE)) < TOL
    finally:
        c.done()


def test_known_round_trip_coin_named_by_caller_c6():
    """C6 D4 (ruling rule_sweep_1 point 2): the costs come from the arguments only. --round-trip 0.002 for coins not
    named, --round-trip-coin given twice (BTC=0.0005, HYPE=0.0009): SOL pays 0.002, BTC 0.0005, HYPE 0.0009, so no
    coin name or HYPE number sits in the code; without the arguments HYPE pays the 0.0017 default."""
    px = [100, 99.5, 103, 104]
    gross = (99.5 / 100 - 1) + (103 / 99.5 - 1)
    want = {"SOL": 0.002, "BTC": 0.0005, "HYPE": 0.0009}  # test values, not the lab's
    tabs = []
    for coin in want:
        d = SOL_DAY if coin == "SOL" else sorted(x for cn, x in ALLOWED if cn == coin)[0]
        tabs.append(prices_table(coin, minutes(d, len(px)), px, [1, 0, 0, 0]))
    c = Case(pa.concat_tables(tabs), [rule("K", 0.01, 0.02, 3)])
    try:
        r = c.run(cost_args=("--round-trip", "0.002", "--round-trip-coin", "BTC=0.0005",
                             "--round-trip-coin", "HYPE=0.0009"))
        assert r.returncode == 0, r.stderr
        got = {t["coin"]: t["net_after_cost"] for t in c.trades() if t["side"] == "long"}
        assert set(got) == set(want)
        for coin, cost in want.items():
            assert abs(got[coin] - (gross - cost)) < TOL, coin
    finally:
        c.done()
    c = Case(tabs[2], [rule("K", 0.01, 0.02, 3)])
    try:
        r = c.run()
        assert r.returncode == 0, r.stderr
        assert abs(c.trade("K", "long")["net_after_cost"] - (gross - COST)) < TOL
    finally:
        c.done()


def test_known_cost_from_table_c6():
    """C6 D4: --cost-from-table takes cost to buy 10k at the entry minute plus cost to sell 10k at the exit minute,
    over 10k."""
    px = [100, 99.5, 103, 104]
    buy = [1.0, 2.0, 3.0, 4.0]
    sell = [10.0, 20.0, 30.0, 40.0]
    ts = minutes(SOL_DAY, len(px))
    c = Case(prices_table("SOL", ts, px, [1, 0, 0, 0], buy=buy, sell=sell), [rule("T", 0.01, 0.02, 3)])
    try:
        r = c.run(cost_from_table=True)
        assert r.returncode == 0, r.stderr
        gross = (99.5 / 100 - 1) + (103 / 99.5 - 1)
        assert abs(c.trade("T", "long")["net_after_cost"] - (gross - (1.0 + 30.0) / 10000)) < TOL
    finally:
        c.done()


def test_known_rules_summary_and_no_trade_c7_c9():
    """C7 C9: rules.parquet one row per rule and side; a rule whose level is never reached has trades 0 and empty
    win_rate and net_per_trade; the receipt counts the trades and the wins."""
    px = [100, 99.5, 103, 104, 104, 104]
    ts = minutes(SOL_DAY, len(px))
    c = Case(prices_table("SOL", ts, px, [1, 0, 0, 0, 0, 0]),
             [rule("A", 0.01, 0.02, 4), rule("Z", 0.01, 0.02, 4, level=99.0)])
    try:
        assert c.run().returncode == 0
        rows = {(x["rule_id"], x["side"]): x for x in c.rule_rows()}
        assert set(rows) == {("A", "long"), ("A", "short"), ("Z", "long"), ("Z", "short")}
        for side in ("long", "short"):
            z = rows[("Z", side)]
            assert z["trades"] == 0 and z["win_rate"] is None and z["net_per_trade"] is None
            tr = [t for t in c.trades() if t["rule_id"] == "A" and t["side"] == side]
            a = rows[("A", side)]
            assert a["trades"] == len(tr) == 1
            assert abs(a["win_rate"] - sum(t["net_after_cost"] > 0 for t in tr) / len(tr)) < TOL
            assert abs(a["net_per_trade"] - tr[0]["net_after_cost"]) < TOL
        rec = c.receipts()
        assert len(rec) == 1 and list(rec[0].keys()) == RECEIPT_FIELDS
        assert rec[0]["check"] == "rule_sweep" and rec[0]["result"] == "PASS"
        trades = c.trades()
        wins = sum(t["net_after_cost"] > 0 for t in trades)
        assert rec[0]["n_cases"] == len(trades) and rec[0]["n_pass"] == wins and rec[0]["n_fail"] == len(trades) - wins
    finally:
        c.done()


def test_known_entry_op_le_c3():
    """C3: with <= a trade enters only where the reading is at or below the level."""
    px = [100, 100.1, 100.2, 100.3, 100.4, 100.5]
    sig = [5, 5, 0.5, 5, 5, 5]
    ts = minutes(SOL_DAY, len(px))
    c = Case(prices_table("SOL", ts, px, sig), [rule("L", 0.5, 0.5, 2, op="<=", level=0.5)])
    try:
        assert c.run().returncode == 0
        for side in ("long", "short"):
            assert to_ts(c.trade("L", side)["entry_t"]) == ts[2]
    finally:
        c.done()


# ---------------------------------------------------------------- planted wrong inputs and the guard


def edge_day():
    """An allowed (coin, day) whose next day is not allowed, from the guard's list."""
    for coin, d in sorted(ALLOWED):
        if (coin, d + datetime.timedelta(days=1)) not in ALLOWED:
            return coin, d
    raise AssertionError("no edge day in the guard list")


def test_planted_day_edge_minute_ending_midnight_belongs_to_day_before_c8_c10():
    """C8 C10 D9: on an allowed day whose next day is not allowed, the minute ending 00:00 of the next day is the
    allowed day's last minute and runs; one more minute (ending 00:01 of the next day) stops the run."""
    coin, d = edge_day()
    nxt = pd.Timestamp(d + datetime.timedelta(days=1), tz="UTC")
    ts = [nxt - pd.Timedelta(minutes=3 - i) for i in range(4)]  # 23:57 .. 00:00
    assert lab_day(ts[-1]) == d
    px = [100, 100.1, 100.2, 100.3]
    ok = Case(prices_table(coin, ts, px, [1, 0, 0, 0]), [rule("E", 0.5, 0.5, 2)])
    bad = Case(prices_table(coin, ts + [nxt + pd.Timedelta(minutes=1)], px + [100.4], [1, 0, 0, 0, 0]),
               [rule("E", 0.5, 0.5, 2)])
    try:
        r = ok.run()
        assert r.returncode == 0, r.stderr
        refused(bad, bad.run())
    finally:
        ok.done()
        bad.done()


def test_planted_disallowed_coin_day_c8():
    """C8: one row on a coin-day the guard does not allow stops the run, never a skip."""
    d = SOL_DAY
    while ("SOL", d) in ALLOWED:
        d += datetime.timedelta(days=1)
    ts = minutes(SOL_DAY, 4) + minutes(d, 1, start=5)
    c = Case(prices_table("SOL", ts, [100, 100.1, 100.2, 100.3, 100.4], [1, 0, 0, 0, 0]), [rule("X", 0.5, 0.5, 2)])
    ok = Case(prices_table("SOL", ts[:4], [100, 100.1, 100.2, 100.3], [1, 0, 0, 0]), [rule("X", 0.5, 0.5, 2)])
    try:
        refused(c, c.run())
        r = ok.run()  # the same table without the disallowed row runs, so the refusal is that row
        assert r.returncode == 0, r.stderr
    finally:
        c.done()
        ok.done()


def planted_guard(folder, drop=None, with_list=True):
    """A planted guard folder (ruling rule_sweep_1, tester line): a copy of the guard file plus its own
    ALLOWED_DAYS.parquet, the real list in its stored types with the (coin, day) pair drop taken out."""
    folder.mkdir()
    shutil.copyfile(GUARD, folder / GUARD.name)
    if with_list:
        tab = pq.ParquetFile(ALLOWED_FILE).read()
        coins = [str(x) for x in tab.column("coin").to_pylist()]
        days = pd.to_datetime(pd.Series([str(x) for x in tab.column("day").to_pylist()])).dt.date
        keep = [(cn, d) != drop for cn, d in zip(coins, days)]
        pq.write_table(tab.filter(pa.array(keep)), folder / ALLOWED_FILE.name)
    return folder / GUARD.name


def test_planted_guard_folder_list_used_c8():
    """C8 D8: the allowed list is the one in the folder of --guard. A planted guard whose list lacks SOL 14 Oct 2025
    refuses a table the real guard runs; a planted guard folder with no ALLOWED_DAYS.parquet stops the run with
    exit 2 and no tables."""
    ts = minutes(SOL_DAY, 4)
    tab = prices_table("SOL", ts, [100, 100.1, 100.2, 100.3], [1, 0, 0, 0])
    ok = Case(tab, [rule("G", 0.5, 0.5, 2)])
    lacks = Case(tab, [rule("G", 0.5, 0.5, 2)])
    nolist = Case(tab, [rule("G", 0.5, 0.5, 2)])
    try:
        r = ok.run()  # control: the real guard allows this day
        assert r.returncode == 0, r.stderr
        refused(lacks, lacks.run(guard=planted_guard(lacks.dir / "guard", drop=("SOL", SOL_DAY))))
        r = nolist.run(guard=planted_guard(nolist.dir / "guard", with_list=False))
        refused(nolist, r)
        assert r.returncode == 2
    finally:
        ok.done()
        lacks.done()
        nolist.done()


def test_cutoff_row_on_first_of_june_2026_c8():
    """C8 D7: a row on 1 Jun 2026 stops the run with no tables."""
    ts = minutes(SOL_DAY, 3) + minutes(CUTOFF, 1, start=1)
    c = Case(prices_table("SOL", ts, [100, 100.1, 100.2, 100.3], [1, 0, 0, 0]), [rule("X", 0.5, 0.5, 2)])
    ok = Case(prices_table("SOL", ts[:3], [100, 100.1, 100.2], [1, 0, 0]), [rule("X", 0.5, 0.5, 2)])
    try:
        refused(c, c.run())
        r = ok.run()  # the same table without the 1 Jun 2026 row runs
        assert r.returncode == 0, r.stderr
    finally:
        c.done()
        ok.done()


def test_planted_missing_price_column_and_bad_op():
    """A price column or reading that is not in the table, or an entry_op other than >= and <=, is refused."""
    ts = minutes(SOL_DAY, 4)
    tab = prices_table("SOL", ts, [100, 100.1, 100.2, 100.3], [1, 0, 0, 0])
    for kw, rules in (({"price_col": "nope"}, [rule("X", 0.5, 0.5, 2)]),
                      ({}, [rule("X", 0.5, 0.5, 2, reading="nope")]),
                      ({}, [rule("X", 0.5, 0.5, 2, op="==")])):
        c = Case(tab, rules)
        try:
            refused(c, c.run(**kw))
        finally:
            c.done()
    ok = Case(tab, [rule("X", 0.5, 0.5, 2)])
    try:
        r = ok.run()  # the good price column, reading and op run
        assert r.returncode == 0, r.stderr
    finally:
        ok.done()


def test_planted_inputs_unchanged_writes_only_in_out_c11():
    """C11: the inputs keep their bytes and nothing new appears beside them."""
    ts = minutes(SOL_DAY, 6)
    c = Case(prices_table("SOL", ts, [100, 99.5, 103, 104, 104, 104], [1, 0, 0, 0, 0, 0]), [rule("A", 0.01, 0.02, 4)])
    try:
        before = (c.prices.read_bytes(), c.rules.read_bytes())
        assert c.run().returncode == 0
        assert (c.prices.read_bytes(), c.rules.read_bytes()) == before
        assert sorted(x.name for x in (c.dir / "in").iterdir()) == ["prices.parquet", "rules.parquet"]
        assert sorted(x.name for x in c.dir.iterdir()) == ["in", "out"]
    finally:
        c.done()


# ---------------------------------------------------------------- properties and recount


def random_case(seed, n, coins=("SOL",)):
    rng = np.random.default_rng(seed)
    days = {"SOL": SOL_DAY}
    for coin in coins:
        if coin not in days:
            days[coin] = sorted(d for c, d in ALLOWED if c == coin)[0]
    tabs, paths = [], {}
    for coin in coins:
        px = list(100 * np.exp(np.cumsum(rng.normal(0, 0.004, n))))
        sig = list(rng.uniform(0, 1, n))
        ts = minutes(days[coin], n)
        tabs.append(prices_table(coin, ts, px, sig))
        paths[coin] = (px, ts)
    return pa.concat_tables(tabs), paths


def check_trades_against_recount(c, paths, rules_by_id, n):
    """Every trade row recounted by separate code from the one-minute prices (C4 C5 C6)."""
    for t in c.trades():
        px, times = paths[t["coin"]]
        where = {x: k for k, x in enumerate(times)}
        i = where[to_ts(t["entry_t"])]
        j = where[to_ts(t["exit_t"])]
        assert 0 <= i <= j < n
        sign = 1 if t["side"] == "long" else -1
        worst, best, gross = recount_path(px, i, j, sign)
        assert t["worst_against"] <= 0 <= t["best_for"]
        assert abs(t["worst_against"] - worst) < 1e-9 and abs(t["best_for"] - best) < 1e-9
        assert abs(t["net_after_cost"] - (gross - COST)) < 1e-9
        assert abs(t["entry_price"] - px[i]) < 1e-9 and abs(t["exit_price"] - px[j]) < 1e-9
        assert t["first"] in ("target", "stop", "time_limit", "open")
        if t["time_to_target_min"] is not None:
            assert 0 < t["time_to_target_min"] <= j - i
        rl = rules_by_id[t["rule_id"]]
        if t["first"] == "time_limit":
            assert j - i == rl["time_limit_min"]
        else:
            assert j - i <= rl["time_limit_min"]


@settings(max_examples=6, deadline=None, suppress_health_check=[HealthCheck.too_slow])
@given(seed=st.integers(0, 100_000), tp=st.sampled_from([0.002, 0.005, 0.01]), sl=st.sampled_from([0.002, 0.006]),
       limit=st.integers(1, 20), level=st.sampled_from([0.5, 0.8, 0.95]))
def test_property_paths_and_summary_c4_c5_c7(seed, tp, sl, limit, level):
    """C4 C5 C7: on random paths every trade's path columns hold their rules and recount, and rules.parquet sums them."""
    n = 120
    tab, paths = random_case(seed, n)
    rl = [rule("P", tp, sl, limit, level=level)]
    c = Case(tab, rl)
    try:
        r = c.run()
        assert r.returncode == 0, r.stderr
        check_trades_against_recount(c, paths, {"P": rl[0]}, n)
        for row in c.rule_rows():
            tr = [t for t in c.trades() if t["rule_id"] == row["rule_id"] and t["side"] == row["side"]]
            assert row["trades"] == len(tr)
            if tr:
                assert 0 <= row["win_rate"] <= 1
                assert abs(row["net_per_trade"] - sum(t["net_after_cost"] for t in tr) / len(tr)) < 1e-9
    finally:
        c.done()


def test_recount_against_direct_vectorbt_two_coins_c1():
    """C1: with a time limit longer than the data, each coin's trades equal a direct vectorbt call on that coin's
    prices alone, long and short; no trade of one coin reads another coin."""
    n = 150
    coins = ("SOL", "BTC")
    tab, paths = random_case(11, n, coins)
    rl = rule("V", 0.006, 0.004, 10_000, level=0.85)
    c = Case(tab, [rl])
    try:
        r = c.run()
        assert r.returncode == 0, r.stderr
        sig_all = tab.to_pandas()
        for coin in coins:
            sub = sig_all[sig_all["coin"] == coin]
            idx = pd.DatetimeIndex([to_ts(x) for x in sub["t"]])
            close = pd.Series(paths[coin][0], index=idx)
            entries = pd.Series(sub["sig"].to_numpy() >= 0.85, index=idx)
            for side, direction in (("long", "longonly"), ("short", "shortonly")):
                pf = vbt.Portfolio.from_signals(close, entries, False, tp_stop=0.006, sl_stop=0.004,
                                                direction=direction, freq="1min")
                want = [(to_ts(x["Entry Timestamp"]), to_ts(x["Exit Timestamp"]), x["Avg Entry Price"],
                         x["Avg Exit Price"]) for x in pf.trades.records_readable.to_dict("records")]
                got = sorted((to_ts(t["entry_t"]), to_ts(t["exit_t"]), t["entry_price"], t["exit_price"])
                             for t in c.trades() if t["coin"] == coin and t["side"] == side)
                assert len(got) == len(want) and len(want) > 0
                for g, w in zip(got, sorted(want)):
                    assert g[0] == w[0] and g[1] == w[1]
                    assert abs(g[2] - w[2]) < 1e-9 and abs(g[3] - w[3]) < 1e-9
        check_trades_against_recount(c, paths, {"V": rl}, n)
    finally:
        c.done()


def test_property_same_rows_any_order_c12():
    """C12: a rerun gives the same rows, and shuffled input rows give the same rows."""
    tab, _ = random_case(5, 100, ("SOL", "BTC"))
    perm = np.random.default_rng(1).permutation(tab.num_rows)
    a = Case(tab, [rule("S", 0.005, 0.005, 8, level=0.8)])
    b = Case(tab.take(pa.array(perm)), [rule("S", 0.005, 0.005, 8, level=0.8)])
    try:
        assert a.run().returncode == 0
        first = (a.trades(), a.rule_rows())
        shutil.rmtree(a.out)
        a.out.mkdir()
        assert a.run().returncode == 0
        assert (a.trades(), a.rule_rows()) == first

        def key(rows):
            return sorted(rows, key=lambda x: tuple(str(x[k]) for k in sorted(x)))

        assert b.run().returncode == 0
        assert key(b.trades()) == key(first[0]) and key(b.rule_rows()) == key(first[1])
    finally:
        a.done()
        b.done()


# ---------------------------------------------------------------- chance line


def test_chance_shuffled_real_moves_net_near_minus_cost():
    """chance_line: on the real cut's one-minute moves shuffled, a rule has no edge: its mean net before costs is
    within four standard errors of zero, so net_per_trade sits near minus the cost."""
    tab = pq.ParquetFile(REAL_CUT).read(columns=["coin", "t", "minute_t", "move_1m_pct", "cost_buy_10k", "cost_sell_10k"])
    mv = np.nan_to_num(np.asarray(tab.column("move_1m_pct").to_numpy(), dtype=float))
    rng = np.random.default_rng(2026)
    mv = rng.permutation(mv)
    px = list(100 * np.exp(np.cumsum(mv / 100)))  # move_1m_pct is 100 x log change (keeper message 666ba5)
    sig = list(rng.uniform(0, 1, len(px)))
    ts = [to_ts(x) for x in tab.column("t").to_pylist()]
    c = Case(prices_table("SOL", ts, px, sig), [rule("N", 0.003, 0.003, 15, level=0.9)])
    try:
        r = c.run()
        assert r.returncode == 0, r.stderr
        for side in ("long", "short"):
            nets = np.array([t["net_after_cost"] for t in c.trades() if t["side"] == side]) + COST
            assert len(nets) >= 30
            se = nets.std(ddof=1) / math.sqrt(len(nets))
            assert abs(nets.mean()) <= 4 * se
    finally:
        c.done()


# ---------------------------------------------------------------- real data


def real_prices():
    """The keeper's real cut (made through guard_v9g) with a price column the caller adds from its own moves:
    px = 100 x exp of the running sum of move_1m_pct / 100, the first minute's empty move taken as 0."""
    tab = pq.ParquetFile(REAL_CUT).read()
    mv = np.nan_to_num(np.asarray(tab.column("move_1m_pct").to_numpy(), dtype=float))
    px = 100 * np.exp(np.cumsum(mv / 100))
    return tab.append_column("px", pa.array(px, type=pa.float64())), list(px)


def real_reading(tab):
    names = sorted(f.name for f in tab.schema
                   if "." in f.name and (pa.types.is_floating(f.type) or pa.types.is_integer(f.type)))
    for nm in names:
        x = np.asarray(tab.column(nm).to_numpy(), dtype=float)
        if np.isfinite(x).sum() > 600 and np.nanstd(x) > 0:
            return nm, float(np.nanquantile(x, 0.9))
    raise AssertionError("no usable reading")


def test_real_sol_cut_with_guard_day_edge_c1_c4_c6_c10():
    """C4 C6 C10 on the real cut: it holds the minute ending 00:00 of the next day (the guard day edge, D9), the run
    accepts it, and every trade recounts from the real prices."""
    tab, px = real_prices()
    ts = [to_ts(x) for x in tab.column("t").to_pylist()]
    assert max(ts) == pd.Timestamp(SOL_DAY + datetime.timedelta(days=1), tz="UTC")
    assert {lab_day(x) for x in ts} == {SOL_DAY}
    nm, level = real_reading(tab)
    rl = [rule("R1", 0.004, 0.004, 30, reading=nm, level=level), rule("R2", 0.01, 0.005, 60, reading=nm, op="<=",
                                                                        level=level)]
    c = Case(tab, rl)
    try:
        r = c.run()
        assert r.returncode == 0, r.stderr
        assert len(c.trades()) > 0
        check_trades_against_recount(c, {"SOL": (px, ts)}, {x["rule_id"]: x for x in rl}, len(px))
        assert len(c.rule_rows()) == 4
    finally:
        c.done()


def test_speed_real_day_four_rules_under_r11():
    """R11: one real coin-day with four rules runs inside the rule's limit."""
    tab, _ = real_prices()
    nm, level = real_reading(tab)
    rl = [rule(f"S{i}", 0.002 * (i + 1), 0.003, 20 * (i + 1), reading=nm, level=level) for i in range(4)]
    c = Case(tab, rl)
    try:
        t0 = time.monotonic()
        r = c.run()
        secs = time.monotonic() - t0
        assert r.returncode == 0, r.stderr
        assert secs < R11_LIMIT_S
    finally:
        c.done()
