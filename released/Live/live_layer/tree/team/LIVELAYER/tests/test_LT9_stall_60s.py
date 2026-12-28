"""L-T9 A 60 S STALL ON ONE STREAM (V3 716edd7f s7 L-T9, s3.4, s3.5, s6.2). WHAT IT PROVES: a stream that stops for 60 s gives STALE
steps, then catches up; the late rows become LATE rows (the corrected value as a SECOND row), the value AS USED is never changed, and
the catch-up holds no more rows than the fixed bounds (no RAM spike).
PLANTED: coin X, 21 Oct 10:00Z to 11:00Z, trades about 8 a second; the trade stream delivers nothing from 10:30:00 to 10:31:00, then
everything at once. Liquidations flow all along.
PASS: PRICE bins STALE in the stall >= 19 (of 20); every as-used value read at 10:30:59 (before the catch-up) is unchanged at the end
(as used, never overwritten); every stalled bin is right: its as-used value already equals the batch value of all its rows, or its
last LATE row does; the most rows held at any
tick <= 1.2 x (rate x 720 s) (the 10 min keep + the stall + a margin) and liquidations are never STALE.
MUTANTS: overwrite_late (the late rows rewrite the as-used value), keep_all_rows (nothing is ever dropped)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lt_common_v2 as LC, planted_v2 as P, oracle_v2 as O, expect_v1 as X

T0 = P.D21 + 10 * 3600 * P.US; T1 = T0 + 3600 * P.US; S0 = T0 + 1800 * P.US; S1 = S0 + 60 * P.US; RATE = 8.0


def check(make, label):
    tr = P.trades('X', T0, T1, 61, rate=RATE); lq = P.liqs('X', T0, T1, 62)
    e = make(dict(coins=['X'], start_us=T0, w_us={'trade': 250_000, 'liq': 250_000}))
    held = []; snap = {}

    def tick(now):
        z = e.state_size(); held.append(z.get('price_buckets_rows', 0) + z.get('a1_buckets_rows', 0) + z.get('retained_rows', 0))
        if now == S1 - P.US:
            for r in e.values():
                if r['code'] == 'PRICE':
                    snap[r['k']] = r['v']
    P.deliver(e, {'trade': tr, 'liq': lq}, T0, T1, tick_us=P.US, stall=('trade', S0, S1), after_tick=tick)
    px = [r for r in e.values() if r['code'] == 'PRICE']
    stale = sum(1 for r in px if r['stale'] and S0 < r['as_of_us'] <= S1)
    changed = sum(1 for r in px if r['k'] in snap and not X.same_price(r['v'], snap[r['k']]))
    pb = X.price_bins(tr)
    stall_bins = [j for (c, j) in pb if S0 < j * O.BIN_US <= S1]
    late = {}
    for r in e.late():
        if r['code'] == 'PRICE' and r.get('v') is not None:
            late[r['k']] = r['v']                                                # the last correction of each bin
    used = {r['k']: r['v'] for r in px}
    right = sum(1 for j in stall_bins if X.same_price(used.get(j), pb[('X', j)]) or (j in late and X.same_price(late[j], pb[('X', j)])))
    corrected = sum(1 for j in stall_bins if j in late)
    bound = 1.2 * RATE * 720
    liq_stale = sum(1 for r in e.values() if r['code'].startswith('A1') and r['stale'])
    ok = stale >= 19 and changed == 0 and right == len(stall_bins) and len(stall_bins) >= 19 and max(held) <= bound and liq_stale == 0
    ok = ok and corrected >= 18
    return ok, 'stale bins %d; as-used changed %d; stalled bins right %d of %d (%d by a LATE row); rows held max %d (bound %d); liq stale %d' % (
        stale, changed, right, len(stall_bins), corrected, max(held), bound, liq_stale)


if __name__ == '__main__':
    ok = LC.run('L-T9', check, ['overwrite_late', 'keep_all_rows'])
    sys.exit(0 if ok else 1)
