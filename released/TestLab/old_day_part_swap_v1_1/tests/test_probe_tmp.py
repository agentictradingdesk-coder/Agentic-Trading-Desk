"""A real test of the receipt's shape (tester, 15 Dec 2026). This file first held a probe of the real layout; the
keeper refuses rm at T2, so it holds this test instead (the name stays)."""
import re

import pyarrow.parquet as pq
from helpers_rs import OUT_COLUMNS
from test_real_row_swap import run_real


def test_real_refusal_receipt_has_the_contract_columns(tmp_path):
    """output_row on real data: a refused real --dry run writes the 13 columns, int64 bytes, one stamp per call"""
    rc, rows = run_real(tmp_path, ['20261210'])
    assert rc == 2 and rows
    table = pq.ParquetFile(tmp_path / 'RECEIPT.parquet').read()
    assert table.schema.names == OUT_COLUMNS
    for name in OUT_COLUMNS:
        want = 'int64' if name in ('old_bytes', 'new_bytes') else 'string'
        assert str(table.schema.field(name).type) == want, name
    stamps = {r['stamp'] for r in rows}
    assert len(stamps) == 1 and re.match(r'^\d{8}T\d{6}Z$', stamps.pop())
