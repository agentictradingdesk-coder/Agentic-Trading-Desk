"""L-T7 THE BUSIEST HOUR AT 1x, 3x, 5x (V3 716edd7f s7 L-T7, s3.3, s6.1, s6.3; [Q SHOULD 2]). WHAT IT PROVES: the engine keeps up with
the busiest flow on record replayed faster than real time: at 3x every simulated second is done within 1 s of its due wall time (p99),
with its RAM peak and CPU measured, which sizes the coin groups per process (V3 s9 open 3).
PLANTED: one coin, 20 s of the busiest kind of flow: 1,500 trades a second (30,000) and a liquidation burst, replayed at 1x, 3x and 5x
of real time (a simulated second is due 1/speed wall seconds after the last).
PASS: at 3x, p99 of (done - due) <= 1.0 s. Printed beside for 1x, 3x, 5x: p99 lag, allocation peak (tracemalloc), CPU seconds.
MUTANT: slow (each 3 s bin takes 1.05 s: 3x needs a bin in 1 s).
REAL (runner job): 10 Oct 2025 21:00Z to 22:00Z (30.6 M trades, peak 19,218 a second; LAYERS 10:38:49Z) through adapter (a), all
coins, one process per coin group: NOT_READY until LIVE4's engine exists."""
import os, sys, time, tracemalloc
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import lt_common_v2 as LC, planted_v2 as P, expect_v1 as X

T0 = P.D21 + 21 * 3600 * P.US; T1 = T0 + 20 * P.US


def run_speed(make, tr, lq, speed):
    e = make(dict(coins=['X'], start_us=T0, w_us={'trade': 250_000, 'liq': 250_000}, clock='wall'))
    lags = []; w0 = time.perf_counter(); c0 = time.process_time(); tracemalloc.start()
    rows = {'trade': sorted(tr, key=lambda r: r['t_vis_us']), 'liq': sorted(lq, key=lambda r: r['t_vis_us'])}; ptr = {'trade': 0, 'liq': 0}
    now = T0; i = 0
    while now <= T1:
        due = w0 + (now - T0) / 1e6 / speed
        while True:
            d = due - time.perf_counter()
            if d <= 0:
                break
            time.sleep(min(0.01, d))
        for s, rr in rows.items():
            a = j = ptr[s]
            while j < len(rr) and rr[j]['t_vis_us'] <= now:
                j += 1
            e.feed(s, rr[a:j], now - P.VIS_MAX_US); ptr[s] = j
        e.advance(now); lags.append(time.perf_counter() - due)
        if lags[-1] > 5.0:                                                   # far behind: stop, it failed
            break
        now += 250_000
    peak = tracemalloc.get_traced_memory()[1] / 2 ** 20; tracemalloc.stop()
    return float(np.percentile(lags, 99)), peak, time.process_time() - c0


def check(make, label):
    tr = P.trades('X', T0, T1, 151, rate=1500.0); lq = P.liqs('X', T0, T1, 152, every_s=1.0, bursts=((T0 + 5 * P.US, "SELL", P.burst(200000)),))
    res = {s: run_speed(make, tr, lq, s) for s in (1, 3, 5)}
    ok = res[3][0] <= 1.0
    return ok, '; '.join('%dx p99 lag %.3f s, peak %.0f MB, cpu %.1f s' % (s, *res[s]) for s in (1, 3, 5))


if __name__ == '__main__':
    ok = LC.run('L-T7', check, ['slow'])
    sys.exit(0 if ok else 1)
