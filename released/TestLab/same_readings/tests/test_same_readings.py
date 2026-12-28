"""T2 tests for same_readings, written before the code (tester8, 8 Dec 2026).

Claims C1-C11 from answers.toml (stamped J1), decisions.toml and ARCHITECTURE.md; src/ was not read.
Every made-up input is a real cut the keeper made through guard_v9g (testlab/real_cases/cuts, the real_sample) with
some reading columns rewritten, so its schema is the real one exactly: coin (string), t (UTC timestamp, minute END),
minute_t (int64 unix s), move_1m_pct, <store>.<reading> doubles, cost_buy_10k, cost_sell_10k.
--time is t, the UTC timestamp column (answers.toml input: "--time names the minute time column (UTC timestamp)").
--guard is always the real guard_v9g (answers.toml command); a disallowed day is planted by moving the times of a real
cut out of Oct 2025 - Mar 2026, or by a coin the guard does not know.
The tool is run in-process (same_readings.main with sys.argv set) so lines run and planted faults count.
The receipt is looked for under --out (C9: the tool writes only inside --out).
"""

import contextlib
import hashlib
import io
import sys
import time
from pathlib import Path

import numpy as np
import pyarrow as pa
import pyarrow.compute as pc
import pyarrow.parquet as pq
from hypothesis import HealthCheck, given, settings
from hypothesis import strategies as st
from scipy.cluster.hierarchy import fcluster, linkage
from scipy.spatial.distance import squareform
from scipy.stats import rankdata

HOME = Path(__file__).resolve().parent.parent
LAB = next(p for p in HOME.parents if (p / "testlab" / "keeper" / "keeper.py").exists())
CUTS = LAB / "testlab" / "real_cases" / "cuts"
SOL = CUTS / "CUT_SOL_20251014.parquet"  # testlab/k set real_sample
REAL = [SOL, CUTS / "CUT_BTC_20251125.parquet", CUTS / "CUT_ETH_20260309.parquet",
        CUTS / "CUT_HYPE_20260101.parquet"]
GUARD = Path("${HOME_DIR}/volat_release/TestLab/day_guard/current/src"
             "/guard_v9g.py")  # ASK.md: the guard path
CUTOFF = 1780272000  # 2026-06-01 00:00:00 UTC, unix s (ASK.md: nothing from 1 Jun 2026 on)
R11_LIMIT_S = 300.0  # testlab/keeper/RULES.md R11: over 5 minutes means redesign
# real double columns of the cut, rewritten by the made-up cases
R = ["dim7_book.b_top", "dim7_book.b_spread", "dim7_book.b_tilt", "dim7_book.b_bwall", "dim7_book.b_awall",
     "dim4_volume.vol_bn", "dim4_volume.bal_bn", "dim5_positions.oi_bn", "dim5_positions.fills_ol",
     "dim5_positions.fills_os"]


def read(path):
    return pq.ParquetFile(path).read()


def make_cut(path, cols, template=SOL, n=None):
    """The real cut with the columns of cols rewritten (None = empty), optionally its first n rows."""
    t = read(template)
    if n is not None:
        t = t.slice(0, n)
    for name, values in cols.items():
        i = t.schema.get_field_index(name)
        f = t.schema.field(name)
        vals = [None if v is None else float(v) for v in values]
        t = t.set_column(i, f, pa.array(vals, f.type))
    pq.write_table(t, path)
    return path


def unit_s(t_type):
    return {"s": 1, "ms": 1000, "us": 1_000_000, "ns": 1_000_000_000}[t_type.unit]


def set_times(path, secs):
    """Rewrite t and minute_t of a cut to the unix seconds secs (list), keeping their real types."""
    t = read(path)
    ft = t.schema.field("t")
    k = unit_s(ft.type)
    t = t.set_column(t.schema.get_field_index("t"), ft,
                     pc.cast(pa.array([s * k for s in secs], pa.int64()), ft.type))
    fm = t.schema.field("minute_t")
    t = t.set_column(t.schema.get_field_index("minute_t"), fm, pa.array(secs, fm.type))
    pq.write_table(t, path)
    return path


def times(path):
    return read(path).column("minute_t").to_pylist()


def run(inp, out, readings, cut=0.5, method=None, coin="coin", time_col="t", guard=GUARD, extra=()):
    """Run the tool in-process; give (exit code, stderr text)."""
    import same_readings  # here, not at the top, so each test fails on its own before the code exists
    argv = ["same_readings.py", "--input", str(inp), "--readings", ",".join(readings), "--cut", str(cut),
            "--coin", coin, "--time", time_col, "--guard", str(guard), "--out", str(out)]
    if method is not None:
        argv += ["--method", method]
    argv += list(extra)
    err = io.StringIO()
    old = sys.argv
    sys.argv = argv
    code = 0
    try:
        with contextlib.redirect_stderr(err):
            rc = same_readings.main()
        code = int(rc or 0)
    except SystemExit as e:
        code = e.code if isinstance(e.code, int) else (0 if e.code is None else 1)
    finally:
        sys.argv = old
    return code, err.getvalue()


def outputs(out):
    """{reading: (cluster, is_rep)}, {cluster: representative}, checking the shapes of C1."""
    rt = read(Path(out) / "readings.parquet")
    ct = read(Path(out) / "clusters.parquet")
    assert {"reading", "cluster", "is_representative"} <= set(rt.column_names), rt.column_names
    assert {"cluster", "representative"} <= set(ct.column_names), ct.column_names
    assert pa.types.is_integer(rt.schema.field("cluster").type)
    assert pa.types.is_boolean(rt.schema.field("is_representative").type)
    rows = rt.to_pylist()
    names = [r["reading"] for r in rows]
    assert len(names) == len(set(names))
    by = {r["reading"]: (r["cluster"], r["is_representative"]) for r in rows}
    crow = ct.to_pylist()
    cl = [r["cluster"] for r in crow]
    assert len(cl) == len(set(cl))
    reps = {r["cluster"]: r["representative"] for r in crow}
    assert set(reps) == {c for c, _ in by.values()}
    assert min(reps) >= 1
    for c, rep in reps.items():
        members = [n for n, (cc, _) in by.items() if cc == c]
        assert [n for n in members if by[n][1]] == [rep], (c, rep, members)
    return by, reps


def partition(by):
    groups = {}
    for name, (c, _) in by.items():
        groups.setdefault(c, set()).add(name)
    return {frozenset(g) for g in groups.values()}


def receipt(out):
    found = sorted(Path(out).rglob("*receipt*.parquet"))
    assert len(found) == 1, found
    rows = read(found[0]).to_pylist()
    assert len(rows) == 1
    return rows[0]


def refused(out, code, err):
    assert code != 0, err
    assert not (Path(out) / "readings.parquet").exists()
    assert not (Path(out) / "clusters.parquet").exists()
    assert receipt(out)["result"] == "FAIL"


def recount(path, names, cut, method="single"):
    """Separate code: rho from rankdata and np.corrcoef on the rows where every named reading is there.
    single: clusters are the connected parts of the graph with an edge where 1 - |rho| <= cut.
    other methods: a direct scipy linkage / fcluster call. Representative: highest mean |rho| to the others of its
    cluster, a tie to the first named (decisions.toml). Gives (partition, set of representatives)."""
    t = read(path)
    m = np.array([[np.nan if v is None else v for v in t.column(n).to_pylist()] for n in names], dtype=np.float64)
    m = m[:, np.all(np.isfinite(m), axis=0)]
    ranks = np.vstack([rankdata(row) for row in m])
    rho = np.corrcoef(ranks)
    a = np.abs(rho)
    d = 1.0 - a
    d = (d + d.T) / 2.0
    np.fill_diagonal(d, 0.0)
    k = len(names)
    if method == "single":
        lab = [-1] * k
        nxt = 0
        for s in range(k):
            if lab[s] >= 0:
                continue
            lab[s] = nxt
            todo = [s]
            while todo:
                i = todo.pop()
                for j in range(k):
                    if lab[j] < 0 and d[i, j] <= cut:
                        lab[j] = nxt
                        todo.append(j)
            nxt += 1
    else:
        lab = list(fcluster(linkage(squareform(np.clip(d, 0, None), checks=False), method=method), cut,
                            criterion="distance"))
    groups = {}
    for i, c in enumerate(lab):
        groups.setdefault(c, []).append(i)
    reps = set()
    for idx in groups.values():
        if len(idx) == 1:
            reps.add(names[idx[0]])
            continue
        score = [np.mean([a[i, j] for j in idx if j != i]) for i in idx]
        reps.add(names[idx[int(np.argmax(score))]])
    part = {frozenset(names[i] for i in idx) for idx in groups.values()}
    return part, reps


def blocks(rng, n, sizes, noise=0.05, flip=()):
    """Readings in planted blocks: block b is one latent series plus small noise; names in flip are negated."""
    cols = {}
    want = []
    it = iter(R)
    for size in sizes:
        z = rng.normal(0, 1, n)
        g = []
        for _ in range(size):
            name = next(it)
            v = z + rng.normal(0, noise, n)
            cols[name] = -v if name in flip else v
            g.append(name)
        want.append(frozenset(g))
    return cols, set(want)


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def files_under(root, skip):
    return {p for p in Path(root).rglob("*") if p.is_file() and skip not in p.parents}


# ---------------------------------------------------------------- known answers

def test_known_two_blocks_and_a_loner_c1_c3(tmp_path):
    rng = np.random.default_rng(1)
    cols, want = blocks(rng, 1440, [3, 2, 1])
    cut = make_cut(tmp_path / "c.parquet", cols)
    names = list(cols)
    code, err = run(cut, tmp_path / "out", names, cut=0.5)
    assert code == 0, err
    by, reps = outputs(tmp_path / "out")
    assert set(by) == set(names)
    assert partition(by) == want
    assert len(reps) == 3


def test_known_negative_reading_joins_its_block_c3(tmp_path):
    rng = np.random.default_rng(2)
    cols, want = blocks(rng, 1440, [3, 2], flip=(R[1], R[4]))
    cut = make_cut(tmp_path / "c.parquet", cols)
    code, err = run(cut, tmp_path / "out", list(cols), cut=0.5)
    assert code == 0, err
    by, _ = outputs(tmp_path / "out")
    assert partition(by) == want


def test_known_representative_is_the_centre_c4(tmp_path):
    rng = np.random.default_rng(3)
    x = rng.normal(0, 1, 1440)
    cols = {R[0]: x + rng.normal(0, 0.5, 1440), R[1]: x, R[2]: x + rng.normal(0, 0.5, 1440),
            R[3]: rng.normal(0, 1, 1440)}
    cut = make_cut(tmp_path / "c.parquet", cols)
    code, err = run(cut, tmp_path / "out", list(cols), cut=0.6)
    assert code == 0, err
    by, reps = outputs(tmp_path / "out")
    assert partition(by) == {frozenset(R[:3]), frozenset([R[3]])}
    assert set(reps.values()) == {R[1], R[3]}
    assert by[R[1]][1] is True and by[R[0]][1] is False and by[R[2]][1] is False


def test_known_tie_goes_to_the_reading_named_first(tmp_path):
    rng = np.random.default_rng(4)
    x = rng.normal(0, 1, 1440)
    cols = {R[0]: x, R[1]: x.copy(), R[2]: rng.normal(0, 1, 1440)}
    cut = make_cut(tmp_path / "c.parquet", cols)
    for order, first in (([R[1], R[0], R[2]], R[1]), ([R[0], R[1], R[2]], R[0])):
        out = tmp_path / ("out_" + first.replace(".", "_"))
        code, err = run(cut, out, order, cut=0.5)
        assert code == 0, err
        by, reps = outputs(out)
        assert by[first][1] is True, (order, by)
        assert set(reps.values()) == {first, R[2]}


def test_known_rows_with_an_empty_reading_left_out(tmp_path):
    """decisions.toml: only rows where every named reading is present count; 300 rows with one reading empty are
    left out, so the answer equals the recount on the other rows and the planted blocks."""
    rng = np.random.default_rng(5)
    cols, want = blocks(rng, 1440, [2, 2])
    vals = {k: list(v) for k, v in cols.items()}
    for i in range(0, 300):
        vals[R[0]][i] = None
    cut = make_cut(tmp_path / "c.parquet", vals)
    code, err = run(cut, tmp_path / "out", list(vals), cut=0.5)
    assert code == 0, err
    by, reps = outputs(tmp_path / "out")
    part, rreps = recount(cut, list(vals), 0.5)
    assert partition(by) == part == want
    assert set(reps.values()) == rreps


def test_known_method_passed_to_scipy_c2(tmp_path):
    rng = np.random.default_rng(6)
    z = rng.normal(0, 1, 1440)
    # a chain: each next reading a bit further from the first, so single and complete cut differently
    cols = {R[i]: z + rng.normal(0, 0.25 * (i + 1), 1440) for i in range(5)}
    cut = make_cut(tmp_path / "c.parquet", cols)
    names = list(cols)
    for method in ("single", "complete", "average", "ward"):
        out = tmp_path / ("out_" + method)
        code, err = run(cut, out, names, cut=0.3, method=method)
        assert code == 0, (method, err)
        by, reps = outputs(out)
        part, rreps = recount(cut, names, 0.3, method=method)
        assert partition(by) == part, method
        assert set(reps.values()) == rreps, method


def test_known_no_method_is_scipy_default_single(tmp_path):
    rng = np.random.default_rng(6)
    z = rng.normal(0, 1, 1440)
    cols = {R[i]: z + rng.normal(0, 0.25 * (i + 1), 1440) for i in range(5)}
    cut = make_cut(tmp_path / "c.parquet", cols)
    names = list(cols)
    code, err = run(cut, tmp_path / "out", names, cut=0.3)
    assert code == 0, err
    by, _ = outputs(tmp_path / "out")
    assert partition(by) == recount(cut, names, 0.3, method="single")[0]


def test_known_receipt_pass_counts_c8(tmp_path):
    rng = np.random.default_rng(7)
    cols, _ = blocks(rng, 1440, [3, 2, 1])
    cut = make_cut(tmp_path / "c.parquet", cols)
    assert run(cut, tmp_path / "out", list(cols), cut=0.5)[0] == 0
    r = receipt(tmp_path / "out")
    assert r["tool"] == "same_readings"
    assert r["check"] == "same_readings"
    assert r["result"] == "PASS"
    assert (r["n_cases"], r["n_pass"], r["n_fail"]) == (6, 6, 0)
    assert r["input_fp"] not in (None, "")


def test_known_any_column_names_c7(tmp_path):
    """Generic: the coin and time columns and the readings are found by the names the caller gives."""
    rng = np.random.default_rng(8)
    cols, want = blocks(rng, 1440, [2, 2])
    cut = make_cut(tmp_path / "c.parquet", cols)
    t = read(cut)
    t = t.rename_columns([{"coin": "the_coin", "t": "minute_end", R[0]: "first one", R[2]: "x.y.z"}.get(c, c)
                          for c in t.column_names])
    pq.write_table(t, cut)
    names = ["first one", R[1], "x.y.z", R[3]]
    code, err = run(cut, tmp_path / "out", names, cut=0.5, coin="the_coin", time_col="minute_end")
    assert code == 0, err
    by, _ = outputs(tmp_path / "out")
    assert partition(by) == {frozenset(["first one", R[1]]), frozenset(["x.y.z", R[3]])}


# ---------------------------------------------------------------- planted inputs

def test_planted_day_the_guard_refuses_c5(tmp_path):
    rng = np.random.default_rng(9)
    cols, _ = blocks(rng, 1440, [2, 2])
    cut = make_cut(tmp_path / "c.parquet", cols)
    set_times(cut, [s - 150 * 86400 for s in times(cut)])  # May 2025: outside the 116 allowed coin-days
    code, err = run(cut, tmp_path / "out", list(cols))
    refused(tmp_path / "out", code, err)


def test_planted_one_late_row_refused_c5(tmp_path):
    """One row moved 400 days on (Nov 2026, never an allowed day) is enough to stop the run."""
    rng = np.random.default_rng(10)
    cols, _ = blocks(rng, 1440, [2, 2])
    cut = make_cut(tmp_path / "c.parquet", cols)
    s = times(cut)
    s[700] = s[700] + 400 * 86400  # Nov 2026: never allowed
    set_times(cut, s)
    code, err = run(cut, tmp_path / "out", list(cols))
    refused(tmp_path / "out", code, err)


def test_planted_coin_the_guard_does_not_know_c5(tmp_path):
    rng = np.random.default_rng(11)
    cols, _ = blocks(rng, 1440, [2, 2])
    cut = make_cut(tmp_path / "c.parquet", cols)
    t = read(cut)
    i = t.schema.get_field_index("coin")
    t = t.set_column(i, t.schema.field("coin"), pa.array(["ZZQ"] * t.num_rows, t.schema.field("coin").type))
    pq.write_table(t, cut)
    code, err = run(cut, tmp_path / "out", list(cols))
    refused(tmp_path / "out", code, err)


def test_planted_missing_column_refused_c6(tmp_path):
    rng = np.random.default_rng(12)
    cols, _ = blocks(rng, 1440, [2, 2])
    cut = make_cut(tmp_path / "c.parquet", cols)
    code, err = run(cut, tmp_path / "out", list(cols) + ["no_such_reading"])
    refused(tmp_path / "out", code, err)


def test_planted_text_reading_refused_c6(tmp_path):
    rng = np.random.default_rng(13)
    cols, _ = blocks(rng, 1440, [2, 2])
    cut = make_cut(tmp_path / "c.parquet", cols)
    code, err = run(cut, tmp_path / "out", list(cols)[:3] + ["coin"])
    refused(tmp_path / "out", code, err)


def test_planted_one_reading_refused_c6(tmp_path):
    rng = np.random.default_rng(14)
    cols, _ = blocks(rng, 1440, [2])
    cut = make_cut(tmp_path / "c.parquet", cols)
    code, err = run(cut, tmp_path / "out", [R[0]])
    refused(tmp_path / "out", code, err)


def test_planted_constant_reading_refused_c6(tmp_path):
    rng = np.random.default_rng(15)
    cols, _ = blocks(rng, 1440, [2, 1])
    cols[R[3]] = np.full(1440, 2.5)
    cut = make_cut(tmp_path / "c.parquet", cols)
    code, err = run(cut, tmp_path / "out", list(cols))
    refused(tmp_path / "out", code, err)


def test_planted_input_never_changed_and_writes_only_in_out_c9(tmp_path):
    rng = np.random.default_rng(16)
    cols, _ = blocks(rng, 1440, [3, 2])
    cut = make_cut(tmp_path / "c.parquet", cols)
    before_sha = sha(cut)
    before = files_under(tmp_path, tmp_path / "out")
    assert run(cut, tmp_path / "out", list(cols))[0] == 0
    assert sha(cut) == before_sha
    assert files_under(tmp_path, tmp_path / "out") == before


# ---------------------------------------------------------------- cut-off date

def test_cutoff_row_on_1_jun_2026_refused(tmp_path):
    rng = np.random.default_rng(17)
    cols, _ = blocks(rng, 1440, [2, 2])
    cut = make_cut(tmp_path / "c.parquet", cols)
    s = times(cut)
    s[-1] = CUTOFF
    set_times(cut, s)
    code, err = run(cut, tmp_path / "out", list(cols))
    refused(tmp_path / "out", code, err)


def test_cutoff_row_after_1_jun_2026_refused(tmp_path):
    rng = np.random.default_rng(18)
    cols, _ = blocks(rng, 1440, [2, 2])
    cut = make_cut(tmp_path / "c.parquet", cols)
    s = times(cut)
    s[3] = CUTOFF + 86400 * 30
    set_times(cut, s)
    code, err = run(cut, tmp_path / "out", list(cols))
    refused(tmp_path / "out", code, err)


# ---------------------------------------------------------------- random inputs

@settings(max_examples=8, deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture])
@given(seed=st.integers(0, 2**31 - 1),
       sizes=st.lists(st.integers(1, 3), min_size=2, max_size=4).filter(lambda s: sum(s) <= len(R)),
       cut=st.floats(0.3, 0.7))
def test_property_planted_blocks_found_and_equal_scipy_c2_c3(tmp_path_factory, seed, sizes, cut):
    tmp = tmp_path_factory.mktemp("p")
    rng = np.random.default_rng(seed)
    cols, want = blocks(rng, 400, sizes, noise=0.05)
    path = make_cut(tmp / "c.parquet", cols, n=400)
    names = list(cols)
    code, err = run(path, tmp / "out", names, cut=cut)
    assert code == 0, err
    by, reps = outputs(tmp / "out")
    part, rreps = recount(path, names, cut)
    assert partition(by) == part == want
    assert set(reps.values()) == rreps


@settings(max_examples=6, deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture])
@given(seed=st.integers(0, 2**31 - 1), cuts=st.lists(st.floats(0.0, 1.0), min_size=2, max_size=2),
       method=st.sampled_from([None, "single", "complete", "average"]))
def test_property_larger_cut_never_more_clusters_c11(tmp_path_factory, seed, cuts, method):
    tmp = tmp_path_factory.mktemp("m")
    rng = np.random.default_rng(seed)
    z = rng.normal(0, 1, 400)
    cols = {R[i]: z * rng.uniform(0, 1) + rng.normal(0, 1, 400) for i in range(6)}
    path = make_cut(tmp / "c.parquet", cols, n=400)
    lo, hi = sorted(cuts)
    n = []
    for k, c in enumerate((lo, hi)):
        code, err = run(path, tmp / f"out{k}", list(cols), cut=c, method=method)
        assert code == 0, err
        n.append(len(outputs(tmp / f"out{k}")[1]))
    assert n[1] <= n[0], (lo, hi, n)


@settings(max_examples=5, deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture])
@given(seed=st.integers(0, 2**31 - 1))
def test_property_same_output_every_run_and_any_row_order_c10(tmp_path_factory, seed):
    tmp = tmp_path_factory.mktemp("o")
    rng = np.random.default_rng(seed)
    cols, _ = blocks(rng, 400, [2, 2, 1], noise=0.3)
    path = make_cut(tmp / "c.parquet", cols, n=400)
    t = read(path)
    perm = rng.permutation(t.num_rows)
    shuffled = tmp / "s.parquet"
    pq.write_table(t.take(pa.array(perm)), shuffled)
    names = list(cols)
    got = []
    for k, p in enumerate((path, path, shuffled)):
        code, err = run(p, tmp / f"out{k}", names, cut=0.5)
        assert code == 0, err
        got.append(outputs(tmp / f"out{k}"))
    assert read(tmp / "out0" / "readings.parquet").equals(read(tmp / "out1" / "readings.parquet"))
    assert read(tmp / "out0" / "clusters.parquet").equals(read(tmp / "out1" / "clusters.parquet"))
    assert partition(got[0][0]) == partition(got[2][0])
    assert set(got[0][1].values()) == set(got[2][1].values())
    assert {n: v[1] for n, v in got[0][0].items()} == {n: v[1] for n, v in got[2][0].items()}


# ---------------------------------------------------------------- recount by separate code

def test_recount_mixed_strength_readings_c2_c4(tmp_path):
    rng = np.random.default_rng(19)
    z1, z2 = rng.normal(0, 1, 1440), rng.normal(0, 1, 1440)
    cols = {R[0]: z1, R[1]: z1 + rng.normal(0, 0.4, 1440), R[2]: -z1 + rng.normal(0, 0.8, 1440),
            R[3]: z2 + rng.normal(0, 0.3, 1440), R[4]: z2 * 0.5 + z1 * 0.5 + rng.normal(0, 0.5, 1440),
            R[5]: np.exp(z2), R[6]: rng.normal(0, 1, 1440)}
    cut = make_cut(tmp_path / "c.parquet", cols)
    names = list(cols)
    for c in (0.2, 0.4, 0.6, 0.8):
        out = tmp_path / f"out_{c}"
        code, err = run(cut, out, names, cut=c)
        assert code == 0, err
        by, reps = outputs(out)
        part, rreps = recount(cut, names, c)
        assert partition(by) == part, c
        assert set(reps.values()) == rreps, c


# ---------------------------------------------------------------- chance line

@settings(max_examples=5, deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture])
@given(seed=st.integers(0, 2**31 - 1))
def test_chance_each_reading_shuffled_alone_stands_alone(tmp_path_factory, seed):
    """answers.toml chance_line: each reading shuffled on its own breaks the planted blocks, so at the planted cut
    each reading is its own cluster and no reading is grouped with its planted block."""
    tmp = tmp_path_factory.mktemp("c")
    rng = np.random.default_rng(seed)
    cols, _ = blocks(rng, 1440, [3, 3, 2], noise=0.05)
    shuffled = {k: rng.permutation(v) for k, v in cols.items()}
    path = make_cut(tmp / "c.parquet", shuffled)
    code, err = run(path, tmp / "out", list(shuffled), cut=0.5)
    assert code == 0, err
    by, reps = outputs(tmp / "out")
    assert partition(by) == {frozenset([n]) for n in shuffled}
    assert len(reps) == len(shuffled)


# ---------------------------------------------------------------- speed

def real_readings(paths):
    """The <store>.<reading> and cost columns that are doubles, never empty and not flat in every cut. A column equal
    to one found before is left out (real cuts hold copies, e.g. a cost and a book column): two copies tie on mean
    |rho| only up to the order of a float sum, so the representative would hang on rounding, not on the tool."""
    files = [pq.ParquetFile(p) for p in paths]
    found = []
    seen = []
    for name in sorted(set.intersection(*[set(f.schema_arrow.names) for f in files])):
        if "." not in name and not name.startswith("cost_"):
            continue
        cols = [f.read(columns=[name]).column(0) for f in files]
        if all(pa.types.is_floating(c.type) and c.null_count == 0 and len(set(c.to_pylist())) > 1 for c in cols):
            values = [c.to_pylist() for c in cols]
            if values in seen:
                continue
            seen.append(values)
            found.append(name)
    assert len(found) >= 3, found
    return found


def pooled(paths, out):
    """The real cuts stacked into one table of the real columns: coin, t, minute_t and the real readings."""
    names = real_readings(paths)
    keep = ["coin", "t", "minute_t"] + names
    parts = [read(p).select(keep).replace_schema_metadata(None) for p in paths]
    pq.write_table(pa.concat_tables(parts), out)
    return out, names


def test_speed_four_real_cuts_every_reading_under_r11_limit(tmp_path):
    path, names = pooled(REAL, tmp_path / "all.parquet")
    t0 = time.perf_counter()
    code, err = run(path, tmp_path / "out", names, cut=0.5)
    took = time.perf_counter() - t0
    assert code == 0, err
    assert took < R11_LIMIT_S, took


# ---------------------------------------------------------------- real cuts

def test_real_each_cut_as_stored_matches_recount_c2_c7(tmp_path):
    for cut in REAL:
        names = real_readings([cut])
        out = tmp_path / cut.stem
        code, err = run(cut, out, names, cut=0.5)
        assert code == 0, (cut.name, err)
        by, reps = outputs(out)
        assert set(by) == set(names)
        part, rreps = recount(cut, names, 0.5)
        assert partition(by) == part, cut.name
        assert set(reps.values()) == rreps, cut.name
        r = receipt(out)
        assert r["result"] == "PASS"
        assert (r["n_cases"], r["n_pass"], r["n_fail"]) == (len(names), len(names), 0)


def test_real_four_coins_pooled_match_recount_c7(tmp_path):
    path, names = pooled(REAL, tmp_path / "all.parquet")
    for method in (None, "average"):
        out = tmp_path / f"out_{method}"
        code, err = run(path, out, names, cut=0.4, method=method)
        assert code == 0, err
        by, reps = outputs(out)
        part, rreps = recount(path, names, 0.4, method=method or "single")
        assert partition(by) == part
        assert set(reps.values()) == rreps


def test_real_day_edge_minute_ending_at_midnight_counts_for_the_day_before(tmp_path):
    """The real SOL cut holds (d0, d0+86400]: its last row ends at 00:00 of the next day and belongs to d0, so the
    guard is asked for SOL d0 only and the run passes. That row also counts in rho: two readings equal on the first
    three rows and apart on that last row are one cluster only if the midnight row is left out."""
    mt = times(SOL)
    d0 = (min(mt) // 86400) * 86400
    assert min(mt) > d0 and max(mt) == d0 + 86400
    names = real_readings([SOL])
    code, err = run(SOL, tmp_path / "real", names, cut=0.5)
    assert code == 0, err
    assert receipt(tmp_path / "real")["result"] == "PASS"
    last = mt.index(d0 + 86400)
    a = [None] * len(mt)
    b = [None] * len(mt)
    for i, (x, y) in zip([0, 1, 2, last], [(1.0, 1.0), (2.0, 2.0), (3.0, 3.0), (4.0, -10.0)]):
        a[i], b[i] = x, y
    cut = make_cut(tmp_path / "edge.parquet", {R[0]: a, R[1]: b})
    code, err = run(cut, tmp_path / "out", [R[0], R[1]], cut=0.5)
    assert code == 0, err
    by, _ = outputs(tmp_path / "out")
    assert partition(by) == {frozenset([R[0]]), frozenset([R[1]])}
