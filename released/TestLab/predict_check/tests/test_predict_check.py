"""T2 tests for predict_check, written before the code (tester5, 7 Dec 2026).

Claims: testlab/tools/predict_check/answers.toml (claims, command, input, output_row, receipt_fields).
Real types (REAL GATE, keeper message 7 Dec 22:40Z): the time column is minute_t, int64 unix seconds of
the minute END; the lab day is minute ends in (d0, d0+86400], so a minute ending 00:00 belongs to the day
before. The guard is guard_v9g, given by --guard; a planted guard for tests copies its names and
signatures: ALLOWED_CD of (coin, 'YYYY-MM-DD'), COINS, NotAllowedDay, open_table, open_numbers, prices.
The forward return at horizon h of the reading at minute t is the sum of the moves of minutes
t+60 .. t+60h of that coin (claims: starting at the minute after the reading).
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
from hypothesis import given, settings
from hypothesis import strategies as st
from scipy.stats import spearmanr

HOME = Path(__file__).resolve().parent.parent
LAB = next(p for p in HOME.parents if (p / "testlab" / "keeper" / "keeper.py").exists())
PY = LAB / "testlab" / ".venv_analysis" / "bin" / "python"
SRC = HOME / "src" / "predict_check.py"
REAL_GUARD = Path("${HOME_DIR}/volat_release/TestLab/day_guard/current/src"
                  "/guard_v9g.py")
D0 = 1760400000  # 2025-10-14 00:00 UTC
DAY = "2025-10-14"
COINS = ["AAA", "BBB", "CCC", "DDD", "HYPE"]
JUNE_1_2026 = 1780272000

PLANTED_GUARD = '''"""planted guard_v9g for tests: the same names and signatures, the allowed list given."""
ALLOWED_CD = frozenset(tuple(x) for x in {allowed})
ALLOWED = sorted({{d for _, d in ALLOWED_CD}})
COINS = frozenset(c for c, _ in ALLOWED_CD)


class NotAllowedDay(Exception):
    pass


def _day(day):
    s = str(day).replace("-", "")[:8]
    return f"{{s[:4]}}-{{s[4:6]}}-{{s[6:8]}}"


def _check(coin, day):
    if (str(coin), _day(day)) not in ALLOWED_CD:
        raise NotAllowedDay("REFUSED: a coin-day that is not allowed (planted guard)")


def open_table(coin, day, layer="SIZESPEED", columns=None, filters=None):
    _check(coin, day)
    import pyarrow as pa
    return pa.table({{"minute_t": pa.array([], pa.int64())}})


def open_numbers(store, coin, day, columns=None):
    _check(coin, day)
    import pyarrow as pa
    return pa.table({{"minute_t": pa.array([], pa.int64())}})


def prices(coin, t_from, t_to):
    import datetime
    for t in range(int(t_from) + 1, int(t_to) + 1, 3600):
        _check(coin, datetime.datetime.utcfromtimestamp(t - 1).strftime("%Y-%m-%d"))
    return []
'''


# ------------------------------------------------------------------ helpers
def planted_guard(folder, allowed):
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / "guard_v9g.py"
    path.write_text(PLANTED_GUARD.format(allowed=repr(sorted(allowed))))
    return path


def all_allowed(days=(DAY,), coins=COINS):
    return {(c, d) for c in coins for d in days}


def make_table(path, coins, minutes, move, reading, extra=None):
    """One row per coin and minute; minute_t int64 unix s (minute end), as the real store keeps it."""
    rows = {"coin": [], "minute_t": [], "move": [], "reading": []}
    for c in coins:
        for k in range(1, minutes + 1):
            t = D0 + 60 * k
            rows["coin"].append(c)
            rows["minute_t"].append(t)
            rows["move"].append(float(move(c, k)))
            rows["reading"].append(float(reading(c, k)))
    cols = {"coin": pa.array(rows["coin"], pa.string()), "minute_t": pa.array(rows["minute_t"], pa.int64()),
            "move": pa.array(rows["move"], pa.float64()), "reading": pa.array(rows["reading"], pa.float64())}
    for name, fn in (extra or {}).items():
        cols[name] = pa.array([float(fn(c, (t - D0) // 60)) for c, t in zip(rows["coin"], rows["minute_t"])],
                              pa.float64())
    pq.write_table(pa.table(cols), path)
    return path


def run(root, table, horizons="1", grid=1, quantiles=5, cost=None, guard=None, reading="reading",
        move="move", extra=None, out=None):
    out = out or root / "out"
    args = [str(PY), "-B", str(SRC), "--input", str(table), "--reading", reading, "--move", move,
            "--horizons", horizons, "--grid", str(grid), "--coin", "coin", "--time", "minute_t",
            "--guard", str(guard or planted_guard(root / "g", all_allowed())), "--out", str(out),
            "--quantiles", str(quantiles)]
    if cost:
        args += ["--cost", cost]
    args += extra or []
    return subprocess.run(args, capture_output=True, text=True, timeout=900)


def ok(r):
    assert r.returncode == 0, (r.returncode, r.stdout[-2000:], r.stderr[-4000:])


def read(path):
    return pq.ParquetFile(path).read().to_pylist()


def by_q(out):
    return read(out / "by_quantile.parquet")


def by_coin(out):
    return read(out / "by_coin.parquet")


def ic_at(out, h):
    vals = {r["ic_mean"] for r in by_q(out) if r["horizon"] == h}
    assert len(vals) == 1, vals
    return vals.pop()


def receipts(out):
    return sorted(out.rglob("receipt*.parquet"))


def refused_cleanly(r, out):
    assert r.returncode != 0, (r.returncode, r.stderr[-2000:])
    assert not (out / "by_quantile.parquet").exists()
    assert not (out / "by_coin.parquet").exists()
    found = receipts(out)
    assert len(found) == 1, found
    rc = read(found[0])[0]
    assert rc["result"] == "FAIL" and rc["check"] == "predict_check", rc


def fwd_returns(table_path, h):
    """Separate code: {(coin, t): sum of moves t+60..t+60h}, only when every one of those minutes is there."""
    t = pq.ParquetFile(table_path).read().to_pylist()
    move = {(r["coin"], r["minute_t"]): r["move"] for r in t}
    out = {}
    for r in t:
        keys = [(r["coin"], r["minute_t"] + 60 * j) for j in range(1, h + 1)]
        if all(k in move for k in keys):
            out[(r["coin"], r["minute_t"])] = sum(move[k] for k in keys)
    return out


def recount_ic(table_path, h, grid):
    t = pq.ParquetFile(table_path).read().to_pylist()
    fwd = fwd_returns(table_path, h)
    dates = {}
    for r in t:
        key = (r["coin"], r["minute_t"])
        if (r["minute_t"] // 60) % 60 % grid == 0 and key in fwd:
            dates.setdefault(r["minute_t"], []).append((r["reading"], fwd[key]))
    ics = [spearmanr([a for a, _ in v], [b for _, b in v])[0] for _, v in sorted(dates.items()) if len(v) > 1]
    return ics


def recount_by_coin(table_path, h, grid):
    t = pq.ParquetFile(table_path).read().to_pylist()
    fwd = fwd_returns(table_path, h)
    per = {}
    for r in t:
        key = (r["coin"], r["minute_t"])
        if (r["minute_t"] // 60) % 60 % grid == 0 and key in fwd:
            per.setdefault(r["coin"], []).append((r["reading"], fwd[key]))
    return {c: (spearmanr([a for a, _ in v], [b for _, b in v])[0], len(v)) for c, v in per.items()}


def random_moves(seed):
    rnd = random.Random(seed)
    cache = {}

    def move(c, k):
        if (c, k) not in cache:
            cache[(c, k)] = rnd.gauss(0, 0.001)
        return cache[(c, k)]
    return move


def noise_reading(seed):
    rnd = random.Random(seed + 7)
    cache = {}

    def reading(c, k):
        if (c, k) not in cache:
            cache[(c, k)] = rnd.gauss(0, 1)
        return cache[(c, k)]
    return reading


# ------------------------------------------------------------------ known answers
def perfect_case(root, h, sign):
    move = random_moves(11)
    path = root / "in.parquet"
    make_table(path, COINS, 120, move, lambda c, k: 0.0)
    fwd = fwd_returns(path, h)
    make_table(path, COINS, 120, move, lambda c, k: sign * fwd.get((c, D0 + 60 * k), 0.0))
    return path


def test_known_reading_equal_to_forward_return_gives_ic_1(tmp_path):
    path = perfect_case(tmp_path, 3, 1)
    ok(run(tmp_path, path, horizons="3"))
    out = tmp_path / "out"
    assert math.isclose(ic_at(out, 3), 1.0, abs_tol=1e-9)
    rows = sorted((r for r in by_q(out) if r["horizon"] == 3), key=lambda r: r["quantile"])
    assert [r["quantile"] for r in rows] == [1, 2, 3, 4, 5]
    assert rows[-1]["mean_return"] > rows[0]["mean_return"]
    assert math.isclose(rows[0]["spread"], rows[-1]["mean_return"] - rows[0]["mean_return"], rel_tol=1e-6,
                        abs_tol=1e-12)
    for r in by_coin(out):
        assert math.isclose(r["rho"], 1.0, abs_tol=1e-9), r


def test_known_negated_reading_gives_ic_minus_1(tmp_path):
    path = perfect_case(tmp_path, 3, -1)
    ok(run(tmp_path, path, horizons="3"))
    out = tmp_path / "out"
    assert math.isclose(ic_at(out, 3), -1.0, abs_tol=1e-9)
    rows = sorted((r for r in by_q(out) if r["horizon"] == 3), key=lambda r: r["quantile"])
    assert rows[-1]["mean_return"] < rows[0]["mean_return"]
    for r in by_coin(out):
        assert math.isclose(r["rho"], -1.0, abs_tol=1e-9), r


def test_known_move_of_the_reading_minute_is_not_in_the_forward_return(tmp_path):
    """A reading equal to its own minute move ranks only that move, never the forward return."""
    move = random_moves(5)
    path = make_table(tmp_path / "in.parquet", COINS, 120, move, lambda c, k: move(c, k))
    ok(run(tmp_path, path, horizons="1"))
    assert ic_at(tmp_path / "out", 1) < 0.9


def test_known_rows_per_horizon_and_quantile_and_coin(tmp_path):
    path = make_table(tmp_path / "in.parquet", COINS, 200, random_moves(3), noise_reading(3))
    ok(run(tmp_path, path, horizons="1,5,15", quantiles=5))
    out = tmp_path / "out"
    keys = sorted((r["horizon"], r["quantile"]) for r in by_q(out))
    assert keys == [(h, q) for h in (1, 5, 15) for q in range(1, 6)]
    assert sorted((r["coin"], r["horizon"]) for r in by_coin(out)) == [(c, h) for c in COINS for h in (1, 5, 15)]
    for r in by_q(out):
        assert -1 <= r["ic_mean"] <= 1 and r["n_dates"] > 0, r


def cost_case(root, moves, extra=None):
    order = sorted(COINS, key=lambda c: moves[c][1])
    rank = {c: i + 1 for i, c in enumerate(order)}
    return make_table(root / "in.parquet", COINS, 90, lambda c, k: moves[c][0], lambda c, k: rank[c], extra)


def test_known_fixed_cost_0017_and_hype_0013(tmp_path):
    gross = {"AAA": 0.0012, "BBB": 0.0030, "CCC": -0.0020, "DDD": 0.0050, "HYPE": 0.0010}
    net = {c: (g, g - (0.0013 if c == "HYPE" else 0.0017)) for c, g in gross.items()}
    path = cost_case(tmp_path, net)
    # decisions: D4, ruling predict_check_1: --round-trip-coin HYPE=0.0013 replaces the HYPE constant
    ok(run(tmp_path, path, horizons="1", cost="fixed", out=tmp_path / "o1",
           extra=["--round-trip-coin", "HYPE=0.0013"]))
    ok(run(tmp_path, path, horizons="1", cost="none", out=tmp_path / "o2"))
    assert math.isclose(ic_at(tmp_path / "o1", 1), 1.0, abs_tol=1e-9)
    assert ic_at(tmp_path / "o2", 1) < 0.99


def test_known_table_cost_buy_plus_sell_over_10000(tmp_path):
    gross = {"AAA": 0.0010, "BBB": 0.0030, "CCC": -0.0020, "DDD": 0.0050, "HYPE": 0.0012}
    side = {"AAA": 0.0, "BBB": 0.0, "CCC": 0.0, "DDD": 0.0, "HYPE": 2.5}  # dollars per side per 10k
    net = {c: (g, g - 2 * side[c] / 10000) for c, g in gross.items()}
    extra = {"cbuy": lambda c, k: side[c], "csell": lambda c, k: side[c]}
    path = cost_case(tmp_path, net, extra)
    ok(run(tmp_path, path, horizons="1", cost="table", out=tmp_path / "o1",
           extra=["--cost-buy", "cbuy", "--cost-sell", "csell"]))
    ok(run(tmp_path, path, horizons="1", cost="none", out=tmp_path / "o2"))
    assert math.isclose(ic_at(tmp_path / "o1", 1), 1.0, abs_tol=1e-9)
    assert ic_at(tmp_path / "o2", 1) < 0.99


def test_known_receipt_in_lab_shape(tmp_path):
    path = make_table(tmp_path / "in.parquet", COINS, 120, random_moves(4), noise_reading(4))
    before = path.read_bytes()
    ok(run(tmp_path, path, horizons="1,5"))
    assert path.read_bytes() == before
    found = receipts(tmp_path / "out")
    assert len(found) == 1
    t = pq.ParquetFile(found[0]).read()
    assert t.column_names == ["tool", "tool_fp", "check", "input_fp", "pass_line", "pass_line_utc",
                              "started_utc", "result", "n_cases", "n_pass", "n_fail", "run_s", "written_utc"]
    rc = t.to_pylist()[0]
    assert rc["check"] == "predict_check" and rc["result"] == "PASS"
    assert rc["n_cases"] == 2 and rc["n_pass"] == 2 and rc["n_fail"] == 0


# ------------------------------------------------------------------ planted inputs
def test_planted_disallowed_coin_day_refused(tmp_path):
    path = make_table(tmp_path / "in.parquet", COINS, 60, random_moves(1), noise_reading(1))
    guard = planted_guard(tmp_path / "g2", all_allowed(coins=COINS[:-1]))
    r = run(tmp_path, path, guard=guard)
    refused_cleanly(r, tmp_path / "out")


def test_planted_missing_column_refused(tmp_path):
    path = make_table(tmp_path / "in.parquet", COINS, 60, random_moves(1), noise_reading(1))
    refused_cleanly(run(tmp_path, path, reading="not_there"), tmp_path / "out")


def test_planted_text_reading_refused(tmp_path):
    path = make_table(tmp_path / "in.parquet", COINS, 60, random_moves(1), noise_reading(1))
    t = pq.ParquetFile(path).read()
    t = t.append_column("word", pa.array(["x"] * t.num_rows, pa.string()))
    pq.write_table(t, path)
    refused_cleanly(run(tmp_path, path, reading="word"), tmp_path / "out")


def test_planted_grid_other_than_1_or_5_refused(tmp_path):
    path = make_table(tmp_path / "in.parquet", COINS, 60, random_moves(1), noise_reading(1))
    refused_cleanly(run(tmp_path, path, grid=3), tmp_path / "out")


# ------------------------------------------------------------------ cut-off date
def test_cutoff_row_on_or_after_1_june_2026_refused(tmp_path):
    path = make_table(tmp_path / "in.parquet", COINS, 60, random_moves(2), noise_reading(2))
    t = pq.ParquetFile(path).read().to_pylist()
    late = dict(t[0], minute_t=JUNE_1_2026 + 60)
    pq.write_table(pa.Table.from_pylist(t + [late], schema=pq.ParquetFile(path).schema_arrow), path)
    guard = planted_guard(tmp_path / "g3", all_allowed(days=(DAY, "2026-06-01")))
    refused_cleanly(run(tmp_path, path, guard=guard), tmp_path / "out")


# ------------------------------------------------------------------ recount by separate code
def test_recount_ic_and_by_coin_grid_5(tmp_path):
    path = make_table(tmp_path / "in.parquet", COINS, 400, random_moves(21), noise_reading(21))
    ok(run(tmp_path, path, horizons="3", grid=5))
    out = tmp_path / "out"
    ics = recount_ic(path, 3, 5)
    row = next(r for r in by_q(out) if r["horizon"] == 3)
    assert row["n_dates"] == len(ics)
    assert math.isclose(row["ic_mean"], float(np.mean(ics)), abs_tol=1e-9)
    assert math.isclose(row["ic_std"], float(np.std(ics, ddof=1)), abs_tol=1e-9)
    want = recount_by_coin(path, 3, 5)
    got = {r["coin"]: (r["rho"], r["n"]) for r in by_coin(out) if r["horizon"] == 3}
    assert set(got) == set(want)
    for c, (rho, n) in want.items():
        assert got[c][1] == n and math.isclose(got[c][0], rho, abs_tol=1e-9), (c, got[c], rho, n)


# ------------------------------------------------------------------ rules that always hold
@settings(max_examples=4, deadline=None)
@given(seed=st.integers(0, 10**6))
def test_property_monotone_change_of_reading_changes_no_rank_measure(tmp_path_factory, seed):
    root = tmp_path_factory.mktemp("p")
    move, reading = random_moves(seed), noise_reading(seed)
    a = make_table(root / "a.parquet", COINS, 120, move, reading)
    b = make_table(root / "b.parquet", COINS, 120, move, lambda c, k: 3 * reading(c, k) ** 3 + 7)
    ok(run(root, a, horizons="1,5", out=root / "oa"))
    ok(run(root, b, horizons="1,5", out=root / "ob"))
    qa, qb = by_q(root / "oa"), by_q(root / "ob")
    for x, y in zip(sorted(qa, key=lambda r: (r["horizon"], r["quantile"])),
                    sorted(qb, key=lambda r: (r["horizon"], r["quantile"]))):
        for k in ("ic_mean", "ic_std", "rank_autocorr", "turnover", "mean_return", "n_dates"):
            assert math.isclose(x[k], y[k], abs_tol=1e-9), (k, x, y)
        assert -1 <= x["ic_mean"] <= 1


# ------------------------------------------------------------------ chance line
def test_chance_shuffled_reading_sits_at_zero(tmp_path):
    move = random_moves(31)
    path = make_table(tmp_path / "in.parquet", COINS, 300, move, lambda c, k: 0.0)
    fwd = fwd_returns(path, 1)
    rnd = random.Random(99)
    true = {(c, k): fwd.get((c, D0 + 60 * k), 0.0) + rnd.gauss(0, 0.001) for c in COINS for k in range(1, 301)}
    make_table(path, COINS, 300, move, lambda c, k: true[(c, k)])
    ok(run(tmp_path, path, horizons="1", out=tmp_path / "true"))
    real_ic = ic_at(tmp_path / "true", 1)
    shuffled = []
    for s in range(8):
        perm = {}
        for k in range(1, 301):
            vals = [true[(c, k)] for c in COINS]
            random.Random(1000 + 7 * s + k).shuffle(vals)
            perm.update({(c, k): v for c, v in zip(COINS, vals)})
        sp = make_table(tmp_path / f"s{s}.parquet", COINS, 300, move, lambda c, k: perm[(c, k)])
        ok(run(tmp_path, sp, horizons="1", out=tmp_path / f"o{s}"))
        shuffled.append(ic_at(tmp_path / f"o{s}", 1))
    mean, sd = float(np.mean(shuffled)), float(np.std(shuffled, ddof=1))
    assert abs(mean) <= 3 * sd / math.sqrt(len(shuffled)) + 1e-12, shuffled
    assert real_ic > max(shuffled), (real_ic, shuffled)


# ------------------------------------------------------------------ speed (R11: over 5 minutes means redesign)
def test_speed_one_full_day_five_coins(tmp_path):
    path = make_table(tmp_path / "in.parquet", COINS, 1440, random_moves(41), noise_reading(41))
    began = time.monotonic()
    ok(run(tmp_path, path, horizons="1,5,15", grid=1))
    assert time.monotonic() - began < 300


# ------------------------------------------------------------------ the real case (REAL GATE)
REAL_PREP = r'''
# ruling predict_check_3 point 2 (testlab/rulings/predict_check_3.md, lab owner 8 Dec 2026): the reading is read
# through g.open_numbers on the NUM_<COIN>_<store> '.v1' columns and the move from g.prices log price, as
# testlab/keeper/make_real_cut.py does; the MAIN layer of g.open_table is a long text table with no float column.
import sys, os, json, datetime
import numpy as np, pandas as pd, pyarrow as pa, pyarrow.parquet as pq
sys.path.insert(0, sys.argv[1])
import guard_v9g as g
out, mode = sys.argv[2], sys.argv[3]
cd = sorted((str(c), str(d)[:10]) for c, d in g.ALLOWED_CD)
if mode == "allowed":
    print(json.dumps(cd))
    raise SystemExit(0)
day = mode
coins = sorted(c for c, d in cd if d == day)
d0 = int(datetime.datetime.strptime(day, "%Y-%m-%d").replace(tzinfo=datetime.timezone.utc).timestamp())
N = "${DATA_DRIVE}/LAB_DATA/ONE_PLACE/numbers/"
STORES = ("dim7_book", "dim4_volume", "dim5_positions", "dim6_forced", "price_words")
nums = {}
for c in coins:
    for dim in STORES:
        p = f"{N}NUM_{c}_{dim}.parquet"
        if not os.path.exists(p):
            continue
        d = g.open_numbers(p, c, day)
        d = d.to_pandas() if hasattr(d, "to_pandas") else d
        assert str(d["t"].dtype) == "int64", d["t"].dtype
        d = d[(d["t"] > d0) & (d["t"] <= d0 + 86400)]
        nums[(c, dim)] = d[["t"] + [k for k in d.columns if k.endswith(".v1")]]
rcol = None
for dim in STORES:
    if rcol is None and all((c, dim) in nums for c in coins):
        for k in nums[(coins[0], dim)].columns:
            if rcol is None and k != "t" and all(k in nums[(c, dim)].columns for c in coins) and all(
                    str(nums[(c, dim)][k].dtype).startswith("float") and nums[(c, dim)][k].notna().sum() > 100
                    and nums[(c, dim)][k].std() > 0 for c in coins):
                rcol = (dim, k)
assert rcol is not None, "no '.v1' float reading every coin of the day holds"
frames = []
for c in coins:
    d = nums[(c, rcol[0])]
    mt = d["t"].to_numpy(dtype=np.int64)
    tb, lpx = g.prices(c, d0 + 1, d0 + 86400)  # 3-second bins ending in (d0, d0+86400], labelled by their end
    lp = pd.Series(np.asarray(lpx, dtype=float), index=np.asarray(tb, dtype=np.int64))
    move = lp.reindex(mt + 60).to_numpy() - lp.reindex(mt).to_numpy()  # log move from this minute to the next
    frames.append(pd.DataFrame({"coin": c, "minute_t": mt, "move": move, "reading": d[rcol[1]].to_numpy(dtype=float)}))
rcol = f"{rcol[0]}.{rcol[1]}"
cut = pd.concat(frames).dropna().reset_index(drop=True)
pq.write_table(pa.Table.from_pandas(cut, preserve_index=False), out)
print(json.dumps({"coins": coins, "reading": rcol, "rows": len(cut), "t_min": int(cut.minute_t.min()),
                  "t_max": int(cut.minute_t.max()), "d0": d0}))
'''


def real_call(tmp_path, *args):
    script = tmp_path / "prep_real.py"
    script.write_text(REAL_PREP)
    r = subprocess.run([str(PY), "-B", str(script), str(REAL_GUARD.parent), *[str(a) for a in args]],
                       capture_output=True, text=True, timeout=900)
    assert r.returncode == 0, r.stderr[-4000:]
    return json.loads(r.stdout.strip().splitlines()[-1])


def real_day(cd):
    """The allowed day with the most coins, earliest first (SOL 2025-10-14 is the keeper's real_sample)."""
    count = {}
    for _, d in cd:
        count[d] = count.get(d, 0) + 1
    return min(count, key=lambda d: (-count[d], d))


def test_real_one_allowed_day_of_the_big_table(tmp_path):
    cd = real_call(tmp_path, tmp_path / "unused.parquet", "allowed")
    day = real_day(cd)
    info = real_call(tmp_path, tmp_path / "real.parquet", day)
    assert len(info["coins"]) >= 2, info
    assert info["d0"] < info["t_min"] and info["t_max"] <= info["d0"] + 86400, info
    q = len(info["coins"])
    r = run(tmp_path, tmp_path / "real.parquet", horizons="1,5", grid=5, quantiles=q, guard=REAL_GUARD)
    ok(r)
    out = tmp_path / "out"
    assert sorted((x["horizon"], x["quantile"]) for x in by_q(out)) == [(h, k) for h in (1, 5)
                                                                        for k in range(1, q + 1)]
    for x in by_q(out):
        assert -1 <= x["ic_mean"] <= 1 and x["n_dates"] > 0, x
    want = recount_by_coin(tmp_path / "real.parquet", 5, 5)
    got = {x["coin"]: (x["rho"], x["n"]) for x in by_coin(out) if x["horizon"] == 5}
    for c, (rho, n) in want.items():
        assert got[c][1] == n and math.isclose(got[c][0], rho, abs_tol=1e-9), (c, got[c], rho, n)
    rc = read(receipts(out)[0])[0]
    assert rc["result"] == "PASS" and rc["n_cases"] == 2


def edge_case(cd, step):
    """An allowed day d (with at least 2 coins) where some coin of d is not allowed on d + step days."""
    allowed = set(map(tuple, cd))
    days = {}
    for c, d in allowed:
        days.setdefault(d, []).append(c)
    for d in sorted(days):
        d0 = calendar.timegm(time.strptime(d, "%Y-%m-%d"))
        other = time.strftime("%Y-%m-%d", time.gmtime(d0 + step * 86400))
        if len(days[d]) >= 2 and any((c, other) not in allowed for c in days[d]):
            return d0, sorted(days[d])
    raise AssertionError("no edge day in the allowed list")


def edge_table(path, coins, first, last):
    """Real schema of the cut (coin text, minute_t int64 s, move and reading float64), minutes first..last."""
    rnd = random.Random(5)
    ts = list(range(first, last + 1, 60))
    pq.write_table(pa.table({"coin": pa.array([c for c in coins for _ in ts], pa.string()),
                             "minute_t": pa.array(ts * len(coins), pa.int64()),
                             "move": pa.array([rnd.gauss(0, 0.001) for _ in ts * len(coins)], pa.float64()),
                             "reading": pa.array([rnd.gauss(0, 1) for _ in ts * len(coins)], pa.float64())}),
                   path)
    return path


def test_real_guard_day_edge_minute_ending_0000_belongs_to_the_day_before(tmp_path):
    cd = real_call(tmp_path, tmp_path / "unused.parquet", "allowed")
    # minutes ending in (d0, d0+86400]: the last one ends 00:00 of a day not allowed for a coin, still day d
    a0, coins = edge_case(cd, 1)
    path = edge_table(tmp_path / "a.parquet", coins, a0 + 86400 - 3600, a0 + 86400)
    r = run(tmp_path, path, horizons="1", quantiles=len(coins), guard=REAL_GUARD, out=tmp_path / "oa")
    assert r.returncode == 0 and (tmp_path / "oa" / "by_coin.parquet").exists(), r.stderr[-3000:]
    # a minute ending 00:00 of day d belongs to the day before, not allowed for a coin: refused
    b0, coins = edge_case(cd, -1)
    path = edge_table(tmp_path / "b.parquet", coins, b0, b0 + 3600)
    refused_cleanly(run(tmp_path, path, horizons="1", quantiles=len(coins), guard=REAL_GUARD,
                        out=tmp_path / "ob"), tmp_path / "ob")
