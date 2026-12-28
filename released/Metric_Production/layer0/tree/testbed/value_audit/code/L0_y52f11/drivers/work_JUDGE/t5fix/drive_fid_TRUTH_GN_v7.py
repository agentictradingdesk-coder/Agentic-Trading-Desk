#!/usr/bin/env python3
# drive_fid_TRUTH_GN_v7.py (JUDGE4 for the silent ARC, 8 Oct 2026, PAPER F258) = drive_fid_TRUTH_GN_v6.py (de88d279bc3bdcb7, never in force: the import
# guard refused its dynamic load, job 9961) with the same ONE change and a STATIC import: work_ARC/speed/drive_fid_TRUTH_GN_v5.py f7b51d70b8e919f6 (checked
# by its sha16, imported by name from its folder), then 20260917 taken out of the records of EDS (TRUTH_GRADE 517f12decce37e6e and TRUTH_NET
# 1f0fc793ff162ae5, each with TRUTH_PATH's 4f6094264f374dc1: the 5 Oct build), so 17 Sep reads NO_T5 as every chain day. RULED is edition 5's dict.
# Usage: as edition 5 (through drive_db2_ruled_v1.py main <this file> <sha16> RULED -- <P> <D> --run <id> [--keep <dir>] [--root <dir>])
import hashlib, os, sys
V5DIR = '${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/testbed/value_audit/code/L0_y52f11/drivers/work_ARC/speed'; V5_SHA16 = '486aecd6a5c1478f'; D17 = '20260917'
if hashlib.sha256(open(os.path.join(V5DIR, 'drive_fid_TRUTH_GN_v5.py'), 'rb').read()).hexdigest()[:16] != V5_SHA16:
    raise SystemExit('STOP: drive_fid_TRUTH_GN_v5.py is not %s' % V5_SHA16)
sys.path.insert(0, V5DIR)
import drive_fid_TRUTH_GN_v5 as M
RULED = M.RULED
WAS = dict((p, M.EDS[p][2].pop(D17, None)) for p in M.EDS)


def main():
    print('EDITION 7 OF THE TRUTH_GN DRIVER: edition 5 %s with %s taken out of the records (was %s)' % (V5_SHA16, D17, WAS), flush=True)
    return M.main()


if __name__ == '__main__':
    main()
