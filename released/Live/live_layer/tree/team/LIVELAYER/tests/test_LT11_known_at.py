"""L-T11 KNOWN AT (V3 716edd7f s7 L-T11, s1 design note 3, s3.2, s3.4; [Q2 1]). WHAT IT PROVES: a step holds only rows whose KEY time is
in the step (exchange time for PRICE, receive time for A1): a huge row 0.9 s after a step's end never changes that step, even when it
reaches the engine before the step is computed; a row in the step's last 50 ms that becomes visible 100 ms after the end IS in the
step (the wait w = 250 ms, QUANT's MUST); and no value is known before t_k + w.
PLANTED: coin X, 21 Oct 10:00Z to 10:10Z, light flow. At bin end te* = 10:05:00: a trade at te* + 0.9 s at 3x the price (visible te* +
0.93 s), a liquidation of 5,000,000 USD received at t_k* + 0.9 s (t_k* = 10:05:00); a 7,777 USD liquidation received at t_k* - 50 ms,
visible t_k* + 100 ms. Delivered as a REPLAY too (every row visible at once, fed by key in 10 s chunks): the key-time rule must hold there.
PASS (live and replay): PRICE at te* and A1 at t_k* exclude the 0.9 s-late rows (equal bins_3s_v2 and the A1 producer, V2), A1 at t_k* includes the 7,777
row, min(known_at - (t_k + w)) >= 0 live. MUTANTS: lookahead_price, lookahead_a1, no_wait."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lt_common_v2 as LC, planted_v2 as P, oracle_v2 as O, expect_v1 as X
import test_LT1_code_tie as T1M

T0 = P.D21 + 10 * 3600 * P.US; T1 = T0 + 600 * P.US; TK = T0 + 300 * P.US


def case():
    tr = P.trades('X', T0, T1, 81, rate=1.0); lq = P.liqs('X', T0, T1, 82, every_s=60.0)
    tr.append(dict(coin='X', id=10 ** 9, t_ex_us=TK + 900_000, t_recv_us=TK + 910_000, t_vis_us=TK + 930_000, px=300.0, qty=50.0,
                   px_s='300.000000', qty_s='50.0000', buyer_maker=False))
    big = P._liq('X', TK + 900_000, 'SELL', 5_000_000.0, __import__('numpy').random.default_rng(1)); big['t_vis_us'] = TK + 930_000
    edge = P._liq('X', TK - 50_000, 'SELL', 7777.0, __import__('numpy').random.default_rng(2)); edge['t_vis_us'] = TK + 100_000
    lq += [big, edge]
    return tr, lq


def check(make, label):
    tr, lq = case(); res = []
    jx, kx = TK // O.BIN_US, TK // O.A1_US
    want_px = X.price_bins(tr).get(('X', jx)); want_a1 = X.expect(lq, tr, ['X'], ['20261021'])[('A1.S01', 'X', kx)][0]
    for mode in ('live', 'replay'):
        e = make(dict(coins=['X'], start_us=T0, w_us={'trade': 250_000, 'liq': 250_000}))
        if mode == 'live':
            P.deliver(e, {'trade': tr, 'liq': lq}, T0, T1, tick_us=50_000)
        else:
            T1M.replay(e, {'trade': tr, 'liq': lq}, T0, T1, chunk_us=10 * P.US)
        v = {(r['code'], r['k']): r for r in e.values()}
        px = v.get(('PRICE', jx)); a1 = v.get(('A1.S01', kx))
        okp = px is not None and X.same_price(px['v'], want_px) and px['v'][1] < 200
        oka = a1 is not None and X.same(a1['v'], want_a1) and a1['v'] < 1_000_000 and a1['v'] >= 7777.0
        margin = min((r['known_at_us'] - r['as_of_us'] - 250_000) for r in e.values()) / 1e3
        res.append((mode, okp, oka, margin, None if a1 is None else a1['v']))
    ok = all(r[1] and r[2] for r in res) and res[0][3] >= 0
    return ok, '; '.join('%s: PRICE at te* %s, A1.S01 at t_k* %s (%.0f USD)%s' % (
        r[0], 'right' if r[1] else 'WRONG', 'right' if r[2] else 'WRONG', r[4] or 0, ', min margin %.0f ms' % r[3] if r[0] == 'live' else '') for r in res)


if __name__ == '__main__':
    ok = LC.run('L-T11', check, ['lookahead_price', 'lookahead_a1', 'no_wait'])
    sys.exit(0 if ok else 1)
