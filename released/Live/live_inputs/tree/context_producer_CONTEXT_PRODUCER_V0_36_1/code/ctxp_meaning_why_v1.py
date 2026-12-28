#!/usr/bin/env python3
"""ctxp_meaning_why_v1.py (CTXPROD): why the 3 meaning fails of job 20265690: which minutes, which coins. BUILD days only."""
import os, sys, time, calendar
import numpy as np
import pyarrow.parquet as pq
store, labroot, code, mroot = sys.argv[1:5]; days = [20250922, 20251010, 20260108]
sys.path.append(code)
from lab3 import days as LD
st = LD.Days(store, 'build'); lab = LD.Days(labroot, 'build'); M = 1440
S = {'liqL_5m': 'A1.S12', 'liqS_5m': 'A1.S13'}
import importlib.util
sp = importlib.util.spec_from_file_location('reg', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'ctxp_registry_v1.py')); R = importlib.util.module_from_spec(sp); sp.loader.exec_module(R)
for d in days:
    pt = lab.part_of('A1.S08', str(d)); coins = [c for c in lab.index(str(d), pt)['coins'] if c != 'MARKET']
    for lab_, mk, cc in (('liqL_5m', 'A1.S12', 'A1.S08'), ('liqS_5m', 'A1.S13', 'A1.S09')):
        m1 = lab.read(mk, 'v', [d], ['MARKET'])[0, 0]; me = lab.read(mk, 'e', [d], ['MARKET'])[0, 0]; w = lab.reasons(mk, str(d))
        x = lab.read(cc, 'v', [d], coins)[0]; xs = np.where(np.isfinite(x), x, 0).sum(0); e = lab.read(cc, 'e', [d], coins)[0]; ww = lab.reasons(cc, str(d))
        diff = np.abs(xs - m1); bad = np.flatnonzero(np.isfinite(m1) & (diff > 0.5 * len(coins) + 0.5))
        print(d, lab_, 'minutes where the coin sum differs from', mk, ':', len(bad), 'finite with a reason on the MARKET row:', int((np.isfinite(m1) & (me != 0)).sum()), 'MARKET empty:', int((~np.isfinite(m1)).sum()))
        for k in bad[:6]:
            big = np.argsort(-np.nan_to_num(x[:, k]))[:3]
            print('  minute', k, 'coin sum', xs[k], 'market', m1[k], 'market reason', w[me[k]], 'coins valued', int(np.isfinite(x[:, k]).sum()), 'top', [(coins[i], float(x[i, k]), ww[e[i, k]]) for i in big])
cache = {}
def bin_(sym, d, label):
    p = os.path.join(mroot, 'day=%d' % d, sym + '.parquet')
    if p not in cache:
        cache[p] = None
        if os.path.isfile(p):
            t = pq.read_table(p, columns=['create_time_us', 'sum_open_interest_value']).to_pydict(); cache[p] = {int(a): b for a, b in zip(t['create_time_us'], t['sum_open_interest_value'])}
    return None if cache[p] is None else cache[p].get(label * 1000000)
for d in days:
    t0 = calendar.timegm(time.strptime(str(d), '%Y%m%d')); pt = lab.part_of('E2.S02', str(d)); coins = [c for c in lab.index(str(d), pt)['coins'] if c != 'MARKET']
    oi = lab.read('E2.S02', 'v', [d], coins)[0]; px = lab.read('C13.S01', 'v', [d], coins)[0]
    for h in range(1, 24):
        k = h * 60; t = t0 + k * 60; res = {}
        for lab_, lbl, kk in (('T-300 now', t - 300, k), ('T now', t, k), ('T-300 at m-5', t - 300, k - 5), ('T at m-5', t, k - 5)):
            a = b = 0.0; n = 0
            for i, c in enumerate(coins):
                y = None
                for sym in (c + 'USDT', '1000' + c + 'USDT'):
                    y = bin_(sym, d, lbl)
                    if y is not None:
                        break
                if y is not None and np.isfinite(oi[i, kk]) and np.isfinite(px[i, kk]):
                    a += oi[i, kk] * px[i, kk]; b += float(y); n += 1
            res[lab_] = (a / b - 1 if b else float('nan'), n)
        if abs(res['T-300 now'][0]) > 0.005 or d == 20251010 and h in (20, 21, 22):
            print(d, 'hour', h, {k_: ('%.4f' % v[0], v[1]) for k_, v in res.items()})
    r = {k_: [] for k_ in ()}
