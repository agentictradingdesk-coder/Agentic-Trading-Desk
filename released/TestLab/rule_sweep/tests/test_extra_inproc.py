"""T3 extra tests for rule_sweep: the same claims as tests/test_rule_sweep.py, but the tool is run in this process
(rule_sweep.main), so the lines it runs are counted and planted faults in it can be caught. Hand answers are the
ones worked in test_rule_sweep.py; costs are decisions D4 (0.0017 default)."""
import datetime
import runpy
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pyarrow as pa
import pytest

import test_rule_sweep as T

HOME = Path(__file__).resolve().parent.parent
if str(HOME / "src") not in sys.path:
    sys.path.append(str(HOME / "src"))  # the keeper puts src/ first; this is only the fallback

import rule_sweep  # noqa: E402

TOL = 1e-9


def run_in(c, capsys, price_col="px", cost_from_table=False, guard=T.GUARD, cost_args=()):
    """The tool's main in this process, on a test_rule_sweep Case; returns (exit code, stdout, stderr)."""
    args = ["--prices", c.prices, "--rules", c.rules, "--price-col", price_col, "--guard", guard, "--out", c.out,
            *cost_args]
    if cost_from_table:
        args.append("--cost-from-table")
    capsys.readouterr()
    rc = rule_sweep.main([str(a) for a in args])
    got = capsys.readouterr()
    return rc, got.out, got.err


@pytest.fixture(autouse=True)
def lab_cwd(monkeypatch):
    monkeypatch.chdir(T.LAB)


def test_extra_known_target_stop_both_sides(capsys):
    """C2 C4 C5 C6: long target and short stop at minute 2, worked by hand; stdout names trades.parquet."""
    px = [100, 99.5, 103, 104, 104, 104, 104, 104]
    ts = T.minutes(T.SOL_DAY, len(px))
    c = T.Case(T.prices_table("SOL", ts, px, [1, 0, 0, 0, 0, 0, 0, 0]), [T.rule("A", 0.01, 0.02, 5)])
    try:
        rc, out, err = run_in(c, capsys)
        assert rc == 0, err
        assert out.splitlines()[0] == str(c.out / "trades.parquet")
        assert list(c.trades()[0].keys()) == T.TRADE_COLS
        gross = (99.5 / 100 - 1) + (103 / 99.5 - 1)
        lg = c.trade("A", "long")
        assert lg["first"] == "target" and T.to_ts(lg["exit_t"]) == ts[2]
        assert lg["entry_price"] == 100 and lg["exit_price"] == 103
        assert abs(lg["worst_against"] + 0.005) < TOL and abs(lg["best_for"] - 0.03) < TOL
        assert lg["time_to_target_min"] == 2
        assert abs(lg["net_after_cost"] - (gross - T.COST)) < TOL
        sh = c.trade("A", "short")
        assert sh["first"] == "stop" and T.to_ts(sh["exit_t"]) == ts[2]
        assert abs(sh["worst_against"] + 0.03) < TOL and abs(sh["best_for"] - 0.005) < TOL
        assert sh["time_to_target_min"] is None
        assert abs(sh["net_after_cost"] - (-gross - T.COST)) < TOL
        rec = c.receipts()
        assert len(rec) == 1 and rec[0]["result"] == "PASS" and rec[0]["check"] == "rule_sweep"
        assert rec[0]["n_cases"] == 2 and rec[0]["n_pass"] == 1 and rec[0]["n_fail"] == 1
        assert rec[0]["pass_line"] == rule_sweep.PASS_LINE
    finally:
        c.done()


def test_extra_known_mirror_short_target(capsys):
    """C2: short reaches its 1% target at 97, long its 2% stop."""
    px = [100, 100.5, 97, 96, 96, 96]
    ts = T.minutes(T.SOL_DAY, len(px))
    c = T.Case(T.prices_table("SOL", ts, px, [1, 0, 0, 0, 0, 0]), [T.rule("D", 0.01, 0.02, 4)])
    try:
        rc, _, err = run_in(c, capsys)
        assert rc == 0, err
        sh = c.trade("D", "short")
        assert sh["first"] == "target" and sh["exit_price"] == 97 and sh["time_to_target_min"] == 2
        lg = c.trade("D", "long")
        assert lg["first"] == "stop" and lg["exit_price"] == 97
    finally:
        c.done()


def test_extra_known_time_limit_open_and_le(capsys):
    """C2 C3 C4: a 3-minute limit ends at entry + 3; a 30-minute limit leaves the trade open; <= enters at or below."""
    px = [100, 100.2, 99.9, 100.3, 100.1, 100.0, 100.2, 100.1]
    sig = [1, 5, 5, 5, 5, 5, 0.5, 5]
    ts = T.minutes(T.SOL_DAY, len(px))
    c = T.Case(T.prices_table("SOL", ts, px, sig),
               [T.rule("B", 0.05, 0.05, 3, level=1.0, op="<="), T.rule("C", 0.05, 0.05, 30, level=5.0)])
    try:
        rc, _, err = run_in(c, capsys)
        assert rc == 0, err
        for side, sign in (("long", 1), ("short", -1)):
            bs = [t for t in c.trades() if t["rule_id"] == "B" and t["side"] == side]
            assert [T.to_ts(t["entry_t"]) for t in bs] == [ts[0], ts[6]]
            b = bs[0]
            assert b["first"] == "time_limit" and T.to_ts(b["exit_t"]) == ts[3] and b["exit_price"] == 100.3
            worst, best, gross = T.recount_path(px, 0, 3, sign)
            assert abs(b["worst_against"] - worst) < TOL and abs(b["best_for"] - best) < TOL
            assert abs(b["net_after_cost"] - (gross - T.COST)) < TOL
            assert bs[1]["first"] == "open" and T.to_ts(bs[1]["exit_t"]) == ts[7]
            o = c.trade("C", side)
            assert T.to_ts(o["entry_t"]) == ts[1]
            assert o["first"] == "open" and T.to_ts(o["exit_t"]) == ts[-1] and o["exit_price"] == px[-1]
    finally:
        c.done()


def test_extra_costs_by_coin_and_table(capsys):
    """C6 D4: --round-trip and --round-trip-coin per coin; --cost-from-table buy at entry plus sell at exit over 10k."""
    px = [100, 99.5, 103, 104]
    gross = (99.5 / 100 - 1) + (103 / 99.5 - 1)
    want = {"SOL": 0.002, "BTC": 0.0005, "HYPE": 0.0009}  # test values, not the lab's
    tabs = []
    for coin in want:
        d = T.SOL_DAY if coin == "SOL" else sorted(x for cn, x in T.ALLOWED if cn == coin)[0]
        tabs.append(T.prices_table(coin, T.minutes(d, len(px)), px, [1, 0, 0, 0]))
    c = T.Case(pa.concat_tables(tabs), [T.rule("K", 0.01, 0.02, 3)])
    try:
        rc, _, err = run_in(c, capsys, cost_args=("--round-trip", "0.002", "--round-trip-coin", "BTC=0.0005",
                                                  "--round-trip-coin", "HYPE=0.0009"))
        assert rc == 0, err
        got = {t["coin"]: t["net_after_cost"] for t in c.trades() if t["side"] == "long"}
        assert set(got) == set(want)
        for coin, cost in want.items():
            assert abs(got[coin] - (gross - cost)) < TOL, coin
    finally:
        c.done()
    tab = T.prices_table("SOL", T.minutes(T.SOL_DAY, 4), px, [1, 0, 0, 0], buy=[1.0, 2.0, 3.0, 4.0],
                         sell=[10.0, 20.0, 30.0, 40.0])
    c = T.Case(tab, [T.rule("T", 0.01, 0.02, 3)])
    try:
        rc, _, err = run_in(c, capsys, cost_from_table=True)
        assert rc == 0, err
        assert abs(c.trade("T", "long")["net_after_cost"] - (gross - 31.0 / 10000)) < TOL
        assert abs(c.trade("T", "short")["net_after_cost"] - (-gross - 31.0 / 10000)) < TOL
    finally:
        c.done()


def test_extra_rules_summary_no_trade(capsys):
    """C7: one row per rule and side; a rule never entered has trades 0 and empty win_rate and net_per_trade."""
    px = [100, 99.5, 103, 104, 104, 104]
    c = T.Case(T.prices_table("SOL", T.minutes(T.SOL_DAY, 6), px, [1, 0, 0, 0, 0, 0]),
               [T.rule("A", 0.01, 0.02, 4), T.rule("Z", 0.01, 0.02, 4, level=99.0)])
    try:
        rc, _, err = run_in(c, capsys)
        assert rc == 0, err
        rows = c.rule_rows()
        assert [(r["rule_id"], r["side"]) for r in rows] == [("A", "long"), ("A", "short"), ("Z", "long"),
                                                             ("Z", "short")]
        by = {(r["rule_id"], r["side"]): r for r in rows}
        assert by[("A", "long")]["trades"] == 1 and by[("A", "long")]["win_rate"] == 1.0
        assert by[("A", "short")]["win_rate"] == 0.0
        assert abs(by[("A", "long")]["net_per_trade"] - c.trade("A", "long")["net_after_cost"]) < TOL
        for side in ("long", "short"):
            z = by[("Z", side)]
            assert z["trades"] == 0 and z["win_rate"] is None and z["net_per_trade"] is None
    finally:
        c.done()


def test_extra_random_recount_two_rules(capsys):
    """C4 C5 C7: random paths, a short limit that ends many trades, two rules (>= and <=), recounted by test code."""
    n = 150
    tab, paths = T.random_case(7, n)
    rl = [T.rule("P", 0.004, 0.003, 4, level=0.7), T.rule("Q", 0.003, 0.004, 6, op="<=", level=0.3)]
    c = T.Case(tab, rl)
    try:
        rc, _, err = run_in(c, capsys)
        assert rc == 0, err
        trades = c.trades()
        assert {t["first"] for t in trades} >= {"time_limit"}
        T.check_trades_against_recount(c, paths, {r["rule_id"]: r for r in rl}, n)
        for row in c.rule_rows():
            tr = [t for t in trades if t["rule_id"] == row["rule_id"] and t["side"] == row["side"]]
            assert row["trades"] == len(tr) > 0
            assert abs(row["win_rate"] - sum(t["net_after_cost"] > 0 for t in tr) / len(tr)) < TOL
            assert abs(row["net_per_trade"] - sum(t["net_after_cost"] for t in tr) / len(tr)) < TOL
        keys = [(t["rule_id"], t["side"], t["coin"], T.to_ts(t["entry_t"])) for t in trades]
        assert keys == sorted(keys)
    finally:
        c.done()


def test_extra_day_edge_and_refusals(capsys):
    """C8 C10 D7 D9: the minute ending 00:00 runs on the day before; one more minute, a cutoff row, a missing column,
    a bad op, an unreadable file or a missing guard list is exit 2 with no tables."""
    coin, d = T.edge_day()
    nxt = pd.Timestamp(d + datetime.timedelta(days=1), tz="UTC")
    ts = [nxt - pd.Timedelta(minutes=3 - i) for i in range(4)]
    px = [100, 100.1, 100.2, 100.3]
    ok = T.Case(T.prices_table(coin, ts, px, [1, 0, 0, 0]), [T.rule("E", 0.5, 0.5, 2)])
    try:
        rc, _, err = run_in(ok, capsys)
        assert rc == 0, err
    finally:
        ok.done()
    cases = []
    bad = T.Case(T.prices_table(coin, ts + [nxt + pd.Timedelta(minutes=1)], px + [100.4], [1, 0, 0, 0, 0]),
                 [T.rule("E", 0.5, 0.5, 2)])
    cases.append((bad, {}, "not an allowed coin-day"))
    cut = T.Case(T.prices_table("SOL", T.minutes(T.SOL_DAY, 3) + T.minutes(T.CUTOFF, 1), px, [1, 0, 0, 0]),
                 [T.rule("X", 0.5, 0.5, 2)])
    cases.append((cut, {}, "cutoff"))
    good = T.prices_table("SOL", T.minutes(T.SOL_DAY, 4), px, [1, 0, 0, 0])
    cases.append((T.Case(good, [T.rule("X", 0.5, 0.5, 2)]), {"price_col": "nope"}, "prices table lacks"))
    cases.append((T.Case(good, [T.rule("X", 0.5, 0.5, 2, op="==")]), {}, "entry_op"))
    try:
        for c, kw, why in cases:
            rc, _, err = run_in(c, capsys, **kw)
            assert rc == 2 and why in err and err.startswith("REFUSED: "), err
            T.refused(c, type("R", (), {"returncode": rc})())
        c = T.Case(good, [T.rule("X", 0.5, 0.5, 2)])
        cases.append((c, {}, ""))
        rc, _, err = run_in(c, capsys, guard=T.planted_guard(c.dir / "guard", with_list=False))
        assert rc == 2 and "allowed days" in err
        c.prices.write_bytes(b"not parquet")
        rc, _, err = run_in(c, capsys)
        assert rc == 2 and "cannot read prices" in err
        c.rules.write_bytes(b"not parquet")
        rc, _, err = run_in(c, capsys)
        assert rc == 2 and "cannot read rules" in err
        rc = rule_sweep.main(["--prices", str(c.prices), "--rules", str(c.rules), "--price-col", "px",
                              "--guard", str(T.GUARD), "--out", str(c.dir / "no_such_dir")])
        assert rc == 2 and "OUT_DIR is not a folder" in capsys.readouterr().err
        rules_lack = c.dir / "lack.parquet"
        T.pq.write_table(T.rules_table([T.rule("X", 0.5, 0.5, 2)]).drop_columns(["stop_pct"]), rules_lack)
        rc = rule_sweep.main(["--prices", str(c.prices), "--rules", str(rules_lack), "--price-col", "px",
                              "--guard", str(T.GUARD), "--out", str(c.out)])
        assert rc == 2 and "rules table lacks" in capsys.readouterr().err
    finally:
        for c, _, _ in cases:
            c.done()


def test_extra_out_taken_and_receipt_failure(capsys, monkeypatch):
    """Exit 3: an output name already in OUT_DIR is never replaced; a failing receipt tool is exit 3."""
    px = [100, 100.1, 100.2, 100.3]
    c = T.Case(T.prices_table("SOL", T.minutes(T.SOL_DAY, 4), px, [1, 0, 0, 0]), [T.rule("X", 0.5, 0.5, 2)])
    try:
        (c.out / "rules.parquet").write_bytes(b"keep")
        rc, _, err = run_in(c, capsys)
        assert rc == 3 and "already holds" in err
        assert (c.out / "rules.parquet").read_bytes() == b"keep" and not (c.out / "trades.parquet").exists()
        (c.out / "rules.parquet").unlink()

        class Done:
            returncode = 1
            stderr = "planted failure"
            stdout = ""

        monkeypatch.setattr(rule_sweep.subprocess, "run", lambda *a, **k: Done())
        rc, _, err = run_in(c, capsys)
        assert rc == 3 and "receipt tool exit 1" in err and "planted failure" in err
    finally:
        c.done()
    with pytest.raises(rule_sweep.ToolFailed):
        rule_sweep.find_lab_tool("no_such_tool_rule_sweep")
    assert rule_sweep.find_lab_tool("receipt").name == "receipt.py"


def test_extra_helpers():
    """Helpers on hand values: seconds, coin costs, defaults, entries, paths, first ended."""
    assert rule_sweep.epoch_seconds(pd.Series([60, 120], dtype="int64")).tolist() == [60, 120]
    ts = pd.Series(pd.to_datetime([60, 86400], unit="s", utc=True))
    assert rule_sweep.epoch_seconds(ts).tolist() == [60, 86400]
    assert rule_sweep.coin_cost("HYPE=0.0013") == ("HYPE", 0.0013)
    a = rule_sweep.parse_args(["--prices", "p", "--rules", "r", "--price-col", "c", "--guard", "g", "--out", "o"])
    assert a.round_trip == 0.0017 and a.round_trip_coin == [] and a.cost_from_table is False
    rd = np.array([0.5, 1.0, np.nan, 2.0])
    assert rule_sweep.entries(rd, ">=", 1.0).tolist() == [False, True, False, True]
    assert rule_sweep.entries(rd, "<=", 1.0).tolist() == [True, True, False, False]
    px = np.array([100.0, 101.0, 99.0, 100.5])
    assert rule_sweep.trade_path(px, 2, 2, 1, 0.01) == (0.0, 0.0, None)
    w, b, hit = rule_sweep.trade_path(px, 0, 3, 1, 0.01)
    assert abs(w + 0.01) < TOL and abs(b - 0.01) < TOL and hit == 1
    w, b, hit = rule_sweep.trade_path(px, 0, 3, -1, 0.01)
    assert abs(w + 0.01) < TOL and abs(b - 0.01) < TOL and hit == 2
    rl = {"target_pct": 0.05, "stop_pct": 0.05, "time_limit_min": 9}
    up = np.array([100.0, 100.1, 100.2])
    assert rule_sweep.first_ended(up, (0, 2, 100.0, 100.2, False), 1, rl) == "target"
    assert rule_sweep.first_ended(up, (0, 2, 100.0, 100.2, False), -1, rl) == "stop"
    assert rule_sweep.first_ended(up, (0, 2, 100.0, 100.2, True), 1, rl) == "open"
    assert rule_sweep.first_ended(up, (0, 2, 100.0, 100.2, False), 1, dict(rl, time_limit_min=2)) == "time_limit"
    assert rule_sweep.trade_cost(0.002, 0, 1, None) == 0.002
    cc = (np.array([1.0, 2.0]), np.array([10.0, 20.0]))
    assert abs(rule_sweep.trade_cost(0.002, 0, 1, cc) - 21.0 / 10000) < TOL


def test_extra_run_as_main(monkeypatch, tmp_path):
    """The file run as a program: a bad OUT_DIR exits 2."""
    src = HOME / "src" / "rule_sweep.py"
    monkeypatch.setattr(sys, "argv", ["rule_sweep.py", "--prices", "p", "--rules", "r", "--price-col", "px",
                                      "--guard", str(T.GUARD), "--out", str(tmp_path / "none")])
    with pytest.raises(SystemExit) as ex:
        runpy.run_path(str(Path(rule_sweep.__file__)) if Path(rule_sweep.__file__).is_file() else str(src),
                       run_name="__main__")
    assert ex.value.code == 2
