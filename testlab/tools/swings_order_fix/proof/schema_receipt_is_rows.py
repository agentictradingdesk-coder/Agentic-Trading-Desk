"""Proof: test_known_schema_as_real_sample reads the receipt's own parquet schema, which can never hold a SWINGS column.

The keeper (keeper.py check_real_sample) writes receipts/real_sample_schema.parquet as a TABLE with one row per real
column and the fields path, column, type. pq.read_schema of that file gives only those three field names, so the test's
regex matches none of them and `assert names` fails for any code. The real columns are the values of the 'column' field.
"""
import re
from pathlib import Path

import pyarrow.parquet as pq

HOME = Path(__file__).resolve().parent.parent
RX = re.compile(r'^(t|close|high|low|(dir|age|size|back)_[sml]|(start|p1|p2|p3|ext)_(px|t)_[sml])$')


def main() -> None:
    """Print the receipt's own field names and the real columns it holds as rows."""
    p = HOME / 'receipts' / 'real_sample_schema.parquet'
    sch = pq.read_schema(str(p))
    own = [f.name for f in sch]
    print('receipt file fields (what the test reads):', own)
    print('of these, matching the SWINGS regex:', [n for n in own if RX.match(n)])
    tab = pq.ParquetFile(str(p)).read(columns=['column', 'type']).to_pylist()
    real = [(r['column'], r['type']) for r in tab if RX.match(str(r['column']))]
    print(f'real SWINGS columns held as ROWS of the receipt: {len(real)}, first: {real[:6]}')
    print('so `names` in the test is always [], whatever src writes: the test should read the rows '
          '(column, type), not the receipt file schema.')


if __name__ == '__main__':
    main()
