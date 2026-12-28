#!/usr/bin/env python3
"""oracle_E3_v2.py (the JUDGE lane, 5 Oct 2026). PAPER F258. STEP 3 (test), T3. Edition 2 = edition 1 (oracle_E3_v1.py, imported whole
and unchanged: parse(), answer(), flag_states(), T2) with real_day(D, coins, workers): THE INDEPENDENT READING OF E3 ON A REAL DAY, written
from registers/CARD_E3_V1.md part 3 (rules 1 to 13) and the source spec, never from the producer or the reader: each raw Tardis file is
opened with gzip and split, a row judged (rule 3) by oracle_E1_v3's judge() (the line rule of the two readers' specs, written apart from
them), the pair (mark, index) of one row found here (rules 1, 2, 4 to 6), the basis, the speeds and the median computed here (rules 7 to
9) with exact fractions. real_day gives {setting: {coin or MARKET: {P: (value as shown, empty reason or None, known_at us or None when
empty)}}} for S01 of every coin named (roster names: PEPE is 1000PEPEUSDT) and S02, S03 over the week's roster, at the 1,440 minute ends.
READING NOTES: R1 to R3 of oracle_E1_v3 (a broken file, rows of one arrival in file order, a bad row with no arrival).
  python3 oracle_E3_v2.py 20260917 BTC,PEPE,HYPE [workers]"""
import os, sys
from bisect import bisect_right
from collections import Counter
from decimal import Decimal
from fractions import Fraction
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from oracle_E3_v1 import *                                    # edition 1 whole (the plant reading of T2)
import oracle_E1_v3 as RAW                                    # the raw line rule only: fpath, HDR, judge, d0us, dshift, dname, roster_of
import gzip
US = 1_000_000; MIN_US = 60 * US; LV = 61_000_000


def load_pair(sym, D):
    """the Binance file of day D: dict(status, rows [(arrival, line, b Fraction, dup)] of good rows carrying mark and index, arrs, bad)"""
    p, name = RAW.fpath('B', sym, D); out = dict(status='NO_FILE', rows=[], arrs=[], bad=[])
    if not os.path.exists(p):
        return out
    try:
        with open(p, 'rb') as fh:
            lines = gzip.decompress(fh.read()).decode('utf-8').split('\n')
    except Exception:
        out['status'] = 'BROKEN'; return out
    if lines and lines[-1] == '':
        lines.pop()
    if lines and lines[0] != RAW.HDR:
        out['status'] = 'BROKEN'; return out
    out['status'] = 'OK' if len(lines) > 1 else 'EMPTY'
    seen = set(); prev = RAW.d0us(D)
    for i, l in enumerate(lines[1:]):
        dup = l in seen; seen.add(l); sp = l.split(',')
        ok, arr = RAW.judge(sp, 'binance-futures', name); eff = arr if arr is not None else prev
        if not ok:
            out['bad'].append((i, eff))
        elif sp[10] != '' and sp[9] != '':
            mk, ix = Fraction(Decimal(sp[10])), Fraction(Decimal(sp[9]))
            out['rows'].append((arr, i, 10000 * (mk - ix) / ix, dup))
        prev = eff
    out['rows'].sort(key=lambda r: (r[0], r[1])); out['arrs'] = [r[0] for r in out['rows']]
    return out


def coin_reads(job):
    """one coin's basis reads (rules 1 to 6) at P, P - 60 s and P - 300 s for the 1,440 minute ends of D"""
    coin, sym, D = job; F = {}
    def file(d):
        if d not in F:
            F[d] = load_pair(sym, d)
        return F[d]
    def read(tau):
        d = RAW.dname(tau); A = file(d); touched = [A]; j = bisect_right(A['arrs'], tau) - 1 if A['status'] in ('OK', 'EMPTY') else -1
        src, row = (A, A['rows'][j]) if j >= 0 else (None, None)
        if row is None and A['status'] in ('OK', 'EMPTY'):
            Bf = file(RAW.dshift(d, -1)); touched.append(Bf)
            if Bf['status'] in ('OK', 'EMPTY') and Bf['rows']:
                src, row = Bf, Bf['rows'][-1]
        elif row is None:
            touched.append(file(RAW.dshift(d, -1)))
        st = [t['status'] for t in touched]
        if 'NO_FILE' in st:
            return ('NO_FILE',)
        if 'BROKEN' in st:
            return ('BAD_INPUT',)
        for t in touched:
            if any((row is None or t is not src or line > row[1]) and eff <= tau for line, eff in t['bad']):
                return ('BAD_INPUT',)
        if row is None:
            return ('NO_VALUE',)
        if tau - row[0] > LV:
            return ('STALE_VALUE',)
        return ('VAL', row[2], row[0], row[3])
    d0 = RAW.d0us(D); out = {}
    for k in range(1440):
        P = d0 + k * MIN_US; out[P] = (read(P), read(P - 60 * US), read(P - 300 * US))
    return coin, out


def real_day(D, coins, workers=8):
    ro = RAW.roster_of(D); sym = dict(ro)
    from multiprocessing import Pool
    with Pool(workers) as pool:
        got = dict(pool.map(coin_reads, [(c, s, D) for c, s in ro], chunksize=1))
    ref = {'S01': {}, 'S02': {'MARKET': {}}, 'S03': {'MARKET': {}}}
    for c in coins:
        ref['S01'][c] = {P: (('EMPTY:' + r[0], r[0], None) if r[0] != 'VAL' else (canon(rnd4(r[1])), None, r[2])) for P, (r, a, b) in got[c].items()}
    for sid, w in (('S02', 1), ('S03', 2)):
        W = 60 * US if sid == 'S02' else 300 * US
        for P in sorted(got[ro[0][0]]):
            vis, left = [], []
            for c, s in ro:
                r1, r0 = got[c][P][0], got[c][P][w]
                bad = [x[0] for x in (r1, r0) if x[0] != 'VAL']
                if bad:
                    left.append(bad[0])
                else:
                    vis.append(((r1[1] - r0[1]) * 60 * US / W, r1[2]))
            if not vis:
                rs = set(left); r = rs.pop() if len(rs) == 1 else 'ALL_COINS_EMPTY'; ref[sid]['MARKET'][P] = ('EMPTY:' + r, r, None)
            else:
                ref[sid]['MARKET'][P] = (canon(rnd4(median([v for v, a in vis]))), None, max(a for v, a in vis))
    return ref


if __name__ == '__main__':
    import time
    t0 = time.time(); ref = real_day(sys.argv[1], sys.argv[2].split(','), int(sys.argv[3]) if len(sys.argv) > 3 else 8)
    for s in sorted(ref):
        for c in sorted(ref[s]):
            print(s, c, dict(Counter(v[1] or 'value' for v in ref[s][c].values())))
    print('oracle_E3_v2 real_day %s: %.1f s' % (sys.argv[1], time.time() - t0))
