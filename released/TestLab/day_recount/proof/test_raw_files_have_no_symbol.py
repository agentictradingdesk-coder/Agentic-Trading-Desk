"""Proof for the B7 dispute on tests/test_day_recount.py (builder7, 8 Dec 2026).

The tests write every raw trade file through table_of(), which takes its columns from
receipts/real_sample_schema.parquet. This prints the columns that schema file gives and the columns of a raw file
the tests write for one BTCUSDT trade. When 'symbol' (the coin) or 'T' (the trade time) is not among them, no code
can recount a coin-hour from those files: the coin and the time the recount needs are not in the file.
"""
import sys
from pathlib import Path

HOME = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HOME / 'tests'))
sys.path.insert(0, str(HOME / 'src'))

import pyarrow.parquet as pq  # noqa: E402

import test_day_recount as T  # noqa: E402

schema = pq.read_schema(T.find_schema_file())
print('schema file:', T.find_schema_file())
print('its columns:', schema.names)
row = T.trade('20261206', 'BTCUSDT', T.day_ms('20261206') + 12 * T.HOUR_MS + 1500, 1)
table = T.table_of([row])
print('a raw file the tests write for one BTCUSDT trade has columns:', table.column_names)
print('its rows:', table.to_pylist())
need = ['symbol', 't', 'p_m', 'p_e', 'q_m', 'q_e', 'T', 'm', 'X']
missing = [c for c in need if c not in table.column_names]
if missing:
    print('MISSING from the tests\' raw files: %s. answers.toml input (4) and the tests\' own recount() read them, so '
          'no code can find the coin or bin the trade; the 30 tests that read raw fail with KeyError.' % missing)
else:
    print('no column missing: this proof does not hold')
