"""T3 extra tests of openlog_pack_v1_2 (tester3, 9 Dec 2026): the planted faults that survived the keeper's T3 run.

Each test names the rule it holds, from answers.toml (command, output_row) and ruling 1 of this tool
(testlab/rulings/openlog_pack_v1_2_1.md). Every test calls the module in-process, so the planted-fault run sees it.
"""
import hashlib
import json
from pathlib import Path

import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq
import pytest

import openlog_pack as op

HOUR = "20261209T02"


def rows13(n, run_id="p1_1"):
    """n guard rows of the 13 columns (answers.toml input types)."""
    return [dict(utc="2026-12-09T02:00:%02dZ" % i, program="a.py", program_sha16="0123456789abcdef", pid=10 + i,
                 file="/x/f", coin="BTC", day="2026-01-05", allowed=True, refused=False, reason="ok", via="raw",
                 run_id=run_id, guard="guard_v9g") for i in range(n)]


def folders(tmp_path):
    log = tmp_path / "OPENLOG_V9"
    log.mkdir()
    (tmp_path / "pack").mkdir()
    (tmp_path / "tar").mkdir()
    cfg = {"LOG_DIR": str(log), "PACK_DIR": str(tmp_path / "pack"), "TAR_DIR": str(tmp_path / "tar"), "MIN_AGE_H": "2"}
    return log, cfg


# ---------------------------------------------------------------- output_row: the ledger row has every ledger column
def test_extra_ledger_row_keys_are_the_ledger_columns():
    row = op.ledger_row(HOUR, "WAIT")
    assert set(row) == set(op.LEDGER_SCHEMA.names)
    assert row["n_files"] == 0 and row["n_rows"] == 0
    assert row["aside_files"] == [] and row["reason"] == ""


# ---------------------------------------------------------------- output_row: one printed last line names the ledger
def test_extra_last_line_names_the_ledger_path(tmp_path, capsys):
    log = tmp_path / "OPENLOG_V9"
    log.mkdir()
    s = tmp_path / "s.env"
    s.write_text("LOG_DIR=%s\nPACK_DIR=%s\nTAR_DIR=%s\nMIN_AGE_H=2\n" % (log, tmp_path / "pack", tmp_path / "tar"))
    assert op.main(["pack", "--hour", "all", "--settings", str(s), "--now", "20261209T104500Z"]) == 0
    last = capsys.readouterr().out.strip().splitlines()[-1]
    assert last.endswith("; ledger %s" % (tmp_path / "pack" / op.LEDGER_NAME))


# ---------------------------------------------------------------- command: --settings is required, a bad call exits 2
def test_extra_settings_flag_is_required():
    with pytest.raises(SystemExit) as e:
        op.main(["pack", "--hour", "all"])
    assert e.value.code == 2


# ---------------------------------------------------------------- ruling 1 decision 1: other column set fails, said on stderr
def test_extra_failed_hour_is_named_on_stderr(tmp_path, capsys):
    log, cfg = folders(tmp_path)
    rows = rows13(1)
    rows[0]["extra"] = "x"
    p = log / ("a_20261209T020000Z_42_1765245600123456789_1.parquet")
    pd.DataFrame(rows).to_parquet(p, index=False)
    row = op.pack_hour(cfg, HOUR, [p.name])
    assert row["status"] == "FAIL"
    err = capsys.readouterr().err
    assert "FAIL %s: file columns are neither" % HOUR in err
    assert p.exists()


# ---------------------------------------------------------------- input: jsonl rows cast to the stored parquet types
def test_extra_jsonl_that_cannot_take_the_parquet_types_is_named(tmp_path):
    """a parquet stored with pid int32 comes first; a jsonl pid beyond int32 cannot be cast: the hour FAILs and the
    reason names the jsonl file."""
    log, cfg = folders(tmp_path)
    t = pa.Table.from_pylist(rows13(1))
    t = t.set_column(t.schema.get_field_index("pid"), "pid", t.column("pid").cast(pa.int32()))
    pq.write_table(t, log / "a_20261209T020000Z_42_1765245600123456789_1.parquet")
    row = rows13(1)[0]
    row["pid"] = 2 ** 40
    jl = log / "b_20261209T02_7.jsonl"
    jl.write_bytes(json.dumps(row).encode("utf-8") + b"\n")
    names = sorted(x.name for x in log.iterdir())
    got = op.pack_hour(cfg, HOUR, names)
    assert got["status"] == "FAIL"
    assert "rows of b_20261209T02_7.jsonl do not fit the stored parquet types" in str(got["reason"])
    assert jl.exists()


# ---------------------------------------------------------------- input: the type mismatch message, word for word
def test_extra_same_types_message_word_for_word():
    first = [pa.schema([("x", pa.string())])]
    with pytest.raises(op.HourFail) as e:
        op.same_types("b", pa.table({"x": pa.array([1], pa.int64())}), first)
    assert str(e.value) == "file column x is int64, the hour's first file has string: b"


# ---------------------------------------------------------------- output_row: rows_equal needs pack rows = rows read
def test_extra_verify_rows_differ_from_pack_rows(tmp_path):
    data = b"x"
    sha = hashlib.sha256(data).hexdigest()
    pack = tmp_path / "p.parquet"
    op.write_pack(pa.table({"src_file": ["a", "a"], "src_sha256": [sha, sha]}), str(pack))
    tar = tmp_path / "t.tar.zst"
    op.write_tar(str(tar), iter([("a", data, 0)]), lambda _n, _d: None)
    flags = op.verify_hour(str(pack), str(tar), [("a", 1, sha, 3, 3, False)])
    assert flags["rows_equal"] is False
    assert flags["tar_listing_equal"] is True and flags["sha_equal"] is True
    flags = op.verify_hour(str(pack), str(tar), [("a", 1, sha, 2, 2, False)])
    assert flags["rows_equal"] is True


def test_extra_folder_helper_names_openlog(tmp_path):
    log, cfg = folders(tmp_path)
    assert Path(cfg["LOG_DIR"]).name == op.LOG_NAME == log.name
