"""L-T0 THE STEP PROOF (ARCH_LIVE_LAYER_V3 716edd7f s7 L-T0, s3.2, s3.4; [L 3]). V2 (LAB1 12:25:02Z Q1, 12:29:40Z): the batch value is the
PRODUCERS' own: PRICE = bins_3s_v2 c835e40a, A1 = the A1 producer prod_A1_v3 98349a4f day() on the same rows written as Tardis files
(expect_v1); numbers compared at lab_days' types (A1 float, empty = NaN with its reason), never by repr. WHAT IT PROVES: the producers can step with no
look-ahead: one coin, one hour, PRICE (3 s bins) and A1.S01/S02 (5 s) computed live from GROWING PREFIXES of the rows (each step at
t_k + w, from the rows visible then) equal the batch value of the whole hour at every step.
PLANTED: coin X, 21 Oct 10:00-11:00Z, trades about 4 a second with two price runs, liquidations every 40 s plus two bursts, each row
visible 20-150 ms after its key time (watermark now - 200 ms, w = 250 ms, so no row is late).
PASS: every step equal (PRICE: tl, px, n; A1: float bytes) and none flagged STALE. MUTANTS: lookahead_price (a bin reads 1 s of the next
bin), lookahead_a1 (a step reads 1 s past its end), no_wait (w = 0: the step is computed at t_k, rows of its last 0.15 s missed).
REAL (runner job, after LIVE4's code exists): the same on 21 Oct, one coin-hour from the record, against lab_days by bytes, with the
producer's own code (make_price_past_v1 7271bdff, the A1 producer) on each prefix: NOT_READY until LIVE4 names the entry points."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lt_common_v2 as LC, planted_v2 as P, oracle_v2 as O, expect_v1 as X

T0 = P.D21 + 10 * 3600 * P.US; T1 = T0 + 3600 * P.US


def case():
    tr = P.trades('X', T0, T1, 11, runs=((T0 + 900 * P.US, 120, 0.01), (T0 + 2400 * P.US, 90, -0.008)))
    lq = P.liqs('X', T0, T1, 12, bursts=((T0 + 1200 * P.US, 'SELL', P.burst(30000)), (T0 + 3000 * P.US, 'BUY', P.burst(20000))))
    return tr, lq


def check(make, label):
    tr, lq = case()
    e = make(dict(coins=['X'], start_us=T0, w_us={'trade': 250_000, 'liq': 250_000}))
    P.deliver(e, {'trade': tr, 'liq': lq}, T0, T1 + 2 * P.US, tick_us=50_000)
    px = X.price_bins(tr); a1 = X.expect(lq, tr, ['X'], ['20261021'])
    eq = n = stale = 0; filled = 0
    for v in e.values():
        if v['as_of_us'] > T1 or v['as_of_us'] <= T0 + 65 * P.US:
            continue
        n += 1; stale += v['stale']
        if v['code'] == 'PRICE':
            ok = X.same_price(v['v'], px.get(('X', v['k'])))
        else:
            want = a1[(v['code'], 'X', v['k'])]
            ok = X.same(v['v'], want[0]) and v.get('reason') == want[1]; filled += (want[0] == want[0] and want[0] > 0)
        eq += ok
    return (eq == n and n > 2000 and stale == 0 and filled >= 20), 'steps equal %d of %d (A1 steps with dollars %d), stale %d' % (eq, n, filled, stale)


if __name__ == '__main__':
    ok = LC.run('L-T0', check, ['lookahead_price', 'lookahead_a1', 'no_wait'])
    sys.exit(0 if ok else 1)
