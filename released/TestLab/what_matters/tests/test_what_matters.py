"""T2 tests for what_matters, written before the code (tester8, 8 Dec 2026).

Claims C1-C12 from answers.toml (stamped J1), decisions.toml D1-D6 and the contract; src/ was not read.
Every made-up table is a real cut the keeper made through guard_v9g (testlab/real_cases/cuts, the real_sample) with
some double columns rewritten, so its schema is the real one exactly: coin (string), t (UTC timestamp, minute END),
minute_t (int64 unix s), move_1m_pct (percent), <store>.<reading> doubles, cost_buy_10k, cost_sell_10k.
CLUSTERS.parquet has same_readings' shape (reading text, cluster integer). ALLOWED.parquet is coin (text), day (UTC
date) (answers.toml input); the real tests build it from the guard's own day list tool_v4/ALLOWED_DAYS.parquet.
The tool is run in-process (what_matters.main with sys.argv set) so lines run and planted faults count.
A refused run writes neither table and no receipt (answers.toml output_row); the receipt is looked for under --out.
"""

import contextlib
import datetime
import hashlib
import io
import json
import sys
import time
from pathlib import Path

import numpy as np
import pyarrow as pa
import pyarrow.compute as pc
import pyarrow.parquet as pq
from hypothesis import HealthCheck, given, settings
from hypothesis import strategies as st
from sklearn.inspection import permutation_importance
from sklearn.linear_model import LinearRegression, LogisticRegression
from sklearn.model_selection import TimeSeriesSplit

HOME = Path(__file__).resolve().parent.parent
LAB = next(p for p in HOME.parents if (p / "testlab" / "keeper" / "keeper.py").exists())
CUTS = LAB / "testlab" / "real_cases" / "cuts"
SOL = CUTS / "CUT_SOL_20251014.parquet"  # testlab/k set real_sample
HYPE = CUTS / "CUT_HYPE_20260101.parquet"
REAL = [SOL, CUTS / "CUT_BTC_20251125.parquet", CUTS / "CUT_ETH_20260309.parquet", HYPE]
GUARD_DAYS = Path("${HOME_DIR}/volat_release/TestLab/day_guard/current/src"
                  "/ALLOWED_DAYS.parquet")  # guard_v8.py LIST: the guard day list
CUTOFF = 1780272000  # 2026-06-01 00:00:00 UTC, unix s (ASK.md: nothing from 1 Jun 2026 on)
R11_LIMIT_S = 300.0  # testlab/keeper/RULES.md R11: over 5 minutes means redesign
NEAR_ZERO = 0.05  # R2 units; my reading of "near zero" (answers.toml claims C5 and chance_line give no number)
LR = "sklearn.linear_model.LinearRegression"
TGT = "price_words.market"  # a real double column rewritten as the target
R = ["dim7_book.b_top", "dim7_book.b_spread", "dim7_book.b_tilt", "dim7_book.b_bwall", "dim7_book.b_awall",
     "dim4_volume.vol_bn", "dim4_volume.bal_bn", "dim5_positions.oi_bn"]
FOLD_COLS = ["cluster", "fold", "n_train", "n_test", "base_score", "drop_mean"]
CLUSTER_COLS = ["cluster", "n_readings", "readings", "drop_mean", "drop_std", "n_folds"]


def read(path):
    return pq.ParquetFile(path).read()


def make_table(path, cols, template=SOL, n=None):
    """The real cut with the columns of cols rewritten (None = empty), optionally its first n rows."""
    t = read(template)
    if n is not None:
        t = t.slice(0, n)
    for name, values in cols.items():
        i = t.schema.get_field_index(name)
        f = t.schema.field(name)
        t = t.set_column(i, f, pa.array([None if v is None else float(v) for v in values], f.type))
    pq.write_table(t, path)
    return path


def set_times(path, secs):
    """Rewrite t and minute_t of a cut to the unix seconds secs, keeping their real types."""
    t = read(path)
    ft = t.schema.field("t")
    k = {"s": 1, "ms": 1000, "us": 1_000_000, "ns": 1_000_000_000}[ft.type.unit]
    t = t.set_column(t.schema.get_field_index("t"), ft, pc.cast(pa.array([s * k for s in secs], pa.int64()), ft.type))
    fm = t.schema.field("minute_t")
    t = t.set_column(t.schema.get_field_index("minute_t"), fm, pa.array(secs, fm.type))
    pq.write_table(t, path)
    return path


def make_clusters(path, mapping):
    names = list(mapping)
    pq.write_table(pa.table({"reading": pa.array(names, pa.string()),
                             "cluster": pa.array([mapping[n] for n in names], pa.int64())}), path)
    return path


def make_allowed(path, pairs):
    pq.write_table(pa.table({"coin": pa.array([c for c, _ in pairs], pa.string()),
                             "day": pa.array([d for _, d in pairs], pa.date32())}), path)
    return path


def guard_days(path):
    """ALLOWED.parquet built from the guard's day list (coin, day as text YYYY-MM-DD or YYYYMMDD)."""
    rows = read(GUARD_DAYS).select(["coin", "day"]).to_pylist()
    pairs = []
    for r in rows:
        d = str(r["day"])[:10].replace("-", "")
        pairs.append((str(r["coin"]), datetime.date(int(d[:4]), int(d[4:6]), int(d[6:8]))))
    return make_allowed(path, pairs)


SOL_DAY = [("SOL", datetime.date(2025, 10, 14))]


def run(table, clusters, allowed, out, k=4, gap=10, repeats=3, seed=0, model=LR, params=None, target=TGT,
        ret=None, move_col="move_1m_pct", cost=None, scoring=None, round_trip=0.0017, coin_trips=()):
    """Run the tool in-process; give (exit code, stderr text).
    With cost "fixed" it passes --round-trip round_trip (None leaves it out) and one --round-trip-coin per coin_trips
    item (lab owner ruling what_matters_2: 0.0017 is the ask's 0.17 percent, as a fraction)."""
    import what_matters  # here, not at the top, so each test fails on its own before the code exists
    argv = ["what_matters.py", "--table", str(table), "--clusters", str(clusters), "--allowed-days", str(allowed),
            "--model", model, "--model-params", json.dumps(params or {})]
    if ret is None:
        argv += ["--target", target]
    else:
        argv += ["--target-return-minutes", str(ret), "--move-col", move_col, "--cost", cost]
        if cost == "fixed":
            if round_trip is not None:
                argv += ["--round-trip", str(round_trip)]
            for item in coin_trips:
                argv += ["--round-trip-coin", item]
    argv += ["--n-splits", str(k), "--gap", str(gap), "--n-repeats", str(repeats), "--seed", str(seed)]
    if scoring is not None:
        argv += ["--scoring", scoring]
    argv += ["--out", str(out)]
    err = io.StringIO()
    old = sys.argv
    sys.argv = argv
    code = 0
    try:
        with contextlib.redirect_stderr(err):
            rc = what_matters.main()
        code = int(rc or 0)
    except SystemExit as e:
        code = e.code if isinstance(e.code, int) else (0 if e.code is None else 1)
    finally:
        sys.argv = old
    return code, err.getvalue()


def folds(out):
    t = read(Path(out) / "folds.parquet")
    assert set(FOLD_COLS) <= set(t.column_names), t.column_names
    return t.to_pylist()


def per_cluster(out):
    t = read(Path(out) / "clusters.parquet")
    assert set(CLUSTER_COLS) <= set(t.column_names), t.column_names
    rows = t.to_pylist()
    assert len({r["cluster"] for r in rows}) == len(rows)
    return {r["cluster"]: r for r in rows}


def drops(out):
    return {c: r["drop_mean"] for c, r in per_cluster(out).items()}


def receipt(out):
    found = sorted(Path(out).rglob("*receipt*.parquet"))
    assert len(found) == 1, found
    rows = read(found[0]).to_pylist()
    assert len(rows) == 1
    return rows[0]


def refused(out, code, err):
    assert code != 0, err
    assert not (Path(out) / "folds.parquet").exists()
    assert not (Path(out) / "clusters.parquet").exists()


def splits(n, k, gap):
    return list(TimeSeriesSplit(n_splits=k, gap=gap).split(np.arange(n)))


def planted(rng, n=1440, noise=0.1):
    """a and its exact copy (cluster 1), b (cluster 2), pure noise (cluster 3); target = a + 0.5 b + noise."""
    a, b, z = rng.normal(0, 1, n), rng.normal(0, 1, n), rng.normal(0, 1, n)
    cols = {R[0]: a, R[1]: a.copy(), R[2]: b, R[3]: z, TGT: a + 0.5 * b + rng.normal(0, noise, n)}
    return cols, {R[0]: 1, R[1]: 1, R[2]: 2, R[3]: 3}


def case(tmp, rng, n=1440, **kw):
    cols, mapping = planted(rng, n=n, **kw)
    table = make_table(tmp / "in.parquet", cols, n=n if n != 1440 else None)
    return table, make_clusters(tmp / "clusters.parquet", mapping), make_allowed(tmp / "allowed.parquet", SOL_DAY), \
        cols, mapping


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def files_under(root, skip):
    return {p for p in Path(root).rglob("*") if p.is_file() and skip not in p.parents}


def check_aggregate(out, k):
    """C4 recount: clusters.parquet drop_mean and drop_std are the mean and sample std (ddof 1) of the fold drops."""
    fr = folds(out)
    for c, row in per_cluster(out).items():
        d = [f["drop_mean"] for f in fr if f["cluster"] == c]
        assert sorted(f["fold"] for f in fr if f["cluster"] == c) == list(range(k))
        assert row["n_folds"] == k
        assert abs(row["drop_mean"] - float(np.mean(d))) <= 1e-12
        assert abs(row["drop_std"] - float(np.std(d, ddof=1))) <= 1e-12


# ---------------------------------------------------------------- known answers

def test_known_planted_target_order_and_shapes_c1_c5(tmp_path):
    table, clusters, allowed, _, mapping = case(tmp_path, np.random.default_rng(1))
    code, err = run(table, clusters, allowed, tmp_path / "out", k=4, gap=10, repeats=5, seed=3)
    assert code == 0, err
    fr = folds(tmp_path / "out")
    assert len(fr) == 3 * 4
    assert {(f["cluster"], f["fold"]) for f in fr} == {(c, i) for c in (1, 2, 3) for i in range(4)}
    pc_ = per_cluster(tmp_path / "out")
    assert set(pc_) == {1, 2, 3}
    for c, row in pc_.items():
        want = {n for n, cc in mapping.items() if cc == c}
        assert row["n_readings"] == len(want)
        assert set(row["readings"].split(",")) == want
        assert row["n_folds"] == 4
    d = drops(tmp_path / "out")
    assert d[1] > d[2] > NEAR_ZERO
    assert abs(d[3]) < NEAR_ZERO


def test_known_folds_and_base_score_match_sklearn_c2_c6(tmp_path):
    table, clusters, allowed, cols, _ = case(tmp_path, np.random.default_rng(2))
    code, err = run(table, clusters, allowed, tmp_path / "out", k=5, gap=30, repeats=2, seed=0)
    assert code == 0, err
    x = np.column_stack([cols[n] for n in R[:4]])
    y = np.asarray(cols[TGT])
    for f in folds(tmp_path / "out"):
        tr, te = splits(1440, 5, 30)[f["fold"]]
        assert (f["n_train"], f["n_test"]) == (len(tr), len(te))
        assert tr.max() + 30 < te.min()
        m = LinearRegression().fit(x[tr], y[tr])
        assert abs(f["base_score"] - m.score(x[te], y[te])) <= 1e-9


def test_known_copy_keeps_importance_one_column_shuffle_hides_c5(tmp_path):
    table, clusters, allowed, cols, _ = case(tmp_path, np.random.default_rng(3))
    code, err = run(table, clusters, allowed, tmp_path / "out", k=3, gap=5, repeats=5, seed=1)
    assert code == 0, err
    x = np.column_stack([cols[n] for n in R[:4]])
    y = np.asarray(cols[TGT])
    for f in folds(tmp_path / "out"):
        if f["cluster"] != 1:
            continue
        tr, te = splits(1440, 3, 5)[f["fold"]]
        m = LinearRegression().fit(x[tr], y[tr])
        one = permutation_importance(m, x[te], y[te], n_repeats=5, random_state=1).importances_mean[0]
        assert f["drop_mean"] > one + NEAR_ZERO, (f, one)


def test_known_receipt_pass_c9(tmp_path):
    table, clusters, allowed, _, _ = case(tmp_path, np.random.default_rng(4))
    assert run(table, clusters, allowed, tmp_path / "out", k=4, gap=10, repeats=2)[0] == 0
    r = receipt(tmp_path / "out")
    assert r["tool"] == "what_matters"
    assert r["check"] == "what_matters"
    assert r["pass_line"] == "none"
    assert r["result"] == "PASS"
    assert (r["n_cases"], r["n_pass"], r["n_fail"]) == (12, 12, 0)
    assert r["input_fp"] not in (None, "")


def test_known_named_scorer_is_used_c6(tmp_path):
    table, clusters, allowed, cols, _ = case(tmp_path, np.random.default_rng(5))
    code, err = run(table, clusters, allowed, tmp_path / "out", k=3, gap=0, repeats=2,
                    scoring="neg_mean_absolute_error")
    assert code == 0, err
    x = np.column_stack([cols[n] for n in R[:4]])
    y = np.asarray(cols[TGT])
    for f in folds(tmp_path / "out"):
        tr, te = splits(1440, 3, 0)[f["fold"]]
        m = LinearRegression().fit(x[tr], y[tr])
        assert abs(f["base_score"] + float(np.mean(np.abs(m.predict(x[te]) - y[te])))) <= 1e-9


def test_known_classifier_with_params_scores_accuracy_c6(tmp_path):
    rng = np.random.default_rng(6)
    cols, mapping = planted(rng)
    cols[TGT] = (cols[TGT] > 0).astype(float)
    table = make_table(tmp_path / "in.parquet", cols)
    clusters = make_clusters(tmp_path / "clusters.parquet", mapping)
    allowed = make_allowed(tmp_path / "allowed.parquet", SOL_DAY)
    params = {"C": 0.5, "max_iter": 500}
    code, err = run(table, clusters, allowed, tmp_path / "out", k=3, gap=5, repeats=2,
                    model="sklearn.linear_model.LogisticRegression", params=params)
    assert code == 0, err
    x = np.column_stack([cols[n] for n in R[:4]])
    y = cols[TGT]
    for f in folds(tmp_path / "out"):
        tr, te = splits(1440, 3, 5)[f["fold"]]
        m = LogisticRegression(**params).fit(x[tr], y[tr])
        assert abs(f["base_score"] - m.score(x[te], y[te])) <= 1e-9
    assert drops(tmp_path / "out")[1] > NEAR_ZERO


def fwd_after_cost(move, h, cost_pct=None, buy=None, sell=None):
    """Separate code, decisions.toml D5: sum of the moves of the next h minutes minus the cost, NaN at the end."""
    n = len(move)
    out = np.full(n, np.nan)
    for i in range(n - h):
        c = cost_pct if cost_pct is not None else (buy[i] + sell[i + h]) / 100.0
        out[i] = float(np.sum(move[i + 1:i + 1 + h])) - c
    return out


def return_case(tmp, template, h, cost_pct=None, use_table=False, seed=7):
    """A reading that IS the return after costs: with no intercept the model scores R2 1 only if the tool works the
    target out the same way (the right minutes and the right cost)."""
    rng = np.random.default_rng(seed)
    t = read(template)
    n = t.num_rows
    move = rng.normal(0, 0.1, n)
    buy = np.asarray(t.column("cost_buy_10k").to_pylist(), dtype=float)
    sell = np.asarray(t.column("cost_sell_10k").to_pylist(), dtype=float)
    y = fwd_after_cost(move, h, cost_pct, buy, sell) if not use_table else fwd_after_cost(move, h, None, buy, sell)
    filled = np.where(np.isnan(y), 0.0, y)
    cols = {"move_1m_pct": move, R[0]: filled, R[1]: rng.normal(0, 1, n)}
    table = make_table(tmp / "in.parquet", cols, template=template)
    return table, make_clusters(tmp / "clusters.parquet", {R[0]: 1, R[1]: 2})


def test_known_return_after_fixed_cost_c8(tmp_path):
    table, clusters = return_case(tmp_path, SOL, 3, cost_pct=0.17)
    allowed = make_allowed(tmp_path / "allowed.parquet", SOL_DAY)
    code, err = run(table, clusters, allowed, tmp_path / "out", k=3, gap=3, repeats=2, ret=3, cost="fixed",
                    params={"fit_intercept": False})
    assert code == 0, err
    assert all(f["base_score"] > 1 - 1e-9 for f in folds(tmp_path / "out"))


def test_known_return_after_fixed_cost_hype_c8(tmp_path):
    table, clusters = return_case(tmp_path, HYPE, 4, cost_pct=0.13)
    allowed = make_allowed(tmp_path / "allowed.parquet", [("HYPE", datetime.date(2026, 1, 1))])
    code, err = run(table, clusters, allowed, tmp_path / "out", k=3, gap=4, repeats=2, ret=4, cost="fixed",
                    params={"fit_intercept": False},
                    coin_trips=["HYPE=0.0013"])  # ruling what_matters_2: the ask's HYPE 0.13 percent, as a fraction
    assert code == 0, err
    assert all(f["base_score"] > 1 - 1e-9 for f in folds(tmp_path / "out"))


def test_known_round_trip_coin_names_any_coin_c8(tmp_path):
    """Ruling what_matters_2: a coin other than HYPE takes its own round trip, so the code holds no coin name."""
    table, clusters = return_case(tmp_path, SOL, 3, cost_pct=0.05)
    allowed = make_allowed(tmp_path / "allowed.parquet", SOL_DAY)
    code, err = run(table, clusters, allowed, tmp_path / "out", k=3, gap=3, repeats=2, ret=3, cost="fixed",
                    params={"fit_intercept": False},
                    coin_trips=["SOL=0.0005"])  # ruling what_matters_2: its example, 0.05 percent
    assert code == 0, err
    assert all(f["base_score"] > 1 - 1e-9 for f in folds(tmp_path / "out"))


def test_known_return_after_table_cost_c8(tmp_path):
    table, clusters = return_case(tmp_path, SOL, 5, use_table=True)
    allowed = make_allowed(tmp_path / "allowed.parquet", SOL_DAY)
    code, err = run(table, clusters, allowed, tmp_path / "out", k=3, gap=5, repeats=2, ret=5, cost="table",
                    params={"fit_intercept": False})
    assert code == 0, err
    assert all(f["base_score"] > 1 - 1e-9 for f in folds(tmp_path / "out"))


def test_known_every_row_without_target_gives_empty_tables_and_fail(tmp_path):
    cols, mapping = planted(np.random.default_rng(8))
    cols[TGT] = [None] * 1440
    table = make_table(tmp_path / "in.parquet", cols)
    clusters = make_clusters(tmp_path / "clusters.parquet", mapping)
    allowed = make_allowed(tmp_path / "allowed.parquet", SOL_DAY)
    run(table, clusters, allowed, tmp_path / "out", k=3, gap=5, repeats=2)
    assert read(tmp_path / "out" / "folds.parquet").num_rows == 0
    assert read(tmp_path / "out" / "clusters.parquet").num_rows == 0
    assert set(FOLD_COLS) <= set(read(tmp_path / "out" / "folds.parquet").column_names)
    assert receipt(tmp_path / "out")["result"] == "FAIL"


# ---------------------------------------------------------------- planted inputs

def test_planted_reading_missing_from_table_refused_c7(tmp_path):
    table, _, allowed, _, mapping = case(tmp_path, np.random.default_rng(9))
    clusters = make_clusters(tmp_path / "c2.parquet", {**mapping, "no_such_reading": 4})
    code, err = run(table, clusters, allowed, tmp_path / "out")
    refused(tmp_path / "out", code, err)


def test_planted_coin_day_not_in_allowed_refused_c7(tmp_path):
    table, clusters, _, _, _ = case(tmp_path, np.random.default_rng(10))
    allowed = make_allowed(tmp_path / "a2.parquet", [("SOL", datetime.date(2025, 10, 13)),
                                                     ("BTC", datetime.date(2025, 10, 14))])
    code, err = run(table, clusters, allowed, tmp_path / "out")
    refused(tmp_path / "out", code, err)


def test_planted_one_row_on_another_day_refused_c7(tmp_path):
    table, clusters, allowed, _, _ = case(tmp_path, np.random.default_rng(11))
    s = read(table).column("minute_t").to_pylist()
    s[500] += 3 * 86400
    set_times(table, s)
    code, err = run(table, clusters, allowed, tmp_path / "out")
    refused(tmp_path / "out", code, err)


def test_planted_model_outside_sklearn_refused_c6(tmp_path):
    table, clusters, allowed, _, _ = case(tmp_path, np.random.default_rng(12))
    for name in ("collections.OrderedDict", "numpy.polynomial.Polynomial"):
        out = tmp_path / ("out_" + name.split(".")[-1])
        code, err = run(table, clusters, allowed, out, model=name)
        refused(out, code, err)


def test_planted_gap_smaller_than_return_minutes_refused(tmp_path):
    table, clusters = return_case(tmp_path, SOL, 5, cost_pct=0.17)
    allowed = make_allowed(tmp_path / "allowed.parquet", SOL_DAY)
    code, err = run(table, clusters, allowed, tmp_path / "out", gap=4, ret=5, cost="fixed")
    refused(tmp_path / "out", code, err)


def test_planted_fixed_cost_without_round_trip_refused_c8(tmp_path):
    """Ruling what_matters_2: --round-trip has no default; --cost fixed without it stops and writes no tables."""
    table, clusters = return_case(tmp_path, SOL, 3, cost_pct=0.17)
    allowed = make_allowed(tmp_path / "allowed.parquet", SOL_DAY)
    code, err = run(table, clusters, allowed, tmp_path / "out", k=3, gap=3, repeats=2, ret=3, cost="fixed",
                    round_trip=None)
    refused(tmp_path / "out", code, err)


def test_planted_inputs_never_changed_writes_only_in_out_c11(tmp_path):
    table, clusters, allowed, _, _ = case(tmp_path, np.random.default_rng(13))
    before = {p: sha(p) for p in (table, clusters, allowed)}
    files = files_under(tmp_path, tmp_path / "out")
    assert run(table, clusters, allowed, tmp_path / "out", k=3, gap=5, repeats=2)[0] == 0
    assert {p: sha(p) for p in before} == before
    assert files_under(tmp_path, tmp_path / "out") == files


# ---------------------------------------------------------------- cut-off date

def test_cutoff_row_on_1_jun_2026_refused_even_when_allowed_lists_it(tmp_path):
    table, clusters, _, _, _ = case(tmp_path, np.random.default_rng(14))
    s = read(table).column("minute_t").to_pylist()
    s[-1] = CUTOFF + 60
    set_times(table, s)
    allowed = make_allowed(tmp_path / "a2.parquet", SOL_DAY + [("SOL", datetime.date(2026, 5, 31)),
                                                               ("SOL", datetime.date(2026, 6, 1))])
    code, err = run(table, clusters, allowed, tmp_path / "out")
    refused(tmp_path / "out", code, err)


# ---------------------------------------------------------------- random inputs

@settings(max_examples=6, deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture])
@given(seed=st.integers(0, 2**31 - 1), k=st.integers(2, 5), gap=st.integers(0, 20), repeats=st.integers(1, 3))
def test_property_one_row_per_cluster_fold_and_aggregates_c1_c2_c4_c12(tmp_path_factory, seed, k, gap, repeats):
    tmp = tmp_path_factory.mktemp("p")
    table, clusters, allowed, _, _ = case(tmp, np.random.default_rng(seed), n=600)
    outs = [tmp / "o1", tmp / "o2"]
    for o in outs:
        code, err = run(table, clusters, allowed, o, k=k, gap=gap, repeats=repeats, seed=seed % 1000)
        assert code == 0, err
    fr = folds(outs[0])
    assert len(fr) == 3 * k
    for f in fr:
        tr, te = splits(600, k, gap)[f["fold"]]
        assert (f["n_train"], f["n_test"]) == (len(tr), len(te))
    check_aggregate(outs[0], k)
    assert read(outs[0] / "folds.parquet").equals(read(outs[1] / "folds.parquet"))
    assert read(outs[0] / "clusters.parquet").equals(read(outs[1] / "clusters.parquet"))


@settings(max_examples=5, deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture])
@given(seed=st.integers(0, 2**31 - 1), scale=st.floats(0.5, 3.0))
def test_property_cluster_with_the_signal_beats_noise_c5(tmp_path_factory, seed, scale):
    tmp = tmp_path_factory.mktemp("s")
    rng = np.random.default_rng(seed)
    cols, mapping = planted(rng, n=800)
    cols[TGT] = scale * np.asarray(cols[TGT])
    table = make_table(tmp / "in.parquet", cols, n=800)
    clusters = make_clusters(tmp / "clusters.parquet", mapping)
    allowed = make_allowed(tmp / "allowed.parquet", SOL_DAY)
    code, err = run(table, clusters, allowed, tmp / "out", k=3, gap=5, repeats=3, seed=1)
    assert code == 0, err
    d = drops(tmp / "out")
    assert d[1] > d[3] + NEAR_ZERO and d[2] > d[3]


# ---------------------------------------------------------------- recount by separate code

def test_recount_one_reading_clusters_equal_sklearn_permutation_importance_c3_c4(tmp_path):
    rng = np.random.default_rng(15)
    n = 1440
    xs = rng.normal(0, 1, (n, 4))
    cols = {R[i]: xs[:, i] for i in range(4)}
    cols[TGT] = xs @ np.array([1.0, 0.5, 0.25, 0.0]) + rng.normal(0, 0.3, n)
    table = make_table(tmp_path / "in.parquet", cols)
    clusters = make_clusters(tmp_path / "clusters.parquet", {R[i]: i + 1 for i in range(4)})
    allowed = make_allowed(tmp_path / "allowed.parquet", SOL_DAY)
    code, err = run(table, clusters, allowed, tmp_path / "out", k=4, gap=10, repeats=4, seed=11)
    assert code == 0, err
    y = np.asarray(cols[TGT])
    for f in folds(tmp_path / "out"):
        tr, te = splits(n, 4, 10)[f["fold"]]
        m = LinearRegression().fit(xs[tr], y[tr])
        pi = permutation_importance(m, xs[te], y[te], n_repeats=4, random_state=11)
        assert abs(f["drop_mean"] - pi.importances_mean[f["cluster"] - 1]) <= 1e-9, f
        assert abs(f["base_score"] - m.score(xs[te], y[te])) <= 1e-9
    check_aggregate(tmp_path / "out", 4)


# ---------------------------------------------------------------- chance line

@settings(max_examples=4, deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture])
@given(seed=st.integers(0, 2**31 - 1))
def test_chance_target_shuffled_every_cluster_near_zero(tmp_path_factory, seed):
    tmp = tmp_path_factory.mktemp("c")
    rng = np.random.default_rng(seed)
    cols, mapping = planted(rng)
    cols[TGT] = rng.permutation(cols[TGT])
    table = make_table(tmp / "in.parquet", cols)
    clusters = make_clusters(tmp / "clusters.parquet", mapping)
    allowed = make_allowed(tmp / "allowed.parquet", SOL_DAY)
    code, err = run(table, clusters, allowed, tmp / "out", k=4, gap=10, repeats=3, seed=2)
    assert code == 0, err
    d = drops(tmp / "out")
    assert all(abs(v) < NEAR_ZERO for v in d.values()), d


# ---------------------------------------------------------------- real cuts

def real_readings(paths):
    """The <store>.<reading> columns that are doubles, never empty and not flat in every cut."""
    files = [pq.ParquetFile(p) for p in paths]
    found = []
    for name in sorted(set.intersection(*[set(f.schema_arrow.names) for f in files])):
        if "." not in name:
            continue
        cs = [f.read(columns=[name]).column(0) for f in files]
        if all(pa.types.is_floating(c.type) and c.null_count == 0 and len(set(c.to_pylist())) > 1 for c in cs):
            found.append(name)
    assert len(found) >= 3, found
    return found


def real_clusters(path, names):
    """Same_readings' shape: one cluster per store prefix (dim4_volume, dim5_positions, ...)."""
    stores = sorted({n.split(".")[0] for n in names})
    return make_clusters(path, {n: stores.index(n.split(".")[0]) + 1 for n in names}), len(stores)


def pooled(paths, out):
    names = real_readings(paths)
    keep = ["coin", "t", "minute_t", "move_1m_pct", "cost_buy_10k", "cost_sell_10k"] + names
    pq.write_table(pa.concat_tables([read(p).select(keep).replace_schema_metadata(None) for p in paths]), out)
    return out, names


def test_speed_four_real_cuts_under_r11_limit(tmp_path):
    table, names = pooled(REAL, tmp_path / "all.parquet")
    clusters, _ = real_clusters(tmp_path / "clusters.parquet", names)
    t0 = time.perf_counter()
    code, err = run(table, clusters, guard_days(tmp_path / "allowed.parquet"), tmp_path / "out", k=5, gap=15,
                    repeats=3, ret=15, cost="table")
    took = time.perf_counter() - t0
    assert code == 0, err
    assert took < R11_LIMIT_S, took


def test_real_four_coins_pooled_return_target_c8_c10(tmp_path):
    table, names = pooled(REAL, tmp_path / "all.parquet")
    clusters, nc = real_clusters(tmp_path / "clusters.parquet", names)
    for cost in ("fixed", "table"):
        out = tmp_path / ("out_" + cost)
        code, err = run(table, clusters, guard_days(tmp_path / "allowed.parquet"), out, k=4, gap=10, repeats=2,
                        ret=10, cost=cost)
        assert code == 0, (cost, err)
        assert len(folds(out)) == nc * 4
        check_aggregate(out, 4)
        r = receipt(out)
        assert (r["n_cases"], r["n_fail"]) == (nc * 4, r["n_cases"] - r["n_pass"])


def test_real_each_cut_as_stored_c10(tmp_path):
    allowed = guard_days(tmp_path / "allowed.parquet")
    for cut in REAL:
        names = real_readings([cut])
        clusters, nc = real_clusters(tmp_path / (cut.stem + "_cl.parquet"), names)
        out = tmp_path / cut.stem
        code, err = run(cut, clusters, allowed, out, k=3, gap=5, repeats=2, ret=5, cost="table")
        assert code == 0, (cut.name, err)
        fr = folds(out)
        assert len(fr) == nc * 3
        assert all(f["n_train"] > 0 and f["n_test"] > 0 for f in fr)
        assert receipt(out)["check"] == "what_matters"


def test_real_day_edge_minute_ending_at_midnight_belongs_to_the_day_before(tmp_path):
    """The real SOL cut holds (d0, d0+86400]: its last row ends at 00:00 of the next day and belongs to d0, so an
    ALLOWED list holding only SOL d0 lets the whole cut run; moving that row one minute on makes it refused."""
    mt = read(SOL).column("minute_t").to_pylist()
    d0 = (min(mt) // 86400) * 86400
    assert min(mt) > d0 and max(mt) == d0 + 86400
    names = real_readings([SOL])
    clusters, nc = real_clusters(tmp_path / "clusters.parquet", names)
    allowed = make_allowed(tmp_path / "allowed.parquet", SOL_DAY)
    code, err = run(SOL, clusters, allowed, tmp_path / "out", k=3, gap=5, repeats=2, ret=5, cost="table")
    assert code == 0, err
    assert len(folds(tmp_path / "out")) == nc * 3
    late = tmp_path / "late.parquet"
    pq.write_table(read(SOL), late)
    s = list(mt)
    s[s.index(d0 + 86400)] = d0 + 86400 + 60
    set_times(late, s)
    code, err = run(late, clusters, allowed, tmp_path / "out_late", k=3, gap=5, repeats=2, ret=5, cost="table")
    refused(tmp_path / "out_late", code, err)
