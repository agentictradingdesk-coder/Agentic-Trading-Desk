#!/usr/bin/env python3
"""test_feed_day_partday_v1.py (Daily_Build / feed_day V1.1, LAYERS 27 Nov 2026): the opt-in part-day command (partday) on a planted world,
from this home: its refusals (planted faults) and that the whole-day path still refuses a part day. The tools' cut itself is proven on real
data (team/LAYERS/notes/partday_v1/PROOF_*); seconds, no network, nothing big.
  python3 -B tests/test_feed_day_partday_v1.py <new work folder>    -> 'N of N OK' (exit 0) or the failures (exit 1)"""
import datetime as dt, os, shutil, subprocess, sys

HERE = os.path.dirname(os.path.realpath(__file__)); HOME = os.path.dirname(HERE)
SH = os.path.join(HOME, 'feed_day.sh')
D, MON = '20261029', '20261026'


def refused(o, want):
    """the refusal itself: a line 'REFUSED: ...' naming want (an echoed text that a later check then refuses for another reason is not enough)"""
    return any(l.startswith('REFUSED: ') and want in l for l in o.splitlines())


def main(argv):
    if len(argv) != 1 or os.path.exists(argv[0]):
        print('USAGE: test_feed_day_partday_v1.py <new work folder>'); return 2
    W = os.path.realpath(argv[0]); os.makedirs(W)
    ok, bad = [], []

    def check(name, cond, info=''):
        (ok if cond else bad).append(name)
        if not cond:
            print('FAIL %s %s' % (name, str(info)[:500]))

    feed, fu, tu, work, ros, tmp, out, fb = (os.path.join(W, x) for x in ('feed', 'fu', 'tu', 'work', 'rosters', 'tmp', 'out', 'forbidden'))
    for d in (os.path.join(feed, 'sealed', 'day=%s' % D), fu, os.path.join(tu, 'binance-futures'), ros, fb):
        os.makedirs(d)
    open(os.path.join(ros, 'ROSTER_%s.csv' % MON), 'w').write('# planted\nrank,coin,binance_symbol\n1,BTC,BTCUSDT\n')

    def settings(name, **kw):
        d = dict(PYTHON=sys.executable, FEED=feed, FU=fu, TU=tu, WORK=work, ROSTERS=ros, TMP=tmp, OUT=out, FORBID=fb, QUIET='')
        d.update(kw); p = os.path.join(W, name)
        open(p, 'w').write('# planted\n' + ''.join('%s=%s\n' % (k, v) for k, v in d.items()))
        return p

    def entry(*a):
        r = subprocess.run(['bash', SH] + list(a), capture_output=True, text=True, env={k: v for k, v in os.environ.items() if not k.startswith('CTXG_')})
        return r.returncode, r.stdout + r.stderr

    s = settings('s.env'); pr = lambda n: os.path.join(W, 'parts', n)
    os.makedirs(os.path.join(W, 'parts'))
    for name, args, want in (('P1 HH 00', (D, '00', pr('a')), 'HH 00: 01..23'), ('P1 HH 24', (D, '24', pr('a')), 'HH 24: 01..23'),
                             ('P1 HH 7 (one digit)', (D, '7', pr('a')), 'HH 7: 01..23'), ('P1 D not YYYYMMDD', ('2026-10-29', '12', pr('a')), 'D 2026-10-29'),
                             ('P2 PART_ROOT relative', (D, '12', 'parts/a'), 'an absolute path'),
                             ('P3 PART_ROOT inside FU', (D, '12', os.path.join(fu, 'p')), 'inside the feed union'),
                             ('P3 PART_ROOT is FU itself', (D, '12', fu), 'exists'),
                             ('P3 PART_ROOT inside this home', (D, '12', os.path.join(HOME, 'part_x')), 'outside this home'),
                             ('P4 the cut in the future', ((dt.datetime.now(dt.timezone.utc) + dt.timedelta(days=2)).strftime('%Y%m%d'), '01', pr('f')), 'is in the future')):
        rc, o = entry('partday', s, *args)
        check(name + ': refused (2)', rc == 2 and refused(o, want), o[-300:])
    hc, nfu = os.path.join(W, 'home_copy'), os.path.join(W, 'nightly_fu')   # the nightly FU guard on a planted home copy: never a real root
    os.makedirs(os.path.join(hc, 'settings')); os.makedirs(nfu); shutil.copyfile(SH, os.path.join(hc, 'feed_day.sh'))
    open(os.path.join(hc, 'settings', 'SETTINGS_MAC_MINI.env'), 'w').write('# planted nightly\nFU=%s\n' % nfu)
    r = subprocess.run(['bash', os.path.join(hc, 'feed_day.sh'), 'partday', s, D, '12', os.path.join(nfu, 'part_x')], capture_output=True, text=True,
                       env={k: v for k, v in os.environ.items() if not k.startswith('CTXG_')})
    check("P3 PART_ROOT inside the nightly FU (the home's SETTINGS_MAC_MINI.env): refused (2), nothing made", r.returncode == 2 and refused(r.stdout + r.stderr, 'inside the feed union %s' % nfu) and os.listdir(nfu) == [], r.stdout + r.stderr)
    os.makedirs(pr('exists'))
    rc, o = entry('partday', s, D, '12', pr('exists'))
    check('P2 PART_ROOT exists: refused (2)', rc == 2 and refused(o, 'exists'), o[-300:])
    rc, o = entry('partday', s, D, '01', pr('zero'))
    check('P5 0 sealed hours: REFUSED (6)', rc == 6 and refused(o, 'the feed has 0 of the 1 sealed hours 00..00 of %s' % D), o[-300:])
    check('P5 nothing but the empty part root made', os.listdir(pr('zero')) == [], os.listdir(pr('zero')))
    for h in range(14):
        open(os.path.join(feed, 'sealed', 'day=%s' % D, 'SEALED_%s%02d.ok' % (D, h)), 'w').close()
    rc, o = entry('partday', s, D, '15', pr('fifteen'))
    check('P6 14 sealed, HH 15: REFUSED (6) names 14 of 15', rc == 6 and refused(o, 'the feed has 14 of the 15 sealed hours 00..14'), o[-300:])
    rc, o = entry('partday', s, D, '14', pr('fourteen'))
    check('P7 14 sealed, HH 14: past the sealed gate (the planted world has no data: a tool fails, rc 5)', rc == 5 and 'REFUSED: the feed has' not in o and 'FAILED' in o, o[-500:])
    check('P7 no whole-day receipt and no part receipt in the part root', not any(x.startswith(('UNION_', 'PART_UNION_', 'PART_DAY_')) for x in os.listdir(pr('fourteen'))), os.listdir(pr('fourteen')))
    check('P7 a failed part day keeps its scratch for diagnosis (under PART_KEEP_GB) and says so', 'PARTDAY FAILED (rc 5)' in o and 'kept for diagnosis' in o, o[-400:])
    r = subprocess.run(['bash', SH, 'partday', s, D, '14', pr('fourteen_cap')], capture_output=True, text=True,
                       env=dict({k: v for k, v in os.environ.items() if not k.startswith('CTXG_')}, PART_KEEP_GB='0'))
    oc = r.stdout + r.stderr
    check('P7b PART_KEEP_GB=0: a failed part day removes its scratch (no chunks folder left) and says so',
          r.returncode == 5 and 'over PART_KEEP_GB 0: removed' in oc and not os.path.exists(os.path.join(pr('fourteen_cap'), 'chunks')), oc[-400:])
    rc, o = entry('run', s, D, 'test')
    check('P8 flag off: the whole-day run still refuses a part day (14 of 24)', rc == 6 and refused(o, 'the feed has 14 of 24 sealed hours of %s' % D), o[-300:])
    rc, o = entry('run', s, D, 'part')
    check('P9 run with mode part: refused (2)', rc == 2 and refused(o, 'only through partday'), o[-300:])
    rc, o = entry('partday', s, D, '12')
    check('P10 partday without PART_ROOT: refused (2)', rc == 2 and refused(o, 'partday <settings> <D> <HH> <PART_ROOT>'), o[-300:])
    print('%d of %d OK' % (len(ok), len(ok) + len(bad)))
    return 0 if not bad else 1


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
