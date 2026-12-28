#!/usr/bin/env python3
"""levels_common_v1.py (the JUDGE, 4 Oct 2026). PAPER F258. STEP 1, SUB-STEP 1f: THE SHARED LEVELS WRITER for any producer. A producer's
levels script computes, per day and setting, one value per minute end (1,440) per coin (scope coin) or for the market (scope market), with an
empty reason per minute ('' = a value; else the reason), and hands them here. Same measures and names as levels_liq_v8.py, so a card cites them
the same way (L:<day>:<scope>:<setting>:<measure>):
 per coin (numbers): rows, valued_minutes, empty_<reason>, zero, negative, nonzero_minutes, nonzero_middle, nonzero_top12_cut (the coin's big
   level), max, q10, q50, q90 (of all valued minutes, for signed values), minutes_ge_<floor>, day_usd (dollar sums only); (text): state_<STATE>.
 per setting: SIZE coins_with_too_few_minutes (under 10 non-zero), large, mid and small coin (by their own absolute sum), COINS
   top12_cut_lowest and _highest (coin and value), coins_reaching_<floor>.
 market (scope market): MARKET minutes_valued, minutes_empty, minutes_at_0, negative, nonzero_q25 to q99, max, q10, q50, q90,
   minutes_ge_<floor>, state_<STATE> for text.
  import levels_common_v1 as LC; R = LC.coin_setting(D, sid, V, RE, floors) or LC.market_setting(D, sid, v, re, floors); LC.write(tag, R, inputs, __file__)"""
import csv, hashlib, os, sys, time
from collections import Counter
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); REG = os.path.join(HERE, '..', 'registers'); MINN = 10


def q(a, p):
    return round(float(np.percentile(a, p)), 2) if len(a) else 0.0


def sha16(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()[:16]


def _is_text(v):
    return v.dtype.kind in 'OUS'


def coin_rows(D, c, sid, v, re_, floors=(), dollars=False):
    val = re_ == ''; R = [(D, c, sid, 'rows', len(v)), (D, c, sid, 'valued_minutes', int(val.sum()))]
    R += [(D, c, sid, 'empty_' + r.lower(), int(n)) for r, n in sorted(Counter(re_[~val]).items())]
    if _is_text(v):
        vv = v[val]; n = len(vv)
        return R + [(D, c, sid, 'state_' + str(s), round(k / n, 4)) for s, k in sorted(Counter(vv).items())] if n else R
    vv = v[val].astype(float); nz = np.abs(vv[vv != 0])
    R += [(D, c, sid, 'zero', int((vv == 0).sum())), (D, c, sid, 'negative', int((vv < 0).sum())), (D, c, sid, 'nonzero_minutes', int(len(nz))),
          (D, c, sid, 'nonzero_middle', round(float(np.median(nz)), 2) if len(nz) else 0.0), (D, c, sid, 'nonzero_top12_cut', q(nz, 88)),
          (D, c, sid, 'max', round(float(vv.max()), 2) if len(vv) else 0.0), (D, c, sid, 'q10', q(vv, 10)), (D, c, sid, 'q50', q(vv, 50)), (D, c, sid, 'q90', q(vv, 90))]
    R += [(D, c, sid, 'minutes_ge_%s' % f, int((vv >= f).sum())) for f in floors]
    if dollars:
        R.append((D, c, sid, 'day_usd', round(float(vv.sum()))))
    return R


def coin_setting(D, sid, V, RE, floors=(), dollars=False):
    """V, RE: {coin: values (1,440), {coin: reasons}}: the per-coin rows, SIZE and COINS"""
    R = []
    for c in V:
        R += coin_rows(D, c, sid, V[c], RE[c], floors, dollars)
    if any(_is_text(V[c]) for c in V):
        return R
    Vv = {c: np.abs(V[c][RE[c] == ''].astype(float)) for c in V}
    okc = sorted(((float(Vv[c].sum()), c) for c in Vv if int((Vv[c] > 0).sum()) >= MINN), reverse=True)
    R.append((D, 'SIZE', sid, 'coins_with_too_few_minutes', sum(1 for c in Vv if int((Vv[c] > 0).sum()) < MINN)))
    for tag, (s, c) in ((('large', okc[0]), ('mid', okc[len(okc) // 2]), ('small', okc[-1])) if okc else ()):
        nz = Vv[c][Vv[c] > 0]
        R += [(D, 'SIZE', sid, tag + '_coin', c), (D, 'SIZE', sid, tag + '_nonzero_minutes', int(len(nz))), (D, 'SIZE', sid, tag + '_normal', round(float(np.median(nz)), 2)),
              (D, 'SIZE', sid, tag + '_big', q(nz, 88))]
    p88 = sorted((q(Vv[c][Vv[c] > 0], 88), c) for c in Vv if int((Vv[c] > 0).sum()) >= MINN)
    R += [(D, 'COINS', sid, 'top12_cut_lowest', '%s %s' % (p88[0][1], round(p88[0][0], 2) if p88[0][0] < 10 else round(p88[0][0])) if p88 else None),
          (D, 'COINS', sid, 'top12_cut_highest', '%s %s' % (p88[-1][1], round(p88[-1][0], 2) if p88[-1][0] < 10 else round(p88[-1][0])) if p88 else None)]
    R += [(D, 'COINS', sid, 'coins_reaching_%s' % f, sum(1 for c in V if (V[c][RE[c] == ''].astype(float) >= f).any())) for f in floors]
    return R


def market_setting(D, sid, v, re_, floors=()):
    val = re_ == ''; R = [(D, 'MARKET', sid, 'minutes_valued', int(val.sum())), (D, 'MARKET', sid, 'minutes_empty', int((~val).sum()))]
    if _is_text(v):
        vv = v[val]; n = len(vv)
        return R + ([(D, 'MARKET', sid, 'state_' + str(s), round(k / n, 4)) for s, k in sorted(Counter(vv).items())] if n else [])
    vv = v[val].astype(float); nz = np.abs(vv[vv != 0])
    R += [(D, 'MARKET', sid, 'minutes_at_0', int((vv == 0).sum())), (D, 'MARKET', sid, 'negative', int((vv < 0).sum()))]
    R += [(D, 'MARKET', sid, 'nonzero_q%d' % p, q(nz, p)) for p in (25, 50, 75, 90, 99)] + [(D, 'MARKET', sid, 'max', round(float(vv.max()), 2) if len(vv) else 0.0)]
    R += [(D, 'MARKET', sid, 'q%d' % p, q(vv, p)) for p in (10, 50, 90)] + [(D, 'MARKET', sid, 'minutes_ge_%s' % f, int((vv >= f).sum())) for f in floors]
    return R


def write(tag, R, inputs, tool):
    """writes registers/LEVELS_<tag>_V<next>.tsv and .md (never over a file); inputs: the files the values came from (sha16 in the header)"""
    vs = sorted(int(x.split('_V')[-1][:-4]) for x in os.listdir(REG) if x.startswith('LEVELS_%s_V' % tag) and x.endswith('.tsv'))
    out = os.path.join(REG, 'LEVELS_%s_V%d.tsv' % (tag, (vs[-1] + 1) if vs else 1))
    with open(out, 'x') as fh:
        fh.write('# %s (%s) by %s@%s and levels_common_v1.py@%s from %s: day, scope, side = setting, measure, value\n' % (os.path.basename(out), time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()),
                 os.path.basename(tool), sha16(tool), sha16(__file__), ', '.join('%s@%s' % (os.path.basename(p), sha16(p)) for p in inputs)))
        w = csv.writer(fh, delimiter='\t', lineterminator='\n'); w.writerow(['day', 'scope', 'side', 'measure', 'value']); w.writerows(R)
    print('WROTE %s %s (%d rows)' % (out, sha16(out), len(R)))
    return out
