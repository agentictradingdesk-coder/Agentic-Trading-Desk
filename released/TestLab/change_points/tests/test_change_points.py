"""T2 tests for change_points, written before the code (tester5, 8 Dec 2026).

Claims from answers.toml command, input, output_row, receipt_fields and lab owner ruling 1
(testlab/rulings/change_points_1.md). The stamped J1 claims still name --rank-corr, --gaps,
n_before/n_after and a coin-day check; ruling 1 point 6 and the contract dropped them, so they are not tested.
Every made-up cut is the real SOL cut with one column rewritten, so its schema is the real one exactly.
The tool is run in-process (change_points.main with sys.argv set) so the lines run and planted faults count.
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
import pytest
import ruptures as rpt
from hypothesis import given, settings
from hypothesis import strategies as st

HOME = Path(__file__).resolve().parent.parent
LAB = next(p for p in HOME.parents if (p / "testlab" / "keeper" / "keeper.py").exists())
CUTS = LAB / "testlab" / "real_cases" / "cuts"
SOL = CUTS / "CUT_SOL_20251014.parquet"
REAL = [SOL, CUTS / "CUT_BTC_20251125.parquet", CUTS / "CUT_ETH_20260309.parquet",
        CUTS / "CUT_HYPE_20260101.parquet"]
OUT_COLS = ["coin", "minute_t", "mean_before", "mean_after"]
CUTOFF = 1780272000
COL = "move_1m_pct"


def read(path):
    return pq.ParquetFile(path).read()


def make_cut(path, values, coin=None, minute_t=None, template=SOL, n=None):
    """The real cut with COL replaced by values (None = empty); optional coin, minute_t, length."""
    t = read(template)
    if n is not None:
        t = t.slice(0, n)
    i = t.schema.get_field_index(COL)
    t = t.set_column(i, t.schema.field(COL), pa.array(values, t.schema.field(COL).type))
    if coin is not None:
        j = t.schema.get_field_index("coin")
        t = t.set_column(j, t.schema.field("coin"), pa.array([coin] * t.num_rows, t.schema.field("coin").type))
    if minute_t is not None:
        j = t.schema.get_field_index("minute_t")
        t = t.set_column(j, t.schema.field("minute_t"), pa.array(minute_t, t.schema.field("minute_t").type))
    pq.write_table(t, path)
    return path


def run(inputs, out, column=COL, method="pelt", model="l2", min_size=2, pen=None, n_bkps=None, extra=()):
    """Run the tool in-process; give (exit code, stderr text)."""
    import change_points  # here, not at the top, so each test fails on its own before the code exists
    argv = ["change_points.py"]
    for p in inputs:
        argv += ["--input", str(p)]
    argv += ["--column", column, "--method", method, "--model", model, "--min-size", str(min_size)]
    if pen is not None:
        argv += ["--pen", str(pen)]
    if n_bkps is not None:
        argv += ["--n-bkps", str(n_bkps)]
    argv += ["--out", str(out), *extra]
    err = io.StringIO()
    old = sys.argv
    sys.argv = argv
    code = 0
    try:
        with contextlib.redirect_stderr(err):
            rc = change_points.main()
        code = int(rc or 0)
    except SystemExit as e:
        code = e.code if isinstance(e.code, int) else (0 if e.code is None else 1)
    finally:
        sys.argv = old
    return code, err.getvalue()


def points(out):
    t = read(Path(out) / "change_points.parquet")
    assert set(OUT_COLS) <= set(t.column_names), t.column_names
    return t


def receipt(out):
    found = sorted(Path(out).glob("*receipt*.parquet"))
    assert len(found) == 1, found
    rows = read(found[0]).to_pylist()
    assert len(rows) == 1
    return rows[0]


def recount(path, column=COL, method="pelt", model="l2", min_size=2, pen=None, n_bkps=None):
    """Separate code: ruptures called directly, segment means by numpy on the non-empty values."""
    t = read(path)
    mt = np.array(t.column("minute_t").to_pylist(), dtype=np.int64)
    v = np.array([np.nan if x is None else x for x in t.column(column).to_pylist()], dtype=np.float64)
    keep = ~np.isnan(v)
    mt, v = mt[keep], v[keep]
    order = np.argsort(mt, kind="stable")
    mt, v = mt[order], v[order]
    cls = rpt.Pelt if method == "pelt" else rpt.Binseg
    algo = cls(model=model, min_size=min_size).fit(v.reshape(-1, 1))
    bk = algo.predict(pen=pen) if pen is not None else algo.predict(n_bkps=n_bkps)
    edges = [0] + list(bk)
    rows = []
    for k in range(1, len(edges) - 1):
        a, b, c = edges[k - 1], edges[k], edges[k + 1]
        rows.append((int(mt[b]), float(np.mean(v[a:b])), float(np.mean(v[b:c]))))
    return rows


def step(n, k, a, b):
    return [a] * k + [b] * (n - k)


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


# ---------------------------------------------------------------- known answers

def test_known_one_step_pelt_found_at_planted_minute(tmp_path):
    cut = make_cut(tmp_path / "c.parquet", step(1440, 600, 0.0, 5.0))
    code, err = run([cut], tmp_path / "out", pen=10)
    assert code == 0, err
    rows = points(tmp_path / "out").to_pylist()
    mt = read(cut).column("minute_t").to_pylist()
    assert len(rows) == 1
    assert rows[0]["minute_t"] == mt[600]
    assert rows[0]["mean_before"] == pytest.approx(0.0, abs=1e-12)
    assert rows[0]["mean_after"] == pytest.approx(5.0, abs=1e-12)
    assert rows[0]["coin"] == read(cut).column("coin")[0].as_py()


def test_known_one_step_binseg_n_bkps(tmp_path):
    cut = make_cut(tmp_path / "c.parquet", step(1440, 900, 2.0, -1.0))
    code, err = run([cut], tmp_path / "out", method="binseg", n_bkps=1)
    assert code == 0, err
    rows = points(tmp_path / "out").to_pylist()
    assert [r["minute_t"] for r in rows] == [read(cut).column("minute_t")[900].as_py()]
    assert rows[0]["mean_before"] == pytest.approx(2.0, abs=1e-12)
    assert rows[0]["mean_after"] == pytest.approx(-1.0, abs=1e-12)


def test_known_two_steps_means_of_each_segment(tmp_path):
    vals = [1.0] * 400 + [4.0] * 500 + [-2.0] * 540
    cut = make_cut(tmp_path / "c.parquet", vals)
    code, err = run([cut], tmp_path / "out", method="binseg", n_bkps=2)
    assert code == 0, err
    rows = points(tmp_path / "out").to_pylist()
    mt = read(cut).column("minute_t").to_pylist()
    assert [r["minute_t"] for r in rows] == [mt[400], mt[900]]
    assert [r["mean_before"] for r in rows] == pytest.approx([1.0, 4.0], abs=1e-12)
    assert [r["mean_after"] for r in rows] == pytest.approx([4.0, -2.0], abs=1e-12)


def test_known_flat_series_gives_zero_rows_with_columns(tmp_path):
    cut = make_cut(tmp_path / "c.parquet", [0.5] * 1440)
    code, err = run([cut], tmp_path / "out", pen=1e9)
    assert code == 0, err
    t = points(tmp_path / "out")
    assert t.num_rows == 0
    assert t.column_names[:4] == OUT_COLS or set(OUT_COLS) <= set(t.column_names)
    assert t.schema.field("minute_t").type == pa.int64()


def test_known_output_types(tmp_path):
    cut = make_cut(tmp_path / "c.parquet", step(1440, 700, 0.0, 3.0))
    assert run([cut], tmp_path / "out", pen=10)[0] == 0
    s = points(tmp_path / "out").schema
    assert s.field("minute_t").type == pa.int64()
    assert pa.types.is_string(s.field("coin").type) or pa.types.is_large_string(s.field("coin").type)
    assert s.field("mean_before").type == pa.float64()
    assert s.field("mean_after").type == pa.float64()


def test_known_empty_values_left_out_of_series(tmp_path):
    # Dispute 2026-12-08T10:45Z (builder, proof/empty_values_step_not_on_jump_grid.py): ruptures' default jump is 5
    # and the contract passes none, so the planted step must sit on that grid after the 11 empty rows are left out:
    # original row 611 = series index 600. A tool that filled the empties instead would see the step at 611, off grid.
    vals = step(1440, 611, 0.0, 6.0)
    for i in range(100, 110):
        vals[i] = None
    vals[0] = None
    cut = make_cut(tmp_path / "c.parquet", vals)
    code, err = run([cut], tmp_path / "out", method="binseg", n_bkps=1)
    assert code == 0, err
    rows = points(tmp_path / "out").to_pylist()
    assert len(rows) == 1
    assert rows[0]["minute_t"] == read(cut).column("minute_t")[611].as_py()
    assert rows[0]["mean_before"] == pytest.approx(0.0, abs=1e-12)
    assert rows[0]["mean_after"] == pytest.approx(6.0, abs=1e-12)


def test_known_two_coins_never_mixed_and_sorted(tmp_path):
    a = make_cut(tmp_path / "a.parquet", step(1440, 300, 0.0, 2.0), coin="SOL")
    b = make_cut(tmp_path / "b.parquet", step(1440, 1000, 9.0, 7.0), coin="BTC")
    code, err = run([a, b], tmp_path / "out", method="binseg", n_bkps=1)
    assert code == 0, err
    rows = points(tmp_path / "out").to_pylist()
    mt = read(a).column("minute_t").to_pylist()
    assert [(r["coin"], r["minute_t"]) for r in rows] == [("BTC", mt[1000]), ("SOL", mt[300])]
    btc = rows[0]
    assert btc["mean_before"] == pytest.approx(9.0, abs=1e-12)
    assert btc["mean_after"] == pytest.approx(7.0, abs=1e-12)


def test_known_receipt_pass_counts(tmp_path):
    a = make_cut(tmp_path / "a.parquet", step(1440, 300, 0.0, 2.0), coin="SOL")
    b = make_cut(tmp_path / "b.parquet", step(1440, 1000, 9.0, 7.0), coin="BTC")
    assert run([a, b], tmp_path / "out", pen=10)[0] == 0
    r = receipt(tmp_path / "out")
    assert r["tool"] == "change_points"
    assert r["check"] == "change_points"
    assert r["result"] == "PASS"
    assert (r["n_cases"], r["n_pass"], r["n_fail"]) == (2, 2, 0)


# ---------------------------------------------------------------- planted inputs

def refused(tmp_path, code, err, minute=None):
    assert code != 0, err
    assert not (tmp_path / "out" / "change_points.parquet").exists()
    assert receipt(tmp_path / "out")["result"] == "FAIL"
    if minute is not None:
        assert str(minute) in err, err


def test_planted_minute_on_cutoff_refused(tmp_path):
    mt = read(SOL).column("minute_t").to_pylist()
    mt[-1] = CUTOFF
    cut = make_cut(tmp_path / "c.parquet", step(1440, 600, 0.0, 5.0), minute_t=mt)
    code, err = run([cut], tmp_path / "out", pen=10)
    refused(tmp_path, code, err, CUTOFF)


def test_planted_late_minute_in_second_input_refused(tmp_path):
    a = make_cut(tmp_path / "a.parquet", step(1440, 600, 0.0, 5.0))
    mt = read(SOL).column("minute_t").to_pylist()
    mt[700] = CUTOFF + 3600
    b = make_cut(tmp_path / "b.parquet", step(1440, 600, 0.0, 5.0), minute_t=mt, coin="ETH")
    code, err = run([a, b], tmp_path / "out", pen=10)
    refused(tmp_path, code, err, CUTOFF + 3600)


def test_planted_missing_column_refused(tmp_path):
    cut = make_cut(tmp_path / "c.parquet", step(1440, 600, 0.0, 5.0))
    code, err = run([cut], tmp_path / "out", column="no_such_column", pen=10)
    refused(tmp_path, code, err)


def test_planted_text_column_refused(tmp_path):
    cut = make_cut(tmp_path / "c.parquet", step(1440, 600, 0.0, 5.0))
    code, err = run([cut], tmp_path / "out", column="coin", pen=10)
    refused(tmp_path, code, err)


def test_planted_minute_t_not_int64_refused(tmp_path):
    cut = make_cut(tmp_path / "c.parquet", step(1440, 600, 0.0, 5.0))
    t = read(cut)
    j = t.schema.get_field_index("minute_t")
    t = t.set_column(j, pa.field("minute_t", pa.float64()), pc.cast(t.column("minute_t"), pa.float64()))
    pq.write_table(t, cut)
    code, err = run([cut], tmp_path / "out", pen=10)
    refused(tmp_path, code, err)


def test_planted_coin_missing_refused(tmp_path):
    cut = make_cut(tmp_path / "c.parquet", step(1440, 600, 0.0, 5.0))
    t = read(cut)
    pq.write_table(t.drop(["coin"]), cut)
    code, err = run([cut], tmp_path / "out", pen=10)
    refused(tmp_path, code, err)


def test_planted_both_pen_and_n_bkps_refused(tmp_path):
    cut = make_cut(tmp_path / "c.parquet", step(1440, 600, 0.0, 5.0))
    code, err = run([cut], tmp_path / "out", method="binseg", pen=10, n_bkps=1)
    refused(tmp_path, code, err)


def test_planted_neither_pen_nor_n_bkps_refused(tmp_path):
    cut = make_cut(tmp_path / "c.parquet", step(1440, 600, 0.0, 5.0))
    code, err = run([cut], tmp_path / "out")
    refused(tmp_path, code, err)


def test_planted_method_not_pelt_or_binseg_refused(tmp_path):
    cut = make_cut(tmp_path / "c.parquet", step(1440, 600, 0.0, 5.0))
    code, err = run([cut], tmp_path / "out", method="dynp", n_bkps=1)
    refused(tmp_path, code, err)


def test_planted_inputs_never_changed(tmp_path):
    cut = make_cut(tmp_path / "c.parquet", step(1440, 600, 0.0, 5.0))
    before = sha(cut)
    assert run([cut], tmp_path / "out", pen=10)[0] == 0
    assert sha(cut) == before


# ---------------------------------------------------------------- cut-off date

def test_cutoff_minute_on_1_jun_2026_refused_one_second_before_runs(tmp_path):
    mt = read(SOL).column("minute_t").to_pylist()
    mt[-1] = CUTOFF - 1
    ok = make_cut(tmp_path / "ok.parquet", step(1440, 600, 0.0, 5.0), minute_t=mt)
    code, err = run([ok], tmp_path / "out_ok", pen=10)
    assert code == 0, err
    assert (tmp_path / "out_ok" / "change_points.parquet").exists()
    mt[-1] = CUTOFF
    bad = make_cut(tmp_path / "bad.parquet", step(1440, 600, 0.0, 5.0), minute_t=mt)
    code, err = run([bad], tmp_path / "out", pen=10)
    refused(tmp_path, code, err, CUTOFF)


# ---------------------------------------------------------------- random inputs

@settings(max_examples=15, deadline=None)
@given(k=st.integers(min_value=4, max_value=76), a=st.floats(-50, 50), gap=st.floats(1.0, 50.0),
       up=st.booleans())
def test_property_one_planted_step_found_with_its_levels(tmp_path_factory, k, a, gap, up):
    tmp = tmp_path_factory.mktemp("p")
    n, at = 400, 5 * k
    b = a + gap if up else a - gap
    cut = make_cut(tmp / "c.parquet", step(n, at, a, b), n=n)
    code, err = run([cut], tmp / "out", method="binseg", n_bkps=1)
    assert code == 0, err
    rows = points(tmp / "out").to_pylist()
    assert len(rows) == 1
    assert rows[0]["minute_t"] == read(cut).column("minute_t")[at].as_py()
    assert rows[0]["mean_before"] == pytest.approx(a, abs=1e-9)
    assert rows[0]["mean_after"] == pytest.approx(b, abs=1e-9)


@settings(max_examples=10, deadline=None)
@given(seed=st.integers(0, 2**31 - 1), pen=st.floats(0.5, 20.0),
       method=st.sampled_from(["pelt", "binseg"]), model=st.sampled_from(["l2", "l1"]))
def test_property_rows_match_ruptures_and_hold_order(tmp_path_factory, seed, pen, method, model):
    tmp = tmp_path_factory.mktemp("q")
    rng = np.random.default_rng(seed)
    n = 300
    vals = list(rng.normal(0, 1, n) + np.repeat(rng.normal(0, 3, 3), n // 3))
    cut = make_cut(tmp / "c.parquet", vals, n=n)
    code, err = run([cut], tmp / "out", method=method, model=model, min_size=5, pen=pen)
    assert code == 0, err
    t = points(tmp / "out")
    got = list(zip(t.column("minute_t").to_pylist(), t.column("mean_before").to_pylist(),
                   t.column("mean_after").to_pylist()))
    want = recount(cut, method=method, model=model, min_size=5, pen=pen)
    assert [g[0] for g in got] == [w[0] for w in want]
    assert np.allclose([g[1:] for g in got], [w[1:] for w in want], atol=1e-12, rtol=0) if want else not got
    mts = [g[0] for g in got]
    assert mts == sorted(mts) and len(set(mts)) == len(mts)
    first = read(cut).column("minute_t")[0].as_py()
    assert all(m > first for m in mts)


# ---------------------------------------------------------------- recount by separate code

def test_recount_noisy_series_pelt_and_binseg(tmp_path):
    rng = np.random.default_rng(7)
    vals = list(np.concatenate([rng.normal(0, 1, 500), rng.normal(4, 1, 500), rng.normal(1, 2, 440)]))
    cut = make_cut(tmp_path / "c.parquet", vals)
    for method, kw in (("pelt", {"pen": 15.0}), ("binseg", {"n_bkps": 3})):
        out = tmp_path / ("out_" + method)
        code, err = run([cut], out, method=method, min_size=10, **kw)
        assert code == 0, err
        t = points(out)
        got = list(zip(t.column("minute_t").to_pylist(), t.column("mean_before").to_pylist(),
                       t.column("mean_after").to_pylist()))
        want = recount(cut, method=method, min_size=10, **kw)
        assert len(got) == len(want) and want
        for g, w in zip(got, want):
            assert g[0] == w[0]
            assert abs(g[1] - w[1]) <= 1e-12 and abs(g[2] - w[2]) <= 1e-12


# ---------------------------------------------------------------- speed

def test_speed_four_real_cuts_under_60_s(tmp_path):
    t0 = time.perf_counter()
    code, err = run(REAL, tmp_path / "out", method="pelt", model="l2", min_size=30, pen=1.0)
    took = time.perf_counter() - t0
    assert code == 0, err
    assert took < 60.0, took


# ---------------------------------------------------------------- real cuts

def real_rows(out):
    t = points(out)
    return [(r["coin"], r["minute_t"], r["mean_before"], r["mean_after"]) for r in t.to_pylist()]


@pytest.mark.parametrize("cut", REAL, ids=lambda p: p.stem)
def test_real_cut_matches_recount(tmp_path, cut):
    code, err = run([cut], tmp_path / "out", method="pelt", model="l2", min_size=30, pen=0.5)
    assert code == 0, err
    got = real_rows(tmp_path / "out")
    want = recount(cut, method="pelt", model="l2", min_size=30, pen=0.5)
    coin = read(cut).column("coin")[0].as_py()
    assert [g[:2] for g in got] == [(coin, w[0]) for w in want]
    for g, w in zip(got, want):
        assert abs(g[2] - w[1]) <= 1e-12 and abs(g[3] - w[2]) <= 1e-12
    assert receipt(tmp_path / "out")["result"] == "PASS"


def test_real_four_coins_together_rows_apart(tmp_path):
    code, err = run(REAL, tmp_path / "out", method="binseg", model="l2", min_size=30, n_bkps=2)
    assert code == 0, err
    got = real_rows(tmp_path / "out")
    want = []
    for cut in REAL:
        coin = read(cut).column("coin")[0].as_py()
        want += [(coin, w[0]) for w in recount(cut, method="binseg", min_size=30, n_bkps=2)]
    assert [g[:2] for g in got] == sorted(want)
    r = receipt(tmp_path / "out")
    assert (r["n_cases"], r["n_pass"], r["n_fail"]) == (4, 4, 0)


def test_real_day_edge_minute_ending_at_midnight_is_in_the_series(tmp_path):
    """The cut holds (d0, d0+86400]: the minute ending at 00:00 of the next day is the day's last row,
    and it is part of the last segment's mean."""
    t = read(SOL)
    mt = t.column("minute_t").to_pylist()
    d0 = (min(mt) // 86400) * 86400
    assert min(mt) > d0 and max(mt) == d0 + 86400
    code, err = run([SOL], tmp_path / "out", method="binseg", model="l2", min_size=30, n_bkps=1)
    assert code == 0, err
    rows = points(tmp_path / "out").to_pylist()
    assert len(rows) == 1
    vals = t.column(COL).to_pylist()
    tail = [v for m, v in zip(mt, vals) if m >= rows[0]["minute_t"] and v is not None]
    assert d0 < rows[0]["minute_t"] <= d0 + 86400
    assert abs(rows[0]["mean_after"] - float(np.mean(tail))) <= 1e-12
