"""T3 extra tests for cutoff (tester7, 8 Dec 2026): the REAL GATE tests and the last unrun lines.

test_real_*: cutoff run on the real_sample store itself, testlab/real_cases/cuts/CUT_SOL_20251014.parquet, read where it
lives, never copied (R16); its real columns and types: coin string, t timestamp[ns, UTC] (minute end), move_1m_pct double.
cutoff reads no real day of its own (answers.toml real_days: no), so no guard and no day edge are involved.
test_extra_*: the two exit-3 paths no other test reached: cut outputs that differ in types (they cannot be stacked for
one compare run) and a tool output that already holds cutoff's own cut column.
"""
import datetime
import sys
from pathlib import Path

import pyarrow as pa
import pyarrow.compute as pc
import pyarrow.parquet as pq

import cutoff

HOME = Path(__file__).resolve().parent.parent
LAB = next(p for p in HOME.parents if (p / "testlab" / "keeper" / "keeper.py").exists())
SOL = LAB / "testlab" / "real_cases" / "cuts" / "CUT_SOL_20251014.parquet"  # testlab/k set real_sample
UTC = datetime.timezone.utc
TS = pa.timestamp("us", tz="UTC")

REAL_TOOL = '''
import sys
import pyarrow as pa
import pyarrow.parquet as pq
src, dst, mode = sys.argv[1], sys.argv[2], sys.argv[3]
pf = pq.ParquetFile(src)
t = pf.read(columns=["coin", "t", "move_1m_pct"]).sort_by([("t", "ascending")])
m = t.column("move_1m_pct").to_pylist()
v = [None] + m[:-1] if mode == "past" else m[1:] + [None]
pq.write_table(pa.table({"coin": t.column("coin"), "t": t.column("t"), "v": pa.array(v, pa.float64())}), dst)
'''

ODD_TOOL = '''
import sys
import pyarrow as pa
import pyarrow.parquet as pq
src, dst, mode = sys.argv[1], sys.argv[2], sys.argv[3]
pf = pq.ParquetFile(src)
t = pf.read(columns=pf.schema_arrow.names)
n = t.num_rows
if mode == "typed":
    out = pa.table({"id": t.column("id"), "t": t.column("t"),
                    "x": pa.array(list(range(n)), pa.int64() if n < 5 else pa.float64())})
else:
    out = pa.table({"id": t.column("id"), "t": t.column("t"), "__cutoff_cut__": t.column("id")})
pq.write_table(out, dst)
'''


def write_script(folder: Path, text: str) -> Path:
    path = folder / "tool_under_test.py"
    path.write_text(text, encoding="utf-8")
    return path


def read_all(path: Path) -> pa.Table:
    with pq.ParquetFile(str(path)) as pf:
        return pf.read(columns=pf.schema_arrow.names)


def real_cuts() -> list[datetime.datetime]:
    """Two real minute times of the SOL cut, a quarter and three quarters into its rows."""
    with pq.ParquetFile(str(SOL)) as pf:
        times = sorted(pf.read(columns=["t"]).column("t").to_pylist())
    return [times[len(times) // 4], times[(3 * len(times)) // 4]]


def real_argv(tmp_path: Path, mode: str) -> tuple[Path, list[str]]:
    script = write_script(tmp_path, REAL_TOOL)
    out = tmp_path / "out"
    out.mkdir()
    cuts = ",".join(c.astimezone(UTC).isoformat() for c in real_cuts())
    return out, ["--run", f"{sys.executable} -B {script} {{input}} {{output}} {mode}", "--input", str(SOL),
                 "--in-time", "t", "--out-time", "t", "--key", "coin,t", "--cuts", cuts, "--out", str(out)]


def test_real_past_only_tool_passes_on_real_cut(tmp_path):
    """A tool that uses only the row before, on the real cut: no finding at either cut, planted caught, input unchanged."""
    before = SOL.read_bytes()
    out, argv = real_argv(tmp_path, "past")
    assert cutoff.main(argv) == 0
    assert SOL.read_bytes() == before
    rows = read_all(out / "cuts.parquet").to_pylist()
    real = [r for r in rows if not r["planted"]]
    assert len(real) == 2
    assert all(r["n_findings"] == 0 for r in real)
    assert all(0 < r["n_rows_cut"] == r["n_rows_full"] for r in real)
    assert any(r["planted"] and r["n_findings"] > 0 for r in rows)
    found = read_all(out / "findings.parquet")
    assert found.filter(pc.invert(found.column("planted"))).num_rows == 0


def test_real_next_row_tool_caught_on_real_cut(tmp_path):
    """A tool that uses the next row, on the real cut: every cut has a finding, in column v."""
    out, argv = real_argv(tmp_path, "next")
    assert cutoff.main(argv) == 0
    real = [r for r in read_all(out / "cuts.parquet").to_pylist() if not r["planted"]]
    assert len(real) == 2
    assert all(r["n_findings"] >= 1 for r in real)
    found = [r for r in read_all(out / "findings.parquet").to_pylist() if not r["planted"]]
    assert {r["column"] for r in found} == {"v"}


def small_argv(tmp_path: Path, mode: str, cuts: list[datetime.datetime]) -> tuple[Path, list[str]]:
    base = datetime.datetime(2026, 1, 5, 9, 0, tzinfo=UTC)
    rows = [{"id": i, "t": base + datetime.timedelta(minutes=5 * i), "x": i} for i in range(10)]
    src = tmp_path / "in.parquet"
    pq.write_table(pa.Table.from_pylist(rows, schema=pa.schema([("id", pa.int64()), ("t", TS), ("x", pa.int64())])),
                   str(src))
    script = write_script(tmp_path, ODD_TOOL)
    out = tmp_path / "out"
    out.mkdir()
    return out, ["--run", f"{sys.executable} -B {script} {{input}} {{output}} {mode}", "--input", str(src),
                 "--in-time", "t", "--out-time", "t", "--key", "id", "--cuts",
                 ",".join(c.isoformat() for c in cuts), "--out", str(out)]


BASE = datetime.datetime(2026, 1, 5, 9, 0, tzinfo=UTC)


def test_extra_cut_outputs_differing_types_exit_3(tmp_path):
    """Cut 1 keeps 4 rows (x int64), cut 2 keeps 7 rows (x float64): they cannot be stacked, exit 3, nothing written."""
    out, argv = small_argv(tmp_path, "typed", [BASE + datetime.timedelta(minutes=15),
                                                BASE + datetime.timedelta(minutes=30)])
    assert cutoff.main(argv) == 3
    assert not (out / "findings.parquet").exists()


def test_extra_output_holding_cut_column_exit_3(tmp_path):
    """A tool output that already holds __cutoff_cut__ is refused: exit 3, nothing written."""
    out, argv = small_argv(tmp_path, "named", [BASE + datetime.timedelta(minutes=20)])
    assert cutoff.main(argv) == 3
    assert not (out / "findings.parquet").exists()
