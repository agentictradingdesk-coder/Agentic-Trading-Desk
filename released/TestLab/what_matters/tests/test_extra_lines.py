"""T3 extra tests for what_matters (tester, 8 Dec 2026): the lines no T2 test ran.

Each test names the claim or ruling it checks. The tables are the real SOL cut (the real_sample) with columns
rewritten, through the locked T2 test module's helpers. The tool is run in-process on the imported module so lines
run and planted faults count.
"""

import contextlib
import io
import math
import runpy
import sys

import numpy as np
import pyarrow as pa
import pyarrow.parquet as pq
import pytest
from test_what_matters import LR, SOL_DAY, TGT, case, folds, make_allowed, make_clusters, make_table, planted
from test_what_matters import read, receipt, refused


def call(argv):
    """Run what_matters.main with argv after the program name; give (exit code, stderr text)."""
    import what_matters
    err = io.StringIO()
    old = sys.argv
    sys.argv = ["what_matters.py", *argv]
    try:
        with contextlib.redirect_stderr(err):
            code = int(what_matters.main() or 0)
    except SystemExit as e:
        code = e.code if isinstance(e.code, int) else 1
    finally:
        sys.argv = old
    return code, err.getvalue()


def base(table, clusters, allowed, out, model=LR, params="{}", k=3, gap=5):
    return ["--table", str(table), "--clusters", str(clusters), "--allowed-days", str(allowed), "--model", model,
            "--model-params", params, "--n-splits", str(k), "--gap", str(gap), "--n-repeats", "2", "--seed", "0",
            "--out", str(out)]


@pytest.fixture
def inputs(tmp_path):
    table, clusters, allowed, _, _ = case(tmp_path, np.random.default_rng(21))
    return table, clusters, allowed


# ---------------------------------------------------------------- refused arguments (contract: exit 2, nothing written)

@pytest.mark.parametrize("extra", [
    [],  # neither --target nor --target-return-minutes
    ["--target", TGT, "--target-return-minutes", "3", "--move-col", "move_1m_pct", "--cost", "table"],  # both
    ["--target-return-minutes", "3", "--cost", "table"],  # no --move-col
    ["--target-return-minutes", "3", "--move-col", "move_1m_pct"],  # no --cost
    ["--target-return-minutes", "0", "--move-col", "move_1m_pct", "--cost", "table"],  # under one minute
    ["--target-return-minutes", "3", "--move-col", "move_1m_pct", "--cost", "table", "--round-trip", "0.0017"],
    ["--target-return-minutes", "3", "--move-col", "move_1m_pct", "--cost", "table", "--round-trip-coin", "SOL=0.001"],
    ["--target-return-minutes", "3", "--move-col", "move_1m_pct", "--cost", "fixed", "--round-trip", "0.0017",
     "--round-trip-coin", "SOL=abc"],  # ruling what_matters_2: COIN=FRACTION, a number
    ["--target-return-minutes", "3", "--move-col", "move_1m_pct", "--cost", "fixed", "--round-trip", "0.0017",
     "--round-trip-coin", "SOL"],  # no =
    ["--target-return-minutes", "3", "--move-col", "move_1m_pct", "--cost", "fixed", "--round-trip", "0.0017",
     "--round-trip-coin", "=0.001"],  # no coin
    ["--target-return-minutes", "3", "--move-col", "move_1m_pct", "--cost", "fixed", "--round-trip", "nan"],
])
def test_extra_refused_arguments_exit_2_nothing_written(tmp_path, inputs, extra):
    out = tmp_path / "out"
    code, err = call(base(*inputs, out) + extra)
    assert code == 2, err
    assert "REFUSED" in err
    refused(out, code, err)
    assert not out.exists() or not list(out.iterdir())


@pytest.mark.parametrize("model,params", [
    ("sklearn.linear_model.NoSuchModel", "{}"),  # C6: a name that cannot be loaded
    (LR, "[1, 2]"),  # params not a JSON object
    ("sklearn.utils.Bunch", "{}"),  # a scikit-learn class with no fit
])
def test_extra_refused_models_c6(tmp_path, inputs, model, params):
    out = tmp_path / "out"
    code, err = call(base(*inputs, out, model=model, params=params) + ["--target", TGT])
    assert code == 2, err
    refused(out, code, err)


# ---------------------------------------------------------------- t stored as int64 unix seconds

def test_extra_t_as_int_seconds_gives_the_same_tables(tmp_path):
    table, clusters, allowed, _, _ = case(tmp_path, np.random.default_rng(22))
    t = read(table)
    secs = pa.array(t.column("minute_t").to_pylist(), pa.int64())
    ints = tmp_path / "ints.parquet"
    pq.write_table(t.set_column(t.schema.get_field_index("t"), pa.field("t", pa.int64()), secs), ints)
    assert call(base(table, clusters, allowed, tmp_path / "a") + ["--target", TGT])[0] == 0
    assert call(base(ints, clusters, allowed, tmp_path / "b") + ["--target", TGT])[0] == 0
    assert read(tmp_path / "a" / "folds.parquet").equals(read(tmp_path / "b" / "folds.parquet"))


# ---------------------------------------------------------------- helpers called directly

def test_extra_column_missing_is_refused():
    import what_matters
    with pytest.raises(what_matters.Refused):
        what_matters.column(pa.table({"a": [1.0]}), "b")


def test_extra_return_target_coin_shorter_than_h_is_all_empty():
    """D5: a coin without h next minutes has no target; a longer coin still gets its own."""
    import what_matters
    secs = np.array([60, 120, 180, 60, 120, 180, 240, 300], dtype=np.int64)
    coins = np.array(["A"] * 3 + ["B"] * 5, dtype=object)
    move = [0.1, 0.2, 0.3, 1.0, 2.0, 3.0, 4.0, 5.0]
    t = pa.table({"move_1m_pct": move})
    y = what_matters.return_target(t, coins, secs, 3, "move_1m_pct", "fixed", trip_pct=0.5)
    assert np.isnan(y[:3]).all()
    assert y[3] == pytest.approx(2.0 + 3.0 + 4.0 - 0.5)
    assert y[4] == pytest.approx(3.0 + 4.0 + 5.0 - 0.5)
    assert np.isnan(y[5:]).all()


def test_extra_scorer_giving_several_scores_raises():
    import what_matters
    with pytest.raises(ValueError):
        what_matters.score(lambda m, x, y: {"a": 1.0, "b": 2.0}, None, np.zeros((2, 1)), np.zeros(2))
    assert what_matters.score(lambda m, x, y: 0.25, None, np.zeros((2, 1)), np.zeros(2)) == 0.25


# ---------------------------------------------------------------- a fold whose model cannot be fitted

def test_extra_fold_without_fit_gives_empty_drop_and_fail_receipt(tmp_path):
    """A classifier whose first training fold holds one class: that fold has no score, the others do; the receipt
    counts the empty fold rows as failed (C9)."""
    cols, mapping = planted(np.random.default_rng(23))
    y = (np.asarray(cols[TGT]) > 0).astype(float)
    y[:400] = 0.0
    cols[TGT] = y
    table = make_table(tmp_path / "in.parquet", cols)
    clusters = make_clusters(tmp_path / "clusters.parquet", mapping)
    allowed = make_allowed(tmp_path / "allowed.parquet", SOL_DAY)
    out = tmp_path / "out"
    code, err = call(base(table, clusters, allowed, out, model="sklearn.linear_model.LogisticRegression") +
                     ["--target", TGT])
    assert code == 0, err
    assert "fold 0" in err
    fr = folds(out)
    for f in fr:
        if f["fold"] == 0:
            assert f["drop_mean"] is None and math.isnan(f["base_score"])
        else:
            assert f["drop_mean"] is not None and math.isfinite(f["base_score"])
    r = receipt(out)
    assert r["result"] == "FAIL"
    assert (r["n_cases"], r["n_fail"]) == (9, 3)
    pcl = read(out / "clusters.parquet").to_pylist()
    assert all(row["n_folds"] == 3 for row in pcl)
    assert all(row["drop_mean"] is not None for row in pcl)


# ---------------------------------------------------------------- the receipt tool

def test_extra_receipt_tool_not_found_raises(tmp_path, monkeypatch):
    import what_matters
    monkeypatch.setattr(what_matters, "RECEIPT_TOOL", "no_such_dir/no_receipt.py")
    monkeypatch.chdir(tmp_path)
    with pytest.raises(FileNotFoundError):
        what_matters.find_receipt_tool()


def test_extra_receipt_tool_failing_gives_exit_3(tmp_path, inputs, monkeypatch):
    import what_matters
    bad = tmp_path / "bad_receipt.py"
    bad.write_text("import sys\nsys.stderr.write('broken')\nsys.exit(1)\n")
    monkeypatch.setattr(what_matters, "find_receipt_tool", lambda: str(bad))
    out = tmp_path / "out"
    code, err = call(base(*inputs, out) + ["--target", TGT])
    assert code == 3, err
    assert "receipt tool failed" in err
    assert not (out / "draft_what_matters.parquet").exists()
    assert not list(out.rglob("*receipt*.parquet"))


def test_extra_run_as_a_program_exits_with_main_code(tmp_path, inputs):
    import what_matters
    old = sys.argv
    sys.argv = ["what_matters.py", *base(*inputs, tmp_path / "out")]  # no target: refused
    err = io.StringIO()
    try:
        with contextlib.redirect_stderr(err), pytest.raises(SystemExit) as e:
            runpy.run_path(what_matters.__file__, run_name="__main__")
    finally:
        sys.argv = old
    assert e.value.code == 2
