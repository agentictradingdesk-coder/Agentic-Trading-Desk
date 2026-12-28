# drive_shape_speed_PCTL24H_v1.py (A1E for the JUDGE, 7 Oct 2026, PAPER F258; SPEED spE). DRAFT. = work_A1E/drive_sh2_SHAPE_PCTL24H_v4.py with the
# common part shape_speed_v1 (sh2_common_v4 on THE SHAPE CACHE of PREP_SHAPE, no P4 second run, P5 on the fire rows and the first coin).
# Usage (inside a runner job, through drive_db2_ruled_v1.py module sh1_common_fid_v5): <D> <job id> <root or -> --cache <folder> [--full] [--old <file>]
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
KIND = 'PCTL24H'

if __name__ == '__main__':
    import shape_speed_v1 as S
    a = sys.argv[1:]
    old = a[a.index('--old') + 1] if '--old' in a else None
    cache = a[a.index('--cache') + 1] if '--cache' in a else None
    S.main(KIND, a[0], a[1], root=None if a[2] == '-' else a[2], old=old, cache=cache, full='--full' in a)
