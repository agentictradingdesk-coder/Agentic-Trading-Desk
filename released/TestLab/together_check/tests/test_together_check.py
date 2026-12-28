"""T2 tests for together_check, written before the code (tester2, 8 Dec 2026).

Claims: testlab/tools/together_check/answers.toml (claims C1-C9, command, input, output_row, receipt_fields) and
lab owner ruling 1 (testlab/rulings/together_check_1.md): a stream is COL>=LEVEL, COL<=LEVEL or a bare boolean or
0/1 COL; the guard is loaded in one child process from --guard; the real sample is the lab's real cut.
Real types (REAL GATE): read from receipts/real_sample_schema.parquet at run time, never guessed; the clock is
minute_t, int64 unix seconds of the minute END; the lab day is minute ends in (d0, d0+86400], so a minute ending
00:00 belongs to the day before.
The coincidence rate (C2) is pyunicorn's trigger coincidence rate of A following B (EventSeries.
event_coincidence_analysis, pyunicorn 1.0.0): of the B events, leaving out those at or after
(last B event - lag - window), the share with an A event at tA - tB - lag in [0, window]. The recount below is that
rule written as a plain loop, separate code.
Not tested here, open in ARCHITECTURE.md section 19: which A column goes with which B column when both name
several (every test names one A or one B), what the shift null does past the series end, how the rates of several
stretches of one coin are joined (every test table has back-to-back minutes), the exact non-zero exit codes.
"""

import calendar
import json
import math
import random
import subprocess
import time
from pathlib import Path

import numpy as np
import pyarrow as pa
import pyarrow.parquet as pq
from hypothesis import assume, given, settings
from hypothesis import strategies as st

HOME = Path(__file__).resolve().parent.parent
LAB = next(p for p in HOME.parents if (p / "testlab" / "keeper" / "keeper.py").exists())
PY = LAB / "testlab" / ".venv_analysis" / "bin" / "python"
SRC = HOME / "src" / "together_check.py"
REAL_GUARD = Path("${HOME_DIR}/volat_release/TestLab/day_guard/current/src"
                  "/guard_v9g.py")
REAL_CUT = LAB / "testlab" / "real_cases" / "cuts" / "CUT_SOL_20251014.parquet"
REAL_SCHEMA = HOME / "receipts" / "real_sample_schema.parquet"
D0 = 1760400000  # 2025-10-14 00:00 UTC
DAY = "2025-10-14"
JUNE_1_2026 = 1780272000
KEY = ["coin_a", "coin_b", "stream_a", "stream_b", "window", "lag"]
OUT_COLS = KEY + ["n_b_events", "coincidence_rate", "null_rate", "null_spread", "share_at_or_beyond"]
RATES = ["coincidence_rate", "null_rate", "null_spread", "share_at_or_beyond"]

PLANTED_GUARD = '''"""planted guard_v9g for tests: the same names, the allowed list given."""
ALLOWED_CD = frozenset(tuple(x) for x in {allowed})
ALLOWED = sorted({{d for _, d in ALLOWED_CD}})
COINS = frozenset(c for c, _ in ALLOWED_CD)


class NotAllowedDay(Exception):
    pass
'''


# ------------------------------------------------------------------ helpers
def planted_guard(folder, allowed):
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / "guard_v9g.py"
    path.write_text(PLANTED_GUARD.format(allowed=repr(sorted(allowed))))
    return path


def make_table(path, cols_by_coin, start=D0):
    """One row per coin and minute; minute_t int64 unix s of the minute end, as the real cut keeps it.
    cols_by_coin: {coin: {column: list}}; a list of bools is stored as bool, of ints as int64, else float64."""
    names = sorted({k for cols in cols_by_coin.values() for k in cols})
    out = {"coin": [], "minute_t": []}
    out.update({k: [] for k in names})
    for coin, cols in cols_by_coin.items():
        n = len(next(iter(cols.values())))
        out["coin"] += [coin] * n
        out["minute_t"] += [start + 60 * (k + 1) for k in range(n)]
        for k in names:
            out[k] += list(cols[k])
    arrays = {"coin": pa.array(out["coin"], pa.string()), "minute_t": pa.array(out["minute_t"], pa.int64())}
    for k in names:
        vals = out[k]
        if all(isinstance(v, bool) for v in vals):
            arrays[k] = pa.array(vals, pa.bool_())
        elif all(isinstance(v, int) for v in vals):
            arrays[k] = pa.array(vals, pa.int64())
        elif all(isinstance(v, str) for v in vals):
            arrays[k] = pa.array(vals, pa.string())
        else:
            arrays[k] = pa.array(vals, pa.float64())
    pq.write_table(pa.table(arrays), path)
    return path


def run(root, table, a, b, window="2", lag="1", null="shift", pairing="same_coin", gaps="fill", draws="50",
        seed="1", guard=None, out=None, time_col="minute_t", drop=()):
    out = out or root / "out"
    if guard is None:
        guard = planted_guard(root / "g", {(c, DAY) for c in coins_of(table)})
    pairs = [("--input", str(table)), ("--a", a), ("--b", b), ("--window", str(window)), ("--lag", str(lag)),
             ("--null", null), ("--pairing", pairing), ("--gaps", gaps), ("--draws", str(draws)),
             ("--seed", str(seed)), ("--coin", "coin"), ("--time", time_col), ("--guard", str(guard)),
             ("--out", str(out))]
    args = [str(PY), "-B", str(SRC)]
    for flag, value in pairs:
        if flag not in drop:
            args += [flag, value]
    return subprocess.run(args, capture_output=True, text=True, timeout=900)


def coins_of(table):
    return sorted(set(pq.ParquetFile(table).read(columns=["coin"]).column("coin").to_pylist()))


def ok(r):
    assert r.returncode == 0, (r.returncode, r.stdout[-2000:], r.stderr[-4000:])


def read(path):
    return pq.ParquetFile(path).read().to_pylist()


def together(out):
    return sorted(read(out / "together.parquet"), key=lambda r: tuple(str(r[k]) for k in KEY))


def receipts(out):
    return sorted(out.rglob("receipt*.parquet"))


def empty(x):
    return x is None or (isinstance(x, float) and math.isnan(x))


def refused_cleanly(r, out):
    assert r.returncode != 0, (r.returncode, r.stderr[-2000:])
    assert not (out / "together.parquet").exists()
    found = receipts(out)
    assert len(found) == 1, found
    rc = read(found[0])[0]
    assert rc["result"] == "FAIL" and rc["check"] == "together_check", rc


def recount_trigger(a_times, b_times, window, lag):
    """Separate code: of the B events before (last B - lag - window), the share with an A event at
    tA - tB - lag in [0, window]. Times in whole minutes. None when no B event counts."""
    b_times, a_times = sorted(b_times), sorted(a_times)
    if not b_times:
        return None
    if lag == 0 and window == 0:
        kept = list(b_times)
    else:
        kept = [tb for tb in b_times if tb < b_times[-1] - lag - window]
    if not kept:
        return None
    hit = 0
    for tb in kept:
        for ta in a_times:
            if 0 <= ta - tb - lag <= window:
                hit += 1
                break
    return hit / len(kept)


def ones(series):
    return [i for i, x in enumerate(series) if x]


def bursty(rnd, n, bursts, length):
    s = [0] * n
    for _ in range(bursts):
        start = rnd.randrange(0, n - length)
        for k in range(start, start + length):
            s[k] = 1
    return s


# ------------------------------------------------------------------ known answers (worked by hand)
# 100 minutes, window 2, lag 1. B events at 10, 30, 50, 70, 90. A events at 13, 31, 50, 74, 92.
# B 10: A 13 at 13-10-1 = 2, in. B 30: A 31 at 0, in. B 50: A 50 at -1, out. B 70: A 74 at 3, out.
# B 90 is the last B event, at or after 90-1-2 = 87, so pyunicorn leaves it out (A 92 would follow it).
# Trigger rate = 2 of 4 = 0.5.
HAND_B = [10, 30, 50, 70, 90]
HAND_A = [13, 31, 50, 74, 92]


def hand_series(n=100):
    return [1 if i in HAND_A else 0 for i in range(n)], [1 if i in HAND_B else 0 for i in range(n)]


def test_known_hand_worked_rate_with_0_1_columns(tmp_path):
    a, b = hand_series()
    path = make_table(tmp_path / "in.parquet", {"XXX": {"a01": a, "b01": b}})
    ok(run(tmp_path, path, "a01", "b01", window="2", lag="1", null="hour", draws="20"))
    rows = together(tmp_path / "out")
    assert len(rows) == 1, rows
    r = rows[0]
    assert list(pq.ParquetFile(tmp_path / "out" / "together.parquet").schema_arrow.names) == OUT_COLS
    assert (r["coin_a"], r["coin_b"], r["stream_a"], r["stream_b"], r["window"], r["lag"]) == (
        "XXX", "XXX", "a01", "b01", 2, 1)
    assert r["n_b_events"] == 4
    assert math.isclose(r["coincidence_rate"], 0.5, abs_tol=1e-6), r
    assert math.isclose(recount_trigger(HAND_A, HAND_B, 2, 1), 0.5)


def test_known_hand_worked_rate_with_a_bare_boolean_column(tmp_path):
    a, b = hand_series()
    path = make_table(tmp_path / "in.parquet", {"XXX": {"abool": [bool(x) for x in a],
                                                         "bbool": [bool(x) for x in b]}})
    ok(run(tmp_path, path, "abool", "bbool", window="2", lag="1", draws="20"))
    r = together(tmp_path / "out")[0]
    assert r["n_b_events"] == 4 and math.isclose(r["coincidence_rate"], 0.5, abs_tol=1e-6), r


def test_known_hand_worked_rate_with_reading_and_level(tmp_path):
    """COL>=LEVEL and COL<=LEVEL on float readings; a null reading is no event; at the level is an event."""
    a, b = hand_series()
    ra = [0.004 if x else (None if i % 7 == 0 else 0.001) for i, x in enumerate(a)]
    rb = [-0.002 if x else (None if i % 9 == 0 else 0.0) for i, x in enumerate(b)]
    path = make_table(tmp_path / "in.parquet", {"XXX": {"ret_1m": ra, "oi_change": rb}})
    ok(run(tmp_path, path, "ret_1m>=0.004", "oi_change<=-0.002", window="2", lag="1", draws="20"))
    r = together(tmp_path / "out")[0]
    assert (r["stream_a"], r["stream_b"]) == ("ret_1m>=0.004", "oi_change<=-0.002"), r
    assert r["n_b_events"] == 4 and math.isclose(r["coincidence_rate"], 0.5, abs_tol=1e-6), r


def test_known_one_row_per_window_and_lag_same_coin(tmp_path):
    rnd = random.Random(3)
    cols = {c: {"a01": bursty(rnd, 300, 12, 3), "b01": bursty(rnd, 300, 12, 3)} for c in ("AAA", "BBB")}
    path = make_table(tmp_path / "in.parquet", cols)
    ok(run(tmp_path, path, "a01", "b01", window="1,5", lag="0,3", draws="10"))
    rows = together(tmp_path / "out")
    keys = sorted((r["coin_a"], r["coin_b"], r["window"], r["lag"]) for r in rows)
    assert keys == sorted((c, c, w, g) for c in ("AAA", "BBB") for w in (1, 5) for g in (0, 3))
    for r in rows:
        want = recount_trigger(ones(cols[r["coin_a"]]["a01"]), ones(cols[r["coin_b"]]["b01"]), r["window"], r["lag"])
        assert math.isclose(r["coincidence_rate"], want, abs_tol=1e-6), (r, want)


def test_known_every_coin_pair_pairs_a_of_each_coin_with_b_of_each_coin(tmp_path):
    rnd = random.Random(4)
    cols = {c: {"a01": bursty(rnd, 300, 12, 3), "b01": bursty(rnd, 300, 12, 3)} for c in ("AAA", "BBB")}
    path = make_table(tmp_path / "in.parquet", cols)
    ok(run(tmp_path, path, "a01", "b01", window="3", lag="1", pairing="every_coin_pair", draws="10"))
    rows = together(tmp_path / "out")
    assert sorted((r["coin_a"], r["coin_b"]) for r in rows) == [("AAA", "AAA"), ("AAA", "BBB"), ("BBB", "AAA"),
                                                               ("BBB", "BBB")]
    for r in rows:
        want = recount_trigger(ones(cols[r["coin_a"]]["a01"]), ones(cols[r["coin_b"]]["b01"]), 3, 1)
        assert math.isclose(r["coincidence_rate"], want, abs_tol=1e-6), (r, want)
        assert r["n_b_events"] == sum(t < max(ones(cols[r["coin_b"]]["b01"])) - 4 for t in ones(cols[r["coin_b"]]["b01"])), r


def test_known_no_b_event_gives_empty_rates_never_zero_and_receipt_counts(tmp_path):
    a, b = hand_series()
    path = make_table(tmp_path / "in.parquet", {"XXX": {"a01": a, "b01": b}, "ZZZ": {"a01": a, "b01": [0] * 100}})
    before = path.read_bytes()
    ok(run(tmp_path, path, "a01", "b01", draws="20"))
    assert path.read_bytes() == before
    rows = {r["coin_a"]: r for r in together(tmp_path / "out")}
    z = rows["ZZZ"]
    assert z["n_b_events"] == 0 and all(empty(z[k]) for k in RATES), z
    assert not empty(rows["XXX"]["coincidence_rate"])
    found = receipts(tmp_path / "out")
    assert len(found) == 1
    t = pq.ParquetFile(found[0]).read()
    assert t.column_names == ["tool", "tool_fp", "check", "input_fp", "pass_line", "pass_line_utc",
                              "started_utc", "result", "n_cases", "n_pass", "n_fail", "run_s", "written_utc"]
    rc = t.to_pylist()[0]
    assert rc["check"] == "together_check" and rc["result"] == "PASS", rc
    assert (rc["n_cases"], rc["n_pass"], rc["n_fail"]) == (2, 1, 1), rc


def test_known_hour_null_with_a_every_minute_has_no_spread(tmp_path):
    """Every minute an A event: a shuffle within the hour moves nothing, so every draw equals the rate."""
    _, b = hand_series(180)
    path = make_table(tmp_path / "in.parquet", {"XXX": {"a01": [1] * 180, "b01": b}})
    ok(run(tmp_path, path, "a01", "b01", window="2", lag="1", null="hour", draws="30"))
    r = together(tmp_path / "out")[0]
    assert math.isclose(r["coincidence_rate"], 1.0, abs_tol=1e-6), r
    assert math.isclose(r["null_rate"], 1.0, abs_tol=1e-6) and math.isclose(r["null_spread"], 0.0, abs_tol=1e-9)
    assert math.isclose(r["share_at_or_beyond"], 1.0), r


def test_known_hour_null_keeps_each_a_event_in_its_hour(tmp_path):
    """A only in hour 00, B only in hour 01, window 2 lag 0: no A can follow a B, in the data or in any draw of
    a shuffle within the same hour of day. A Poisson or whole-day shuffle would give draws above 0."""
    rnd = random.Random(8)
    a = [1 if i < 55 and rnd.random() < 0.4 else 0 for i in range(120)]
    b = [1 if 63 <= i < 117 and i % 4 == 0 else 0 for i in range(120)]
    path = make_table(tmp_path / "in.parquet", {"XXX": {"a01": a, "b01": b}})
    ok(run(tmp_path, path, "a01", "b01", window="2", lag="0", null="hour", draws="100"))
    r = together(tmp_path / "out")[0]
    assert r["coincidence_rate"] == 0 and r["null_rate"] == 0 and r["null_spread"] == 0, r
    assert math.isclose(r["share_at_or_beyond"], 1.0), r


# ------------------------------------------------------------------ planted follow (C4)
def follow_case(seed, n=1440):
    rnd = random.Random(seed)
    b = bursty(rnd, n, 25, 3)
    a = bursty(rnd, n, 10, 3)
    for i in ones(b):
        if i + 4 < n:
            a[i + 4] = 1  # lag 3, window 2: A at tB + 3 + 1
    return a, b


def test_planted_follow_at_the_named_lag_gives_share_near_0(tmp_path):
    a, b = follow_case(11)
    path = make_table(tmp_path / "in.parquet", {"XXX": {"a01": a, "b01": b}})
    for null in ("shift", "hour"):
        out = tmp_path / null
        ok(run(tmp_path, path, "a01", "b01", window="2", lag="3", null=null, draws="200", out=out))
        r = together(out)[0]
        assert r["coincidence_rate"] >= 0.95, r
        assert r["share_at_or_beyond"] <= 0.02, r
        assert r["coincidence_rate"] > r["null_rate"] + 3 * r["null_spread"], r


# ------------------------------------------------------------------ planted inputs the tool must refuse (C7)
def small_table(path, extra=None):
    a, b = hand_series()
    cols = {"a01": a, "b01": b, "ra": [float(x) for x in a]}
    cols.update(extra or {})
    return make_table(path, {"XXX": cols})


def test_planted_disallowed_coin_day_refused(tmp_path):
    a, b = hand_series()
    path = make_table(tmp_path / "in.parquet", {"XXX": {"a01": a, "b01": b}, "YYY": {"a01": a, "b01": b}})
    guard = planted_guard(tmp_path / "g2", {("XXX", DAY)})
    refused_cleanly(run(tmp_path, path, "a01", "b01", guard=guard), tmp_path / "out")


def test_planted_stream_in_no_allowed_form_refused(tmp_path):
    path = small_table(tmp_path / "in.parquet")
    for i, bad in enumerate(("ra>0.5", "ra==1", "ra>=", ">=0.5", "ra>=abc")):
        out = tmp_path / f"o{i}"
        refused_cleanly(run(tmp_path, path, bad, "b01", out=out), out)


def test_planted_missing_column_refused(tmp_path):
    path = small_table(tmp_path / "in.parquet")
    refused_cleanly(run(tmp_path, path, "a01", "not_there", out=tmp_path / "o1"), tmp_path / "o1")
    refused_cleanly(run(tmp_path, path, "not_there>=1", "b01", out=tmp_path / "o2"), tmp_path / "o2")


def test_planted_bare_column_not_boolean_or_0_1_refused(tmp_path):
    path = small_table(tmp_path / "in.parquet", {"half": [0.5] * 100, "two": [2] * 50 + [0] * 50})
    refused_cleanly(run(tmp_path, path, "half", "b01", out=tmp_path / "o1"), tmp_path / "o1")
    refused_cleanly(run(tmp_path, path, "a01", "two", out=tmp_path / "o2"), tmp_path / "o2")


def test_planted_level_on_text_column_refused(tmp_path):
    path = small_table(tmp_path / "in.parquet", {"word": ["x"] * 100})
    refused_cleanly(run(tmp_path, path, "word>=1", "b01"), tmp_path / "out")


def test_planted_window_or_lag_not_whole_minutes_refused(tmp_path):
    path = small_table(tmp_path / "in.parquet")
    refused_cleanly(run(tmp_path, path, "a01", "b01", window="1.5", out=tmp_path / "o1"), tmp_path / "o1")
    refused_cleanly(run(tmp_path, path, "a01", "b01", lag="x", out=tmp_path / "o2"), tmp_path / "o2")


def test_planted_draws_below_1_refused(tmp_path):
    path = small_table(tmp_path / "in.parquet")
    refused_cleanly(run(tmp_path, path, "a01", "b01", draws="0"), tmp_path / "out")


def test_planted_null_pairing_gaps_words_refused(tmp_path):
    path = small_table(tmp_path / "in.parquet")
    cases = [{"null": "poisson"}, {"pairing": "all"}, {"gaps": "skip"}, {"drop": ("--pairing",)},
             {"drop": ("--gaps",)}]
    for i, kw in enumerate(cases):
        out = tmp_path / f"o{i}"
        refused_cleanly(run(tmp_path, path, "a01", "b01", out=out, **kw), out)


# ------------------------------------------------------------------ cut-off date
def test_cutoff_minute_on_or_after_1_june_2026_refused(tmp_path):
    a, b = hand_series()
    path = make_table(tmp_path / "in.parquet", {"XXX": {"a01": a, "b01": b}}, start=JUNE_1_2026)
    guard = planted_guard(tmp_path / "g3", {("XXX", "2026-06-01")})
    refused_cleanly(run(tmp_path, path, "a01", "b01", guard=guard), tmp_path / "out")


# ------------------------------------------------------------------ recount by separate code (C2)
def test_recount_rate_and_counts_on_bursty_streams(tmp_path):
    rnd = random.Random(21)
    cols = {c: {"a01": bursty(rnd, 600, 20, 4), "b01": bursty(rnd, 600, 15, 2)} for c in ("AAA", "BBB", "CCC")}
    path = make_table(tmp_path / "in.parquet", cols)
    ok(run(tmp_path, path, "a01", "b01", window="0,2,7", lag="0,4", draws="20"))
    rows = together(tmp_path / "out")
    assert len(rows) == 3 * 3 * 2
    for r in rows:
        a, b = ones(cols[r["coin_a"]]["a01"]), ones(cols[r["coin_b"]]["b01"])
        assert r["n_b_events"] == (len(b) if r["window"] + r["lag"] == 0 else sum(t < max(b, default=0) - r["window"] - r["lag"] for t in b)), r
        assert math.isclose(r["coincidence_rate"], recount_trigger(a, b, r["window"], r["lag"]), abs_tol=1e-6), r
        assert 0 <= r["null_rate"] <= 1 and r["null_spread"] >= 0, r
        k = r["share_at_or_beyond"] * 20
        assert 0 <= r["share_at_or_beyond"] <= 1 and math.isclose(k, round(k), abs_tol=1e-9), r


# ------------------------------------------------------------------ rules that always hold
@settings(max_examples=5, deadline=None)
@given(seed=st.integers(0, 10**6), window=st.integers(0, 6), lag=st.integers(0, 6),
       pa_=st.floats(0.02, 0.3), pb=st.floats(0.02, 0.3))
def test_property_rate_equals_recount_and_rerun_gives_same_rows(tmp_path_factory, seed, window, lag, pa_, pb):
    rnd = random.Random(seed)
    n = 240
    a = [1 if rnd.random() < pa_ else 0 for _ in range(n)]
    b = [1 if rnd.random() < pb else 0 for _ in range(n)]
    assume(sum(a) > 0 and recount_trigger(ones(a), ones(b), window, lag) is not None)
    root = tmp_path_factory.mktemp("p")
    path = make_table(root / "in.parquet", {"XXX": {"a01": a, "b01": b}})
    ok(run(root, path, "a01", "b01", window=str(window), lag=str(lag), draws="15", seed=str(seed),
           out=root / "o1"))
    ok(run(root, path, "a01", "b01", window=str(window), lag=str(lag), draws="15", seed=str(seed),
           out=root / "o2"))
    r1, r2 = together(root / "o1"), together(root / "o2")
    assert r1 == r2  # C5: the same input, arguments, draws and seed give the same rows
    r = r1[0]
    assert math.isclose(r["coincidence_rate"], recount_trigger(ones(a), ones(b), window, lag), abs_tol=1e-6), r
    assert 0 <= r["share_at_or_beyond"] <= 1 and r["null_spread"] >= 0


# ------------------------------------------------------------------ chance line
def test_chance_independent_bursty_streams_share_spread_over_0_to_1(tmp_path):
    rnd = random.Random(77)
    coins = [f"C{i:02d}" for i in range(12)]
    cols = {c: {"a01": bursty(rnd, 1440, 20, 4), "b01": bursty(rnd, 1440, 20, 4)} for c in coins}
    path = make_table(tmp_path / "in.parquet", cols)
    ok(run(tmp_path, path, "a01", "b01", window="3", lag="0", null="shift", draws="100", seed="5"))
    rows = together(tmp_path / "out")
    shares = [r["share_at_or_beyond"] for r in rows]
    assert len(shares) == 12
    assert sum(s <= 0.05 for s in shares) <= 3, shares
    assert 0.2 <= float(np.mean(shares)) <= 0.8, shares
    inside = sum(abs(r["coincidence_rate"] - r["null_rate"]) <= 3 * r["null_spread"] + 1e-9 for r in rows)
    assert inside >= 10, rows


# ------------------------------------------------------------------ speed (R11: over 5 minutes means redesign)
def test_speed_one_full_day_four_coins_200_draws(tmp_path):
    rnd = random.Random(41)
    cols = {c: {"a01": bursty(rnd, 1440, 30, 4), "b01": bursty(rnd, 1440, 30, 4)} for c in ("A", "B", "C", "D")}
    path = make_table(tmp_path / "in.parquet", cols)
    began = time.monotonic()
    ok(run(tmp_path, path, "a01", "b01", window="2,10", lag="0,5", draws="200"))
    assert time.monotonic() - began < 300


# ------------------------------------------------------------------ the real case (REAL GATE)
def real_schema():
    rows = pq.ParquetFile(REAL_SCHEMA).read().to_pylist()  # the keeper's rows: path, column, type (arrow type text)
    return {r["column"]: r["type"] for r in rows if Path(r["path"]).name == REAL_CUT.name}


def real_cut_table():
    return pq.ParquetFile(REAL_CUT).read()


def level_at(values, q):
    v = np.asarray([x for x in values if x is not None and not math.isnan(x)], dtype=float)
    return float(np.round(np.quantile(v, q), 6))


def events_at(times, values, op, level):
    return [(t - times[0]) // 60 for t, x in zip(times, values)
            if x is not None and not math.isnan(x) and (x >= level if op == ">=" else x <= level)]


def test_real_sol_cut_through_the_real_guard(tmp_path):
    schema = real_schema()
    assert schema.get("minute_t") == "int64" and schema.get("move_1m_pct") == "double", schema
    assert schema.get("coin") in ("string", "large_string"), schema
    other = sorted(k for k, t in schema.items() if t == "double" and k != "move_1m_pct")
    assert other, schema
    t = real_cut_table()
    times = t.column("minute_t").to_pylist()
    assert times == sorted(times) and D0 < times[0] and times[-1] <= D0 + 86400, (times[0], times[-1])
    rb = next(k for k in other if len([x for x in t.column(k).to_pylist() if x is not None]) > 100
              and float(np.nanstd(np.asarray(t.column(k).to_pylist(), dtype=float))) > 0)
    move = t.column("move_1m_pct").to_pylist()
    la, lb = level_at(move, 0.95), level_at(t.column(rb).to_pylist(), 0.95)
    sa, sb = f"move_1m_pct>={la}", f"{rb}>={lb}"
    before = REAL_CUT.read_bytes()
    ok(run(tmp_path, REAL_CUT, sa, sb, window="5,15", lag="0,5", null="hour", draws="50", guard=REAL_GUARD))
    assert REAL_CUT.read_bytes() == before
    rows = together(tmp_path / "out")
    assert sorted((r["window"], r["lag"]) for r in rows) == [(5, 0), (5, 5), (15, 0), (15, 5)], rows
    a_ev = events_at(times, move, ">=", la)
    b_ev = events_at(times, t.column(rb).to_pylist(), ">=", lb)
    for r in rows:
        assert (r["coin_a"], r["coin_b"], r["stream_a"], r["stream_b"]) == ("SOL", "SOL", sa, sb), r
        assert r["n_b_events"] == (len(b_ev) if r["window"] + r["lag"] == 0 else sum(t < max(b_ev, default=0) - r["window"] - r["lag"] for t in b_ev)), r
        assert math.isclose(r["coincidence_rate"], recount_trigger(a_ev, b_ev, r["window"], r["lag"]),
                            abs_tol=1e-6), r
        assert 0 <= r["share_at_or_beyond"] <= 1, r
    rc = read(receipts(tmp_path / "out")[0])[0]
    assert rc["result"] == "PASS" and rc["n_cases"] == 4, rc


ALLOWED_SCRIPT = r'''
import importlib.util, json, os, sys
sys.path.insert(0, os.path.dirname(sys.argv[1]))
spec = importlib.util.spec_from_file_location("guard_v9g", sys.argv[1])
g = importlib.util.module_from_spec(spec)
spec.loader.exec_module(g)
print(json.dumps(sorted((str(c), str(d)[:10]) for c, d in g.ALLOWED_CD)))
'''


def real_allowed(tmp_path):
    script = tmp_path / "allowed.py"
    script.write_text(ALLOWED_SCRIPT)
    r = subprocess.run([str(PY), "-B", str(script), str(REAL_GUARD)], capture_output=True, text=True, timeout=600)
    # the guard's open-log write at exit may be refused where OPENLOG_V9 is not writable (the sandbox), which makes
    # the exit code 1 after the answer is printed; the answer on stdout is what this helper needs
    lines = r.stdout.strip().splitlines()
    assert lines and lines[-1].startswith("["), "guard child: " + " | ".join(r.stderr.splitlines()[:14])
    return {tuple(x) for x in json.loads(lines[-1])}


def edge_day(allowed, step):
    """(coin, d0) of an allowed coin-day whose day d + step is not allowed for that coin."""
    for c, d in sorted(allowed):
        d0 = calendar.timegm(time.strptime(d, "%Y-%m-%d"))
        other = time.strftime("%Y-%m-%d", time.gmtime(d0 + step * 86400))
        if (c, other) not in allowed:
            return c, d0
    raise AssertionError("no edge day in the allowed list")


def real_rows_moved(path, coin, first, last):
    """Rows of the real cut (its own types for coin, minute_t and move_1m_pct), moved to minute ends first..last."""
    t = real_cut_table()
    n = (last - first) // 60 + 1
    take = t.slice(t.num_rows - n, n)
    schema = pa.schema([t.schema.field("coin"), t.schema.field("minute_t"), t.schema.field("move_1m_pct")])
    moved = pa.table({"coin": pa.array([coin] * n, schema.field("coin").type),
                      "minute_t": pa.array(list(range(first, last + 1, 60)), pa.int64()),
                      "move_1m_pct": take.column("move_1m_pct")}, schema=schema)
    pq.write_table(moved, path)
    move = moved.column("move_1m_pct").to_pylist()
    return level_at(move, 0.8), level_at(move, 0.2)


def test_real_guard_day_edge_minute_ending_0000_belongs_to_the_day_before(tmp_path):
    allowed = real_allowed(tmp_path)
    # minutes ending in (d0, d0+86400] of an allowed day whose next day is not allowed: the last ends 00:00, still day d
    coin, a0 = edge_day(allowed, 1)
    hi, lo = real_rows_moved(tmp_path / "a.parquet", coin, a0 + 86400 - 3600 + 60, a0 + 86400)
    r = run(tmp_path, tmp_path / "a.parquet", f"move_1m_pct>={hi}", f"move_1m_pct<={lo}", window="2", lag="0",
            draws="10", guard=REAL_GUARD, out=tmp_path / "oa")
    assert r.returncode == 0 and (tmp_path / "oa" / "together.parquet").exists(), r.stderr[-3000:]
    # the minute ending 00:00 of an allowed day d belongs to day d-1, not allowed for that coin: refused
    coin, b0 = edge_day(allowed, -1)
    hi, lo = real_rows_moved(tmp_path / "b.parquet", coin, b0, b0 + 3600)
    refused_cleanly(run(tmp_path, tmp_path / "b.parquet", f"move_1m_pct>={hi}", f"move_1m_pct<={lo}",
                        window="2", lag="0", draws="10", guard=REAL_GUARD, out=tmp_path / "ob"), tmp_path / "ob")
