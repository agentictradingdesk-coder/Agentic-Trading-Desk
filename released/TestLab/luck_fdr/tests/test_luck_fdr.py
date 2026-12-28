"""Tests for luck_fdr, written at T2 from SCOPE.md, answers.toml (claims C1-C10), decisions.toml and ARCHITECTURE.md
only, before the code. Each test names the claims it proves.

The tool is run as its one command (answers.toml command):
  python -B src/luck_fdr.py --input R --id COL --p COL [--t COL] --rate A --ledger L --check C --question Q --out OUT
N comes from a real pass-line ledger made here by running testlab/tools/passline_ledger stamp and try as their own
commands (a stamp, then N tries for the check and question).
Open for the judge, so never assumed here (ARCHITECTURE.md section 19): raw p from --t alone, and how N above the
table's rows enters the correction. Every test that checks corrected p gives --p and a ledger N equal to the rows (C2).
The receipt is looked for anywhere under OUT (C9: the tool writes only inside --out), as receipt_*.parquet.
"""
import datetime
import math
import os
import pathlib
import shutil
import subprocess
import sys
import tempfile
import time

import numpy as np
import pyarrow as pa
import pyarrow.parquet as pq
from hypothesis import HealthCheck, given, settings
from hypothesis import strategies as st
from statsmodels.stats.multitest import multipletests

HOME = pathlib.Path(__file__).resolve().parent.parent
SCRIPT = HOME / "src" / "luck_fdr.py"
OUT_COLUMNS = ["id", "raw_p", "t", "p_by", "kept_by", "p_bh", "kept_bh", "kept_t3", "n_tries"]
RECEIPT_FIELDS = ["tool", "tool_fp", "check", "input_fp", "pass_line", "pass_line_utc", "started_utc", "result",
                  "n_cases", "n_pass", "n_fail", "run_s", "written_utc"]
R11_LIMIT_S = 300.0  # testlab/keeper/RULES.md R11: seconds; over 5 minutes means redesign
TOL = 1e-9
CHECK = "luck_chk"
QUESTION = "q_luck"
# The real cut the keeper made through guard_v9g (keeper message 20261208T000721Z_keeper_666ba5), set as real_sample.
REAL_CUT_NAME = "CUT_SOL_20251014.parquet"


def lab_root():
    """The first folder above the tests that holds the passline_ledger tool (never a fixed depth: the notebook)."""
    for p in HOME.parents:
        if (p / "testlab" / "tools" / "passline_ledger" / "src" / "passline_ledger.py").exists():
            return p
    return HOME.parents[2]


LAB = lab_root()
LEDGER_TOOL = LAB / "testlab" / "tools" / "passline_ledger" / "src" / "passline_ledger.py"
LEDGER_PY = LAB / "testlab" / ".venv" / "bin" / "python"  # passline_ledger's own env (its answers.toml command)
REAL_CUT = LAB / "testlab" / "real_cases" / "cuts" / REAL_CUT_NAME
_CACHE = pathlib.Path(tempfile.mkdtemp(prefix="luck_fdr_ledgers_"))
_LEDGERS = {}


def ledger_python():
    return str(LEDGER_PY) if LEDGER_PY.exists() else sys.executable


def iso_now():
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%fZ")


def ledger_cmd(*args):
    p = subprocess.run([ledger_python(), "-B", str(LEDGER_TOOL), *map(str, args)], capture_output=True, text=True,
                       timeout=600, cwd=str(LAB))
    assert p.returncode == 0, p.stderr
    return p


def ledger_with(n, check=CHECK, question=QUESTION):
    """A real ledger with a stamp and n accepted tries for check and question, built once and copied per test."""
    key = (n, check, question)
    if key not in _LEDGERS:
        d = _CACHE / f"l_{n}_{check}_{question}"
        d.mkdir()
        led = d / "ledger.parquet"
        k = 0

        def out():
            nonlocal k
            k += 1
            o = d / f"o{k}"
            o.mkdir()
            return o

        ledger_cmd("stamp", "--ledger", led, "--out", out(), "--check", check, "--tool", "luck_fdr", "--question",
                   question, "--line", "kept by BY", "--numbers", "0.05", "--who", "tester6")
        for _ in range(n):
            ledger_cmd("try", "--ledger", led, "--out", out(), "--check", check, "--tool", "luck_fdr", "--question",
                       question, "--started", iso_now(), "--receipt", "runs/receipt_x.parquet")
        _LEDGERS[key] = led
    return _LEDGERS[key]


def write_table(path, ids, p=None, t=None, extra=None):
    cols = {"rid": ids}
    if p is not None:
        cols["pv"] = pa.array(p, type=pa.float64())
    if t is not None:
        cols["tv"] = pa.array(t, type=pa.float64())
    if extra:
        cols.update(extra)
    pq.write_table(pa.table(cols), path)


def run_tool(table, ledger, out, rate, p=True, t=False, id_col="rid", p_col="pv", t_col="tv", check=CHECK,
             question=QUESTION, extra_args=()):
    args = ["--input", table, "--id", id_col]
    if p:
        args += ["--p", p_col]
    if t:
        args += ["--t", t_col]
    args += ["--rate", rate, "--ledger", ledger, "--check", check, "--question", question, "--out", out]
    args += list(extra_args)
    return subprocess.run([sys.executable, "-B", str(SCRIPT), *map(str, args)], capture_output=True, text=True,
                          timeout=600, cwd=str(LAB))


class Case:
    """One temp folder: a results table, a copy of a real ledger with N tries, an OUT folder."""

    def __init__(self, ids, p=None, t=None, n=None, extra=None):
        self.dir = pathlib.Path(tempfile.mkdtemp(prefix="luck_fdr_case_"))
        self.table = self.dir / "in" / "results.parquet"
        self.table.parent.mkdir()
        write_table(self.table, ids, p, t, extra)
        self.ledger = self.dir / "led" / "ledger.parquet"
        self.ledger.parent.mkdir()
        shutil.copyfile(ledger_with(len(ids) if n is None else n), self.ledger)
        self.out = self.dir / "out"
        self.out.mkdir()

    def run(self, rate=0.05, **kw):
        return run_tool(self.table, self.ledger, self.out, rate, **kw)

    def rows(self):
        return pq.ParquetFile(self.out / "results.parquet").read().to_pylist()

    def by_id(self):
        return {r["id"]: r for r in self.rows()}

    def receipt(self):
        found = sorted(self.out.rglob("receipt_*.parquet"))
        assert len(found) == 1, found
        rows = pq.ParquetFile(found[0]).read().to_pylist()
        assert len(rows) == 1
        assert list(rows[0].keys()) == RECEIPT_FIELDS
        return rows[0]

    def done(self):
        shutil.rmtree(self.dir, ignore_errors=True)


def hand_bh(p):
    """Benjamini-Hochberg worked from its formula (R p.adjust 'BH'), separate code from statsmodels and the tool."""
    m = len(p)
    order = sorted(range(m), key=lambda i: p[i])
    adj = [0.0] * m
    run_min = 1.0
    for rank in range(m, 0, -1):
        i = order[rank - 1]
        run_min = min(run_min, p[i] * m / rank)
        adj[i] = min(1.0, run_min)
    return adj


def hand_by(p):
    """Benjamini-Yekutieli: BH scaled by c(m) = sum of 1/i for i = 1..m, then the same running minimum, capped at 1."""
    m = len(p)
    c = sum(1.0 / i for i in range(1, m + 1))
    order = sorted(range(m), key=lambda i: p[i])
    adj = [0.0] * m
    run_min = 1.0
    for rank in range(m, 0, -1):
        i = order[rank - 1]
        run_min = min(run_min, p[i] * m * c / rank)
        adj[i] = min(1.0, run_min)
    return adj


def kept_from(adj, rate):
    """Step-up rule: kept when the corrected p is at most the rate."""
    return [a <= rate for a in adj]


# ---------------------------------------------------------------- known answers


def test_known_classic_table_hand_worked_c1_c2_c8():
    """C1 C2 C8: eight p-values, BH and BY worked by hand from the formulas, rate 0.05."""
    p = [0.001, 0.008, 0.039, 0.041, 0.042, 0.06, 0.074, 0.205]
    bh = [0.001 * 8, 0.008 * 8 / 2, 0.042 * 8 / 5, 0.042 * 8 / 5, 0.042 * 8 / 5, 0.06 * 8 / 6, 0.074 * 8 / 7, 0.205]
    c8 = 1 + 1 / 2 + 1 / 3 + 1 / 4 + 1 / 5 + 1 / 6 + 1 / 7 + 1 / 8
    by = [min(1.0, b * c8) for b in bh]
    ids = [f"r{i}" for i in range(8)]
    c = Case(ids, p=p)
    try:
        r = c.run(rate=0.05)
        assert r.returncode == 0, r.stderr
        rows = c.rows()
        assert list(rows[0].keys()) == OUT_COLUMNS
        assert sorted(x["id"] for x in rows) == sorted(ids)
        got = c.by_id()
        for i, rid in enumerate(ids):
            g = got[rid]
            assert abs(g["raw_p"] - p[i]) < TOL
            assert abs(g["p_bh"] - bh[i]) < TOL
            assert abs(g["p_by"] - by[i]) < TOL
            assert g["n_tries"] == 8
            assert g["t"] is None and g["kept_t3"] is None
        assert [got[i]["kept_bh"] for i in ids] == [True, True, False, False, False, False, False, False]
        assert [got[i]["kept_by"] for i in ids] == [True, False, False, False, False, False, False, False]
        rec = c.receipt()
        assert rec["check"] == "luck_fdr"
        assert rec["result"] == "PASS"
        assert rec["n_cases"] == 8 and rec["n_pass"] == 1 and rec["n_fail"] == 7
    finally:
        c.done()


def test_known_ties_hand_worked_c2():
    """C2 ties: p = 0.01, 0.01, 0.03, 0.5 gives BH 0.02, 0.02, 0.04, 0.5 and BY those times c(4), capped at 1."""
    p = [0.01, 0.01, 0.03, 0.5]
    c4 = 1 + 1 / 2 + 1 / 3 + 1 / 4
    bh = [0.02, 0.02, 0.04, 0.5]
    by = [0.02 * c4, 0.02 * c4, 0.04 * c4, 1.0]
    ids = [11, 12, 13, 14]
    c = Case(ids, p=p)
    try:
        r = c.run(rate=0.05)
        assert r.returncode == 0, r.stderr
        got = c.by_id()
        for i, rid in enumerate(ids):
            assert abs(got[rid]["p_bh"] - bh[i]) < TOL
            assert abs(got[rid]["p_by"] - by[i]) < TOL
        assert [got[i]["kept_bh"] for i in ids] == [True, True, True, False]
        assert [got[i]["kept_by"] for i in ids] == [True, True, False, False]
    finally:
        c.done()


def test_known_t3_edge_c6():
    """C6: kept_t3 true only for t strictly above 3; exactly 3 and below are false; t carried as given."""
    t = [3.0, 3.0000001, 2.99, -4.0, 10.0]
    p = [0.002, 0.002, 0.003, 0.0001, 1e-9]
    ids = ["a", "b", "c", "d", "e"]
    c = Case(ids, p=p, t=t)
    try:
        r = c.run(rate=0.05, t=True)
        assert r.returncode == 0, r.stderr
        got = c.by_id()
        assert [got[i]["kept_t3"] for i in ids] == [False, True, False, False, True]
        for i, rid in enumerate(ids):
            assert got[rid]["t"] == t[i]
            assert abs(got[rid]["raw_p"] - p[i]) < TOL  # --p given: raw p is --p as is (ARCHITECTURE F4)
    finally:
        c.done()


def test_known_n_from_ledger_changes_output_c3():
    """C3: n_tries is the ledger's count for the check and question; a ledger with more tries gives a larger n_tries."""
    p = [0.01, 0.2, 0.6]
    ids = [1, 2, 3]
    a = Case(ids, p=p)
    b = Case(ids, p=p, n=5)
    try:
        ra = a.run()
        rb = b.run()
        assert ra.returncode == 0, ra.stderr
        assert rb.returncode == 0, rb.stderr
        assert {x["n_tries"] for x in a.rows()} == {3}
        assert {x["n_tries"] for x in b.rows()} == {5}
    finally:
        a.done()
        b.done()


# ---------------------------------------------------------------- planted wrong inputs


def refused(c, r):
    assert r.returncode != 0
    assert not (c.out / "results.parquet").exists()
    rec = c.receipt()
    assert rec["result"] == "FAIL"


def test_planted_no_ledger_row_c7():
    """C7: no ledger row for the question asked: refused, no results file, receipt FAIL."""
    c = Case([1, 2], p=[0.01, 0.3])
    try:
        refused(c, c.run(question="q_not_in_ledger"))
    finally:
        c.done()


def test_planted_n_below_rows_c7():
    """C7: a ledger N smaller than the table's rows is refused."""
    c = Case([1, 2, 3, 4], p=[0.01, 0.02, 0.3, 0.9], n=2)
    try:
        refused(c, c.run())
    finally:
        c.done()


def test_planted_missing_column_c7():
    """C7: a named column that is not in the table is refused."""
    c = Case([1, 2], p=[0.01, 0.3])
    try:
        refused(c, c.run(p_col="no_such_column"))
    finally:
        c.done()


def test_planted_p_above_one_c7():
    c = Case([1, 2], p=[0.01, 1.2])
    try:
        refused(c, c.run())
    finally:
        c.done()


def test_planted_p_below_zero_c7():
    c = Case([1, 2], p=[-0.01, 0.3])
    try:
        refused(c, c.run())
    finally:
        c.done()


def test_planted_rate_outside_c7():
    """C7: a rate of 0, 1 or above 1 is refused (strictly between 0 and 1, answers.toml input)."""
    for rate in ("0", "1", "1.5", "-0.1"):
        c = Case([1, 2], p=[0.01, 0.3])
        try:
            refused(c, c.run(rate=rate))
        finally:
            c.done()


def test_planted_no_argument_for_n_c3():
    """C3: there is no argument for N: a run given --n is refused and writes no results."""
    c = Case([1, 2], p=[0.01, 0.3])
    try:
        r = c.run(extra_args=("--n", "2"))
        assert r.returncode != 0
        assert not (c.out / "results.parquet").exists()
        ok = c.run()  # the same run without --n works, so the refusal above is the --n argument
        assert ok.returncode == 0, ok.stderr
        assert {x["n_tries"] for x in c.rows()} == {2}
    finally:
        c.done()


def test_planted_inputs_unchanged_and_writes_only_in_out_c9():
    """C9: the table and the ledger keep their bytes, and nothing new appears beside them."""
    c = Case([1, 2, 3], p=[0.01, 0.04, 0.5], t=[3.5, 2.0, 0.1])
    try:
        before_t = c.table.read_bytes()
        before_l = c.ledger.read_bytes()
        r = c.run(t=True)
        assert r.returncode == 0, r.stderr
        assert c.table.read_bytes() == before_t
        assert c.ledger.read_bytes() == before_l
        assert sorted(x.name for x in c.table.parent.iterdir()) == ["results.parquet"]
        assert sorted(x.name for x in c.ledger.parent.iterdir()) == ["ledger.parquet"]
        assert sorted(x.name for x in c.dir.iterdir()) == ["in", "led", "out"]
    finally:
        c.done()


# ---------------------------------------------------------------- properties (hypothesis)

P_VALUES = st.one_of(st.sampled_from([0.0, 0.001, 0.01, 0.01, 0.05, 0.5, 1.0]),
                     st.floats(min_value=0.0, max_value=1.0, allow_nan=False))


@settings(max_examples=15, deadline=None, suppress_health_check=[HealthCheck.too_slow])
@given(p=st.lists(P_VALUES, min_size=1, max_size=6), rate=st.sampled_from([0.01, 0.05, 0.1, 0.25]))
def test_property_equals_statsmodels_and_order_rules_c2_c4_c5(p, rate):
    """C2 C4 C5: equal to a direct multipletests call; BY never looser than BH; corrected p monotone in raw p,
    between raw p and 1."""
    ids = list(range(len(p)))
    c = Case(ids, p=p)
    try:
        r = c.run(rate=rate)
        assert r.returncode == 0, r.stderr
        got = c.by_id()
        rej_by, adj_by, _, _ = multipletests(np.array(p), alpha=rate, method="fdr_by")
        rej_bh, adj_bh, _, _ = multipletests(np.array(p), alpha=rate, method="fdr_bh")
        for i in ids:
            g = got[i]
            assert abs(g["p_by"] - adj_by[i]) < TOL and g["kept_by"] == bool(rej_by[i])
            assert abs(g["p_bh"] - adj_bh[i]) < TOL and g["kept_bh"] == bool(rej_bh[i])
            assert g["p_by"] >= g["p_bh"] - TOL
            assert (not g["kept_by"]) or g["kept_bh"]
            assert g["raw_p"] - TOL <= g["p_bh"] <= 1.0 + TOL
            assert g["raw_p"] - TOL <= g["p_by"] <= 1.0 + TOL
        srt = sorted(got.values(), key=lambda x: x["raw_p"])
        for a, b in zip(srt, srt[1:]):
            assert b["p_bh"] >= a["p_bh"] - TOL
            assert b["p_by"] >= a["p_by"] - TOL
    finally:
        c.done()


@settings(max_examples=8, deadline=None, suppress_health_check=[HealthCheck.too_slow])
@given(p=st.lists(P_VALUES, min_size=2, max_size=6), seed=st.integers(0, 10_000))
def test_property_same_rows_any_order_and_rerun_c10(p, seed):
    """C10: the same inputs give the same rows every run, and shuffling the input rows changes no row."""
    ids = [f"id{i}" for i in range(len(p))]
    perm = np.random.default_rng(seed).permutation(len(p))
    a = Case(ids, p=p)
    b = Case([ids[i] for i in perm], p=[p[i] for i in perm])
    try:
        assert a.run().returncode == 0
        first = a.by_id()
        shutil.rmtree(a.out)
        a.out.mkdir()
        assert a.run().returncode == 0
        assert a.by_id() == first
        assert b.run().returncode == 0
        assert b.by_id() == first
    finally:
        a.done()
        b.done()


# ---------------------------------------------------------------- recount by separate code


def test_recount_hand_formulas_on_seeded_tables_c2():
    """C2: the formulas worked in this file (hand_bh, hand_by) give the tool's p_bh, p_by and kept flags."""
    rng = np.random.default_rng(20261208)
    for m, rate in ((8, 0.05), (8, 0.2)):
        p = [float(x) for x in np.round(rng.uniform(0, 0.2, m) ** 2, 6)]
        ids = list(range(m))
        c = Case(ids, p=p)
        try:
            r = c.run(rate=rate)
            assert r.returncode == 0, r.stderr
            got = c.by_id()
            bh, by = hand_bh(p), hand_by(p)
            kbh, kby = kept_from(bh, rate), kept_from(by, rate)
            for i in ids:
                assert abs(got[i]["p_bh"] - bh[i]) < TOL and got[i]["kept_bh"] == kbh[i]
                assert abs(got[i]["p_by"] - by[i]) < TOL and got[i]["kept_by"] == kby[i]
            rec = c.receipt()
            assert rec["n_pass"] == sum(kby) and rec["n_fail"] == m - sum(kby)
        finally:
            c.done()


# ---------------------------------------------------------------- chance line


def binom_upper(n, q, tail=1e-4):
    """Smallest k with P(X > k) below tail for X ~ Binomial(n, q): the bound for 'about the caller rate share'."""
    acc = 0.0
    for k in range(n + 1):
        acc += math.comb(n, k) * q ** k * (1 - q) ** (n - k)
        if 1 - acc < tail:
            return k
    return n


def test_chance_uniform_p_keeps_nothing_mostly_c4():
    """chance_line: on uniform p-values (no real result), the draws with any result kept sit near the rate share;
    BY keeps no more than BH in every draw."""
    rng = np.random.default_rng(7)
    draws, m, rate = 30, 20, 0.1
    any_bh = 0
    for _ in range(draws):
        p = [float(x) for x in rng.uniform(0, 1, m)]
        c = Case(list(range(m)), p=p)
        try:
            r = c.run(rate=rate)
            assert r.returncode == 0, r.stderr
            rows = c.rows()
            n_bh = sum(x["kept_bh"] for x in rows)
            n_by = sum(x["kept_by"] for x in rows)
            assert n_by <= n_bh
            any_bh += n_bh > 0
        finally:
            c.done()
    assert any_bh <= binom_upper(draws, rate)


# ---------------------------------------------------------------- speed


def test_speed_twenty_results_under_r11():
    """R11: one run on a 20-result table with its ledger finishes inside the rule's limit."""
    rng = np.random.default_rng(3)
    c = Case(list(range(20)), p=[float(x) for x in rng.uniform(0, 0.1, 20)], t=[float(x) for x in rng.normal(2, 1, 20)])
    try:
        t0 = time.monotonic()
        r = c.run(t=True)
        secs = time.monotonic() - t0
        assert r.returncode == 0, r.stderr
        assert secs < R11_LIMIT_S
    finally:
        c.done()


# ---------------------------------------------------------------- real data


def real_results(k=8):
    """Results a caller cuts from the real SOL cut (made through guard_v9g by the keeper): for k one-minute readings,
    the t of the correlation of the reading with the next minute's move_1m_pct, and its two-sided normal p (the
    caller's choice here, given to the tool as --p, so the tool's own open choice of p from t is never used)."""
    pf = pq.ParquetFile(REAL_CUT)
    schema = pf.schema_arrow
    names = sorted(f.name for f in schema if "." in f.name and (pa.types.is_floating(f.type) or pa.types.is_integer(f.type)))
    tab = pf.read(columns=["minute_t", "move_1m_pct", *names])
    order = np.argsort(np.asarray(tab.column("minute_t").to_numpy()))
    move = np.asarray(tab.column("move_1m_pct").to_numpy(), dtype=float)[order]
    nxt = np.append(move[1:], np.nan)
    ids, ts, ps = [], [], []
    for name in names:
        x = np.asarray(tab.column(name).to_numpy(), dtype=float)[order]
        ok = np.isfinite(x) & np.isfinite(nxt)
        if ok.sum() < 30 or np.std(x[ok]) == 0:
            continue
        r = float(np.corrcoef(x[ok], nxt[ok])[0, 1])
        n = int(ok.sum())
        t = r * math.sqrt((n - 2) / max(1e-300, 1 - r * r))
        ids.append(name)
        ts.append(t)
        ps.append(math.erfc(abs(t) / math.sqrt(2)))
        if len(ids) == k:
            break
    assert len(ids) == k, ids
    return ids, ps, ts


def test_real_sol_cut_readings_c1_c2_c6():
    """C1 C2 C6 on real results: corrected p and kept flags equal multipletests, kept_t3 is t above 3, one row per id."""
    ids, ps, ts = real_results()
    c = Case(ids, p=ps, t=ts)
    try:
        r = c.run(rate=0.05, t=True)
        assert r.returncode == 0, r.stderr
        got = c.by_id()
        assert sorted(got) == sorted(ids)
        rej_by, adj_by, _, _ = multipletests(np.array(ps), alpha=0.05, method="fdr_by")
        rej_bh, adj_bh, _, _ = multipletests(np.array(ps), alpha=0.05, method="fdr_bh")
        for i, rid in enumerate(ids):
            g = got[rid]
            assert abs(g["p_by"] - adj_by[i]) < TOL and g["kept_by"] == bool(rej_by[i])
            assert abs(g["p_bh"] - adj_bh[i]) < TOL and g["kept_bh"] == bool(rej_bh[i])
            assert g["kept_t3"] == (ts[i] > 3)
            assert g["n_tries"] == len(ids)
        assert c.receipt()["result"] == "PASS"
    finally:
        c.done()
