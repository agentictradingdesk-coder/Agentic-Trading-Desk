"""fr_l4_store.py (Live/feed_refill V1.2, LIVE4 31 Oct 2026; layer L4): the refill's files, each written to .part then renamed: the hour
parts and the report. parquet_writer is V1.1's (run_vision_refill_v1.py) with the columns and the stream folder as arguments;
write_report is the two runners' report write (json, indent 1)."""
import json
import os

from fr_l0_base import TRADE_COLS


def parquet_writer(out, parts, cols=TRADE_COLS, stream='trade'):
    """write_part(hh, rows): <out>/day=<D>/<stream>/hour=<HH>.refill.parquet, the columns cols, zstd, .part then rename (V1.1: the trade
    runner's parquet_writer and the aggTrade runner's writer, the same body with their own columns and folder)"""
    import pyarrow as pa, pyarrow.parquet as pq
    typ = {'string': pa.string(), 'int64': pa.int64(), 'int8': pa.int8(), 'bool': pa.bool_()}
    schema = pa.schema([(n, typ[t]) for n, t in cols])

    def write_part(hh, rows):
        d = os.path.join(out, 'day=%s' % hh[:8], stream); os.makedirs(d, exist_ok=True)
        p = os.path.join(d, 'hour=%s.refill.parquet' % hh[8:10]); tmp = p + '.part'
        t = pa.table({n: [r.get(n) for r in rows] for n, _ in cols}, schema=schema)
        pq.write_table(t, tmp, compression='zstd'); os.replace(tmp, p)
        parts[p] = len(rows)
    return write_part


def write_report(rp, rep):
    """REFILL_REPORT_*.json written whole: <rp>.part, then os.replace"""
    tmp = rp + '.part'
    with open(tmp, 'w') as f: json.dump(rep, f, indent=1)
    os.replace(tmp, rp)
