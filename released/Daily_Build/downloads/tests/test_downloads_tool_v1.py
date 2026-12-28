#!/usr/bin/env python3
"""test_downloads_tool_v1.py (Daily_Build / downloads V1.0, LAYERS 31 Oct 2026): the entry downloads.sh on a planted world, from this home.
No network: a stub curl first on the PATH records any call and answers 404 at once (the run would fail on it), VF_FAKE_DIR makes
vision_fetch serve an empty planted site (every file it asks for is MISSING), and DVOL_ROOT is empty (dvol_pull always asks Deribit).
The inventory runs for real on planted stores (the home's year roster, details and raw roll; LIVE4-like live rosters of BTC and ETH).
  python3 -B tests/test_downloads_tool_v1.py <new work folder>    -> 'N of N OK' (exit 0) or the failures (exit 1)"""
import datetime, os, subprocess, sys

HERE = os.path.dirname(os.path.realpath(__file__)); HOME = os.path.dirname(HERE)
SH = os.path.join(HOME, 'downloads.sh')
D, DH = '20261023', '2026-10-23'


def main(argv):
    if len(argv) != 1 or os.path.exists(argv[0]):
        print('USAGE: test_downloads_tool_v1.py <new work folder>'); return 2
    W = os.path.realpath(argv[0]); os.makedirs(W)
    ok, bad = [], []

    def check(name, cond, info=''):
        (ok if cond else bad).append(name)
        if not cond:
            print('FAIL %s %s' % (name, str(info)[-700:]))

    j = lambda *p: os.path.join(W, *p)
    for d in ('exp/seller/binance-futures', 'exp/agg', 'exp/metrics', 'exp/extcheck_year', 'wd/extcheck', 'news', 'live', 'sea/agg_out',
              'sea/extcheck_dl', 'stops', 'tmp', 'out', 'forbid', 'fake', 'stub'):
        os.makedirs(j(d))
    for wk in ('20261005', '20261012', '20261019'):
        open(j('live', 'ROSTER_%s.csv' % wk), 'w').write('# planted live list\nrank,coin,binance_symbol,onboard_date\n1,BTC,BTCUSDT,2019-09-08\n2,ETH,ETHUSDT,2019-11-27\n')
    open(j('news', 'SOURCE_MANIFEST.csv'), 'w').write('stamp,status\n20261023000000,OK\n')
    gate = j('stops', 'BACKFILL_GATE.txt'); open(gate, 'w').write('RUN\n# planted\n')
    calls = j('curl_calls.txt')
    open(j('stub', 'curl'), 'w').write('#!/bin/sh\necho "$@" >> %s\necho "HTTPCODE=404" >&2\nexit 0\n' % calls)
    os.chmod(j('stub', 'curl'), 0o755)

    def settings(name, **kw):
        s = dict(PYTHON=sys.executable, SELLER=j('exp', 'seller'), LIVE_ROSTERS=j('live'), NEWS_MANIFEST=j('news', 'SOURCE_MANIFEST.csv'),
                 AGG=j('exp', 'agg'), METRICS=j('exp', 'metrics'), EXTCHECK=j('wd', 'extcheck') + ',' + j('exp', 'extcheck_year'),
                 AGG_OUT=j('sea', 'agg_out'), METRICS_OUT=j('exp', 'metrics'), F_OUT=j('sea', 'extcheck_dl'), F_FLOOR_GB='0', DVOL_ROOT='',
                 STOPS=j('stops'), GATE_WAIT_S='5', TMP=j('tmp'), OUT=j('out'), FORBID=j('forbid'), QUIET='')
        s.update(kw); p = j(name)
        open(p, 'w').write('# planted\n' + ''.join('%s=%s\n' % (k, v) for k, v in s.items()))
        return p

    env = {k: v for k, v in os.environ.items() if not k.startswith('CTXG_')}
    env['PATH'] = j('stub') + os.pathsep + env.get('PATH', '/usr/bin:/bin'); env['VF_FAKE_DIR'] = j('fake')

    def entry(*a):
        r = subprocess.run(['bash', SH] + list(a), capture_output=True, text=True, env=env)
        return r.returncode, r.stdout + r.stderr

    def last(o):
        return [l for l in o.splitlines() if l.startswith('RUN ')][-1:] or ['']

    def lastline(p):
        return open(p).read().splitlines()[-1] if os.path.isfile(p) else None

    S = settings('s_ok.env')
    rc, o = entry('check', S)
    check('T1 check on the planted world: CHECK OK', rc == 0 and 'CHECK OK' in o and 'GATE ok' in o and 'CURLRC ok' in o, o)
    s_bad = settings('s_bad.env'); open(s_bad, 'a').write('NOPE=1\n')
    rc, o = entry('check', s_bad)
    check('T2 an unknown settings key: refused (2)', rc == 2 and 'unknown settings key NOPE' in o, o)
    rc, o = entry('inventory', S, DH)
    check('T3 a day not YYYYMMDD: refused (2)', rc == 2, o)
    rc, o = entry('inventory', settings('s_noseller.env', SELLER=j('exp', 'no_seller')), D, 'inv_nt')
    check('T4 the Seller store absent: rc 3 after the units passed, the end line RUN D FAILED rc 3', rc == 3 and 'UNITS rc 0' in o and 'not mounted' in o
          and lastline(j('out', 'inv_nt', 'RESULT.txt')) == 'RUN %s FAILED rc 3' % D, o)
    # the inventory for real on the planted stores
    rc, o = entry('inventory', S, D, 'inv1')
    INV1 = j('out', 'inv1')
    outs = sorted(os.listdir(os.path.join(INV1, 'out'))) if os.path.isdir(os.path.join(INV1, 'out')) else []
    check('T5 the inventory of D into OUT/<name>: rc 0, its units first, the seven out files, the end line RUN D OK', rc == 0 and 'UNITS rc 0' in o
          and 'INVENTORY %s rc 0 | INV %s..%s' % (D, D, D) in o and lastline(os.path.join(INV1, 'RESULT.txt')) == 'RUN %s OK' % D
          and outs == ['MANIFEST_T.csv', 'NEED_D.tsv', 'NEED_F.tsv', 'NEED_G.tsv', 'NEED_M.tsv', 'NEED_N.tsv', 'SUMMARY.tsv'], o)
    ng = [l.split('\t') for l in open(os.path.join(INV1, 'out', 'NEED_G.tsv')).read().splitlines()[1:]] if outs else []
    check('T5 NEED_G: the day\'s live roster (BTC, ETH), none on the planted drive', sorted(r[2] for r in ng) == ['BTC', 'ETH'], ng)
    nf = open(os.path.join(INV1, 'out', 'NEED_F.tsv')).read().splitlines()[1:] if outs else []
    check('T5 NEED_F: the trades coin-days of D, every file missing', len(nf) > 0 and all(l.split('\t')[1] == D for l in nf), nf[:3])
    check('T5 isolation on, nothing forbidden opened', 'ISOLATION OK' in o, o)
    rc, o = entry('inventory', S, D, 'inv1')
    check('T6 a run folder that exists: refused (2)', rc == 2 and 'run folder exists' in o, o)
    rc, o = entry('inventory', S, D, 'a/b')
    check('T6b a name with a path in it: refused (2)', rc == 2 and 'name a/b' in o and not os.path.exists(j('out', 'a')), o)
    # pull_gm on that inventory
    open(gate, 'w').write('PAUSE\n')
    rc, o = entry('pull_gm', settings('s_g1.env', GATE_WAIT_S='1'), D, INV1, j('gm_pause'))
    check('T7 pull_gm, the gate PAUSE: rc 4, nothing pulled', rc == 4 and 'nothing pulled' in last(o)[0] and not os.path.exists(j('gm_pause', 'REC_aggTrades.tsv')), o)
    open(gate, 'w').write('RUN\n')
    open(j('sea', 'agg_out', 'BTCUSDT-aggTrades-%s.zip' % DH), 'wb').write(b'planted zip')
    rc, o = entry('pull_gm', S, D, INV1, j('gm1'))
    check('T8 pull_gm: BTC there (SKIP), ETH asked (the fake site: MISSING), rc 0', rc == 0 and 'VISION aggTrades: 2 asked, OK 0, SKIP 1, MISSING 1' in o
          and 'VISION metrics: 2 asked, OK 0, SKIP 0, MISSING 2' in o and 'ISOLATION OK' in o, o)
    check('T8 the drive: only the planted zip in AGG_OUT', sorted(os.listdir(j('sea', 'agg_out'))) == ['BTCUSDT-aggTrades-%s.zip' % DH])
    # pull_f on planted inventories (one coin-day with its four files there; none)
    def inv(name, day, rows, rc_line=0):
        os.makedirs(j(name, 'out'))
        open(j(name, 'RESULT.txt'), 'w').write('planted\nINVENTORY %s rc %d | planted | out %s\n' % (day, rc_line, j(name, 'out'))
                                              + ('RUN %s OK\n' % day if rc_line == 0 else 'RUN %s FAILED rc %d\n' % (day, rc_line)))
        for f, h in (('NEED_G.tsv', 'path'), ('NEED_M.tsv', 'path'), ('NEED_F.tsv', 'missing')):
            open(j(name, 'out', f), 'w').write('source\tday\tcoin\t%s\n' % h + ''.join(r + '\n' for r in (rows if f == 'NEED_F.tsv' else [])))
        return j(name)
    i_f = inv('invF', D, ['F\t%s\tBTC\tBTCUSDT_20261022.json;BTCUSDT_%s.json;BTCUSDT-trades-%s.zip;BTCUSDT-trades-%s.zip.CHECKSUM' % (D, D, DH, DH)])
    for rel in ('klines/BTCUSDT_20261022.json', 'klines/BTCUSDT_%s.json' % D, 'trades/BTCUSDT-trades-%s.zip' % DH, 'trades/BTCUSDT-trades-%s.zip.CHECKSUM' % DH):
        p = j('sea', 'extcheck_dl', D, rel); os.makedirs(os.path.dirname(p), exist_ok=True); open(p, 'wb').write(b'planted')
    e5 = lambda: int(datetime.datetime.now(datetime.timezone.utc).strftime('%H%M')) >= 2340 or int(datetime.datetime.now(datetime.timezone.utc).strftime('%H%M')) < 15
    rc, o = entry('pull_f', S, D, i_f, j('f1'))
    if e5():
        check('T9 pull_f inside the E5 window: rc 0, ended before the day, named', rc == 0 and 'E5 window' in last(o)[0], o)
    else:
        check('T9 pull_f: the four files there (EXISTS), 4 of 4, no DVOL (DVOL_ROOT empty), rc 0', rc == 0 and 'fetch %s rc 0 (1 coins)' % D in o
              and '1 days, 4 of 4 transfers HTTP 200 or there' in last(o)[0] and 'DVOL NOT RUN' in o and 'ISOLATION OK' in o, o)
        check('T9 its fetch record beside the files', len([f for f in os.listdir(j('sea', 'extcheck_dl', D)) if f.startswith('FETCH_')]) == 1)
    rc, o = entry('pull_f', S, D, inv('invE', D, []), j('f2'))
    check('T10 pull_f, NEED_F empty: rc 0, nothing to fetch, no gate wait', rc == 0 and 'nothing to fetch' in last(o)[0] and 'GATE ' not in o, o)
    rc, o = entry('pull_f', settings('s_floor.env', F_FLOOR_GB='999999999'), D, i_f, j('f3'))
    check('T11 pull_f under the F_OUT floor: rc 5 before any fetch' if not e5() else 'T11 pull_f inside the E5 window: rc 0',
          (rc == 5 and 'under the 999999999 floor' in last(o)[0] and 'fetch %s' % D not in o) if not e5() else (rc == 0 and 'E5 window' in o), o)
    rc, o = entry('pull_gm', S, D, inv('invBad', D, [], rc_line=2), j('gm2'))
    check('T12 pull_gm on an inventory that did not end RUN D OK: refused (2)', rc == 2 and "has not ended 'RUN %s OK'" % D in o, o)
    rc, o = entry('pull_f', S, '20261024', i_f, j('f4'))
    check('T13 pull_f on the inventory of another day: refused (2)', rc == 2 and "has not ended 'RUN 20261024 OK'" in o, o)
    led = open(j('out', 'DOWNLOADS_LEDGER_V1.tsv')).read()
    check('T14 the ledger: RESULT and FAILED lines', '\tRESULT\t' in led and '\tFAILED\t' in led, led[-500:])
    # V1.0.1 (J20264719): the install is read-only; the inventory's units must run from a read-only copy of this home
    import shutil
    ro = j('ro_home'); shutil.copytree(HOME, ro, ignore=shutil.ignore_patterns('.twins', '__pycache__'))
    for d, dirs, files in os.walk(ro):
        for f in files:
            p = os.path.join(d, f); os.chmod(p, os.stat(p).st_mode & ~0o222)
    for d, dirs, files in sorted(os.walk(ro), key=lambda x: -len(x[0])):
        os.chmod(d, os.stat(d).st_mode & ~0o222)
    r = subprocess.run(['bash', os.path.join(ro, 'downloads.sh'), 'inventory', S, D, 'inv_ro'], capture_output=True, text=True, env=env)
    check('T16 the inventory from a read-only copy of this home: its units and run pass (rc 0, RUN D OK)', r.returncode == 0 and 'UNITS rc 0' in r.stdout
          and lastline(j('out', 'inv_ro', 'RESULT.txt')) == 'RUN %s OK' % D, (r.stdout + r.stderr)[-600:])
    check('T15 no network asked: the stub curl was never called', not os.path.exists(calls), open(calls).read()[:300] if os.path.exists(calls) else '')
    print('%d of %d OK' % (len(ok), len(ok) + len(bad)))
    return 0 if not bad else 1


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
