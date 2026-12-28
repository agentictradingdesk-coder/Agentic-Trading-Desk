"""T3 extra tests for provenance (tester5, 7 Dec 2026): each part called directly, so planted faults in the receipt
draft, the ledger reading, the walk and the stamp are caught (99 survived the first T3 check)."""

import datetime
import hashlib
import subprocess
import sys
from pathlib import Path

import pyarrow as pa
import pyarrow.parquet as pq
import pytest

import provenance

HOME = Path(__file__).resolve().parent.parent
SRC = HOME / "src" / "provenance.py"
UTC = datetime.timezone.utc
T0 = datetime.datetime(2026, 12, 1, tzinfo=UTC)


def fp16(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()[:16]


def at(s):
    return T0 + datetime.timedelta(seconds=s)


def lrow(out, prog, inp, fp, t, out_fp="o" * 16):
    return {"output_path": out, "output_fp": out_fp, "program_path": prog, "program_fp": "p" * 16,
            "version": "v", "run_id": "r", "time_utc": at(t), "input_path": inp, "input_fp": fp}


def make(root, *names):
    out = []
    for n in names:
        p = root / n
        p.write_bytes(n.encode() * 5)
        out.append(p.resolve())
    return out


# ---------------------------------------------------------------- the receipt draft
def test_extra_draft_table_every_field():
    edges = pa.Table.from_pylist([{"from": "a", "to": "b", "depth": 1, "stale": True},
                                  {"from": "p", "to": "b", "depth": 1, "stale": False},
                                  {"from": "b", "to": "c", "depth": 2, "stale": False}],
                                 schema=provenance.EDGE_SCHEMA)
    got = provenance.draft_table(edges, ("1" * 16, "2" * 16), at(5), 0.25)
    assert got.schema == provenance.DRAFT_SCHEMA and got.num_rows == 1
    row = got.to_pylist()[0]
    assert row == {"tool": "provenance", "tool_fp": "1" * 16, "check": "trace", "input_fp": "2" * 16,
                   "pass_line": "no edge found is stale", "pass_line_utc": at(5), "started_utc": at(5),
                   "result": "FAIL", "n_cases": 3, "n_pass": 2, "n_fail": 1, "run_s": 0.25}
    clean = edges.filter(pa.array([False, True, True]))
    row = provenance.draft_table(clean, ("1" * 16, "2" * 16), at(5), 0.25).to_pylist()[0]
    assert row["result"] == "PASS" and row["n_cases"] == 2 and row["n_pass"] == 2 and row["n_fail"] == 0


def test_extra_receipt_written_by_a_trace(tmp_path):
    led = tmp_path / "led"
    led.mkdir()
    a, b, prog = make(tmp_path, "a.bin", "b.bin", "prog.py")
    provenance.stamp(led, b, prog, "v1", "r1", [a])
    before = datetime.datetime.now(UTC).replace(microsecond=0)
    assert provenance.main(["trace", "--ledger", str(led), "--file", str(a), "--direction", "down",
                            "--out", str(tmp_path / "o")]) == 0
    after = datetime.datetime.now(UTC)
    rc = [p for p in (tmp_path / "o").glob("receipt_*.parquet")]
    assert len(rc) == 1
    row = pq.ParquetFile(rc[0]).read().to_pylist()[0]
    assert row["tool"] == "provenance" and row["check"] == "trace"
    assert row["pass_line"] == "no edge found is stale"
    assert row["tool_fp"] == fp16(SRC) and row["input_fp"] == fp16(a)
    assert row["pass_line_utc"] == row["started_utc"]
    assert before <= row["started_utc"] <= after
    assert 0 <= row["run_s"] < 60
    assert (row["n_cases"], row["n_pass"], row["n_fail"], row["result"]) == (1, 1, 0, "PASS")
    assert sorted(p.name for p in (tmp_path / "o").iterdir()) == ["edges.parquet", rc[0].name]


# ---------------------------------------------------------------- the ledger's edges
def test_extra_edges_latest_stamp_only():
    rows = [lrow("/b", "/p_old", "/a_old", "f" * 16, 1),
            lrow("/b", "/p", "/a", "1" * 16, 5),
            lrow("/b", "/p", "/x", "2" * 16, 5),
            lrow("/c", "/q", None, None, 3)]
    got = provenance.edges_from_ledger(rows)
    assert got == {("/p", "/b"): None, ("/a", "/b"): "1" * 16, ("/x", "/b"): "2" * 16, ("/q", "/c"): None}


def test_extra_edges_latest_when_older_comes_later_in_the_list():
    rows = [lrow("/b", "/p", "/a", "1" * 16, 9), lrow("/b", "/p2", "/a2", "2" * 16, 4)]
    assert provenance.edges_from_ledger(rows) == {("/p", "/b"): None, ("/a", "/b"): "1" * 16}


def test_extra_edges_program_also_input_keeps_the_fingerprint():
    rows = [lrow("/b", "/p", "/p", "3" * 16, 1)]
    assert provenance.edges_from_ledger(rows) == {("/p", "/b"): "3" * 16}


def test_extra_edges_empty_input_path_is_no_edge():
    rows = [lrow("/b", "/p", "", None, 1)]
    assert provenance.edges_from_ledger(rows) == {("/p", "/b"): None}


# ---------------------------------------------------------------- the walk
def test_extra_walk_down_diamond_cycle_and_depths():
    edges = [("a", "b"), ("b", "c"), ("a", "c"), ("c", "d"), ("d", "a"), ("x", "y")]
    assert provenance.walk(edges, "a", True) == {("a", "b"): 1, ("a", "c"): 1, ("b", "c"): 2,
                                                 ("c", "d"): 2, ("d", "a"): 3}
    assert provenance.walk(edges, "d", False) == {("c", "d"): 1, ("b", "c"): 2, ("a", "c"): 2,
                                                  ("a", "b"): 3, ("d", "a"): 3}
    assert provenance.walk(edges, "zz", True) == {}


def test_extra_mark_stale_order_and_staleness(tmp_path):
    a, b = make(tmp_path, "a.bin", "b.bin")
    found = {(str(b), "/z"): 2, (str(a), "/y"): 1, ("/prog", "/y"): 1, (str(tmp_path / "gone"), "/y"): 1}
    recorded = {(str(b), "/z"): fp16(b), (str(a), "/y"): "0" * 16, ("/prog", "/y"): None,
                (str(tmp_path / "gone"), "/y"): "1" * 16}
    t = provenance.mark_stale(found, recorded)
    assert t.schema == provenance.EDGE_SCHEMA
    got = [(r["from"], r["to"], r["depth"], r["stale"]) for r in t.to_pylist()]
    want = sorted([(str(a), "/y", 1, True), ("/prog", "/y", 1, False), (str(tmp_path / "gone"), "/y", 1, True)],
                  key=lambda r: (r[0], r[1])) + [(str(b), "/z", 2, False)]
    assert got == want


def test_extra_given_fp_gone_file_latest_record():
    rows = [lrow("/g", "/p", None, None, 1, out_fp="1" * 16),
            lrow("/h", "/p", "/g", "3" * 16, 7),
            lrow("/g", "/p", None, None, 4, out_fp="2" * 16)]
    assert provenance.given_fp(Path("/g"), rows) == "3" * 16
    assert provenance.given_fp(Path("/g"), rows[:1] + rows[2:]) == "2" * 16
    assert provenance.given_fp(Path("/nothing"), rows) is None


def test_extra_fingerprint_big_file(tmp_path):
    p = tmp_path / "big.bin"
    p.write_bytes(bytes(range(256)) * 9000)  # more than one 1 MiB block
    assert provenance.fingerprint(p) == fp16(p) and len(provenance.fingerprint(p)) == 16


# ---------------------------------------------------------------- the stamp
def test_extra_stamp_rows_name_and_second_file(tmp_path):
    led = tmp_path / "led"
    led.mkdir()
    out, prog, i1, i2 = make(tmp_path, "o.bin", "p.py", "i1.bin", "i2.bin")
    before = datetime.datetime.now(UTC).replace(microsecond=0)
    p1 = provenance.stamp(led, out, prog, "v9", "run7", [i1, i2])
    p2 = provenance.stamp(led, out, prog, "v9", "run7", [i1, i2])
    rows = pq.ParquetFile(p1).read()
    assert rows.schema.names == provenance.LEDGER_SCHEMA.names  # parquet keeps seconds as ms: names only
    rows = rows.to_pylist()
    t = rows[0]["time_utc"]
    assert before <= t <= datetime.datetime.now(UTC) and t.microsecond == 0
    assert p1.name == f"stamp_{t.strftime('%Y%m%dT%H%M%SZ')}_{fp16(out)}_0.parquet"
    assert p2 != p1 and p2.name.startswith("stamp_") and p2.name.endswith(".parquet")
    if pq.ParquetFile(p2).read().to_pylist()[0]["time_utc"] == t:
        assert p2.name.endswith("_1.parquet")
    head = {"output_path": str(out), "output_fp": fp16(out), "program_path": str(prog), "program_fp": fp16(prog),
            "version": "v9", "run_id": "run7", "time_utc": t}
    assert rows == [{**head, "input_path": str(i1), "input_fp": fp16(i1)},
                    {**head, "input_path": str(i2), "input_fp": fp16(i2)}]


def test_extra_stamp_refuses_empty_version_or_run(tmp_path):
    led = tmp_path / "led"
    led.mkdir()
    out, prog = make(tmp_path, "o.bin", "p.py")
    for v, r in (("", "r"), ("v", ""), ("v", "  ")):
        with pytest.raises(ValueError):
            provenance.stamp(led, out, prog, v, r, [])
    with pytest.raises(FileNotFoundError, match="missing"):
        provenance.stamp(led, tmp_path / "none.bin", prog, "v", "r", [])
    with pytest.raises(FileNotFoundError):
        provenance.stamp(led, out, tmp_path / "none.py", "v", "r", [])
    assert not list(led.iterdir())


# ---------------------------------------------------------------- finding the receipt tool, refusals, arguments
def test_extra_find_receipt_tool_layouts_nearest_first(tmp_path):
    deep = tmp_path / "x" / "y"
    deep.mkdir(parents=True)
    far = tmp_path / "testlab" / "tools" / "receipt" / "src" / "receipt.py"
    far.parent.mkdir(parents=True)
    far.write_text("")
    assert provenance.find_receipt_tool([deep]) == far
    mid = tmp_path / "x" / "tools" / "receipt" / "src" / "receipt.py"
    mid.parent.mkdir(parents=True)
    mid.write_text("")
    assert provenance.find_receipt_tool([deep]) == mid
    near = deep / "receipt" / "src" / "receipt.py"
    near.parent.mkdir(parents=True)
    near.write_text("")
    assert provenance.find_receipt_tool([deep]) == near
    assert provenance.find_receipt_tool([tmp_path / "x", deep]) == mid


def test_extra_run_receipt_command(tmp_path, monkeypatch):
    seen = {}

    def fake(cmd, **kw):
        seen["cmd"], seen["kw"] = cmd, kw
        return subprocess.CompletedProcess(cmd, 0, "", "")

    monkeypatch.setattr(provenance.subprocess, "run", fake)
    monkeypatch.setattr(provenance, "RECEIPT_TOOL", "/r.py")
    provenance.run_receipt(tmp_path / "d.parquet", tmp_path)
    assert seen["cmd"] == [sys.executable, "-B", "/r.py", str(tmp_path / "d.parquet"), str(tmp_path)]
    assert seen["kw"] == {"capture_output": True, "text": True, "timeout": 60, "check": False}


def test_extra_refuse_text(capsys):
    assert provenance.refuse(7, "why") == 7
    assert capsys.readouterr().err == "REFUSED: why\n"


def test_extra_parse_args(capsys):
    a = provenance.parse_args(["trace", "--ledger", "L", "--file", "F", "--direction", "up", "--out", "O"])
    assert (a.cmd, a.ledger, a.file, a.direction, a.out) == ("trace", "L", "F", "up", "O")
    s = provenance.parse_args(["stamp", "--ledger", "L", "--output", "O", "--program", "P", "--version", "V",
                               "--run-id", "R"])
    assert (s.cmd, s.ledger, s.output, s.program, s.version, s.run_id, s.input) == (
        "stamp", "L", "O", "P", "V", "R", [])
    for bad in (["trace", "--ledger", "L", "--file", "F", "--direction", "side", "--out", "O"],
                ["trace", "--ledger", "L", "--file", "F", "--out", "O"],
                ["stamp", "--ledger", "L", "--output", "O", "--program", "P", "--version", "V"],
                ["stamp", "--ledger", "L", "--output", "O", "--version", "V", "--run-id", "R"],
                ["stamp", "--output", "O", "--program", "P", "--version", "V", "--run-id", "R"],
                ["stamp", "--ledger", "L", "--program", "P", "--version", "V", "--run-id", "R"],
                ["stamp", "--ledger", "L", "--output", "O", "--program", "P", "--run-id", "R"],
                ["trace", "--file", "F", "--direction", "up", "--out", "O"],
                ["trace", "--ledger", "L", "--direction", "up", "--out", "O"],
                ["trace", "--ledger", "L", "--file", "F", "--direction", "up"],
                []):
        with pytest.raises(SystemExit):
            provenance.parse_args(bad)
    capsys.readouterr()


def test_extra_trace_stdout_and_no_draft(tmp_path, capsys):
    led = tmp_path / "led"
    led.mkdir()
    a, b, prog = make(tmp_path, "a.bin", "b.bin", "prog.py")
    provenance.stamp(led, b, prog, "v1", "r1", [a])
    capsys.readouterr()
    assert provenance.main(["trace", "--ledger", str(led), "--file", str(b), "--direction", "up",
                            "--out", str(tmp_path / "o")]) == 0
    out = capsys.readouterr().out
    assert out.startswith(f"{tmp_path / 'o' / 'edges.parquet'}\n")
    assert not (tmp_path / "o" / "draft.parquet").exists()
    t = pq.ParquetFile(tmp_path / "o" / "edges.parquet").read()
    assert t.schema == provenance.EDGE_SCHEMA
    assert [(r["from"], r["depth"]) for r in t.to_pylist()] == sorted([(str(a), 1), (str(prog), 1)])


def test_extra_stamp_command_prints_path(tmp_path, capsys):
    led = tmp_path / "led"
    led.mkdir()
    out, prog = make(tmp_path, "o.bin", "p.py")
    assert provenance.main(["stamp", "--ledger", str(led), "--output", str(out), "--program", str(prog),
                            "--version", "v", "--run-id", "r"]) == 0
    printed = capsys.readouterr().out
    assert printed == f"{next(led.glob('*.parquet'))}\n"
