"""L-T4 LATENCY UNDER LOAD (V3 716edd7f s7 L-T4, s4 targets). WHAT IT PROVES: with the engine's own clock, every step row is written
within 1 s (p99) of its close t_k + w, and every fire within 1 s of its inputs being complete, while the feed is busy.
PLANTED: 5 coins, 21 Oct 12:00Z for 60 s, trades 60 a second a coin and liquidation bursts, delivered tick by tick in real time order,
with the engine on the WALL clock (cfg clock 'wall': known_at = the replay instant + the time the engine really took).
PASS: p99 of (known_at - (t_k + w)) <= 1.0 s over all step rows and p99 of (compute - input_complete) <= 1.0 s over fires (when any).
MUTANT: slow (each 3 s bin takes 1.05 s to compute).
REAL (runner job): 21 Oct 00:00Z to 15:23Z replayed in real time through the old recorder's journal adapter (136 reconnects that day):
NOT_READY until LIVE4 builds that adapter (V3 s8, 'if you want live fires before the new feed exists')."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import lt_common_v2 as LC, planted_v2 as P, expect_v1 as X

T0 = P.D21 + 12 * 3600 * P.US; T1 = T0 + 60 * P.US; COINS = ['C%d' % i for i in range(5)]


def check(make, label):
    tr = []; lq = []
    for i, c in enumerate(COINS):
        tr += P.trades(c, T0, T1, 131 + i, rate=60.0, id0=1 + i * 10 ** 7)
        lq += P.liqs(c, T0, T1, 141 + i, every_s=5.0, bursts=((T0 + 20 * P.US, 'SELL', P.burst(50000)),))
    e = make(dict(coins=COINS, start_us=T0, w_us={'trade': 250_000, 'liq': 250_000}, clock='wall'))
    P.deliver(e, {'trade': tr, 'liq': lq}, T0, T1, tick_us=250_000)
    lat = np.array([(r['known_at_us'] - r['as_of_us'] - 250_000) / 1e6 for r in e.values()])
    fl = np.array([(f['compute_us'] - f['input_complete_us']) / 1e6 for f in e.fires() if 'input_complete_us' in f] or [0.0])
    p50, p99, mx = np.percentile(lat, 50), np.percentile(lat, 99), lat.max()
    ok = p99 <= 1.0 and np.percentile(fl, 99) <= 1.0 and len(lat) >= 200
    return ok, 'step rows %d: write after close p50 %.3f s, p99 %.3f s, max %.3f s; fires %d p99 %.3f s' % (len(lat), p50, p99, mx, len(fl), np.percentile(fl, 99))


if __name__ == '__main__':
    ok = LC.run('L-T4', check, ['slow'])
    sys.exit(0 if ok else 1)
