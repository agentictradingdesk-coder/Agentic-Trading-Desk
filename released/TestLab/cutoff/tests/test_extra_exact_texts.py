"""T3 extra tests for cutoff: exact refusal texts, the argument parser, the UTC reading of a time with no zone and the
receipt draft row, each called in-process on the module's own functions (the survivors of the first T3 check).
"""
import argparse
import datetime
import os
import time

import pyarrow as pa
import pyarrow.parquet as pq
import pytest

import cutoff

UTC = datetime.timezone.utc
TS = pa.timestamp("us", tz="UTC")
BASE = datetime.datetime(2026, 1, 5, 9, 0, tzinfo=UTC)
GOOD = ["--run", "x {input} {output}", "--input", "in.parquet", "--in-time", "t", "--out-time", "t", "--key", "id"]


def write_input(folder) -> str:
    """A small input table with an int key, a UTC time column and a plain int column."""
    path = folder / "in.parquet"
    table = pa.Table.from_pylist([{"id": i, "t": BASE + datetime.timedelta(minutes=i), "x": i * 2} for i in range(4)],
                                 schema=pa.schema([("id", pa.int64()), ("t", TS), ("x", pa.int64())]))
    pq.write_table(table, str(path))
    return str(path)


def namespace(tmp_path, **changes) -> argparse.Namespace:
    values = {"run": "x {input} {output}", "input": write_input(tmp_path), "in_time": "t", "out_time": "t",
              "key": "id", "cuts": BASE.isoformat(), "random": None, "seed": None, "out": str(tmp_path)}
    values.update(changes)
    return argparse.Namespace(**values)


def refused_text(func, *args) -> str:
    with pytest.raises(cutoff.Refused) as caught:
        func(*args)
    return str(caught.value)


# ---------- the argument parser ----------

def test_extra_parse_args_needs_cuts_or_random():
    with pytest.raises(SystemExit):
        cutoff.parse_args([*GOOD, "--out", "o"])


def test_extra_parse_args_seed_and_random_are_ints():
    args = cutoff.parse_args([*GOOD, "--random", "3", "--seed", "7", "--out", "o"])
    assert args.seed == 7 and isinstance(args.seed, int)
    assert args.random == 3 and isinstance(args.random, int)
    assert args.cuts is None


def test_extra_parse_args_cuts_and_random_exclude_each_other():
    with pytest.raises(SystemExit):
        cutoff.parse_args([*GOOD, "--cuts", BASE.isoformat(), "--random", "2", "--seed", "1", "--out", "o"])


# ---------- exact refusal texts ----------

def test_extra_refusal_text_bad_iso_time():
    assert refused_text(cutoff.parse_cut, "notatime") == "cut time 'notatime' is not an ISO time"


def test_extra_refusal_text_no_zone():
    assert refused_text(cutoff.parse_cut, "2026-01-05T09:00:00") == "cut time '2026-01-05T09:00:00' has no zone; give UTC"


def test_extra_parse_cut_turns_other_zone_to_utc():
    got = cutoff.parse_cut(" 2026-01-05T10:00:00+01:00 ")
    assert got == BASE and got.utcoffset() == datetime.timedelta(0)


def test_extra_refusal_text_run_template(tmp_path):
    text = refused_text(cutoff.check_args, namespace(tmp_path, run="x {input}"))
    assert text == "--run must hold {input} and {output}"


def test_extra_refusal_text_out_dir(tmp_path):
    missing = str(tmp_path / "nope")
    assert refused_text(cutoff.check_args, namespace(tmp_path, out=missing)) == f"OUT_DIR is not a folder: {missing}"


def test_extra_refusal_text_key(tmp_path):
    assert refused_text(cutoff.check_args, namespace(tmp_path, key=" , ")) == "--key names no column"


def test_extra_refusal_text_in_time_missing(tmp_path):
    text = refused_text(cutoff.read_input, namespace(tmp_path, in_time="when"))
    assert text == "--in-time when is not a column of the input"


def test_extra_refusal_text_in_time_not_time(tmp_path):
    assert refused_text(cutoff.read_input, namespace(tmp_path, in_time="x")) == "--in-time x is not a time column"


def test_extra_refusal_text_unreadable_input(tmp_path):
    text = refused_text(cutoff.read_input, namespace(tmp_path, input=str(tmp_path / "missing.parquet")))
    assert text.startswith("cannot read input: ")


def test_extra_refusal_text_no_cut(tmp_path):
    args = namespace(tmp_path, cuts=" , ")
    assert refused_text(cutoff.cut_list, args, cutoff.read_input(args)) == "no cut time given"


def test_extra_refusal_text_random_needs_seed(tmp_path):
    args = namespace(tmp_path, cuts=None, random=2, seed=None)
    assert refused_text(cutoff.cut_list, args, cutoff.read_input(args)) == "--random needs a count of 1 or more and --seed"
    args = namespace(tmp_path, cuts=None, random=0, seed=1)
    assert refused_text(cutoff.cut_list, args, cutoff.read_input(args)) == "--random needs a count of 1 or more and --seed"


def test_extra_cut_list_sorted_distinct(tmp_path):
    later = (BASE + datetime.timedelta(minutes=2)).isoformat()
    args = namespace(tmp_path, cuts=f"{later},{BASE.isoformat()},{later}")
    assert cutoff.cut_list(args, cutoff.read_input(args)) == [BASE, BASE + datetime.timedelta(minutes=2)]


def test_extra_random_cuts_all_when_fewer(tmp_path):
    args = namespace(tmp_path, cuts=None, random=10, seed=3)
    got = cutoff.cut_list(args, cutoff.read_input(args))
    assert got == [BASE + datetime.timedelta(minutes=i) for i in range(4)]


def test_extra_main_refuses_taken_name_exactly(tmp_path, capsys):
    (tmp_path / "out").mkdir()
    (tmp_path / "out" / "cuts.parquet").write_bytes(b"x")
    argv = ["--run", "x {input} {output}", "--input", write_input(tmp_path), "--in-time", "t", "--out-time", "t",
            "--key", "id", "--cuts", BASE.isoformat(), "--out", str(tmp_path / "out")]
    assert cutoff.main(argv) == 3
    assert capsys.readouterr().err == "REFUSED: OUT_DIR already holds ['cuts.parquet']\n"


def test_extra_main_refusal_line_exact(tmp_path, capsys):
    argv = ["--run", "x {input} {output}", "--input", write_input(tmp_path), "--in-time", "t", "--out-time", "t",
            "--key", "id", "--cuts", "notatime", "--out", str(tmp_path)]
    assert cutoff.main(argv) == 2
    assert capsys.readouterr().err == "REFUSED: cut time 'notatime' is not an ISO time\n"


# ---------- a time with no zone is read as UTC, whatever the machine's zone ----------

def test_extra_as_utc_ignores_machine_zone(monkeypatch):
    monkeypatch.setenv("TZ", "America/New_York")
    time.tzset()
    try:
        assert cutoff.as_utc(datetime.datetime(2026, 1, 5, 9, 0)) == BASE
        aware = datetime.datetime(2026, 1, 5, 10, 0, tzinfo=datetime.timezone(datetime.timedelta(hours=1)))
        assert cutoff.as_utc(aware).utcoffset() == datetime.timedelta(0)
        assert cutoff.as_utc(aware) == BASE
    finally:
        monkeypatch.undo()
        time.tzset()
    assert "TZ" not in os.environ or os.environ["TZ"] != "America/New_York"


# ---------- the receipt draft row ----------

def draft(rows, caught):
    started = datetime.datetime(2026, 1, 5, 9, 0, tzinfo=UTC)
    return cutoff.draft_table(rows, caught, ("toolfp", "inputfp"), started, 1.5).to_pylist()[0]


def test_extra_draft_row_exact():
    rows = [{"n_findings": 0, "planted": False}, {"n_findings": 2, "planted": False},
            {"n_findings": 0, "planted": False}, {"n_findings": 5, "planted": True}]
    row = draft(rows, True)
    assert row == {"tool": "cutoff", "tool_fp": "toolfp", "check": "cutoff", "input_fp": "inputfp",
                   "pass_line": "n_fail = 0 and planted caught", "pass_line_utc": BASE, "started_utc": BASE,
                   "result": "FAIL", "n_cases": 3, "n_pass": 2, "n_fail": 1, "run_s": 1.5}


def test_extra_draft_result_pass_needs_caught():
    rows = [{"n_findings": 0, "planted": False}, {"n_findings": 3, "planted": True}]
    assert draft(rows, True)["result"] == "PASS"
    assert draft(rows, False)["result"] == "FAIL"


def test_extra_draft_schema_types():
    table = cutoff.draft_table([{"n_findings": 0, "planted": False}], True, ("a", "b"), BASE, 0.25)
    types = {f.name: f.type for f in table.schema}
    assert types["started_utc"] == pa.timestamp("s", tz="UTC") and types["pass_line_utc"] == pa.timestamp("s", tz="UTC")
    assert types["run_s"] == pa.float64() and types["n_cases"] == pa.int64() and types["tool"] == pa.string()
    assert table.column_names == ["tool", "tool_fp", "check", "input_fp", "pass_line", "pass_line_utc", "started_utc",
                                  "result", "n_cases", "n_pass", "n_fail", "run_s"]


# ---------- small helpers ----------

def test_extra_run_failed_row():
    assert cutoff.run_failed(BASE, "boom", True) == [{"cut": BASE, "key": "", "column": "", "with_later": "boom",
                                                       "without_later": None, "planted": True}]


def test_extra_keep_until_includes_cut(tmp_path):
    table = cutoff.read_input(namespace(tmp_path))
    kept = cutoff.keep_until(table, "t", BASE + datetime.timedelta(minutes=1))
    assert kept.column("id").to_pylist() == [0, 1]


def test_extra_plant_next_shifts_times(tmp_path):
    table = cutoff.read_input(namespace(tmp_path))
    planted = cutoff.plant_next(table, "t").column("planted_next").to_pylist()
    assert planted == [BASE + datetime.timedelta(minutes=i) for i in (1, 2, 3)] + [None]
