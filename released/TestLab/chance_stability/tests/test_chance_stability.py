"""T2 tests for chance_stability, written before the code (tester5, 8 Dec 2026).

Claims: testlab/tools/chance_stability/answers.toml (claims, command, input, output_row, receipt_fields),
decisions.toml and lab owner rulings 1 and 2. Made-up tables copy the real cuts' column types
(testlab/real_cases/cuts, the real_sample): coin, t, minute_t (int64 unix s, the minute END), move_1m_pct.
N is read from a real pass-line ledger made by testlab/tools/passline_ledger (stamp, then three tries).

The contract fixes how a draw is made, not which numpy calls make it, so no test copies the tool's random
stream: chance means and p_chance are checked on tables where every draw gives the same measure (exact
answers), on the floor and ceiling of p_chance, and against a separate recount of the expected chance mean
within six standard errors.
"""

import contextlib
import io
import math
import runpy
import subprocess
import sys
import tempfile
import time
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pyarrow as pa
import pyarrow.parquet as pq
import pytest
from hypothesis import HealthCheck, given, settings
from hypothesis import strategies as st

HOME = Path(__file__).resolve().parent.parent
LAB = next(p for p in HOME.parents if (p / "testlab" / "keeper" / "keeper.py").exists())
PY = LAB / "testlab" / ".venv" / "bin" / "python"
SRC = HOME / "src" / "chance_stability.py"
LEDGER_TOOL = LAB / "testlab" / "tools" / "passline_ledger" / "src" / "passline_ledger.py"
CUTS = LAB / "testlab" / "real_cases" / "cuts"
REAL_SAMPLES = [CUTS / "CUT_SOL_20251014.parquet", CUTS / "CUT_BTC_20251125.parquet",
                CUTS / "CUT_ETH_20260309.parquet", CUTS / "CUT_HYPE_20260101.parquet"]
REAL_SCHEMA = pq.ParquetFile(REAL_SAMPLES[0]).schema_arrow
COIN_T = REAL_SCHEMA.field("coin").type
T_T = REAL_SCHEMA.field("t").type
MINUTE_T = REAL_SCHEMA.field("minute_t").type
MOVE_T = REAL_SCHEMA.field("move_1m_pct").type
CHECK, QUESTION, N_TRIES = "cs_check", "q1", 3
STAMP_LINE = "p_corrected below 0.05"
CUTOFF = 1780272000
DAY = 86400
COLS = ["split", "value", "n_events", "measure", "chance_mean", "same_side", "observed", "draws", "p_chance",
        "n_tries", "p_corrected", "share_months_same_side", "share_coins_same_side", "largest_coin",
        "largest_coin_share"]
RECEIPT_COLS = ["tool", "tool_fp", "check", "input_fp", "pass_line", "pass_line_utc", "started_utc", "result",
                "n_cases", "n_pass", "n_fail", "run_s", "written_utc"]


def d0(y, m, d):
    return int(datetime(y, m, d, tzinfo=timezone.utc).timestamp())


# ------------------------------------------------------------------ the ledger, made by the real tool
def ledger_cmd(*args):
    r = subprocess.run([str(PY), "-B", str(LEDGER_TOOL), *args], capture_output=True, text=True, timeout=300,
                       cwd=LAB)
    assert r.returncode == 0, (args, r.stdout[-1000:], r.stderr[-2000:])


@pytest.fixture(scope="session")
def ledger(tmp_path_factory):
    root = tmp_path_factory.mktemp("ledger")
    path = root / "LEDGER.parquet"
    for name in ["o_stamp"] + [f"o_try{i}" for i in range(N_TRIES)]:
        (root / name).mkdir()
    ledger_cmd("stamp", "--ledger", str(path), "--out", str(root / "o_stamp"), "--check", CHECK, "--tool",
               "chance_stability", "--question", QUESTION, "--line", STAMP_LINE, "--numbers", "0.05",
               "--who", "tester5")
    receipt = sorted((root / "o_stamp").rglob("receipt*.parquet"))[0]
    for i in range(N_TRIES):
        started = datetime.now(timezone.utc).isoformat()
        ledger_cmd("try", "--ledger", str(path), "--out", str(root / f"o_try{i}"), "--check", CHECK, "--tool",
                   "chance_stability", "--question", QUESTION, "--started", started, "--receipt", str(receipt))
    return path


# ------------------------------------------------------------------ tables in the real cuts' types
def table(path, rows):
    """rows: (coin, minute_t, result or None or nan, event bool); extra columns win (bool) and win01 (int)."""
    mt = [r[1] for r in rows]
    res = [r[2] for r in rows]
    pq.write_table(pa.table({
        "coin": pa.array([r[0] for r in rows], pa.string()).cast(COIN_T),
        "t": pa.array(mt, pa.int64()).cast(pa.timestamp("s", tz="UTC")).cast(T_T),
        "minute_t": pa.array(mt, pa.int64()).cast(MINUTE_T),
        "move_1m_pct": pa.array(res, pa.float64()).cast(MOVE_T),
        "ev": pa.array([bool(r[3]) for r in rows], pa.bool_()),
        "ev01": pa.array([int(bool(r[3])) for r in rows], pa.int64()),
        "win": pa.array([None if x is None or x != x else x > 0 for x in res], pa.bool_()),
        "win01": pa.array([None if x is None or x != x else int(x > 0) for x in res], pa.int64()),
    }), path)
    return path


def run(tmp, tables, observed, side, draw, draws, seed, ledger, question=QUESTION, event="ev", measure="mean",
        result="move_1m_pct", time_col="minute_t", extra=(), out=None):
    """The tool in-process (its __main__), as the card's command gives the arguments. Returns (code, stderr, out)."""
    import chance_stability  # noqa: F401  (a missing module shows here, apart from fixture errors)
    out = out or Path(tempfile.mkdtemp(dir=tmp, prefix="out_"))
    argv = [str(SRC)]
    for t in tables:
        argv += ["--table", str(t)]
    argv += ["--time-col", time_col, "--coin-col", "coin", "--result-col", result, "--event", event,
             "--measure", measure, "--observed", repr(float(observed)), "--side", side, "--draw", draw,
             "--draws", str(draws), "--seed", str(seed), "--ledger", str(ledger), "--check", CHECK,
             "--question", question, "--out", str(out), *extra]
    err, old = io.StringIO(), sys.argv
    code = 0
    sys.argv = argv
    try:
        with contextlib.redirect_stderr(err):
            runpy.run_module("chance_stability", run_name="__main__")
    except SystemExit as e:
        code = e.code if isinstance(e.code, int) else (0 if e.code is None else 1)
    finally:
        sys.argv = old
    return code, err.getvalue(), out


def ok(res):
    code, err, out = res
    assert code == 0, (code, err[-3000:])
    return rows_of(out)


def rows_of(out):
    t = pq.ParquetFile(out / "chance_stability.parquet").read()
    assert sorted(t.column_names) == sorted(COLS), t.column_names
    return t.to_pylist()


def summary(rs):
    s = [r for r in rs if r["split"] == "summary"]
    assert len(s) == 1 and rs[-1]["split"] == "summary", [r["split"] for r in rs]
    return s[0]


def split(rs, kind):
    return {r["value"]: r for r in rs if r["split"] == kind}


def empty(x):
    return x is None or x == "" or (isinstance(x, float) and math.isnan(x))


def receipts(out):
    return sorted(out.rglob("receipt*.parquet"))


def nothing_written(out):
    assert not list(out.rglob("*.parquet")), list(out.rglob("*"))


def close(a, b, tol=1e-12):
    return abs(a - b) <= tol * max(1.0, abs(b))


# ------------------------------------------------------------------ separate recount (never the tool's code)
def guard_day(t):
    return (t - 1) // DAY * DAY


def month_of(t):
    return datetime.fromtimestamp(guard_day(t), timezone.utc).strftime("%Y-%m")


def recount_splits(rows):
    """{(split, value): (n_events, measure)} from raw rows; rows with an empty result left out."""
    good = [r for r in rows if r[2] is not None and r[2] == r[2]]
    ev = [r for r in good if r[3]]
    lo, hi = min(r[1] for r in ev), max(r[1] for r in ev)
    groups = {}
    for r in ev:
        for key in (("month", month_of(r[1])), ("coin", r[0]), ("half", "first" if 2 * r[1] < lo + hi else "second")):
            groups.setdefault(key, []).append(float(r[2]))
    return {k: (len(v), sum(v) / len(v)) for k, v in groups.items()}


def shuffle_expectation(rows, keep):
    """Expected measure and its standard error per draw, shuffle within coin and day, on the rows keep() keeps."""
    groups = {}
    for r in rows:
        if r[2] is None or r[2] != r[2] or not keep(r):
            continue
        groups.setdefault((r[0], guard_day(r[1])), []).append(r)
    k_all = sum(sum(1 for r in g if r[3]) for g in groups.values())
    mean, var = 0.0, 0.0
    for g in groups.values():
        vals = np.array([float(r[2]) for r in g])
        k, n = sum(1 for r in g if r[3]), len(g)
        if k == 0:
            continue
        mean += k * vals.mean() / k_all
        if n > 1:
            var += k * vals.var() * (n - k) / (n - 1) / k_all ** 2
    return mean, math.sqrt(var)


def check_rows_against_recount(rs, rows, observed):
    """Every split row's n_events and measure, same_side from its own chance_mean, the shares and the coin share."""
    want = recount_splits(rows)
    got = {(r["split"], r["value"]): r for r in rs if r["split"] != "summary"}
    assert set(want) <= set(got), (sorted(want), sorted(got))
    for key, (n, m) in want.items():
        assert got[key]["n_events"] == n, (key, got[key], n)
        assert close(got[key]["measure"], m), (key, got[key], m)
    s = summary(rs)
    whole = s["chance_mean"]
    side = np.sign(observed - whole)
    if side != 0:  # the observed value AT the whole chance mean has no side: the contract does not say
        for key, r in got.items():
            if empty(r["same_side"]):
                continue
            assert r["same_side"] == bool(np.sign(r["measure"] - r["chance_mean"]) == side), (key, r)
        for kind, col in (("month", "share_months_same_side"), ("coin", "share_coins_same_side")):
            counted = [r["same_side"] for (k, _), r in got.items() if k == kind and not empty(r["same_side"])]
            if counted:
                assert close(s[col], sum(counted) / len(counted)), (kind, s[col], counted)
    coins = {v: r for (k, v), r in got.items() if k == "coin" and r["n_events"]}
    parts = {c: r["n_events"] * (r["measure"] - whole) for c, r in coins.items()}
    total = sum(parts.values())
    shares = sorted((p / total for p in parts.values()), reverse=True) if abs(total) > 1e-9 else []
    if shares and (len(shares) == 1 or shares[0] - shares[1] > 1e-9):
        best = max(parts, key=lambda c: parts[c] / total)
        assert s["largest_coin"] == best, (s, parts)
        assert close(s["largest_coin_share"], parts[best] / total, 1e-9), (s, parts)


# ------------------------------------------------------------------ the fixed tables
def constant_coin_days():
    """Results constant in each coin and day, so every shuffle draw gives exactly the observed measure."""
    days = [d0(2026, 1, 10), d0(2026, 1, 11), d0(2026, 2, 5)]
    val = {("A", 0): 1.0, ("A", 1): 2.0, ("A", 2): 3.0, ("B", 0): 10.0, ("B", 1): 20.0, ("B", 2): 30.0}
    events = {("A", 0, 1), ("A", 0, 2), ("B", 1, 3), ("B", 1, 4), ("A", 2, 5)}
    rows = []
    for coin in ("A", "B"):
        for i, day in enumerate(days):
            for j in range(1, 9):
                rows.append((coin, day + 60 * j, val[(coin, i)], (coin, i, j) in events))
    return rows  # events: 1, 1, 20, 20, 3 -> observed 9.0


def five_days_one_event():
    """Coin A, five days, result = the day number; one event on day 1 at clock 300 s."""
    rows = []
    for i in range(5):
        day = d0(2026, 3, 2 + i)
        for j in range(1, 11):
            rows.append(("A", day + 60 * j, float(i + 1), i == 0 and j == 5))
    return rows


def random_rows(rng, coins=("A", "B", "C"), days=4, per_day=30, p_event=0.2, effect=0.0):
    rows = []
    for coin in coins:
        for i in range(days):
            day = d0(2026, 1, 20) + 4 * i * DAY
            for j in range(1, per_day + 1):
                e = bool(rng.random() < p_event)
                rows.append((coin, day + 300 * j, float(rng.normal() + (effect if e else 0.0)), e))
    if not any(r[3] for r in rows):
        rows[0] = (rows[0][0], rows[0][1], rows[0][2], True)
    return rows


def mean_of_events(rows):
    v = [r[2] for r in rows if r[3] and r[2] is not None and r[2] == r[2]]
    return sum(v) / len(v)


# ------------------------------------------------------------------ known answers
def test_known_shuffle_constant_coin_days_exact(tmp_path, ledger):
    rows = constant_coin_days()
    rs = ok(run(tmp_path, [table(tmp_path / "t.parquet", rows)], 9.0, "above", "shuffle", 50, 7, ledger))
    s = summary(rs)
    assert s["observed"] == 9.0 and s["draws"] == 50 and s["n_tries"] == N_TRIES, s
    assert s["chance_mean"] == 9.0, s
    assert s["p_chance"] == 1.0 and s["p_corrected"] == 1.0, s  # every draw is AT the observed value
    months, coins = split(rs, "month"), split(rs, "coin")
    assert sorted(months) == ["2026-01", "2026-02"] and sorted(coins) == ["A", "B"], rs
    assert months["2026-01"]["n_events"] == 4 and months["2026-01"]["measure"] == 10.5
    assert months["2026-02"]["n_events"] == 1 and months["2026-02"]["measure"] == 3.0
    assert coins["B"]["n_events"] == 2 and coins["B"]["measure"] == 20.0
    assert coins["A"]["n_events"] == 3 and close(coins["A"]["measure"], 5.0 / 3)
    for r in rs[:-1]:
        assert close(r["chance_mean"], r["measure"]), r  # each slice's own draws cannot move its measure
        assert r["same_side"] is False, r  # equal to its own chance mean: not on the side
    assert s["share_months_same_side"] == 0.0 and s["share_coins_same_side"] == 0.0, s
    check_rows_against_recount(rs, rows, 9.0)


def test_known_p_floor_and_ceiling(tmp_path, ledger):
    rows = constant_coin_days()
    path = table(tmp_path / "t.parquet", rows)
    for m in (19, 99):
        s = summary(ok(run(tmp_path, [path], 9.5, "above", "shuffle", m, 1, ledger)))
        assert close(s["p_chance"], 1 / (m + 1)), s
        assert close(s["p_corrected"], min(1.0, N_TRIES / (m + 1))), s
        s = summary(ok(run(tmp_path, [path], 8.5, "below", "shuffle", m, 1, ledger)))
        assert close(s["p_chance"], 1 / (m + 1)), s
        s = summary(ok(run(tmp_path, [path], 8.5, "above", "shuffle", m, 1, ledger)))
        assert s["p_chance"] == 1.0 and s["p_corrected"] == 1.0, s


def test_known_clock_draw_uses_other_days_only(tmp_path, ledger):
    path = table(tmp_path / "t.parquet", five_days_one_event())
    m = 400
    s = summary(ok(run(tmp_path, [path], 1.0, "below", "clock", m, 3, ledger)))
    # other days give 2..5, never the event's own day (1): no draw is at or below 1
    assert close(s["p_chance"], 1 / (m + 1)), s
    se = math.sqrt(1.25 / m)
    assert abs(s["chance_mean"] - 3.5) <= 6 * se, s
    s = summary(ok(run(tmp_path, [path], 1.0, "below", "shuffle", m, 3, ledger)))
    assert s["chance_mean"] == 1.0 and s["p_chance"] == 1.0, s  # a shuffle stays in its coin and day


def test_known_clock_draw_keeps_coin_and_clock(tmp_path, ledger):
    rows = []
    for i in range(4):
        day = d0(2026, 4, 6 + i)
        for j in range(1, 7):
            rows.append(("A", day + 60 * j, 0.5 * j, (i, j) in {(0, 2), (2, 5)}))
            rows.append(("B", day + 60 * j, 100.0 + 0.25 * j, (i, j) in {(1, 1), (3, 6)}))
    obs = (1.0 + 2.5 + 100.25 + 101.5) / 4
    s = summary(ok(run(tmp_path, [table(tmp_path / "t.parquet", rows)], obs, "above", "clock", 64, 5, ledger)))
    assert s["chance_mean"] == obs and s["p_chance"] == 1.0, s


def test_known_guard_day_edge_midnight(tmp_path, ledger):
    """A moment at 00:00:00 belongs to the day before: its day, its shuffle group and its month."""
    a, b = d0(2026, 1, 31), d0(2026, 2, 1)
    rows = [("A", a + 43200, 1.0, False), ("A", a + 64800, 1.0, False), ("A", a + DAY, 1.0, True),
            ("A", b + 21600, 2.0, False), ("A", b + 43200, 2.0, True), ("A", b + 64800, 2.0, False)]
    rs = ok(run(tmp_path, [table(tmp_path / "t.parquet", rows)], 1.5, "below", "shuffle", 40, 2, ledger))
    s = summary(rs)
    assert s["chance_mean"] == 1.5 and s["p_chance"] == 1.0, s
    months = split(rs, "month")
    assert sorted(months) == ["2026-01", "2026-02"], months
    assert months["2026-01"]["n_events"] == 1 and months["2026-01"]["measure"] == 1.0
    assert months["2026-02"]["n_events"] == 1 and months["2026-02"]["measure"] == 2.0


def test_known_time_as_timestamp_same_rows(tmp_path, ledger):
    path = table(tmp_path / "t.parquet", constant_coin_days())
    a = ok(run(tmp_path, [path], 9.0, "above", "shuffle", 30, 11, ledger))
    b = ok(run(tmp_path, [path], 9.0, "above", "shuffle", 30, 11, ledger, time_col="t"))
    assert a == b


def test_known_event_rule_and_01_column_same_as_bool(tmp_path, ledger):
    rows = [(c, t, v, v > 15.0) for c, t, v, _ in constant_coin_days()]
    path = table(tmp_path / "t.parquet", rows)
    obs = mean_of_events(rows)
    base = ok(run(tmp_path, [path], obs, "above", "shuffle", 30, 4, ledger))
    assert ok(run(tmp_path, [path], obs, "above", "shuffle", 30, 4, ledger, event="move_1m_pct>15")) == base
    assert ok(run(tmp_path, [path], obs, "above", "shuffle", 30, 4, ledger, event="ev01")) == base
    below = [(c, t, v, v < 2.5) for c, t, v, _ in rows]
    path2 = table(tmp_path / "t2.parquet", below)
    obs2 = mean_of_events(below)
    assert (ok(run(tmp_path, [path2], obs2, "below", "shuffle", 30, 4, ledger, event="move_1m_pct<2.5"))
            == ok(run(tmp_path, [path2], obs2, "below", "shuffle", 30, 4, ledger)))


def test_known_share_measure_bool_and_01(tmp_path, ledger):
    rows = [(c, t, (v if c == "A" else -v), e) for c, t, v, e in constant_coin_days()]
    path = table(tmp_path / "t.parquet", rows)  # win = result > 0: A events all win, B events all lose
    for col in ("win", "win01"):
        rs = ok(run(tmp_path, [path], 0.6, "above", "shuffle", 30, 9, ledger, measure="share", result=col))
        coins = split(rs, "coin")
        assert coins["A"]["measure"] == 1.0 and coins["B"]["measure"] == 0.0, coins
        assert coins["A"]["chance_mean"] == 1.0 and coins["B"]["chance_mean"] == 0.0, coins
        assert close(summary(rs)["chance_mean"], 0.6), summary(rs)


def test_known_empty_results_left_out(tmp_path, ledger):
    rows = constant_coin_days()
    day = d0(2026, 1, 10)
    rows += [("A", day + 600, None, True), ("A", day + 660, float("nan"), True), ("B", day + 600, None, True)]
    rs = ok(run(tmp_path, [table(tmp_path / "t.parquet", rows)], 9.0, "above", "shuffle", 30, 7, ledger))
    coins = split(rs, "coin")
    assert coins["A"]["n_events"] == 3 and coins["B"]["n_events"] == 2, coins
    assert summary(rs)["chance_mean"] == 9.0
    check_rows_against_recount(rs, rows, 9.0)


def test_known_halves_split_at_midpoint(tmp_path, ledger):
    """Events before the midpoint of the first and last event time are first; one AT the midpoint is second."""
    a, b, c = d0(2026, 1, 5), d0(2026, 1, 15), d0(2026, 1, 25)
    rows = []
    for day, v in ((a, 1.0), (b, 2.0), (c, 4.0)):
        for j in range(1, 5):
            rows.append(("A", day + 3600 * j, v, j == 2))
    rs = ok(run(tmp_path, [table(tmp_path / "t.parquet", rows)], 7 / 3, "above", "shuffle", 30, 1, ledger))
    halves = split(rs, "half")
    assert sorted(halves) == ["first", "second"], halves
    assert halves["first"]["n_events"] == 1 and halves["first"]["measure"] == 1.0, halves
    assert halves["second"]["n_events"] == 2 and halves["second"]["measure"] == 3.0, halves


def test_known_row_order_and_columns(tmp_path, ledger):
    rows = constant_coin_days()
    rs = ok(run(tmp_path, [table(tmp_path / "t.parquet", rows)], 9.0, "above", "shuffle", 20, 7, ledger))
    assert [(r["split"], r["value"]) for r in rs[:-1]] == [
        ("month", "2026-01"), ("month", "2026-02"), ("coin", "A"), ("coin", "B"),
        ("half", "first"), ("half", "second")], rs
    s = rs[-1]
    assert s["split"] == "summary" and empty(s["value"]) and empty(s["same_side"]), s
    for r in rs[:-1]:
        for col in ("observed", "draws", "p_chance", "n_tries", "p_corrected", "share_months_same_side",
                    "share_coins_same_side", "largest_coin", "largest_coin_share"):
            assert empty(r[col]), (col, r)


def test_known_receipt_shape_and_counts(tmp_path, ledger):
    code, err, out = run(tmp_path, [table(tmp_path / "t.parquet", constant_coin_days())], 9.0, "above",
                         "shuffle", 25, 7, ledger)
    assert code == 0, err
    found = receipts(out)
    assert len(found) == 1, found
    t = pq.ParquetFile(found[0]).read()
    assert t.column_names == RECEIPT_COLS and t.num_rows == 1, t.column_names
    rc = t.to_pylist()[0]
    assert rc["check"] == "chance_stability" and rc["tool"] == "chance_stability", rc
    assert rc["result"] == "PASS" and rc["n_cases"] == 25 and rc["n_pass"] == 25 and rc["n_fail"] == 0, rc
    assert rc["pass_line"] == STAMP_LINE, rc
    led = pq.ParquetFile(ledger).read().to_pylist()
    stamp = max(r["at_utc"] for r in led if r["kind"] == "stamp" and r["check"] == CHECK
                and r["question"] == QUESTION)
    assert abs(rc["pass_line_utc"].timestamp() - stamp.timestamp()) < 1.0, (rc, stamp)
    assert rc["input_fp"] and rc["tool_fp"], rc


def test_known_same_seed_same_file(tmp_path, ledger):
    rows = random_rows(np.random.default_rng(5))
    path = table(tmp_path / "t.parquet", rows)
    obs = mean_of_events(rows)
    a = ok(run(tmp_path, [path], obs, "above", "shuffle", 99, 42, ledger))
    b = ok(run(tmp_path, [path], obs, "above", "shuffle", 99, 42, ledger))
    assert a == b
    c = ok(run(tmp_path, [path], obs, "above", "clock", 99, 42, ledger))
    d = ok(run(tmp_path, [path], obs, "above", "clock", 99, 42, ledger))
    assert c == d


def test_known_two_tables_read_as_one(tmp_path, ledger):
    rows = constant_coin_days()
    one = table(tmp_path / "one.parquet", rows)
    a = table(tmp_path / "a.parquet", [r for r in rows if r[0] == "A"])
    b = table(tmp_path / "b.parquet", [r for r in rows if r[0] == "B"])
    assert (ok(run(tmp_path, [a, b], 9.0, "above", "shuffle", 30, 7, ledger))
            == ok(run(tmp_path, [one], 9.0, "above", "shuffle", 30, 7, ledger)))


# ------------------------------------------------------------------ planted wrong inputs
def test_planted_no_n_in_ledger(tmp_path, ledger):
    code, err, out = run(tmp_path, [table(tmp_path / "t.parquet", constant_coin_days())], 9.0, "above",
                         "shuffle", 20, 7, ledger, question="never_stamped")
    assert code != 0, err
    assert pq.ParquetFile(out / "chance_stability.parquet").read().num_rows == 0
    found = receipts(out)
    assert len(found) == 1, found
    assert pq.ParquetFile(found[0]).read().to_pylist()[0]["result"] == "FAIL"


def test_planted_n_typed_by_hand_refused(tmp_path, ledger):
    code, _, out = run(tmp_path, [table(tmp_path / "t.parquet", constant_coin_days())], 9.0, "above",
                       "shuffle", 20, 7, ledger, extra=("--n-tries", "5"))
    assert code == 2
    nothing_written(out)


@pytest.mark.parametrize("kw", [{"result": "no_such_col"}, {"time_col": "no_such_col"},
                                {"event": "no_such_col"}, {"event": "move_1m_pct>>1"},
                                {"event": "move_1m_pct>abc"}, {"measure": "median"}])
def test_planted_bad_argument_exit_2_nothing_written(tmp_path, ledger, kw):
    code, _, out = run(tmp_path, [table(tmp_path / "t.parquet", constant_coin_days())], 9.0, "above",
                       "shuffle", 20, 7, ledger, **kw)
    assert code == 2
    nothing_written(out)


def test_planted_unreadable_table(tmp_path, ledger):
    bad = tmp_path / "bad.parquet"
    bad.write_text("not a parquet file")
    code, _, out = run(tmp_path, [bad], 9.0, "above", "shuffle", 20, 7, ledger)
    assert code == 2
    nothing_written(out)
    code, _, out = run(tmp_path, [tmp_path / "missing.parquet"], 9.0, "above", "shuffle", 20, 7, ledger)
    assert code == 2
    nothing_written(out)


def test_planted_inputs_never_changed(tmp_path, ledger):
    path = table(tmp_path / "t.parquet", constant_coin_days())
    before = (path.read_bytes(), ledger.read_bytes())
    ok(run(tmp_path, [path], 9.0, "above", "shuffle", 20, 7, ledger))
    assert (path.read_bytes(), ledger.read_bytes()) == before


# ------------------------------------------------------------------ cut-off date (R12)
def test_cutoff_time_at_1_jun_2026_refused(tmp_path, ledger):
    day = d0(2026, 5, 31)
    rows = [("A", day + 60 * j, float(j % 3), j % 4 == 0) for j in range(1, 1441)]
    assert rows[-1][1] == CUTOFF
    code, _, out = run(tmp_path, [table(tmp_path / "t.parquet", rows)], 1.0, "above", "shuffle", 20, 7, ledger)
    assert code == 2
    nothing_written(out)
    code, _, out = run(tmp_path, [table(tmp_path / "t2.parquet", rows)], 1.0, "above", "shuffle", 20, 7, ledger,
                       time_col="t")
    assert code == 2
    nothing_written(out)


def test_cutoff_last_minute_before_1_jun_runs(tmp_path, ledger):
    day = d0(2026, 5, 31)
    rows = [("A", day + 60 * j, float(j % 3), j % 4 == 0) for j in range(1, 1440)]
    assert rows[-1][1] == CUTOFF - 60
    ok(run(tmp_path, [table(tmp_path / "t.parquet", rows)], 1.0, "above", "shuffle", 20, 7, ledger))


# ------------------------------------------------------------------ random inputs (hypothesis)
@st.composite
def small_tables(draw):
    coins = draw(st.lists(st.sampled_from(["AAA", "BB", "C"]), min_size=1, max_size=3, unique=True))
    days = draw(st.lists(st.sampled_from([d0(2026, 1, 30), d0(2026, 1, 31), d0(2026, 2, 1), d0(2026, 3, 3)]),
                         min_size=2, max_size=3, unique=True))
    n = draw(st.integers(2, 5))
    rows = []
    for coin in coins:
        for day in days:
            for j in range(n):  # the same clock times on every day; j = 0 is the minute ending at 00:00:00
                v = draw(st.sampled_from([-2.0, -0.5, 0.0, 0.25, 1.0, 3.5]))
                rows.append((coin, day + (DAY if j == 0 else 3600 * j), v, draw(st.booleans())))
    if not any(r[3] for r in rows):
        rows[0] = (rows[0][0], rows[0][1], rows[0][2], True)
    return rows


@settings(max_examples=12, deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture])
@given(rows=small_tables(), seed=st.integers(0, 2**31 - 1), side=st.sampled_from(["above", "below"]),
       draw=st.sampled_from(["shuffle", "clock"]))
def test_property_rows_hold_their_rules(ledger, rows, seed, side, draw):
    m = 19
    obs = mean_of_events(rows)
    with tempfile.TemporaryDirectory() as tmp:
        rs = ok(run(Path(tmp), [table(Path(tmp) / "t.parquet", rows)], obs, side, draw, m, seed, ledger))
    s = summary(rs)
    total = sum(1 for r in rows if r[3])
    for kind in ("month", "coin", "half"):
        assert sum(r["n_events"] for r in rs if r["split"] == kind) == total, (kind, rs)
    b = s["p_chance"] * (m + 1) - 1
    assert abs(b - round(b)) < 1e-9 and 0 <= round(b) <= m, s
    assert close(s["p_corrected"], min(1.0, N_TRIES * s["p_chance"])), s
    assert s["n_tries"] == N_TRIES and s["draws"] == m, s
    check_rows_against_recount(rs, rows, obs)


# ------------------------------------------------------------------ recount by separate code
def test_recount_splits_and_summary(tmp_path, ledger):
    rows = random_rows(np.random.default_rng(11), effect=0.4)
    obs = mean_of_events(rows)
    rs = ok(run(tmp_path, [table(tmp_path / "t.parquet", rows)], obs, "above", "shuffle", 200, 13, ledger))
    check_rows_against_recount(rs, rows, obs)
    s = summary(rs)
    assert close(s["p_corrected"], min(1.0, N_TRIES * s["p_chance"]))


def test_recount_shuffle_chance_means(tmp_path, ledger):
    """Each slice's chance mean against its expected value under the shuffle, by separate code, within 6 SE."""
    rows = random_rows(np.random.default_rng(17), effect=1.0)
    obs = mean_of_events(rows)
    m = 800
    rs = ok(run(tmp_path, [table(tmp_path / "t.parquet", rows)], obs, "above", "shuffle", m, 19, ledger))
    s = summary(rs)
    mu, se = shuffle_expectation(rows, lambda r: True)
    assert abs(s["chance_mean"] - mu) <= 6 * se / math.sqrt(m) + 1e-12, (s, mu, se)
    for coin, r in split(rs, "coin").items():
        mu, se = shuffle_expectation(rows, lambda x, c=coin: x[0] == c)
        assert abs(r["chance_mean"] - mu) <= 6 * se / math.sqrt(m) + 1e-12, (coin, r, mu)
    for month, r in split(rs, "month").items():
        mu, se = shuffle_expectation(rows, lambda x, mo=month: month_of(x[1]) == mo)
        assert abs(r["chance_mean"] - mu) <= 6 * se / math.sqrt(m) + 1e-12, (month, r, mu)
    assert close(s["p_chance"], 1 / (m + 1)), s  # effect of 1 sd on about 70 events: no draw reaches it


# ------------------------------------------------------------------ chance line
def test_chance_null_p_spread_over_seeds(tmp_path, ledger):
    """No effect: p_chance is spread over (0, 1]; about 5 percent of runs give p_chance <= 0.05."""
    ps = []
    for k in range(24):
        rows = random_rows(np.random.default_rng(1000 + k), coins=("A", "B"), days=2, per_day=20)
        obs = mean_of_events(rows)
        s = summary(ok(run(tmp_path, [table(tmp_path / f"t{k}.parquet", rows)], obs, "above", "shuffle", 99,
                           k, ledger)))
        ps.append(s["p_chance"])
    assert min(ps) >= 1 / 100 and max(ps) <= 1.0, ps
    assert sum(p <= 0.05 for p in ps) <= 5, ps
    assert 0.25 <= float(np.mean(ps)) <= 0.75, ps
    assert sum(p <= 0.5 for p in ps) >= 4 and sum(p > 0.5 for p in ps) >= 4, ps


# ------------------------------------------------------------------ speed
def test_speed_four_real_cuts_1000_draws(tmp_path, ledger):
    out = tmp_path / "out"
    out.mkdir()
    args = [str(PY), "-B", str(SRC)]
    for p in REAL_SAMPLES:
        args += ["--table", str(p)]
    args += ["--time-col", "minute_t", "--coin-col", "coin", "--result-col", "move_1m_pct", "--event",
             "move_1m_pct>0.05", "--measure", "mean", "--observed", "0.1", "--side", "above", "--draw", "shuffle",
             "--draws", "1000", "--seed", "1", "--ledger", str(ledger), "--check", CHECK, "--question", QUESTION,
             "--out", str(out)]
    t0 = time.perf_counter()
    r = subprocess.run(args, capture_output=True, text=True, timeout=600, cwd=LAB)
    took = time.perf_counter() - t0
    assert r.returncode == 0, r.stderr[-3000:]
    assert took <= 60.0, took


# ------------------------------------------------------------------ real cuts (REAL GATE)
def real_rows(paths):
    rows = []
    for p in paths:
        t = pq.ParquetFile(p).read(columns=["coin", "minute_t", "move_1m_pct"])
        assert t.schema.field("minute_t").type == pa.int64(), t.schema
        for c, mt, v in zip(t.column("coin").to_pylist(), t.column("minute_t").to_pylist(),
                            t.column("move_1m_pct").to_pylist(), strict=True):
            rows.append((c, mt, v, v is not None and v == v and v > 0.05))
    return rows


def test_real_four_cuts_strong_event_and_recount(tmp_path, ledger):
    rows = real_rows(REAL_SAMPLES)
    for coin in {r[0] for r in rows}:
        mine = [r for r in rows if r[0] == coin and r[2] is not None and r[2] == r[2]]
        assert any(r[3] for r in mine) and not all(r[3] for r in mine), coin
    obs = mean_of_events(rows)
    m = 199
    rs = ok(run(tmp_path, REAL_SAMPLES, obs, "above", "shuffle", m, 3, ledger, event="move_1m_pct>0.05"))
    assert sorted(split(rs, "month")) == ["2025-10", "2025-11", "2026-01", "2026-03"], rs
    assert sorted(split(rs, "coin")) == ["BTC", "ETH", "HYPE", "SOL"], rs
    check_rows_against_recount(rs, rows, obs)
    s = summary(rs)
    assert close(s["p_chance"], 1 / (m + 1)), s  # moves above 0.05 percent against random minutes
    assert close(s["p_corrected"], N_TRIES / (m + 1)), s
    for r in split(rs, "coin").values():
        assert r["same_side"] is True, r


def test_real_coin_chance_mean_is_its_day_mean(tmp_path, ledger):
    rows = real_rows(REAL_SAMPLES)
    obs = mean_of_events(rows)
    m = 600
    rs = ok(run(tmp_path, REAL_SAMPLES, obs, "above", "shuffle", m, 8, ledger, event="move_1m_pct>0.05"))
    for coin, r in split(rs, "coin").items():
        mu, se = shuffle_expectation(rows, lambda x, c=coin: x[0] == c)
        assert abs(r["chance_mean"] - mu) <= 6 * se / math.sqrt(m) + 1e-12, (coin, r, mu, se)


def test_real_midnight_minute_belongs_to_the_cut_day(tmp_path, ledger):
    """The cut's last minute ends at 00:00:00 of the next day; as the only event, its shuffle group is the cut's
    day (1440 minutes), so its chance mean is near that day's mean, not its own move."""
    cut = REAL_SAMPLES[0]
    day = d0(2025, 10, 14)
    rows = real_rows([cut])
    last = [r for r in rows if r[1] == day + DAY]
    assert len(last) == 1 and last[0][2] is not None and last[0][2] == last[0][2], last
    rows = [(c, t, v, t == day + DAY) for c, t, v, _ in rows]
    m = 600
    obs = last[0][2]
    rs = ok(run(tmp_path, [cut], obs, "above", "shuffle", m, 6, ledger, event=f"minute_t>{day + DAY - 1}"))
    s = summary(rs)
    mu, se = shuffle_expectation(rows, lambda r: True)
    assert abs(s["chance_mean"] - mu) <= 6 * se / math.sqrt(m) + 1e-12, (s, mu, se, obs)
    assert sorted(split(rs, "month")) == ["2025-10"], rs


def test_real_cuts_only_read_and_receipt_pass(tmp_path, ledger):
    before = {p: p.read_bytes() for p in REAL_SAMPLES}
    rows = real_rows(REAL_SAMPLES)
    code, err, out = run(tmp_path, REAL_SAMPLES, mean_of_events(rows), "above", "shuffle", 50, 2, ledger,
                         event="move_1m_pct>0.05")
    assert code == 0, err
    for p, b in before.items():
        assert p.read_bytes() == b, p
    found = receipts(out)
    assert len(found) == 1, found
    rc = pq.ParquetFile(found[0]).read().to_pylist()[0]
    assert rc["result"] == "PASS" and rc["n_cases"] == 50 and rc["n_pass"] == 50, rc
