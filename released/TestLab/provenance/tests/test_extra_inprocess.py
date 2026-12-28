"""T3 extra tests for provenance (tester5, 7 Dec 2026): stamp and trace run in-process so every line is counted,
and the REAL GATE case on the real_sample store.

real_sample: testlab/tools/compare/receipts/receipts.parquet (the compare tool's real receipts store).
"""

import hashlib
import runpy
import sys
from pathlib import Path

import pyarrow.parquet as pq
import pytest

import provenance

HOME = Path(__file__).resolve().parent.parent
LAB = next(p for p in HOME.parents if (p / "testlab" / "keeper" / "keeper.py").exists())
REAL = LAB / "testlab" / "tools" / "compare" / "receipts" / "receipts.parquet"
SRC = HOME / "src" / "provenance.py"


def fp16(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()[:16]


def files(root, *names):
    out = []
    for n in names:
        p = root / n
        p.write_bytes(n.encode() * 3)
        out.append(p.resolve())
    return out


def chain(tmp_path):
    """a -> b -> c, each built by prog."""
    led = tmp_path / "ledger"
    led.mkdir()
    a, b, c, prog = files(tmp_path, "a.bin", "b.bin", "c.bin", "prog.py")
    assert provenance.main(["stamp", "--ledger", str(led), "--output", str(b), "--program", str(prog),
                            "--version", "v1", "--run-id", "r1", "--input", str(a)]) == 0
    provenance.stamp(led, c, prog, "v1", "r2", [b])
    return led, a, b, c, prog


def trace(led, f, direction, out):
    return provenance.main(["trace", "--ledger", str(led), "--file", str(f), "--direction", direction,
                            "--out", str(out)])


def edges(out):
    return {(r["from"], r["to"]): (r["depth"], r["stale"])
            for r in pq.ParquetFile(out / "edges.parquet").read().to_pylist()}


def receipt(out):
    rc = [p for p in out.glob("receipt_*.parquet")]
    assert len(rc) == 1, rc
    return pq.ParquetFile(rc[0]).read().to_pylist()[0]


def test_extra_trace_down_and_up_in_process(tmp_path):
    led, a, b, c, prog = chain(tmp_path)
    assert trace(led, a, "down", tmp_path / "o1") == 0
    assert edges(tmp_path / "o1") == {(str(a), str(b)): (1, False), (str(b), str(c)): (2, False)}
    assert receipt(tmp_path / "o1")["result"] == "PASS"
    assert not (tmp_path / "o1" / "draft.parquet").exists()
    assert trace(led, c, "up", tmp_path / "o2") == 0
    assert edges(tmp_path / "o2") == {(str(b), str(c)): (1, False), (str(prog), str(c)): (1, False),
                                     (str(a), str(b)): (2, False), (str(prog), str(b)): (2, False)}


def test_extra_changed_and_gone_input_stale_fail_receipt(tmp_path):
    led, a, b, c, prog = chain(tmp_path)
    a.write_bytes(b"changed")
    assert trace(led, b, "up", tmp_path / "o1") == 0
    got = edges(tmp_path / "o1")
    assert got[(str(a), str(b))] == (1, True) and got[(str(prog), str(b))] == (1, False)
    rc = receipt(tmp_path / "o1")
    assert rc["result"] == "FAIL" and rc["n_fail"] == 1 and rc["n_cases"] == 2 and rc["n_pass"] == 1
    a.unlink()  # gone but stamped: traced from the fingerprint the ledger recorded
    assert trace(led, a, "down", tmp_path / "o2") == 0
    assert edges(tmp_path / "o2")[(str(a), str(b))] == (1, True)


def test_extra_given_file_gone_and_never_stamped(tmp_path, capsys):
    led, *_ = chain(tmp_path)
    assert trace(led, tmp_path / "never.bin", "down", tmp_path / "o") == 2
    assert "never stamped" in capsys.readouterr().err
    assert not (tmp_path / "o" / "edges.parquet").exists()


def test_extra_ledger_missing_or_unreadable(tmp_path, capsys):
    a, = files(tmp_path, "a.bin")
    assert trace(tmp_path / "nope", a, "down", tmp_path / "o") == 3
    led = tmp_path / "led"
    led.mkdir()
    (led / "bad.parquet").write_bytes(b"not parquet")
    assert trace(led, a, "down", tmp_path / "o") == 3
    assert capsys.readouterr().err.count("cannot read the ledger") == 2
    assert not (tmp_path / "o").exists()


def test_extra_edges_already_there(tmp_path, capsys):
    led, a, *_ = chain(tmp_path)
    (tmp_path / "o").mkdir()
    (tmp_path / "o" / "edges.parquet").write_bytes(b"keep")
    assert trace(led, a, "down", tmp_path / "o") == 3
    assert (tmp_path / "o" / "edges.parquet").read_bytes() == b"keep"
    assert "already there" in capsys.readouterr().err


def test_extra_out_cannot_be_made(tmp_path, capsys):
    led, a, *_ = chain(tmp_path)
    (tmp_path / "file").write_bytes(b"x")
    assert trace(led, a, "down", tmp_path / "file" / "o") == 3
    assert "cannot write outputs" in capsys.readouterr().err


def test_extra_receipt_tool_failure(tmp_path, monkeypatch, capsys):
    led, a, *_ = chain(tmp_path)
    bad = tmp_path / "bad_receipt.py"
    bad.write_text("import sys\nsys.stderr.write('planted failure')\nsys.exit(1)\n")
    monkeypatch.setattr(provenance, "RECEIPT_TOOL", str(bad))
    assert trace(led, a, "down", tmp_path / "o") == 3
    assert "planted failure" in capsys.readouterr().err
    assert not (tmp_path / "o" / "draft.parquet").exists()


def test_extra_find_receipt_tool_none_found(tmp_path):
    got = provenance.find_receipt_tool([tmp_path])
    assert got == tmp_path.joinpath("receipt", "src", "receipt.py")


def test_extra_stamp_refusals(tmp_path, capsys):
    led = tmp_path / "led"
    led.mkdir()
    out, prog = files(tmp_path, "o.bin", "p.py")
    with pytest.raises(ValueError):
        provenance.stamp(led, out, prog, " ", "r", [])
    with pytest.raises(OSError):
        provenance.stamp(tmp_path / "nope", out, prog, "v", "r", [])
    with pytest.raises(FileNotFoundError):
        provenance.stamp(led, out, prog, "v", "r", [tmp_path / "missing.bin"])
    assert provenance.main(["stamp", "--ledger", str(led), "--output", str(out), "--program", str(prog),
                            "--version", "v", "--run-id", "", "--input", str(out)]) == 2
    assert "REFUSED" in capsys.readouterr().err
    assert not list(led.iterdir())


def test_extra_command_line_entry(tmp_path, monkeypatch):
    led = tmp_path / "led"
    led.mkdir()
    out, prog = files(tmp_path, "o.bin", "p.py")
    monkeypatch.setattr(sys, "argv", ["provenance.py", "stamp", "--ledger", str(led), "--output", str(out),
                                      "--program", str(prog), "--version", "v", "--run-id", "r"])
    with pytest.raises(SystemExit) as done:
        runpy.run_path(str(SRC), run_name="__main__")
    assert done.value.code == 0
    rows = pq.ParquetFile(next(led.glob("*.parquet"))).read().to_pylist()
    assert len(rows) == 1 and rows[0]["input_path"] is None and rows[0]["input_fp"] is None


def test_real_store_stamped_and_traced(tmp_path):
    """The real compare receipts store as an input: stamped as it is, traced down, not stale, never changed."""
    assert REAL.exists(), REAL
    before = REAL.read_bytes()
    led = tmp_path / "led"
    led.mkdir()
    out, prog = files(tmp_path, "built.parquet", "maker.py")
    provenance.stamp(led, out, prog, "v1", "real", [REAL])
    row = pq.ParquetFile(next(led.glob("*.parquet"))).read().to_pylist()[0]
    assert row["input_path"] == str(REAL.resolve()) and row["input_fp"] == fp16(REAL)
    assert trace(led, REAL, "down", tmp_path / "o") == 0
    assert edges(tmp_path / "o") == {(str(REAL.resolve()), str(out)): (1, False)}
    rc = receipt(tmp_path / "o")
    assert rc["result"] == "PASS" and rc["input_fp"] == fp16(REAL) and rc["n_cases"] == 1
    assert REAL.read_bytes() == before
