#!/usr/bin/env python3
"""hist_keep_v1.py (UI seat, 3 Nov 2026; V2.43: the nightly move runs inside code/u2_livehist.py (u2_readers/live_hist.move_old); this tool stays a look and a manual move; why: team/RESEARCH/plans/PLAN_UI_HIST_KEEP_20261103.md): what the UI's chart history
(U2_LIVE_HIST, code/u2_livehist.py) holds and what a cleanup would clear. Default: a dry run that lists every day folder, its size and KEEP or CLEAR. It never
deletes; --move (refused unless --yes-owner names the board line of his yes) moves each CLEAR day folder whole to <hist>/_old/ (mv, never overwrite).
USE: python3 -B hist_keep_v1.py <hist folder> [--keep-days 2] [--today YYYYMMDD] [--move --yes-owner <utc of his message>]"""
import argparse, datetime, os, sys


def size(p):
    n = 0
    for r, _, fs in os.walk(p):
        n += sum(os.path.getsize(os.path.join(r, f)) for f in fs)
    return n


def plan(hist, keep_days, today):
    days = sorted(n[4:] for n in os.listdir(hist) if n.startswith('day=') and len(n) == 12 and n[4:].isdigit())
    t = datetime.date(int(today[:4]), int(today[4:6]), int(today[6:]))
    out = []
    for d in days:
        age = (t - datetime.date(int(d[:4]), int(d[4:6]), int(d[6:]))).days
        out.append((d, size(os.path.join(hist, 'day=' + d)), 'KEEP' if age < keep_days else 'CLEAR'))
    return out


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument('hist'); ap.add_argument('--keep-days', type=int, default=2); ap.add_argument('--today')
    ap.add_argument('--move', action='store_true'); ap.add_argument('--yes-owner')
    a = ap.parse_args(argv)
    today = a.today or datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%d')
    rows = plan(a.hist, a.keep_days, today)
    for d, n, w in rows:
        print('%s day=%s %.2f GB' % (w, d, n / 1e9))
    clear = [r for r in rows if r[2] == 'CLEAR']
    print('PLAN: keep %d day(s) %.2f GB, clear %d day(s) %.2f GB (today %s, keep %d days)' % (len(rows) - len(clear), sum(r[1] for r in rows if r[2] == 'KEEP') / 1e9,
                                                                                         len(clear), sum(r[1] for r in clear) / 1e9, today, a.keep_days))
    if not a.move:
        print('DRY RUN: nothing moved'); return 0
    if not a.yes_owner:
        print('REFUSED NO_OWNER_YES: --move needs --yes-owner <the UTC of his yes on the board>'); return 2
    old = os.path.join(a.hist, '_old'); os.makedirs(old, exist_ok=True)
    for d, _, _ in clear:
        src, dst = os.path.join(a.hist, 'day=' + d), os.path.join(old, 'day=' + d)
        if os.path.exists(dst):
            print('REFUSED EXISTS %s' % dst); return 2
        os.rename(src, dst); print('moved %s -> %s (the owner %s)' % (src, dst, a.yes_owner))
    return 0


if __name__ == '__main__':
    sys.exit(main())
