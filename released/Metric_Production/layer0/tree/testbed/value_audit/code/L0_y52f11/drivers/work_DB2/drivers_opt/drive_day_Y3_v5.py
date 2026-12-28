"""drive_day_Y3_v5.py (DB2 for the JUDGE, 6 Oct 2026; FOR DB2 17:09:32Z, E1R 17:02:35Z). PAPER F258. EDITION 5 of WIN's
work_WIN/drive_day_Y3_v4.py (2d4d906bc4abf018) with ONE change: the recorded T5 (Y3 of 20260917 and 20260720) is PRINTED BESIDE,
never a stop (it was made on the roster of its own run; a day on a new roster, the 37 coins of work_BLD/root_phase1, gives another
hash); the writer's t5_recorded is the recorded hash only when EQUAL (verdict EQUAL), else none (NO_T5); the roster files the day
reads are printed with their sha16 and count of coins. Every other line is edition 4's. Edition 4's text follows.
drive_day_Y3_v4.py (WIN, the JUDGE lane, 5 Oct 2026). PAPER F258. ONE driver for ANY day D of Y3 edition 4 (prod_Y3_v4.py 452c4814f13533da,
CARD_Y3_V9), for DB2's one day job (board 4c) and any day: python3 drive_day_Y3_v4.py <YYYYMMDD>. out, man = Y.day(D) with the fire list packs
of VOLAT_PACKS (the reader's default: <VOLAT_PACKS>/fire_list_v1; set by the job); hashed prove_Y3_v4.digest(out, man); the T5 recorded for
20260917 (f80e73cad5c59eeb) and 20260720 (ff9d80fe15e38a0c) is checked (a difference stops it, nothing written), any other day is NO_T5.
The fire rows (keyed by fid) are written as (the fire's coin, ...) with fid=<fid> in their flags (the producer's own), the minute rows as MARKET;
through l0b_write_v1.write_day_file only, with no root (the caller's job routes the writer). No side file. Reads: the engine layer2_fires of
D-1 and D, the week's roster."""
import os, sys, time
CODE = '${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/testbed/value_audit/code/L0_y52f11/value_audit/code'
sys.path.insert(0, CODE)
P_NAME = 'Y3'; EDITION = CODE + '/prod_Y3_v4.py'
REC = {'20260917': 'f80e73cad5c59eeb', '20260720': 'ff9d80fe15e38a0c'}


def roster_line(PT, days):
    """edition 5: the roster files the day reads (the week of each day), each with its sha16 and its count of coins"""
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
    D = sys.argv[1]; rec = REC.get(D)
    import prod_Y3_v4 as Y, prove_Y3_v4 as PV, paths_v1 as PT
    t0 = time.time(); out, man = Y.day(D); s = round(time.time() - t0, 1); h = PV.digest(out, man)
    print('DAY %s %s: %d rows, %d names in %.1f s; VOLAT_PACKS %s' % (P_NAME, D, sum(len(v) for v in out.values()), len(out), s, os.environ.get('VOLAT_PACKS')), flush=True)
    print('T5 %s %s: computed %s recorded %s: %s' % (P_NAME, D, h, rec, 'NO_T5' if not rec else ('EQUAL' if h == rec else 'DIFFERENT')), flush=True)
    print('ROSTER %s %s: %s' % (P_NAME, D, roster_line(PT, (D,))), flush=True)
    if rec and h != rec:
        print('T5 %s %s: DIFFERENT from the recorded hash: printed beside, not a stop (edition 5): written as NO_T5' % (P_NAME, D), flush=True)
    rec = rec if (rec and h == rec) else None                                                # edition 5: t5_recorded only when EQUAL
    rd, L = Y.lists(D, PT.FOR, None, None); R = L['E']; d0 = Y.RD.d0_us(D)
    m = {str(R.fid[i]): str(R.fc[i]) for i in range(len(R.ft)) if d0 <= R.ft[i] < d0 + 86400 * 1000000}
    w = {}
    for n, rows in out.items():
        w[n] = [r if r[0] == 'MARKET' else (m[str(r[0])],) + tuple(r[1:]) for r in rows]   # KeyError: a row of no fire of the list
    from l0b_write_v1 import write_day_file
    print(write_day_file(D, P_NAME, EDITION, w, seconds=s, t5_hash=h, t5_recorded=rec), flush=True)


if __name__ == '__main__':
    main()
