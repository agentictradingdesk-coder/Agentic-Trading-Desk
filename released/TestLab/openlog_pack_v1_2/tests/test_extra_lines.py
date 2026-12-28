"""T3 extra tests of openlog_pack_v1_2 (tester3, 9 Dec 2026): the lines no T2 test ran (keeper coverage at T3).

Each test names the rule it holds, from answers.toml (command, input, output_row) and ruling 1 of this tool
(testlab/rulings/openlog_pack_v1_2_1.md). Every test calls the module in-process, so the planted-fault run sees it.
"""
import json
import os
import runpy
import sys
from pathlib import Path

import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq
import pytest

import openlog_pack as op

SRC = Path(__file__).resolve().parent.parent / "src" / "openlog_pack.py"
NOW = "20261209T104500Z"


def rows13(n, run_id="p1_1"):
    """n guard rows of the 13 columns (answers.toml input types)."""
    return [dict(utc="2026-12-09T02:00:%02dZ" % i, program="a.py", program_sha16="0123456789abcdef", pid=10 + i,
                 file="/x/f", coin="BTC", day="2026-01-05", allowed=True, refused=False, reason="ok", via="raw",
                 run_id=run_id, guard="guard_v9g") for i in range(n)]


def put(log, prog, rows, stamp="20261209T020000Z"):
    """a .parquet named as guard_v9g flush() names it."""
    p = Path(log) / ("%s_%s_42_1765245600123456789_%d.parquet" % (prog, stamp, len(rows)))
    pd.DataFrame(rows).to_parquet(p, index=False)
    return p


def lab(tmp_path, extra=""):
    """LOG_DIR OPENLOG_V9, PACK_DIR, TAR_DIR and a settings file (with a comment and a blank line)."""
    log = tmp_path / "OPENLOG_V9"
    log.mkdir()
    s = tmp_path / "s.env"
    s.write_text("# settings\n\nLOG_DIR=%s\nPACK_DIR=%s\nTAR_DIR=%s\nMIN_AGE_H=2\n%s"
                 % (log, tmp_path / "pack", tmp_path / "tar", extra))
    return log, s


def cfg_of(tmp_path, log):
    (tmp_path / "pack").mkdir(exist_ok=True)
    (tmp_path / "tar").mkdir(exist_ok=True)
    return {"LOG_DIR": str(log), "PACK_DIR": str(tmp_path / "pack"), "TAR_DIR": str(tmp_path / "tar"),
            "MIN_AGE_H": "2"}


# ---------------------------------------------------------------- settings (answers.toml command: SETTINGS refused -> 2)
def test_extra_settings_comment_and_blank_lines_are_skipped(tmp_path):
    _, s = lab(tmp_path)
    got = op.read_settings(str(s))
    assert set(got) == {"LOG_DIR", "PACK_DIR", "TAR_DIR", "MIN_AGE_H"}
    assert got["MIN_AGE_H"] == "2"


def test_extra_settings_missing_file_refused(tmp_path):
    with pytest.raises(op.Refused, match="not readable"):
        op.read_settings(str(tmp_path / "none.env"))


@pytest.mark.parametrize("text,word", [
    ("LOG_DIR /x\n", "not KEY=VALUE"),
    ("LOG_DIR=/x\nPACK_DIR=/y\nTAR_DIR=/z\n", "miss MIN_AGE_H"),
    ("LOG_DIR=/x\nPACK_DIR=/y\nTAR_DIR=/z\nMIN_AGE_H=two\n", "not a number"),
    ("LOG_DIR=/x\nPACK_DIR=/y\nTAR_DIR=/z\nMIN_AGE_H=-1\n", "below 0"),
])
def test_extra_settings_bad_text_refused(tmp_path, text, word):
    s = tmp_path / "s.env"
    s.write_text(text)
    with pytest.raises(op.Refused, match=word):
        op.read_settings(str(s))
    assert op.main(["pack", "--hour", "all", "--settings", str(s)]) == 2


# ---------------------------------------------------------------- names and rows (answers.toml input)
def test_extra_hour_of_other_name_is_none():
    assert op.hour_of("README.txt") is None
    assert op.hour_of("a_20261209T020000Z_1_2_3.parquet") == "20261209T02"


def test_extra_rows_field_empty_jsonl_is_zero():
    assert op.rows_field("a_20261209T02_7.jsonl", b"") == 0
    assert op.rows_field("a_20261209T02_7.jsonl", b"{}\n{}") == 2


def test_extra_missing_file_fails_the_hour(tmp_path):
    with pytest.raises(op.HourFail, match="not readable: gone.parquet"):
        list(op.read_hour_files(str(tmp_path), ["gone.parquet"]))


def test_extra_parquet_whose_rows_cannot_be_read_is_set_aside(monkeypatch):
    """ruling 1 decision 2: bytes pyarrow cannot open as parquet -> None (set aside), also when only the read fails."""
    class Fake:
        def __init__(self, _src):
            self.schema_arrow = pa.schema([(c, pa.string()) for c in op.GUARD_COLS])

        def read(self):
            raise OSError("torn page")

    monkeypatch.setattr(op.pq, "ParquetFile", Fake)
    assert op.rows_of("a_20261209T020000Z_1_2_1.parquet", b"x") is None


def test_extra_jsonl_int_too_large_fails_the_hour():
    """answers.toml input: pid int64; a JSON integer beyond int64 does not fit -> HourFail."""
    row = rows13(1)[0]
    row["pid"] = 2 ** 70
    line = json.dumps(row).encode("utf-8") + b"\n"
    with pytest.raises(op.HourFail, match="do not fit the guard types"):
        op.rows_of_jsonl("a_20261209T02_7.jsonl", line)


# ---------------------------------------------------------------- types as stored (answers.toml input: string/large_string)
def test_extra_same_types_casts_large_string_to_first():
    first = []
    a = pa.table({"x": pa.array(["a"], pa.string()), "n": pa.array([1], pa.int64())})
    b = pa.table({"x": pa.array(["b"], pa.large_string()), "n": pa.array([2], pa.int64())})
    assert op.same_types("a", a, first) is a
    got = op.same_types("b", b, first)
    assert got.schema.equals(a.schema)
    assert got.column("x").to_pylist() == ["b"]
    assert got.column("n").to_pylist() == [2]


def test_extra_same_types_other_type_fails():
    first = [pa.schema([("x", pa.string())])]
    with pytest.raises(op.HourFail, match="column x is int64"):
        op.same_types("b", pa.table({"x": pa.array([1], pa.int64())}), first)


def test_extra_to_schema_casts_and_refuses():
    t = pa.table({"x": pa.array(["a"], pa.string())})
    got = op.to_schema("j", t, pa.schema([("x", pa.large_string())]))
    assert got.schema.field("x").type == pa.large_string()
    assert got.column("x").to_pylist() == ["a"]
    with pytest.raises(op.HourFail, match="do not fit the stored parquet types"):
        op.to_schema("j", t, pa.schema([("x", pa.int64())]))


# ---------------------------------------------------------------- one hour (answers.toml output_row)
def test_extra_hour_without_files_fails(tmp_path):
    log = tmp_path / "OPENLOG_V9"
    log.mkdir()
    row = op.pack_hour(cfg_of(tmp_path, log), "20261209T02", [])
    assert row["status"] == "FAIL"
    assert row["reason"] == "no file of this hour in LOG_DIR"
    assert row["moved"] is False


def test_extra_hour_of_only_unreadable_files_fails_and_keeps_them(tmp_path):
    log = tmp_path / "OPENLOG_V9"
    log.mkdir()
    bad = log / "a_20261209T020000Z_1_2_1.parquet"
    bad.write_bytes(b"not a parquet")
    cfg = cfg_of(tmp_path, log)
    row = op.pack_hour(cfg, "20261209T02", [bad.name])
    assert row["status"] == "FAIL"
    assert "no readable file" in str(row["reason"])
    assert row["n_files"] == 1
    assert row["aside_files"] == [bad.name]
    assert bad.exists()
    assert os.listdir(tmp_path / "tar") == []
    assert not (tmp_path / "pack" / "day=20261209").exists()


def test_extra_many_files_batched_pack_whole(tmp_path, monkeypatch):
    """CONCAT_BATCH: rows of every file kept in name order when pieces are joined in batches."""
    monkeypatch.setattr(op, "CONCAT_BATCH", 1)
    log = tmp_path / "OPENLOG_V9"
    log.mkdir()
    a = put(log, "a", rows13(2, "r1"))
    b = put(log, "b", rows13(3, "r2"))
    row = op.pack_hour(cfg_of(tmp_path, log), "20261209T02", sorted([a.name, b.name]))
    assert row["status"] == "PACKED"
    assert row["n_rows"] == 5
    t = pq.ParquetFile(tmp_path / "pack" / "day=20261209" / "hour=02.parquet").read(columns=["run_id", "src_file"])
    assert t.column("run_id").to_pylist() == ["r1"] * 2 + ["r2"] * 3
    assert t.column("src_file").to_pylist() == [a.name] * 2 + [b.name] * 3


def test_extra_originals_not_removed_is_fail(tmp_path, monkeypatch):
    def boom(_d, _n):
        raise OSError("read-only")

    monkeypatch.setattr(op, "move_aside", boom)
    log = tmp_path / "OPENLOG_V9"
    log.mkdir()
    a = put(log, "a", rows13(2))
    row = op.pack_hour(cfg_of(tmp_path, log), "20261209T02", [a.name])
    assert row["status"] == "FAIL"
    assert str(row["reason"]).startswith("originals not all removed after a verified pack: ")
    assert "read-only" in str(row["reason"])
    assert row["moved"] is False
    assert row["n_rows"] == 2
    assert row["pack_bytes"] > 0 and row["tar_bytes"] > 0
    assert row["rows_equal"] is True and row["sha_equal"] is True and row["tar_listing_equal"] is True


# ---------------------------------------------------------------- the call (answers.toml command)
def test_extra_log_dir_named_right_but_not_a_folder(tmp_path):
    f = tmp_path / "OPENLOG_V9"
    f.write_text("a file")
    cfg = {"LOG_DIR": str(f)}
    with pytest.raises(op.Refused, match="not a folder"):
        op.check_call(cfg, "all", NOW)


def test_extra_hour_shaped_but_not_real_refused(tmp_path):
    log = tmp_path / "OPENLOG_V9"
    log.mkdir()
    with pytest.raises(op.Refused, match="not a real UTC hour"):
        op.check_call({"LOG_DIR": str(log)}, "20261399T25", NOW)


def test_extra_bad_now_refused_and_ledgered(tmp_path):
    log, s = lab(tmp_path)
    assert op.main(["pack", "--hour", "all", "--settings", str(s), "--now", "yesterday"]) == 2
    led = op.read_ledger(str(tmp_path / "pack"))
    assert led.column("status").to_pylist() == ["REFUSED"]
    assert "--now must be" in led.column("reason").to_pylist()[0]


def test_extra_no_now_uses_the_utc_clock(tmp_path):
    log = tmp_path / "OPENLOG_V9"
    log.mkdir()
    from datetime import datetime, timezone
    before = datetime.now(timezone.utc)
    got = op.check_call({"LOG_DIR": str(log)}, "all", None)
    after = datetime.now(timezone.utc)
    assert before <= got <= after
    assert got.tzinfo is not None


def test_extra_run_as_a_script(tmp_path, monkeypatch, capsys):
    log, s = lab(tmp_path)
    put(log, "a", rows13(2))
    monkeypatch.setattr(sys, "argv", ["openlog_pack.py", "pack", "--hour", "all", "--settings", str(s), "--now", NOW])
    with pytest.raises(SystemExit) as e:
        runpy.run_path(str(SRC), run_name="__main__")
    assert e.value.code == 0
    assert "PACKED 1" in capsys.readouterr().out
    assert os.listdir(log) == []
