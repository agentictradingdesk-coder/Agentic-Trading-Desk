"""L-T18 THE A1 ROSTER (LAB1 RULING 13:46:26Z; LAB1 yes 14:08:49Z; V3 716edd7f s2 A1, rule 16). WHAT IT PROVES: the A1 values and the
A01/A02 alarms run only for the coins of the A1 producer's roster(D) (ROSTER_<monday of D>.csv, the file the build reads), and rule 16
(market silence) looks only at those coins' liquidations; a coin the engine is fed but the roster does not hold still gets PRICE and C0.
PLANTED: 21 Oct 00:00Z to 08:00Z, the engine fed coins X and Y, the roster file holds X only.
  X: thin liquidations and live trades all day, but NO liquidation from 03:00 to 03:25 (1,500 s): with roster {X} the market is silent
     after 960 s, so X's A1 steps from 03:16 are stale (rule 16); counting Y's liquidations would keep them fresh.
  Y: liquidations all day (so the market is NOT silent if Y counted) and a SELL burst at 06:30 that fires A01 when Y is on a roster
     (proven by SCOUT's code on the A1 producer's arrays of Y: 'would fire'); trades about 2 a second with eight price runs (C0 fires).
REFERENCES (the producers' own code, by sha): X's A1 = prod_A1_v3 day() on X's files with roster {X} (expect_v1); Y's PRICE = bins_3s_v2;
Y's C0 = c22 driver.run on Y's closes; Y would-fire = SCOUT a01_onset_v2.find on prod_A1_v3's arrays of Y with Y on its roster.
PASS: X's A1 equal to the producer on value, reason and stale (stale steps in the silent window >= 50), Y: 0 A1 rows (values and LATE),
0 A01/A02 fires, 0 A01/A02 metric rows, PRICE bins equal (>= 9,000), C0 fires equal to c22 (>= 6), would-fire >= 1.
MUTANT: roster_ignored (every fed coin gets A1 and counts for rule 16)."""
import os, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lt_common_v3 as LC, planted_v2 as P, oracle_v3 as O, expect_v1 as X

H = 3600 * P.US; T0 = P.D21 + P.US; T1 = P.D21 + 8 * H
Q0 = P.D21 + 3 * H; Q1 = Q0 + 1500 * P.US; YB = P.D21 + int(6.5 * H)
_CASE = {}


def case():
    if not _CASE:
        xl = [r for r in P.liqs('X', T0, T1, 181) if not (Q0 <= r['t_ex_us'] < Q1)]
        yl = P.liqs('Y', T0, T1, 182, bursts=((YB, 'SELL', P.burst(60000, quiet_steps=10)),))
        runs = tuple((P.D21 + int((0.9 + 0.85 * i) * H), 120 + 20 * i, (0.009 + 0.001 * i) * (1 if i % 2 else -1)) for i in range(8))
        _CASE.update(xl=xl, yl=yl, xt=P.alive_trades('X', T0, T1, 183), yt=P.trades('Y', T0, T1, 184, rate=2.0, runs=runs))
    return _CASE


def references(d):
    a1x = X.expect(d['xl'] + d['yl'], d['xt'] + d['yt'], ['X'], ['20261021'])          # roster {X}: only X's files, X's rule 16
    pxy = X.price_bins(d['yt'])
    sys.path.insert(0, LC.C22); from cusum import driver as DRV, signed as SG
    cl = [pxy[k] for k in sorted(pxy)]
    c0y = {(round(t, 6), 1 if s == 'LONG' else -1) for t, s, *_ in DRV.run([c[0] / 1e6 for c in cl], [c[1] for c in cl], SG.VARIANT,
                                                                          dict(SG.ALARM), t0=P.D21 / 1e6, t1=T1 / 1e6)}
    arr, _ = X.a1_arrays(d['yl'], d['yt'], ['Y'], T0, T1)
    k0, xl_, xs_ = arr['Y']
    would = [f for f in X.ref_fires(k0, xl_, xs_) if f[0] == 'A01']
    return a1x, pxy, c0y, would


def check(make, label):
    d = case(); a1x, pxy, c0y, would = references(d)
    with tempfile.TemporaryDirectory() as rd:
        with open(os.path.join(rd, 'ROSTER_%s.csv' % O.monday(P.D21)), 'w') as f:
            f.write('coin,binance_symbol\nX,XUSDT\n')
        e = make(dict(coins=['X', 'Y'], start_us=T0, w_us={'trade': 250_000, 'liq': 250_000}, c22=LC.C22, a1_roster=rd))
        P.deliver(e, {'trade': d['xt'] + d['yt'], 'liq': d['xl'] + d['yl']}, T0, T1, tick_us=P.US)
        vals = e.values(); fires = e.fires(); late = e.late(); mets = e.metrics()
    nx = eqx = stw = want_stw = 0; npx = eqpx = 0
    for v in vals:
        if not (T0 + 65 * P.US < v['as_of_us'] <= T1):
            continue
        if v['coin'] == 'X' and v['code'] in ('A1.S01', 'A1.S02'):
            want = a1x[(v['code'], 'X', v['k'])]; nx += 1
            eqx += X.same(v['v'], want[0]) and v.get('reason') == want[1] and bool(v.get('vstale')) == want[2]
            if Q0 + 960 * P.US < v['as_of_us'] < Q1:
                stw += bool(v.get('vstale')); want_stw += want[2]
        elif v['coin'] == 'Y' and v['code'] == 'PRICE':
            npx += 1; eqpx += X.same_price(v['v'], pxy.get(('Y', v['k'])))
    y_a1 = sum(1 for v in vals + late if v['coin'] == 'Y' and str(v['code']).startswith('A1'))
    y_alarm = sum(1 for f in fires if f['coin'] == 'Y' and f['alarm'] in ('A01', 'A02'))
    y_met = sum(1 for m in mets if m.get('coin') == 'Y' and str(m.get('code', '')).startswith(('A01', 'A02')))
    c0 = {(round(f['as_of_us'] / 1e6, 6), f['side']) for f in fires if f['alarm'] == 'C0' and f['coin'] == 'Y'}
    ok = (nx >= 10000 and eqx == nx and want_stw >= 50 and stw == want_stw and y_a1 == 0 and y_alarm == 0 and y_met == 0
          and npx >= 9000 and eqpx == npx and len(c0y) >= 6 and c0 == c0y and len(would) >= 1)
    return ok, ('X A1 equal %d of %d (stale in the silent window %d, producer %d); Y outside the roster: A1 rows %d, A01/A02 fires %d, '
                'A01/A02 metric rows %d (would fire on a roster %d), PRICE equal %d of %d, C0 c22 %d live equal %d extra %d') % (
        eqx, nx, stw, want_stw, y_a1, y_alarm, y_met, len(would), eqpx, npx, len(c0y), len(c0 & c0y), len(c0 - c0y))


if __name__ == '__main__':
    if not LC.c22_ok():
        print('L-T18 SKIP no c22 at %s (set LIVELAYER_C22)' % LC.C22); sys.exit(2)
    ok = LC.run('L-T18', check, ['roster_ignored'])
    sys.exit(0 if ok else 1)
