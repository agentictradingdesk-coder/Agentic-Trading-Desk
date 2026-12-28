"""pt_l0_tables_v2.py (Live/paper_trading V2_0, L0, REPLAY2 for STRATEGY, 22 Nov 2026): THE ONE WAY every V2_0 table file is written and
read: Parquet, fixed column types, zstd, dictionary strings. a rule of the owner: what tools read is never text
A schema is a tuple of (column, kind), kind one of 'str', 'int' (int64), 'float' (float64). None is a null (EMPTY is never 0).
  write_table(path, schema, rows)   rows: dicts with every column; written to path + '.tmp' then moved (never a half file)
  read_table(path, schema)          -> [dict]; refuses (Refused BAD_SCHEMA) a file whose column names, order or types differ
The shared reader of agent PARQUET (hb/PARQUET.txt) replaces this module when it lands (KNOWN_GAPS_REFEREE_V2.md P1)."""
import os
from typing import cast

from pt_l0_base import Refused

KINDS = ('str', 'int', 'float')


def _arrow_type(pa, kind):
    if kind not in KINDS:
        raise Refused('BAD_SCHEMA', 'kind %r, want one of %s' % (kind, KINDS))
    return {'str': pa.string(), 'int': pa.int64(), 'float': pa.float64()}[kind]


def arrow_schema(schema):
    import pyarrow as pa
    return pa.schema([(c, _arrow_type(pa, k)) for c, k in schema])


def write_table(path, schema, rows):
    import pyarrow as pa
    import pyarrow.parquet as pq
    sch = arrow_schema(schema)
    cols = {c: [r[c] for r in rows] for c, _ in schema}
    t = pa.Table.from_pydict(cols, schema=sch)
    strs = [c for c, k in schema if k == 'str']   # dictionary encoding for the string columns only (pyarrow takes a list; its type stub says bool)
    pq.write_table(t, path + '.tmp', compression='zstd', use_dictionary=cast(bool, strs))
    os.replace(path + '.tmp', path)


def read_table(path, schema):
    import pyarrow.parquet as pq
    try:
        t = pq.read_table(path)
    except Exception as e:  # not a Parquet file (a text file, a half file): refused, never guessed
        raise Refused('BAD_SCHEMA', '%s: not a Parquet table (%s)' % (path, type(e).__name__))
    want = arrow_schema(schema)
    got = [(f.name, str(f.type)) for f in t.schema]
    exp = [(f.name, str(f.type)) for f in want]
    if got != exp:
        raise Refused('BAD_SCHEMA', '%s: columns %s, want %s' % (path, got, exp))
    return t.to_pylist()
