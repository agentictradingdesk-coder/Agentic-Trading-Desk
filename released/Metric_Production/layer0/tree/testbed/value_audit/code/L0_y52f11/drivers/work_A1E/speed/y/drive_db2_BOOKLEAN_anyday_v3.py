# drive_db2_BOOKLEAN_anyday_v3.py (A1E for the JUDGE, 7 Oct 2026, PAPER F258; SPEED spE, FOR A1E 11:41:44Z). DRAFT. = work_ARC/im_ed/drivers/
# drive_db2_BOOKLEAN_anyday_v2.py 155c158c42bd9ef6 with ONLY: with no recorded hash ('-') day() runs ONCE (v2 ran it twice and compared the
# hashes: 35.1 s each on 21 Jul r7); '--full' after the argv puts the second run back (an install proof). EDITION 2 FOLLOWS.
# drive_db2_BOOKLEAN_anyday_v2.py (ARC for the JUDGE, 6 Oct 2026, board im; FOR ARC 20:08:44Z (2) (3), 21:01:05Z (2), FOR ALL 21:41:50Z) =
# work_DB2/drivers_v3/drive_db2_BOOKLEAN_anyday_v1.py 2f492d0bf1a1d95a with ONLY: the edition prod_BOOKLEAN_v4.py (v2 on its core v3: D2 and Y1
# through code/edition_loader_v1.py); Y1 (its fire list) through the same loader, never prod_Y1_v3 by name; the digest computed here by the
# same lines as prove_BOOKLEAN_v1.digest (that prover loads prod_BOOKLEAN_v1, whose Y1 v3 pin the import guard stops). EDITION 1 FOLLOWS.
# drive_db2_BOOKLEAN_anyday_v1.py (DB2, the JUDGE lane, 5 Oct 2026, PAPER F258): FID's drive_fid_BOOKLEAN_v1.py (b3c641124f78e2d7) for ANY day:
# a recorded T5 of '-' is none (NO_T5: day() twice, the same hash or it stops before writing); the import folders named in full; written
# by work_DB2/gen_drivers_db2_v3.py (named replacements R1 to R3). FID's header follows.
# drive_fid_BOOKLEAN_v1.py (FID, the JUDGE lane, 5 Oct 2026): P2A's drive_l0b_BOOKLEAN_v1.py (d8fcf0a8ed246e99) with edition 2 (prod_BOOKLEAN_v2:
# the fire id form, rule 9), the rows written through its l0b() (checked equal to edition 1's conversion but the fid), a run id and a root
# (argv 4 and 5, '-' the l0b root). Nothing else changed. P2A's header follows.
# drive_l0b_BOOKLEAN_v1.py (P2A, the JUDGE lane, 5 Oct 2026). PAPER F258. One l0b day of BOOKLEAN edition 1 (prod_BOOKLEAN_v1.py 6a93bf47336a2b71,
# CARD_BOOKLEAN_V2), as its T5 ran it (prove_BOOKLEAN_v1.py --t3 <D> --packs <folder>: out, man = B.day(D, packs=<folder>); hashed
# prove_BOOKLEAN_v1.digest(out, man)). KEYS: the row is (who 'E:<fid>', as_of_us = the fire's t, ...), one per engine CUSUM EXHAUSTION fire of D;
# written as (the fire's coin, as_of_us, ...), the coin from Y1's own fire list on the same packs (prod_Y1_v3.fires, the rule the producer
# reads its fires by); each who's coin, t and side in work_P2A/FIDMAP_BOOKLEAN_<D>.tsv (a new file). The form of drive_l0b_Y2_v3.py.
# python3 drive_l0b_BOOKLEAN_v1.py <D> <the T5 hash recorded in the card> <packs folder, this job's own: links read only>
import os, sys, time
CODE = '${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/testbed/value_audit/code/L0_y52f11/value_audit/code'
WORK = '${DATA_DRIVE}/volat_year_20250910/work/work_A1E/speed/y'   # L0_v1: the data stays on the WDBLACK (this was the file's own folder)
FID = '${DATA_DRIVE}/judge_scratch/work_FID'; P2A = '${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/testbed/value_audit/code/L0_y52f11/drivers/work_P2A'
sys.path.insert(0, CODE); sys.path.insert(1, FID); sys.path.insert(2, P2A)
P_NAME = 'BOOKLEAN'; EDITION = CODE + '/prod_BOOKLEAN_v4.py'


def digest(out, man):
    """prove_BOOKLEAN_v1.digest, the same lines"""
    import hashlib
    h = hashlib.sha256(man.encode())
    for name in sorted(out):
        h.update(repr((name, out[name])).encode())
    return h.hexdigest()[:16]


def main():
    D, rec, pk, RUN, ROOT = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4], sys.argv[5]; ROOT = None if ROOT == '-' else ROOT
    import prod_BOOKLEAN_v4 as B, paths_v1 as PT
    import edition_loader_v1 as EL
    Y1 = EL.load('Y1')
    PV = sys.modules[__name__]                                                             # digest() here, prove_BOOKLEAN_v1's lines
    import p2a_common_v1 as AC
    if not os.path.isdir(pk):
        sys.exit('STOP: no packs folder %s' % pk)
    t0 = time.time(); out, man = B.day(D, packs=pk); s = round(time.time() - t0, 1)
    h = PV.digest(out, man)
    print('DAY %s %s: %d rows, %d names in %.1f s' % (P_NAME, D, sum(len(v) for v in out.values()), len(out), s), flush=True)
    if rec == '-' and '--full' not in sys.argv:
        rec = None
        print('T5 %s %s: no recorded hash (NO_T5): day() once (v3: the second run only with --full)' % (P_NAME, D), flush=True)
    elif rec == '-':
        rec = None; o2, m2 = B.day(D, packs=pk); h2 = PV.digest(o2, m2); del o2, m2
        print('T5 %s %s: no recorded hash (NO_T5): day() twice: %s and %s: %s' % (P_NAME, D, h, h2, 'SAME' if h == h2 else 'DIFFERENT'), flush=True)
        if h != h2:
            sys.exit('STOP: day() twice differs; nothing written')
    else:
        print('T5 %s %s: computed %s recorded %s: %s' % (P_NAME, D, h, rec, 'EQUAL' if h == rec else 'DIFFERENT'), flush=True)
        if h != rec:
            sys.exit('STOP: the day differs from its T5 hash; nothing written')
    rd = Y1.RF.FireListReader(for_root=PT.FOR, packs=os.path.join(pk, 'fire_list_v1'))
    F = Y1.fires(rd, D); m = {}; fm = []
    for who, c, t, side, card in F:
        if who[2:].split('_')[0] != c:
            sys.exit('STOP: %s is of coin %s in the list' % (who, c))
        m[who] = c; fm.append(dict(fid=who, coin=c, e=t, side=side))
    w0, nf, nm = AC.by_coin_map(out, m); w = B.l0b(out, m)
    same = all(len(w[n]) == len(w0[n]) and all(a[:6] == b[:6] and (b[6] if b[6] else '') + (',' if b[6] else '') + 'fid=' + (x[0][2:]) == a[6] for a, b, x in zip(w[n], w0[n], out[n])) for n in out)
    print('FID FORM %s %s: the rows of edition 2\'s l0b() are edition 1\'s conversion with fid=<the who less E:> after the flags: %s' % (P_NAME, D, 'YES' if same else 'NO'), flush=True)
    if not same:
        sys.exit('STOP: the fid form')
    print('KEYS %s %s: %d engine fires of D in the list; %d rows to their coin, %d MARKET rows' % (P_NAME, D, len(F), nf, nm), flush=True)
    AC.write_fidmap(os.path.join(WORK, 'FIDMAP_%s_%s_%s.tsv' % (P_NAME, D, RUN)), fm)
    from l0b_write_v1 import write_day_file
    info = write_day_file(D, P_NAME, EDITION, w, seconds=s, t5_hash=h, t5_recorded=rec, root=ROOT)
    print(info, flush=True)


if __name__ == '__main__':
    main()
