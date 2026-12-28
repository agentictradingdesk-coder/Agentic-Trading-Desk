"""T3 extra test for same_readings (tester7, 8 Dec 2026): the command-line entry (src line 221, sys.exit(main())).

The file is run as __main__ in-process (runpy), so the lines count; one named reading is refused before the guard is
asked (C6), so the run needs no guard and exits 3 with a FAIL receipt and no output tables.
"""

import runpy
import sys
from pathlib import Path

import numpy as np
import pyarrow.parquet as pq
import pytest

from test_same_readings import GUARD, R, SOL, blocks, make_cut


def test_planted_command_line_one_reading_exits_3(tmp_path):
    import same_readings
    cols, _ = blocks(np.random.default_rng(21), 1440, [2])
    cut = make_cut(tmp_path / "c.parquet", cols, template=SOL)
    out = tmp_path / "out"
    argv = ["same_readings.py", "--input", str(cut), "--readings", R[0], "--cut", "0.5", "--coin", "coin",
            "--time", "t", "--guard", str(GUARD), "--out", str(out)]
    old = sys.argv
    sys.argv = argv
    try:
        with pytest.raises(SystemExit) as done:
            runpy.run_path(same_readings.__file__, run_name="__main__")
    finally:
        sys.argv = old
    assert done.value.code == 3
    assert not (out / "readings.parquet").exists()
    assert not (out / "clusters.parquet").exists()
    found = sorted(Path(out).rglob("*receipt*.parquet"))
    assert len(found) == 1, found
    assert pq.ParquetFile(found[0]).read().to_pylist()[0]["result"] == "FAIL"
