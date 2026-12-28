"""drive_day_Y2_v7.py (A1E for the JUDGE, 7 Oct 2026, PAPER F258; SPEED spE). DRAFT. = work_HCK2/drivers/drive_day_Y2_v6.py
(d2881b8028b3a749) with ONE change: Y1's day rows of D-1 and D are read from the pickles of PREP_Y1V2_DM1 and PREP_Y1V2_D (Y1.pkl: the
in-force Y1's day() of that day), not computed again (117.8 s of the member's 119.4 s on 21 Jul r7); the fire list of D (who -> coin) from
D's FIRES.pkl (Y1.fires, as v6 read it). Y2 day(), the T5 hash, the prints, the written rows and the writer are v6's.
Needs PREP_Y1V2_D and PREP_Y1V2_DM1. python3 drive_day_Y2_v7.py <D> <rows_Y1v2_<D> folder> <rows_Y1v2_<D-1> folder>"""
import os, pickle, sys, time
CODE = '${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/testbed/value_audit/code/L0_y52f11/value_audit/code'
sys.path.insert(0, CODE)
P_NAME = 'Y2'
REC = {'20260917': 'cd30f9a4c4095411', '20260720': '8ce6d2965d58254b'}


def roster_line(PT, days):
    import datetime, hashlib
    out = []
    for d in days:
        x = datetime.date(int(d[:4]), int(d[4:6]), int(d[6:])); m = (x - datetime.timedelta(days=x.weekday())).strftime('%Y%m%d')
        p = os.path.join(PT.FOR, 'knowledge', 'roster', 'ROSTER_%s.csv' % m)
        if not os.path.exists(p):
            out.append('%s missing' % p); continue
        b = open(p, 'rb').read(); n = max(0, len([l for l in b.decode('utf-8', 'replace').splitlines() if l.strip() and not l.startswith('#')]) - 1)
        out.append('%s %s (%d coins)' % (p, hashlib.sha256(b).hexdigest()[:16], n))
    return '; '.join(out)


def main():
    D, PKD, PKM = sys.argv[1], sys.argv[2], sys.argv[3]; rec = REC.get(D)
    import edition_loader_v1 as EL, prove_Y2_v8 as PV, paths_v1 as PT
    Y = EL.load('Y2'); Y1 = EL.load('Y1'); EDITION = os.path.abspath(Y.__file__)
    Dp = Y.shift(D, -1)
    t0 = time.time(); Yr = {}
    for d, pk in ((Dp, PKM), (D, PKD)):
        if not os.path.basename(pk.rstrip('/')).startswith('rows_Y1v2_%s' % d):
            sys.exit('STOP: %s is not the pickles of %s' % (pk, d))
        with open(os.path.join(pk, 'Y1.pkl'), 'rb') as f:
            Yr[d] = pickle.load(f)[0]
    with open(os.path.join(PKD, 'FIRES.pkl'), 'rb') as f:
        F, FP, fman = pickle.load(f)
    ty = time.time() - t0
    out, man = Y.day(D, inputs={'Y1': Yr}); s = round(time.time() - t0, 1); h = PV.digest(out, man)
    print('DAY %s %s: %d rows, %d names; Y1 day(%s) and day(%s) from the pickles %.1f s; together %.1f s' % (
        P_NAME, D, sum(len(v) for v in out.values()), len(out), Dp, D, ty, s), flush=True)
    print('T5 %s %s: computed %s recorded %s: %s' % (P_NAME, D, h, rec, 'NO_T5' if not rec else ('EQUAL' if h == rec else 'DIFFERENT')), flush=True)
    print('ROSTER %s %s: %s' % (P_NAME, D, roster_line(PT, (Dp, D))), flush=True)
    if rec and h != rec:
        print('T5 %s %s: DIFFERENT from the recorded hash: printed beside, not a stop (edition 5): written as NO_T5' % (P_NAME, D), flush=True)
    rec = rec if (rec and h == rec) else None
    m = {}
    for who, c, t, side, card in F:
        if who[2:].split('_')[0] != c:
            sys.exit('STOP: %s is of coin %s in the list' % (who, c))
        m[who] = c
    w = {n: [(m[str(r[0])],) + tuple(r[1:]) for r in rows] for n, rows in out.items()}
    from l0b_write_v1 import write_day_file
    print(write_day_file(D, P_NAME, EDITION, w, seconds=s, t5_hash=h, t5_recorded=rec), flush=True)


if __name__ == '__main__':
    main()
