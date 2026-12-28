"""L-T17 MEMORY (V3 716edd7f s7 L-T17, s6.2, s6.3). WHAT IT PROVES: a planted busy coin-day stays inside the bounds the document sets:
every ring fixed (A01: 4,320 x 2 a coin; A02: at most one open episode a side; buckets: a fixed keep of closed steps), nothing holds a
day of rows, and the memory the engine allocates stays under a ceiling.
PLANTED: coin X, 21 Oct 00:00Z to 02:00Z, trades 25 a second (180,000 trades) and a liquidation every 2 s with 26 bursts; sizes read
every 10 min (state_size) and Python's allocation peak (tracemalloc) over the run.
PASS: rows held <= 1.2 x (trade rate x 720 s + liq rate x 1,200 s) at every sample, the A01 state CONSTANT over the run and at most
2 x (4,320 + 12 + 1) = 8,666 entries a coin (LAB1 12:52:09Z: 'constant over the run and at most the stated bound per coin'; the bound
= V3 s6.2's 4,320 sums a side + the 12 rows of the running 60 s sum + 1 for G1's bar(k-1), the card's own minimum), open A02 episodes <= 2,
the allocation peak <= 250 MB (the planted ceiling; the real one is 1 GB RSS a process, V3 s6.3), and the last sample's rows <= the
first full sample's x 1.2 (no growth). MUTANTS: keep_all_rows, ring_unbounded (an A01 store that keeps every sum).
REAL: a runner job with /usr/bin/time -l on the engine over the busiest coin-day (10 Oct 2025), RSS against 1 GB: NOT_READY."""
import os, sys, tracemalloc
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lt_common_v2 as LC, planted_v2 as P, expect_v1 as X

H = 3600 * P.US; T0 = P.D21 + P.US; T1 = P.D21 + 2 * H; TR = 25.0
RING_BOUND = 2 * (4320 + 12 + 1)                                              # one coin


def check(make, label):
    tr = P.trades('X', T0, T1, 121, rate=TR)
    lq = P.liqs('X', T0, T1, 122, every_s=2.0, bursts=[(T0 + (i * 270 + 30) * P.US, 'SELL' if i % 2 else 'BUY', P.burst(30000)) for i in range(26)])
    e = make(dict(coins=['X'], start_us=T0, w_us={'trade': 250_000, 'liq': 250_000}))
    samples = []

    def tick(now):
        if (now - T0) % (600 * P.US) == 0:
            samples.append(e.state_size())
    tracemalloc.start()
    P.deliver(e, {'trade': tr, 'liq': lq}, T0, T1, tick_us=P.US, after_tick=tick)
    peak = tracemalloc.get_traced_memory()[1] / 2 ** 20; tracemalloc.stop()
    held = [s.get('price_buckets_rows', 0) + s.get('a1_buckets_rows', 0) + s.get('retained_rows', 0) for s in samples]
    bound = 1.2 * (TR * 720 + 0.5 * 1200)
    rings = [s.get('a01_ring', 0) for s in samples]; ring = max(rings); eps = max(s.get('a02_open_episodes', 0) for s in samples)
    grow = held[-1] <= 1.2 * held[2]; ring_ok = 0 < ring <= RING_BOUND and min(rings) == ring
    ok = max(held) <= bound and ring_ok and eps <= 2 and peak <= 250 and grow
    return ok, 'rows held max %d (bound %d), last/first full %.2f; A01 state %d..%d (constant, bound %d a coin); open A02 episodes max %d; allocation peak %.0f MB (ceiling 250)' % (
        max(held), bound, held[-1] / max(1, held[2]), min(rings), ring, RING_BOUND, eps, peak)


if __name__ == '__main__':
    ok = LC.run('L-T17', check, ['keep_all_rows', 'ring_unbounded'])
    sys.exit(0 if ok else 1)
