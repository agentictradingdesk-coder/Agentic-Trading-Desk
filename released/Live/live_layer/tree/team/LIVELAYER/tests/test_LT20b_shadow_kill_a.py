"""TEST2 L-T20b live kill_a ON THE SHADOW (25 Oct 2026: "run your kill_a test on v19 now (bar on hb/LIVE4: 0 live
holes, 0 doubled trades, delay max under 1.0 s)"; LIVE4 09:20:35Z 24 Oct defined the bar as the shadow's own STATUS counters).
The recorder in two processes (A and B, the A/B split build) on the fake exchange; livelayer_v1_shadow_v19 itself following that record
(settings: a copy of LIVE4's smoke settings, feed_root the fake record, out/state/spill in the test folder, roster the fake coins,
status_s 10); A KILLED for 60 s mid-run, then restarted. L-T20 (the follower alone) carries the 0 holes / 0 doubled measure.
BAR (LIVE4's words): over the test window 'over 1 s' stays 0 and 'delay max' under 1.0 s; 'wm lag s' trade under 1.0 s at every STATUS
line while A is dead; 'behind wm' trade 0. compute p99 is reported, not the bar.
Run with the analyst venv (websockets): python -B test_LT20b_shadow_kill_a.py [--shadow <path>] [--smoke-settings <json>]
prints one line LT20b PASS|FAIL ... and exits 0 | 1."""
import argparse, ast, json, os, re, subprocess, sys, time
FOR = '${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics'
FT = FOR + '/team/FEED/tests'
sys.path[:0] = [FT]
import feedkit_harness_v1 as HK                                                    # noqa: E402
import test_feed_v2_absplit_proc as PROC                                           # noqa: E402

SMOKE = '${DATA_DRIVE}/live_v19_smoke2_20261025/settings_v19_smoke.json'
KILL_AT, DEAD_S, AFTER_S, STATUS_S = 30, 60, 30, 10


def parse(line):
    """one STATUS line -> its counters (None where absent)"""
    g = lambda pat: (lambda m: m.group(1) if m else None)(re.search(pat, line))
    lag = g(r"wm lag s (\{[^}]*\})"); beh = g(r"behind wm (\{[^}]*\})")
    return dict(hms=g(r'^STATUS (\S+)'), over1=int(g(r'over 1 s (\d+)') or -1), delay_max=float(g(r'delay max ([\d.]+) s') or 'nan'),
                compute_p99=float(g(r'compute p99 ([\d.]+) s') or 'nan'),
                lag_trade=(ast.literal_eval(lag) or {}).get('trade') if lag else None,
                behind_trade=(ast.literal_eval(beh) or {}).get('trade') if beh else None, t=time.time())


def run(shadow, smoke, feed_code, base):
    impl = HK.Impl('live4ab'); ctx = HK.Ctx(impl, 'LT20b', '', base, False)
    os.environ['FEED_CODE'] = feed_code; sys.path.insert(0, feed_code)
    try:
        fx = PROC.setup(ctx); fx.jitter_ms = 1
        a = PROC.start_role(ctx, 'a', 'rec'); b = PROC.start_role(ctx, 'b', 'rec'); time.sleep(4)
        ros = os.path.join(ctx.root, 'roster_fake.csv')
        with open(ros, 'w') as f:
            f.write('rank,coin,binance_symbol\n' + ''.join('%d,%s,%s\n' % (i + 1, s[:-4], s) for i, s in enumerate(fx.coins)))
        s = json.load(open(smoke)); sh = os.path.join(ctx.root, 'shadow'); os.makedirs(sh)
        s.update(feed_root=ctx.rec_root, roster_csv=ros, out_root=sh + '/out', state_dir=sh + '/state', spill_dir=sh + '/spill',
                 status_s=STATUS_S, run_s=KILL_AT + DEAD_S + AFTER_S, feed_code=feed_code)
        s.pop('a1_roster_dir', None); s['env']['LIVELAYER_FEED_CODE'] = feed_code
        s['engine'] = dict(s['engine'], bands_cache=sh + '/pct_cache')
        sp = os.path.join(sh, 'settings.json'); json.dump(s, open(sp, 'w'), indent=1)
        log = open(os.path.join(sh, 'shadow.out.log'), 'w')
        p = subprocess.Popen([s.get('python') or sys.executable, '-B', shadow, '--settings', sp], stdout=log, stderr=subprocess.STDOUT,
                             start_new_session=True, cwd=sh); ctx.procs.append(p)
        t0 = time.time(); time.sleep(KILL_AT); ctx.kill9(a); t_kill = time.time()
        time.sleep(DEAD_S); a = PROC.start_role(ctx, 'a', 'rec2'); t_back = time.time()
        try:
            p.wait(timeout=AFTER_S + 120)
        except subprocess.TimeoutExpired:
            ctx.term(p)
        ctx.term(a); ctx.term(b); log.close()
        lines = [l.rstrip('\n') for l in open(log.name) if l.startswith('STATUS')]
        # each STATUS line's wall time: its hh:mm:ss (UTC) on the run's day
        rows = []
        for l in lines:
            r = parse(l); h, m, sec = (int(x) for x in r['hms'].rstrip('Z').split(':'))
            day0 = t0 - (t0 % 86400); r['t'] = day0 + h * 3600 + m * 60 + sec; rows.append(r)
        dead = [r for r in rows if t_kill + 1 <= r['t'] <= t_back]
        over1 = max((r['over1'] for r in rows), default=-1); dmax = max((r['delay_max'] for r in rows), default=None)
        lag_dead = [r['lag_trade'] for r in dead]; beh = [r['behind_trade'] for r in rows]
        ok = (len(rows) >= 5 and len(dead) >= 3 and over1 == 0 and dmax is not None and dmax < 1.0
              and all(x is not None and x < 1.0 for x in lag_dead) and all(x == 0 for x in beh) and p.returncode == 0)
        return ok, dict(status_lines=len(rows), lines_while_A_dead=len(dead), over_1s_max=over1, delay_max_s=dmax,
                        wm_lag_trade_while_dead=lag_dead, behind_wm_trade=sorted(set(beh), key=str),
                        compute_p99_max_s=max((r['compute_p99'] for r in rows), default=None), shadow_exit=p.returncode,
                        log=log.name, shadow=os.path.basename(shadow))
    finally:
        ctx.close()


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--shadow', default=FOR + '/team/LIVELAYER/code/livelayer_v1_shadow_v19.py')
    ap.add_argument('--smoke-settings', default=SMOKE)
    ap.add_argument('--feed-code', default=os.environ.get('FEED_CODE', FOR + '/team/LIVE4/wip/ABSPLIT_WORK/code'))
    ap.add_argument('--base', default=os.environ.get('FEEDTEST_BASE', '/tmp/feedtest_TEST2'))
    a = ap.parse_args()
    ok, meas = run(a.shadow, a.smoke_settings, a.feed_code, a.base)
    print('LT20b %s shadow_kill_a %s (bar: over 1 s 0, delay max < 1.0 s, wm lag trade < 1.0 s at every STATUS while A dead, behind wm trade 0)'
          % ('PASS' if ok else 'FAIL', json.dumps(meas)))
    sys.exit(0 if ok else 1)
