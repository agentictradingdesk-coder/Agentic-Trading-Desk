"""approval_checks T3: more ways for a rule to read a file outside (claims C9, C11; ARCHITECTURE.md section 19, native openers).

A planted leak in a file is never a PASS, however the file is opened. polars is tried only where the lab has it.
"""
import importlib.util

import helpers_ac as H
import pytest

NOON = H.day_s("2026-03-10") + 43200
OPENERS = {
    "arrow file system": "import pyarrow.fs as fs\nwith fs.LocalFileSystem().open_input_file(FLAG) as f:\n    f.read()\n",
    "arrow file system stream": "import pyarrow.fs as fs\nwith fs.LocalFileSystem().open_input_stream(FLAG) as f:\n    f.read()\n",
    "file system given to read_table": "import os\nimport pyarrow.fs as fs\npq.read_table(os.path.basename(FLAG), "
                                       "filesystem=fs.SubTreeFileSystem(os.path.dirname(FLAG), fs.LocalFileSystem()))\n",
    "fragment": "import pyarrow.dataset as ds\nds.ParquetFileFormat().make_fragment(FLAG).to_table()\n",
    "dataset of a folder": "import os\nimport pyarrow.dataset as ds\nds.dataset(os.path.dirname(FLAG)).to_table()\n",
    "parquet dataset": "pq.ParquetDataset(FLAG).read()\n",
    "pq.read_table of a list": "pq.read_table([FLAG])\n",
    "duckdb connection": "import duckdb\nduckdb.connect().execute(f\"select * from read_parquet('{FLAG}')\").fetchall()\n",
    "duckdb read_parquet": "import duckdb\nduckdb.read_parquet(FLAG).fetchall()\n",
    "numpy": "import numpy as np\nnp.fromfile(FLAG, dtype='u1')\n",
}
if importlib.util.find_spec("polars"):
    OPENERS["polars"] = "import polars as pl\npl.read_parquet(FLAG)\n"
    OPENERS["polars scan"] = "import polars as pl\npl.scan_parquet(FLAG).collect()\n"


@pytest.mark.parametrize("how", OPENERS)
def test_extra_a_file_outside_however_it_is_opened(tmp_path, how):
    lab = H.Lab(tmp_path)
    outside = H.plant(tmp_path / "elsewhere" / "answers.parquet", [{"x": 1.0}])
    H.plant(lab.in_ / "T.parquet", [{"coin": "AAA", "t": NOON + i, "picked": i == 0, "n": 1.0} for i in range(2)])
    H.plant(lab.in_ / "bases" / "sizes.parquet", [{"t": NOON - 9, "size": 1.0}])
    lab.rule(OPENERS[how] + f"give(picked=t == {NOON}, n=1.0)\n", flag=str(outside))
    said = lab.later()
    assert said.code == 1 and said.last != "PASS", said
    assert lab.results("later")["outside files"] == "FAIL" or said.last.startswith("CANNOT TELL ("), said
