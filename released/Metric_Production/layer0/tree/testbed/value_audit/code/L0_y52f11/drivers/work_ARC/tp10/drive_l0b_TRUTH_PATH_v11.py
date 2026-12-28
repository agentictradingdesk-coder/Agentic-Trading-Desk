#!/usr/bin/env python3
# drive_l0b_TRUTH_PATH_v11.py (ARC for the JUDGE, 7 Oct 2026, PAPER F258; FOR ARC 16:17:22Z). EDITION 11 of TRUTH_PATH's l0b driver = edition 10
# (work_ARC/tp10/drive_l0b_TRUTH_PATH_v10.py 7ab643d7223532bb: v9 + 20 Jul recorded b3a0e087d71daeed) with ONE more change: the edition the
# file names (banner and manifest) is the producer edition IN FORCE, code/prod_TRUTH_PATH_v5.py 6fce73b298e7facf (its day() computes the rows,
# edition 4's l0b() writes them, as v5 imports v4), not edition 4's EDITION constant (prod_TRUTH_PATH_v4.py): the builder (day_build_v53 run15,
# line 1594) passes a member only when its manifest's edition is the row's edition; test pool 9274 had VERDICT EQUAL and rc 5 for that alone
# (manifest edition prod_TRUTH_PATH_v4.py, row prod_TRUTH_PATH_v5.py). Rows unchanged. Edition 10 follows.
# drive_l0b_TRUTH_PATH_v10.py (ARC for the JUDGE, 7 Oct 2026, PAPER F258; FOR ARC 16:11:59Z, the last GO item of 20 Jul r10). EDITION 10 of
# TRUTH_PATH's l0b driver = edition 9 (work_ARC/speed/tp5/drive_l0b_TRUTH_PATH_v9.py 9ffbadd286bf6d86, imported whole, untouched, checked by
# its sha16) with ONLY 20 Jul's digest recorded: b3a0e087d71daeed for 20260720 (REC), the hash edition 2 built that day (PREV_T5 holds it
# already) and the one edition 5 computes on the fixed raw copy (test pool 9267: 'T5 AGAINST THE EDITION 2 BUILD 20260720: computed
# b3a0e087d71daeed, edition 2 built b3a0e087d71daeed: EQUAL'), so the verdict is EQUAL, not NO_T5 (rc 5 in the pool), the same way edition 5
# recorded 21 Jul (81477c2623433142). Producer edition 5 and every rule unchanged.
# Usage: as edition 9 (through drive_db2_ruled_v1.py main <this file> <sha16> RULED_FIRES -- <D> <run> <root or -> [<keep folder>])
import hashlib, os, sys
TP5DIR = '${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/testbed/value_audit/code/L0_y52f11/drivers/work_ARC/speed/tp5'; V9_SHA16 = '2630fecf53cab8a7'; D20 = '20260720'; H20 = 'b3a0e087d71daeed'
sys.path.insert(0, TP5DIR)
import drive_l0b_TRUTH_PATH_v9 as V9
if hashlib.sha256(open(V9.__file__, 'rb').read()).hexdigest()[:16] != V9_SHA16:
    raise SystemExit('STOP: %s is not the proven drive_l0b_TRUTH_PATH_v9.py %s' % (V9.__file__, V9_SHA16))
RULED_FIRES = V9.RULED_FIRES                     # the same dict: drive_db2_ruled_v1 sets the day's ruled count on it
D4 = V9.D5.D4
if D4.PREV_T5.get(D20) != H20:
    raise SystemExit('STOP: edition 4 holds %s as the edition 2 build of %s, not %s' % (D4.PREV_T5.get(D20), D20, H20))
if D4.REC.get(D20) not in (None, H20):
    raise SystemExit('STOP: %s already recorded as %s' % (D20, D4.REC.get(D20)))
D4.REC[D20] = H20
TP5_SHA16 = '6fce73b298e7facf'                     # edition 11: the file names the producer edition in force
_E5 = os.path.join(D4.CODE, 'prod_TRUTH_PATH_v5.py')
if hashlib.sha256(open(_E5, 'rb').read()).hexdigest()[:16] != TP5_SHA16:
    raise SystemExit('STOP: %s is not prod_TRUTH_PATH_v5.py %s' % (_E5, TP5_SHA16))
D4.EDITION = _E5


def main():
    print('EDITION 11 OF THE DRIVER: edition 9 %s with %s recorded %s (the edition 2 build, held in PREV_T5), the file naming %s %s' % (V9_SHA16, D20, H20, os.path.basename(D4.EDITION), TP5_SHA16), flush=True)
    return V9.main()


if __name__ == '__main__':
    main()
