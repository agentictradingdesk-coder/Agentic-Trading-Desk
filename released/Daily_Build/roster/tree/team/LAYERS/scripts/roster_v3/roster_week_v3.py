#!/usr/bin/env python3
"""roster_week_v3.py (LAYERS, 29 Oct 2026; the owner took BONK and OP out
of the build and out of the recorder): THE WEEK'S TWO ROSTERS of Monday M, made by one tested tool. Nobody made them on time: 26 Oct's were made by hand
during the build, and with no ROSTER_20261102 the build of 2 Nov would have stopped.
  (1) THE BUILD ROSTER rosters_y4 ROSTER_<M>.csv: roster_rule_v3 (rule V2 + the owner's drops) from ROSTER_<M-7>.csv and the live weekly lists.
  (2) THE YEAR ROSTER of the year root (root_year52 knowledge/roster; A6, E2, the day check and LIVE4's shadow read it) ROSTER_<M>.csv =
      ROSTER_<M-7>.csv as EDGE1's add_year_weeks_v1 makes a week (line 1 with M's week, line 2 naming M too, the rows byte for byte, in order)
      LESS the rows of the owner's drops in force on M, named on line 1.
Each file is written once (O_EXCL); a file already there is left as it is (ALREADY). A coin leaves on a Monday: a written week never changes.
Exit 0 both there (written now or before); 2 refused (said why, the other file still made when it can be); 3 the live list of M not there yet.
  python3 -B roster_week_v3.py --monday M [--build-dir D --live-dir D --year-dir D --owner-drops F@sha16 --rule PATH]   |   --selftest"""
import argparse, contextlib, datetime as dt, hashlib, importlib.util, io, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
BUILD = '${DATA_DRIVE}/judge_scratch/work_EDGE1/rosters_y4/volat-agent/forensics/knowledge/roster'
LIVE = '${HOME_DIR}/dev/TradingPlatform/volat-agent/forensics/knowledge/roster'
YEAR = '${DATA_DRIVE}/judge_scratch/work_ARCH/roots/root_year52/volat-agent/forensics/knowledge/roster'
RULE = os.path.join(HERE, 'roster_rule_v3.py')
DROPS = os.path.join(HERE, 'OWNER_DROPS_V1.tsv')


def s16b(b):
    return hashlib.sha256(b).hexdigest()[:16]


def load(path):
    spec = importlib.util.spec_from_file_location('roster_rule_v3', path); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    return m


def week_dash(w):
    return '%s-%s-%s' % (w[:4], w[4:6], w[6:])


def year_week(src, M, drops):
    """the year roster text of M from its week M-7 file (add_year_weeks_v1's way) less the owner's drops -> (bytes, coins taken out, rows kept)"""
    P = os.path.basename(src)[7:15]; raw = open(src, 'rb').read(); lines = raw.split(b'\n')
    if not lines[0].startswith(b'# ROSTER_') or ('week of %s' % week_dash(P)).encode() not in lines[0]:
        raise SystemExit('REFUSED: %s line 1 is not a ROSTER comment of its week: %r' % (src, lines[0][:100]))
    hi = next((i for i, l in enumerate(lines) if l.rstrip(b'\r').startswith(b'rank,coin,')), None)
    if hi is None:
        raise SystemExit('REFUSED: %s has no rank,coin header' % src)
    gone, kept = [], []
    rows = []
    for l in lines[hi + 1:]:
        c = l.decode('utf-8').split(',')
        if l.strip() and len(c) > 1 and c[1] in drops:
            gone.append(c[1]); continue
        rows.append(l)
        if l.strip():
            kept.append(c[1] if len(c) > 1 else '?')
    first = lines[0].replace(('week of %s' % week_dash(P)).encode(), ('week of %s' % week_dash(M)).encode())
    first = first.rstrip(b'\r') + (' (LAYERS roster_week_v3: from %s %s; owner dropped: %s)' % (P, s16b(raw), ' '.join(gone) or 'none')).encode()
    mid = lines[1:hi]
    if mid and mid[0].startswith(b'# rows:') and mid[0].rstrip(b'\r').endswith(b')') and b'named week (' in mid[0]:
        mid = [mid[0].rstrip(b'\r')[:-1] + (',%s)' % M).encode()] + mid[1:]
    return b'\n'.join([first] + mid + [lines[hi]] + rows), gone, kept


def run(M, build, live, year, drops_spec, rule):
    out = []; rc = 0
    P = (dt.datetime.strptime(M, '%Y%m%d') - dt.timedelta(days=7)).strftime('%Y%m%d')
    R = load(rule)
    od, why = R.owner_drops(drops_spec, M)
    bp = os.path.join(build, 'ROSTER_%s.csv' % M)
    if os.path.exists(bp):
        out.append('BUILD ALREADY %s' % bp)
    elif not os.path.isfile(os.path.join(live, 'ROSTER_%s.csv' % M)):
        out.append('BUILD NOT READY: the live list ROSTER_%s.csv is not there yet' % M); rc = 3
    elif not os.path.isfile(os.path.join(build, 'ROSTER_%s.csv' % P)):
        out.append('BUILD REFUSED: no build roster of the week before, %s' % os.path.join(build, 'ROSTER_%s.csv' % P)); rc = 2
    else:
        o = io.StringIO()
        with contextlib.redirect_stdout(o):
            r = R.main(['--prev', os.path.join(build, 'ROSTER_%s.csv' % P), '--live-dir', live, '--out-dir', build, '--monday', M, '--owner-drops', drops_spec])
        out.append('BUILD ' + o.getvalue().strip().replace('\n', ' | ')); rc = max(rc, 2 if r else 0)
    yp = os.path.join(year, 'ROSTER_%s.csv' % M)
    if os.path.exists(yp):
        out.append('YEAR ALREADY %s' % yp)
    else:
        try:
            b, gone, kept = year_week(os.path.join(year, 'ROSTER_%s.csv' % P), M, od)
            fd = os.open(yp, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o644); os.write(fd, b); os.close(fd)
            out.append('YEAR ROSTER %s: %d coins, owner dropped: %s; written %s sha16 %s' % (M, len(kept), ' '.join(gone) or 'none', yp, s16b(b)))
        except (SystemExit, OSError) as e:
            out.append('YEAR REFUSED: %s' % e); rc = max(rc, 2)
    return rc, out


def main(argv):
    if argv[:1] == ['--selftest']:
        return selftest()
    ap = argparse.ArgumentParser(); ap.add_argument('--monday', required=True); ap.add_argument('--build-dir', default=BUILD); ap.add_argument('--live-dir', default=LIVE)
    ap.add_argument('--year-dir', default=YEAR); ap.add_argument('--owner-drops', default=None); ap.add_argument('--rule', default=RULE)
    a = ap.parse_args(argv)
    try:
        if dt.datetime.strptime(a.monday, '%Y%m%d').weekday() != 0:
            print('USAGE: --monday a Monday YYYYMMDD'); return 2
    except ValueError:
        print('USAGE: --monday a Monday YYYYMMDD'); return 2
    spec = a.owner_drops or '%s@%s' % (DROPS, s16b(open(DROPS, 'rb').read()))
    try:
        rc, out = run(a.monday, a.build_dir, a.live_dir, a.year_dir, spec, a.rule)
    except SystemExit as e:
        print('REFUSED: %s' % e); return 2
    for l in out:
        print(l)
    return rc


def selftest():
    import tempfile
    t = tempfile.mkdtemp(prefix='rweek3_'); res = []
    b, lv, y = (os.path.join(t, x) for x in ('build', 'live', 'year'))
    for d in (b, lv, y):
        os.makedirs(d)
    R = load(RULE); H = R.load_v2().HEAD
    row = lambda rank, c, s=None: '%s,%s,%s,%s,%s,1,s,1,2020-01-01' % (rank, c, s or c + 'USDT', c.lower(), c)
    put = lambda p, rs: open(p, 'w').write('# x\n' + H + '\n' + ''.join(r + '\n' for r in rs))
    for w in R.load_v2().weeks('20261005', '20261102'):
        put(os.path.join(lv, 'ROSTER_%s.csv' % w), [row(1, 'BTC'), row(70, 'ETH')])
    put(os.path.join(b, 'ROSTER_20261026.csv'), [row(1, 'BTC'), ',BONK,1000BONKUSDT,bonk,Bonk,,,,2023-11-22', ',OP,OPUSDT,optimism,Optimism,,,,2022-06-01', row(70, 'ETH')])
    yt = ('# ROSTER_YEAR52_V1 week of 2026-10-26 (Monday 00:00 UTC): 4 coins (EDGE1 add_year_weeks_v1: from 20261019 abc)\n'
          '# rows: the list\'s own text and order; the same coins every named week (20261019,20261026)\n' + H + '\n'
          ',BTC,BTCUSDT,bitcoin,Bitcoin,,,,2019-09-08\n,BONK,1000BONKUSDT,bonk,Bonk,,,,2023-11-22\n,OP,OPUSDT,optimism,Optimism,,,,2022-06-01\n,ETH,ETHUSDT,ethereum,Ethereum,,,,2019-11-27\n')
    open(os.path.join(y, 'ROSTER_20261026.csv'), 'w').write(yt)
    od = os.path.join(t, 'OD.tsv'); open(od, 'w').write('coin\tfrom_monday\truling\nBONK\t20261102\tthe owner\nOP\t20261102\tthe owner\n')
    spec = '%s@%s' % (od, s16b(open(od, 'rb').read()))
    rc, out = run('20261102', b, lv, y, spec, RULE)
    bt = open(os.path.join(b, 'ROSTER_20261102.csv')).read() if os.path.exists(os.path.join(b, 'ROSTER_20261102.csv')) else ''
    ytx = open(os.path.join(y, 'ROSTER_20261102.csv')).read() if os.path.exists(os.path.join(y, 'ROSTER_20261102.csv')) else ''
    res.append(('W1 2 Nov: the build roster without BONK and OP (BTC, ETH)', rc == 0 and [l.split(',')[1] for l in bt.splitlines()[2:]] == ['BTC', 'ETH']))
    res.append(('W2 2 Nov: the year roster = 26 Oct\'s rows less BONK and OP, order kept, line 1 the new week and its source, line 2 naming 20261102',
                ytx.splitlines()[3:] == [',BTC,BTCUSDT,bitcoin,Bitcoin,,,,2019-09-08', ',ETH,ETHUSDT,ethereum,Ethereum,,,,2019-11-27']
                and ytx.startswith('# ROSTER_YEAR52_V1 week of 2026-11-02') and 'owner dropped: BONK OP)' in ytx.split('\n')[0]
                and ytx.split('\n')[1].endswith('(20261019,20261026,20261102)') and ytx.split('\n')[2] == H))
    rc2, out2 = run('20261102', b, lv, y, spec, RULE)
    res.append(('W3 a second run: both ALREADY, nothing written over, rc 0', rc2 == 0 and out2[0].startswith('BUILD ALREADY') and out2[1].startswith('YEAR ALREADY')))
    os.makedirs(os.path.join(t, 'b2')); os.makedirs(os.path.join(t, 'y2'))
    open(os.path.join(t, 'b2', 'ROSTER_20261102.csv'), 'w').write(bt); open(os.path.join(t, 'y2', 'ROSTER_20261102.csv'), 'w').write(ytx)
    rc3, out3 = run('20261109', os.path.join(t, 'b2'), lv, os.path.join(t, 'y2'), spec, RULE)
    res.append(('W4 9 Nov before its live list: the build roster NOT READY (rc 3), the year roster made (it needs no live list)', rc3 == 3
                and 'NOT READY' in out3[0] and out3[1].startswith('YEAR ROSTER 20261109: 2 coins')))
    rc4, out4 = run('20261102', os.path.join(t, 'nob'), lv, os.path.join(t, 'noy'), spec, RULE)
    res.append(('W5 no week M-7 to start from: refused (rc 2), never guessed', rc4 == 2 and 'REFUSED' in ' '.join(out4)))
    o = io.StringIO()
    with contextlib.redirect_stdout(o):
        rc5 = main(['--monday', '20261103'])
    res.append(('W6 a day that is not a Monday: refused', rc5 == 2))
    real = [l for l in open(DROPS) if l.strip() and not l.startswith('#') and not l.startswith('coin\t')]
    res.append(('W7 the real owner drops: BONK and OP from 20261102, the ruling named', sorted(l.split('\t')[0] for l in real) == ['BONK', 'OP']
                and all(l.split('\t')[1] == '20261102' and 'the owner' in l for l in real)))
    for n, k in res:
        print(('OK   ' if k else 'FAIL ') + n)
    bad = [n for n, k in res if not k]
    print('%d of %d OK' % (len(res) - len(bad), len(res)))
    return 0 if not bad else 1


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
