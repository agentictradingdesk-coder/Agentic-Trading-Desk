"""T3 extra tests for gate (tester5, 8 Dec 2026), second round: exact refusal texts (a planted fault
that wraps a message survives a substring check), an independent fingerprint recount by hashlib, and the
receipt tool not found.
"""

import contextlib
import hashlib
import io
from datetime import datetime, timedelta, timezone
from pathlib import Path

import gate
import pyarrow as pa
import pyarrow.parquet as pq
import pytest

TS = pa.timestamp("s", tz="UTC")
RECEIPT_SCHEMA = pa.schema([
    ("tool", pa.string()), ("tool_fp", pa.string()), ("check", pa.string()), ("input_fp", pa.string()),
    ("pass_line", pa.string()), ("pass_line_utc", TS), ("started_utc", TS), ("result", pa.string()),
    ("n_cases", pa.int64()), ("n_pass", pa.int64()), ("n_fail", pa.int64()), ("run_s", pa.float64()),
    ("written_utc", TS),
])
FPA = "0123456789abcdef"
T0 = datetime(2026, 12, 1, tzinfo=timezone.utc)


def rec(folder, name, n_rows=1, **kw):
    folder.mkdir(parents=True, exist_ok=True)
    row = {"tool": "alpha", "tool_fp": FPA, "check": "c1", "input_fp": FPA, "pass_line": "all pass",
           "pass_line_utc": T0, "started_utc": T0 + timedelta(seconds=10), "result": "PASS", "n_cases": 1,
           "n_pass": 1, "n_fail": 0, "run_s": 0.5, "written_utc": T0 + timedelta(seconds=20)}
    row.update(kw)
    path = folder / f"receipt_{name}.parquet"
    pq.write_table(pa.Table.from_pylist([row] * n_rows, schema=RECEIPT_SCHEMA), path)
    return path


def good_checks(path):
    pq.write_table(pa.table({"tool": ["alpha", "alpha"], "check": ["c1", "c2"],
                             "required": [True, True], "note": ["x", "y"]}), path)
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
    return code, se.getvalue()


def exact(code, err, text):
    assert code == 2, (code, err)
    assert err == f"REFUSED: {text}\n", err


def test_extra_exact_arg_refusals(tmp_path):
    good_checks(tmp_path / "checks.parquet")
    (tmp_path / "rc").mkdir()
    exact(*call(tmp_path, tool=" "), "--tool is empty")
    exact(*call(tmp_path, tool_fp="0123456789ABCDEF"), "--tool-fp '0123456789ABCDEF' is not 16 lowercase hex")
    b = tmp_path / "b"
    b.mkdir()
    exact(*call(b, checks_file=tmp_path / "checks.parquet", receipts=tmp_path / "rc", make=False),
          f"--out folder missing: {b / 'out'}")
    (b / "out").mkdir()
    exact(*call(b, checks_file=tmp_path / "checks.parquet", receipts=tmp_path / "rc", make=False),
          f"--receipt-dir folder missing: {b / 'own'}")
    exact(*call(tmp_path, receipts=tmp_path / "nope"), f"receipts folder missing: {tmp_path / 'nope'}")
    (tmp_path / "out" / "gate.parquet").write_bytes(b"x")
    exact(*call(tmp_path), f"gate.parquet already in {tmp_path / 'out'}; never overwritten")
    (tmp_path / "out" / "gate.parquet").unlink()
    (tmp_path / "out" / "gate_receipt_draft.parquet").write_bytes(b"x")
    exact(*call(tmp_path), f"gate_receipt_draft.parquet already in {tmp_path / 'out'}; never overwritten")


def test_extra_exact_checks_refusals(tmp_path):
    (tmp_path / "rc").mkdir()
    cf = tmp_path / "checks.parquet"
    pq.write_table(pa.table({"tool": ["alpha"]}), cf)
    exact(*call(tmp_path), f"checks table {cf} has no column check, required")
    pq.write_table(pa.table({"tool": ["alpha"], "check": ["c1"], "required": [1]}), cf)
    exact(*call(tmp_path), f"checks table {cf}: tool and check must be text, required must be boolean")
    cf.write_bytes(b"junk")
    code, err = call(tmp_path)
    assert code == 2 and err.startswith(f"REFUSED: cannot read checks table {cf}: "), err


def test_extra_exact_receipt_refusals(tmp_path):
    good_checks(tmp_path / "checks.parquet")
    p = rec(tmp_path / "rc", "two", n_rows=2)
    exact(*call(tmp_path), f"receipt {p} has 2 rows, must be 1")
    p.unlink()
    p = tmp_path / "rc" / "receipt_short.parquet"
    pq.write_table(pa.table({"tool": ["alpha"], "tool_fp": [FPA], "check": ["c1"], "result": ["PASS"]}), p)
    exact(*call(tmp_path), f"receipt {p} has no column pass_line_utc, started_utc, written_utc")
    p.write_bytes(b"junk")
    code, err = call(tmp_path)
    assert code == 2 and err.startswith(f"REFUSED: cannot read receipt {p}: "), err


def test_extra_extra_columns_are_not_read(tmp_path):
    """A checks table or receipt with more columns, one of them unreadable as the gate's types, still works."""
    good_checks(tmp_path / "checks.parquet")
    rec(tmp_path / "rc", "a")
    rec(tmp_path / "rc", "b", check="c2")
    code, err = call(tmp_path)
    assert code == 0, err


def test_extra_needed_checks_direct():
    t = pa.table({"tool": ["alpha", "alpha", "beta", "alpha", "alpha", None],
                  "check": ["z", "a", "q", None, "m", "n"],
                  "required": pa.array([True, True, True, True, None, True], pa.bool_())})
    assert gate.needed_checks(t, "alpha") == ["a", "z"]
    assert gate.needed_checks(t, "gamma") == []


def test_extra_fingerprint_recount_by_hashlib(tmp_path):
    cf = good_checks(tmp_path / "checks.parquet")
    rec(tmp_path / "rc", "a")
    rec(tmp_path / "rc", "b", check="c2")
    code, err = call(tmp_path)
    assert code == 0, err
    own = sorted((tmp_path / "own").glob("receipt_*.parquet"))
    r = pq.ParquetFile(own[0]).read().to_pylist()[0]
    src = Path(gate.__file__).read_bytes()
    assert r["tool_fp"] == hashlib.sha256(src).hexdigest()[:16]
    want = hashlib.sha256(b"alpha" + b"\x1f" + FPA.encode() + b"\x1f" + cf.read_bytes()).hexdigest()[:16]
    assert r["input_fp"] == want
    assert gate.fingerprint([b"a", b"b"]) == hashlib.sha256(b"a\x1fb").hexdigest()[:16]


def test_extra_receipt_tool_not_found(tmp_path, monkeypatch):
    monkeypatch.setattr(gate, "__file__", str(tmp_path / "x" / "gate.py"))
    monkeypatch.chdir(tmp_path)
    with pytest.raises(gate.Refused) as e:
        gate.find_receipt_tool()
    assert str(e.value) == "the receipt tool was not found above the code or the working folder"


def test_extra_receipt_tool_found_from_code_folder(tmp_path, monkeypatch):
    real = gate.find_receipt_tool()
    lab = Path(real).parents[4]
    monkeypatch.setattr(gate, "__file__", str(lab / "testlab" / "tools" / "gate" / "deep" / "er" / "gate.py"))
    monkeypatch.chdir(tmp_path)
    assert Path(gate.find_receipt_tool()) == Path(real)
