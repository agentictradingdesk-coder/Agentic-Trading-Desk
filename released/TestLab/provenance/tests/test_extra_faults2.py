"""T3 extra tests for provenance, round 2 (tester5, 7 Dec 2026): survivors of the second check."""

import pyarrow.parquet as pq
import pytest

import provenance


def test_extra_mark_stale_empty_keeps_the_edge_schema():
    t = provenance.mark_stale({}, {})
    assert t.num_rows == 0 and t.schema == provenance.EDGE_SCHEMA


def test_extra_trace_with_no_edge_writes_the_edge_columns(tmp_path):
    led = tmp_path / "led"
    led.mkdir()
    out, prog = tmp_path / "o.bin", tmp_path / "p.py"
    out.write_bytes(b"o")
    prog.write_bytes(b"p")
    provenance.stamp(led, out, prog, "v", "r", [])
    assert provenance.main(["trace", "--ledger", str(led), "--file", str(out.resolve()), "--direction", "down",
                            "--out", str(tmp_path / "t")]) == 0
    t = pq.ParquetFile(tmp_path / "t" / "edges.parquet").read()
    assert t.num_rows == 0 and t.schema.names == ["from", "to", "depth", "stale"]


def test_extra_usage_names_the_tool(capsys):
    with pytest.raises(SystemExit):
        provenance.parse_args(["trace"])
    assert "usage: provenance trace" in capsys.readouterr().err
