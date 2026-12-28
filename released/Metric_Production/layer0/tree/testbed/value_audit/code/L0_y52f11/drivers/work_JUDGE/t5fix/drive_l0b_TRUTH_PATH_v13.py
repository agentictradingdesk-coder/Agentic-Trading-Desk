#!/usr/bin/env python3
# drive_l0b_TRUTH_PATH_v13.py (JUDGE4 for the silent ARC, 8 Oct 2026, PAPER F258). EDITION 13 of TRUTH_PATH's l0b driver = edition 12 (776c23f82c7ad5ca,
# never in force: the import guard of day_build_v58 refused its dynamic load, job 9961) with the same ONE change and a STATIC import: edition 11
# (work_ARC/tp10/drive_l0b_TRUTH_PATH_v11.py d5bd0d2a37ba6fce, checked by its sha16, imported by name from its folder as v11 imports v9), then 20260917
# taken out of edition 4's REC and PREV_T5, so 17 Sep reads NO_T5 and NONE as every chain day. Why: both hashes come from the 17 Sep build of 5 Oct
# (49 coins, the first editions); the owner's 37-coin ruling of 6 Oct and the editions since make them unreachable (pool 9950, 8 Oct 12:28Z).
# Usage: as edition 11 (through drive_db2_ruled_v1.py main <this file> <sha16> RULED_FIRES -- <D> <run> <root or -> [<keep folder>])
import hashlib, os, sys
V11DIR = '${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/testbed/value_audit/code/L0_y52f11/drivers/work_ARC/tp10'; V11_SHA16 = 'df8f5679e8a385c5'; D17 = '20260917'
if hashlib.sha256(open(os.path.join(V11DIR, 'drive_l0b_TRUTH_PATH_v11.py'), 'rb').read()).hexdigest()[:16] != V11_SHA16:
    raise SystemExit('STOP: drive_l0b_TRUTH_PATH_v11.py is not %s' % V11_SHA16)
sys.path.insert(0, V11DIR)
import drive_l0b_TRUTH_PATH_v11 as V
RULED_FIRES = V.RULED_FIRES                      # the same dict object: drive_db2_ruled_v1 sets the day's ruled count on it
D4 = V.D4
WAS = (D4.REC.pop(D17, None), D4.PREV_T5.pop(D17, None))


def main():
    print('EDITION 13 OF THE DRIVER: edition 11 %s with %s taken out of REC (was %s) and PREV_T5 (was %s): the 49-coin records of 5 Oct' % (
        V11_SHA16, D17, WAS[0], WAS[1]), flush=True)
    return V.main()


if __name__ == '__main__':
    main()
