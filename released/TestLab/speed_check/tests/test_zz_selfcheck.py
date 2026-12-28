"""The planted program checked alone (so a locked test never rests on a broken bench, TL01), then the tool's run rows
recounted against direct runs of the same program by this separate code (C2, C3)."""
import subprocess
import sys

import pyarrow.parquet as pq

from test_speed_check import Bench, ok, table


def direct(b, mode, inp, out, extra=()):
    return subprocess.run([sys.executable, "-B", str(b.prog), mode, str(b.calls), str(inp), str(out), *extra],
                          capture_output=True, text=True, timeout=120)


def test_recount_run_rows_match_direct_runs_of_the_planted_program_C2_C3(tmp_path):
    b = Bench(tmp_path)
    files = b.inputs([1, 2])
    folders = b.inputs([4], folder=True)
    for mode, inp, extra in (("line", files[0], []), ("square", files[1], []), ("mem", files[0], []),
                             ("folder", folders[0], []), ("steps", files[1], [str(tmp_path / "st.parquet")]),
                             ("flat", folders[0], [])):
        p = direct(b, mode, inp, tmp_path / f"o_{mode}", extra)
        assert p.returncode == 0, (mode, p.stderr)
    assert (tmp_path / "o_line").stat().st_size == 1000
    assert (tmp_path / "o_flat").stat().st_size == 4000
    assert sorted(x.name for x in (tmp_path / "o_folder").iterdir()) == ["a.bin", "b.bin"]
    assert pq.ParquetFile(tmp_path / "st.parquet").read().to_pylist()[1] == {"step": "grow", "seconds": 0.08}
    assert direct(b, "fail", files[1], tmp_path / "f").returncode == 3
    assert len(b.called()) == 7

    ins = b.inputs([1, 2, 4])
    p, out, _ = b.run("flat", [1, 2, 4], 100, paths=ins)
    ok(p)
    _, runs, _ = table(out)
    sizes = []
    for i, inp in enumerate(ins):
        dp = tmp_path / f"d_{i}"
        assert direct(b, "flat", inp, dp).returncode == 0
        sizes.append(dp.stat().st_size)
    assert [r["output_bytes"] for r in runs] == sizes
    assert [r["exit_code"] for r in runs] == [0, 0, 0]
