"""T3 extra tests for change_points (tester, 8 Dec 2026): planted faults that survived the first T3 check.

Sources: answers.toml command (--model goes to ruptures as it is; --out OUT_DIR; the arguments named there),
receipt_fields (n_pass = the series ruptures searched to the end, n_fail = n_cases - n_pass, run_s), output_row
(a refused run writes no change_points.parquet). Made-up cuts are the real SOL cut with move_1m_pct rewritten.
"""

import contextlib
import io
import time
from pathlib import Path

import numpy as np
import pyarrow as pa
import pyarrow.parquet as pq
import pytest
import ruptures as rpt

HOME = Path(__file__).resolve().parent.parent
LAB = next(p for p in HOME.parents if (p / "testlab" / "keeper" / "keeper.py").exists())
SOL = LAB / "testlab" / "real_cases" / "cuts" / "CUT_SOL_20251014.parquet"
COL = "move_1m_pct"
CUTOFF = 1780272000


def make_cut(path, values, coin="SOL", minute_t=None):
    t = pq.ParquetFile(SOL).read().slice(0, len(values))
    i = t.schema.get_field_index(COL)
    t = t.set_column(i, t.schema.field(COL), pa.array(values, t.schema.field(COL).type))
    j = t.schema.get_field_index("coin")
    t = t.set_column(j, t.schema.field("coin"), pa.array([coin] * t.num_rows, t.schema.field("coin").type))
    if minute_t is not None:
        k = t.schema.get_field_index("minute_t")
        t = t.set_column(k, t.schema.field("minute_t"), pa.array(minute_t, t.schema.field("minute_t").type))
    pq.write_table(t, path)
    return path


def args_for(inputs, out, method="binseg", model="l2", min_size=2, pen=None, n_bkps=1):
    argv = []
    for p in inputs:
        argv += ["--input", str(p)]
    argv += ["--column", COL, "--method", method, "--model", model, "--min-size", str(min_size)]
    argv += ["--pen", str(pen)] if pen is not None else ["--n-bkps", str(n_bkps)]
    return argv + ["--out", str(out)]


def call(argv):
    import change_points
    err = io.StringIO()
    code = 0
    with contextlib.redirect_stderr(err):
        try:
            code = int(change_points.main(argv) or 0)
        except SystemExit as e:
            code = e.code if isinstance(e.code, int) else 1
    return code, err.getvalue()


def the_receipt(out):
    found = sorted(Path(out).glob("*receipt*.parquet"))
    assert len(found) == 1, found
    return pq.ParquetFile(found[0]).read().to_pylist()[0]


def step_values():
    return [0.0] * 300 + [5.0] * 300


def test_extra_out_folder_that_already_exists_is_used(tmp_path):
    out = tmp_path / "out"
    out.mkdir()
    cut = make_cut(tmp_path / "a.parquet", step_values())
    code, err = call(args_for([cut], out))
    assert code == 0, err
    assert (out / "change_points.parquet").exists()


def test_extra_refused_run_receipt_counts_no_series_searched(tmp_path):
    mt = pq.ParquetFile(SOL).read().column("minute_t").to_pylist()[:600]
    mt[-1] = CUTOFF
    a = make_cut(tmp_path / "a.parquet", step_values())
    b = make_cut(tmp_path / "b.parquet", step_values(), coin="ETH", minute_t=mt)
    code, err = call(args_for([a, b], tmp_path / "out"))
    assert code != 0
    r = the_receipt(tmp_path / "out")
    assert r["result"] == "FAIL"
    assert (r["n_cases"], r["n_pass"], r["n_fail"]) == (2, 0, 2)


def test_extra_receipt_run_s_is_the_run_time(tmp_path):
    cut = make_cut(tmp_path / "a.parquet", step_values())
    t0 = time.monotonic()
    code, err = call(args_for([cut], tmp_path / "out"))
    took = time.monotonic() - t0
    assert code == 0, err
    run_s = the_receipt(tmp_path / "out")["run_s"]
    assert 0.0 <= run_s <= took


def test_extra_run_leaves_nothing_in_the_working_folder(tmp_path, monkeypatch):
    cut = make_cut(tmp_path / "a.parquet", step_values())
    here = tmp_path / "here"
    here.mkdir()
    monkeypatch.chdir(here)
    code, err = call(args_for([cut], tmp_path / "out"))
    assert code == 0, err
    assert list(here.iterdir()) == []


def test_extra_one_row_cut_not_searched_beside_a_full_one(tmp_path):
    a = make_cut(tmp_path / "a.parquet", step_values())
    b = make_cut(tmp_path / "b.parquet", [1.0], coin="BTC")
    code, err = call(args_for([a, b], tmp_path / "out"))
    assert code == 0, err
    rows = pq.ParquetFile(tmp_path / "out" / "change_points.parquet").read().to_pylist()
    assert [r["coin"] for r in rows] == ["SOL"]
    r = the_receipt(tmp_path / "out")
    assert (r["n_cases"], r["n_pass"], r["n_fail"]) == (2, 1, 1)


def ruptures_points(values, model):
    algo = rpt.Binseg(model=model, min_size=2).fit(np.asarray(values, dtype=np.float64).reshape(-1, 1))
    return algo.predict(n_bkps=1)[:-1]


def test_extra_model_goes_to_ruptures_as_given(tmp_path):
    rng = np.random.default_rng(11)
    vals = list(np.concatenate([rng.normal(0, 0.1, 600), rng.normal(0, 3.0, 600)]))
    rbf, l2 = ruptures_points(vals, "rbf"), ruptures_points(vals, "l2")
    assert rbf != l2  # the series tells the two models apart
    cut = make_cut(tmp_path / "a.parquet", vals)
    code, err = call(args_for([cut], tmp_path / "out", model="rbf"))
    assert code == 0, err
    got = pq.ParquetFile(tmp_path / "out" / "change_points.parquet").read().column("minute_t").to_pylist()
    mt = pq.ParquetFile(cut).read().column("minute_t").to_pylist()
    assert got == [mt[i] for i in rbf]


@pytest.mark.parametrize("left_out", ["--input", "--method", "--model", "--min-size", "--out"])
def test_extra_each_named_argument_is_needed(tmp_path, left_out):
    cut = make_cut(tmp_path / "a.parquet", step_values())
    argv = args_for([cut], tmp_path / "out")
    k = argv.index(left_out)
    argv = argv[:k] + argv[k + 2:]
    code, _ = call(argv)
    assert code != 0
    assert not (tmp_path / "out" / "change_points.parquet").exists()
