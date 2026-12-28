"""L-T3 ONE STALE STREAM (V3 716edd7f s7 L-T3, s3.1, s3.5; [S 6], [Q SHOULD 3]). WHAT IT PROVES: when one stream falls behind, its steps
are flagged STALE (a flag column, never NaN, never the last value), the other stream's steps are still computed on time, and no alarm
fires on a stale input.
PLANTED: coin X, 21 Oct 00:00Z to 07:20Z. The liquidation stream reports itself BEHIND from 06:30 to 06:40 (rows keep arriving, the
follower's watermark stops: the hardest case, the values look complete) with a SELL burst at 06:33 that would fire A01 on a fresh feed;
a control BUY burst at 07:00 on a fresh feed must fire. Trades flow all along.
PASS: A1 steps flagged STALE in the window >= 115 (of 120) and 0 outside it; PRICE never late (known_at - (te + w) <= the 1 s tick) and
never STALE; 0 fires with as_of in the stale window; the 07:00 burst fires A01.
MUTANTS: fire_on_stale (the alarm reads a stale step as clean), block_on_stale (PRICE waits for the stale stream)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lt_common_v2 as LC, planted_v2 as P, expect_v1 as X

H = 3600 * P.US; T0 = P.D21 + P.US; T1 = P.D21 + 7 * H + 1200 * P.US
S0 = P.D21 + 6 * H + 1800 * P.US; S1 = S0 + 600 * P.US


def check(make, label):
    data = P.a01_background('X', T0, T1, 51, bursts=((S0 + 180 * P.US, 'SELL', P.burst(60000, quiet_steps=12)),
                                                    (P.D21 + 7 * H, 'BUY', P.burst(60000, quiet_steps=12))), trades_rate=2.0)
    e = make(dict(coins=['X'], start_us=T0, w_us={'trade': 250_000, 'liq': 250_000}))
    P.deliver(e, data, T0, T1, tick_us=P.US, stall=('liq', S0, S1, 'wm'))
    v = e.values()
    a1 = [r for r in v if r['code'].startswith('A1')]
    st_in = len({r['k'] for r in a1 if r['stale'] and S0 <= r['as_of_us'] <= S1})
    st_out = len({r['k'] for r in a1 if r['stale'] and not (S0 - 5 * P.US <= r['as_of_us'] <= S1 + 5 * P.US)})
    px = [r for r in v if r['code'] == 'PRICE']
    late = max((r['known_at_us'] - (r['as_of_us'] + 250_000)) for r in px) / 1e6
    px_stale = sum(r['stale'] for r in px)
    f = e.fires()
    in_win = [x for x in f if S0 <= x['as_of_us'] <= S1 + 60 * P.US]
    ctrl = [x for x in f if x['alarm'] == 'A01' and P.D21 + 7 * H <= x['as_of_us'] <= P.D21 + 7 * H + 120 * P.US]
    ok = st_in >= 115 and st_out == 0 and late <= 1.0 and px_stale == 0 and not in_win and ctrl
    return ok, 'A1 stale steps in window %d (outside %d); PRICE max late %.2f s, stale %d; fires in the stale window %d; control burst fired %d' % (
        st_in, st_out, late, px_stale, len(in_win), len(ctrl))


if __name__ == '__main__':
    ok = LC.run('L-T3', check, ['fire_on_stale', 'block_on_stale'])
    sys.exit(0 if ok else 1)
