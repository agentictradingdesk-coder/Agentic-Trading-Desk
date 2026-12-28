"""T3 extra: lines no T2 test reaches, run in this process through main(argv) (tester2, 8 Dec 2026).
Each test asks only what the claims and the contract say: a refusal exits non-zero with its reason and writes no
together.parquet; a stretch over back-to-back minutes is the same series as a fill."""
import contextlib
import io
import math
import runpy
import sys
from pathlib import Path

import pyarrow as pa
import pyarrow.parquet as pq
import pytest
import together_check as tc
from test_together_check import DAY, SRC, hand_series, make_table, planted_guard, read, receipts


def args_for(root, table, **over):
    """The tool's full argument list for the hand-worked table; over replaces a flag, None drops it."""
    flags = {"input": str(table), "a": "a01", "b": "b01", "window": "2", "lag": "1", "null": "shift",
             "pairing": "same_coin", "gaps": "fill", "draws": "10", "seed": "1", "coin": "coin", "time": "minute_t",
             "guard": str(planted_guard(root / "g", {("XXX", DAY)})), "out": str(root / "out")}
    flags.update(over)
    argv = []
    for k, v in flags.items():
        if v is not None:
            argv += [f"--{k}", v]
    return argv


def call(argv):
    so, se = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(so), contextlib.redirect_stderr(se):
        code = tc.main(list(argv))
    return code, so.getvalue(), se.getvalue()


def hand_table(root):
    a, b = hand_series()
    return make_table(root / "in.parquet", {"XXX": {"a01": a, "b01": b}})


def refused(root, argv, code, words):
    got, _, err = call(argv)
    assert got == code, (got, err)
    assert words in err, err
    assert not (root / "out" / "together.parquet").exists()


def fail_receipt(root):
    found = receipts(root / "out")
    assert len(found) == 1, found
    assert read(found[0])[0]["result"] == "FAIL"


def test_extra_no_out_refused_with_no_file(tmp_path):
    code, _, err = call(args_for(tmp_path, hand_table(tmp_path), out=None))
    assert code == 2 and "not given: --out" in err, err
    assert not (tmp_path / "out").exists()


def test_extra_missing_input_refused_with_a_fail_receipt(tmp_path):
    hand_table(tmp_path)
    refused(tmp_path, args_for(tmp_path, "x", input=None), 2, "not given: --input")
    fail_receipt(tmp_path)


def test_extra_draws_or_seed_not_whole_refused(tmp_path):
    table = hand_table(tmp_path)
    refused(tmp_path, args_for(tmp_path, table, draws="x"), 2, "--draws and --seed must be whole numbers")
    refused(tmp_path, args_for(tmp_path, table, seed="1.5", out=str(tmp_path / "o2")), 2, "whole numbers")


def test_extra_empty_stream_list_refused(tmp_path):
    refused(tmp_path, args_for(tmp_path, hand_table(tmp_path), a=","), 2, "--a and --b each need a stream")


def test_extra_negative_window_refused(tmp_path):
    refused(tmp_path, args_for(tmp_path, hand_table(tmp_path), window="-1"), 2, "at or above 0")


def test_extra_level_not_finite_refused(tmp_path):
    table = hand_table(tmp_path)
    for i, bad in enumerate(("a01>=inf", "a01<=nan")):
        out = tmp_path / f"o{i}"
        code, _, err = call(args_for(tmp_path, table, a=bad, out=str(out)))
        assert code == 2 and "is not COL>=LEVEL" in err, err
        assert not (out / "together.parquet").exists()


def test_extra_timestamp_time_column_gives_the_hand_worked_rate(tmp_path):
    src = pq.ParquetFile(hand_table(tmp_path)).read()
    ts = src.column("minute_t").cast(pa.timestamp("s"))
    path = tmp_path / "ts.parquet"
    pq.write_table(src.set_column(src.column_names.index("minute_t"), "minute_t", ts), path)
    code, _, err = call(args_for(tmp_path, path))
    assert code == 0, err
    r = read(tmp_path / "out" / "together.parquet")[0]
    assert r["n_b_events"] == 4 and math.isclose(r["coincidence_rate"], 0.5, abs_tol=1e-6), r


def test_extra_text_time_column_refused(tmp_path):
    src = pq.ParquetFile(hand_table(tmp_path)).read()
    path = tmp_path / "txt.parquet"
    pq.write_table(src.append_column("when", pa.array([str(x) for x in src.column("minute_t").to_pylist()])), path)
    refused(tmp_path, args_for(tmp_path, path, time="when"), 2, "neither a timestamp nor int64")
    fail_receipt(tmp_path)


def test_extra_pyunicorn_missing_refused(tmp_path, monkeypatch):
    monkeypatch.setitem(sys.modules, "pyunicorn.eventseries", None)
    refused(tmp_path, args_for(tmp_path, hand_table(tmp_path)), 2, "pyunicorn not importable")


def test_extra_out_dir_holding_the_table_refused(tmp_path):
    (tmp_path / "out").mkdir()
    (tmp_path / "out" / "together.parquet").write_bytes(b"x")
    code, _, err = call(args_for(tmp_path, hand_table(tmp_path)))
    assert code == 3 and "never overwritten" in err, err
    assert (tmp_path / "out" / "together.parquet").read_bytes() == b"x"


def test_extra_guard_with_no_answer_refused(tmp_path):
    bad = tmp_path / "bad" / "guard_v9g.py"
    bad.parent.mkdir()
    bad.write_text("raise SystemExit(5)\n")
    refused(tmp_path, args_for(tmp_path, hand_table(tmp_path), guard=str(bad)), 3, "the guard gave no answer")
    fail_receipt(tmp_path)


def test_extra_receipt_tool_failing_is_refused(tmp_path, monkeypatch):
    script = tmp_path / "receipt_fails.py"
    script.write_text("import sys\nsys.exit(1)\n")
    monkeypatch.setattr(tc, "find_lab_tool", lambda name: script)
    code, _, err = call(args_for(tmp_path, hand_table(tmp_path)))
    assert code == 3, err
    assert err.count("receipt tool exit 1") == 2, err
    assert not (tmp_path / "out" / tc.DRAFT).exists()


def test_extra_receipt_tool_found_and_not_found(tmp_path, monkeypatch):
    found = tc.find_lab_tool("receipt")
    assert found.parts[-3:] == ("receipt", "src", "receipt.py") and found.is_file()
    monkeypatch.setattr(tc, "__file__", str(tmp_path / "src" / "together_check.py"))
    monkeypatch.chdir(tmp_path)
    with pytest.raises(tc.Refused) as got:
        tc.find_lab_tool("receipt")
    assert got.value.code == 3 and "lab tool receipt not found" in str(got.value)


def test_extra_stretch_over_back_to_back_minutes_equals_fill(tmp_path):
    table = hand_table(tmp_path)
    for gaps in ("fill", "stretch"):
        code, _, err = call(args_for(tmp_path, table, gaps=gaps, out=str(tmp_path / gaps)))
        assert code == 0, err
    fill, stretch = read(tmp_path / "fill" / "together.parquet"), read(tmp_path / "stretch" / "together.parquet")
    assert fill == stretch and fill[0]["n_b_events"] == 4, (fill, stretch)


def test_extra_no_a_event_gives_rate_0_and_one_draw_gives_no_spread(tmp_path):
    _, b = hand_series()
    path = make_table(tmp_path / "in.parquet", {"XXX": {"a01": [0] * 100, "b01": b}})
    code, _, err = call(args_for(tmp_path, path, draws="1"))
    assert code == 0, err
    r = read(tmp_path / "out" / "together.parquet")[0]
    assert r["n_b_events"] == 4 and r["coincidence_rate"] == 0 and r["null_rate"] == 0, r
    assert r["null_spread"] is None or math.isnan(r["null_spread"]), r


def test_extra_one_minute_table_counts_no_b_event(tmp_path):
    path = make_table(tmp_path / "in.parquet", {"XXX": {"a01": [1], "b01": [1]}})
    code, _, err = call(args_for(tmp_path, path))
    assert code == 0, err
    r = read(tmp_path / "out" / "together.parquet")[0]
    assert r["n_b_events"] == 0 and r["coincidence_rate"] is None, r


def test_extra_run_as_main_with_no_out(monkeypatch):
    monkeypatch.setattr(sys, "argv", [str(SRC)])
    so, se = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(so), contextlib.redirect_stderr(se), pytest.raises(SystemExit) as got:
        runpy.run_path(str(SRC), run_name="__main__")
    assert got.value.code == 2 and "not given: --out" in se.getvalue()
    assert Path(SRC).is_file()
