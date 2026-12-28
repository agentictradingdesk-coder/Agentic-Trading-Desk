"""L-T13 C0 LIVE = THE LAB'S C0 (V3 716edd7f s7 L-T13, s2 'C0 CUSUM', s3.7; card C0 77a1bcd5 = c22 7e2a11d3 by sha). WHAT IT PROVES:
C0 run live step by step gives exactly the fires of BED's c22 driver.run on the same closes, also with a 60 s gap in the trades inside
the day (the state is not reset by a gap; the sweep grid stays on the midnight grid).
PLANTED: coin X, 21 Oct 00:00Z to 08:00Z, trades about 2 a second, eight price runs of 0.9 to 1.5 pct; a 60 s hole with NO trades at
03:10 (inside a run) in the rows themselves (the same hole the build sees). Delivered live (visible 20-150 ms after, w = 250 ms), C0
fed in the c22 convention (a close at its last trade time tl: c0_mode 'tl').
PASS: live fires = driver.run fires on (t, side), both with and without the hole, at least 6 fires. MUTANTS: c0_grid_start (the
sweep grid starts at the engine start, not the midnight), c0_reset_on_gap (a new trigger after 30 s without a close).
BESIDE (no PASS line, for LAB1's ruling, TEST_PLAN_LIVE_V1 open item 2): c0_mode 'visible' (a close known at te + w, as a live feed
really knows it): fires matched / moved / missing against driver.run. Needs c22 (LIVELAYER_C22); without it: L-T13 SKIP.
REAL: the 4 Nov 2025 DEV day through the engine against tests/ref/REF_FIRES_C0_20251104_CUHALF_SPANS.tsv (278 fires, = CU-HALF)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import lt_common_v2 as LC, planted_v2 as P, oracle_v2 as O, expect_v1 as X

H = 3600 * P.US; T0 = P.D21 + P.US; T1 = P.D21 + 8 * H; GAP = P.D21 + 3 * H + 600 * P.US


def case(hole):
    runs = tuple((P.D21 + int((0.9 + 0.85 * i) * H), 120 + 20 * i, (0.009 + 0.001 * i) * (1 if i % 2 else -1)) for i in range(8))
    runs += ((GAP - 60 * P.US, 200, 0.013),)
    tr = P.trades('X', T0, T1, 91, rate=2.0, runs=runs)
    if hole:
        tr = [r for r in tr if not (GAP <= r['t_ex_us'] < GAP + 60 * P.US)]
    return tr


def batch(tr):
    sys.path.insert(0, LC.C22); from cusum import driver as DRV, signed as SG
    pb = X.price_bins(tr)
    cl = [pb[k] for k in sorted(pb)]                                         # closes of bins_3s_v2 (V2), in bin order
    return {(round(t, 6), 1 if s == 'LONG' else -1) for t, s, *_ in DRV.run([c[0] / 1e6 for c in cl], [c[1] for c in cl], SG.VARIANT,
                                                                            dict(SG.ALARM), t0=P.D21 / 1e6, t1=T1 / 1e6)}


def live(make, tr, mode):
    e = make(dict(coins=['X'], start_us=T0, w_us={'trade': 250_000, 'liq': 250_000}, c22=LC.C22, c0_mode=mode))
    P.deliver(e, {'trade': tr}, T0, T1, tick_us=P.US)
    return {(round(f['as_of_us'] / 1e6, 6), f['side']) for f in e.fires() if f['alarm'] == 'C0'}


def check(make, label):
    res = []
    for hole in (False, True):
        tr = case(hole); b = batch(tr); g = live(make, tr, 'tl')
        res.append((hole, len(b), len(b & g), len(g - b)))
    ok = all(r[1] >= 6 and r[2] == r[1] and r[3] == 0 for r in res)
    return ok, '; '.join('%s: c22 %d, live equal %d, extra %d' % ('with the 60 s hole' if r[0] else 'no hole', r[1], r[2], r[3]) for r in res)


def beside():
    tr = case(False); b = batch(tr); make, _ = LC.IF.load_engine(None); g = live(make, tr, 'visible')
    moved = 0; matched = len(b & g); sh = []
    for t, s in sorted(b - g):
        d = [t2 - t for t2, s2 in g - b if s == s2 and abs(t - t2) <= 30]
        if d:
            moved += 1; sh.append(min(d, key=abs))
    print("  L-T13 BESIDE c0_mode 'visible' (no PASS line): c22 fires %d, same time %d, moved within 30 s %d (shift min %.1f, median %.1f, max %.1f s), missing %d, extra %d" % (
        len(b), matched, moved, min(sh or [0]), float(np.median(sh or [0])), max(sh or [0]), len(b - g) - moved, len(g - b) - moved))


if __name__ == '__main__':
    if not LC.c22_ok():
        print('L-T13 SKIP no c22 at %s (set LIVELAYER_C22)' % LC.C22); sys.exit(2)
    beside()
    ok = LC.run('L-T13', check, ['c0_grid_start', 'c0_reset_on_gap'])
    sys.exit(0 if ok else 1)
