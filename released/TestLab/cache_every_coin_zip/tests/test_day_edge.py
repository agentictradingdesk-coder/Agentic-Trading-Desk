"""T2 day-edge test of cache_every_coin_zip (tester2, 9 Dec 2026): the REAL GATE's day edge on the recorder's sealed hours.
The planted network (ROUTER) and helpers come from the locked test file.
Ruling 7 (tester4, 10 Dec 2026): days 20261208 and 20261209 hour 00 left the live store; they are read from a copy rebuilt
from the archive tars (archive_feed), every expected answer unchanged."""
import calendar
import os
import time

import pyarrow.parquet as pq

from test_cache_every_coin_zip import (CALLS, D, archive_feed, iso, read_out, real_day_symbols, reset, run, write_settings,
                                       zname)


def test_real_day_edge_last_hour_belongs_to_day(tmp_path):
    """the guard's day edge, (d0, d0+86400]: the trades up to 00:00 of 20261209 are filed in day=20261208/hour=23 and belong to
    the day before, so every coin of that hour is a row of 20261208; a coin seen only in day=20261209/hour=00 is never a row"""
    feed = archive_feed()
    d0 = calendar.timegm(time.strptime(D, '%Y%m%d'))
    last = os.path.join(feed, 'sealed', 'day=%s' % D, 'trade', 'hour=23.parquet')
    t = pq.ParquetFile(last).read(columns=['symbol', 'T'])
    times = t.column('T').to_pylist()
    assert min(times) > (d0 + 23 * 3600) * 1000 - 60000 and max(times) <= (d0 + 86400) * 1000 + 60000
    syms = sorted(real_day_symbols(feed, D))
    next0 = os.path.join(feed, 'sealed', 'day=20261209', 'trade', 'hour=00.parquet')
    only_next = set(pq.ParquetFile(next0).read(columns=['symbol']).column('symbol').to_pylist()) - set(syms)
    cache = os.path.join(str(tmp_path), 'cache')
    out = os.path.join(str(tmp_path), 'out')
    os.makedirs(cache)
    os.makedirs(out)
    for s in syms:
        with open(os.path.join(cache, zname(s, D)), 'wb') as f:
            f.write(('edge-' + s).encode())
    st_ = write_settings(os.path.join(str(tmp_path), 'S.env'), feed, cache, out)
    reset(cache, {s: 'match' for s in syms})
    code, last_line, _ = run(D, st_)
    assert (code, last_line) == (0, 'CACHE OK %s %d coins' % (D, len(syms)))
    rows = [r['symbol'] for r in read_out(out, D).to_pylist()]
    assert set(t.column('symbol').to_pylist()) <= set(rows)
    assert not only_next & set(rows)
    assert CALLS and all(iso(D) in u for u in CALLS)
