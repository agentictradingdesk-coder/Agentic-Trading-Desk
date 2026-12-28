"""T3 extra tests of openlog_pack: the lines the T2 tests did not run (tester, 9 Dec 2026).

Each test names the rule it proves: the ask's refusals (answers.toml command, exit 2 on bad settings or a bad call),
decisions.toml (only OPENLOG_V9, an hour that cannot be packed is FAIL and nothing moves) and ARCHITECTURE.md
(batching of pieces, the __main__ entry). Tools are called on the imported module (main(argv) or its functions).
"""
import runpy
import sys

import pyarrow as pa
import pytest
from test_openlog_pack import Lab, guard_rows, put_file

import openlog_pack

HOUR = "20261209T02"  # ask Example 2 hour
STAMP = "20261209T021500Z"


# ---------------------------------------------------------------- settings refusals (answers.toml: exit 2)
def test_extra_settings_unreadable_refused(tmp_path):
    argv = ["pack", "--hour", HOUR, "--settings", str(tmp_path / "missing.env")]
    assert openlog_pack.main(argv) == 2
    assert not (tmp_path / "pack").exists()  # nothing made before the settings are read


@pytest.mark.parametrize("lines, word", [
    (["# comment", "", "LOG_DIR=/a/OPENLOG_V9", "NO_EQUAL_SIGN"], "KEY=VALUE"),
    (["LOG_DIR=/a/OPENLOG_V9", "PACK_DIR=/p", "TAR_DIR=/t"], "miss MIN_AGE_H"),
    (["LOG_DIR=/a/OPENLOG_V9", "PACK_DIR=/p", "TAR_DIR=/t", "MIN_AGE_H=two"], "not a number"),
    (["LOG_DIR=/a/OPENLOG_V9", "PACK_DIR=/p", "TAR_DIR=/t", "MIN_AGE_H=-1"], "below 0"),
])
def test_extra_settings_bad_refused(tmp_path, lines, word):
    p = tmp_path / "s.env"
    p.write_text("\n".join(lines) + "\n")
    with pytest.raises(openlog_pack.Refused, match=word):
        openlog_pack.read_settings(str(p))


def test_extra_settings_comments_skipped(tmp_path):
    p = tmp_path / "s.env"
    p.write_text("# top\n\nLOG_DIR=/a/OPENLOG_V9\nPACK_DIR=/p\n  # mid\nTAR_DIR=/t\nMIN_AGE_H=0\n")
    got = openlog_pack.read_settings(str(p))
    assert got == {"LOG_DIR": "/a/OPENLOG_V9", "PACK_DIR": "/p", "TAR_DIR": "/t", "MIN_AGE_H": "0"}


# ---------------------------------------------------------------- names and files (decisions.toml)
def test_extra_hour_of_not_parquet():
    assert openlog_pack.hour_of("guard_20261209T021500Z_1_2_3.parquet.tmp") is None
    assert openlog_pack.hour_of("guard_20261209T021500Z_1_2_3.parquet") == HOUR


def test_extra_unreadable_file_is_hourfail(tmp_path):
    with pytest.raises(openlog_pack.HourFail, match="not readable"):
        list(openlog_pack.read_hour_files(str(tmp_path), ["gone_20261209T021500Z_1_2_3.parquet"]))


def test_extra_columns_differ_is_hourfail(monkeypatch):
    short = pa.table({"utc": ["x"]})

    class FakeFile:
        def __init__(self, _src):
            pass

        def read(self, columns=None):
            return short

    monkeypatch.setattr(openlog_pack.pq, "ParquetFile", FakeFile)
    with pytest.raises(openlog_pack.HourFail, match="differ"):
        openlog_pack.rows_of("f.parquet", b"")


def test_extra_type_differ_is_hourfail():
    first = pa.table({"a": pa.array(["x"], pa.string()), "b": pa.array([1], pa.int64())})
    other = pa.table({"a": pa.array(["x"], pa.large_string()), "b": pa.array(["1"], pa.string())})
    keep = []
    assert openlog_pack.same_types("f1", first, keep) is first
    with pytest.raises(openlog_pack.HourFail, match="column b"):
        openlog_pack.same_types("f2", other, keep)
    text_only = pa.table({"a": pa.array(["y"], pa.large_string()), "b": pa.array([2], pa.int64())})
    got = openlog_pack.same_types("f3", text_only, keep)
    assert got.schema.equals(first.schema) and got.column("a").to_pylist() == ["y"]


# ---------------------------------------------------------------- one hour (decisions.toml: FAIL, nothing moves)
def test_extra_due_hour_without_files_fails(tmp_path):
    lab = Lab(tmp_path)
    rc, text = lab.run(HOUR)
    assert rc == 1, text
    rows = lab.ledger_rows()
    assert len(rows) == 1 and rows[0]["hour"] == HOUR and rows[0]["status"] == "FAIL"
    assert rows[0]["n_files"] == 0 and "no file of this hour" in text


def test_extra_batches_of_pieces_same_pack(tmp_path, monkeypatch):
    monkeypatch.setattr(openlog_pack, "CONCAT_BATCH", 1)
    lab = Lab(tmp_path)
    put_file(lab.log, "a_prog", STAMP, guard_rows("a_prog", 3), pid=1)
    put_file(lab.log, "b_prog", STAMP, guard_rows("b_prog", 2), pid=2)
    rc, text = lab.run(HOUR)
    assert rc == 0, text
    rows = lab.ledger_rows()
    assert len(rows) == 1 and rows[0]["status"] == "PACKED" and rows[0]["n_rows"] == 5 and rows[0]["n_files"] == 2
    assert lab.names() == []


def test_extra_originals_not_removed_fail(tmp_path, monkeypatch):
    def refuse(_log_dir, _names):
        raise OSError("planted: cannot remove")

    monkeypatch.setattr(openlog_pack, "move_aside", refuse)
    lab = Lab(tmp_path)
    put_file(lab.log, "a_prog", STAMP, guard_rows("a_prog", 2))
    rc, text = lab.run(HOUR)
    assert rc == 1, text
    rows = lab.ledger_rows()
    assert len(rows) == 1 and rows[0]["status"] == "FAIL" and rows[0]["moved"] is False
    assert rows[0]["n_rows"] == 2 and rows[0]["pack_bytes"] > 0 and rows[0]["tar_bytes"] > 0
    assert "not all removed" in text


# ---------------------------------------------------------------- call refusals (answers.toml: exit 2)
def test_extra_log_dir_missing_refused(tmp_path):
    lab = Lab(tmp_path)
    lab.settings.write_text("LOG_DIR=%s\nPACK_DIR=%s\nTAR_DIR=%s\nMIN_AGE_H=2\n"
                            % (tmp_path / "none" / "OPENLOG_V9", lab.pack, lab.tar))
    rc, text = lab.run(HOUR)
    assert rc == 2 and "not a folder" in text
    assert [r["status"] for r in lab.ledger_rows()] == ["REFUSED"]


def test_extra_hour_not_real_refused(tmp_path):
    lab = Lab(tmp_path)
    rc, text = lab.run("20261309T02")
    assert rc == 2 and "not a real UTC hour" in text


def test_extra_bad_now_refused(tmp_path):
    lab = Lab(tmp_path)
    rc, text = lab.run(HOUR, now="2026-12-09")
    assert rc == 2 and "--now" in text


def test_extra_no_now_uses_clock(tmp_path):
    lab = Lab(tmp_path)
    put_file(lab.log, "a_prog", STAMP, guard_rows("a_prog", 2))
    rc, text = lab.run(HOUR, now=None)
    assert rc == 0, text
    rows = lab.ledger_rows()
    assert len(rows) == 1 and rows[0]["status"] == "PACKED"  # 20261209T02 + 3 h is before the clock now


def test_extra_main_entry(tmp_path, monkeypatch):
    monkeypatch.setattr(sys, "argv", ["openlog_pack.py", "pack", "--hour", HOUR, "--settings",
                                      str(tmp_path / "missing.env")])
    with pytest.raises(SystemExit) as got:
        runpy.run_path(openlog_pack.__file__, run_name="__main__")
    assert got.value.code == 2
