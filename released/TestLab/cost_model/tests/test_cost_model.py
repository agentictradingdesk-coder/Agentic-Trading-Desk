"""Tests for cost_model, written at T2 from SCOPE.md, answers.toml (contract and the J1 claims), decisions.toml and the
lab owner's ruling 1 (testlab/rulings/cost_model_1.md, read at the end of ASK.md), before the code.

ARCHITECTURE.md is the draft before ruling 1 (fractions, --book, --guard, half spread); where it differs these tests
follow answers.toml and decisions.toml, which carry the ruling.
Command (answers.toml): cost_model.py --trades T --cuts C1 [C2 ...] --taker-fee-pct F [--maker COL]
                        [--horizon N [--net-cost fixed|book]] --out OUT_DIR
The tool is run in-process through cost_model.main when it has one (so planted faults are seen at T3), else as the
command. Made-up cuts are the keeper's real cuts with a few values changed, so every column keeps its stored type.
"""
import contextlib
import datetime
import inspect
import io
import math
import pathlib
import random
import shutil
import subprocess
import sys
import tempfile
import time

import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq
from hypothesis import HealthCheck, given, settings
from hypothesis import strategies as st

HOME = pathlib.Path(__file__).resolve().parent.parent
SCRIPT = HOME / "src" / "cost_model.py"
UTC = datetime.timezone.utc
FEE = 0.045  # decisions: the ask gives no taker fee number, the caller gives it with --taker-fee-pct (test value)
MAKER = 0.030  # decisions: a maker row, ask line 1 "maker legs at 0.015%" x 2 legs (ruling cost_model_2 point 2)
FIXED = 0.17  # decisions: measured round trip, percent, owner choice 1
FIXED_HYPE = 0.13  # decisions: HYPE round trip, percent, owner choice 1
CUTOFF_T = 1780272000  # decisions: 1 Jun 2026 00:00Z, ruling 1 point 2
R11_LIMIT_S = 300.0  # testlab/keeper/RULES.md R11: over 5 minutes means redesign
TOL = 1e-12  # float sums in another order, not a claim threshold
TRADE_COLS = {"row", "minute_t", "coin", "side", "size_usd", "leg", "source", "fee_pct", "book_buy_bp", "book_sell_bp",
              "book_pct", "fixed_pct", "total_pct", "total_usd"}
SUMMARY_COLS = ["coin", "n_trades", "total_usd", "total_net_pct", "mean_net_pct", "n_net_above_0"]


def lab_root():
    """The first folder above the tests that holds testlab/real_cases/cuts (never a fixed depth: the notebook)."""
    for p in HOME.parents:
        if (p / "testlab" / "real_cases" / "cuts").is_dir():
            return p
    return HOME.parents[2]


LAB = lab_root()
CUTS = LAB / "testlab" / "real_cases" / "cuts"
SOL = CUTS / "CUT_SOL_20251014.parquet"  # ruling 1 point 4: real_sample
REAL_CUTS = [SOL, CUTS / "CUT_BTC_20251125.parquet", CUTS / "CUT_ETH_20260309.parquet",
             CUTS / "CUT_HYPE_20260101.parquet"]  # ruling 1 point 4: the generic test also runs on these
SOL_D0 = int(datetime.datetime(2025, 10, 14, tzinfo=UTC).timestamp())


def read(p):
    return pq.ParquetFile(p).read()


SOL_CUT = read(SOL)
COIN_TYPE = SOL_CUT.schema.field("coin").type


def with_col(tbl, name, values):
    i = tbl.schema.get_field_index(name)
    f = tbl.schema.field(name)
    return tbl.set_column(i, f, pa.array(values, type=f.type))


def shift_cut(tbl, delta):
    """The same cut with every minute moved by delta seconds; t follows minute_t, types kept."""
    secs = [v + delta for v in tbl.column("minute_t").to_pylist()]
    tbl = with_col(tbl, "minute_t", secs)
    if "t" in tbl.schema.names:
        f = tbl.schema.field("t")
        ts = pa.array(pd.to_datetime(secs, unit="s", utc=True)).cast(f.type)
        tbl = tbl.set_column(tbl.schema.get_field_index("t"), f, ts)
    return tbl


def trades_table(rows, maker=False):
    """rows: (minute_t, coin, side, size_usd[, maker]). Types per answers.toml input: int64, text, int8, float64, int8."""
    cols = {
        "minute_t": pa.array([r[0] for r in rows], type=pa.int64()),
        "coin": pa.array([r[1] for r in rows], type=pa.string()).cast(COIN_TYPE),
        "side": pa.array([r[2] for r in rows], type=pa.int8()),
        "size_usd": pa.array([float(r[3]) for r in rows], type=pa.float64()),
    }
    if maker:
        cols["is_maker"] = pa.array([r[4] for r in rows], type=pa.int8())
    return pa.table(cols)


class Case:
    def __init__(self, trades, cuts):
        self.dir = pathlib.Path(tempfile.mkdtemp(prefix="cost_model_case_"))
        (self.dir / "in").mkdir()
        self.trades = self.dir / "in" / "trades.parquet"
        pq.write_table(trades, self.trades)
        self.cuts = []
        for i, c in enumerate(cuts):
            if isinstance(c, pathlib.Path):
                self.cuts.append(c)
            else:
                p = self.dir / "in" / f"cut_{i}.parquet"
                pq.write_table(c, p)
                self.cuts.append(p)
        self.out = self.dir / "out"
        self.out.mkdir()
        self.err = ""

    def run(self, maker=False, horizon=None, net_cost=None, fee=FEE):
        argv = ["--trades", str(self.trades), "--cuts", *map(str, self.cuts), "--taker-fee-pct", str(fee)]
        # decisions: the lab's real command passes HYPE's measured round trip (ruling cost_model_5)
        argv += ["--fixed-pct-coin", f"HYPE={FIXED_HYPE}"]
        if maker:
            argv += ["--maker", "is_maker"]
        if horizon is not None:
            argv += ["--horizon", str(horizon)]
        if net_cost is not None:
            argv += ["--net-cost", net_cost]
        argv += ["--out", str(self.out)]
        return run_tool(argv, self)

    def rows(self):
        return read(self.out / "trades_cost.parquet").to_pylist()

    def table(self):
        return read(self.out / "trades_cost.parquet")

    def summary(self):
        return read(self.out / "coin_summary.parquet").to_pylist()

    def receipts(self):
        return [read(f).to_pylist()[0] for f in sorted(self.out.rglob("receipt*.parquet"))]

    def done(self):
        shutil.rmtree(self.dir, ignore_errors=True)


def run_tool(argv, case):
    """In-process through cost_model.main when it exists, else the command. Returns the exit code."""
    import cost_model  # the keeper's conftest puts src/ on the path

    main = getattr(cost_model, "main", None)
    if main is None:
        r = subprocess.run([sys.executable, "-B", str(SCRIPT), *argv], capture_output=True, text=True, timeout=900,
                           cwd=str(LAB))
        case.err = r.stdout + r.stderr
        return r.returncode
    buf = io.StringIO()
    old = sys.argv
    code = 0
    try:
        with contextlib.redirect_stderr(buf), contextlib.redirect_stdout(buf):
            if inspect.signature(main).parameters:
                got = main(argv)
            else:
                sys.argv = [str(SCRIPT), *argv]
                got = main()
            code = int(got or 0)
    except SystemExit as e:
        code = e.code if isinstance(e.code, int) else (0 if e.code is None else 1)
    finally:
        sys.argv = old
    case.err = buf.getvalue()
    return code


def refused(c, code):
    assert code != 0
    assert not (c.out / "trades_cost.parquet").exists()
    assert not (c.out / "coin_summary.parquet").exists()
    recs = c.receipts()
    assert recs and all(x["result"] == "FAIL" for x in recs)


def close(a, b):
    if a is None or b is None:
        return a is None and b is None
    return math.isclose(a, b, rel_tol=TOL, abs_tol=TOL)


# ---------------------------------------------------------------- separate recount (different code: pandas joins)


def recount(trades_df, cut_paths, horizon=None, net_cost="fixed", maker_col=None):
    """Per trade: source, total_pct, gross_pct, net_pct worked from the cuts with pandas, apart from the tool."""
    cut = pd.concat([pd.read_parquet(p, columns=["coin", "minute_t", "move_1m_pct", "cost_buy_10k", "cost_sell_10k"])
                     for p in cut_paths], ignore_index=True)
    cut["coin"] = cut["coin"].astype(str)
    book = {(c, int(m)): (b, s) for c, m, b, s in zip(cut["coin"], cut["minute_t"], cut["cost_buy_10k"],
                                                         cut["cost_sell_10k"])}
    move = {(c, int(m)): v for c, m, v in zip(cut["coin"], cut["minute_t"], cut["move_1m_pct"])}
    out = []
    for i, r in trades_df.reset_index(drop=True).iterrows():
        coin, m, side, size = str(r["coin"]), int(r["minute_t"]), int(r["side"]), float(r["size_usd"])
        fixed = FIXED_HYPE if coin == "HYPE" else FIXED
        b, s = book.get((coin, m), (None, None))
        known = b is not None and s is not None and not pd.isna(b) and not pd.isna(s)
        book_pct = (b + s) / 100 if known else None
        if maker_col and int(r[maker_col]) == 1:
            source, total = "maker", MAKER
        elif known:
            source, total = "book", FEE + book_pct
        else:
            source, total = "fixed", fixed
        gross = net = None
        if horizon:
            vals = [move.get((coin, m + 60 * k)) for k in range(1, horizon + 1)]
            if all(v is not None and not pd.isna(v) for v in vals):
                gross = side * sum(vals)
                if net_cost == "book":  # ruling cost_model_2 point 3: minus the row's total, null for fixed
                    net = gross - total if source != "fixed" else None
                else:
                    net = gross - fixed
        out.append(dict(i=i, coin=coin, source=source, total_pct=total, total_usd=total / 100 * size, gross=gross,
                        net=net))
    return out


def recount_summary(rc):
    by = {}
    for r in rc:
        s = by.setdefault(r["coin"], dict(n=0, usd=0.0, nets=[]))
        s["n"] += 1
        s["usd"] += r["total_usd"]
        if r["net"] is not None:
            s["nets"].append(r["net"])
    return by


def check_against(c, trades_df, rc, horizon):
    rows = c.rows()
    assert len(rows) == len(rc)
    for got, want in zip(rows, rc):
        assert got["coin"] == want["coin"]
        assert got["source"] == want["source"], (got, want)
        assert close(got["total_pct"], want["total_pct"]), (got, want)
        assert close(got["total_usd"], want["total_usd"]), (got, want)
        if horizon:
            assert close(got["gross_pct"], want["gross"]), (got, want)
            assert close(got["net_pct"], want["net"]), (got, want)
    summ = {s["coin"]: s for s in c.summary()}
    by = recount_summary(rc)
    assert set(summ) == set(by)
    for coin, s in by.items():
        assert summ[coin]["n_trades"] == s["n"]
        assert close(summ[coin]["total_usd"], s["usd"])
        if horizon and s["nets"]:
            assert close(summ[coin]["total_net_pct"], sum(s["nets"]))
            assert close(summ[coin]["mean_net_pct"], sum(s["nets"]) / len(s["nets"]))
            assert summ[coin]["n_net_above_0"] == sum(1 for v in s["nets"] if v > 0)


# ---------------------------------------------------------------- the known-answer cut (real SOL cut, values set)

M1, M2, M3 = SOL_D0 + 600, SOL_D0 + 1200, SOL_D0 + 1800


def known_cut():
    """SOL 2025-10-14 cut: at M1 buy 0.3 bp sell 0.5 bp, at M2 the buy line empty, the row of M3 removed (M3 - 60 kept),
    and the moves of M1+60..M1+180 set to 0.1, -0.05, 0.2."""
    tbl = SOL_CUT
    mins = tbl.column("minute_t").to_pylist()
    buy = tbl.column("cost_buy_10k").to_pylist()
    sell = tbl.column("cost_sell_10k").to_pylist()
    mv = tbl.column("move_1m_pct").to_pylist()
    at = {m: i for i, m in enumerate(mins)}
    buy[at[M1]], sell[at[M1]] = 0.3, 0.5
    buy[at[M2]], sell[at[M2]] = None, 0.4
    mv[at[M1 + 60]], mv[at[M1 + 120]], mv[at[M1 + 180]] = 0.1, -0.05, 0.2
    tbl = with_col(with_col(with_col(tbl, "cost_buy_10k", buy), "cost_sell_10k", sell), "move_1m_pct", mv)
    keep = pa.array([m != M3 for m in mins])
    return tbl.filter(keep)


KNOWN_TRADES = [
    (M1, "SOL", 1, 20000.0, 0),   # book: 0.045 + 0.008 = 0.053 percent, 10.6 dollars
    (M1, "SOL", -1, 5000.0, 0),   # book, the sum of both lines whatever the side: 0.053, 2.65 dollars
    (M2, "SOL", 1, 1000.0, 0),    # buy line empty: fixed 0.17, 1.7 dollars
    (M3, "SOL", 1, 1000.0, 0),    # own row missing, an older row exists: fixed 0.17, never the older row
    (M1, "HYPE", 1, 1000.0, 0),   # no HYPE cut: fixed 0.13, 1.3 dollars
    (M1, "SOL", 1, 4000.0, 1),    # maker: 0.015 per leg x 2 = 0.030, 1.2 dollars (ruling cost_model_2 point 2)
]


def test_known_parts_and_totals_hand_table():
    """Claims 1-5: each row's parts and total by hand (percent of notional; dollars = total_pct / 100 x size)."""
    c = Case(trades_table(KNOWN_TRADES, maker=True), [known_cut()])
    try:
        code = c.run(maker=True)
        assert code == 0, c.err
        rows = c.rows()
        assert len(rows) == 6
        assert TRADE_COLS <= set(rows[0])
        r0, r1, r2, r3, r4, r5 = rows
        assert (r0["leg"], r0["source"]) == ("taker", "book")
        assert close(r0["fee_pct"], FEE) and close(r0["book_buy_bp"], 0.3) and close(r0["book_sell_bp"], 0.5)
        assert close(r0["book_pct"], 0.008) and r0["fixed_pct"] is None
        assert close(r0["total_pct"], 0.053) and close(r0["total_usd"], 10.6)
        assert r1["source"] == "book" and close(r1["book_pct"], 0.008) and close(r1["total_usd"], 2.65)
        for r, fx, usd in ((r2, FIXED, 1.7), (r3, FIXED, 1.7), (r4, FIXED_HYPE, 1.3)):
            assert (r["leg"], r["source"]) == ("taker", "fixed"), r
            assert close(r["fixed_pct"], fx) and r["fee_pct"] is None and r["book_pct"] is None, r
            assert close(r["total_pct"], fx) and close(r["total_usd"], usd), r
        assert (r5["leg"], r5["source"]) == ("maker", "maker")
        assert close(r5["fee_pct"], MAKER) and r5["book_pct"] is None and r5["fixed_pct"] is None
        assert close(r5["total_pct"], MAKER) and close(r5["total_usd"], 1.2)
    finally:
        c.done()


def test_known_types_and_input_columns_kept():
    """Claim 1: row int64 in input order, minute_t int64 seconds, side int8, size_usd float64, as in the input."""
    c = Case(trades_table(KNOWN_TRADES, maker=True), [known_cut()])
    try:
        assert c.run(maker=True) == 0, c.err
        t = c.table()
        sch = t.schema
        assert sch.field("row").type == pa.int64()
        assert sch.field("minute_t").type == pa.int64()
        assert sch.field("side").type == pa.int8()
        assert sch.field("size_usd").type == pa.float64()
        for name in ("fee_pct", "book_pct", "fixed_pct", "total_pct", "total_usd", "book_buy_bp", "book_sell_bp"):
            assert sch.field(name).type == pa.float64(), name
        rows = t.to_pylist()
        nums = [r["row"] for r in rows]
        assert nums == list(range(nums[0], nums[0] + 6))
        assert [(r["minute_t"], r["coin"], r["side"], r["size_usd"]) for r in rows] == \
            [(m, cn, s, z) for m, cn, s, z, _ in KNOWN_TRADES]
    finally:
        c.done()


def test_known_horizon_gross_and_net():
    """Claim 6: gross = side x sum of the next 3 moves = +-0.25; net = gross - 0.17, or with --net-cost book gross minus
    the row's total_pct, taker fee + book lines (ruling cost_model_2 point 3)."""
    trades = trades_table([(M1, "SOL", 1, 1000.0), (M1, "SOL", -1, 1000.0), (M2, "SOL", 1, 1000.0)])
    c = Case(trades, [known_cut()])
    try:
        assert c.run(horizon=3) == 0, c.err
        r0, r1, r2 = c.rows()
        assert close(r0["gross_pct"], 0.25) and close(r0["net_pct"], 0.25 - FIXED)
        assert close(r1["gross_pct"], -0.25) and close(r1["net_pct"], -0.25 - FIXED)
        assert r2["net_pct"] is not None
    finally:
        c.done()
    c = Case(trades, [known_cut()])
    try:
        assert c.run(horizon=3, net_cost="book") == 0, c.err
        r0, r1, r2 = c.rows()
        assert close(r0["net_pct"], 0.25 - (FEE + 0.008)) and close(r1["net_pct"], -0.25 - (FEE + 0.008))
        assert r2["net_pct"] is None  # ruling cost_model_2 point 3: null when the row's source is fixed
    finally:
        c.done()


def test_known_summary_per_coin():
    """Claim 7: one row per coin sorted by coin; usd sums of its rows; with no --horizon the nets are null and 0."""
    c = Case(trades_table(KNOWN_TRADES, maker=True), [known_cut()])
    try:
        assert c.run(maker=True) == 0, c.err
        s = c.summary()
        assert [x["coin"] for x in s] == ["HYPE", "SOL"]
        assert list(s[0].keys())[:1] == ["coin"] and set(SUMMARY_COLS) <= set(s[0])
        hype, sol = s
        assert hype["n_trades"] == 1 and close(hype["total_usd"], 1.3)
        assert sol["n_trades"] == 5 and close(sol["total_usd"], 10.6 + 2.65 + 1.7 + 1.7 + 1.2)
        for x in s:
            assert x["total_net_pct"] is None and x["mean_net_pct"] is None and x["n_net_above_0"] == 0
    finally:
        c.done()


def test_known_summary_nets_with_horizon():
    """Claim 7 with --horizon 3: total net, mean net and the count net above 0 from the rows."""
    trades = trades_table([(M1, "SOL", 1, 1000.0), (M1, "SOL", -1, 1000.0), (M1, "SOL", 1, 500.0)])
    c = Case(trades, [known_cut()])
    try:
        assert c.run(horizon=3) == 0, c.err
        (sol,) = c.summary()
        nets = [0.25 - FIXED, -0.25 - FIXED, 0.25 - FIXED]
        assert sol["n_trades"] == 3
        assert close(sol["total_net_pct"], sum(nets)) and close(sol["mean_net_pct"], sum(nets) / 3)
        assert sol["n_net_above_0"] == 2
    finally:
        c.done()


def test_known_zero_trades():
    """Claim 9: zero trades write both tables with zero rows and their columns."""
    c = Case(trades_table([]), [SOL])
    try:
        assert c.run() == 0, c.err
        t = c.table()
        assert t.num_rows == 0 and TRADE_COLS <= set(t.schema.names)
        s = read(c.out / "coin_summary.parquet")
        assert s.num_rows == 0 and set(SUMMARY_COLS) <= set(s.schema.names)
    finally:
        c.done()


def test_known_receipt_counts():
    """Claim 10: n_cases = trades, n_pass = trades given a total_pct, n_fail the rest; PASS."""
    c = Case(trades_table(KNOWN_TRADES, maker=True), [known_cut()])
    try:
        assert c.run(maker=True) == 0, c.err
        (rec,) = c.receipts()
        assert rec["tool"] == "cost_model" and rec["result"] == "PASS"
        assert (rec["n_cases"], rec["n_pass"], rec["n_fail"]) == (6, 6, 0)
    finally:
        c.done()


def test_known_inputs_only_read():
    """answers.toml input: both inputs are only read, never changed."""
    c = Case(trades_table(KNOWN_TRADES, maker=True), [known_cut()])
    try:
        before = [p.read_bytes() for p in [c.trades, *c.cuts]]
        assert c.run(maker=True) == 0, c.err
        assert [p.read_bytes() for p in [c.trades, *c.cuts]] == before
    finally:
        c.done()


# ---------------------------------------------------------------- planted wrong inputs and the cut-off


def test_planted_trade_after_cutoff_refused():
    """Claim 8: a trade at a minute on or after 1780272000 stops the run, names the minute, no tables, FAIL receipt;
    the same run without that trade succeeds (control)."""
    good = [(M1, "SOL", 1, 1000.0)]
    c = Case(trades_table(good), [SOL])
    try:
        assert c.run() == 0, c.err
    finally:
        c.done()
    c = Case(trades_table(good + [(CUTOFF_T + 3600, "SOL", 1, 1000.0)]), [SOL])
    try:
        code = c.run()
        refused(c, code)
        assert str(CUTOFF_T + 3600) in c.err or "2026-06-01" in c.err, c.err
    finally:
        c.done()


def test_planted_cut_after_cutoff_refused():
    """Claim 8: a cut holding minutes on or after 1 Jun 2026 is refused even when no trade falls in it."""
    late = shift_cut(SOL_CUT, CUTOFF_T - SOL_D0)  # first minute 1780272060
    c = Case(trades_table([(M1, "SOL", 1, 1000.0)]), [SOL, late])
    try:
        code = c.run()
        refused(c, code)
        assert str(CUTOFF_T + 60) in c.err or "2026-06-01" in c.err, c.err
    finally:
        c.done()


def test_cutoff_exact_minute_refused_one_before_kept():
    """Claim 8 at the edge: minute_t 1780272000 is refused; 1780271940 (31 May 23:59Z) is a fixed-cost trade."""
    c = Case(trades_table([(CUTOFF_T - 60, "SOL", 1, 1000.0)]), [SOL])
    try:
        assert c.run() == 0, c.err
        (r,) = c.rows()
        assert r["source"] == "fixed" and close(r["total_pct"], FIXED)
    finally:
        c.done()
    c = Case(trades_table([(CUTOFF_T, "SOL", 1, 1000.0)]), [SOL])
    try:
        code = c.run()
        refused(c, code)
        assert str(CUTOFF_T) in c.err or "2026-06-01" in c.err, c.err
    finally:
        c.done()


def test_planted_no_older_minute_used():
    """decisions: the trade's own minute only; with its row removed the trade is fixed although M3 - 60 has lines."""
    cut = known_cut()
    mins = cut.column("minute_t").to_pylist()
    assert M3 not in mins and M3 - 60 in mins
    c = Case(trades_table([(M3, "SOL", -1, 1000.0)]), [cut])
    try:
        assert c.run() == 0, c.err
        (r,) = c.rows()
        assert r["source"] == "fixed" and r["book_pct"] is None
    finally:
        c.done()


# ---------------------------------------------------------------- random inputs (hypothesis)


SOL_MINS = SOL_CUT.column("minute_t").to_pylist()


@settings(max_examples=15, deadline=None, suppress_health_check=[HealthCheck.too_slow])
@given(st.lists(st.tuples(st.integers(0, len(SOL_MINS) + 20), st.sampled_from([1, -1]),
                          st.floats(1.0, 1e6, allow_nan=False), st.sampled_from([0, 1]),
                          st.sampled_from(["SOL", "HYPE"])), min_size=1, max_size=40),
       st.sampled_from([None, 1, 5]))
def test_property_one_row_parts_sum_to_total(items, horizon):
    """Claims 1-6 on random trades: one row each, total = sum of the parts that apply, dollars = total / 100 x size,
    and the source chosen as the cut says."""
    rows = []
    for idx, side, size, mk, coin in items:
        m = SOL_MINS[idx] if idx < len(SOL_MINS) else SOL_D0 + 86400 + 60 * (idx - len(SOL_MINS) + 1)
        rows.append((m, coin, side, size, mk))
    trades = trades_table(rows, maker=True)
    c = Case(trades, [SOL])
    try:
        assert c.run(maker=True, horizon=horizon) == 0, c.err
        got = c.rows()
        assert len(got) == len(rows)
        for g in got:
            parts = [g[k] for k in ("fee_pct", "book_pct", "fixed_pct") if g[k] is not None]
            assert close(g["total_pct"], sum(parts)), g
            assert close(g["total_usd"], g["total_pct"] / 100 * g["size_usd"]), g
        rc = recount(trades.to_pandas(), [SOL], horizon=horizon, maker_col="is_maker")
        check_against(c, trades.to_pandas(), rc, horizon)
    finally:
        c.done()


# ---------------------------------------------------------------- recount by separate code on the four real cuts


def real_trades(step, seed):
    rnd = random.Random(seed)
    rows = []
    for p in REAL_CUTS:
        cut = pd.read_parquet(p, columns=["coin", "minute_t"])
        for coin, m in list(zip(cut["coin"].astype(str), cut["minute_t"]))[::step]:
            rows.append((int(m), coin, rnd.choice([1, -1]), rnd.uniform(100.0, 50000.0)))
    return trades_table(rows)


def test_recount_four_real_cuts_fixed_net():
    """Measure: every trade's source, total_pct and net_pct (--horizon 5) and every coin's total_usd and mean net
    equal a pandas recount on the four real cuts."""
    trades = real_trades(37, 1)
    c = Case(trades, REAL_CUTS)
    try:
        assert c.run(horizon=5) == 0, c.err
        check_against(c, trades.to_pandas(), recount(trades.to_pandas(), REAL_CUTS, horizon=5), 5)
    finally:
        c.done()


def test_recount_four_real_cuts_book_net():
    """Measure with --net-cost book: net_pct = gross_pct - total_pct for book and maker rows, null for fixed, recounted."""
    trades = real_trades(53, 2)
    c = Case(trades, REAL_CUTS)
    try:
        assert c.run(horizon=10, net_cost="book") == 0, c.err
        rc = recount(trades.to_pandas(), REAL_CUTS, horizon=10, net_cost="book")
        check_against(c, trades.to_pandas(), rc, 10)
    finally:
        c.done()


# ---------------------------------------------------------------- chance (side flip: the J1 chance line)


def test_chance_side_flip_flips_gross_keeps_cost():
    """chance_line: flipping every side flips every gross_pct and leaves every cost part unchanged."""
    trades = real_trades(97, 3)
    flipped = with_col(trades, "side", [-s for s in trades.column("side").to_pylist()])
    a, b = Case(trades, REAL_CUTS), Case(flipped, REAL_CUTS)
    try:
        assert a.run(horizon=5) == 0, a.err
        assert b.run(horizon=5) == 0, b.err
        for x, y in zip(a.rows(), b.rows()):
            assert close(x["total_pct"], y["total_pct"]) and x["source"] == y["source"]
            if x["gross_pct"] is None:
                assert y["gross_pct"] is None
            else:
                assert close(x["gross_pct"], -y["gross_pct"])
    finally:
        a.done()
        b.done()


# ---------------------------------------------------------------- speed on the real workload


def test_speed_real_workload_under_r11():
    """R11: every minute of the four real cuts, both sides (11,520 trades), --horizon 15, under 300 s."""
    rows = []
    for p in REAL_CUTS:
        cut = pd.read_parquet(p, columns=["coin", "minute_t"])
        for coin, m in zip(cut["coin"].astype(str), cut["minute_t"]):
            rows += [(int(m), coin, 1, 10000.0), (int(m), coin, -1, 10000.0)]
    c = Case(trades_table(rows), REAL_CUTS)
    try:
        t0 = time.monotonic()
        assert c.run(horizon=15) == 0, c.err
        assert time.monotonic() - t0 < R11_LIMIT_S
        assert len(c.rows()) == len(rows)
    finally:
        c.done()


# ---------------------------------------------------------------- real cuts as the keeper stores them


def test_real_sol_sample_recount():
    """REAL GATE: the real_sample cut as it is, a trade every 11 minutes, recounted; book rows exist on a real day."""
    all_tr = real_trades(11, 4)
    trades = all_tr.filter(pa.array([c == "SOL" for c in all_tr.column("coin").cast(pa.string()).to_pylist()]))
    assert trades.num_rows > 100
    c = Case(trades, [SOL])
    try:
        assert c.run(horizon=5) == 0, c.err
        rc = recount(trades.to_pandas(), [SOL], horizon=5)
        check_against(c, trades.to_pandas(), rc, 5)
        assert any(r["source"] == "book" for r in c.rows())
    finally:
        c.done()


def test_real_day_edge_guard():
    """REAL GATE, the guard's day (d0, d0+86400]: the minute ending 15 Oct 00:00Z is read from the 14 Oct cut as the cut
    holds it; the minute ending 14 Oct 00:00Z belongs to 13 Oct, so it has no row in this cut and is fixed."""
    edge_in, edge_out = SOL_D0 + 86400, SOL_D0
    trades = trades_table([(edge_in, "SOL", 1, 1000.0), (edge_out, "SOL", 1, 1000.0), (SOL_D0 + 60, "SOL", -1, 1000.0)])
    c = Case(trades, [SOL])
    try:
        assert c.run(horizon=1) == 0, c.err
        rc = recount(trades.to_pandas(), [SOL], horizon=1)
        check_against(c, trades.to_pandas(), rc, 1)
        rows = c.rows()
        assert rows[1]["source"] == "fixed"
        assert rows[0]["gross_pct"] is None  # the minute after the day's last is in no cut given
    finally:
        c.done()


def test_real_generic_four_coins():
    """REAL GATE, generic: SOL, BTC, ETH and HYPE cuts in one run, HYPE fixed trades at 0.13, recounted."""
    trades = real_trades(29, 5)
    extra = trades_table([(SOL_D0, "HYPE", 1, 1000.0)])
    trades = pa.concat_tables([trades, extra])
    c = Case(trades, REAL_CUTS)
    try:
        assert c.run(horizon=3) == 0, c.err
        rc = recount(trades.to_pandas(), REAL_CUTS, horizon=3)
        check_against(c, trades.to_pandas(), rc, 3)
        last = c.rows()[-1]
        assert last["source"] == "fixed" and close(last["total_pct"], FIXED_HYPE)
        coins = {str(x) for p in REAL_CUTS for x in pd.read_parquet(p, columns=["coin"])["coin"].unique()}
        assert "HYPE" in coins and len(coins) == 4
        assert {s["coin"] for s in c.summary()} == coins
    finally:
        c.done()
