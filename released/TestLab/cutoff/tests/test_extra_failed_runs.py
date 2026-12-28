"""T3 extra tests for cutoff: a tool run that fails, on the full input or on a cut copy only (the survivors
run_tool 19 and Lab.compare_cuts 46 and 47 of the second T3 check), called in-process on the module's own code.
"""
import argparse
import datetime
import sys

import pyarrow as pa

import cutoff

UTC = datetime.timezone.utc
TS = pa.timestamp("us", tz="UTC")
BASE = datetime.datetime(2026, 1, 5, 9, 0, tzinfo=UTC)


def full_table() -> pa.Table:
    return pa.Table.from_pylist([{"id": i, "t": BASE + datetime.timedelta(minutes=i)} for i in range(4)],
                                schema=pa.schema([("id", pa.int64()), ("t", TS)]))


def new_lab(tmp_path) -> cutoff.Lab:
    args = argparse.Namespace(run="x {input} {output}", key="id", in_time="t", out_time="t")
    return cutoff.Lab(args, tmp_path)


def test_extra_run_tool_error_text_exact(tmp_path):
    command = [sys.executable, "-c", "import sys; sys.stderr.write(' boom \\n'); sys.exit(4)", "{input}", "{output}"]
    got = cutoff.run_tool(command, tmp_path / "in.parquet", tmp_path / "out.parquet", "t")
    assert got == (None, "tool exit 4: boom")


def test_extra_full_run_failed_gives_failure_finding_and_zero_rows(tmp_path):
    lab = new_lab(tmp_path)
    found = lab.compare_cuts([BASE], (None, "full broke"), [(None, "copy broke")], ("t", ["id"], False))
    assert found == [[{"cut": BASE, "key": "", "column": "", "with_later": "full broke", "without_later": None,
                       "planted": False}]]
    assert lab.cuts == [{"cut": BASE, "n_rows_full": 0, "n_rows_cut": 0, "n_findings": 1, "planted": False}]


def test_extra_cut_run_failed_keeps_full_row_count(tmp_path):
    lab = new_lab(tmp_path)
    found = lab.compare_cuts([BASE], (full_table(), ""), [(None, "copy broke")], ("t", ["id"], False))
    assert found == [[{"cut": BASE, "key": "", "column": "", "with_later": "copy broke", "without_later": None,
                       "planted": False}]]
    assert lab.cuts == [{"cut": BASE, "n_rows_full": 4, "n_rows_cut": 0, "n_findings": 1, "planted": False}]
