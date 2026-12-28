"""T3 extra tests for gate (tester5, 8 Dec 2026): the T2 tests run gate as its own process, so no line was
counted as run and no planted fault could be caught. These run gate.main() in the test's own process,
on the same claims (answers.toml, decisions.toml, ruling 1), with exact rows, reasons and receipt fields.
"""

import contextlib
import io
from datetime import datetime, timedelta, timezone
from pathlib import Path

import gate
import pyarrow as pa
import pyarrow.parquet as pq

TS = pa.timestamp("s", tz="UTC")
RECEIPT_SCHEMA = pa.schema([
    ("tool", pa.string()), ("tool_fp", pa.string()), ("check", pa.string()), ("input_fp", pa.string()),
    ("pass_line", pa.string()), ("pass_line_utc", TS), ("started_utc", TS), ("result", pa.string()),
    ("n_cases", pa.int64()), ("n_pass", pa.int64()), ("n_fail", pa.int64()), ("run_s", pa.float64()),
    ("written_utc", TS),
])
FPA, FPB = "0123456789abcdef", "fedcba9876543210"
T0 = datetime(2026, 12, 1, tzinfo=timezone.utc)


def at(s):
    return None if s is None else T0 + timedelta(seconds=s)


def rec(folder, name, tool="alpha", tool_fp=FPA, check="c1", result="PASS", pass_line=0, started=10,
        written=20, n_rows=1):
    folder.mkdir(parents=True, exist_ok=True)
    row = {"tool": tool, "tool_fp": tool_fp, "check": check, "input_fp": FPB, "pass_line": "all pass",
           "pass_line_utc": at(pass_line), "started_utc": at(started), "result": result, "n_cases": 1,
           "n_pass": 1, "n_fail": 0, "run_s": 0.5, "written_utc": at(written)}
    path = folder / f"receipt_{name}.parquet"
    pq.write_table(pa.Table.from_pylist([row] * n_rows, schema=RECEIPT_SCHEMA), path)
    return path


def checks(path, rows):
    pq.write_table(pa.table({"tool": [r[0] for r in rows], "check": [r[1] for r in rows],
                             "required": pa.array([r[2] for r in rows], pa.bool_())}), path)
    return path


def call(root, tool="alpha", tool_fp=FPA, checks_file=None, receipts=None, make=True):
    out, own = root / "out", root / "own"
    if make:
        out.mkdir(parents=True, exist_ok=True)
        own.mkdir(parents=True, exist_ok=True)
    argv = ["--tool", tool, "--tool-fp", tool_fp, "--checks", str(checks_file or root / "checks.parquet"),
            "--receipts", str(receipts or root / "rc"), "--out", str(out), "--receipt-dir", str(own)]
    so, se = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(so), contextlib.redirect_stderr(se):
        code = gate.main(argv)
    return code, so.getvalue(), se.getvalue()


def gate_rows(root):
    return pq.ParquetFile(root / "out" / "gate.parquet").read().to_pylist()


def own(root):
    found = sorted((root / "own").glob("receipt_*.parquet"))
    assert len(found) == 1, found
    return pq.ParquetFile(found[0]).read().to_pylist()[0]


def refused(root, code, err, words):
    assert code == 2, (code, err)
    assert err.startswith("REFUSED: "), err
    assert words in err, err
    assert not (root / "out" / "gate.parquet").exists()
    assert not (root / "out" / "gate_receipt_draft.parquet").exists()
    assert not list((root / "own").glob("*.parquet")) if (root / "own").exists() else True


# ------------------------------------------------------------------ known answers, exact
def test_extra_known_all_pass_rows_receipt_and_stdout(tmp_path):
    cf = checks(tmp_path / "checks.parquet", [("alpha", "c2", True), ("alpha", "c1", True),
                                               ("alpha", "c1", True), ("alpha", "c9", False),
                                               ("beta", "c1", True), ("alpha", None, True)])
    rec(tmp_path / "rc", "a", check="c1")
    rec(tmp_path / "rc", "b", check="c2")
    code, out, err = call(tmp_path)
    assert code == 0, err
    rs = gate_rows(tmp_path)
    assert rs == [
        {"check": "c1", "found": True, "passed": True, "why": "pass: receipt_a.parquet"},
        {"check": "c2", "found": True, "passed": True, "why": "pass: receipt_b.parquet"},
        {"check": None, "found": None, "passed": True, "why": "2 of 2 needed checks passed"},
    ]
    lines = out.splitlines()
    assert lines[0] == str(tmp_path / "out" / "gate.parquet")
    assert len(lines) == 2 and lines[1].endswith(".parquet")
    r = own(tmp_path)
    assert (r["tool"], r["check"], r["result"]) == ("gate", "gate", "PASS")
    assert (r["n_cases"], r["n_pass"], r["n_fail"]) == (2, 2, 0)
    assert r["pass_line"] == gate.PASS_LINE
    assert len(r["tool_fp"]) == 16 and r["tool_fp"] == gate.fingerprint([Path(gate.__file__).read_bytes()])
    want_in = gate.fingerprint([b"alpha", FPA.encode(), cf.read_bytes()])
    assert r["input_fp"] == want_in
    assert r["run_s"] >= 0 and r["pass_line_utc"] <= r["started_utc"]
    assert (tmp_path / "out" / "gate_receipt_draft.parquet").exists()


def test_extra_known_fail_counts_and_reasons(tmp_path):
    checks(tmp_path / "checks.parquet", [("alpha", c, True) for c in ("c1", "c2", "c3", "c4", "c5")])
    rec(tmp_path / "rc", "a1", check="c1", result="FAIL")
    rec(tmp_path / "rc", "a2", check="c2", pass_line=10, started=10)
    rec(tmp_path / "rc", "a3", check="c3", tool_fp=FPB)
    rec(tmp_path / "rc", "a4", check="c4", result=None)
    rec(tmp_path / "rc", "a5", check="c5")
    code, _, err = call(tmp_path)
    assert code == 1, err
    rs = {r["check"]: r for r in gate_rows(tmp_path)}
    assert rs["c1"] == {"check": "c1", "found": True, "passed": False,
                        "why": "the newest receipt receipt_a1.parquet failed"}
    assert rs["c2"]["found"] is True and rs["c2"]["passed"] is False
    assert rs["c2"]["why"] == ("the pass line was written at 2026-12-01T00:00:10+00:00, not before the run at "
                               "2026-12-01T00:00:10+00:00 (receipt_a2.parquet)")
    assert rs["c3"] == {"check": "c3", "found": False, "passed": False,
                        "why": "no receipt for this version fingerprint (receipts exist for other fingerprints)"}
    assert rs["c4"]["why"] == "the newest receipt receipt_a4.parquet has an empty result"
    assert rs["c5"]["passed"] is True
    assert rs[None]["why"] == "1 of 5 needed checks passed" and rs[None]["passed"] is False
    r = own(tmp_path)
    assert (r["result"], r["n_cases"], r["n_pass"], r["n_fail"]) == ("FAIL", 5, 1, 4)


def test_extra_known_no_receipt_and_no_needed_check(tmp_path):
    checks(tmp_path / "checks.parquet", [("alpha", "c1", True)])
    rec(tmp_path / "rc", "x", tool="beta", check="c1")
    rec(tmp_path / "rc", "y", check="c2")
    (tmp_path / "rc" / "other.parquet").write_bytes(b"not a receipt, not read")
    code, _, err = call(tmp_path)
    assert code == 1, err
    assert gate_rows(tmp_path)[0] == {"check": "c1", "found": False, "passed": False,
                                      "why": "no receipt for this tool and check"}
    b = tmp_path / "b"
    checks(b.mkdir() or b / "checks.parquet", [("beta", "c1", True), ("alpha", "c1", False)])
    (b / "rc").mkdir()
    code, _, err = call(b)
    assert code == 1, err
    assert gate_rows(b) == [{"check": None, "found": None, "passed": False,
                             "why": "no needed check is listed for tool alpha"}]
    r = own(b)
    assert (r["result"], r["n_cases"], r["n_pass"], r["n_fail"]) == ("FAIL", 0, 0, 0)


def test_extra_known_empty_checks_table_is_no_needed_check(tmp_path):
    pq.write_table(pa.table({"tool": pa.array([], pa.null()), "check": pa.array([], pa.null()),
                             "required": pa.array([], pa.null())}), tmp_path / "checks.parquet")
    (tmp_path / "rc").mkdir()
    code, _, err = call(tmp_path)
    assert code == 1, err
    assert gate_rows(tmp_path)[-1]["why"] == "no needed check is listed for tool alpha"


def test_extra_known_newest_by_written_then_started(tmp_path):
    checks(tmp_path / "checks.parquet", [("alpha", "c1", True), ("alpha", "c2", True), ("alpha", "c3", True)])
    rec(tmp_path / "rc", "old_pass", check="c1", written=20)
    rec(tmp_path / "rc", "new_fail", check="c1", result="FAIL", written=30)
    rec(tmp_path / "rc", "s_early_fail", check="c2", result="FAIL", started=5, written=40)
    rec(tmp_path / "rc", "s_late_pass", check="c2", started=6, written=40)
    rec(tmp_path / "rc", "t1", check="c3", written=50)
    rec(tmp_path / "rc", "t2", check="c3", written=50)
    code, _, err = call(tmp_path)
    assert code == 1, err
    rs = {r["check"]: r for r in gate_rows(tmp_path)}
    assert rs["c1"]["why"] == "the newest receipt receipt_new_fail.parquet failed"
    assert rs["c2"] == {"check": "c2", "found": True, "passed": True, "why": "pass: receipt_s_late_pass.parquet"}
    assert rs["c3"]["why"] == "pass: receipt_t1.parquet, receipt_t2.parquet"


def test_extra_known_tie_with_one_fail_fails_first_by_name(tmp_path):
    checks(tmp_path / "checks.parquet", [("alpha", "c1", True)])
    rec(tmp_path / "rc", "b_fail", result="FAIL", written=50)
    rec(tmp_path / "rc", "a_pass", written=50)
    rec(tmp_path / "rc", "c_fail", result="FAIL", written=50)
    code, _, err = call(tmp_path)
    assert code == 1, err
    assert gate_rows(tmp_path)[0]["why"] == "the newest receipt receipt_b_fail.parquet failed"


def test_extra_known_null_time_is_newest_and_named(tmp_path):
    checks(tmp_path / "checks.parquet", [("alpha", "c1", True), ("alpha", "c2", True)])
    rec(tmp_path / "rc", "late_pass", check="c1", written=900)
    rec(tmp_path / "rc", "nul_written", check="c1", written=None)
    rec(tmp_path / "rc", "late_pass2", check="c2", written=900)
    rec(tmp_path / "rc", "nul_both", check="c2", pass_line=None, started=None)
    code, _, err = call(tmp_path)
    assert code == 1, err
    rs = {r["check"]: r for r in gate_rows(tmp_path)}
    assert rs["c1"]["why"] == "the newest receipt receipt_nul_written.parquet has an empty written_utc"
    assert rs["c2"]["why"] == "the newest receipt receipt_nul_both.parquet has an empty pass_line_utc, started_utc"


def test_extra_order_key_and_newest_direct():
    a = {"written_utc": at(5), "started_utc": at(9)}
    b = {"written_utc": at(5), "started_utc": at(1)}
    c = {"written_utc": None, "started_utc": at(1)}
    d = {"written_utc": at(1), "started_utc": None}
    assert gate.order_key(a) == (0, int(at(5).timestamp()), int(at(9).timestamp()))
    assert gate.order_key(c) == (1, 0, 0) and gate.order_key(d) == (1, 0, 0)
    assert gate.newest([a, b]) == [a]
    assert gate.newest([a, b, d]) == [d]


def test_extra_receipt_fault_direct():
    ok = {"file": "f", "result": "PASS", "pass_line_utc": at(0), "started_utc": at(1), "written_utc": at(2)}
    assert gate.receipt_fault(ok) == ""
    assert gate.receipt_fault({**ok, "result": "pass"}) == "the newest receipt f failed"
    assert "not before" in gate.receipt_fault({**ok, "pass_line_utc": at(2)})


# ------------------------------------------------------------------ refused: exit 2, nothing written
def test_extra_refused_bad_args(tmp_path):
    checks(tmp_path / "checks.parquet", [("alpha", "c1", True)])
    (tmp_path / "rc").mkdir()
    code, _, err = call(tmp_path, tool="  ")
    refused(tmp_path, code, err, "--tool is empty")
    for bad in ("0123456789ABCDEF", "0123456789abcde", "0123456789abcdef0"):
        code, _, err = call(tmp_path, tool_fp=bad)
        refused(tmp_path, code, err, "is not 16 lowercase hex")


def test_extra_refused_missing_folders(tmp_path):
    checks(tmp_path / "checks.parquet", [("alpha", "c1", True)])
    (tmp_path / "rc").mkdir()
    code, _, err = call(tmp_path, make=False)
    refused(tmp_path, code, err, "--out folder missing")
    (tmp_path / "out").mkdir()
    code, _, err = call(tmp_path, make=False)
    refused(tmp_path, code, err, "--receipt-dir folder missing")
    code, _, err = call(tmp_path, receipts=tmp_path / "nope")
    refused(tmp_path, code, err, "receipts folder missing")


def test_extra_refused_never_overwrites(tmp_path):
    checks(tmp_path / "checks.parquet", [("alpha", "c1", True)])
    (tmp_path / "rc").mkdir()
    for name in ("gate.parquet", "gate_receipt_draft.parquet"):
        o = tmp_path / name.split(".")[0]
        o.mkdir()
        (o / "out").mkdir()
        (o / "out" / name).write_bytes(b"x")
        code, _, err = call(o, checks_file=tmp_path / "checks.parquet", receipts=tmp_path / "rc")
        assert code == 2 and f"{name} already in" in err and "never overwritten" in err, err
        assert (o / "out" / name).read_bytes() == b"x"


def test_extra_refused_checks_table(tmp_path):
    (tmp_path / "rc").mkdir()
    pq.write_table(pa.table({"tool": ["alpha"], "check": ["c1"]}), tmp_path / "checks.parquet")
    code, _, err = call(tmp_path)
    refused(tmp_path, code, err, "has no column required")
    pq.write_table(pa.table({"tool": ["alpha"]}), tmp_path / "checks.parquet")
    code, _, err = call(tmp_path)
    refused(tmp_path, code, err, "has no column check, required")
    (tmp_path / "checks.parquet").write_bytes(b"not parquet")
    code, _, err = call(tmp_path)
    refused(tmp_path, code, err, "cannot read checks table")
    code, _, err = call(tmp_path, checks_file=tmp_path / "absent.parquet")
    refused(tmp_path, code, err, "cannot read checks table")
    for bad in ({"tool": [1], "check": ["c1"], "required": [True]},
                {"tool": ["alpha"], "check": [2], "required": [True]},
                {"tool": ["alpha"], "check": ["c1"], "required": [1]}):
        pq.write_table(pa.table(bad), tmp_path / "checks.parquet")
        code, _, err = call(tmp_path)
        refused(tmp_path, code, err, "tool and check must be text, required must be boolean")


def test_extra_large_string_checks_accepted(tmp_path):
    pq.write_table(pa.table({"tool": pa.array(["alpha"], pa.large_string()),
                             "check": pa.array(["c1"], pa.large_string()),
                             "required": [True]}), tmp_path / "checks.parquet")
    rec(tmp_path / "rc", "a")
    code, _, err = call(tmp_path)
    assert code == 0, err


def test_extra_refused_bad_receipts(tmp_path):
    checks(tmp_path / "checks.parquet", [("alpha", "c1", True)])
    rec(tmp_path / "rc", "two", n_rows=2)
    code, _, err = call(tmp_path)
    refused(tmp_path, code, err, "has 2 rows, must be 1")
    (tmp_path / "rc" / "receipt_two.parquet").unlink()
    rec(tmp_path / "rc", "zero", n_rows=0)
    code, _, err = call(tmp_path)
    refused(tmp_path, code, err, "has 0 rows, must be 1")
    (tmp_path / "rc" / "receipt_zero.parquet").unlink()
    pq.write_table(pa.table({"tool": ["alpha"], "check": ["c1"]}), tmp_path / "rc" / "receipt_short.parquet")
    code, _, err = call(tmp_path)
    refused(tmp_path, code, err, "has no column tool_fp, result, pass_line_utc, started_utc, written_utc")
    (tmp_path / "rc" / "receipt_short.parquet").write_bytes(b"junk")
    code, _, err = call(tmp_path)
    refused(tmp_path, code, err, "cannot read receipt")


def test_extra_find_receipt_tool_from_working_folder(tmp_path, monkeypatch):
    found = gate.find_receipt_tool()
    assert found.endswith(gate.RECEIPT_TOOL) and Path(found).is_file()
    lab = Path(found).parents[4]
    monkeypatch.setattr(gate, "__file__", str(tmp_path / "x" / "gate.py"))
    monkeypatch.chdir(lab / "testlab")
    assert Path(gate.find_receipt_tool()) == Path(found)


def test_extra_receipt_tool_refusal_is_refused(tmp_path, monkeypatch):
    checks(tmp_path / "checks.parquet", [("alpha", "c1", True)])
    rec(tmp_path / "rc", "a")
    bad = tmp_path / "bad_receipt.py"
    bad.write_text("import sys\nsys.stderr.write('no thanks')\nsys.exit(3)\n")
    monkeypatch.setattr(gate, "find_receipt_tool", lambda: str(bad))
    code, _, err = call(tmp_path)
    assert code == 2 and err == "REFUSED: the receipt tool refused: no thanks\n", err
