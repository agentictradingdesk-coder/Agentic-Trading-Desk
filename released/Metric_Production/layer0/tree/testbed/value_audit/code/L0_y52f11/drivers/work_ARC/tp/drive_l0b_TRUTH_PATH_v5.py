#!/usr/bin/env python3
# drive_l0b_TRUTH_PATH_v5.py (ARC for the JUDGE, 7 Oct 2026; FOR ARC 11:00:02Z (B)). PAPER F258. EDITION 5 of TRUTH_PATH's l0b driver =
# edition 4 (work_TP3/drive_l0b_TRUTH_PATH_v4.py 01fc4d4e6d850983, imported whole, untouched, checked by its sha16) with ONLY the 21 Jul
# digest: 81477c2623433142 recorded for 20260721 (REC) and taken as the build it is checked against (PREV_T5), in place of edition 2's
# 04f67715a7632e11. Why: OP (in the 21 Jul engine fire list, 67 of 2,337 rows, off the 37-coin roster) had no book_ticker pack when TP3's
# job 8377 recorded 04f67715a7632e11 (the raw files arrived 6 Oct 17:43Z, the pack packs_l0b/book_ticker_v2/OPUSDT/20260721.npz
# 78dfad4b6d30c754 at 21:56Z); producer edition 4 and every rule unchanged; the other days' digests as edition 4.
# Usage (inside a runner job, from code/, or through drive_db2_ruled_v1.py main <this file> <sha16> RULED_FIRES -- <D> <run> <root or ->):
#   python3 drive_l0b_TRUTH_PATH_v5.py <YYYYMMDD> <run id> <root or ->
import hashlib, os, sys
TP3 = '${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/testbed/value_audit/code/L0_y52f11/drivers/work_TP3'; V4_SHA16 = 'a7bfc82b41d22186'; D21 = '20260721'; H21 = '81477c2623433142'
sys.path.insert(0, TP3)
import drive_l0b_TRUTH_PATH_v4 as D4
if hashlib.sha256(open(D4.__file__, 'rb').read()).hexdigest()[:16] != V4_SHA16:
    raise SystemExit('STOP: %s is not the proven drive_l0b_TRUTH_PATH_v4.py %s' % (D4.__file__, V4_SHA16))
RULED_FIRES = D4.RULED_FIRES                     # the same dict: drive_db2_ruled_v1 sets the day's ruled count on it
D4.REC[D21] = H21
D4.PREV_T5[D21] = H21


def main():
    print('EDITION 5 OF THE DRIVER: drive_l0b_TRUTH_PATH_v4 %s with %s recorded %s (edition 2 build 04f67715a7632e11 replaced)' % (V4_SHA16, D21, H21), flush=True)
    return D4.main()


if __name__ == '__main__':
    main()
