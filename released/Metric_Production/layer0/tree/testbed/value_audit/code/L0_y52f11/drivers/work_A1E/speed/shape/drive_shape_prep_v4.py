# drive_shape_prep_v4.py (A1E for the JUDGE, 7 Oct 2026 16:5xZ) = drive_shape_prep_v3.py d30ad888957d834d on shape_speed_v4.
# drive_shape_prep_v3.py (A1E for the JUDGE, 7 Oct 2026 16:4xZ) = drive_shape_prep_v2.py 3ad532348d423d7d on shape_speed_v3 (a day already in the cache with the same bytes is kept, never a stop by itself).
# drive_shape_prep_v2.py (A1E for the JUDGE, 7 Oct 2026, PAPER F258; SPEED, FOR A1E 13:23:53Z (1)) = drive_shape_prep_v1.py b3ab172ae749f387 on
# shape_speed_v2 (prep() also keeps LEVELS's A1 cache entry of each day it computes). An optional 5th argument names LEVELS's cache folder
# (a test); without it, work_LV4/cache_a1 (LEVELS's driver's).
# Usage (inside a runner job, through drive_db2_ruled_v1.py module sh1_common_fid_v5): <D> <job id> <cache folder> [workers] [LEVELS cache]
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

if __name__ == '__main__':
    import shape_speed_v4 as S
    a = sys.argv[1:]
    S.prep(a[0], a[1], a[2], workers=int(a[3]) if len(a) > 3 else 4, lv_cache=a[4] if len(a) > 4 else None)
