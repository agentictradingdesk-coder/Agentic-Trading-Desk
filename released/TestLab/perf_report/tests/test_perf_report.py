"""Tests for perf_report, written at T2 from SCOPE.md, answers.toml (claims), decisions.toml and ARCHITECTURE.md only,
before the code. Each test names the claims it proves (C1-C12, in the order of answers.toml claims):
C1 five metrics, each the quantstats.stats value; C2 sharpe rf 0, periods 365, annualized; C3 worst_day = worst,
worst_week = worst aggregate week; C4 win_rate = quantstats win_rate of days; C5 trades count on their UTC entry day,
no zero days added, returns taken as given; C6 cost only when asked (--gross: --round-trip-coin per coin, else --round-trip default 0.0017; --cost-buy/--cost-sell
summed / 10000); C7 monthly rows = months covered, quantstats monthly_returns; C8 generic column names, only named
columns read; C9 input only read; C10 refusals (missing column, empty table, disallowed day, row on or after
1 Jun 2026): non-zero exit, no metrics or monthly file; C11 parquet, never HTML; C12 one receipt in the lab shape.

The tool is run as its one command (answers.toml command):
  python -B src/perf_report.py --input T --kind trades|daily --time COL --ret COL [--coin COL] --guard GUARD_V9G.py
         [--gross [--round-trip FRACTION] [--round-trip-coin COIN=FRACTION ...]] [--cost-buy COL --cost-sell COL] --out OUT
Lab ruling perf_report_1 (testlab/rulings/perf_report_1.md): every run passes --guard, the real guard_v9g path unless a
test plants a guard; the lab cost runs pass --gross --round-trip-coin HYPE=0.0013. A planted guard is a folder holding
guard_v9g.py and guard_v8.py with the real guards' names (ALLOWED_CD, ALLOWED, COINS, LIST, NotAllowedDay, check,
open_table, open_numbers, prices) and its own ALLOWED_DAYS.parquet (coin, day), in the shape of predict_check's
planted_guard, so the tool sees only the list it is given, however it asks the guard.
Open for the judge, so never assumed here (ARCHITECTURE.md section 19): how several trades on one day combine. Every
trades test has at most one trade per UTC day. The exact non-zero exit code is open too: only "non-zero" is checked.
Days used are read from the guard's own allowed list (guard_v8 LIST, ALLOWED_DAYS.parquet: coin, day), so every
coin-day given is allowed unless the test plants a disallowed one.
quantstats max_drawdown builds prices from the first return (no start at 1.0) and win_rate drops zero days, so the
plain-formula checks use series whose first day is a gain and that hold no zero day; the quantstats checks hold for all.
The receipt is looked for anywhere under OUT as receipt_*.parquet (the receipt tool names it).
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
import quantstats as qs
from hypothesis import HealthCheck, given, settings
from hypothesis import strategies as st

HOME = pathlib.Path(__file__).resolve().parent.parent
SCRIPT = HOME / "src" / "perf_report.py"
METRICS = ["sharpe", "max_drawdown", "win_rate", "worst_day", "worst_week"]  # answers.toml output_row, D4 order
METRIC_COLUMNS = ["metric", "value", "n_days"]
MONTHLY_COLUMNS = ["year", "month", "ret"]
RECEIPT_FIELDS = ["tool", "tool_fp", "check", "input_fp", "pass_line", "pass_line_utc", "started_utc", "result",
                  "n_cases", "n_pass", "n_fail", "run_s", "written_utc"]
R11_LIMIT_S = 300.0  # testlab/keeper/RULES.md R11: seconds; over 5 minutes means redesign
TOL = 1e-9
GUARD_DIR = pathlib.Path("${HOME_DIR}/volat_release/TestLab/day_guard/current/src"
                         "")
ALLOWED_LIST = GUARD_DIR / "ALLOWED_DAYS.parquet"  # guard_v8.py LIST: the one allowed list (coin, day)
REAL_GUARD = GUARD_DIR / "guard_v9g.py"  # given to the tool by --guard (lab ruling perf_report_1)
PLANTED_GUARD = '''"""planted guard for perf_report tests: the real guards' names, the allowed list given."""
import os
LIST = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ALLOWED_DAYS.parquet")
ALLOWED_CD = frozenset(tuple(x) for x in {allowed})
ALLOWED = frozenset(d for _, d in ALLOWED_CD)
COINS = frozenset(c for c, _ in ALLOWED_CD)


class NotAllowedDay(Exception):
    pass


def _day(d):
    s = str(d)[:10].replace("-", "")
    return f"{{s[:4]}}-{{s[4:6]}}-{{s[6:8]}}"


def check(d, what="", coin=None):
    dd = _day(d)
    if dd not in ALLOWED or (coin is not None and (str(coin), dd) not in ALLOWED_CD):
        raise NotAllowedDay("REFUSED: a coin-day that is not allowed (planted guard)")
    return dd


def open_table(coin, day, layer="SIZESPEED", columns=None, filters=None, root=None):
    check(day, layer, coin)
    import pandas as pd
    return pd.DataFrame()


def open_numbers(p, coin, day, columns=None):
    check(day, "numbers", coin)
    import pandas as pd
    return pd.DataFrame()


def prices(coin, t_from, t_to, pxd=None):
    import datetime
    for t in range(int(t_from) + 1, int(t_to) + 1, 3600):
        check(datetime.datetime.fromtimestamp(t - 1, datetime.timezone.utc).strftime("%Y-%m-%d"), "prices", coin)
    return [], []
'''
MONTH_NAMES = ["JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"]


def lab_root():
    """The first folder above the tests that holds testlab/tools/receipt (never a fixed depth: the notebook)."""
    for p in HOME.parents:
        if (p / "testlab" / "tools" / "receipt").is_dir():
            return p
    return HOME.parents[2]


LAB = lab_root()
REAL_CUT = LAB / "testlab" / "real_cases" / "cuts" / "CUT_SOL_20251014.parquet"  # a real cut made through guard_v9g


def allowed():
    rows = pq.ParquetFile(ALLOWED_LIST).read(columns=["coin", "day"]).to_pylist()
    cd = {(str(r["coin"]), str(r["day"])[:10]) for r in rows}
    days = sorted({d for _, d in cd})
    coins = sorted({c for c, _ in cd})
    return cd, days, coins


ALLOWED_CD, ALLOWED_DAYS, COINS = allowed()


def planted_guard(folder, allowed_cd):
    """A planted guard folder: guard_v9g.py and guard_v8.py with the real names, and its own ALLOWED_DAYS.parquet."""
    folder.mkdir(parents=True, exist_ok=True)
    text = PLANTED_GUARD.format(allowed=repr(sorted(allowed_cd)))
    (folder / "guard_v9g.py").write_text(text)
    (folder / "guard_v8.py").write_text(text)
    cd = sorted(allowed_cd)
    pq.write_table(pa.table({"coin": pa.array([c for c, _ in cd], type=pa.string()),
                             "day": pa.array([d for _, d in cd], type=pa.string())}), folder / "ALLOWED_DAYS.parquet")
    return folder / "guard_v9g.py"


def as_date(s):
    return datetime.date.fromisoformat(s)


def days_all_coins(n, spread=True):
    """n allowed days on which every coin is allowed, spread over the list so several months are covered."""
    ok = [d for d in ALLOWED_DAYS if all((c, d) in ALLOWED_CD for c in COINS)]
    assert len(ok) >= n, (len(ok), n)
    if not spread:
        return ok[:n]
    idx = np.linspace(0, len(ok) - 1, n).round().astype(int)
    out = sorted({ok[i] for i in idx})
    i = 0
    while len(out) < n:
        if ok[i] not in out:
            out.append(ok[i])
        i += 1
    return sorted(out)


def disallowed_day():
    """A day inside Oct 2025 - Mar 2026 that is not in the allowed list."""
    d = as_date("2025-10-01")
    while d <= as_date("2026-03-31"):
        if d.isoformat() not in ALLOWED_DAYS:
            return d.isoformat()
        d += datetime.timedelta(days=1)
    raise AssertionError("no disallowed day in Oct 2025 - Mar 2026")


def ts(day, hh=12, mm=0):
    return datetime.datetime.fromisoformat(f"{day}T{hh:02d}:{mm:02d}:00").replace(tzinfo=datetime.timezone.utc)


def write_daily(path, days, rets, time_col="day", ret_col="r", extra=None):
    cols = {time_col: pa.array([as_date(d) for d in days], type=pa.date32()),
            ret_col: pa.array(rets, type=pa.float64())}
    if extra:
        cols.update(extra)
    pq.write_table(pa.table(cols), path)


def write_trades(path, times, rets, coins, time_col="entry_t", ret_col="ret", coin_col="coin", extra=None):
    cols = {time_col: pa.array(times, type=pa.timestamp("us", tz="UTC")),
            ret_col: pa.array(rets, type=pa.float64()),
            coin_col: pa.array(coins, type=pa.string())}
    if extra:
        cols.update(extra)
    pq.write_table(pa.table(cols), path)


class Case:
    """One temp folder: in/table.parquet and out/."""

    def __init__(self):
        self.dir = pathlib.Path(tempfile.mkdtemp(prefix="perf_report_case_"))
        (self.dir / "in").mkdir()
        self.table = self.dir / "in" / "table.parquet"
        self.out = self.dir / "out"
        self.out.mkdir()

    def run(self, kind, time_col, ret_col, coin_col=None, gross=False, cost=None, extra_args=(), guard=None,
            round_trip=None, round_trip_coin=()):
        args = ["--input", self.table, "--kind", kind, "--time", time_col, "--ret", ret_col]
        if coin_col:
            args += ["--coin", coin_col]
        args += ["--guard", guard or REAL_GUARD]
        if gross:
            args += ["--gross"]
            if round_trip is not None:
                args += ["--round-trip", round_trip]
            for x in round_trip_coin:
                args += ["--round-trip-coin", x]
        if cost:
            args += ["--cost-buy", cost[0], "--cost-sell", cost[1]]
        args += ["--out", self.out, *extra_args]
        return subprocess.run([sys.executable, "-B", str(SCRIPT), *map(str, args)], capture_output=True, text=True,
                              timeout=600, cwd=str(LAB))

    def metrics(self):
        tab = pq.ParquetFile(self.out / "metrics.parquet").read()
        assert tab.column_names == METRIC_COLUMNS
        rows = tab.to_pylist()
        assert [r["metric"] for r in rows] == METRICS
        return {r["metric"]: r for r in rows}

    def monthly(self):
        tab = pq.ParquetFile(self.out / "monthly.parquet").read()
        assert tab.column_names == MONTHLY_COLUMNS
        return {(int(r["year"]), int(r["month"])): r["ret"] for r in tab.to_pylist()}

    def receipt(self):
        found = sorted(self.out.rglob("receipt_*.parquet"))
        assert len(found) == 1, found
        rows = pq.ParquetFile(found[0]).read().to_pylist()
        assert len(rows) == 1
        assert list(rows[0].keys()) == RECEIPT_FIELDS
        return rows[0]

    def done(self):
        shutil.rmtree(self.dir, ignore_errors=True)


def qs_series(days, rets):
    """The daily series built apart from the tool: one value per UTC day, a date index."""
    return pd.Series(np.asarray(rets, dtype=float), index=pd.DatetimeIndex([pd.Timestamp(d) for d in days]))


def month_cell(mr, year, month):
    """One cell of quantstats monthly_returns: its year index is text in this version, its columns JAN..DEC."""
    row = next(ix for ix in mr.index if str(ix)[:4] == str(year))
    col = next(cx for cx in mr.columns if str(cx).upper()[:3] == MONTH_NAMES[month - 1])
    return float(mr.loc[row, col])


def qs_expected(days, rets):
    s = qs_series(days, rets)
    m = {"sharpe": qs.stats.sharpe(s, rf=0.0, periods=365, annualize=True),  # decisions.toml quantstats settings
         "max_drawdown": qs.stats.max_drawdown(s),
         "win_rate": qs.stats.win_rate(s),
         "worst_day": qs.stats.worst(s),
         "worst_week": qs.stats.worst(s, aggregate="week")}  # decisions.toml: worst with aggregate week
    mr = qs.stats.monthly_returns(s)
    covered = sorted({(pd.Timestamp(d).year, pd.Timestamp(d).month) for d in days})
    monthly = {(y, mo): month_cell(mr, y, mo) for y, mo in covered}
    return {k: float(v) for k, v in m.items()}, monthly


def close(a, b, tol=TOL):
    if a is None or b is None:
        return a is None and b is None
    if a == b:  # equal, infinities included (quantstats sharpe of a flat series)
        return True
    if math.isnan(a) or math.isnan(b):
        return math.isnan(a) and math.isnan(b)
    return abs(a - b) <= tol * max(1.0, abs(b))


def check_against_quantstats(c, days, rets):
    exp, exp_m = qs_expected(days, rets)
    got = c.metrics()
    for k in METRICS:
        assert close(got[k]["value"], exp[k]), (k, got[k]["value"], exp[k])
        assert got[k]["n_days"] == len(days)
    got_m = c.monthly()
    assert sorted(got_m) == sorted(exp_m)
    for key, v in exp_m.items():
        assert close(got_m[key], v), (key, got_m[key], v)
    return got, got_m


def refused(c, r):
    assert r.returncode != 0
    assert not (c.out / "metrics.parquet").exists()
    assert not (c.out / "monthly.parquet").exists()
    rec = c.receipt()
    assert rec["result"] == "FAIL"
    assert rec["check"] == "perf_report"


# ---------------------------------------------------------------- known answers


def test_known_daily_series_hand_worked_c1_c2_c3_c4_c7_c12():
    """C1-C4 C7 C12: five allowed days over two months, metrics worked by hand from plain formulas."""
    d = days_all_coins(40, spread=False)
    m1 = [x for x in d if x[:7] == d[0][:7]][:3]
    m2 = [x for x in d if x[:7] > d[0][:7]][:2]
    days = m1 + m2
    assert len(days) == 5 and m1[0][:7] != m2[0][:7]
    rets = [0.10, -0.20, 0.05, 0.10, -0.10]
    exp, exp_m = qs_expected(days, rets)  # the hand values below are what quantstats itself gives (TL01)
    assert close(exp["max_drawdown"], 0.88 / 1.1 - 1, 1e-9) and close(exp["win_rate"], 3 / 5)
    assert close(exp["worst_day"], -0.20) and len(exp_m) == 2
    c = Case()
    try:
        write_daily(c.table, days, rets)
        r = c.run("daily", "day", "r")
        assert r.returncode == 0, r.stderr
        got = c.metrics()
        a = np.array(rets)
        assert close(got["sharpe"]["value"], a.mean() / a.std(ddof=1) * math.sqrt(365), 1e-9)
        assert close(got["max_drawdown"]["value"], 0.88 / 1.1 - 1, 1e-9)  # wealth 1.1 then 0.88: -20%
        assert close(got["win_rate"]["value"], 3 / 5)
        assert close(got["worst_day"]["value"], -0.20)
        assert all(got[k]["n_days"] == 5 for k in METRICS)
        mon = c.monthly()
        y1, mo1 = int(m1[0][:4]), int(m1[0][5:7])
        y2, mo2 = int(m2[0][:4]), int(m2[0][5:7])
        assert sorted(mon) == sorted({(y1, mo1), (y2, mo2)})
        assert close(mon[(y1, mo1)], 1.10 * 0.80 * 1.05 - 1, 1e-9)  # monthly_returns compounds by default
        assert close(mon[(y2, mo2)], 1.10 * 0.90 - 1, 1e-9)
        check_against_quantstats(c, days, rets)
        rec = c.receipt()
        assert rec["check"] == "perf_report" and rec["tool"] == "perf_report"
        assert rec["result"] == "PASS"
        assert rec["n_cases"] == 5 and rec["n_pass"] == 3 and rec["n_fail"] == 2
    finally:
        c.done()


def test_known_worst_week_is_calendar_week_not_rolling_c3():
    """C3: two weeks of quantstats calendar weeks; a rolling 7-day window across them would find a worse value."""
    d = days_all_coins(len(ALLOWED_DAYS) if ALLOWED_DAYS else 1, spread=False)
    pick = None
    for i in range(len(d)):
        a = pd.Timestamp(d[i])
        if a.day_of_week != 4:  # a Friday, with the next Monday also allowed
            continue
        mon = (a + pd.Timedelta(days=3)).date().isoformat()
        if mon in d:
            pick = (d[i], mon)
            break
    assert pick, "no allowed Friday followed by an allowed Monday"
    days = list(pick)
    rets = [-0.10, -0.10]
    assert close(qs_expected(days, rets)[0]["worst_week"], -0.10, 1e-9)  # quantstats' own weeks split them (TL01)
    c = Case()
    try:
        write_daily(c.table, days, rets)
        r = c.run("daily", "day", "r")
        assert r.returncode == 0, r.stderr
        got = c.metrics()
        assert close(got["worst_week"]["value"], -0.10, 1e-9)  # each its own week; a rolling window gives -0.19
        check_against_quantstats(c, days, rets)
    finally:
        c.done()


def test_known_trades_one_per_day_no_zero_days_c5():
    """C5: trades on four allowed days far apart; the series has exactly those four days, no zero days between."""
    days = days_all_coins(4)
    rets = [0.02, -0.01, 0.03, -0.04]
    coin = COINS[0]
    c = Case()
    try:
        write_trades(c.table, [ts(x, 13, 7) for x in days], rets, [coin] * 4)
        r = c.run("trades", "entry_t", "ret", coin_col="coin")
        assert r.returncode == 0, r.stderr
        got, _ = check_against_quantstats(c, days, rets)
        assert got["win_rate"]["value"] == 0.5  # 2 of 4 days; zero days added would lower it
        assert c.receipt()["n_cases"] == 4
    finally:
        c.done()


def test_known_trade_day_is_utc_entry_day_c5():
    """C5: a trade entered at 23:59:59 UTC counts on that day, one at 00:00:00 UTC on the next."""
    d = days_all_coins(len(ALLOWED_DAYS), spread=False)
    pair = next((d[i], d[i + 1]) for i in range(len(d) - 1)
                if as_date(d[i + 1]) - as_date(d[i]) == datetime.timedelta(days=1)
                and i + 2 < len(d) and as_date(d[i + 2]) - as_date(d[i + 1]) == datetime.timedelta(days=1))
    first, second = pair
    t1 = datetime.datetime.fromisoformat(f"{first}T23:59:59").replace(tzinfo=datetime.timezone.utc)
    t2 = datetime.datetime.fromisoformat(f"{second}T00:00:00").replace(tzinfo=datetime.timezone.utc)
    c = Case()
    try:
        write_trades(c.table, [t1, t2], [0.03, -0.01], [COINS[0]] * 2)
        r = c.run("trades", "entry_t", "ret", coin_col="coin")
        assert r.returncode == 0, r.stderr
        check_against_quantstats(c, [first, second], [0.03, -0.01])
        assert c.receipt()["n_cases"] == 2
    finally:
        c.done()


def test_known_gross_cost_hype_and_other_c6():
    """C6: the lab command --gross --round-trip-coin HYPE=0.0013 takes 0.0013 off a HYPE trade and the default 0.0017
    off any other coin; without --gross the return is as given."""
    assert "HYPE" in COINS
    other = next(x for x in COINS if x != "HYPE")
    days = days_all_coins(4)
    rets = [0.01, 0.02, -0.005, 0.004]
    coins = ["HYPE", other, "HYPE", other]
    net = [r - (0.0013 if k == "HYPE" else 0.0017) for r, k in zip(rets, coins)]
    a, b = Case(), Case()
    try:
        write_trades(a.table, [ts(x) for x in days], rets, coins)
        write_trades(b.table, [ts(x) for x in days], rets, coins)
        ra = a.run("trades", "entry_t", "ret", coin_col="coin", gross=True, round_trip_coin=["HYPE=0.0013"])
        rb = b.run("trades", "entry_t", "ret", coin_col="coin")
        assert ra.returncode == 0, ra.stderr
        assert rb.returncode == 0, rb.stderr
        ga, _ = check_against_quantstats(a, days, net)
        gb, _ = check_against_quantstats(b, days, rets)
        assert close(ga["worst_day"]["value"], -0.005 - 0.0013)
        assert close(gb["worst_day"]["value"], -0.005)
    finally:
        a.done()
        b.done()


def test_known_round_trip_coin_names_other_coins_c6():
    """C6 (lab ruling perf_report_1): the round trips come only from the arguments, no coin name in the code.
    --round-trip-coin names two coins that are not HYPE, given twice, and --round-trip sets the rest, HYPE included:
    HYPE then loses the --round-trip value, never 0.0013; a run with --gross alone takes the default 0.0017 off every
    coin, HYPE included."""
    assert "HYPE" in COINS
    x, y = [k for k in COINS if k != "HYPE"][:2]
    days = days_all_coins(6)
    rets = [0.01, 0.02, -0.005, 0.004, -0.012, 0.007]
    coins = ["HYPE", x, y, "HYPE", x, y]
    per = {x: 0.0009, y: 0.0031, "HYPE": 0.0021}
    net = [r - per[k] for r, k in zip(rets, coins)]
    net_default = [r - 0.0017 for r in rets]
    a, b = Case(), Case()
    try:
        write_trades(a.table, [ts(d) for d in days], rets, coins)
        write_trades(b.table, [ts(d) for d in days], rets, coins)
        ra = a.run("trades", "entry_t", "ret", coin_col="coin", gross=True, round_trip="0.0021",
                   round_trip_coin=[f"{x}=0.0009", f"{y}=0.0031"])
        rb = b.run("trades", "entry_t", "ret", coin_col="coin", gross=True)
        assert ra.returncode == 0, ra.stderr
        assert rb.returncode == 0, rb.stderr
        ga, _ = check_against_quantstats(a, days, net)
        check_against_quantstats(b, days, net_default)
        assert close(ga["worst_day"]["value"], -0.012 - 0.0009)
    finally:
        a.done()
        b.done()


def test_known_table_cost_columns_c6():
    """C6: --cost-buy and --cost-sell: (buy + sell) / 10000 dollars per 10k is taken off each trade."""
    days = days_all_coins(3)
    rets = [0.01, -0.02, 0.015]
    buy = [3.0, 5.0, 4.0]
    sell = [2.0, 7.0, 1.0]
    net = [r - (b + s) / 10000 for r, b, s in zip(rets, buy, sell)]
    c = Case()
    try:
        write_trades(c.table, [ts(x) for x in days], rets, [COINS[0]] * 3,
                     extra={"buy10k": pa.array(buy, type=pa.float64()), "sell10k": pa.array(sell, type=pa.float64())})
        r = c.run("trades", "entry_t", "ret", coin_col="coin", cost=("buy10k", "sell10k"))
        assert r.returncode == 0, r.stderr
        got, _ = check_against_quantstats(c, days, net)
        assert close(got["worst_day"]["value"], -0.02 - 12.0 / 10000)
    finally:
        c.done()


# ---------------------------------------------------------------- planted wrong inputs


def test_planted_missing_column_c10():
    """C10: a named column the table does not have is refused."""
    c = Case()
    try:
        write_daily(c.table, days_all_coins(3), [0.01, -0.01, 0.02])
        refused(c, c.run("daily", "day", "no_such_column"))
    finally:
        c.done()


def test_planted_empty_table_c10():
    """C10: a table with the named columns and no row is refused."""
    c = Case()
    try:
        write_daily(c.table, [], [])
        refused(c, c.run("daily", "day", "r"))
    finally:
        c.done()


def test_planted_disallowed_day_daily_c10():
    """C10: one day of the series that the guard does not allow stops the run."""
    days = days_all_coins(3) + [disallowed_day()]
    days = sorted(days)
    c = Case()
    try:
        write_daily(c.table, days, [0.01, -0.01, 0.02, 0.005])
        refused(c, c.run("daily", "day", "r"))
    finally:
        c.done()


def test_planted_disallowed_day_trades_c10():
    """C10: one trade on a disallowed day stops the run, though every other trade is on an allowed coin-day."""
    days = days_all_coins(3)
    bad = disallowed_day()
    c = Case()
    try:
        write_trades(c.table, [ts(x) for x in days] + [ts(bad)], [0.01, -0.01, 0.02, 0.005], [COINS[0]] * 4)
        refused(c, c.run("trades", "entry_t", "ret", coin_col="coin"))
    finally:
        c.done()


def test_planted_guard_from_argument_refuses_c10():
    """C10 (lab ruling perf_report_1): the coin-days are judged by the guard at --guard, never by a path in the code.
    A planted guard allows every real coin-day but one real allowed day: a trade on that day is refused under the
    planted guard, and the same table without that trade passes under it."""
    days = days_all_coins(4)
    coin = COINS[0]
    drop = days[1]
    planted_cd = {cd for cd in ALLOWED_CD if cd[1] != drop}
    assert (coin, drop) in ALLOWED_CD and (coin, drop) not in planted_cd
    a, b = Case(), Case()
    try:
        guard = planted_guard(a.dir / "guard", planted_cd)
        write_trades(a.table, [ts(x) for x in days], [0.01, -0.01, 0.02, 0.005], [coin] * 4)
        refused(a, a.run("trades", "entry_t", "ret", coin_col="coin", guard=guard))
        kept = [x for x in days if x != drop]
        write_trades(b.table, [ts(x) for x in kept], [0.01, 0.02, 0.005], [coin] * 3)
        rb = b.run("trades", "entry_t", "ret", coin_col="coin", guard=guard)
        assert rb.returncode == 0, rb.stderr
        check_against_quantstats(b, kept, [0.01, 0.02, 0.005])
    finally:
        a.done()
        b.done()


def test_planted_day_outside_allowed_months_c10():
    """C10: a day in April 2026 (outside Oct 2025 - Mar 2026, before the cut-off) is not allowed."""
    days = days_all_coins(3) + ["2026-04-15"]
    assert "2026-04-15" not in ALLOWED_DAYS
    c = Case()
    try:
        write_daily(c.table, days, [0.01, -0.01, 0.02, 0.005])
        refused(c, c.run("daily", "day", "r"))
    finally:
        c.done()


def test_planted_input_unchanged_and_no_html_c9_c11():
    """C9 C11: the table keeps its bytes, nothing new appears beside it, and no HTML is written anywhere under OUT."""
    c = Case()
    try:
        write_daily(c.table, days_all_coins(6), [0.01, -0.01, 0.02, 0.005, -0.003, 0.004])
        before = c.table.read_bytes()
        r = c.run("daily", "day", "r")
        assert r.returncode == 0, r.stderr
        assert c.table.read_bytes() == before
        assert sorted(x.name for x in c.table.parent.iterdir()) == ["table.parquet"]
        assert sorted(x.name for x in c.dir.iterdir()) == ["in", "out"]
        names = [x.name.lower() for x in c.out.rglob("*") if x.is_file()]
        assert not [x for x in names if x.endswith((".html", ".htm"))]
        assert "metrics.parquet" in names and "monthly.parquet" in names
    finally:
        c.done()


def test_planted_unnamed_columns_not_read_c8():
    """C8: columns the caller does not name are never read: a broken-looking extra column changes nothing."""
    days = days_all_coins(4)
    rets = [0.01, -0.02, 0.03, 0.01]
    a, b = Case(), Case()
    try:
        write_daily(a.table, days, rets)
        write_daily(b.table, days, rets, extra={
            "ret": pa.array([None, None, None, None], type=pa.float64()),
            "day_utc": pa.array(["x", "y", "z", "w"], type=pa.string()),
            "cost_buy": pa.array([1e9] * 4, type=pa.float64())})
        ra = a.run("daily", "day", "r")
        rb = b.run("daily", "day", "r")
        assert ra.returncode == 0, ra.stderr
        assert rb.returncode == 0, rb.stderr
        assert a.metrics() == b.metrics()
        assert a.monthly() == b.monthly()
    finally:
        a.done()
        b.done()


# ---------------------------------------------------------------- cut-off


def test_cutoff_row_on_1_june_2026_refused_c10():
    """C10: a row dated 1 Jun 2026 stops the run, with no metrics or monthly file."""
    c = Case()
    try:
        write_daily(c.table, days_all_coins(3) + ["2026-06-01"], [0.01, -0.01, 0.02, 0.005])
        refused(c, c.run("daily", "day", "r"))
    finally:
        c.done()


def test_cutoff_trade_after_june_2026_refused_c10():
    """C10: one trade entered after 1 Jun 2026 stops the run."""
    days = days_all_coins(3)
    c = Case()
    try:
        write_trades(c.table, [ts(x) for x in days] + [ts("2026-07-03", 0, 1)], [0.01, -0.01, 0.02, 0.005],
                     [COINS[0]] * 4)
        refused(c, c.run("trades", "entry_t", "ret", coin_col="coin"))
    finally:
        c.done()


def test_cutoff_last_minute_before_june_still_not_allowed_day_c10():
    """C10: 31 May 2026 23:59 is before the cut-off but not an allowed day: refused all the same."""
    c = Case()
    try:
        t = datetime.datetime(2026, 5, 31, 23, 59, tzinfo=datetime.timezone.utc)
        write_trades(c.table, [ts(x) for x in days_all_coins(2)] + [t], [0.01, -0.01, 0.02], [COINS[0]] * 3)
        refused(c, c.run("trades", "entry_t", "ret", coin_col="coin"))
    finally:
        c.done()


# ---------------------------------------------------------------- properties (hypothesis)

RETS = st.floats(min_value=-0.2, max_value=0.2, allow_nan=False, allow_infinity=False)


@settings(max_examples=12, deadline=None, suppress_health_check=[HealthCheck.too_slow])
@given(data=st.data(), n=st.integers(min_value=3, max_value=25))
def test_property_daily_equals_quantstats_c1_c3_c4_c7(data, n):
    """C1 C3 C4 C7: for any daily series on allowed days, every metric and month equals a direct quantstats call;
    win_rate in [0, 1], max_drawdown and worst_week at most 0 when a loss is present, worst_day the minimum."""
    pool = days_all_coins(len(ALLOWED_DAYS), spread=False)
    days = sorted(data.draw(st.lists(st.sampled_from(pool), min_size=n, max_size=n, unique=True)))
    rets = data.draw(st.lists(RETS, min_size=n, max_size=n))
    qs_expected(days, rets)  # the recount itself runs on any drawn series
    c = Case()
    try:
        write_daily(c.table, days, rets)
        r = c.run("daily", "day", "r")
        assert r.returncode == 0, r.stderr
        got, _ = check_against_quantstats(c, days, rets)
        assert 0.0 <= got["win_rate"]["value"] <= 1.0 or math.isnan(got["win_rate"]["value"])
        assert got["max_drawdown"]["value"] <= 0.0 + TOL
        assert close(got["worst_day"]["value"], min(rets))
        rec = c.receipt()
        assert rec["n_cases"] == n
        assert rec["n_pass"] == sum(1 for x in rets if x > 0)
        assert rec["n_fail"] == n - rec["n_pass"]
    finally:
        c.done()


NAMES = st.text(alphabet="abcdefghijklmnopqrstuvwxyz_", min_size=1, max_size=12)


@settings(max_examples=8, deadline=None, suppress_health_check=[HealthCheck.too_slow])
@given(names=st.lists(NAMES, min_size=3, max_size=3, unique=True), coin=st.sampled_from(COINS),
       seed=st.integers(0, 10_000))
def test_property_any_column_names_any_coin_c5_c8(names, coin, seed):
    """C5 C8: any caller column names and any allowed coin give the same answer as a direct quantstats call."""
    rng = np.random.default_rng(seed)
    days = days_all_coins(6)
    rets = [float(x) for x in np.round(rng.normal(0.0, 0.02, 6), 6)]
    tcol, rcol, ccol = names
    c = Case()
    try:
        write_trades(c.table, [ts(x, 9, 30) for x in days], rets, [coin] * 6, time_col=tcol, ret_col=rcol,
                     coin_col=ccol)
        r = c.run("trades", tcol, rcol, coin_col=ccol)
        assert r.returncode == 0, r.stderr
        check_against_quantstats(c, days, rets)
    finally:
        c.done()


@settings(max_examples=6, deadline=None, suppress_health_check=[HealthCheck.too_slow])
@given(seed=st.integers(0, 10_000))
def test_property_row_order_and_rerun_same_c1_c5(seed):
    """C1 C5: shuffling the trade rows and running again give the same metrics and months."""
    rng = np.random.default_rng(seed)
    days = days_all_coins(8)
    rets = [float(x) for x in np.round(rng.normal(0.001, 0.02, 8), 6)]
    perm = rng.permutation(8)
    a, b = Case(), Case()
    try:
        write_trades(a.table, [ts(x) for x in days], rets, [COINS[0]] * 8)
        write_trades(b.table, [ts(days[i]) for i in perm], [rets[i] for i in perm], [COINS[0]] * 8)
        assert a.run("trades", "entry_t", "ret", coin_col="coin").returncode == 0
        first = (a.metrics(), a.monthly())
        shutil.rmtree(a.out)
        a.out.mkdir()
        assert a.run("trades", "entry_t", "ret", coin_col="coin").returncode == 0
        assert (a.metrics(), a.monthly()) == first
        assert b.run("trades", "entry_t", "ret", coin_col="coin").returncode == 0
        assert (b.metrics(), b.monthly()) == first
    finally:
        a.done()
        b.done()


# ---------------------------------------------------------------- recount by separate code


def plain_recount(rets, days):
    """Plain formulas, no quantstats: sharpe, drawdown from the wealth path started at the first day, share of days
    above 0 (no zero days in the series), worst day, monthly compounded."""
    a = np.asarray(rets, dtype=float)
    wealth = np.cumprod(1 + a)
    dd = float((wealth / np.maximum.accumulate(wealth) - 1).min())
    months = {}
    for d, r in zip(days, rets):
        key = (int(d[:4]), int(d[5:7]))
        months[key] = months.get(key, 1.0) * (1 + r)
    return {"sharpe": float(a.mean() / a.std(ddof=1) * math.sqrt(365)), "max_drawdown": dd,
            "win_rate": float((a > 0).mean()), "worst_day": float(a.min())}, {k: v - 1 for k, v in months.items()}


def test_recount_plain_formulas_on_seeded_series_c1_c2_c4_c7():
    """C1 C2 C4 C7: plain formulas worked in this file give the tool's sharpe, max_drawdown, win_rate, worst_day and
    every month (first day a gain, no zero day: see the module text)."""
    rng = np.random.default_rng(20261208)
    for n in (12, 30):
        days = days_all_coins(n)
        rets = [float(x) for x in np.round(rng.normal(0.002, 0.03, n), 6)]
        rets[0] = abs(rets[0]) + 0.001
        rets = [x if x != 0 else 0.0005 for x in rets]
        qe, qm = qs_expected(days, rets)  # the plain formulas agree with quantstats on this series (TL01)
        pe, pm = plain_recount(rets, days)
        assert all(close(qe[k], v, 1e-9) for k, v in pe.items()), (qe, pe)
        assert sorted(qm) == sorted(pm) and all(close(qm[k], v, 1e-9) for k, v in pm.items())
        c = Case()
        try:
            write_daily(c.table, days, rets)
            r = c.run("daily", "day", "r")
            assert r.returncode == 0, r.stderr
            got = c.metrics()
            exp, exp_m = plain_recount(rets, days)
            for k, v in exp.items():
                assert close(got[k]["value"], v, 1e-9), (k, got[k]["value"], v)
            mon = c.monthly()
            assert sorted(mon) == sorted(exp_m)
            for k, v in exp_m.items():
                assert close(mon[k], v, 1e-9)
        finally:
            c.done()


# ---------------------------------------------------------------- speed


def test_speed_all_allowed_days_under_r11():
    """R11: one run on a trade table with one trade on each allowed day finishes inside the rule's limit."""
    days = days_all_coins(len(ALLOWED_DAYS), spread=False)
    rng = np.random.default_rng(3)
    rets = [float(x) for x in rng.normal(0.0, 0.02, len(days))]
    c = Case()
    try:
        write_trades(c.table, [ts(x) for x in days], rets, [COINS[-1]] * len(days))
        t0 = time.monotonic()
        r = c.run("trades", "entry_t", "ret", coin_col="coin")
        secs = time.monotonic() - t0
        assert r.returncode == 0, r.stderr
        assert secs < R11_LIMIT_S
        assert c.receipt()["n_cases"] == len(days)
    finally:
        c.done()


# ---------------------------------------------------------------- real data


def real_minute_trades():
    """Paper trades a caller cuts from the real SOL cut (made through guard_v9g): each real minute is one trade entered
    at its minute_t (int64 unix seconds in the store, given to the tool as a UTC timestamp), its return the real
    move_1m_pct as a fraction. The cut is one coin-day, so every trade falls on one UTC day except a minute that starts
    exactly at 00:00, which by the UTC entry-day rule (C5) counts on that day."""
    pf = pq.ParquetFile(REAL_CUT)
    tab = pf.read(columns=["minute_t", "move_1m_pct"])
    t = np.asarray(tab.column("minute_t").to_numpy(zero_copy_only=False), dtype=np.int64)
    mv = np.asarray(tab.column("move_1m_pct").to_numpy(zero_copy_only=False), dtype=float)
    ok = np.isfinite(mv)
    return t[ok], mv[ok] / 100.0


def test_real_sol_cut_two_trades_c1_c5_c12():
    """C1 C5 C12 on the real cut: the real day's largest up-minute is a trade at its own time on the SOL coin-day, and
    its largest down-minute is a trade at the same time of day on the next allowed SOL day (a caller's replay; one
    trade per day, see the module text). Metrics equal quantstats on that series; the receipt counts two days.
    Minutes within two minutes of a day edge are left out, so the guard's edge rule never moves a trade's day."""
    t, mv = real_minute_trades()
    inner = np.array([(datetime.datetime.fromtimestamp(int(x) - 120, tz=datetime.timezone.utc).date()
                       == datetime.datetime.fromtimestamp(int(x) + 120, tz=datetime.timezone.utc).date())
                      for x in t])
    t, mv = t[inner], mv[inner]
    assert len(t) > 2 and mv.max() > 0 > mv.min()
    i_up, i_dn = int(np.argmax(mv)), int(np.argmin(mv))
    w_up = datetime.datetime.fromtimestamp(int(t[i_up]), tz=datetime.timezone.utc)
    w_dn = datetime.datetime.fromtimestamp(int(t[i_dn]), tz=datetime.timezone.utc)
    day = w_up.date().isoformat()
    assert ("SOL", day) in ALLOWED_CD
    nxt = next(d for d in ALLOWED_DAYS if d > day and ("SOL", d) in ALLOWED_CD)
    w_dn = w_dn.replace(year=int(nxt[:4]), month=int(nxt[5:7]), day=int(nxt[8:10]))
    days, rets = [day, nxt], [float(mv[i_up]), float(mv[i_dn])]
    qs_expected(days, rets)
    c = Case()
    try:
        write_trades(c.table, [w_up, w_dn], rets, ["SOL", "SOL"])
        r = c.run("trades", "entry_t", "ret", coin_col="coin")
        assert r.returncode == 0, r.stderr
        check_against_quantstats(c, days, rets)
        rec = c.receipt()
        assert rec["n_cases"] == 2 and rec["n_pass"] == 1 and rec["n_fail"] == 1
    finally:
        c.done()


def test_real_sol_cut_daily_with_gross_cost_c6_c7():
    """C6 C7 on the real cut: the real SOL day's minute moves, compounded, are that day's return; a second allowed day
    of the list carries the mirror move. With the lab command --gross --round-trip-coin HYPE=0.0013, 0.0017 comes off
    each day (SOL is not HYPE)."""
    t, mv = real_minute_trades()
    day = datetime.datetime.fromtimestamp(int(np.median(t)), tz=datetime.timezone.utc).date().isoformat()
    assert ("SOL", day) in ALLOWED_CD
    day_ret = float(np.prod(1 + mv) - 1)
    other = next(d for d in ALLOWED_DAYS if d > day and ("SOL", d) in ALLOWED_CD)
    days, rets = [day, other], [day_ret, -day_ret / 2]
    net = [x - 0.0017 for x in rets]
    qs_expected(days, net)
    c = Case()
    try:
        write_trades(c.table, [ts(x, 10) for x in days], rets, ["SOL", "SOL"])
        r = c.run("trades", "entry_t", "ret", coin_col="coin", gross=True, round_trip_coin=["HYPE=0.0013"])
        assert r.returncode == 0, r.stderr
        check_against_quantstats(c, days, net)
        assert c.receipt()["result"] == "PASS"
    finally:
        c.done()
