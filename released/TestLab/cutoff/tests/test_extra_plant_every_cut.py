"""T3 extra (tester5, 7 Dec 2026): the planted check's findings of every cut are written, not only the last cut's.

Claim (card, output_row): for each cut copy the last kept row holds an empty planted_next where the full input holds
the later value, and the planted findings are written with planted = true. So with two cuts that each hide a later
row, findings.parquet holds planted findings at both cuts, and the planted row of cuts.parquet counts all of them.
The tool under test is cutoff's own pass-through tool (clean: it gives no finding of its own).
"""
import datetime
import sys
from pathlib import Path

import pyarrow as pa
import pyarrow.parquet as pq

import cutoff

UTC = datetime.timezone.utc
TIMES = [datetime.datetime(2026, 5, 1, 0, m, tzinfo=UTC) for m in (1, 2, 3, 4)]


def read(path: Path) -> list[dict]:
    with pq.ParquetFile(str(path)) as pf:
        return pf.read(columns=pf.schema_arrow.names).to_pylist()


def test_planted_findings_at_every_cut(tmp_path: Path) -> None:
    src = tmp_path / "in.parquet"
    table = pa.table({"ts": pa.array(TIMES, type=pa.timestamp("us", tz="UTC")), "v": pa.array([1, 2, 3, 4])})
    pq.write_table(table, str(src))
    out = tmp_path / "out"
    out.mkdir()
    tool = Path(cutoff.__file__).with_name("passthrough.py")
    code = cutoff.main(["--run", f"{sys.executable} -B {tool} {{input}} {{output}}", "--input", str(src),
                        "--in-time", "ts", "--out-time", "ts", "--key", "ts",
                        "--cuts", f"{TIMES[1].isoformat()},{TIMES[2].isoformat()}", "--out", str(out)])
    assert code == 0
    planted = [r for r in read(out / "findings.parquet") if r["planted"]]
    assert {r["cut"] for r in planted} == {TIMES[1], TIMES[2]}
    assert not [r for r in read(out / "findings.parquet") if not r["planted"]]
    plant_row = [r for r in read(out / "cuts.parquet") if r["planted"]]
    assert len(plant_row) == 1
    assert plant_row[0]["n_findings"] == len(planted)
