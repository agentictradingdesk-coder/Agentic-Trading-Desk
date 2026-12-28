"""yday_high_fix T2 tests (tester4, 9 Dec 2026), written from SCOPE.md, ASK.md (rulings 1-4), ARCHITECTURE.md and answers.toml.

Real schema copied from the keeper's receipts/real_sample_schema.parquet (REG_HYPE.parquet: t int64 unix seconds, minute END;
C11.S01 / C11.S06 double) and the contract (MID_<COIN>.parquet: t int64, mid double USD; G.prices: 3-second bin ends int64 and
LOG prices float64, guard_v8.prices). Real allowed days from guard_v8's ALLOWED_DAYS.parquet: HYPE 2026-02-15, 16, 17 allowed,
2026-02-18 not, so 2026-02-19 is a real day whose previous day is not allowed (Example 3).

How the tool is run:
- planted runs: in process, yday_high_fix.main(argv) -> exit code (ARCHITECTURE 6.1 L5; an int return or SystemExit). The tool
  imports the guard by its module name guard_v9g (ARCHITECTURE 8.3: guard_v9g.py from volat_release, put on sys.path); the
  tests put a planted guard_v9g in sys.modules first, with the real guard's names (NUM, ALLOWED_CD, ALLOWED, COINS,
  NotAllowedDay, Superseded, RawAllDays, ListChanged, check, open_numbers, prices) and guard_v8's behaviour: the day is checked
  first; open_numbers gives rows t in (d0, d0+86400]; prices gives the 3-second bins ending in (t_from, t_to] and refuses when a
  bin end lies in a coin-day that is not allowed (a bin ending at x belongs to the day of x - 1 s). REG and MID are read from
  planted NUM (the setting key ARCHITECTURE 5.1 names).
- test_real_*: the answers.toml command as a child process on the real guard and real stores; the recount is a separate child
  that reads G.prices and MID through the real guard.
"""

import calendar
import hashlib
import importlib
import json
import math
import os
import random
import subprocess
import sys
import time
import types
from pathlib import Path

import numpy as np
import pyarrow as pa
import pyarrow.compute as pc
import pyarrow.parquet as pq
import pytest
from hypothesis import HealthCheck, given, settings
from hypothesis import strategies as st

HOME = Path(__file__).resolve().parent.parent
GSRC = Path("${HOME_DIR}/volat_release/TestLab/day_guard/current/src")
REAL_NUM = Path("${DATA_DRIVE}/LAB_DATA/ONE_PLACE/numbers")
DAY = 86400
MIN = 60
OUT_COLS = ["t", "coin", "close", "yday_high", "yday_low", "today_high", "today_low",
            "C11.S06", "C11.S07", "C11.S01", "C11.S02", "why"]
LEVEL_OF = {"C11.S06": "yday_high", "C11.S07": "yday_low", "C11.S01": "today_high", "C11.S02": "today_low"}


def d0_of(day):
    """unix second of 00:00 UTC opening the day YYYY-MM-DD"""
    return calendar.timegm(time.strptime(day, "%Y-%m-%d"))


def day_of(t):
    """the day a minute end or bin end t belongs to: the day of t - 1 s"""
    return time.strftime("%Y-%m-%d", time.gmtime(int(t) - 1))


def prev_day(day):
    return time.strftime("%Y-%m-%d", time.gmtime(d0_of(day) - DAY))


def empty(v):
    return v is None or (isinstance(v, str) and v.strip() == "")


def isnan(v):
    return v is None or (isinstance(v, float) and math.isnan(v))


def rows_of(p):
    return pq.ParquetFile(p).read().to_pylist()


def sha_file(p):
    with open(p, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()


# ---------------------------------------------------------------- the planted world
class NotAllowedDay(Exception):
    pass


class Superseded(Exception):
    pass


class RawAllDays(Exception):
    pass


class ListChanged(Exception):
    pass


class World:
    """A planted lab: 3-second log prices, REG and MID files (real schema), a planted guard_v9g module."""

    def __init__(self, root, days, coin="HYPE", seed=7, plants=None, mid_set=None, no_mid=(), no_reg=(), nan_ends=()):
        self.root, self.coin, self.days = Path(root), coin, sorted(days)
        self.num = self.root / "numbers"
        self.num.mkdir(parents=True, exist_ok=True)
        self.out = self.root / "out"
        self.start = d0_of(self.days[0]) - 2 * DAY
        self.end = d0_of(self.days[-1]) + 2 * DAY
        n = (self.end - self.start) // 3
        rng = np.random.default_rng(seed)
        walk = math.log(30.0) + np.cumsum(rng.normal(0.0, 2e-4, n))
        self.P = np.clip(walk, math.log(29.0), math.log(31.0)).astype(np.float64)
        for e, usd in (plants or {}).items():
            self.P[self.idx(e)] = math.log(usd)
        for e in nan_ends:
            self.P[self.idx(e)] = np.nan
        self.allowed = frozenset((c, d) for d in self.days for c in (coin, "BTC"))
        minutes = np.arange(self.start + MIN, self.end + 1, MIN, dtype=np.int64)
        self.mid = {}
        for t in minutes:
            v = self.P[self.idx(int(t))]
            self.mid[int(t)] = float(math.exp(v)) if not math.isnan(v) else 30.0
        self.mid.update(mid_set or {})
        mt = [t for t in minutes.tolist() if t not in set(no_mid)]
        pq.write_table(pa.table({"t": pa.array(mt, pa.int64()), "mid": pa.array([self.mid[t] for t in mt], pa.float64())}),
                       self.num / f"MID_{coin}.parquet")
        rt = [t for t in minutes.tolist() if t not in set(no_reg)]
        old = pa.array([0.5] * len(rt), pa.float64())
        pq.write_table(pa.table({"t": pa.array(rt, pa.int64()), "A5.S01": pa.array([1.0] * len(rt), pa.float64()),
                                 "C11.S01": old, "C11.S02": old, "C11.S06": old, "C11.S07": old,
                                 "C11.S08": old}), self.num / f"REG_{coin}.parquet")
        self.reg_minutes = set(rt)
        self.guard = self.make_guard()

    def idx(self, e):
        """array index of the 3-second bin ending at e"""
        return (int(e) - self.start) // 3 - 1

    def make_guard(self):
        w = self
        g = types.ModuleType("guard_v9g")
        g.__file__ = str(self.root / "guard" / "guard_v9g.py")
        g.NotAllowedDay, g.Superseded, g.RawAllDays, g.ListChanged = NotAllowedDay, Superseded, RawAllDays, ListChanged
        g.NUM = str(self.num)
        g.ALLOWED_CD = self.allowed
        g.ALLOWED = frozenset(d for _, d in self.allowed)
        g.COINS = frozenset(c for c, _ in self.allowed)
        g.CALLS = []

        def _day(d):
            d = str(d)[:10]
            return f"{d[:4]}-{d[4:6]}-{d[6:8]}" if len(d) == 8 and d.isdigit() else d

        def check(d, what="", coin=None):
            dd = _day(d)
            if dd not in g.ALLOWED or (coin is not None and (coin, dd) not in w.allowed):
                raise NotAllowedDay("REFUSED: a day that is not one of the allowed days (planted guard)")
            return dd

        def open_numbers(p, coin, d, columns=None):
            dd = check(d, "numbers", coin)
            g.CALLS.append(("open_numbers", os.path.basename(str(p)), coin, dd))
            lo = d0_of(dd)
            cols = None if columns is None else (["t"] + [c for c in columns if c != "t"])
            tb = pq.ParquetFile(p).read(columns=cols)
            keep = pc.and_(pc.greater(tb["t"], lo), pc.less_equal(tb["t"], lo + DAY))
            return tb.filter(keep).to_pandas()

        def prices(coin, t_from, t_to, pxd=None):
            t_from, t_to = int(t_from), int(t_to)
            g.CALLS.append(("prices", coin, t_from, t_to))
            i0, i1 = (t_from - w.start) // 3, (t_to - w.start) // 3 - 1
            ends = w.start + 3 * (np.arange(i0, i1 + 1, dtype=np.int64) + 1)
            bad = {day_of(e) for e in ends.tolist()} - {d for c, d in w.allowed if c == coin}
            if bad or coin != w.coin:
                raise NotAllowedDay("REFUSED: the price range reaches a day that is not allowed (planted guard)")
            return ends, np.asarray(w.P[i0:i1 + 1], np.float64).copy()

        def open_table(*a, **k):
            raise AssertionError("open_table is not one of this tool's inputs")

        g.check, g.open_numbers, g.prices, g.open_table = check, open_numbers, prices, open_table
        return g

    # ------------------------------------------------ separate recount (straight from the planted array)
    def bins_usd(self, lo, hi):
        """USD prices of the bins ending in (lo, hi], straight from the array"""
        return np.exp(self.P[self.idx(lo + 3):self.idx(hi) + 1])

    def recount_day(self, day):
        """{t: (yh, yl, th, tl)} for every minute end of the day, by per-minute blocks and a python running max"""
        lo = d0_of(day)
        if (self.coin, prev_day(day)) in self.allowed:
            y = self.bins_usd(lo - DAY, lo)
            yh, yl = float(np.nanmax(y)), float(np.nanmin(y))
        else:
            yh = yl = float("nan")
        x = self.bins_usd(lo, lo + DAY).reshape(1440, 20)
        out, th, tl = {}, -math.inf, math.inf
        for k in range(1440):
            blk = [v for v in x[k].tolist() if not math.isnan(v)]
            if blk:
                th, tl = max(th, max(blk)), min(tl, min(blk))
            out[lo + MIN * (k + 1)] = (yh, yl, th if th > -math.inf else float("nan"), tl if tl < math.inf else float("nan"))
        return out


def run_tool(world, args):
    sys.modules["guard_v9g"] = world.guard
    sys.modules.pop("yday_high_fix", None)
    keep = list(sys.path)
    try:
        tool = importlib.import_module("yday_high_fix")
        code = tool.main(args)
    except SystemExit as stop:
        code = stop.code
    finally:
        sys.modules.pop("yday_high_fix", None)
        sys.modules.pop("guard_v9g", None)
        sys.path[:] = keep
    if code is None:
        return 0
    return code if isinstance(code, int) else 1


def args_of(world, days=None, out=None, coin=None):
    a = ["--coin", coin or world.coin]
    if days:
        a += ["--days", ",".join(days)]
    return a + ["--out", str(out or world.out)]


D15, D16, D17, D19 = "2026-02-15", "2026-02-16", "2026-02-17", "2026-02-19"
E16, E17 = d0_of(D16), d0_of(D17)
T0105 = E17 + 3900
# Example 1 planted: 16 Feb high 31.253 at 23:59:39Z (bin ending E17 - 21); 16 Feb low 28.5 at the bin ending exactly 24:00
# (it belongs to 16 Feb); a spike of 40.0 at the bin ending E16 belongs to 15 Feb; 17 Feb today high to 01:05 is 31.237
# (bin ending 00:30), later 32.0 and 28.0; close at 01:05 = 31.245. The walk stays inside [29, 31].
BASE_PLANTS = {E17 - 21: 31.253, E17: 28.5, E16: 40.0, E17 + 1800: 31.237, E17 + 50000: 32.0, E17 + 40000: 28.0}
NO_MID = E17 + 7200
NO_REG = E17 + 600


@pytest.fixture(scope="module")
def base(tmp_path_factory):
    root = tmp_path_factory.mktemp("base")
    w = World(root, [D15, D16, D17, D19], plants=BASE_PLANTS, mid_set={T0105: 31.245}, no_mid=[NO_MID], no_reg=[NO_REG])
    before = {n: sha_file(w.num / n) for n in (f"REG_{w.coin}.parquet", f"MID_{w.coin}.parquet")}
    code = run_tool(w, args_of(w, [D15, D16, D17, D19]))
    code2 = run_tool(w, args_of(w, [D15, D16, D17, D19], out=root / "out2"))
    code_all = run_tool(w, args_of(w, None, out=root / "out_all"))
    after = {n: sha_file(w.num / n) for n in before}
    p = w.out / f"{w.coin}.parquet"
    rows = rows_of(p) if p.exists() else []
    return {"w": w, "code": code, "code2": code2, "code_all": code_all, "before": before, "after": after, "rows": rows,
            "by_t": {r["t"]: r for r in rows}, "path": p}


def test_known_planted_world_is_as_planted(base):
    """the planted world itself (recount and planted guard) holds the planted answers; then the tool gives them"""
    w = base["w"]
    rc = w.recount_day(D17)
    yh, yl, th, tl = rc[T0105]
    assert (round(yh, 9), round(yl, 9), round(th, 9)) == (31.253, 28.5, 31.237) and tl >= 29.0 - 1e-9
    a = rc[E17 + DAY]
    assert round(a[2], 9) == 32.0 and round(a[3], 9) == 28.0
    r16 = w.recount_day(D16)[E17]
    assert (round(r16[0], 9), round(r16[2], 9), round(r16[3], 9)) == (40.0, 31.253, 28.5)
    assert math.isnan(w.recount_day(D19)[E17 + 2 * DAY + 60][0])
    e, p = w.guard.prices("HYPE", E17 - DAY, E17)
    assert len(e) == 28800 and e[-1] == E17 and round(float(np.exp(p.max())), 9) == 31.253
    with pytest.raises(NotAllowedDay):
        w.guard.prices("HYPE", E17, E17 + 2 * DAY)
    df = w.guard.open_numbers(str(w.num / "MID_HYPE.parquet"), "HYPE", D17, ["mid"])
    assert len(df) == 1439 and df["t"].min() == E17 + 60 and df["t"].max() == E17 + DAY
    assert ok(base)[T0105]["yday_high"] == yh and ok(base)[E17 + DAY]["today_low"] == a[3]


def ok(base):
    assert base["code"] == 0, f"exit {base['code']}"
    assert base["rows"], "no output rows"
    return base["by_t"]


# ---------------------------------------------------------------- known answers
def test_known_example1_yesterday_high_includes_last_minute(base):
    r = ok(base)[T0105]
    assert r["yday_high"] == pytest.approx(31.253, rel=1e-12)
    assert r["close"] == 31.245
    assert r["C11.S06"] == pytest.approx((31.253 - 31.245) / 31.245 * 100, rel=1e-9)
    assert round(r["C11.S06"], 4) == 0.0256


def test_known_example1_today_high_and_sign(base):
    r = ok(base)[T0105]
    assert r["today_high"] == pytest.approx(31.237, rel=1e-12)
    assert r["C11.S01"] == pytest.approx((31.237 - 31.245) / 31.245 * 100, rel=1e-9)
    assert round(r["C11.S01"], 4) == -0.0256
    assert r["C11.S06"] > 0 > r["C11.S01"]


def test_known_yesterday_low_is_the_bin_ending_at_midnight(base):
    r = ok(base)[T0105]
    assert r["yday_low"] == pytest.approx(28.5, rel=1e-12)
    assert r["C11.S07"] == pytest.approx((28.5 - 31.245) / 31.245 * 100, rel=1e-9)
    assert r["C11.S07"] < 0


def test_known_today_excludes_the_bin_ending_at_its_start(base):
    r = ok(base)[T0105]
    # the 28.5 bin ends exactly at 00:00 of 17 Feb: it is yesterday's, never today's; the walk is at or above 29
    assert r["today_low"] >= 29.0 - 1e-9


def test_known_example2_one_constant_yesterday_high_all_day(base):
    by_t = ok(base)
    day17 = [r for t, r in by_t.items() if E17 < t <= E17 + DAY]
    assert len(day17) > 1400
    assert len({r["yday_high"] for r in day17}) == 1
    for t in range(E17 + 30 * MIN, E17 + 100 * MIN + 1, 10 * MIN):
        assert by_t[t]["yday_high"] == pytest.approx(31.253, rel=1e-12)


def test_known_midnight_minute_belongs_to_the_day_before(base):
    r = ok(base)[E17]
    # minute ending 00:00 of 17 Feb is 16 Feb's: its yesterday is 15 Feb (with the 40.0 bin ending at 00:00 of 16 Feb),
    # its today is all of 16 Feb, last minute and the 28.5 bin ending at 24:00 included
    assert r["yday_high"] == pytest.approx(40.0, rel=1e-12)
    assert r["today_high"] == pytest.approx(31.253, rel=1e-12)
    assert r["today_low"] == pytest.approx(28.5, rel=1e-12)


def test_known_spike_ending_at_day_start_is_not_in_that_days_yesterday(base):
    by_t = ok(base)
    # 17 Feb's yesterday is (E16, E17]: the 40.0 bin ending exactly at E16 belongs to 15 Feb
    assert all(r["yday_high"] < 40.0 for t, r in by_t.items() if E17 < t <= E17 + DAY)


def test_known_later_today_levels(base):
    by_t = ok(base)
    assert by_t[E17 + 50040]["today_high"] == pytest.approx(32.0, rel=1e-12)
    assert by_t[E17 + 40020]["today_low"] == pytest.approx(28.0, rel=1e-12)
    assert by_t[E17 + 39960]["today_low"] >= 29.0 - 1e-9


# ---------------------------------------------------------------- output shape
def test_known_output_columns_and_types(base):
    ok(base)
    sch = pq.read_schema(base["path"])
    assert set(OUT_COLS) <= set(sch.names)
    assert sch.field("t").type == pa.int64()
    for c in ("close", "yday_high", "yday_low", "today_high", "today_low", "C11.S06", "C11.S07", "C11.S01", "C11.S02"):
        assert sch.field(c).type == pa.float64(), c
    for c in ("coin", "why"):
        assert sch.field(c).type in (pa.string(), pa.large_string()), c


def test_known_one_row_per_reg_minute_of_the_days(base):
    w, by_t = base["w"], ok(base)
    want = {t for t in w.reg_minutes if day_of(t) in (D15, D16, D17, D19)}
    assert set(by_t) == want
    assert len(base["rows"]) == len(want)
    assert NO_REG not in by_t
    assert {r["coin"] for r in base["rows"]} == {w.coin}
    ts = [r["t"] for r in base["rows"]]
    assert ts == sorted(ts)


def test_known_all_allowed_days_without_days_argument(base):
    ok(base)
    assert base["code_all"] == 0
    p = base["w"].root / "out_all" / f"{base['w'].coin}.parquet"
    assert {r["t"] for r in rows_of(p)} == set(base["by_t"])


def test_known_rerun_is_byte_identical(base):
    ok(base)
    assert base["code2"] == 0
    assert sha_file(base["path"]) == sha_file(base["w"].root / "out2" / f"{base['w'].coin}.parquet")


def test_known_why_empty_when_known(base):
    for t, r in ok(base).items():
        if day_of(t) in (D16, D17) and t != NO_MID:
            assert empty(r["why"]), (t, r["why"])


# ---------------------------------------------------------------- planted wrong inputs
def test_planted_previous_day_not_allowed_gives_nan_with_reason(base):
    by_t = ok(base)
    for day in (D15, D19):
        rows = [r for t, r in by_t.items() if day_of(t) == day]
        assert len(rows) > 1400
        for r in rows:
            assert isnan(r["C11.S06"]) and isnan(r["C11.S07"]), (day, r["t"])
            assert isnan(r["yday_high"]) and isnan(r["yday_low"])
            assert not empty(r["why"])
    # today's levels are still known on such a day
    assert all(not isnan(by_t[t]["C11.S01"]) for t in by_t if day_of(t) == D19)


def test_planted_minute_without_mid_is_all_nan_with_reason(base):
    r = ok(base)[NO_MID]
    for c in ("C11.S06", "C11.S07", "C11.S01", "C11.S02", "close"):
        assert isnan(r[c]), c
    assert not empty(r["why"])


def test_planted_reg_and_mid_files_never_written(base):
    ok(base)
    assert base["before"] == base["after"]
    names = sorted(p.name for p in base["w"].num.iterdir())
    assert names == sorted([f"MID_{base['w'].coin}.parquet", f"REG_{base['w'].coin}.parquet"])


def test_planted_old_c11_values_are_not_copied(base):
    by_t = ok(base)
    assert all(r["C11.S06"] != 0.5 for t, r in by_t.items() if day_of(t) in (D16, D17))


def test_planted_coin_not_in_coins_refused(tmp_path):
    w = World(tmp_path, [D16, D17])
    assert run_tool(w, args_of(w, [D17], coin="DOGE")) == 2
    assert not w.out.exists() or not any(w.out.iterdir())


def test_planted_day_not_allowed_refused(tmp_path):
    w = World(tmp_path, [D16, D17])
    assert run_tool(w, args_of(w, [D17, "2026-02-18"])) == 2
    assert not w.out.exists() or not any(w.out.iterdir())


def test_planted_nan_bins_are_skipped(tmp_path):
    e = [E17 - 300, E17 - 3, E17 + 600, E17 + 603]
    w = World(tmp_path, [D16, D17], plants={E17 - 21: 31.253}, nan_ends=e)
    assert run_tool(w, args_of(w, [D17])) == 0
    by_t = {r["t"]: r for r in rows_of(w.out / f"{w.coin}.parquet")}
    rc = w.recount_day(D17)
    for t in (E17 + 660, T0105, E17 + DAY):
        assert by_t[t]["yday_high"] == pytest.approx(31.253, rel=1e-12)
        assert not isnan(by_t[t]["today_high"])
        assert by_t[t]["today_high"] == rc[t][2] and by_t[t]["today_low"] == rc[t][3]


# ---------------------------------------------------------------- recount by separate code
def test_recount_every_row_of_the_planted_days(base):
    w, by_t = base["w"], ok(base)
    n = 0
    for day in (D15, D16, D17, D19):
        for t, (yh, yl, th, tl) in w.recount_day(day).items():
            if t not in by_t:
                continue
            r = by_t[t]
            if t == NO_MID:
                n += 1
                continue
            for got, want in ((r["yday_high"], yh), (r["yday_low"], yl), (r["today_high"], th), (r["today_low"], tl)):
                assert (isnan(got) and math.isnan(want)) or got == want, (day, t, got, want)
            if t != NO_MID:
                assert r["close"] == w.mid[t]
                for col, lev in LEVEL_OF.items():
                    if not isnan(r[lev]):
                        assert r[col] == pytest.approx((r[lev] - r["close"]) / r["close"] * 100, rel=1e-12, abs=1e-15)
            n += 1
    assert n == len(by_t)


@settings(max_examples=8, deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture])
@given(seed=st.integers(0, 10 ** 6), back=st.integers(0, 19), up=st.floats(1.001, 1.2), down=st.floats(0.8, 0.999))
def test_recount_random_worlds_last_minute_extremes(tmp_path_factory, seed, back, up, down):
    da, db = "2026-03-05", "2026-03-06"
    e = d0_of(db)
    plants = {e - 3 * back: 31.0 * up, e - 3 * ((back + 7) % 20): 29.0 * down}
    w = World(tmp_path_factory.mktemp("rw"), [da, db], seed=seed, plants=plants)
    assert run_tool(w, args_of(w, [db])) == 0
    by_t = {r["t"]: r for r in rows_of(w.out / f"{w.coin}.parquet")}
    rc = w.recount_day(db)
    assert set(by_t) == set(rc)
    for t, (yh, yl, th, tl) in rc.items():
        r = by_t[t]
        assert r["yday_high"] == yh == pytest.approx(31.0 * up, rel=1e-12)
        assert r["yday_low"] == yl == pytest.approx(29.0 * down, rel=1e-12)
        assert r["today_high"] == th and r["today_low"] == tl


# ---------------------------------------------------------------- properties
@settings(max_examples=60, deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture])
@given(i=st.integers(0, 10 ** 6), j=st.integers(0, 10 ** 6))
def test_property_levels_order_and_signs(base, i, j):
    rows = ok(base) and base["rows"]
    a, b = rows[i % len(rows)], rows[j % len(rows)]
    for r in (a, b):
        if not isnan(r["today_high"]):
            assert r["today_high"] >= r["today_low"]
        if not isnan(r["yday_high"]):
            assert r["yday_high"] >= r["yday_low"]
        for col, lev in LEVEL_OF.items():
            if not isnan(r[col]):
                assert (r[col] > 0) == (r[lev] > r["close"])
                assert (r[col] < 0) == (r[lev] < r["close"])
    if day_of(a["t"]) == day_of(b["t"]):
        lo, hi = sorted((a, b), key=lambda r: r["t"])
        assert (isnan(lo["yday_high"]) and isnan(hi["yday_high"])) or lo["yday_high"] == hi["yday_high"]
        if not isnan(lo["today_high"]):
            assert hi["today_high"] >= lo["today_high"]
            assert hi["today_low"] <= lo["today_low"]


# ---------------------------------------------------------------- speed, cut-off
def test_speed_four_days_under_budget(tmp_path):
    # N1: 300 s per coin for all 116 allowed days, so 4 days get 300 * 4 / 116 = 10.3 s
    w = World(tmp_path, ["2026-03-05", "2026-03-06", "2026-03-07", "2026-03-08"])
    t = time.perf_counter()
    assert run_tool(w, args_of(w, None)) == 0
    assert time.perf_counter() - t < 300 * 4 / 116


def test_cutoff_day_from_1_june_2026_refused(tmp_path):
    w = World(tmp_path, [D16, D17])
    assert run_tool(w, args_of(w, ["2026-06-01"])) == 2
    assert not w.out.exists() or not any(w.out.iterdir())


# ---------------------------------------------------------------- real stores (the REAL GATE)
RECOUNT = r'''
import calendar, json, math, sys, time
sys.path.insert(0, sys.argv[1])
import numpy as np
import guard_v9g as G
coin, day, out = sys.argv[2], sys.argv[3], sys.argv[4]
d0 = calendar.timegm(time.strptime(day, "%Y-%m-%d"))
prev = time.strftime("%Y-%m-%d", time.gmtime(d0 - 86400))
res = {"yh": None, "yl": None, "yh_wo_last": None, "yh_at": None}
if (coin, prev) in G.ALLOWED_CD:
    e, p = G.prices(coin, d0 - 86400, d0)
    x = np.exp(p)
    res["yh"], res["yl"] = float(np.nanmax(x)), float(np.nanmin(x))
    res["yh_wo_last"] = float(np.nanmax(x[e <= d0 - 60]))
    res["yh_at"] = int(e[int(np.nanargmax(x))])
e, p = G.prices(coin, d0, d0 + 86400)
x = np.exp(p)
th, tl, k = -math.inf, math.inf, 0
res["th"], res["tl"] = {}, {}
for m in range(1, 1441):
    t = d0 + 60 * m
    while k < len(e) and e[k] <= t:
        v = float(x[k])
        if not math.isnan(v):
            th, tl = max(th, v), min(tl, v)
        k += 1
    res["th"][str(t)] = th if th > -math.inf else None
    res["tl"][str(t)] = tl if tl < math.inf else None
M = G.open_numbers(G.NUM + "/MID_" + coin + ".parquet", coin, day, ["mid"])
res["mid"] = {str(int(a)): (None if math.isnan(float(b)) else float(b)) for a, b in zip(M["t"], M["mid"])}
with open(out, "w") as fh:
    json.dump(res, fh)
'''

_REAL = {}


def real_allowed():
    rows = pq.ParquetFile(GSRC / "ALLOWED_DAYS.parquet").read(columns=["coin", "day"]).to_pylist()
    return {(str(r["coin"]), str(r["day"])) for r in rows}


def real_pick(coin):
    al = real_allowed()
    days = sorted(d for c, d in al if c == coin and (coin, prev_day(d)) in al and d not in (D16, D17))
    return random.Random(f"20261209{coin}").choice(days)


def real_run(tmp_root, coin, day, recount=True):
    key = (coin, day)
    if key not in _REAL:
        out = Path(tmp_root) / f"{coin}_{day}"
        out.mkdir(parents=True, exist_ok=True)
        cmd = [sys.executable, "src/yday_high_fix.py", "--coin", coin, "--days", day, "--out", str(out / "out")]
        pr = subprocess.run(cmd, cwd=HOME, capture_output=True, text=True, timeout=900)
        rc = None
        if recount and pr.returncode == 0:
            script = out / "recount.py"
            script.write_text(RECOUNT)
            jr = out / "recount.json"
            pr2 = subprocess.run([sys.executable, str(script), str(GSRC), coin, day, str(jr)], cwd=out,
                                 capture_output=True, text=True, timeout=900)
            assert pr2.returncode == 0, pr2.stderr[-2000:]
            with open(jr) as fh:
                rc = json.load(fh)
        p = out / "out" / f"{coin}.parquet"
        _REAL[key] = {"code": pr.returncode, "err": pr.stderr[-2000:], "rows": rows_of(p) if p.exists() else [],
                      "out": out / "out", "rc": rc}
    return _REAL[key]


@pytest.fixture(scope="module")
def real_root(tmp_path_factory):
    return tmp_path_factory.mktemp("real")


def check_real_recount(res, coin, day):
    assert res["code"] == 0, res["err"]
    lo = d0_of(day)
    rows, rc = res["rows"], res["rc"]
    assert len(rows) > 1000
    ts = [r["t"] for r in rows]
    assert ts == sorted(ts) and len(set(ts)) == len(ts)
    assert all(lo < t <= lo + DAY for t in ts)
    assert {r["coin"] for r in rows} == {coin}
    for r in rows:
        t = str(r["t"])
        assert r["yday_high"] == rc["yh"] and r["yday_low"] == rc["yl"], r["t"]
        mid = rc["mid"].get(t)
        if mid is None:
            assert isnan(r["close"]) and not empty(r["why"])
            continue
        assert r["close"] == mid
        if rc["th"][t] is not None:
            assert r["today_high"] == rc["th"][t] and r["today_low"] == rc["tl"][t], r["t"]
        for col, lev in LEVEL_OF.items():
            if not isnan(r[lev]):
                assert r[col] == pytest.approx((r[lev] - mid) / mid * 100, rel=1e-12, abs=1e-15)
    return rows


def test_real_example1_hype_17_feb_day_edge(real_root):
    res = real_run(real_root, "HYPE", D17)
    rows = check_real_recount(res, "HYPE", D17)
    rc = res["rc"]
    # Example 1: 16 Feb's high 31.253 sits in its last minute (23:59:39Z): a yesterday without its last minute is lower
    assert round(rc["yh"], 3) == 31.253
    assert E17 - 60 < rc["yh_at"] <= E17
    assert rc["yh_wo_last"] < rc["yh"]
    by_t = {r["t"]: r for r in rows}
    assert by_t[T0105]["yday_high"] == rc["yh"]
    # ASK's 31.237 is the old faulty value (step 1), not a today high: compare to the test's own recount
    assert by_t[T0105]["today_high"] == rc["th"][str(T0105)]
    assert by_t[T0105]["C11.S06"] > 0
    # the guard's day edge: the minute ending 00:00 of 17 Feb is 16 Feb's, the minute ending 00:00 of 18 Feb is 17 Feb's
    assert E17 not in by_t
    if E17 + DAY in by_t:
        last = by_t[E17 + DAY]
        assert last["today_high"] == max(v for v in rc["th"].values() if v is not None)


def test_real_previous_day_not_allowed_hype_19_feb(real_root):
    assert ("HYPE", "2026-02-18") not in real_allowed() and ("HYPE", D19) in real_allowed()
    res = real_run(real_root, "HYPE", D19, recount=False)
    assert res["code"] == 0, res["err"]
    rows = res["rows"]
    assert len(rows) > 1000
    for r in rows:
        assert isnan(r["C11.S06"]) and isnan(r["C11.S07"]) and not empty(r["why"]), r["t"]
    assert sum(not isnan(r["C11.S01"]) for r in rows) > len(rows) // 2


def test_real_recount_btc_random_day(real_root):
    day = real_pick("BTC")
    check_real_recount(real_run(real_root, "BTC", day), "BTC", day)


def test_real_recount_zec_random_day(real_root):
    day = real_pick("ZEC")
    check_real_recount(real_run(real_root, "ZEC", day), "ZEC", day)


def test_real_reg_files_untouched(real_root):
    names = [REAL_NUM / "REG_HYPE.parquet", REAL_NUM / "MID_HYPE.parquet"]
    before = [(os.stat(p).st_size, os.stat(p).st_mtime_ns) for p in names]
    res = real_run(real_root, "HYPE", D16, recount=False)
    assert res["code"] == 0, res["err"]
    assert [(os.stat(p).st_size, os.stat(p).st_mtime_ns) for p in names] == before
    assert (res["out"] / "HYPE.parquet").exists()


def test_real_cutoff_day_refused(real_root):
    out = Path(real_root) / "cutoff"
    cmd = [sys.executable, "src/yday_high_fix.py", "--coin", "HYPE", "--days", "2026-06-01", "--out", str(out)]
    pr = subprocess.run(cmd, cwd=HOME, capture_output=True, text=True, timeout=300)
    assert pr.returncode == 2
    assert not out.exists() or not any(out.iterdir())
