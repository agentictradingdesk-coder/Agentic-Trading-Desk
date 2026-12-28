"""TEST2 L-T20 live kill_a (24 Oct 2026; coordinator 09:17Z: LAB1 requires the live layer reading both recorder roles before the split
install): the recorder in two processes (A and B, the A/B split build) on the fake exchange, the live layer's feed Follower polling the
record every 0.25 s, A KILLED for 60 s mid-run. Bars: 0 live holes (every raw trade id of the run reaches the follower, counted from B's
first id), 0 trades handed on twice, and the step under 1 s (the delay from a trade's receipt to the poll that hands it on: p99 and max; also split outside / during the kill; the poll itself is every 0.25 s).
Targets by env:
  LIVELAYER_FEED   the follower module (default team/LIVELAYER/code/livelayer_v1_feed_v6.py; BUILD1 is building it)
  FEED_CODE        the recorder code the follower reads with (default the A/B wip build team/LIVE4/wip/ABSPLIT_WORK/code)
Contract (feed_v5's): Follower(root, roster {coin: (usdt symbol, usdc symbol or None)}, start_ns, feed_code=...).poll(now_ns) ->
{'trade': (rows, wm_us), 'liq': ...}; rows are dicts with coin, id, t_recv_us. Run with the analyst venv (websockets):
  python -B test_LT20_live_kill_a.py [--follower <path>]     prints one line LT20 PASS|FAIL ... and exits 0 | 1
A control run with feed_v5 (A's parts only) must FAIL (the 60 s hole shows): that is this test's mutant."""
import argparse, collections, importlib.util, json, os, signal, sys, threading, time
FOR = '${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics'
FT = FOR + '/team/FEED/tests'
sys.path[:0] = [FT]
import feedkit_harness_v1 as HK                                                    # noqa: E402
import test_feed_v2_absplit_proc as PROC                                           # noqa: E402  start_role, setup


def follower_class(path):
    sp = importlib.util.spec_from_file_location('ll_feed_under_test', path); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
    return m.Follower


def run(path, feed_code, base):
    impl = HK.Impl('live4ab'); ctx = HK.Ctx(impl, 'LT20', '', base, False)
    os.environ['FEED_CODE'] = feed_code; sys.path.insert(0, feed_code)
    try:
        fx = PROC.setup(ctx); fx.jitter_ms = 1
        a = PROC.start_role(ctx, 'a', 'rec'); b = PROC.start_role(ctx, 'b', 'rec'); time.sleep(4)
        roster = {s[:-4]: (s, None) for s in fx.coins}
        t_follow = time.time_ns(); F = follower_class(path)(ctx.rec_root, roster, t_follow - 5 * 10**9, feed_code=feed_code)
        got = collections.Counter(); lag = []; stop = threading.Event(); err = []

        def poll():
            while not stop.is_set():
                try:
                    now = time.time_ns(); out = F.poll(now)
                    for r in out['trade'][0]:
                        got[(r['coin'], r['id'])] += 1; lag.append((now / 1e3 - r['t_recv_us'], r['t_recv_us']))
                except Exception as e:
                    err.append(repr(e)); return
                time.sleep(0.25)
        th = threading.Thread(target=poll, daemon=True); th.start()
        time.sleep(10); ctx.kill9(a); t_kill = time.time(); time.sleep(60)
        a = PROC.start_role(ctx, 'a', 'rec2'); time.sleep(15)
        stop.set(); th.join(5); ctx.term(a); ctx.term(b)
        holes = 0; doubled = sum(1 for v in got.values() if v > 1)
        for s in fx.coins:
            coin = s[:-4]; ids = sorted(i for c, i in got if c == coin)
            lo = min(ids) if ids else None
            if lo is not None:
                holes += (max(ids) - lo + 1) - len(ids)
        def stats(v):
            v = sorted(v); return (v[int(0.99 * (len(v) - 1))] / 1e6, v[-1] / 1e6) if v else (None, None)
        lag = [(d, r) for d, r in lag if r >= t_follow / 1e3 + 2e6]                  # rows received before the follower began: its catch-up, not a step
        p99, mx = stats([d for d, _ in lag])
        k0, k1 = t_kill * 1e6, (t_kill + 75) * 1e6                                  # A dead 60 s + its restart
        qp99, qmx = stats([d for d, r in lag if not (k0 <= r <= k1)]); kp99, kmx = stats([d for d, r in lag if k0 <= r <= k1])
        ok = not err and got and holes == 0 and doubled == 0 and p99 is not None and p99 < 1.0 and mx < 1.0
        return ok, dict(trades=len(got), live_holes=holes, doubled=doubled, step_p99_s=round(p99, 3) if p99 else None,
                        step_max_s=round(mx, 3) if mx else None, outside_kill_p99_max_s=[round(qp99 or 0, 3), round(qmx or 0, 3)],
                        during_kill_p99_max_s=[round(kp99 or 0, 3), round(kmx or 0, 3)], errors=err[:1], follower=os.path.basename(path))
    finally:
        ctx.close()


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--follower', default=os.environ.get('LIVELAYER_FEED', FOR + '/team/LIVELAYER/code/livelayer_v1_feed_v6.py'))
    ap.add_argument('--feed-code', default=os.environ.get('FEED_CODE', FOR + '/team/LIVE4/wip/ABSPLIT_WORK/code'))
    ap.add_argument('--base', default=os.environ.get('FEEDTEST_BASE', '/tmp/feedtest_TEST2'))
    a = ap.parse_args()
    if not os.path.exists(a.follower):
        print('LT20 NOT_READY follower %s does not exist yet' % a.follower); sys.exit(2)
    ok, meas = run(a.follower, a.feed_code, a.base)
    print('LT20 %s live_kill_a %s (bar: 0 live holes, 0 doubled, step p99 and max < 1 s)' % ('PASS' if ok else 'FAIL', json.dumps(meas)))
    sys.exit(0 if ok else 1)
