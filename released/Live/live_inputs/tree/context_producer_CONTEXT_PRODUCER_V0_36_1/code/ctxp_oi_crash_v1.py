#!/usr/bin/env python3
"""ctxp_oi_crash_v1.py (CTXPROD): the crash hours where mkt_oi_usd left Binance's record by over 0.5 pct: is the gap in the coins of open interest or in the price? BUILD day only."""
import os, sys, time, calendar
import numpy as np
import pyarrow.parquet as pq
labroot, code, mroot = sys.argv[1:4]; d = 20251010
sys.path.append(code)
from lab3 import days as LD
lab = LD.Days(labroot, 'build'); t0 = calendar.timegm(time.strptime(str(d), '%Y%m%d'))
pt = lab.part_of('E2.S02', str(d)); coins = [c for c in lab.index(str(d), pt)['coins'] if c != 'MARKET']
oi = lab.read('E2.S02', 'v', [d], coins)[0]; a = lab.read('E2.S02', 'a', [d], coins)[0]; px = lab.read('C13.S01', 'v', [d], coins)[0]; mid = lab.read('C13.S05', 'v', [d], coins)[0]
T = {}
for c in coins:
    for sym in (c + 'USDT', '1000' + c + 'USDT'):
        p = os.path.join(mroot, 'day=%d' % d, sym + '.parquet')
        if os.path.isfile(p):
            x = pq.read_table(p, columns=['create_time_us', 'sum_open_interest', 'sum_open_interest_value']).to_pydict()
            T[c] = {int(u): (q, v) for u, q, v in zip(x['create_time_us'], x['sum_open_interest'], x['sum_open_interest_value'])}; break
for h in (20, 21, 22, 23):
    k = h * 60; t = t0 + k * 60; rows = []
    for i, c in enumerate(coins):
        r = T.get(c, {}).get((t - 300) * 1000000)
        if r and np.isfinite(oi[i, k]) and np.isfinite(px[i, k]):
            q, v = float(r[0]), float(r[1]); rows.append((v, c, oi[i, k] / q - 1, px[i, k] / (v / q) - 1, oi[i, k] * px[i, k] / v - 1, int(a[i, k])))
    rows.sort(reverse=True); tv = sum(x[0] for x in rows)
    print('hour', h, 'coins', len(rows), 'value-weighted: OI coins gap %.4f, price gap %.4f, total gap %.4f' % (sum(x[0] * x[2] for x in rows) / tv, sum(x[0] * x[3] for x in rows) / tv, sum(x[0] * x[4] for x in rows) / tv))
    for x in rows[:4]:
        print('   %s OI gap %.4f price gap %.4f total %.4f row age %d s' % (x[1], x[2], x[3], x[4], x[5]))
