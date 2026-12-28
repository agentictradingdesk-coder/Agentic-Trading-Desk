"""test_c4_rebase_v1.py (LIVE4, 6 Nov 2026; T4 step 7): ll_c4_live_v2.C4Coin.rebase keeps every C4 value equal. Planted quotes every 5 s
for 28 h with two quote holes (TOP_HOLE, before and after a roll); a coin rebased at every planted day roll (26 h kept, as ll_inputs_run_v3 does) against a twin with room for 80 h that is never
rebased; every setting of prod_C4_v1 compared at every minute from hour 24 on (the 24 h windows full). Planted data only.
  python3 -B test_c4_rebase_v1.py <live_inputs code> <layer0 code>"""
import os, sys
code, l0 = sys.argv[1:3]
os.environ.setdefault('VOLAT_CODE', l0); sys.path[:0] = [code, l0]
import numpy as np
import prod_C4_v1 as C4, ll_c4_live_v2 as C4L
US = 1_000_000; MIN = 60 * US; H = 3600 * US
d0 = 1794009600 * US                                     # 2026-11-07 00:00Z
S0 = d0 - 4 * H
rng = np.random.default_rng(7); n_q = 28 * 720
qt = S0 + np.arange(n_q) * 5 * US + rng.integers(0, 4 * US, n_q); mid = 100000 + np.cumsum(rng.integers(-30, 31, n_q))
arr = qt + rng.integers(1000, 400000, n_q)
hole = ((qt >= S0 + 25 * 3600 * US) & (qt < S0 + 25 * 3600 * US + 180 * US)) | ((qt >= S0 + 27 * 3600 * US + 600 * US) & (qt < S0 + 27 * 3600 * US + 720 * US))
qt, mid, arr = qt[~hole], mid[~hole], arr[~hole]                 # two quote holes (> 30 s: TOP_HOLE), one before and one after a roll


def pack(lo, hi):
    i = np.flatnonzero((qt >= lo) & (qt < hi))
    return {'t': qt[i], 'arr': arr[i], 'bid_px': mid[i] - 5, 'ask_px': mid[i] + 5, 'bad': np.zeros(len(i), bool), 'meta': dict(pp=2, status='OK')}


A = C4L.C4Coin(C4, S0, d0, 80 * 3600); B = C4L.C4Coin(C4, S0, d0 - 86400 * US, 52 * 3600)
sids = sorted(C4.SP); nhole = 0; real = 0; bad = 0; n = 0; rebased = []; t = S0 + MIN; rolls = {S0 + k * H for k in (26, 26, 27)} | {S0 + 26 * H + 30 * MIN}
while t <= S0 + 28 * H:
    p = {0: pack(t - 2 * MIN, t + 1)}
    A.minute(p); B.minute(p)
    if t in rolls:
        rebased.append(B.rebase(26 * 3600, d0 + (len(rebased) + 1) * 86400 * US))
    if t >= S0 + 24 * H + MIN:
        for s in sids:
            a, b = A.value(s), B.value(s); n += 1; real += a[0] is not None; nhole += a[1] == 'TOP_HOLE'
            if a != b:
                bad += 1
                if bad <= 3: print('DIFF', s, (t - S0) // MIN, a, b)
    t += MIN
ok = bad == 0 and sum(rebased) > 0 and real > n // 4 and nhole > 0
print('%s test_c4_rebase_v1: %d values compared (%d with a value, %d TOP_HOLE), %d differ, blocks dropped at the rolls %s' % ('PASS' if ok else 'FAIL', n, real, nhole, bad, rebased))
sys.exit(0 if ok else 1)
