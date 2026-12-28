#!/usr/bin/env python3
# drive_l0b_TRUTH_PATH_v9.py (ARC for the JUDGE, 7 Oct 2026, board spA: TRUTH_PATH edition 5, the Book lean). PAPER F258. EDITION 9 of
# TRUTH_PATH's l0b driver = work_ARC/tp/drive_l0b_TRUTH_PATH_v5.py d290ea7c182b0d94 (imported whole, untouched, checked by its sha16) with
# the keep of edition 6 (work_ARC/speed/drive_l0b_TRUTH_PATH_v6.py 10abafd60577084f) and the day() of the producer EDITION 5
# (prod_TRUTH_PATH_v5.py 6fce73b298e7facf, checked by its sha16: edition 1's steps on LeanBook) in place of prod_TRUTH_PATH_v1.day, which
# the chain calls by name; ONE change from edition 6's keep: the keep is named by the sha16 of the TRUTH_PATH edition IN FORCE as its
# readers find it (drive_fid_TRUTH_GN_v5: TPKEEP_<D>_<sha16 of EL.load('TRUTH_PATH').__file__>, field tp4_sha16 the same sha16), so with
# edition 5 in force: TPKEEP_<D>_6fce73b298e7facf. Its rows are edition 4's rows byte for byte (job 8994). (Draft edition 8,
# 8ab5c65545496ef7, named the keep by prod_TRUTH_PATH_v4's sha16 as edition 6 does: its readers would not find it once edition 5 is in force.)
# Usage: python3 drive_l0b_TRUTH_PATH_v9.py <YYYYMMDD> <run id> <root or -> [<keep folder>]
import gzip, hashlib, os, pickle, sys
TPV5 = '${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/testbed/value_audit/code/L0_y52f11/drivers/work_ARC/tp'; V5_SHA16 = '86db1244de43b457'; TP5_SHA16 = '6fce73b298e7facf'
sys.path.insert(0, TPV5)
import drive_l0b_TRUTH_PATH_v5 as D5
if hashlib.sha256(open(D5.__file__, 'rb').read()).hexdigest()[:16] != V5_SHA16:
    raise SystemExit('STOP: %s is not the proven drive_l0b_TRUTH_PATH_v5.py %s' % (D5.__file__, V5_SHA16))
RULED_FIRES = D5.RULED_FIRES                     # the same dict: drive_db2_ruled_v1 sets the day's ruled count on it
CALLS = []


def main():
    import prod_TRUTH_PATH_v1 as TP1, prod_TRUTH_PATH_v5 as TP5, prove_TRUTH_PATH_v5 as PV5, edition_loader_v1 as EL
    s5 = hashlib.sha256(open(TP5.__file__, 'rb').read()).hexdigest()[:16]
    if s5 != TP5_SHA16:
        raise SystemExit('STOP: %s is %s, not the proven prod_TRUTH_PATH_v5.py %s' % (TP5.__file__, s5, TP5_SHA16))
    keep = sys.argv[4] if len(sys.argv) > 4 and sys.argv[4] not in ('-', '') else None
    print('TRUTH_PATH EDITION 5 day(): %s %s (LeanBook) in place of prod_TRUTH_PATH_v1.day' % (TP5.__file__, s5), flush=True)
    _day = TP1.day

    def day(D, fires, **kw):
        out, man = TP5.day(D, fires, **kw); CALLS.append((fires, out, man)); return out, man
    TP1.day = day
    try:
        r = D5.main()
    finally:
        TP1.day = _day
    if keep:
        D = sys.argv[1]; inf = EL.path('TRUTH_PATH'); si = hashlib.sha256(open(inf, 'rb').read()).hexdigest()[:16]
        os.makedirs(keep, exist_ok=True); p = os.path.join(keep, 'TPKEEP_%s_%s.pkl.gz' % (D, si))
        calls = [dict(fires=f, fids=[F['fid'] for F in f['rows']], out=o, man=m, digest=PV5.digest(o)) for f, o, m in CALLS]
        with gzip.open(p, 'xb', compresslevel=1) as fh:
            pickle.dump(dict(D=D, tp4=os.path.basename(inf), tp4_sha16=si, driver='drive_l0b_TRUTH_PATH_v9.py', day_edition='prod_TRUTH_PATH_v5.py',
                             day_edition_sha16=s5, calls=calls), fh, protocol=4)
        print('TPKEEP %s: %s sha16 %s (the edition in force %s %s); %d calls: %s' % (D, p, hashlib.sha256(open(p, 'rb').read()).hexdigest()[:16],
              os.path.basename(inf), si, len(calls), '; '.join('%d fires digest %s' % (len(c['fids']), c['digest']) for c in calls)), flush=True)
    return r


if __name__ == '__main__':
    main()
