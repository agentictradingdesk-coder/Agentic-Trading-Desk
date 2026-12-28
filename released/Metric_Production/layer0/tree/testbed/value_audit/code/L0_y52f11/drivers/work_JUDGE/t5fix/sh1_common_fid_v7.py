#!/usr/bin/env python3
# sh1_common_fid_v7.py (JUDGE4 for the silent A1E, 8 Oct 2026, PAPER F258) = sh1_common_fid_v6.py (ebca7802c187add1, never in force: the import guard refused
# its dynamic load, job 9961) with the same ONE change and a STATIC import: work_A1E/sh1_common_fid_v5.py 2c33ef2a6edcd561 (checked by its sha16, imported by
# its own name from its folder, so the shape drivers' 'import sh1_common_fid_v5' finds this same module), then recorded(D) gives no record for any day, so
# 17 Sep reads NO_T5 as every chain day (v5 read work_SH1/RECORDED_T5_SHAPES_20260917.tsv for 17 Sep only: the shapes' first editions on the 5 Oct build;
# pool 9950: FileNotFoundError, the file not where v5 looks). RULED_FIRES is v5's dict (drive_db2_ruled_v1 sets it).
# Usage: in a row's argv in place of v5: drive_db2_ruled_v1.py <reg> <sha> module <this file> <sha16> RULED_FIRES <shape driver> <sha16> -- ...
import hashlib, os, sys
V5DIR = '${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/testbed/value_audit/code/L0_y52f11/drivers/work_A1E'; V5_SHA16 = '87f77e0e525861d4'
if hashlib.sha256(open(os.path.join(V5DIR, 'sh1_common_fid_v5.py'), 'rb').read()).hexdigest()[:16] != V5_SHA16:
    raise SystemExit('STOP: sh1_common_fid_v5.py is not %s' % V5_SHA16)
sys.path.insert(0, V5DIR)
import sh1_common_fid_v5 as C
RULED_FIRES = C.RULED_FIRES


def _no_record(D):
    return {}


C.recorded = _no_record
print('SH1 COMMON EDITION 7: v5 %s with recorded() giving no record (17 Sep reads NO_T5)' % V5_SHA16, flush=True)
