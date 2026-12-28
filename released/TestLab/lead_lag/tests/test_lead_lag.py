"""T2 tests for lead_lag, written before the code (tester7, 8 Dec 2026).

Claims C1-C9 from answers.toml (judge stamped 2026-12-08T11:04:53Z), decisions.toml, ARCHITECTURE.md and lab ruling
lead_lag_1 (stability); src/ was not read.
Every made-up input is the real cut testlab/real_cases/cuts/CUT_SOL_20251014.parquet (the real_sample) with rows
repeated and some columns rewritten, so its schema is the real one exactly: coin (string), t (timestamp[ns, UTC],
minute END), minute_t (int64 unix s), move_1m_pct and the <store>.<reading> doubles.
--time is t (answers.toml input: "--time names the time column (UTC timestamp)"). --coin is coin.
--guard is a planted guard_v9g (the contract: "so a test can give it a planted guard") that has the real guard's
functions check(d, what, coin) and path(c, d), records each coin-day it is asked and refuses the ones the test names;
the test_real_* tests also run the real guard_v9g.
The tool is run in-process (lead_lag.main with sys.argv set) so lines run and planted faults count.
The receipt is looked for under --out (ARCHITECTURE.md section 15: writes only in OUT_DIR).
"""

import contextlib
import hashlib
import io
import math
import sys
import tempfile
import time
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pyarrow as pa
import pyarrow.compute as pc
import pyarrow.parquet as pq
import pytest
from hypothesis import HealthCheck, given, settings
from hypothesis import strategies as st

HOME = Path(__file__).resolve().parent.parent
LAB = next(p for p in HOME.parents if (p / "testlab" / "keeper" / "keeper.py").exists())
CUTS = LAB / "testlab" / "real_cases" / "cuts"
SOL = CUTS / "CUT_SOL_20251014.parquet"  # testlab/k set real_sample
BTC = CUTS / "CUT_BTC_20251125.parquet"  # testlab/k set real_sample
GUARD = Path("${HOME_DIR}/volat_release/TestLab/day_guard/current/src"
             "/guard_v9g.py")  # ASK.md: the guard path
CUTOFF = 1780272000  # 2026-06-01 00:00:00 UTC, unix s (ASK.md: nothing from 1 Jun 2026 on)
SPEED_LIMIT_S = 60.0  # ARCHITECTURE.md section 3: seconds to a minute per run on the 116 coin-days (R11)
LCOL = "dim7_book.b_top"  # real double column of the cut, rewritten as the leader reading
FCOL = "dim4_volume.vol_bn"  # real double column of the cut, rewritten as the follower reading
DAY = 86400


def utc(y, m, d, hh=0, mm=0):
    return int(datetime(y, m, d, hh, mm, tzinfo=timezone.utc).timestamp())


T0 = utc(2025, 10, 14, 6)  # inside an allowed real day (the SOL cut's day)

FAKE_GUARD = '''
import os
HERE = os.path.dirname(os.path.abspath(__file__))
class NotAllowedDay(Exception):
    pass
def _day(d):
    if hasattr(d, "date") and callable(d.date):
        d = d.date()
    if hasattr(d, "isoformat") and not isinstance(d, str):
        return d.isoformat()[:10]
    s = str(d).strip()
    if len(s) >= 8 and s[:8].isdigit():
        return s[:4] + "-" + s[4:6] + "-" + s[6:8]
    return s[:10]
def _ask(c, d):
    day = _day(d)
    with open(os.path.join(HERE, "asked.txt"), "a") as f:
        f.write(str(c) + "\\t" + day + "\\n")
    p = os.path.join(HERE, "refuse.txt")
    no = open(p).read().split() if os.path.exists(p) else []
    if str(c) + ":" + day in no:
        raise NotAllowedDay("REFUSED: a coin-day that is not allowed (planted guard)")
    return True
class _CD:
    def __contains__(self, cd):
        try:
            return _ask(cd[0], cd[1])
        except NotAllowedDay:
            return False
ALLOWED_CD = _CD()
def check(d, what="", coin=None):
    return _ask(coin, d)
def path(c, d, layer="SIZESPEED", root=None):
    _ask(c, d)
    return ""
'''


# ---------------------------------------------------------------- helpers

def read(path):
    return pq.ParquetFile(path).read()


def fake_guard(folder, refuse=()):
    """A planted guard_v9g in folder; refuse holds 'COIN:YYYY-MM-DD' coin-days it refuses."""
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "guard_v9g.py").write_text(FAKE_GUARD)
    (folder / "refuse.txt").write_text("\n".join(refuse) + "\n")
    return folder / "guard_v9g.py"


def asked(guard):
    p = Path(guard).parent / "asked.txt"
    if not p.exists():
        return set()
    return {tuple(line.split("\t")) for line in p.read_text().splitlines() if line.strip()}


def edge_day(sec):
    """The guard's day edges: a coin-day is (d0, d0+86400], so a time at 00:00 belongs to the day before."""
    d0 = ((sec - 1) // DAY) * DAY
    return datetime.fromtimestamp(d0, tz=timezone.utc).strftime("%Y-%m-%d")


def build(spec, template=SOL):
    """spec: {coin: (secs, {column: values})}. The real cut's row 0 repeated, with coin, t, minute_t and the named
    columns rewritten in their real types (None = empty)."""
    tpl = read(template)
    parts = []
    for coin, (secs, cols) in spec.items():
        n = len(secs)
        t = tpl.take(pa.array([0] * n, pa.int64()))
        f = t.schema.field("coin")
        t = t.set_column(t.schema.get_field_index("coin"), f, pa.array([coin] * n, f.type))
        ft = t.schema.field("t")
        k = {"s": 1, "ms": 1000, "us": 1_000_000, "ns": 1_000_000_000}[ft.type.unit]
        t = t.set_column(t.schema.get_field_index("t"), ft,
                         pc.cast(pa.array([int(s) * k for s in secs], pa.int64()), ft.type))
        fm = t.schema.field("minute_t")
        t = t.set_column(t.schema.get_field_index("minute_t"), fm, pa.array([int(s) for s in secs], fm.type))
        for name, values in cols.items():
            fc = t.schema.field(name)
            vals = [None if v is None else float(v) for v in values]
            t = t.set_column(t.schema.get_field_index(name), fc, pa.array(vals, fc.type))
        parts.append(t)
    return pa.concat_tables(parts)


def write(table, path):
    pq.write_table(table, path)
    return path


def real_pair_table(paths):
    """Real cuts stacked on their common columns, in the first cut's column order and types."""
    tabs = [read(p) for p in paths]
    common = [c for c in tabs[0].column_names if all(c in t.column_names for t in tabs)]
    return pa.concat_tables([t.select(common).cast(tabs[0].select(common).schema) for t in tabs])


def run(inp, out, pairs, lags, step=60, move="diff", guard=None, coin="coin", time_col="t", drop=()):
    """Run the tool in-process; give (exit code, stderr text). drop: argument names left out."""
    import lead_lag  # here, not at the top, so each test fails on its own before the code exists
    args = {"--input": str(inp), "--coin": coin, "--time": time_col,
            "--pairs": ";".join(f"{a},{b}" for a, b in pairs),
            "--lags": ",".join(str(k) for k in lags), "--step": str(step), "--move": move,
            "--guard": str(guard), "--out": str(out)}
    argv = ["lead_lag.py"]
    for k, v in args.items():
        if k not in drop:
            argv.append(f"{k}={v}")  # name=value, so a negative lag is never read as an option
    Path(out).mkdir(parents=True, exist_ok=True)
    err = io.StringIO()
    old = sys.argv
    sys.argv = argv
    code = 0
    try:
        with contextlib.redirect_stderr(err):
            rc = lead_lag.main()
        code = int(rc or 0)
    except SystemExit as e:
        code = e.code if isinstance(e.code, int) else (0 if e.code is None else 1)
    finally:
        sys.argv = old
    return code, err.getvalue()


def receipt(out):
    found = sorted(Path(out).rglob("*receipt*.parquet"))
    assert len(found) == 1, found
    rows = read(found[0]).to_pylist()
    assert len(rows) == 1
    return rows[0]


def refused(out, code, err):
    assert code != 0, err
    assert not (Path(out) / "lags.parquet").exists()
    assert not (Path(out) / "peaks.parquet").exists()
    assert receipt(out)["result"] == "FAIL"


def outputs(out):
    """{(leader, follower, lag, period_kind, period): (n, corr)}, {(leader, follower): peak row}; checks C1 shapes."""
    lt = read(Path(out) / "lags.parquet")
    pt = read(Path(out) / "peaks.parquet")
    need_l = {"leader", "follower", "lag", "period_kind", "period", "n", "corr"}
    need_p = {"leader", "follower", "peak_lag", "peak_corr", "n_months", "months_at_peak", "stability",
              "first_half_peak_lag", "second_half_peak_lag"}
    assert need_l <= set(lt.column_names), lt.column_names
    assert need_p <= set(pt.column_names), pt.column_names
    lags = {}
    for r in lt.to_pylist():
        key = (r["leader"], r["follower"], int(r["lag"]), r["period_kind"], r["period"])
        assert key not in lags, key
        lags[key] = (int(r["n"]), r["corr"])
    peaks = {}
    for r in pt.to_pylist():
        key = (r["leader"], r["follower"])
        assert key not in peaks, key
        peaks[key] = r
    return lags, peaks


# ---------------------------------------------------------------- the recount (separate code: dicts and numpy)

def series(table, coin, col):
    secs = table.column("minute_t").to_pylist()
    coins = table.column("coin").to_pylist()
    vals = table.column(col).to_pylist()
    return {s: v for s, c, v in zip(secs, coins, vals) if c == coin}


def moves(ser, step, kind):
    m = {}
    for s, v in ser.items():
        p = ser.get(s - step)
        if v is None or p is None or (s - step) not in ser:
            continue
        if kind == "pct":
            if p == 0:
                continue
            m[s] = v / p - 1.0
        else:
            m[s] = v - p
    return m


def pearson(xs, ys):
    if len(xs) < 2:
        return None
    return float(np.corrcoef(np.array(xs, dtype=np.float64), np.array(ys, dtype=np.float64))[0, 1])


def month_of(sec):
    return datetime.fromtimestamp(sec, tz=timezone.utc).strftime("%Y-%m")


def best(corrs):
    """decisions.toml the lag of the peak: the lag with the largest non-null corr, None when all are null."""
    ok = [(c, k) for k, c in corrs.items() if c is not None and not math.isnan(c)]
    if not ok:
        return None, None
    c, k = max(ok)
    return k, c


def recount(table, pairs, lags, step, kind):
    """Gives the same two dicts as outputs(), worked by separate code."""
    allsecs = table.column("minute_t").to_pylist()
    mid = (min(allsecs) + max(allsecs)) / 2.0
    lag_rows, peak_rows = {}, {}
    for a, b in pairs:
        (ca, xa), (cb, xb) = a.split(":", 1), b.split(":", 1)
        ml = moves(series(table, ca, xa), step, kind)
        mf = moves(series(table, cb, xb), step, kind)
        whole, months, halves = {}, {}, {}
        for k in lags:
            pts = [(t, ml[t], mf[t + k * step]) for t in sorted(ml) if (t + k * step) in mf]
            whole[k] = pearson([p[1] for p in pts], [p[2] for p in pts])
            groups = {}
            for t, x, y in pts:
                groups.setdefault(("month", month_of(t)), []).append((x, y))
                groups.setdefault(("half", "first" if t < mid else "second"), []).append((x, y))
            for pk, per in {("month", month_of(t)) for t in ml} | {("half", "first"), ("half", "second")}:
                g = groups.get((pk, per), [])
                c = pearson([x for x, _ in g], [y for _, y in g])
                lag_rows[(a, b, k, pk, per)] = (len(g), c)
                (months if pk == "month" else halves).setdefault(per, {})[k] = c
        pl, pc_ = best(whole)
        mpeaks = [best(cs)[0] for cs in months.values()]
        mpeaks = [p for p in mpeaks if p is not None]
        n_months = len(mpeaks)
        at = sum(1 for p in mpeaks if p == pl) if pl is not None else 0
        stab = None if (pl is None or n_months == 0) else at / n_months
        peak_rows[(a, b)] = {"peak_lag": pl, "peak_corr": pc_, "n_months": n_months, "months_at_peak": at,
                             "stability": stab, "first_half_peak_lag": best(halves.get("first", {}))[0],
                             "second_half_peak_lag": best(halves.get("second", {}))[0]}
    return lag_rows, peak_rows


def same_corr(x, y):
    if x is None or y is None:
        return x is None and y is None
    if math.isnan(x) or math.isnan(y):
        return math.isnan(x) and math.isnan(y)
    return abs(x - y) <= 1e-9


def assert_matches(out, table, pairs, lags, step, kind):
    lags_t, peaks_t = outputs(out)
    lags_r, peaks_r = recount(table, pairs, lags, step, kind)
    for key, (n, c) in lags_t.items():
        if n < 2:
            assert c is None, (key, n, c)  # C2: corr empty when n is below 2
    # a period with no pair of moves at all may or may not have a row (n 0): only rows with moves are compared
    full_t = {k for k, v in lags_t.items() if v[0] > 0}
    lags_r = {k: v for k, v in lags_r.items() if v[0] > 0}
    assert full_t == set(lags_r), sorted(full_t ^ set(lags_r))[:10]
    for key, (n, c) in lags_r.items():
        assert lags_t[key][0] == n, (key, lags_t[key], n)
        assert same_corr(lags_t[key][1], c), (key, lags_t[key], c)
    assert set(peaks_t) == set(peaks_r)
    for key, r in peaks_r.items():
        got = peaks_t[key]
        for f in ("peak_lag", "n_months", "months_at_peak", "first_half_peak_lag", "second_half_peak_lag"):
            assert (None if got[f] is None else int(got[f])) == r[f], (key, f, got[f], r[f])
        assert same_corr(got["peak_corr"], r["peak_corr"]), (key, got["peak_corr"], r["peak_corr"])
        assert same_corr(got["stability"], r["stability"]), (key, got["stability"], r["stability"])
    return lags_t, peaks_t


def walk(rng, n, start=100.0, scale=0.5):
    return list(start + np.cumsum(rng.normal(0.0, scale, n)))


def follower_from_moves(fm, start=50.0):
    return [start] + list(start + np.cumsum(fm))


def lagged_pair(rng, n, k, noise=0.1):
    """Leader walk of n levels; follower move at t = leader move at t - k steps (plus noise): the leader leads by k."""
    lead = walk(rng, n)
    lm = np.diff(lead)
    fm = np.empty(n - 1)
    for i in range(n - 1):
        j = i - k
        fm[i] = (lm[j] if 0 <= j < n - 1 else rng.normal(0.0, 0.5)) + rng.normal(0.0, noise)
    return lead, follower_from_moves(fm)


def two_coin(secs, lead, foll):
    return {"BTC": (secs, {LCOL: lead}), "SOL": (secs, {FCOL: foll})}


P = [("BTC:" + LCOL, "SOL:" + FCOL)]


# ---------------------------------------------------------------- known answers

# hand-made levels (diff moves: leader 1,-1,2,0,3; follower 0,1,-1,2,0)
HL = [100.0, 101.0, 100.0, 102.0, 102.0, 105.0]
HF = [50.0, 50.0, 51.0, 50.0, 52.0, 52.0]


def test_known_hand_count_corr_and_n(tmp_path):
    """C2: corr and n against a hand count. lag 0: 5 pairs, corr = -5/sqrt(52); lag 1: (1,1),(-1,-1),(2,2),(0,0),
    corr 1, n 4; lag 2: (1,-1),(-1,2),(2,0), corr -11/14, n 3; lag 7: n 0, corr empty."""
    secs = [T0 + 60 * i for i in range(6)]
    inp = write(build(two_coin(secs, HL, HF)), tmp_path / "in.parquet")
    g = fake_guard(tmp_path / "g")
    code, err = run(inp, tmp_path / "out", P, [0, 1, 2, 7], guard=g)
    assert code == 0, err
    lags_t, peaks_t = outputs(tmp_path / "out")
    a, b = P[0]
    want = {0: (5, -5 / math.sqrt(52)), 1: (4, 1.0), 2: (3, -11 / 14), 7: (0, None)}
    for k, (n, c) in want.items():
        got = lags_t[(a, b, k, "month", "2025-10")]
        assert got[0] == n, (k, got)
        assert same_corr(got[1], c), (k, got)
    pk = peaks_t[(a, b)]
    assert int(pk["peak_lag"]) == 1
    assert abs(pk["peak_corr"] - 1.0) <= 1e-9


def test_known_planted_lag_found_stable(tmp_path):
    """C4, C5: a follower that copies the leader 2 steps later (plus noise) peaks at lag 2 over the span, in both
    months and both halves: n_months 2, months_at_peak 2, stability 1."""
    rng = np.random.default_rng(7)
    s1 = [utc(2025, 10, 14, 6) + 60 * i for i in range(400)]
    s2 = [utc(2025, 11, 14, 6) + 60 * i for i in range(400)]
    l1, f1 = lagged_pair(rng, 400, 2)
    l2, f2 = lagged_pair(rng, 400, 2)
    tab = build(two_coin(s1 + s2, l1 + l2, f1 + f2))
    inp = write(tab, tmp_path / "in.parquet")
    lags = [-2, -1, 0, 1, 2, 3, 4]
    code, err = run(inp, tmp_path / "out", P, lags, guard=fake_guard(tmp_path / "g"))
    assert code == 0, err
    _, peaks_t = assert_matches(tmp_path / "out", tab, P, lags, 60, "diff")
    pk = peaks_t[P[0]]
    assert int(pk["peak_lag"]) == 2
    assert pk["peak_corr"] > 0.9
    assert int(pk["n_months"]) == 2 and int(pk["months_at_peak"]) == 2
    assert abs(pk["stability"] - 1.0) <= 1e-12
    assert int(pk["first_half_peak_lag"]) == 2 and int(pk["second_half_peak_lag"]) == 2


def test_known_every_period_present(tmp_path):
    """C1: one row per pair, lag and period: every month of the data and both halves, for every pair and lag."""
    rng = np.random.default_rng(11)
    secs = ([utc(2025, 10, 14, 6) + 60 * i for i in range(100)] + [utc(2025, 11, 14, 6) + 60 * i for i in range(100)]
            + [utc(2025, 12, 14, 6) + 60 * i for i in range(100)])
    spec = {"BTC": (secs, {LCOL: walk(rng, 300), FCOL: walk(rng, 300)}), "SOL": (secs, {FCOL: walk(rng, 300)})}
    tab = build(spec)
    inp = write(tab, tmp_path / "in.parquet")
    pairs = [("BTC:" + LCOL, "SOL:" + FCOL), ("BTC:" + LCOL, "BTC:" + FCOL)]
    lags = [0, 1, 5]
    code, err = run(inp, tmp_path / "out", pairs, lags, guard=fake_guard(tmp_path / "g"))
    assert code == 0, err
    lags_t, peaks_t = outputs(tmp_path / "out")
    want = {(a, b, k, pk, per) for a, b in pairs for k in lags
            for pk, per in [("month", "2025-10"), ("month", "2025-11"), ("month", "2025-12"),
                            ("half", "first"), ("half", "second")]}
    assert set(lags_t) == want
    assert set(peaks_t) == set(pairs)


def test_known_pct_and_diff_moves(tmp_path):
    """C3: --move pct works the relative change, --move diff the difference; on levels far apart the two corrs differ
    and each equals its own recount."""
    rng = np.random.default_rng(3)
    secs = [T0 + 60 * i for i in range(300)]
    lead = list(np.exp(np.cumsum(rng.normal(0, 0.05, 300))) * 100.0)
    foll = list(np.exp(np.cumsum(rng.normal(0, 0.05, 300))) * 20.0)
    tab = build(two_coin(secs, lead, foll))
    inp = write(tab, tmp_path / "in.parquet")
    g = fake_guard(tmp_path / "g")
    got = {}
    for kind in ("pct", "diff"):
        code, err = run(inp, tmp_path / kind, P, [0, 1], move=kind, guard=g)
        assert code == 0, err
        lags_t, _ = assert_matches(tmp_path / kind, tab, P, [0, 1], 60, kind)
        got[kind] = lags_t[(P[0][0], P[0][1], 0, "month", "2025-10")][1]
    assert abs(got["pct"] - got["diff"]) > 1e-6


def test_known_step_two_minutes(tmp_path):
    """C3: --step 120 works moves over two minutes and lags in steps of 120 s; the recount agrees."""
    rng = np.random.default_rng(5)
    secs = [T0 + 60 * i for i in range(240)]
    tab = build(two_coin(secs, walk(rng, 240), walk(rng, 240)))
    inp = write(tab, tmp_path / "in.parquet")
    code, err = run(inp, tmp_path / "out", P, [0, 1, 2], step=120, guard=fake_guard(tmp_path / "g"))
    assert code == 0, err
    assert_matches(tmp_path / "out", tab, P, [0, 1, 2], 120, "diff")


def test_known_receipt_counts_pass(tmp_path):
    """C8: n_cases = the pairs, n_pass = the pairs given a peak lag, n_fail the rest, result PASS when every coin-day
    was allowed and both files written. The second pair's follower coin has one row, so no move and no peak."""
    rng = np.random.default_rng(13)
    secs = [T0 + 60 * i for i in range(200)]
    spec = two_coin(secs, walk(rng, 200), walk(rng, 200))
    spec["ETH"] = ([T0], {FCOL: [10.0]})
    inp = write(build(spec), tmp_path / "in.parquet")
    pairs = [P[0], ("BTC:" + LCOL, "ETH:" + FCOL)]
    code, err = run(inp, tmp_path / "out", pairs, [0, 1], guard=fake_guard(tmp_path / "g"))
    assert code == 0, err
    _, peaks_t = outputs(tmp_path / "out")
    assert peaks_t[pairs[1]]["peak_lag"] is None
    assert peaks_t[pairs[1]]["stability"] is None
    r = receipt(tmp_path / "out")
    assert r["result"] == "PASS"
    assert int(r["n_cases"]) == 2 and int(r["n_pass"]) == 1 and int(r["n_fail"]) == 1
    assert r["check"] == "lead_lag"


def test_known_rerun_same_rows_input_untouched(tmp_path):
    """C9: the same input gives the same rows; the input is never changed; OUT_DIR holds no copy of the data."""
    rng = np.random.default_rng(17)
    secs = [T0 + 60 * i for i in range(300)]
    inp = write(build(two_coin(secs, walk(rng, 300), walk(rng, 300))), tmp_path / "in.parquet")
    before = hashlib.sha256(inp.read_bytes()).hexdigest()
    g = fake_guard(tmp_path / "g")
    for d in ("o1", "o2"):
        code, err = run(inp, tmp_path / d, P, [0, 1, 2], guard=g)
        assert code == 0, err
    assert hashlib.sha256(inp.read_bytes()).hexdigest() == before
    for name in ("lags.parquet", "peaks.parquet"):
        assert read(tmp_path / "o1" / name).equals(read(tmp_path / "o2" / name)), name
    for d in ("o1", "o2"):
        pqs = {p.name for p in (tmp_path / d).rglob("*.parquet") if "receipt" not in p.name}
        assert pqs == {"lags.parquet", "peaks.parquet"}, pqs


# ---------------------------------------------------------------- planted inputs

def test_planted_gap_never_joined(tmp_path):
    """C3: rows t0..t5 with t3 missing for both coins: moves exist at t1, t2, t5 only (t4 has no row one step
    before), so n at lag 0 is 3, never 4."""
    secs = [T0 + 60 * i for i in range(6) if i != 3]
    lead = [v for i, v in enumerate(HL) if i != 3]
    foll = [v for i, v in enumerate(HF) if i != 3]
    tab = build(two_coin(secs, lead, foll))
    inp = write(tab, tmp_path / "in.parquet")
    code, err = run(inp, tmp_path / "out", P, [0, 1], guard=fake_guard(tmp_path / "g"))
    assert code == 0, err
    lags_t, _ = assert_matches(tmp_path / "out", tab, P, [0, 1], 60, "diff")
    assert lags_t[(P[0][0], P[0][1], 0, "month", "2025-10")][0] == 3


def test_planted_empty_reading_gives_no_move(tmp_path):
    """C3: an empty reading gives no move at its row nor at the next one; the recount agrees."""
    rng = np.random.default_rng(19)
    secs = [T0 + 60 * i for i in range(100)]
    lead = walk(rng, 100)
    lead[40] = None
    tab = build(two_coin(secs, lead, walk(rng, 100)))
    inp = write(tab, tmp_path / "in.parquet")
    code, err = run(inp, tmp_path / "out", P, [0, 1], guard=fake_guard(tmp_path / "g"))
    assert code == 0, err
    lags_t, _ = assert_matches(tmp_path / "out", tab, P, [0, 1], 60, "diff")
    assert lags_t[(P[0][0], P[0][1], 0, "month", "2025-10")][0] == 97


def test_planted_disallowed_day_stops(tmp_path):
    """C7: a coin-day the guard refuses stops the run: non-zero, no lags or peaks file, receipt FAIL."""
    rng = np.random.default_rng(23)
    secs = [T0 + 60 * i for i in range(100)]
    inp = write(build(two_coin(secs, walk(rng, 100), walk(rng, 100))), tmp_path / "in.parquet")
    g = fake_guard(tmp_path / "g", refuse=["SOL:2025-10-14"])
    code, err = run(inp, tmp_path / "out", P, [0, 1], guard=g)
    refused(tmp_path / "out", code, err)


def test_planted_every_coin_day_asked(tmp_path):
    """C7: every coin-day of the input is given to the guard, for every coin, over three days."""
    rng = np.random.default_rng(29)
    secs = [utc(2025, 10, 14, 6) + 60 * i for i in range(50)] + [utc(2025, 10, 16, 6) + 60 * i for i in range(50)]
    spec = two_coin(secs, walk(rng, 100), walk(rng, 100))
    spec["ETH"] = ([utc(2025, 10, 20, 6)], {FCOL: [1.0]})
    inp = write(build(spec), tmp_path / "in.parquet")
    g = fake_guard(tmp_path / "g")
    code, err = run(inp, tmp_path / "out", P, [0, 1], guard=g)
    assert code == 0, err
    want = {(c, d) for c in ("BTC", "SOL") for d in ("2025-10-14", "2025-10-16")} | {("ETH", "2025-10-20")}
    assert asked(g) == want


def test_planted_midnight_belongs_to_day_before(tmp_path):
    """C7: the guard's day edges: rows ending 23:57-00:00 belong to one coin-day, the day before midnight; the day
    after is never asked."""
    end = utc(2025, 10, 15)
    secs = [end - 180, end - 120, end - 60, end]
    inp = write(build(two_coin(secs, [1.0, 2.0, 4.0, 3.0], [5.0, 3.0, 4.0, 6.0])), tmp_path / "in.parquet")
    g = fake_guard(tmp_path / "g", refuse=["BTC:2025-10-15", "SOL:2025-10-15"])
    code, err = run(inp, tmp_path / "out", P, [0], guard=g)
    assert code == 0, err
    assert asked(g) == {("BTC", "2025-10-14"), ("SOL", "2025-10-14")}


@pytest.mark.parametrize("bad", ["missing column", "text column", "coin not in input"])
def test_planted_bad_series_refused(tmp_path, bad):
    """C7: a missing or non-numeric column, or a series coin not in the input, stops the run."""
    rng = np.random.default_rng(31)
    secs = [T0 + 60 * i for i in range(50)]
    inp = write(build(two_coin(secs, walk(rng, 50), walk(rng, 50))), tmp_path / "in.parquet")
    pair = {"missing column": ("BTC:no_such_reading", "SOL:" + FCOL),
            "text column": ("BTC:coin", "SOL:" + FCOL),
            "coin not in input": ("BTC:" + LCOL, "DOGE:" + FCOL)}[bad]
    code, err = run(inp, tmp_path / "out", [pair], [0, 1], guard=fake_guard(tmp_path / "g"))
    refused(tmp_path / "out", code, err)


@pytest.mark.parametrize("missing", ["--lags", "--step", "--move"])
def test_planted_missing_argument_refused(tmp_path, missing):
    """C7: no lags, step or move (no default) stops the run with no lags or peaks file and a FAIL receipt."""
    rng = np.random.default_rng(37)
    secs = [T0 + 60 * i for i in range(50)]
    inp = write(build(two_coin(secs, walk(rng, 50), walk(rng, 50))), tmp_path / "in.parquet")
    code, err = run(inp, tmp_path / "out", P, [0, 1], guard=fake_guard(tmp_path / "g"), drop=(missing,))
    refused(tmp_path / "out", code, err)


def test_planted_existing_output_never_overwritten(tmp_path):
    """F7 (ARCHITECTURE.md): an existing lags.parquet is never overwritten; the run exits non-zero."""
    rng = np.random.default_rng(41)
    secs = [T0 + 60 * i for i in range(50)]
    inp = write(build(two_coin(secs, walk(rng, 50), walk(rng, 50))), tmp_path / "in.parquet")
    out = tmp_path / "out"
    out.mkdir()
    (out / "lags.parquet").write_bytes(b"keep me")
    code, err = run(inp, out, P, [0, 1], guard=fake_guard(tmp_path / "g"))
    assert code != 0, err
    assert (out / "lags.parquet").read_bytes() == b"keep me"


# ---------------------------------------------------------------- the cut-off

@pytest.mark.parametrize("start", [CUTOFF, CUTOFF + 60, CUTOFF + 40 * DAY])
def test_cutoff_time_on_or_after_refused(tmp_path, start):
    """C7: any time on or after 2026-06-01 00:00 UTC stops the run, even when the guard allows the day."""
    rng = np.random.default_rng(43)
    secs = [utc(2026, 3, 9, 6) + 60 * i for i in range(30)] + [start + 60 * i for i in range(30)]
    inp = write(build(two_coin(secs, walk(rng, 60), walk(rng, 60))), tmp_path / "in.parquet")
    code, err = run(inp, tmp_path / "out", P, [0, 1], guard=fake_guard(tmp_path / "g"))
    refused(tmp_path / "out", code, err)


def test_cutoff_later_rows_never_change_an_earlier_month(tmp_path):
    """C6: adding a later month (a day after the last row, so t plus lag times step never reaches it) leaves every
    October row of lags.parquet the same."""
    rng = np.random.default_rng(47)
    s1 = [utc(2025, 10, 14, 6) + 60 * i for i in range(300)]
    s2 = [utc(2025, 11, 14, 6) + 60 * i for i in range(300)]
    l1, f1 = lagged_pair(rng, 300, 1, noise=0.5)
    l2, f2 = lagged_pair(rng, 300, 1, noise=0.5)
    g = fake_guard(tmp_path / "g")
    lags = [-1, 0, 1, 2, 3]
    a = write(build(two_coin(s1, l1, f1)), tmp_path / "a.parquet")
    b = write(build(two_coin(s1 + s2, l1 + l2, f1 + f2)), tmp_path / "b.parquet")
    for inp, d in ((a, "oa"), (b, "ob")):
        code, err = run(inp, tmp_path / d, P, lags, guard=g)
        assert code == 0, err
    la, _ = outputs(tmp_path / "oa")
    lb, _ = outputs(tmp_path / "ob")
    octa = {k: v for k, v in la.items() if k[3] == "month" and k[4] == "2025-10"}
    octb = {k: v for k, v in lb.items() if k[3] == "month" and k[4] == "2025-10"}
    assert octa and set(octa) == set(octb)
    for k in octa:
        assert octa[k][0] == octb[k][0] and same_corr(octa[k][1], octb[k][1]), k


# ---------------------------------------------------------------- random inputs

@settings(max_examples=12, deadline=None, suppress_health_check=[HealthCheck.too_slow])
@given(k=st.integers(min_value=0, max_value=4), seed=st.integers(min_value=0, max_value=10_000),
       n=st.integers(min_value=120, max_value=400))
def test_property_copy_k_steps_later_peaks_at_k(k, seed, n):
    """C4: a follower that copies the leader's moves k steps later gives peak_lag k, with corr near 1."""
    rng = np.random.default_rng(seed)
    secs = [T0 + 60 * i for i in range(n)]
    lead, foll = lagged_pair(rng, n, k, noise=0.0)
    with tempfile.TemporaryDirectory() as td:
        d = Path(td)
        inp = write(build(two_coin(secs, lead, foll)), d / "in.parquet")
        code, err = run(inp, d / "out", P, [-2, -1, 0, 1, 2, 3, 4, 5], guard=fake_guard(d / "g"))
        assert code == 0, err
        _, peaks_t = outputs(d / "out")
    assert int(peaks_t[P[0]]["peak_lag"]) == k
    assert peaks_t[P[0]]["peak_corr"] > 0.99


@settings(max_examples=10, deadline=None, suppress_health_check=[HealthCheck.too_slow])
@given(k=st.integers(min_value=1, max_value=3), seed=st.integers(min_value=0, max_value=10_000))
def test_property_swapped_pair_gives_negative_lag(k, seed):
    """C4: a positive lag means the leader moves first: swapping leader and follower turns peak_lag k into -k with
    the same peak corr."""
    rng = np.random.default_rng(seed)
    n = 300
    secs = [T0 + 60 * i for i in range(n)]
    lead, foll = lagged_pair(rng, n, k, noise=0.2)
    lags = [-3, -2, -1, 0, 1, 2, 3]
    with tempfile.TemporaryDirectory() as td:
        d = Path(td)
        inp = write(build({"BTC": (secs, {LCOL: lead, FCOL: foll})}), d / "in.parquet")
        g = fake_guard(d / "g")
        fwd = ("BTC:" + LCOL, "BTC:" + FCOL)
        back = ("BTC:" + FCOL, "BTC:" + LCOL)
        code, err = run(inp, d / "out", [fwd, back], lags, guard=g)
        assert code == 0, err
        _, peaks_t = outputs(d / "out")
    assert int(peaks_t[fwd]["peak_lag"]) == k
    assert int(peaks_t[back]["peak_lag"]) == -k
    assert abs(peaks_t[fwd]["peak_corr"] - peaks_t[back]["peak_corr"]) <= 1e-9


@settings(max_examples=10, deadline=None, suppress_health_check=[HealthCheck.too_slow])
@given(seed=st.integers(min_value=0, max_value=10_000), gaps=st.integers(min_value=0, max_value=20),
       kind=st.sampled_from(["pct", "diff"]))
def test_property_stability_is_a_share(seed, gaps, kind):
    """C5: 0 <= months_at_peak <= n_months, stability = months_at_peak / n_months in [0, 1], on random data with
    gaps over three months; and every row equals the recount."""
    rng = np.random.default_rng(seed)
    secs = ([utc(2025, 10, 14, 6) + 60 * i for i in range(150)] + [utc(2025, 11, 14, 6) + 60 * i for i in range(150)]
            + [utc(2026, 1, 14, 6) + 60 * i for i in range(150)])
    drop = set(rng.choice(len(secs), size=gaps, replace=False).tolist()) if gaps else set()
    keep = [i for i in range(len(secs)) if i not in drop]
    lead, foll = lagged_pair(rng, len(secs), 1, noise=1.0)
    tab = build(two_coin([secs[i] for i in keep], [lead[i] for i in keep], [foll[i] for i in keep]))
    lags = [0, 1, 2]
    with tempfile.TemporaryDirectory() as td:
        d = Path(td)
        inp = write(tab, d / "in.parquet")
        code, err = run(inp, d / "out", P, lags, move=kind, guard=fake_guard(d / "g"))
        assert code == 0, err
        _, peaks_t = assert_matches(d / "out", tab, P, lags, 60, kind)
    pk = peaks_t[P[0]]
    assert 0 <= int(pk["months_at_peak"]) <= int(pk["n_months"]) <= 3
    if pk["stability"] is not None:
        assert 0.0 <= pk["stability"] <= 1.0
        assert abs(pk["stability"] - int(pk["months_at_peak"]) / int(pk["n_months"])) <= 1e-12


# ---------------------------------------------------------------- recount by separate code

@pytest.mark.parametrize("seed", [101, 202, 303])
def test_recount_random_tables_two_pairs(tmp_path, seed):
    """C2, C5: every lags row (n and corr) and every peaks row equals the numpy recount, over four months, both
    halves, two pairs, negative and positive lags."""
    rng = np.random.default_rng(seed)
    secs = []
    for m in (10, 11, 12):
        secs += [utc(2025, m, 10, 3) + 60 * i for i in range(120)]
    secs += [utc(2026, 2, 10, 3) + 60 * i for i in range(120)]
    n = len(secs)
    lead, foll = lagged_pair(rng, n, 2, noise=0.8)
    spec = {"BTC": (secs, {LCOL: lead, FCOL: walk(rng, n)}), "SOL": (secs, {FCOL: foll})}
    tab = build(spec)
    inp = write(tab, tmp_path / "in.parquet")
    pairs = [("BTC:" + LCOL, "SOL:" + FCOL), ("SOL:" + FCOL, "BTC:" + FCOL)]
    lags = [-3, -1, 0, 1, 2, 4]
    code, err = run(inp, tmp_path / "out", pairs, lags, guard=fake_guard(tmp_path / "g"))
    assert code == 0, err
    assert_matches(tmp_path / "out", tab, pairs, lags, 60, "diff")


# ---------------------------------------------------------------- chance

def test_chance_shuffled_follower_sits_at_chance(tmp_path):
    """chance_line: the follower moves permuted in time: corr at every lag sits within the spread of independent
    series of that n (|corr| below 4 / sqrt(n)), and the peak lag moves from month to month (stability at most 0.5
    over six months and seven lags, where chance is 1/7)."""
    rng = np.random.default_rng(53)
    secs, lead, foll = [], [], []
    for y, m in ((2025, 10), (2025, 11), (2025, 12), (2026, 1), (2026, 2), (2026, 3)):
        s = [utc(y, m, 10, 3) + 60 * i for i in range(600)]
        lv, fv = lagged_pair(rng, 600, 1, noise=0.1)
        fm = rng.permutation(np.diff(fv))
        secs += s
        lead += lv
        foll += follower_from_moves(fm)
    tab = build(two_coin(secs, lead, foll))
    inp = write(tab, tmp_path / "in.parquet")
    lags = [-3, -2, -1, 0, 1, 2, 3]
    code, err = run(inp, tmp_path / "out", P, lags, guard=fake_guard(tmp_path / "g"))
    assert code == 0, err
    lags_t, peaks_t = outputs(tmp_path / "out")
    for key, (n, c) in lags_t.items():
        assert n >= 2 and abs(c) < 4.0 / math.sqrt(n), (key, n, c)
    assert peaks_t[P[0]]["stability"] <= 0.5


# ---------------------------------------------------------------- speed

def test_speed_116_coin_days(tmp_path):
    """Speed on the real workload: two coins over 116 days of one-minute rows, eleven lags, within a minute."""
    rng = np.random.default_rng(59)
    start = utc(2025, 10, 1)
    secs = [start + 60 * (i + 1) for i in range(116 * 1440)]
    n = len(secs)
    lead, foll = lagged_pair(rng, n, 1, noise=0.5)
    inp = write(build(two_coin(secs, lead, foll)), tmp_path / "in.parquet")
    g = fake_guard(tmp_path / "g")
    t = time.perf_counter()
    code, err = run(inp, tmp_path / "out", P, list(range(-5, 6)), guard=g)
    took = time.perf_counter() - t
    assert code == 0, err
    assert took < SPEED_LIMIT_S, took
    _, peaks_t = outputs(tmp_path / "out")
    assert int(peaks_t[P[0]]["peak_lag"]) == 1


# ---------------------------------------------------------------- real data (the real_sample stores)

def test_real_one_day_real_guard(tmp_path):
    """REAL GATE: the real SOL cut as the lab stores it, through the real guard_v9g: a series against itself peaks
    at lag 0 with corr 1, and every row equals the recount."""
    tab = read(SOL)
    pairs = [("SOL:move_1m_pct", "SOL:move_1m_pct")]
    code, err = run(SOL, tmp_path / "out", pairs, [0, 1, 2], guard=GUARD)
    assert code == 0, err
    _, peaks_t = assert_matches(tmp_path / "out", tab, pairs, [0, 1, 2], 60, "diff")
    assert int(peaks_t[pairs[0]]["peak_lag"]) == 0
    assert abs(peaks_t[pairs[0]]["peak_corr"] - 1.0) <= 1e-9
    assert receipt(tmp_path / "out")["result"] == "PASS"


def test_real_two_cuts_two_months_real_guard(tmp_path):
    """REAL GATE: the real SOL (Oct 2025) and BTC (Nov 2025) cuts stacked, through the real guard: two months, both
    halves, two pairs, every row equal to the recount, receipt PASS with n_cases 2."""
    tab = real_pair_table([SOL, BTC])
    inp = write(tab, tmp_path / "in.parquet")
    pairs = [("SOL:move_1m_pct", "SOL:" + LCOL), ("BTC:move_1m_pct", "BTC:" + LCOL)]
    lags = [-1, 0, 1]
    code, err = run(inp, tmp_path / "out", pairs, lags, guard=GUARD)
    assert code == 0, err
    assert_matches(tmp_path / "out", tab, pairs, lags, 60, "diff")
    r = receipt(tmp_path / "out")
    assert r["result"] == "PASS" and int(r["n_cases"]) == 2


def test_real_day_edge_of_the_cut(tmp_path):
    """REAL GATE, the guard's day edge: the real SOL cut ends at 00:00 of 15 Oct; with the day edges (d0, d0+86400]
    the guard is asked exactly the coin-days of the rule, SOL 2025-10-14 alone, never 15 Oct."""
    secs = read(SOL).column("minute_t").to_pylist()
    assert max(secs) % DAY == 0  # the cut holds a minute ending at midnight
    g = fake_guard(tmp_path / "g", refuse=["SOL:2025-10-15"])
    code, err = run(SOL, tmp_path / "out", [("SOL:move_1m_pct", "SOL:" + LCOL)], [0, 1], guard=g)
    assert code == 0, err
    assert asked(g) == {("SOL", edge_day(s)) for s in secs} == {("SOL", "2025-10-14")}


def test_real_guard_refuses_a_day_outside_the_allowed(tmp_path):
    """REAL GATE: the real SOL cut moved to June 2025 (outside Oct 2025 - Mar 2026) is refused by the real guard:
    non-zero, no lags or peaks file, receipt FAIL."""
    t = read(SOL)
    shift = utc(2025, 6, 14) - utc(2025, 10, 14)
    secs = [s + shift for s in t.column("minute_t").to_pylist()]
    ft = t.schema.field("t")
    t = t.set_column(t.schema.get_field_index("t"), ft,
                     pc.cast(pa.array([s * 1_000_000_000 for s in secs], pa.int64()), ft.type))
    fm = t.schema.field("minute_t")
    t = t.set_column(t.schema.get_field_index("minute_t"), fm, pa.array(secs, fm.type))
    inp = write(t, tmp_path / "in.parquet")
    code, err = run(inp, tmp_path / "out", [("SOL:move_1m_pct", "SOL:" + LCOL)], [0, 1], guard=GUARD)
    refused(tmp_path / "out", code, err)
