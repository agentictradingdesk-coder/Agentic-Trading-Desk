#!/usr/bin/env python3
"""test_feed_day_tool_v1.py (Daily_Build / feed_day V1.0, LAYERS 31 Oct 2026): the entry feed_day.sh on a planted world, from this home.
The tools themselves are proven by their own tests (units); these check the entry: its refusals, its modes, the inputs it needs before any
work (the week's build roster, the 24 sealed hours), the receipt that ends a published day, the ledger. Seconds; no network; nothing big.
  python3 -B tests/test_feed_day_tool_v1.py <new work folder>    -> 'N of N OK' (exit 0) or the failures (exit 1)"""
import os, subprocess, sys

HERE = os.path.dirname(os.path.realpath(__file__)); HOME = os.path.dirname(HERE)
SH = os.path.join(HOME, 'feed_day.sh')
D, MON = '20261029', '20261026'


def main(argv):
    if len(argv) != 1 or os.path.exists(argv[0]):
        print('USAGE: test_feed_day_tool_v1.py <new work folder>'); return 2
    W = os.path.realpath(argv[0]); os.makedirs(W)
    ok, bad = [], []

    def check(name, cond, info=''):
        (ok if cond else bad).append(name)
        if not cond:
            print('FAIL %s %s' % (name, str(info)[:500]))

    feed, fu, tu, work, ros, tmp, out, fb = (os.path.join(W, x) for x in ('feed', 'fu', 'tu', 'work', 'rosters', 'tmp', 'out', 'forbidden'))
    for d in (os.path.join(feed, 'sealed', 'day=%s' % D), fu, os.path.join(tu, 'binance-futures'), ros, fb):
        os.makedirs(d)
    for h in range(23):                                                   # 23 of 24 sealed hours first
        open(os.path.join(feed, 'sealed', 'day=%s' % D, 'SEALED_%s%02d.ok' % (D, h)), 'w').close()

    def settings(name, **kw):
        d = dict(PYTHON=sys.executable, FEED=feed, FU=fu, TU=tu, WORK=work, ROSTERS=ros, TMP=tmp, OUT=out, FORBID=fb, QUIET='')
        d.update(kw); p = os.path.join(W, name)
        open(p, 'w').write('# planted\n' + ''.join('%s=%s\n' % (k, v) for k, v in d.items()))
        return p

    def entry(*a):
        r = subprocess.run(['bash', SH] + list(a), capture_output=True, text=True, env={k: v for k, v in os.environ.items() if not k.startswith('CTXG_')})
        return r.returncode, r.stdout + r.stderr

    s = settings('s.env')
    rc, o = entry('check', s)
    check('T1 check on the planted world: CHECK OK', rc == 0 and 'CHECK OK' in o and 'FEED sealed ok' in o, o[-600:])
    for name, args, want in (('T2 a day not YYYYMMDD', ('2026-10-29',), 'D 2026-10-29: YYYYMMDD'),
                             ('T3 a mode not test or publish', (D, 'live'), 'mode live: test or publish'),
                             ('T4 coins not in the BTC,ETH form', (D, 'test', 'btc,eth'), 'COINS btc,eth')):
        rc, o = entry('run', s, *args)
        check(name + ': refused (2)', rc == 2 and want in o, o[-300:])
    rc, o = entry('run', s, D)
    made = lambda: [x for x in os.listdir(out) if x.startswith('feed_day_%s_' % D) and any(os.path.exists(os.path.join(out, x, y)) for y in ('fu', 'work'))]
    check('T5 no build roster of the week: REFUSED (6), nothing made', rc == 6 and 'no roster' in o and 'ROSTER_%s.csv' % MON in o and not made(), (o[-400:], made()))
    open(os.path.join(ros, 'ROSTER_%s.csv' % MON), 'w').write('# planted\nrank,coin,binance_symbol\n1,BTC,BTCUSDT\n')
    rc, o = entry('run', s, D)
    check('T6 23 of 24 sealed hours: REFUSED (6), nothing made in the run folder', rc == 6 and 'the feed has 23 of 24 sealed hours of %s' % D in o, o[-400:])
    check('T6 the refused runs made no union root and no work folder', not made(), made())
    open(os.path.join(fu, 'UNION_%s_%s.tsv' % (D, D)), 'w').write('venue\tname\troot\tbytes\tmtime_ns\n')
    rc, o = entry('run', s, D, 'publish')
    check('T7 publish, the receipt already in FU: DONE (0), nothing done', rc == 0 and 'already in %s' % fu in o, o[-300:])
    check('T7 FU untouched (no folder made)', sorted(os.listdir(fu)) == ['UNION_%s_%s.tsv' % (D, D)], os.listdir(fu))
    rc, o = entry('run', settings('s_fu_home.env', FU=os.path.join(HOME, 'fu_here')), D, 'publish')
    check('T8 FU inside the home: refused (2)', rc == 2 and 'FU must be outside this home' in o, o[-300:])
    s2 = settings('s_bad.env'); open(s2, 'a').write('NOPE=1\n')
    rc, o = entry('check', s2)
    check('T9 an unknown settings key: refused (2)', rc == 2 and 'unknown settings key NOPE' in o, o[-200:])
    rc, o = entry('check', settings('s_nofeed.env', FEED=os.path.join(W, 'no_feed')))
    check('T10 check names a missing feed root: CHECK FAILED (3)', rc == 3 and 'FEED MISSING' in o, o[-300:])
    led = open(os.path.join(out, 'FEED_DAY_LEDGER_V1.tsv')).read()
    check('T11 the ledger: REFUSED_INPUTS and RESULT lines', '\tREFUSED_INPUTS\t' in led and '\tRESULT\t' in led, led[-400:])
    print('%d of %d OK' % (len(ok), len(ok) + len(bad)))
    return 0 if not bad else 1


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
