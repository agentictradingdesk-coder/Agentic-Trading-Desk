"""T2 tests for explain_model (tester5, 8 Dec 2026), written before the code from SCOPE.md, the card, answers.toml
(claims stamped at J1) and lab owner ruling 1 (testlab/rulings/explain_model_1.md).

The tool is run in-process as explain_model.main(argv) (ARCHITECTURE L6: main, exit code); a SystemExit is read as
the exit code. Made-up tables copy the real cut's schema (coin, minute_t and real reading columns of
testlab/real_cases/cuts/CUT_SOL_20251014.parquet). Models are LightGBM Boosters (lightgbm.train) and, for the linear
known answer, scikit-learn linear models. The recount uses shap directly and plain numpy, never the tool's code.
"""

import hashlib
import itertools
import math
import pickle
import time
from pathlib import Path

import lightgbm
import numpy as np
import pyarrow as pa
import pyarrow.parquet as pq
import pytest
import shap
from hypothesis import HealthCheck, given, settings
from hypothesis import strategies as st

HOME = Path(__file__).resolve().parent.parent
LAB = next(p for p in HOME.parents if (p / "testlab" / "keeper" / "keeper.py").exists())
CUTS = LAB / "testlab" / "real_cases" / "cuts"
SOL = CUTS / "CUT_SOL_20251014.parquet"
BTC = CUTS / "CUT_BTC_20251125.parquet"
ETH = CUTS / "CUT_ETH_20260309.parquet"
HYPE = CUTS / "CUT_HYPE_20260101.parquet"
CUTOFF = 1780272000  # 2026-06-01 00:00 UTC (ruling point 2)
DAY = 86400
EXAMPLE = itertools.count()


# ---------- helpers ----------

def run(args):
    import explain_model
    try:
        rc = explain_model.main([str(a) for a in args])
    except SystemExit as done:
        rc = done.code
    return 0 if rc is None else rc


def fp(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def read(path):
    return pq.ParquetFile(path).read()


def receipt(out):
    found = sorted(Path(out).rglob("receipt*.parquet"))
    assert len(found) == 1, found
    return read(found[0]).to_pylist()[0]


def day_of(minute_t):
    """Guard day edges (d0, d0+86400]: a minute ending at 00:00 belongs to the day before."""
    return (int(minute_t) - 1) // DAY


def real_readings():
    """Real float64 reading columns of the SOL cut that also are float64 in the other three cuts, mostly filled."""
    sol = read(SOL)
    others = [pq.ParquetFile(p).schema_arrow for p in (BTC, ETH, HYPE)]
    names = []
    for f in sol.schema:
        if f.type != pa.float64() or "." not in f.name or not f.name.split(".")[0] in (
                "dim7_book", "dim4_volume", "dim5_positions", "dim6_forced", "price_words"):
            continue
        if any(s.get_field_index(f.name) < 0 or s.field(f.name).type != pa.float64() for s in others):
            continue
        col = np.array(sol.column(f.name).to_pylist(), dtype=float)
        if np.isnan(col).mean() < 0.2 and np.nanstd(col) > 0:
            names.append(f.name)
        if len(names) == 4:
            break
    assert len(names) >= 2, names
    return names


READINGS = real_readings()
SCHEMA = read(SOL).schema


def make_table(path, coin, minute_t, values, readings=None):
    """A made-up table with the real cut's types: coin and minute_t and the reading columns as stored."""
    readings = readings or READINGS
    fields = [SCHEMA.field("coin"), SCHEMA.field("minute_t")] + [SCHEMA.field(r) for r in readings]
    cols = [pa.array([coin] * len(minute_t)).cast(SCHEMA.field("coin").type),
            pa.array(np.asarray(minute_t, dtype=np.int64))]
    cols += [pa.array(np.asarray(values)[:, i], type=pa.float64()) for i in range(len(readings))]
    pq.write_table(pa.Table.from_arrays(cols, schema=pa.schema(fields)), path)
    return path


def minutes(day0, n, start=1):
    """n minute ends inside the guard day starting at day0 (unix s of 00:00)."""
    return [day0 + 60 * (start + i) for i in range(n)]


D_FIT = 1760400000 + 2 * DAY   # 16 Oct 2025 00:00 UTC: fitted day
D_EXP = 1760400000 + 4 * DAY   # 18 Oct 2025 00:00 UTC: explained day


def fit_booster(n=400, seed=0, binary=False):
    rng = np.random.default_rng(seed)
    x = rng.normal(size=(n, len(READINGS)))
    raw = 1.5 * x[:, 0] - 2.0 * x[:, 1] + (0.5 * x[:, 2] * x[:, 0] if x.shape[1] > 2 else 0)
    params = {"verbose": -1, "num_leaves": 8, "min_data_in_leaf": 10, "seed": seed, "deterministic": True}
    if binary:
        params["objective"] = "binary"
        y = (raw + rng.normal(scale=0.5, size=n) > 0).astype(float)
    else:
        params["objective"] = "regression"
        y = raw + rng.normal(scale=0.1, size=n)
    return lightgbm.train(params, lightgbm.Dataset(x, y, feature_name=list(READINGS)), num_boost_round=25), x


@pytest.fixture(scope="module")
def case(tmp_path_factory):
    """A tree model, its background rows (fitted day) and rows to explain (another day)."""
    root = tmp_path_factory.mktemp("case")
    booster, x_fit = fit_booster()
    model = root / "model.pkl"
    model.write_bytes(pickle.dumps(booster))
    bg_x = x_fit[:300]
    bg = make_table(root / "bg.parquet", "SOL", minutes(D_FIT, 300), bg_x)
    rng = np.random.default_rng(7)
    rows_x = rng.normal(size=(40, len(READINGS)))
    rows = make_table(root / "rows.parquet", "SOL", minutes(D_EXP, 40), rows_x)
    return {"root": root, "booster": booster, "model": model, "bg": bg, "bg_x": bg_x, "rows": rows,
            "rows_x": rows_x, "rows_t": minutes(D_EXP, 40)}


def args_for(model, rows, bg, out, readings=None):
    a = ["--model", model, "--rows", rows]
    if bg is not None:
        a += ["--background", bg]
    return a + ["--readings", ",".join(readings or READINGS), "--out", out]


def shap_table(out):
    t = read(Path(out) / "shap_values.parquet")
    return t, t.to_pylist()


def matrix(rows_list, times, readings=None, field="shap_value"):
    readings = readings or READINGS
    at = {(r["minute_t"], r["reading"]): r[field] for r in rows_list if r["output"] == 0}
    return np.array([[at[(t, n)] for n in readings] for t in times], dtype=float)


def direct_tree_shap(booster, bg_x, x):
    ex = shap.TreeExplainer(booster, data=bg_x, feature_perturbation="interventional")
    vals = ex.shap_values(x)
    vals = np.asarray(vals[0] if isinstance(vals, list) else vals, dtype=float)
    base = float(np.ravel(ex.expected_value)[0])
    return vals, base


def assert_refused(out, rc):
    assert rc != 0
    assert not (Path(out) / "shap_values.parquet").exists()
    assert not (Path(out) / "importance.parquet").exists()
    assert receipt(out)["result"] == "FAIL"


# ---------- known answers ----------

def test_known_one_row_per_row_reading_output_with_types(case, tmp_path):
    out = tmp_path / "out"
    assert run(args_for(case["model"], case["rows"], case["bg"], out)) == 0
    t, rows = shap_table(out)
    assert t.schema.field("minute_t").type == pa.int64()
    assert t.schema.field("shap_value").type == pa.float64()
    assert t.schema.field("base_value").type == pa.float64()
    assert t.schema.field("output").type == pa.int64()
    keys = [(r["coin"], r["minute_t"], r["reading"], r["output"]) for r in rows]
    assert len(keys) == len(set(keys)) == 40 * len(READINGS)
    assert set(keys) == {("SOL", m, n, 0) for m in case["rows_t"] for n in READINGS}


def test_known_values_equal_shap_tree_explainer_and_add_up(case, tmp_path):
    out = tmp_path / "out"
    assert run(args_for(case["model"], case["rows"], case["bg"], out)) == 0
    _, rows = shap_table(out)
    got = matrix(rows, case["rows_t"])
    want, base = direct_tree_shap(case["booster"], case["bg_x"], case["rows_x"])
    np.testing.assert_allclose(got, want, rtol=1e-6, atol=1e-9)
    bases = {r["base_value"] for r in rows}
    assert len(bases) == 1 and math.isclose(bases.pop(), base, rel_tol=1e-9, abs_tol=1e-12)
    raw = case["booster"].predict(case["rows_x"], raw_score=True)
    np.testing.assert_allclose(base + got.sum(axis=1), raw, rtol=1e-6, atol=1e-7)


def test_known_regression_has_no_chance_pct(case, tmp_path):
    out = tmp_path / "out"
    assert run(args_for(case["model"], case["rows"], case["bg"], out)) == 0
    _, rows = shap_table(out)
    assert all(r["chance_pct"] is None or math.isnan(r["chance_pct"]) for r in rows)


def test_known_binary_raw_log_odds_and_chance_pct_read_only(tmp_path):
    booster, x_fit = fit_booster(seed=3, binary=True)
    model = tmp_path / "m.pkl"
    model.write_bytes(pickle.dumps(booster))
    bg = make_table(tmp_path / "bg.parquet", "ETH", minutes(D_FIT, 200), x_fit[:200])
    x = np.random.default_rng(11).normal(size=(25, len(READINGS)))
    times = minutes(D_EXP, 25)
    rows = make_table(tmp_path / "rows.parquet", "ETH", times, x)
    out = tmp_path / "out"
    assert run(args_for(model, rows, bg, out)) == 0
    _, got = shap_table(out)
    vals = matrix(got, times)
    want, base = direct_tree_shap(booster, x_fit[:200], x)
    np.testing.assert_allclose(vals, want, rtol=1e-6, atol=1e-9)
    raw = booster.predict(x, raw_score=True)  # log-odds
    np.testing.assert_allclose(base + vals.sum(axis=1), raw, rtol=1e-6, atol=1e-7)
    chance = matrix(got, times, field="chance_pct")
    for i in range(len(times)):
        assert np.allclose(chance[i], 100.0 / (1.0 + math.exp(-raw[i])), rtol=1e-6)
    # the shap value stays on the raw scale: it is never the chance
    assert not np.allclose(vals.sum(axis=1) + base, chance[:, 0])


def test_known_linear_model_beta_times_x_minus_background_mean(tmp_path):
    linear_model = pytest.importorskip("sklearn.linear_model")
    rng = np.random.default_rng(5)
    x_fit = rng.normal(loc=2.0, size=(300, len(READINGS)))
    beta = np.arange(1, len(READINGS) + 1, dtype=float) * np.array([1, -1, 1, -1][:len(READINGS)])
    y = x_fit @ beta + 0.3
    lm = linear_model.LinearRegression().fit(x_fit, y)
    model = tmp_path / "lin.pkl"
    model.write_bytes(pickle.dumps(lm))
    bg_x = x_fit[:250]
    bg = make_table(tmp_path / "bg.parquet", "BTC", minutes(D_FIT, 250), bg_x)
    x = rng.normal(size=(30, len(READINGS)))
    times = minutes(D_EXP, 30)
    rows = make_table(tmp_path / "rows.parquet", "BTC", times, x)
    out = tmp_path / "out"
    assert run(args_for(model, rows, bg, out)) == 0
    _, got = shap_table(out)
    want = lm.coef_ * (x - bg_x.mean(axis=0))
    np.testing.assert_allclose(matrix(got, times), want, rtol=1e-6, atol=1e-8)
    base = {r["base_value"] for r in got}
    assert len(base) == 1
    np.testing.assert_allclose(base.pop() + want.sum(axis=1), lm.predict(x), rtol=1e-6, atol=1e-8)


def test_known_logistic_model_on_log_odds(tmp_path):
    linear_model = pytest.importorskip("sklearn.linear_model")
    rng = np.random.default_rng(8)
    x_fit = rng.normal(size=(400, len(READINGS)))
    y = (x_fit[:, 0] - x_fit[:, 1] + rng.normal(scale=0.3, size=400) > 0).astype(int)
    lr = linear_model.LogisticRegression().fit(x_fit, y)
    model = tmp_path / "lr.pkl"
    model.write_bytes(pickle.dumps(lr))
    bg_x = x_fit[:300]
    bg = make_table(tmp_path / "bg.parquet", "SOL", minutes(D_FIT, 300), bg_x)
    x = rng.normal(size=(20, len(READINGS)))
    times = minutes(D_EXP, 20)
    rows = make_table(tmp_path / "rows.parquet", "SOL", times, x)
    out = tmp_path / "out"
    assert run(args_for(model, rows, bg, out)) == 0
    _, got = shap_table(out)
    vals = matrix(got, times)
    np.testing.assert_allclose(vals, lr.coef_[0] * (x - bg_x.mean(axis=0)), rtol=1e-6, atol=1e-8)
    base = {r["base_value"] for r in got}.pop()
    np.testing.assert_allclose(base + vals.sum(axis=1), lr.decision_function(x), rtol=1e-6, atol=1e-8)
    chance = matrix(got, times, field="chance_pct")[:, 0]
    np.testing.assert_allclose(chance, 100.0 * lr.predict_proba(x)[:, 1], rtol=1e-6)


def test_known_background_at_most_1000_rows_sampled(tmp_path):
    """Linear model, one reading: the background mean the tool used is x - shap / beta. With 999 background rows it is
    the mean of all of them; with 1500 distinct values it is the mean of a sample, which (almost surely) is not the
    mean of all 1500, and is the mean of 1000 of the values."""
    linear_model = pytest.importorskip("sklearn.linear_model")
    one = READINGS[:1]
    for n_bg, sampled in ((999, False), (1500, True)):
        vals = np.arange(n_bg, dtype=float).reshape(-1, 1)
        lm = linear_model.LinearRegression().fit(vals, 2.0 * vals[:, 0] + 1.0)
        model = tmp_path / f"lin{n_bg}.pkl"
        model.write_bytes(pickle.dumps(lm))
        bg = make_table(tmp_path / f"bg{n_bg}.parquet", "SOL",
                        [D_FIT - 3 * DAY + 60 * (i + 1) for i in range(n_bg)], vals, one)
        x = np.array([[10.0], [20.0], [30.0]])
        times = minutes(D_EXP, 3)
        rows = make_table(tmp_path / f"rows{n_bg}.parquet", "SOL", times, x, one)
        out = tmp_path / f"out{n_bg}"
        assert run(args_for(model, rows, bg, out, one)) == 0
        _, got = shap_table(out)
        used_mean = x[:, 0] - matrix(got, times, one)[:, 0] / lm.coef_[0]
        assert np.allclose(used_mean, used_mean[0], atol=1e-6)
        if sampled:
            assert not math.isclose(used_mean[0], vals.mean(), abs_tol=1e-6)
            total = used_mean[0] * 1000
            assert math.isclose(total, round(total), abs_tol=1e-3)
            assert 499500 - 1e-3 <= total <= 999500 + 1e-3  # sum of 1000 distinct values of 0..1499
        else:
            assert math.isclose(used_mean[0], vals.mean(), abs_tol=1e-6)


def test_known_receipt_counts(case, tmp_path):
    out = tmp_path / "out"
    assert run(args_for(case["model"], case["rows"], case["bg"], out)) == 0
    rc = receipt(out)
    assert rc["check"] == "explain_model"
    assert rc["result"] == "PASS"
    assert (rc["n_cases"], rc["n_pass"], rc["n_fail"]) == (40, 40, 0)
    assert rc["input_fp"]


def test_known_several_rows_and_background_files(case, tmp_path):
    """--rows and --background take comma-separated files; each explained row keeps its own coin and minute_t."""
    rows2 = make_table(tmp_path / "rows2.parquet", "BTC", minutes(D_EXP, 10), case["rows_x"][:10])
    bg2 = make_table(tmp_path / "bg2.parquet", "BTC", minutes(D_FIT, 50), case["bg_x"][:50])
    out = tmp_path / "out"
    assert run(args_for(case["model"], f"{case['rows']},{rows2}", f"{case['bg']},{bg2}", out)) == 0
    _, rows = shap_table(out)
    keys = {(r["coin"], r["minute_t"]) for r in rows}
    assert keys == {("SOL", m) for m in case["rows_t"]} | {("BTC", m) for m in minutes(D_EXP, 10)}
    assert receipt(out)["n_cases"] == 50


# ---------- planted inputs ----------

def test_planted_no_background_refused(case, tmp_path):
    out = tmp_path / "out"
    assert_refused(out, run(args_for(case["model"], case["rows"], None, out)))


def test_planted_background_on_an_explained_coin_day_refused(case, tmp_path):
    bad = make_table(tmp_path / "bg_bad.parquet", "SOL", minutes(D_EXP, 5, start=600), case["bg_x"][:5])
    out = tmp_path / "out"
    assert_refused(out, run(args_for(case["model"], case["rows"], f"{case['bg']},{bad}", out)))


def test_planted_same_day_other_coin_is_not_an_explained_coin_day(case, tmp_path):
    other = make_table(tmp_path / "bg_eth.parquet", "ETH", minutes(D_EXP, 50), case["bg_x"][:50])
    out = tmp_path / "out"
    assert run(args_for(case["model"], case["rows"], other, out)) == 0


def test_planted_missing_named_reading_refused(case, tmp_path):
    out = tmp_path / "out"
    assert_refused(out, run(args_for(case["model"], case["rows"], case["bg"], out,
                                     READINGS[:-1] + ["dim7_book.no_such_reading"])))


def test_planted_reading_not_numeric_refused(case, tmp_path):
    t = read(case["rows"])
    i = t.schema.get_field_index(READINGS[0])
    t = t.set_column(i, pa.field(READINGS[0], pa.string()), pa.array([str(v) for v in case["rows_x"][:, 0]]))
    bad = tmp_path / "rows_text.parquet"
    pq.write_table(t, bad)
    out = tmp_path / "out"
    assert_refused(out, run(args_for(case["model"], bad, case["bg"], out)))


@pytest.mark.parametrize("drop", ["coin", "minute_t"])
def test_planted_file_without_coin_or_minute_t_refused(case, tmp_path, drop):
    t = read(case["rows"])
    bad = tmp_path / f"no_{drop}.parquet"
    pq.write_table(t.drop_columns([drop]), bad)
    out = tmp_path / "out"
    assert_refused(out, run(args_for(case["model"], bad, case["bg"], out)))
    t = read(case["bg"])
    bad_bg = tmp_path / f"bg_no_{drop}.parquet"
    pq.write_table(t.drop_columns([drop]), bad_bg)
    out2 = tmp_path / "out2"
    assert_refused(out2, run(args_for(case["model"], case["rows"], bad_bg, out2)))


def test_planted_model_file_that_does_not_load_refused(case, tmp_path):
    bad = tmp_path / "broken.pkl"
    bad.write_bytes(b"this is not a pickle")
    out = tmp_path / "out"
    assert_refused(out, run(args_for(bad, case["rows"], case["bg"], out)))


def test_planted_guard_argument_does_not_exist(case, tmp_path):
    out = tmp_path / "out"
    rc = run(args_for(case["model"], case["rows"], case["bg"], out) + ["--guard", "guard_v9g.py"])
    assert rc != 0
    assert not (out / "shap_values.parquet").exists()


def test_planted_inputs_never_changed_and_same_output_twice(case, tmp_path):
    before = [fp(p) for p in (case["model"], case["rows"], case["bg"])]
    a, b = tmp_path / "a", tmp_path / "b"
    assert run(args_for(case["model"], case["rows"], case["bg"], a)) == 0
    assert run(args_for(case["model"], case["rows"], case["bg"], b)) == 0
    assert [fp(p) for p in (case["model"], case["rows"], case["bg"])] == before
    for name in ("shap_values.parquet", "importance.parquet"):
        assert read(a / name).equals(read(b / name))


def test_planted_one_cell_change_moves_only_its_row(case, tmp_path):
    x2 = case["rows_x"].copy()
    x2[3, 0] += 3.0
    rows2 = make_table(tmp_path / "rows_changed.parquet", "SOL", case["rows_t"], x2)
    a, b = tmp_path / "a", tmp_path / "b"
    assert run(args_for(case["model"], case["rows"], case["bg"], a)) == 0
    assert run(args_for(case["model"], rows2, case["bg"], b)) == 0
    va, vb = matrix(shap_table(a)[1], case["rows_t"]), matrix(shap_table(b)[1], case["rows_t"])
    keep = [i for i in range(40) if i != 3]
    np.testing.assert_array_equal(va[keep], vb[keep])
    assert not np.allclose(va[3], vb[3])


# ---------- cut-off (second lock, ruling point 2) ----------

@pytest.mark.parametrize("where", ["rows", "background"])
def test_cutoff_minute_on_or_after_1_june_2026_refused_naming_it(case, tmp_path, capsys, where):
    late = CUTOFF + 120
    times = [CUTOFF - 60, late]
    late_file = make_table(tmp_path / "late.parquet", "SOL", times, case["rows_x"][:2])
    out = tmp_path / "out"
    a = args_for(case["model"], late_file if where == "rows" else case["rows"],
                 late_file if where == "background" else case["bg"], out)
    rc = run(a)
    assert_refused(out, rc)
    err = capsys.readouterr()
    text = err.err + err.out
    assert str(late) in text or "2026-06-01T00:02" in text or "2026-06-01 00:02" in text


def test_cutoff_first_minute_of_june_refused_last_of_may_kept(case, tmp_path):
    edge = make_table(tmp_path / "edge.parquet", "SOL", [CUTOFF], case["rows_x"][:1])
    out = tmp_path / "out"
    assert_refused(out, run(args_for(case["model"], edge, case["bg"], out)))
    may = make_table(tmp_path / "may.parquet", "SOL", [CUTOFF - 60], case["rows_x"][:1])
    out2 = tmp_path / "out2"
    assert run(args_for(case["model"], may, case["bg"], out2)) == 0
    assert {r["minute_t"] for r in shap_table(out2)[1]} == {CUTOFF - 60}


# ---------- recount by separate code ----------

def test_recount_importance_is_mean_abs_of_shap_values(case, tmp_path):
    out = tmp_path / "out"
    assert run(args_for(case["model"], case["rows"], case["bg"], out)) == 0
    _, rows = shap_table(out)
    imp = read(out / "importance.parquet")
    assert imp.schema.field("mean_abs_shap").type == pa.float64()
    got = {(r["reading"], r["output"]): r["mean_abs_shap"] for r in imp.to_pylist()}
    assert len(got) == imp.num_rows == len(READINGS)
    sums, counts = {}, {}
    for r in rows:
        k = (r["reading"], r["output"])
        sums[k] = sums.get(k, 0.0) + abs(r["shap_value"])
        counts[k] = counts.get(k, 0) + 1
    assert set(got) == set(sums)
    for k, s in sums.items():
        assert math.isclose(got[k], s / counts[k], rel_tol=1e-9, abs_tol=1e-12)


def test_recount_additivity_from_the_loaded_model(case, tmp_path):
    out = tmp_path / "out"
    assert run(args_for(case["model"], case["rows"], case["bg"], out)) == 0
    _, rows = shap_table(out)
    loaded = pickle.loads(case["model"].read_bytes())
    raw = loaded.predict(case["rows_x"], raw_score=True)
    by_t = {}
    for r in rows:
        s, b = by_t.get(r["minute_t"], (0.0, r["base_value"]))
        by_t[r["minute_t"]] = (s + r["shap_value"], b)
    for t, want in zip(case["rows_t"], raw):
        s, b = by_t[t]
        assert abs(b + s - want) <= 1e-6 * max(1.0, abs(want))


# ---------- random inputs ----------

@settings(max_examples=15, deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture])
@given(n=st.integers(min_value=1, max_value=25), seed=st.integers(min_value=0, max_value=10_000))
def test_property_rows_add_up_and_importance_is_mean_abs(case, tmp_path, n, seed):
    rng = np.random.default_rng(seed)
    x = rng.normal(scale=2.0, size=(n, len(READINGS)))
    times = minutes(D_EXP, n, start=1 + seed % 500)
    d = tmp_path / f"p{next(EXAMPLE)}"
    d.mkdir()
    rows = make_table(d / "rows.parquet", "HYPE", times, x)
    out = d / "out"
    assert run(args_for(case["model"], rows, case["bg"], out)) == 0
    _, got = shap_table(out)
    assert len(got) == n * len(READINGS)
    vals = matrix(got, times)
    base = got[0]["base_value"]
    raw = case["booster"].predict(x, raw_score=True)
    np.testing.assert_allclose(base + vals.sum(axis=1), raw, rtol=1e-6, atol=1e-7)
    imp = {r["reading"]: r["mean_abs_shap"] for r in read(out / "importance.parquet").to_pylist()}
    for j, name in enumerate(READINGS):
        assert math.isclose(imp[name], float(np.abs(vals[:, j]).mean()), rel_tol=1e-9, abs_tol=1e-12)


# ---------- real cuts (REAL GATE, ruling point 4) ----------

def fit_on_real(paths, tmp_path):
    """A tree model fitted on real cuts: readings -> next minute's move_1m_pct."""
    xs, ys = [], []
    for p in paths:
        t = read(p)
        x = np.column_stack([np.array(t.column(r).to_pylist(), dtype=float) for r in READINGS])
        y = np.array(t.column("move_1m_pct").to_pylist(), dtype=float)
        y = np.append(y[1:], np.nan)
        ok = ~np.isnan(y)
        xs.append(x[ok])
        ys.append(y[ok])
    params = {"objective": "regression", "verbose": -1, "num_leaves": 8, "min_data_in_leaf": 30, "seed": 1,
              "deterministic": True}
    booster = lightgbm.train(params, lightgbm.Dataset(np.vstack(xs), np.concatenate(ys),
                                                       feature_name=list(READINGS)), num_boost_round=20)
    model = tmp_path / "real_model.pkl"
    model.write_bytes(pickle.dumps(booster))
    return booster, model


def test_real_sol_cut_explained_on_btc_eth_background(tmp_path):
    booster, model = fit_on_real([BTC, ETH], tmp_path)
    before = [fp(p) for p in (SOL, BTC, ETH)]
    out = tmp_path / "out"
    assert run(args_for(model, SOL, f"{BTC},{ETH}", out)) == 0
    sol = read(SOL)
    times = sol.column("minute_t").to_pylist()
    t, rows = shap_table(out)
    assert t.schema.field("minute_t").type == pa.int64()
    assert len(rows) == len(times) * len(READINGS)
    assert {r["coin"] for r in rows} == set(sol.column("coin").to_pylist())
    assert {r["minute_t"] for r in rows} == set(times)
    x = np.column_stack([np.array(sol.column(r).to_pylist(), dtype=float) for r in READINGS])
    raw = booster.predict(x, raw_score=True)
    vals = matrix(rows, times)
    base = rows[0]["base_value"]
    np.testing.assert_allclose(base + vals.sum(axis=1), raw, rtol=1e-6, atol=1e-7)
    rc = receipt(out)
    assert rc["result"] == "PASS" and rc["n_cases"] == len(times) and rc["n_fail"] == 0
    assert [fp(p) for p in (SOL, BTC, ETH)] == before


def test_real_day_edge_midnight_minute_belongs_to_the_day_before(tmp_path):
    """The SOL cut's last minute ends at 00:00 of 15 Oct 2025 and so belongs to 14 Oct. Explain the SOL cut; a
    background made of its own real rows moved one day later is accepted (all on 15 Oct), but moved one day less one
    minute its first row ends at 00:00 of 15 Oct, which is 14 Oct, an explained coin-day: refused."""
    booster, model = fit_on_real([BTC, HYPE], tmp_path)
    sol = read(SOL)
    times = np.array(sol.column("minute_t").to_pylist(), dtype=np.int64)
    d0 = day_of(times.min())
    assert {day_of(t) for t in times} == {d0}
    assert int(times.max()) == (d0 + 1) * DAY  # the midnight minute is in the cut and in its day
    x = np.column_stack([np.array(sol.column(r).to_pylist(), dtype=float) for r in READINGS])
    coin = sol.column("coin").to_pylist()[0]
    ok_bg = make_table(tmp_path / "bg_next_day.parquet", coin, times + DAY, x)
    out = tmp_path / "ok"
    assert run(args_for(model, SOL, ok_bg, out)) == 0
    bad_bg = make_table(tmp_path / "bg_edge.parquet", coin, times + DAY - 60, x)
    assert day_of(int(times.min()) + DAY - 60) == d0
    out2 = tmp_path / "bad"
    assert_refused(out2, run(args_for(model, SOL, bad_bg, out2)))


@pytest.mark.parametrize("cut", [BTC, ETH, HYPE])
def test_real_other_cuts_explained_as_they_are(cut, tmp_path):
    fit = [p for p in (SOL, BTC, ETH, HYPE) if p != cut][:2]
    booster, model = fit_on_real(fit, tmp_path)
    out = tmp_path / "out"
    assert run(args_for(model, cut, ",".join(str(p) for p in fit), out)) == 0
    t = read(cut)
    times = t.column("minute_t").to_pylist()
    _, rows = shap_table(out)
    x = np.column_stack([np.array(t.column(r).to_pylist(), dtype=float) for r in READINGS])
    np.testing.assert_allclose(rows[0]["base_value"] + matrix(rows, times).sum(axis=1),
                               booster.predict(x, raw_score=True), rtol=1e-6, atol=1e-7)


# ---------- speed ----------

def test_speed_real_day_with_1000_background_rows_under_5_minutes(tmp_path):
    booster, model = fit_on_real([BTC, ETH], tmp_path)
    out = tmp_path / "out"
    t0 = time.monotonic()
    assert run(args_for(model, SOL, f"{BTC},{ETH}", out)) == 0
    assert time.monotonic() - t0 < 300
