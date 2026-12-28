#!/usr/bin/env python3
"""test_roster_tool_v1.py (Daily_Build / roster V1.0, LAYERS 30 Oct 2026): the entry roster.sh on a planted world, from this home.
  python3 -B tests/test_roster_tool_v1.py <new work folder>    -> 'N of N OK' (exit 0) or the failures (exit 1)
The world: LIVE4-like live lists of 5 Oct .. 2 Nov (BTC, ETH), the build roster of 26 Oct (BTC, BONK, OP, ETH) and the year roster of
26 Oct; the owner's drops (BONK, OP from 2 Nov) are the home's own OWNER_DROPS_V1.tsv. Every run goes through bash roster.sh."""
import hashlib, importlib.util, os, subprocess, sys

HERE = os.path.dirname(os.path.realpath(__file__)); HOME = os.path.dirname(HERE)
SH = os.path.join(HOME, 'roster.sh')
RULE3 = os.path.join(HOME, 'tree', 'team', 'LAYERS', 'scripts', 'roster_v3', 'roster_rule_v3.py')


def s16(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()[:16] if os.path.isfile(p) else None


def main(argv):
    if len(argv) != 1 or os.path.exists(argv[0]):
        print('USAGE: test_roster_tool_v1.py <new work folder>'); return 2
    W = os.path.realpath(argv[0]); os.makedirs(W)
    spec = importlib.util.spec_from_file_location('roster_rule_v3', RULE3); R = importlib.util.module_from_spec(spec); spec.loader.exec_module(R)
    V2 = R.load_v2(); H = V2.HEAD
    b, lv, y, out = (os.path.join(W, x) for x in ('build', 'live', 'year', 'out'))
    for d in (b, lv, y):
        os.makedirs(d)
    row = lambda rank, c: '%s,%s,%sUSDT,%s,%s,1,s,1,2020-01-01' % (rank, c, c, c.lower(), c)
    put = lambda p, rs: open(p, 'w').write('# x\n' + H + '\n' + ''.join(r + '\n' for r in rs))
    for w in V2.weeks('20261005', '20261102'):
        put(os.path.join(lv, 'ROSTER_%s.csv' % w), [row(1, 'BTC'), row(70, 'ETH')])
    put(os.path.join(b, 'ROSTER_20261026.csv'), [row(1, 'BTC'), ',BONK,1000BONKUSDT,bonk,Bonk,,,,2023-11-22', ',OP,OPUSDT,optimism,Optimism,,,,2022-06-01', row(70, 'ETH')])
    open(os.path.join(y, 'ROSTER_20261026.csv'), 'w').write(
        '# ROSTER_YEAR52_V1 week of 2026-10-26 (Monday 00:00 UTC): 4 coins (EDGE1 add_year_weeks_v1: from 20261019 abc)\n'
        '# rows: the list\'s own text and order; the same coins every named week (20261019,20261026)\n' + H + '\n'
        ',BTC,BTCUSDT,bitcoin,Bitcoin,,,,2019-09-08\n,BONK,1000BONKUSDT,bonk,Bonk,,,,2023-11-22\n,OP,OPUSDT,optimism,Optimism,,,,2022-06-01\n,ETH,ETHUSDT,ethereum,Ethereum,,,,2019-11-27\n')

    def settings(name, **kw):
        d = dict(PYTHON=sys.executable, BUILD_DIR=b, YEAR_DIR=y, LIVE_DIR=lv, OUT=out, FORBID='', QUIET='')
        d.update(kw); p = os.path.join(W, name)
        open(p, 'w').write('# planted\n' + ''.join('%s=%s\n' % (k, v) for k, v in d.items()))
        return p
    S = settings('S.env')

    def sh(*a):
        r = subprocess.run(['/bin/bash', SH] + list(a), capture_output=True, text=True)
        return r.returncode, r.stdout + r.stderr

    def run_folder(text):
        x = [l.split(' | ')[-1].strip() for l in text.splitlines() if l.startswith('RUN ')]
        return x[-1] if x else ''
    res = []
    rc, o = sh('run', S, '20261102'); T = run_folder(o)
    bt = os.path.join(T, 'build', 'ROSTER_20261102.csv'); yt = os.path.join(T, 'year', 'ROSTER_20261102.csv')
    body = open(bt).read().splitlines()[2:] if os.path.isfile(bt) else []
    res.append(('T1 run (test): RUN 20261102 PASS; both rosters in the run folder; the build roster without BONK and OP; BUILD_DIR and YEAR_DIR untouched',
                rc == 0 and 'RUN 20261102 PASS rc 0' in o and [l.split(',')[1] for l in body] == ['BTC', 'ETH'] and os.path.isfile(yt)
                and not os.path.exists(os.path.join(b, 'ROSTER_20261102.csv')) and not os.path.exists(os.path.join(y, 'ROSTER_20261102.csv'))))
    rc, o = sh('same', S, T)
    res.append(('T2 same before any publish: rc 3, both MISSING', rc == 3 and o.count('MISSING ') == 2 and 'DIFFERS' in o))
    rc, o = sh('run', S, '20261102', 'publish')
    pb, py = os.path.join(b, 'ROSTER_20261102.csv'), os.path.join(y, 'ROSTER_20261102.csv')
    res.append(('T3 run publish: RUN PASS, both rosters written into BUILD_DIR and YEAR_DIR, the same bytes as the test run',
                rc == 0 and 'RUN 20261102 PASS rc 0' in o and os.path.isfile(pb) and os.path.isfile(py) and s16(pb) == s16(bt) and s16(py) == s16(yt) and s16(bt) is not None))
    rc, o = sh('same', S, T)
    res.append(('T4 same: SAME, 2 of 2 byte for byte', rc == 0 and 'SAME: the two rosters of 20261102' in o and '(2 of 2 byte for byte)' in o))
    mt = lambda p: os.stat(p).st_mtime_ns if os.path.isfile(p) else None
    a0 = (s16(pb), s16(py), mt(pb))
    rc, o = sh('run', S, '20261102', 'publish')
    res.append(('T5 publish again: rc 0, BUILD ALREADY and YEAR ALREADY, nothing written over',
                rc == 0 and 'BUILD ALREADY' in o and 'YEAR ALREADY' in o and (s16(pb), s16(py), mt(pb)) == a0 and a0[0] is not None))
    if os.path.isfile(yt):
        open(yt, 'a').write(',XRP,XRPUSDT,ripple,XRP,,,,2020-01-06\n')
    rc, o = sh('same', S, T)
    res.append(('T6 a planted change in the run\'s year roster: NOT SAME, rc 3', rc == 3 and 'NOT SAME ' in o and '(1 of 2 byte for byte)' in o))
    rc, o = sh('run', S, '20261109')
    res.append(('T7 the live list of M not there yet: RUN 20261109 WAIT, exit 4', rc == 4 and 'RUN 20261109 WAIT rc 3' in o and 'BUILD NOT READY' in o))
    rc, o = sh('run', S, '20261103')
    res.append(('T8 not a Monday: REFUSED, exit 2', rc == 2 and 'is not a Monday' in o))
    p = settings('S_bad.env'); open(p, 'a').write('COLOUR=blue\n')
    rc, o = sh('run', p, '20261102')
    res.append(('T9 an unknown settings key: REFUSED, exit 2', rc == 2 and 'unknown settings key COLOUR' in o))
    rc, o = sh('run', settings('S_quiet.env', QUIET='0000-2359'), '20261102')
    res.append(('T10 inside QUIET: REFUSED, exit 2, no run folder', rc == 2 and 'inside the quiet window' in o))
    lp = os.path.join(out, 'ROSTER_LEDGER_V1.tsv'); led = open(lp).read().splitlines() if os.path.isfile(lp) else []
    res.append(('T11 the ledger: a START row and an end row (RESULT, WAIT or FAILED) for each of the 4 runs that started; WAIT for T7',
                sum(1 for l in led if '\tSTART\t' in l) == 4 and sum(1 for l in led if '\tRESULT\t' in l) == 3 and sum(1 for l in led if '\tWAIT\t' in l) == 1))
    ra = lambda x: open(os.path.join(out, x, 'RUN_ARGS.tsv')).read() if os.path.isfile(os.path.join(out, x, 'RUN_ARGS.tsv')) else ''
    pubs = [x for x in sorted(os.listdir(out)) if x.startswith('roster_20261102_') and 'mode\tpublish\n' in ra(x)] if os.path.isdir(out) else []
    rc, o = sh('same', settings('S_pub.env'), os.path.join(out, pubs[0])) if pubs else (9, '')
    res.append(('T12 same on a publish run folder: REFUSED (nothing to compare)', rc == 2 and 'published into BUILD_DIR' in o))
    for n, k in res:
        print(('OK   ' if k else 'FAIL ') + n)
    bad = [n for n, k in res if not k]
    print('%d of %d OK' % (len(res) - len(bad), len(res)))
    return 0 if not bad else 1


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
