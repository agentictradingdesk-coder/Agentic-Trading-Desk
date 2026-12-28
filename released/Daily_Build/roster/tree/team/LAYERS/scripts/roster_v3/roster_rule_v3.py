#!/usr/bin/env python3
"""roster_rule_v3.py (LAYERS, 29 Oct 2026; the owner took BONK and OP out of the build
and out of the recorder) = roster_rule_v2.py 13630a74d1da09d5 (imported by its pinned path, unchanged) with ONE
addition, THE OWNER'S DROPS: --owner-drops <file>@<sha16>, a TSV (coin, from_monday, ruling) of coins the owner took out of the build. From
its from_monday on, such a coin is neither kept nor added, whatever the rule says (only the owner takes a row out again). The coins taken out
are named in the header ('owner dropped: ...') and in the printed line. Everything else is v2: join after 10 weeks in a row in the top 80 or
at once in the top 30, drop after 8 weeks in a row out, weeks counted from 20261005, a missing live week refused, written once (O_EXCL).
A coin leaves on a Monday (ROSTER_CHANGE_ASSESSMENT_V1 section 5): a week's file is never changed once written.
  python3 -B roster_rule_v3.py --prev <ROSTER_<M-7>.csv> --live-dir <dir> --out-dir <dir> --monday M --owner-drops <file>@<sha16> [v2's options]
  python3 -B roster_rule_v3.py --selftest"""
import argparse, datetime as dt, hashlib, importlib.util, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
V2 = os.path.normpath(os.path.join(HERE, '..', 'roster_v2', 'roster_rule_v2.py')); V2PIN = '13630a74d1da09d5'


def s16(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()[:16]


def load_v2(path=V2, pin=V2PIN):
    if not os.path.isfile(path) or s16(path) != pin:
        raise SystemExit('REFUSED: %s is not roster_rule_v2 %s' % (path, pin))
    spec = importlib.util.spec_from_file_location('roster_rule_v2', path); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    return m


def owner_drops(spec, monday):
    """{coin: ruling} in force on monday, from a pinned '<file>@<sha16>'"""
    f, sep, want = spec.rpartition('@')
    if not sep or not os.path.isfile(f) or s16(f) != want:
        raise SystemExit('REFUSED: --owner-drops %s: want <file>@<its sha16>' % spec)
    out = {}
    for l in open(f):
        r = l.rstrip('\n').split('\t')
        if l.startswith('#') or not l.strip() or r[0] == 'coin':
            continue
        if len(r) < 3 or len(r[1]) != 8 or not r[1].isdigit():
            raise SystemExit('REFUSED: %s: not a row (coin, from_monday YYYYMMDD, ruling): %s' % (f, l.strip()[:80]))
        if r[1] <= monday:
            out[r[0]] = r[2]
    return out, '%s %s' % (os.path.basename(f), want)


def make(R, prev, live_dir, monday, drops_spec, **kw):
    text, keep, added, dropped, tops = R.make(prev, live_dir, monday, **kw)
    od, why = owner_drops(drops_spec, monday)
    gone = [r for r in keep + added if r.split(',')[1] in od]
    keep = [r for r in keep if r.split(',')[1] not in od]; added = [r for r in added if r.split(',')[1] not in od]
    lines = text.split('\n'); head = lines[0]
    assert head.startswith('# ROSTER_RULE_V2 week of ') and lines[1] == R.HEAD
    nm = lambda rs: ' '.join(r.split(',')[1] for r in rs) or 'none'
    head = head.replace('# ROSTER_RULE_V2 week of ', '# ROSTER_RULE_V3 week of ', 1).replace('(LAYERS roster_rule_v2;', '(LAYERS roster_rule_v3 = v2 + the owner\'s drops;', 1)
    head += '; owner dropped: %s (%s: %s)' % (nm(gone), why, '; '.join(sorted(set('%s %s' % (c, od[c]) for c in od)))[:300] or 'none in force')
    return head + '\n' + R.HEAD + '\n' + ''.join(r + '\n' for r in keep + added), keep, added, dropped, gone


def main(argv):
    if argv[:1] == ['--selftest']:
        return selftest()
    ap = argparse.ArgumentParser(); ap.add_argument('--prev', required=True); ap.add_argument('--live-dir', required=True); ap.add_argument('--out-dir', required=True)
    ap.add_argument('--monday', required=True); ap.add_argument('--owner-drops', required=True); ap.add_argument('--since', default='20261005')
    ap.add_argument('--join', type=int, default=10); ap.add_argument('--drop', type=int, default=8); ap.add_argument('--top', type=int, default=30)
    ap.add_argument('--in', dest='n_in', type=int, default=80); ap.add_argument('--dry', action='store_true'); ap.add_argument('--v2', default=V2)
    a = ap.parse_args(argv)
    try:
        R = load_v2(a.v2)
        m = dt.datetime.strptime(a.monday, '%Y%m%d'); s = dt.datetime.strptime(a.since, '%Y%m%d')
        if m.weekday() != 0 or s.weekday() != 0 or s > m or os.path.basename(a.prev) != 'ROSTER_%s.csv' % (m - dt.timedelta(days=7)).strftime('%Y%m%d'):
            print('USAGE: --monday and --since Mondays, since <= monday; --prev ROSTER_<monday - 7 days>.csv'); return 2
        text, keep, added, dropped, gone = make(R, a.prev, a.live_dir, a.monday, a.owner_drops, since=a.since, join=a.join, drop=a.drop, top=a.top, n_in=a.n_in)
    except (SystemExit, ValueError, OSError) as e:
        print('REFUSED: %s' % e if isinstance(e, OSError) else e); return 2
    nm = lambda rs: ' '.join(r.split(',')[1] for r in rs) or 'none'
    msg = 'ROSTER %s: %d coins (%d kept, %d added: %s, %d dropped by the rule: %s, %d dropped by the owner: %s)' % (
        a.monday, len(keep) + len(added), len(keep), len(added), nm(added), len(dropped), nm(dropped), len(gone), nm(gone))
    if a.dry:
        print(msg + ' (DRY, nothing written)'); return 0
    out = os.path.join(a.out_dir, 'ROSTER_%s.csv' % a.monday)
    try:
        fd = os.open(out, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o644)
    except FileExistsError:
        print('REFUSED: %s is there (sha16 %s): never written over' % (out, s16(out))); return 2
    os.write(fd, text.encode()); os.close(fd)
    print(msg + '; written %s sha16 %s' % (out, s16(out))); return 0


def selftest():
    import tempfile, io, contextlib
    R = load_v2(); res = []
    o = io.StringIO()
    with contextlib.redirect_stdout(o):
        rc2 = R.selftest()
    res.append(('V2 roster_rule_v2 (imported by its pin) passes its own units: %s' % o.getvalue().strip().split('\n')[-1], rc2 == 0))
    t = tempfile.mkdtemp(prefix='roster3_'); lvd = os.path.join(t, 'live'); out = os.path.join(t, 'out'); os.makedirs(lvd); os.makedirs(out)
    row = lambda rank, c: '%s,%s,%sUSDT,%s,%s,1,s,1,2020-01-01' % (rank, c, c, c.lower(), c)
    put = lambda p, rs: open(p, 'w').write('# x\n' + R.HEAD + '\n' + ''.join(r + '\n' for r in rs))
    for w in R.weeks('20261005', '20261109'):
        put(os.path.join(lvd, 'ROSTER_%s.csv' % w), [row(1, 'BTC'), row(20, 'NEW'), ',BONK,1000BONKUSDT,bonk,Bonk,,,,2023-11-22', row(70, 'ETH')])
    prev = os.path.join(t, 'ROSTER_20261026.csv')
    put(prev, [row(1, 'BTC'), ',BONK,1000BONKUSDT,bonk,Bonk,,,,2023-11-22', ',OP,OPUSDT,optimism,Optimism,,,,2022-06-01', row(70, 'ETH')])
    od = os.path.join(t, 'OWNER_DROPS.tsv')
    open(od, 'w').write('# owner drops\ncoin\tfrom_monday\truling\nBONK\t20261102\tthe owner 29 Oct\nOP\t20261102\tthe owner 29 Oct\nNEW\t20261109\tlater\n')
    spec = '%s@%s' % (od, s16(od))
    def run(*a):
        o = io.StringIO()
        with contextlib.redirect_stdout(o):
            rc = main(list(a))
        return rc, o.getvalue()
    rc, o = run('--prev', prev, '--live-dir', lvd, '--out-dir', out, '--monday', '20261102', '--owner-drops', spec)
    txt = open(os.path.join(out, 'ROSTER_20261102.csv')).read() if rc == 0 else ''
    body = txt.splitlines()[2:]
    res.append(('O1 2 Nov: BONK and OP out (owner), BTC and ETH kept, NEW joins at once (rank 20; its owner drop starts 9 Nov)', rc == 0
                and [r.split(',')[1] for r in body] == ['BTC', 'ETH', 'NEW'] and 'dropped by the owner: BONK OP' in o))
    res.append(('O2 the header says ROSTER_RULE_V3, the owner drops file by sha16 and the coins taken out; the column header line is v2\'s',
                txt.startswith('# ROSTER_RULE_V3 week of 20261102') and 'owner dropped: BONK OP (OWNER_DROPS.tsv %s' % s16(od) in txt.split('\n')[0]
                and txt.split('\n')[1] == R.HEAD))
    rc, o = run('--prev', os.path.join(out, 'ROSTER_20261102.csv'), '--live-dir', lvd, '--out-dir', out, '--monday', '20261109', '--owner-drops', spec, '--dry')
    res.append(('O3 the week after: NEW (owner drop from 9 Nov) out though the rule keeps it; BONK, OP stay out; nothing written (--dry)', rc == 0
                and 'dropped by the owner: NEW' in o and '(2 kept,' in o and not os.path.exists(os.path.join(out, 'ROSTER_20261109.csv'))))
    rc, o = run('--prev', prev, '--live-dir', lvd, '--out-dir', out, '--monday', '20261102', '--owner-drops', od + '@0000000000000000', '--dry')
    res.append(('O4 an owner drops file that is not its pin: refused', rc == 2 and 'want <file>@<its sha16>' in o))
    rc, o = run('--prev', prev, '--live-dir', lvd, '--out-dir', out, '--monday', '20261102', '--owner-drops', spec)
    res.append(('O5 a week file is never written over (a coin leaves on a Monday, a written week never changes)', rc == 2 and 'never written over' in o))
    rc, o = run('--prev', prev, '--live-dir', lvd, '--out-dir', out, '--monday', '20261102', '--owner-drops', spec, '--v2', prev)
    res.append(('O6 a roster_rule_v2 that is not its pin: refused', rc == 2 and 'is not roster_rule_v2' in o))
    for n, k in res:
        print(('OK   ' if k else 'FAIL ') + n)
    bad = [n for n, k in res if not k]
    print('%d of %d OK' % (len(res) - len(bad), len(res)))
    return 0 if not bad else 1


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
