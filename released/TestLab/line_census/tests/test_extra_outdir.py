"""T3 extra test for line_census: an OUT_DIR that is not a folder is refused, exit 2, nothing written (F7, 6.5)."""
import os

import line_census
import pyarrow as pa
import pyarrow.parquet as pq

SOURCES_SCHEMA = pa.schema([("name", pa.string()), ("path", pa.string()), ("row_col", pa.string()),
                            ("first_row", pa.int64())])


def test_extra_F7_out_dir_not_a_folder_refused(tmp_path):
    src = os.path.join(tmp_path, "a.parquet")
    pq.write_table(pa.table({"v": [0, 1]}), src)
    sources = os.path.join(tmp_path, "SOURCES.parquet")
    pq.write_table(pa.Table.from_pylist([{"name": "a", "path": src, "row_col": None, "first_row": 0}],
                                        schema=SOURCES_SCHEMA), sources)
    output = os.path.join(tmp_path, "OUTPUT.parquet")
    pq.write_table(pa.table({"file": ["a", "a"], "row": [0, 1]}), output)
    out = os.path.join(tmp_path, "no_such_folder")
    code = line_census.main(["--sources", sources, "--output", output, "--file-col", "file", "--row-col", "row",
                             "--out", out])
    assert code == 2
    assert not os.path.exists(out)
