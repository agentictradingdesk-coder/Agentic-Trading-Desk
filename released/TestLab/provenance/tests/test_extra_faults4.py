"""T3 extra tests for provenance, round 4 (tester5, 7 Dec 2026): survivors of the fourth check."""

import datetime

import pyarrow as pa
import pyarrow.parquet as pq
import pytest

import provenance

FIXED = datetime.datetime(2026, 12, 1, 12, 0, 0, 500, tzinfo=datetime.timezone.utc)


class FixedClock(datetime.datetime):
    @classmethod
    def now(cls, tz=None):
        return FIXED


def two_files(tmp_path):
    out, prog = tmp_path / "o.bin", tmp_path / "p.py"
    out.write_bytes(b"o")
    prog.write_bytes(b"p")
    return out.resolve(), prog.resolve()


def test_extra_stamp_reasons_name_what_is_wrong(tmp_path):
    led = tmp_path / "led"
    led.mkdir()
    out, prog = two_files(tmp_path)
    with pytest.raises(ValueError, match="^version and run id must not be empty$"):
        provenance.stamp(led, out, prog, "", "r", [])
    with pytest.raises(OSError, match="ledger folder missing"):
        provenance.stamp(tmp_path / "nope", out, prog, "v", "r", [])
    gone = tmp_path / "gone.bin"
    with pytest.raises(FileNotFoundError) as err:
        provenance.stamp(led, out, prog, "v", "r", [gone])
    assert str(gone.resolve()) in str(err.value)


def test_extra_stamp_with_no_input_keeps_text_columns(tmp_path):
    led = tmp_path / "led"
    led.mkdir()
    out, prog = two_files(tmp_path)
    p = provenance.stamp(led, out, prog, "v", "r", [])
    sch = pq.ParquetFile(p).schema_arrow
    assert sch.field("input_path").type == pa.string() and sch.field("input_fp").type == pa.string()


def test_extra_third_stamp_in_one_second_gets_count_2(tmp_path, monkeypatch):
    led = tmp_path / "led"
    led.mkdir()
    out, prog = two_files(tmp_path)
    monkeypatch.setattr(provenance.datetime, "datetime", FixedClock)
    p0 = provenance.stamp(led, out, prog, "v", "r", [])
    p1 = provenance.stamp(led, out, prog, "v", "r", [])
    p2 = provenance.stamp(led, out, prog, "v", "r", [])
    assert [p.name[-10:] for p in (p0, p1, p2)] == ["_0.parquet", "_1.parquet", "_2.parquet"]
    assert p0.name.startswith("stamp_20261201T120000Z_")


def test_extra_walk_cycle_away_from_start_ends():
    edges = [("s", "b"), ("b", "c"), ("c", "b")]
    assert provenance.walk(edges, "s", True) == {("s", "b"): 1, ("b", "c"): 2, ("c", "b"): 3}
