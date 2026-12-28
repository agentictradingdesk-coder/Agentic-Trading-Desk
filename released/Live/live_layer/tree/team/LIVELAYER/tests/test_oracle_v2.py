"""TEST2 test_oracle_v2 (= v1 on oracle_v2 + O1b: A01's S bit for bit = SCOUT's sums60 on the whole array; O4 now = the A1 PRODUCER's
day() on the same rows (values at float, empty = NaN, reasons) and its arrays through SCOUT's code; O5 PRICE = bins_3s_v2). v1 text:
TEST2 test_oracle_v1: the oracle is the cards (a check of MEANING before any L-T test leans on it).
O1 A01: oracle Alarms streamed step by step = SCOUT's a01_onset_v2.find (ffe90db2, the landed card code) on the same arrays.
O2 A02: both settings = a02_climax_v3.find_episode (ded5b361) at (G2, 0.10, q 6) and (G3, 0.10, q 3) on each A01 episode.
O3 C0: the oracle's streaming C0 = c22 driver.run (batch) fire for fire on planted closes, in 'tl' mode.
O4 the Engine path: planted liquidation rows -> A1 values -> the same fires as O1/O2 on the arrays the rows make.
Usage: python3 test_oracle_v1.py <SCOUT alarms dir> [<c22 root>]"""
import math, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
AL = sys.argv[1]; C22 = sys.argv[2] if len(sys.argv) > 2 else os.environ.get('LIVELAYER_C22', '')
sys.path.insert(0, AL)
import a01_onset_v2 as A01, a02_climax_v3 as A02
import oracle_v2 as O, planted_v2 as P, expect_v1 as X

SET = {'main_G2_Q30': (2.0, 0.10, 6), 'card_G3_Q15': (3.0, 0.10, 3)}


def arrays(seed, n=2 * 17280):
    rng = np.random.default_rng(seed)
    xl = rng.exponential(120.0, n) * (rng.random(n) < 0.3); xs = rng.exponential(120.0, n) * (rng.random(n) < 0.3)
    for k0 in rng.integers(4400, n - 800, 70):
        x = xl if rng.random() < 0.5 else xs; a = rng.uniform(1500, 30000)
        prof = np.array([0.1, 0.3, 0.6, 1.0, 2.0, 3.5, 4.0, 2.5, 1.0, 0.3])
        x[k0:k0 + 10] += a * prof * rng.uniform(0.5, 2.0)
        if rng.random() < 0.4:
            x[k0 + 14:k0 + 16] += a * rng.uniform(0.2, 1.5)
    xl[rng.integers(0, n, 150)] = np.nan; xs[rng.integers(0, n, 150)] = np.nan
    return xl, xs


def scout(xl, xs):
    cl, cs = np.isfinite(xl), np.isfinite(xs)
    ons = A01.find(xl, cl, xs, cs, A01.LOOK)
    a01 = sorted((k, side) for k, side, *_ in ons)
    a02 = {t: [] for t in SET}
    for forced, x, cc in ((1, xl, cl), (-1, xs, cs)):
        F15 = A02.f15(x, cc); F60 = A01.sums60(x, cc); ks = sorted(o[0] for o in ons if o[1] == forced)
        for j, k0 in enumerate(ks):
            k_end = min(k0 + A02.CAP, ks[j + 1] if j + 1 < len(ks) else len(x), len(x))
            for t, (g, d, q) in SET.items():
                r = A02.find_episode(F15, F60, k0, k_end, g=g, d=d, q=q)
                if r:
                    a02[t].append((r[0], forced))
    return a01, {t: sorted(v) for t, v in a02.items()}


def oracle(xl, xs, metrics=None):
    al = O.Alarms(); a01 = []; a02 = {t: [] for t in SET}
    if metrics is not None:
        metrics.append(al)
    for k in range(len(xl)):
        for a, tag, forced, kk, k0, _, _ in al.step(k, xl[k], xs[k]):
            (a01.append((kk, forced)) if a == 'A01' else a02[tag].append((kk, forced)))
    return sorted(a01), {t: sorted(v) for t, v in a02.items()}


def main():
    res = []
    for seed in (1, 2, 3):
        xl, xs = arrays(seed)
        s1, s2 = scout(xl, xs); hold = []; o1, o2 = oracle(xl, xs, hold)
        res.append(('O1 seed %d' % seed, s1 == o1 and len(s1) >= 5, 'A01 scout %d oracle %d' % (len(s1), len(o1))))
        if seed == 1:
            Sl = A01.sums60(xl, np.isfinite(xl)); m = {(k, sd): v for k, sd, v, b in hold[0].metrics}
            n = eq = 0
            for k in range(len(xl)):
                a, b = Sl[k], m[(k, 1)]; n += 1; eq += (np.isnan(a) and np.isnan(b)) or (a == b and np.float64(a).tobytes() == np.float64(b).tobytes())
            res.append(('O1b S bits = SCOUT sums60', eq == n, '%d of %d' % (eq, n)))
        for t in SET:
            res.append(('O2 seed %d %s' % (seed, t), s2[t] == o2[t] and len(s2[t]) >= 1, 'A02 scout %d oracle %d' % (len(s2[t]), len(o2[t]))))
    if C22 and os.path.isdir(os.path.join(C22, 'cusum')):
        sys.path.insert(0, C22)
        from cusum import driver as DRV, signed as SG, trigger as T
        rng = np.random.default_rng(7); n = 2 * 28800
        tl = P.D20 / 1e6 + 3.0 * np.arange(n) + rng.uniform(0.01, 2.99, n); r = rng.normal(0, 5e-5, n)
        for i0 in rng.integers(2000, n - 200, 30):
            r[i0:i0 + 60] += rng.choice([-1, 1]) * 0.012 / 60
        px = 100 * np.exp(np.cumsum(r)); keep = rng.random(n) < 0.8
        ts = [round(float(x), 3) for x in tl[keep]]; pp = [float(x) for x in px[keep]]
        bat = DRV.run(ts, pp, SG.VARIANT, dict(SG.ALARM), t0=P.D20 / 1e6, t1=P.D20 / 1e6 + 2 * 86400)
        s = O.C0Stream(T, SG.VARIANT, dict(SG.ALARM), P.D20 / 1e6); got = []
        for i, (t, p) in enumerate(zip(ts, pp)):
            s.add(t, p)
            if i % 37 == 0:
                got += s.sweep_until(math.floor(t / 3) * 3.0, False)
        got += s.sweep_until(P.D20 / 1e6 + 2 * 86400, False)
        res.append(('O3 C0 stream = batch', [(a[0], a[1]) for a in bat] == [(g[0], g[1]) for g in got] and len(bat) >= 5,
                    'batch %d stream %d' % (len(bat), len(got))))
    # O4: rows -> engine -> A1 values = the A1 PRODUCER's day() on the same rows; fires = SCOUT's code on the producer's arrays
    t0 = P.D21; t1 = t0 + 8 * 3600 * P.US
    bursts = [(t0 + h * 3600 * P.US + 600 * P.US, 'SELL' if h % 2 else 'BUY', P.burst(60000 + 9000 * h, quiet_steps=8, tail=[0, 0, 500]))
              for h in range(6, 8)]
    data = P.a01_background('X', t0, t1, 5, bursts=bursts, trades_rate=0.5)
    e = O.Engine(dict(coins=['X'], start_us=t0 - 1, w_us={'trade': 250_000, 'liq': 250_000}))
    P.deliver(e, data, t0, t1, tick_us=P.US)
    ex = X.expect(data['liq'], data['trade'], ['X'], ['20261021'])
    v = [r for r in e.values() if r['code'].startswith('A1') and r['as_of_us'] <= t1]
    eqv = sum(1 for r in v if X.same(r['v'], ex[(r['code'], 'X', r['k'])][0]) and r['reason'] == ex[(r['code'], 'X', r['k'])][1])
    vst = sum(1 for r in v if r['vstale'] == ex[(r['code'], 'X', r['k'])][2])
    res.append(('O4 A1 values = the A1 producer', eqv == len(v) and vst == len(v) and len(v) > 5000, 'values %d of %d, card stale %d' % (eqv, len(v), vst)))
    kk = sorted({r['k'] for r in v}); k0 = kk[0]
    xl = np.array([ex[('A1.S01', 'X', k)][0] for k in kk]); xs = np.array([ex[('A1.S02', 'X', k)][0] for k in kk])
    s1, s2 = scout(xl, xs); f = e.fires()
    o1 = sorted((x['k'] - k0, x['forced']) for x in f if x['alarm'] == 'A01')
    o2 = {t: sorted((x['k'] - k0, x['forced']) for x in f if x['alarm'] == 'A02' and x['setting'] == t) for t in SET}
    res.append(('O4 engine rows -> A01', o1 == s1 and len(s1) >= 2, 'scout %d engine %d' % (len(s1), len(o1))))
    for t in SET:
        res.append(('O4 engine rows -> A02 %s' % t, o2[t] == s2[t], 'scout %d engine %d' % (len(s2[t]), len(o2[t]))))
    pe = X.price_bins(data['trade']); pv = [r for r in e.values() if r['code'] == 'PRICE' and r['as_of_us'] <= t1]
    peq = sum(1 for r in pv if X.same_price(r['v'], pe.get(('X', r['k']))))
    res.append(('O5 PRICE = bins_3s_v2', peq == len(pv) and len(pv) > 9000, '%d of %d bins' % (peq, len(pv))))
    bad = [r for r in res if not r[1]]
    for r in res:
        print('  %s %s %s' % (r[0], 'PASS' if r[1] else 'FAIL', r[2]))
    print('ORACLE %s %d of %d checks equal to the cards\' code' % ('PASS' if not bad else 'FAIL', len(res) - len(bad), len(res)))
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()
