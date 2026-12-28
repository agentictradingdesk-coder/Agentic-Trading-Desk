"""T3 extra tests for change_points (tester, 8 Dec 2026): the lines no T2 test ran.

- a series too short for the asked search: n_pass counts only the series searched to the end, n_fail the rest
  (answers.toml receipt_fields: n_pass = the series ruptures searched to the end, n_fail = n_cases - n_pass);
- the receipt tool failing makes the run exit non-zero (ask: one receipt in the lab shape, run as its own command);
- the file run as a program (answers.toml command) gives the same exit as main.
Made-up cuts are the real SOL cut with move_1m_pct rewritten, so the schema is the real one.
"""

import contextlib
import io
import runpy
import sys
from pathlib import Path

import pyarrow as pa
import pyarrow.parquet as pq

HOME = Path(__file__).resolve().parent.parent
LAB = next(p for p in HOME.parents if (p / "testlab" / "keeper" / "keeper.py").exists())
SOL = LAB / "testlab" / "real_cases" / "cuts" / "CUT_SOL_20251014.parquet"
COL = "move_1m_pct"


def make_cut(path, values, coin):
    t = pq.ParquetFile(SOL).read().slice(0, len(values))
    i = t.schema.get_field_index(COL)
    t = t.set_column(i, t.schema.field(COL), pa.array(values, t.schema.field(COL).type))
    j = t.schema.get_field_index("coin")
    t = t.set_column(j, t.schema.field("coin"), pa.array([coin] * t.num_rows, t.schema.field("coin").type))
    pq.write_table(t, path)
    return path


def argv_for(inputs, out, n_bkps):
    argv = []
    for p in inputs:
        argv += ["--input", str(p)]
    return argv + ["--column", COL, "--method", "binseg", "--model", "l2", "--min-size", "10",
                   "--n-bkps", str(n_bkps), "--out", str(out)]


def call(argv):
    import change_points
    err = io.StringIO()
    with contextlib.redirect_stderr(err):
        code = change_points.main(argv)
    return code, err.getvalue()


def the_receipt(out):
    found = sorted(Path(out).glob("*receipt*.parquet"))
    assert len(found) == 1, found
    return pq.ParquetFile(found[0]).read().to_pylist()[0]


def test_extra_short_series_not_searched_counts_as_fail(tmp_path):
    long_cut = make_cut(tmp_path / "a.parquet", [0.0] * 300 + [5.0] * 300, "SOL")
    short_cut = make_cut(tmp_path / "b.parquet", [1.0] * 12, "BTC")
    code, err = call(argv_for([long_cut, short_cut], tmp_path / "out", 2))
    assert code == 0, err
    assert "not searched" in err
    rows = pq.ParquetFile(tmp_path / "out" / "change_points.parquet").read().to_pylist()
    assert rows and {r["coin"] for r in rows} == {"SOL"}
    r = the_receipt(tmp_path / "out")
    assert (r["n_cases"], r["n_pass"], r["n_fail"]) == (2, 1, 1)


def test_extra_receipt_tool_failing_exits_non_zero(tmp_path, monkeypatch):
    import change_points
    bad = tmp_path / "bad_receipt.py"
    bad.write_text("import sys\nsys.stderr.write('planted receipt failure')\nsys.exit(4)\n")
    monkeypatch.setattr(change_points, "RECEIPT_TOOL", str(bad))
    cut = make_cut(tmp_path / "a.parquet", [0.0] * 300 + [5.0] * 300, "SOL")
    code, err = call(argv_for([cut], tmp_path / "out", 1))
    assert code != 0
    assert "planted receipt failure" in err
    assert not list((tmp_path / "out").glob("*receipt*.parquet"))


def test_extra_run_as_program_exits_like_main(tmp_path, monkeypatch):
    import change_points
    cut = make_cut(tmp_path / "a.parquet", [0.0] * 300 + [5.0] * 300, "SOL")
    monkeypatch.setattr(sys, "argv", ["change_points.py", *argv_for([cut], tmp_path / "out", 1)])
    code = None
    try:
        runpy.run_path(change_points.__file__, run_name="__main__")
    except SystemExit as e:
        code = e.code
    assert code == 0
    assert (tmp_path / "out" / "change_points.parquet").exists()
