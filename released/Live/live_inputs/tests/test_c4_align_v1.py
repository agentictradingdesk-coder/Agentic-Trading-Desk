"""test_c4_align_v1.py (Scribe, live layer owner, 8 Dec 2026; V0_14_15): ll_c4_live_v3.C4Coin.cut and .pad keep C4 equal to a coin that never
left its clock. Planted quotes every 5 s for 26 h with a quote hole (TOP_HOLE). A: sampled minute by minute. B: 53 extra minutes sampled (the
7 Dec fault: samples 3,180 s ahead of their clock), then cut back. P: 40 minutes padded with unknown samples against Q sampled with empty
packs. Every array, list and setting of prod_C4_v1 compared at every minute after. Teeth: B without the cut differs. Planted data only.
  python3 -B test_c4_align_v1.py <live_inputs code> <layer0 code>"""
import os, sys
code, l0 = sys.argv[1:3]
os.environ.setdefault('VOLAT_CODE', l0); sys.path[:0] = [code, l0]
import numpy as np
import prod_C4_v1 as C4, ll_c4_live_v3 as C4L
US = 1_000_000; MIN = 60 * US; H = 3600 * US
d0 = 1794009600 * US
S0 = d0 - 2 * H
rng = np.random.default_rng(11); n_q = 26 * 720
qt = S0 + np.arange(n_q) * 5 * US + rng.integers(0, 4 * US, n_q); mid = 100000 + np.cumsum(rng.integers(-30, 31, n_q))
arr = qt + rng.integers(1000, 400000, n_q)
hole = (qt >= S0 + 3 * H) & (qt < S0 + 3 * H + 180 * US)
qt, mid, arr = qt[~hole], mid[~hole], arr[~hole]


def pack(lo, hi):
    i = np.flatnonzero((qt >= lo) & (qt < hi))
    return {0: {'t': qt[i], 'arr': arr[i], 'bid_px': mid[i] - 5, 'ask_px': mid[i] + 5, 'bad': np.zeros(len(i), bool), 'meta': dict(pp=2, status='OK')}}


def same(a, b, upto):
    for k in ('fday', 't', 'arr', 'num', 'known'):
        if not np.array_equal(getattr(a, k)[:upto + 1], getattr(b, k)[:upto + 1]) or getattr(b, k)[upto + 1:].any() and k != 'fday':
            return 'array ' + k
    if not np.array_equal(a.unk[:upto + 2], b.unk[:upto + 2]):
        return 'unk'
    for k in ('bsum', 's60', 'bmax', 'p60'):
        if list(getattr(a, k)) != list(getattr(b, k)):
            return 'list ' + k
    return None


sids = sorted(C4.SP); fails = []; n = 0
A = C4L.C4Coin(C4, S0, d0, 30 * 3600); B = C4L.C4Coin(C4, S0, d0, 30 * 3600); N = C4L.C4Coin(C4, S0, d0, 30 * 3600)
t = S0 + MIN
while t <= S0 + 25 * H:
    p = pack(t - 2 * MIN, t + 1)
    A.minute(p); B.minute(p); N.minute(p)
    if t == S0 + 4 * H:                                    # the fault: the minutes after t sampled again from the same books, 53 of them
        for k in range(53):
            B.minute(p); N.minute(p)
        if B.ahead_s(t) != 3180:
            fails.append('ahead_s %d' % B.ahead_s(t))
        k_ = B.cut(B.E - B.ahead_s(t))
        if k_ != 53 or B.ahead_s(t) != 0:
            fails.append('cut %d, then ahead %d' % (k_, B.ahead_s(t)))
        w = same(A, B, A.E)
        if w:
            fails.append('after the cut: ' + w)
    if t >= S0 + 4 * H:
        for s in sids:
            n += 1
            if A.value(s) != B.value(s):
                fails.append('value %s at minute %d' % (s, (t - S0) // MIN)); break
    t += MIN
teeth = sum(A.value(s) != N.value(s) for s in sids)        # without the cut: the values differ (all TOP_HOLE or shifted)
P = C4L.C4Coin(C4, S0, d0, 4 * 3600); Q = C4L.C4Coin(C4, S0, d0, 4 * 3600)
t = S0 + MIN
for k in range(30):
    p = pack(t - 2 * MIN, t + 1); P.minute(p); Q.minute(p); t += MIN
k_ = P.pad(P.E + 40 * 60)
for k in range(40):
    Q.minute({})
w = same(Q, P, Q.E)
if k_ != 40 or w or P.ahead_s(S0 + 70 * MIN) != 0:
    fails.append('pad %d %s ahead %d' % (k_, w, P.ahead_s(S0 + 70 * MIN)))
ok = not fails and teeth > 0 and n > 0
print('%s test_c4_align_v1: %d values compared after a cut of 53 minutes, pad of 40 minutes, teeth %d settings differ without the cut%s'
      % ('PASS' if ok else 'FAIL', n, teeth, '; ' + '; '.join(fails[:5]) if fails else ''))
sys.exit(0 if ok else 1)
