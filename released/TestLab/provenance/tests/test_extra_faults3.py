"""T3 extra tests for provenance, round 3 (tester5, 7 Dec 2026): survivors of the third check."""

import pyarrow as pa
import pyarrow.parquet as pq

import provenance


def two_files(tmp_path):
    out, prog = tmp_path / "o.bin", tmp_path / "p.py"
    out.write_bytes(b"o")
    prog.write_bytes(b"p")
    return out.resolve(), prog.resolve()


def test_extra_read_ledger_reads_only_the_ledger_columns(tmp_path):
    led = tmp_path / "led"
    led.mkdir()
    out, prog = two_files(tmp_path)
    p = provenance.stamp(led, out, prog, "v", "r", [])
    t = pq.ParquetFile(p).read().append_column("extra", pa.array(["x"]))
    pq.write_table(t, led / "with_extra.parquet")
    rows = provenance.read_ledger(led)
    assert len(rows) == 2
    assert all(list(r) == provenance.LEDGER_SCHEMA.names for r in rows)


def test_extra_missing_ledger_reason_named(tmp_path, capsys):
    out, _ = two_files(tmp_path)
    assert provenance.main(["trace", "--ledger", str(tmp_path / "nope"), "--file", str(out), "--direction", "up",
                            "--out", str(tmp_path / "t")]) == 3
    assert "ledger folder missing" in capsys.readouterr().err


def test_extra_stamp_refusal_reason_named(tmp_path, capsys):
    led = tmp_path / "led"
    led.mkdir()
    out, prog = two_files(tmp_path)
    assert provenance.main(["stamp", "--ledger", str(led), "--output", str(out), "--program", str(prog),
                            "--version", "", "--run-id", "r"]) == 2
    assert "version and run id must not be empty" in capsys.readouterr().err


def test_extra_stamp_command_keeps_the_version(tmp_path, capsys):
    led = tmp_path / "led"
    led.mkdir()
    out, prog = two_files(tmp_path)
    assert provenance.main(["stamp", "--ledger", str(led), "--output", str(out), "--program", str(prog),
                            "--version", "v7", "--run-id", "run3"]) == 0
    row = pq.ParquetFile(next(led.glob("*.parquet"))).read().to_pylist()[0]
    assert row["version"] == "v7" and row["run_id"] == "run3"
    capsys.readouterr()


def trace_to(tmp_path, out_dir):
    led = tmp_path / "led"
    led.mkdir()
    out, prog = two_files(tmp_path)
    provenance.stamp(led, out, prog, "v", "r", [])
    return provenance.main(["trace", "--ledger", str(led), "--file", str(out), "--direction", "up",
                            "--out", str(out_dir)])


def test_extra_trace_makes_a_nested_out_folder(tmp_path, capsys):
    assert trace_to(tmp_path, tmp_path / "a" / "b" / "c") == 0
    assert (tmp_path / "a" / "b" / "c" / "edges.parquet").is_file()
    capsys.readouterr()


def test_extra_trace_into_an_existing_empty_folder(tmp_path, capsys):
    (tmp_path / "there").mkdir()
    assert trace_to(tmp_path, tmp_path / "there") == 0
    assert (tmp_path / "there" / "edges.parquet").is_file()
    capsys.readouterr()
