"""T3 extra test of cache_every_coin_zip (tester2, 9 Dec 2026): write_check on a day with no rows still writes
the contract's column types (kills x_write_check__mutmut_22, the second column's pa.string() dropped, which only an
empty table shows: an empty array without a type is null)."""
import os

import pyarrow.parquet as pq

import cache_every_coin_zip as tool


def test_extra_write_check_empty_day_keeps_types(tmp_path):
    out = str(tmp_path)
    tool.write_check(out, '20261208', [], '2026-12-09T12:00:00Z')
    p = os.path.join(out, 'CACHE_CHECK_20261208.parquet')
    t = pq.ParquetFile(p).read()
    assert t.num_rows == 0
    assert t.schema.equals(tool.OUT_SCHEMA, check_metadata=False)
    assert [str(f.type) for f in t.schema] == [str(f.type) for f in tool.OUT_SCHEMA]
