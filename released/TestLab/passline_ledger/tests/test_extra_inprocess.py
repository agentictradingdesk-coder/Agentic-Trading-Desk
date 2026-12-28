"""T3 extra tests: passline_ledger run in this process, so lines run and planted faults are measured (F1-F8)."""
import datetime
import os
import runpy
import sys

import pyarrow.parquet as pq
import pytest

import passline_ledger as pl

UTC = datetime.timezone.utc
STAMP = ["--check", "c1", "--tool", "t1", "--question", "q1", "--line", "x < 2", "--numbers", "2,3.5", "--who", "w"]


def read(path):
    with pq.ParquetFile(path) as pf:
        return pf.read().to_pylist()


def stamp_args(tmp):
    return ["stamp", "--ledger", str(tmp / "ledger.parquet"), "--out", str(tmp), *STAMP]


def try_args(tmp, started, check="c1", question="q1"):
    return ["try", "--ledger", str(tmp / "ledger.parquet"), "--out", str(tmp), "--check", check, "--tool", "t1",
            "--question", question, "--started", started, "--receipt", "r.parquet"]


def count_args(tmp):
    return ["count", "--ledger", str(tmp / "ledger.parquet"), "--out", str(tmp)]


def receipts(tmp):
    return sorted(os.listdir(tmp / "receipts"))


def test_f1_f7_stamp_writes_one_row_and_one_receipt(tmp_path):
    assert pl.main(stamp_args(tmp_path)) == 0
    rows = read(tmp_path / "ledger.parquet")
    assert len(rows) == 1
    r = rows[0]
    assert (r["kind"], r["check"], r["tool"], r["question"], r["line"], r["who"]) == (
        "stamp", "c1", "t1", "q1", "x < 2", "w")
    assert r["numbers"] == [2.0, 3.5]
    assert r["started_utc"] is None and r["receipt"] == ""
    assert r["fp"] == pl.row_fp(r)
    assert read(tmp_path / "row.parquet") == rows
    assert len(receipts(tmp_path)) == 1


def test_f2_f8_second_stamp_keeps_first(tmp_path):
    assert pl.main(stamp_args(tmp_path)) == 0
    first = read(tmp_path / "ledger.parquet")
    assert pl.main(stamp_args(tmp_path)) == 0
    rows = read(tmp_path / "ledger.parquet")
    assert len(rows) == 2 and rows[0] == first[0]
    assert read(tmp_path / "row.parquet") == [rows[1]]


def test_f4_try_with_no_stamp_is_refused(tmp_path, capsys):
    assert pl.main(try_args(tmp_path, "2026-01-01T00:00:00+00:00")) == 1
    assert not (tmp_path / "ledger.parquet").exists()
    assert read(tmp_path / "row.parquet") == []
    assert "REFUSED" in capsys.readouterr().err


def test_f4_try_before_newest_stamp_is_refused(tmp_path):
    assert pl.main(stamp_args(tmp_path)) == 0
    before = read(tmp_path / "ledger.parquet")
    assert pl.main(try_args(tmp_path, "2026-01-01T00:00:00+00:00")) == 1
    assert read(tmp_path / "ledger.parquet") == before
    assert read(tmp_path / "row.parquet") == []


def test_f4_stamp_of_other_pair_does_not_open_a_try(tmp_path):
    assert pl.main(stamp_args(tmp_path)) == 0
    later = (datetime.datetime.now(UTC) + datetime.timedelta(hours=1)).isoformat()
    assert pl.main(try_args(tmp_path, later, check="c2")) == 1
    assert pl.main(try_args(tmp_path, later, question="q2")) == 1


def test_f3_f5_try_after_stamp_is_kept_and_counted(tmp_path):
    assert pl.main(stamp_args(tmp_path)) == 0
    st = read(tmp_path / "ledger.parquet")[0]["at_utc"]
    assert pl.main(try_args(tmp_path, st.isoformat())) == 0  # equal time is not before: allowed
    later = (st + datetime.timedelta(seconds=5)).isoformat()
    assert pl.main(try_args(tmp_path, later)) == 0
    rows = read(tmp_path / "ledger.parquet")
    assert [r["kind"] for r in rows] == ["stamp", "try", "try"]
    t = rows[2]
    assert (t["check"], t["tool"], t["question"], t["receipt"], t["line"], t["who"], t["numbers"]) == (
        "c1", "t1", "q1", "r.parquet", "", "", [])
    assert t["started_utc"] == st + datetime.timedelta(seconds=5)
    assert t["fp"] == pl.row_fp(t)
    assert pl.main(count_args(tmp_path)) == 0
    assert read(tmp_path / "count.parquet") == [{"check": "c1", "question": "q1", "n_tries": 2}]


def test_f5_count_sorted_and_recounted(tmp_path):
    for check, question in (("b", "q2"), ("a", "q9"), ("b", "q1")):
        args = stamp_args(tmp_path)
        args[args.index("c1")] = check
        args[args.index("q1")] = question
        assert pl.main(args) == 0
        later = (datetime.datetime.now(UTC) + datetime.timedelta(hours=1)).isoformat()
        assert pl.main(try_args(tmp_path, later, check=check, question=question)) == 0
    assert pl.main(try_args(tmp_path, later, check="b", question="q1")) == 0
    assert pl.main(count_args(tmp_path)) == 0
    got = read(tmp_path / "count.parquet")
    assert got == [{"check": "a", "question": "q9", "n_tries": 1}, {"check": "b", "question": "q1", "n_tries": 2},
                   {"check": "b", "question": "q2", "n_tries": 1}]
    rows = read(tmp_path / "ledger.parquet")
    assert sum(g["n_tries"] for g in got) == sum(1 for r in rows if r["kind"] == "try")


def test_newest_stamp_is_the_latest(tmp_path):
    t0 = datetime.datetime(2026, 1, 1, tzinfo=UTC)
    rows = [{"kind": "stamp", "check": "c", "question": "q", "at_utc": t0 + datetime.timedelta(days=d), "line": d}
            for d in (1, 3, 2)]
    rows.append({"kind": "try", "check": "c", "question": "q", "at_utc": t0 + datetime.timedelta(days=9),
                 "line": 9})
    assert pl.newest_stamp(rows, "c", "q")["line"] == 3
    assert pl.newest_stamp(rows, "c", "other") is None


def test_f6_changed_row_stops_and_writes_nothing(tmp_path, capsys):
    assert pl.main(stamp_args(tmp_path)) == 0
    assert pl.main(stamp_args(tmp_path)) == 0
    path = tmp_path / "ledger.parquet"
    rows = read(path)
    rows[1]["line"] = "x < 9"
    pq.write_table(pl.pa.Table.from_pylist(rows, schema=pl.SCHEMA), path)
    before = path.read_bytes()
    capsys.readouterr()
    assert pl.main(stamp_args(tmp_path)) == 3
    assert path.read_bytes() == before
    assert "STOPPED: rows whose fp does not match: [1]" in capsys.readouterr().err
    assert pl.main(count_args(tmp_path)) == 3


def test_row_fp_changes_with_every_field():
    base = {"kind": "stamp", "check": "c", "tool": "t", "question": "q", "line": "l", "numbers": [1.0],
            "who": "w", "at_utc": datetime.datetime(2026, 1, 1, tzinfo=UTC), "started_utc": None, "receipt": "",
            "fp": ""}
    fp = pl.row_fp(dict(base))
    assert len(fp) == 64
    changes = {"kind": "try", "check": "d", "tool": "u", "question": "r", "line": "m", "numbers": [2.0],
               "who": "v", "at_utc": datetime.datetime(2026, 1, 1, 0, 0, 0, 1, tzinfo=UTC),
               "started_utc": datetime.datetime(2026, 1, 1, tzinfo=UTC), "receipt": "x"}
    for key, value in changes.items():
        assert pl.row_fp({**base, key: value}) != fp, key
    assert pl.row_fp({**base, "fp": "anything"}) == fp


def test_time_text_and_to_second():
    t = datetime.datetime(2026, 1, 2, 3, 4, 5, 678901, tzinfo=datetime.timezone(datetime.timedelta(hours=2)))
    assert pl.time_text(t) == "2026-01-02T01:04:05.678901"
    assert pl.time_text(None) is None
    assert pl.to_second(t) == datetime.datetime(2026, 1, 2, 1, 4, 5, tzinfo=UTC)
    assert pl.to_second(t).tzinfo == UTC


def test_arguments():
    assert pl.utc_time("2026-01-01T02:00:00+02:00") == datetime.datetime(2026, 1, 1, tzinfo=UTC)
    with pytest.raises(ValueError, match="no UTC offset"):
        pl.utc_time("2026-01-01T00:00:00")
    assert pl.float_list("1, 2.5,,") == [1.0, 2.5]
    with pytest.raises(SystemExit) as stop:
        pl.parse_args(["try", "--ledger", "l", "--out", "o", "--check", "c", "--tool", "t", "--question", "q",
                       "--started", "2026-01-01T00:00:00", "--receipt", "r"])
    assert stop.value.code == 2


def test_file_helpers(tmp_path):
    assert pl.file_bytes(str(tmp_path / "none")) == b""
    assert pl.read_ledger(str(tmp_path / "none")).schema == pl.SCHEMA
    assert pl.read_ledger(str(tmp_path / "none")).num_rows == 0
    assert pl.sha16(b"abc") == "ba7816bf8f01cfea"
    assert pl.ancestors("/a/b") == ["/a/b", "/a", "/"]


def test_find_receipt_tool(tmp_path):
    lab = tmp_path / "lab"
    tool = lab / "testlab" / "tools" / "receipt" / "src" / "receipt.py"
    tool.parent.mkdir(parents=True)
    tool.write_text("")
    deep = lab / "x" / "y"
    deep.mkdir(parents=True)
    assert pl.find_receipt_tool([str(deep)]) == str(tool)
    near = deep / "receipt" / "src" / "receipt.py"
    near.parent.mkdir(parents=True)
    near.write_text("")
    assert pl.find_receipt_tool([str(deep)]) == str(near)
    missing = tmp_path / "empty"
    missing.mkdir()
    assert pl.find_receipt_tool([str(missing)]) == os.path.join(str(missing), "receipt", "src", "receipt.py")


def test_receipt_draft_fields(tmp_path):
    assert pl.main(stamp_args(tmp_path)) == 0
    draft = read(tmp_path / "draft.parquet")[0]
    assert draft["tool"] == "passline_ledger" and draft["check"] == "passline_ledger stamp"
    assert draft["result"] == "PASS" and draft["n_cases"] == 0 and draft["n_fail"] == 0
    assert draft["pass_line"] == pl.CONTRACT_LINE["stamp"]
    assert draft["input_fp"] == pl.sha16(b"")
    assert pl.main(try_args(tmp_path, "2026-01-01T00:00:00+00:00")) == 1
    draft = read(tmp_path / "draft.parquet")[0]
    assert draft["result"] == "FAIL" and draft["n_cases"] == 1 and draft["n_pass"] == 1
    later = (datetime.datetime.now(UTC) + datetime.timedelta(hours=1)).isoformat()
    assert pl.main(try_args(tmp_path, later)) == 0
    draft = read(tmp_path / "draft.parquet")[0]
    assert draft["pass_line"] == "x < 2"
    stamp_at = read(tmp_path / "ledger.parquet")[0]["at_utc"]
    assert draft["pass_line_utc"] == stamp_at.replace(microsecond=0)


def test_receipt_tool_failure_gives_exit_3(tmp_path, monkeypatch, capsys):
    bad = tmp_path / "bad_receipt.py"
    bad.write_text("import sys\nsys.stderr.write('no')\nsys.exit(4)\n")
    monkeypatch.setattr(pl, "RECEIPT_TOOL", str(bad))
    assert pl.main(count_args(tmp_path)) == 3
    assert "receipt tool exit 4: no" in capsys.readouterr().err


def test_write_failure_gives_exit_3(tmp_path, capsys):
    args = count_args(tmp_path)
    args[args.index("--out") + 1] = str(tmp_path / "no" / "such")
    assert pl.main(args) == 3
    assert "FAILED: cannot write" in capsys.readouterr().err


def test_run_as_program(tmp_path, monkeypatch):
    monkeypatch.setattr(sys, "argv", ["passline_ledger.py", *count_args(tmp_path)])
    with pytest.raises(SystemExit) as stop:
        runpy.run_path(pl.__file__, run_name="__main__")
    assert stop.value.code == 0
    assert read(tmp_path / "count.parquet") == []
