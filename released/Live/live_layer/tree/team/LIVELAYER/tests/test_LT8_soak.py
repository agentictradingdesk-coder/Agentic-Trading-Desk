"""L-T8 THE 48 H SOAK IN SHADOW (V3 716edd7f s7 L-T8, s6.2). WHAT IT PROVES: over 48 h in shadow the engine's memory does not creep (RSS
slope about 0) and its open files stay flat. The soak itself is not a unit test: it is the L-P1 shadow run, sampled by LIVE4's watch.
This file is the JUDGE of that sample log, proved here, plus a 2 h planted soak of the engine's own sizes.
PROPOSED LINES (for LAB1, TEST_PLAN_LIVE_V1 open item 4): after the first 2 h, the RSS least-squares slope <= 1 MB an hour and the
open-file count's max - min <= 2.
PLANTED: (a) the judge on a flat RSS series (1.0 GB +- 5 MB noise, 48 h, a sample a minute) must PASS and on a leaking one (+20 MB an
hour) and an fd-leaking one must FAIL; (b) the engine run 2 h on one coin, state_size sampled every 5 min: the slope of rows held after
the first 20 min <= 1 pct of the mean an hour. MUTANT: keep_all_rows.
REAL: python3 test_LT8_soak.py --real <soak log tsv: t_s, rss_bytes, open_files>."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import lt_common_v2 as LC, planted_v2 as P, expect_v1 as X


def judge(t_s, rss, fds, skip_s=7200.0):
    t = np.asarray(t_s, float); m = t >= t[0] + skip_s
    slope = np.polyfit((t[m] - t[m][0]) / 3600.0, np.asarray(rss, float)[m] / 2 ** 20, 1)[0]
    span = int(np.max(np.asarray(fds)[m]) - np.min(np.asarray(fds)[m]))
    return slope <= 1.0 and span <= 2, slope, span


def check(make, label):
    rng = np.random.default_rng(161); t = np.arange(0, 48 * 3600, 60.0)
    flat = 2 ** 30 + rng.normal(0, 5 * 2 ** 20, len(t)); leak = flat + t / 3600.0 * 20 * 2 ** 20
    fd_ok = np.full(len(t), 40); fd_bad = 40 + (t // 7200).astype(int)
    j1 = judge(t, flat, fd_ok); j2 = judge(t, leak, fd_ok); j3 = judge(t, flat, fd_bad)
    judge_ok = j1[0] and not j2[0] and not j3[0]
    T0 = P.D21 + P.US; T1 = T0 + 2 * 3600 * P.US
    tr = P.trades('X', T0, T1, 162, rate=6.0); lq = P.liqs('X', T0, T1, 163, every_s=5.0)
    e = make(dict(coins=['X'], start_us=T0)); held = []; ts = []

    def tick(now):
        if (now - T0) % (300 * P.US) == 0 and now - T0 >= 1200 * P.US:
            z = e.state_size(); held.append(sum(v for k, v in z.items() if 'rows' in k)); ts.append((now - T0) / 3.6e9)
    P.deliver(e, {'trade': tr, 'liq': lq}, T0, T1, tick_us=P.US, after_tick=tick)
    sl = np.polyfit(ts, held, 1)[0]; rel = sl / max(1.0, np.mean(held)) * 100
    ok = judge_ok and rel <= 1.0
    return ok, 'judge: flat %s (slope %.2f MB/h), leak %s (%.1f MB/h), fd leak %s (span %d); engine 2 h rows-held slope %.2f pct of mean an hour' % (
        'PASS' if j1[0] else 'FAIL', j1[1], 'FAIL' if not j2[0] else 'PASS', j2[1], 'FAIL' if not j3[0] else 'PASS', j3[2], rel)


def real(a):
    L = [l.split('\t') for l in open(a[0]).read().splitlines()[1:] if l]
    ok, sl, sp = judge([float(x[0]) for x in L], [float(x[1]) for x in L], [int(x[2]) for x in L])
    h = (float(L[-1][0]) - float(L[0][0])) / 3600
    print('L-T8 REAL %s over %.1f h: RSS slope %.2f MB an hour, open files span %d' % ('PASS' if ok and h >= 47.5 else 'FAIL', h, sl, sp)); return ok


if __name__ == '__main__':
    if '--real' in sys.argv:
        sys.exit(0 if real(sys.argv[sys.argv.index('--real') + 1:]) else 1)
    ok = LC.run('L-T8', check, ['keep_all_rows'])
    sys.exit(0 if ok else 1)
