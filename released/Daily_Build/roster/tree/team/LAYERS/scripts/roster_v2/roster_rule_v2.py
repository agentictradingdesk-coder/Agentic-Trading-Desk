#!/usr/bin/env python3
"""roster_rule_v2.py (LAYERS, 22 Oct 2026; agreed by the owner: join after 10 weeks, drop after 8, the top 30 at once, counting
from 5 Oct): the year build's roster of a new Monday M, from last week's year roster and the live weekly rosters since --since.
  A week's top 80 = the live ROSTER_<week>.csv rows whose rank is a number 1..--in (80). Kept 'never drop' rows (rank 81+) and empty ranks are OUT.
  JOIN: a coin not in last week's year roster is added (its live row of M, as text) when it was in the top 80 in each of the last --join (10)
        weeks in a row up to M, or at once when its rank in M is 1..--top (30).
  DROP: a coin of last week's year roster is removed when it was OUT of the top 80 in each of the last --drop (8) weeks in a row up to M.
  Weeks before --since (20261005) are never counted (a rule of the owner: the rule starts now, not in the past).
  Every live week from --since to M must be there, else REFUSED (a missing week is never guessed). Kept rows keep their text and order; added
  rows follow. The new file is written once (O_EXCL); its '#' header names the sources by sha16 and the coins added and dropped (or 'none').
  python3 -B roster_rule_v2.py --prev <year ROSTER_<M-7>.csv> --live-dir <live roster dir> --out-dir <year roster dir> --monday M
                               [--since 20261005] [--join 10] [--drop 8] [--top 30] [--in 80] [--dry] [--streaks]
  python3 -B roster_rule_v2.py --selftest
Prints 'ROSTER <M>: <n> coins (<k> kept, <a> added: .., <d> dropped: ..)'; exit 0 written (or dry), 2 a usage fault or a refusal."""
import argparse, datetime as dt, hashlib, os, sys

HEAD = 'rank,coin,binance_symbol,cg_id,name,market_cap_usd,cap_stamp,vol_rank_prev_week,onboard_date'


def s16(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()[:16]


def rows(p):
    ls = [l.rstrip('\n') for l in open(p) if l.strip() and not l.startswith('#')]
    if not ls or ls[0] != HEAD:
        raise SystemExit('REFUSED: %s has not the roster header %s' % (p, HEAD))
    return ls[1:]


def top_set(rs, n_in):
    return {r.split(',')[1] for r in rs if r.split(',')[0].isdigit() and 1 <= int(r.split(',')[0]) <= n_in}


def weeks(since, monday):
    a = dt.datetime.strptime(since, '%Y%m%d'); m = dt.datetime.strptime(monday, '%Y%m%d'); out = []
    while a <= m:
        out.append(a.strftime('%Y%m%d')); a += dt.timedelta(days=7)
    return out


def streaks(tops, coin):
    """(weeks in the top in a row up to the last week, weeks out in a row up to the last week)"""
    i = o = 0
    for t in reversed(tops):
        if coin in t:
            if o: break
            i += 1
        else:
            if i: break
            o += 1
    return i, o


def make(prev, live_dir, monday, since='20261005', join=10, drop=8, top=30, n_in=80):
    ws = weeks(since, monday)
    paths = [os.path.join(live_dir, 'ROSTER_%s.csv' % w) for w in ws]
    miss = [p for p in paths if not os.path.isfile(p)]
    if miss:
        raise SystemExit('REFUSED: live week(s) missing: %s' % ' '.join(os.path.basename(p) for p in miss))
    lv = [rows(p) for p in paths]; tops = [top_set(r, n_in) for r in lv]
    pr = rows(prev); have = [r.split(',')[1] for r in pr]
    keep, dropped = [], []
    for r in pr:
        c = r.split(',')[1]
        (dropped if streaks(tops, c)[1] >= drop else keep).append(r)
    added = []; hs = set(have)
    for r in lv[-1]:
        f = r.split(',')
        if f[1] in hs:
            continue
        rk = int(f[0]) if f[0].isdigit() else 0
        if (1 <= rk <= top) or streaks(tops, f[1])[0] >= join:
            added.append(r); hs.add(f[1])
    name = lambda rs: ' '.join(r.split(',')[1] for r in rs) or 'none'
    head = ('# ROSTER_RULE_V2 week of %s (LAYERS roster_rule_v2; the owner 22 Oct 15:14 Berlin: join after %d weeks in a row in the top %d or at once in the top %d; '
            'drop after %d weeks in a row out of the top %d; weeks counted from %s): from %s %s and live %s; added: %s; dropped: %s\n' % (
                monday, join, n_in, top, drop, n_in, since, os.path.basename(prev), s16(prev),
                ' '.join('%s %s' % (os.path.basename(p), s16(p)) for p in paths), name(added), name(dropped)))
    return head + HEAD + '\n' + ''.join(r + '\n' for r in keep + added), keep, added, dropped, tops


def main(argv):
    if argv[:1] == ['--selftest']:
        return selftest()
    ap = argparse.ArgumentParser(); ap.add_argument('--prev', required=True); ap.add_argument('--live-dir', required=True); ap.add_argument('--out-dir', required=True)
    ap.add_argument('--monday', required=True); ap.add_argument('--since', default='20261005'); ap.add_argument('--join', type=int, default=10)
    ap.add_argument('--drop', type=int, default=8); ap.add_argument('--top', type=int, default=30); ap.add_argument('--in', dest='n_in', type=int, default=80)
    ap.add_argument('--dry', action='store_true'); ap.add_argument('--streaks', action='store_true')
    a = ap.parse_args(argv)
    try:
        m = dt.datetime.strptime(a.monday, '%Y%m%d'); s = dt.datetime.strptime(a.since, '%Y%m%d')
    except ValueError:
        print('USAGE: --monday and --since YYYYMMDD'); return 2
    if m.weekday() != 0 or s.weekday() != 0 or s > m or \
            os.path.basename(a.prev) != 'ROSTER_%s.csv' % (m - dt.timedelta(days=7)).strftime('%Y%m%d'):
        print('USAGE: --monday and --since Mondays, since <= monday; --prev ROSTER_<monday - 7 days>.csv'); return 2
    try:
        text, keep, added, dropped, tops = make(a.prev, a.live_dir, a.monday, a.since, a.join, a.drop, a.top, a.n_in)
    except SystemExit as e:
        print(e); return 2
    nm = lambda rs: ' '.join(r.split(',')[1] for r in rs) or 'none'
    if a.streaks:
        for r in keep + added + dropped:
            c = r.split(',')[1]; i, o = streaks(tops, c)
            print('STREAK %s in %d out %d%s' % (c, i, o, ' DROPPED' if r in dropped else (' ADDED' if r in added else '')))
    msg = 'ROSTER %s: %d coins (%d kept, %d added: %s, %d dropped: %s)' % (a.monday, len(keep) + len(added), len(keep), len(added), nm(added), len(dropped), nm(dropped))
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
    t = tempfile.mkdtemp(prefix='roster2_'); lvd = os.path.join(t, 'live'); os.makedirs(lvd); res = []
    def row(rank, c):
        return '%s,%s,%sUSDT,%s,%s,1,s,1,2020-01-01' % (rank, c, c, c.lower(), c)
    def put(p, rs):
        open(p, 'w').write('# x\n' + HEAD + '\n' + ''.join(r + '\n' for r in rs))
    ws = weeks('20261005', '20261214')   # 11 Mondays
    # A: always top 80 (kept). B: out from week 4 on (8 out by 20261123). C: out 7 then in once then out (never 8 in a row).
    # D: new, in top 80 for the last 10 weeks (joins at 20261214, not at 20261207). E: new, rank 25 only in the last week (fast lane).
    # F: new, rank 85 kept row every week (OUT; never joins). G: in prev, empty rank every week (OUT, drops after 8).
    for k, w in enumerate(ws):
        rs = [row(1, 'A')]
        if k < 3: rs.append(row(10, 'B'))
        if k == 7: rs.append(row(50, 'C'))
        if k >= 1: rs.append(row(60, 'D'))
        if k == 10: rs.append(row(25, 'E'))
        rs.append(row(85, 'F')); rs.append(',G,GUSDT,g,G,,,,2020-01-01')
        put(os.path.join(lvd, 'ROSTER_%s.csv' % w), rs)
    def prev_for(m):
        p = os.path.join(t, 'ROSTER_%s.csv' % (dt.datetime.strptime(m, '%Y%m%d') - dt.timedelta(days=7)).strftime('%Y%m%d'))
        put(p, [row(1, 'A'), row(10, 'B'), ',C,CUSDT,c,C,,,,2020-01-01', ',G,GUSDT,g,G,,,,2020-01-01']); return p
    def run(*a):
        o = io.StringIO()
        with contextlib.redirect_stdout(o):
            rc = main(list(a))
        return rc, o.getvalue()
    out = os.path.join(t, 'out'); os.makedirs(out)
    # week 20261123 = index 7: B out weeks 3..7 = 5; G out 8 (weeks 0..7)
    rc, o = run('--prev', prev_for('20261123'), '--live-dir', lvd, '--out-dir', out, '--monday', '20261123', '--dry')
    res.append(('R1 G out 8 weeks in a row (empty rank) is dropped at 20261123; B (5 out) and C (just back in) are kept', rc == 0 and 'dropped: G)' in o and '3 kept' in o))
    rc, o = run('--prev', prev_for('20261207'), '--live-dir', lvd, '--out-dir', out, '--monday', '20261207', '--dry')
    res.append(('R2 at 20261207 B with 7 weeks out is kept (drop needs 8); D with 9 weeks in is not added (join needs 10)',
                rc == 0 and 'dropped: G)' in o and 'added: none' in o))
    rc, o = run('--prev', prev_for('20261214'), '--live-dir', lvd, '--out-dir', out, '--monday', '20261214')
    txt = open(os.path.join(out, 'ROSTER_20261214.csv')).read(); body = txt.splitlines()[1:]
    res.append(('R3 at 20261214 B is dropped after 8 weeks out; C kept: 7 out, 1 in, 3 out is never 8 in a row',
                rc == 0 and 'dropped: B G)' in o and ',C,' in txt))
    res.append(('R4 D joins after 10 weeks in a row; E joins at once on rank 25; F (rank 85 kept row) never joins',
                rc == 0 and 'added: D E,' in o and 'F,' not in ''.join(body)))
    res.append(('R5 kept rows keep text and order; added rows are the live rows of M, after them',
                body[1:] == [row(1, 'A'), ',C,CUSDT,c,C,,,,2020-01-01', row(60, 'D'), row(25, 'E')]))
    res.append(('R6 header names prev and all 11 live files by sha16, added and dropped',
                txt.startswith('# ROSTER_RULE_V2 week of 20261214') and txt.split('\n')[0].count('ROSTER_2026') == 12
                and 'added: D E; dropped: B G' in txt and s16(os.path.join(lvd, 'ROSTER_20261005.csv')) in txt))
    rc2, o2 = run('--prev', prev_for('20261214'), '--live-dir', lvd, '--out-dir', out, '--monday', '20261214')
    res.append(('R7 never written over', rc2 == 2 and 'never written over' in o2))
    os.rename(os.path.join(lvd, 'ROSTER_20261109.csv'), os.path.join(lvd, 'x'))
    rc3, o3 = run('--prev', prev_for('20261214'), '--live-dir', lvd, '--out-dir', t, '--monday', '20261214', '--dry')
    res.append(('R8 a missing live week is refused, never guessed', rc3 == 2 and 'ROSTER_20261109.csv' in o3))
    os.rename(os.path.join(lvd, 'x'), os.path.join(lvd, 'ROSTER_20261109.csv'))
    rc4, o4 = run('--prev', prev_for('20261214'), '--live-dir', lvd, '--out-dir', t, '--monday', '20261215')
    res.append(('R9 a day that is not a Monday is refused', rc4 == 2))
    rc5, o5 = run('--prev', prev_for('20261012'), '--live-dir', lvd, '--out-dir', t, '--monday', '20261012', '--since', '20261012', '--dry')
    res.append(('R10 weeks before --since are not counted: at 20261012 from 20261012 nothing drops (1 week out) and --dry writes nothing',
                rc5 == 0 and 'dropped: none' in o5 and not os.path.exists(os.path.join(t, 'ROSTER_20261012.csv'))))
    for n, k in res:
        print(('OK   ' if k else 'FAIL ') + n)
    bad = [n for n, k in res if not k]
    print('%d of %d OK' % (len(res) - len(bad), len(res)))
    return 0 if not bad else 1


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
