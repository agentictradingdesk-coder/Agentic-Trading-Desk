"""T3 extra test of cache_every_coin_zip (tester2, 9 Dec 2026): write_check on a day with no rows still writes
the check table with the contract's column types (planted fault x_write_check__mutmut_22 drops the coin type)."""
import os

import pyarrow.parquet as pq

import cache_every_coin_zip as tool


def test_extra_write_check_empty_day_keeps_types(tmp_path):
    tool.write_check(str(tmp_path), '20261208', [], '2026-12-09T12:00:00Z')
    p = os.path.join(str(tmp_path), 'CACHE_CHECK_20261208.parquet')
    t = pq.ParquetFile(p).read()
    assert t.num_rows == 0
    assert t.schema.equals(tool.OUT_SCHEMA)
    assert [str(f.type) for f in t.schema][:2] == ['string', 'string']
