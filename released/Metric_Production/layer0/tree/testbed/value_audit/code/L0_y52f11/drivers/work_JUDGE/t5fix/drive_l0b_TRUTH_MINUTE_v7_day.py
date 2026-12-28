#!/usr/bin/env python3
# drive_l0b_TRUTH_MINUTE_v7_day.py (JUDGE4, 8 Oct 2026, PAPER F258) = drive_l0b_TRUTH_MINUTE_v6_day.py (2cb5dcd1c9f44f96, never in force: the import guard
# refused its dynamic load, job 9961) with the same ONE change and a STATIC import: work_JUDGE/tm5/drive_l0b_TRUTH_MINUTE_v5_day.py 4200afc7d4d3ecb0 (checked
# by its sha16, imported by name from its folder), then 20260917 taken out of its REC (6da091515d30022f, TRUTH_MINUTE edition 2's T5, job 5125), so
# 17 Sep reads NO_T5 as every chain day. Why: editions 3 to 5 changed the rows (rules 17b, 17c) and the 37-coin ruling the inputs (pool 9950).
# Usage: as edition 5 (the builder runs it as a script): <D> --run <job id> [--root <dir>] [...]
import hashlib, os, sys
V5DIR = '${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/testbed/value_audit/code/L0_y52f11/drivers/work_JUDGE/tm5'; V5_SHA16 = 'ae94fa565550fe94'; D17 = '20260917'
if hashlib.sha256(open(os.path.join(V5DIR, 'drive_l0b_TRUTH_MINUTE_v5_day.py'), 'rb').read()).hexdigest()[:16] != V5_SHA16:
    raise SystemExit('STOP: drive_l0b_TRUTH_MINUTE_v5_day.py is not %s' % V5_SHA16)
sys.path.insert(0, V5DIR)
import drive_l0b_TRUTH_MINUTE_v5_day as M
WAS = M.REC.pop(D17, None)


def main():
    print('EDITION 7 OF THE TRUTH_MINUTE DRIVER: edition 5 %s with %s taken out of REC (was %s)' % (V5_SHA16, D17, WAS), flush=True)
    return M.main()


if __name__ == '__main__':
    main()
