"""drive_day_Y1_v8.py (= drive_day_Y1_v7.py 4c6adb7b9919e39f with ONLY: the edition written in the banner is the in-force Y1 as the loader gives it (prod_Y1_v4 today, prod_Y1_v5 once installed), no name in the driver; the pickles were made by that same loader). drive_day_Y1_v7.py (= drive_day_Y1_v6.py a835fec1e65154f0 with ONLY the in-force check by the file's name and sha16, not its path). drive_day_Y1_v6.py (A1E for the JUDGE, 7 Oct 2026, PAPER F258; SPEED spE). DRAFT. = work_DB2/drivers_opt/drive_day_Y1_v5.py
(71b6f277a16bcb74) with ONE change: Y1's day rows and manifest of D are read from PREP_Y1V2_D's pickles (<PK>/Y1.pkl = (rows, manifest) of the
in-force Y1's day(D); <PK>/FIRES.pkl = its fires and positions), not computed again (the member read every book of the fire coins for 81.5 s
at 0.37 core on 21 Jul r7, the same day() PREP_Y1V2_D runs); the who -> coin map from the same pickle's lists. The T5 hash, the prints, the
written rows and the writer are v5's. Needs PREP_Y1V2_D. python3 drive_day_Y1_v6.py <D> <PREP_Y1V2_D's folder rows_Y1v2_<D>>"""
import os, pickle, sys, time
CODE = '${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/testbed/value_audit/code/L0_y52f11/value_audit/code'
sys.path.insert(0, CODE)
P_NAME = 'Y1'
REC = {'20260917': 'd7cee1dc0c4c7aac', '20260720': '6cb951b6519b2232'}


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
    D, PK = sys.argv[1], sys.argv[2]; rec = REC.get(D)
    import prove_Y1_v8 as PV, paths_v1 as PT, edition_loader_v1 as EL
    EDITION = os.path.abspath(EL.path('Y1'))                                                  # v8: the in-force Y1 as the loader gives it (edition 4 or 5)
    t0 = time.time()
    with open(os.path.join(PK, 'Y1.pkl'), 'rb') as f:
        out, man = pickle.load(f)
    with open(os.path.join(PK, 'FIRES.pkl'), 'rb') as f:
        F, FP, fman = pickle.load(f)
    s = round(time.time() - t0, 1); h = PV.digest(out, man)
    print('DAY %s %s: %d rows, %d names in %.1f s (PREP_Y1V2_D\'s pickles %s)' % (P_NAME, D, sum(len(v) for v in out.values()), len(out), s, PK), flush=True)
    print('T5 %s %s: computed %s recorded %s: %s' % (P_NAME, D, h, rec, 'NO_T5' if not rec else ('EQUAL' if h == rec else 'DIFFERENT')), flush=True)
    print('ROSTER %s %s: %s' % (P_NAME, D, roster_line(PT, (D,))), flush=True)
    if rec and h != rec:
        print('T5 %s %s: DIFFERENT from the recorded hash: printed beside, not a stop (edition 5): written as NO_T5' % (P_NAME, D), flush=True)
    rec = rec if (rec and h == rec) else None
    m = {}
    for who, c, t, side, card in F + FP:
        if who in m and m[who] != c:
            sys.exit('STOP: %s names two coins' % who)
        m[who] = c
    w = {n: [(m[str(r[0])],) + tuple(r[1:]) for r in rows] for n, rows in out.items()}
    from l0b_write_v1 import write_day_file
    print(write_day_file(D, P_NAME, EDITION, w, seconds=s, t5_hash=h, t5_recorded=rec), flush=True)


if __name__ == '__main__':
    main()
