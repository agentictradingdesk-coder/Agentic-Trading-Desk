#!/usr/bin/env python3
# prep_db2_lvfill_v18.py (ARCH for the owner, 11 Oct 2026, PAPER F258): = prep_db2_lvfill_v17.py 2760d5cef6c254d0 with ONE change, the lines  # LVF18
# marked LVF18_CHANGED: the fill program is fill_LV5_v17.py (E1's check with the inner workers) BESIDE this driver, for FILL and the  # LVF18
# import of key_of (installed in code/, beside it is code/; in team/ARCH/scripts/lvfill_v17, ARCH's copy). The fill key is the same  # LVF18
# (fill_LV5 key_of hashes the producer's files only, never the fill), so the window's fills in work_LV5/fill are found as before.  # LVF18
# prep_db2_lvfill_v17.py (ARCH for the owner, 11 Oct 2026, PAPER F258): = work_BED/  # LVF17
# prep_db2_lvfill_v16.py 4bfb89b8fc45dcd8 with ONE change, every changed line marked LVF17: an 8th argument, the producer's own workers inside the  # LVF17
# fill (fill_LV5's 'inner': E1's _run maps its coins over them, in order), passed where v16 passed 1; absent, 1 (v16's call). The fill's key  # LVF17
# (fill_LV5 key_of: the producer's files) and every row are unchanged. On 8 Oct, PREP_LVF_E1 ran 292.7 s on one core (pool 11024).  # LVF17
# prep_db2_lvfill_v16.py (BED for the JUDGE, 8 Oct 2026, PAPER F258; E1 edition 3, the JUDGE 16:32:56Z (2)): = work_E1R/drivers/prep_db2_lvfill_v4.py f75512f0dd7ae0d1
# with ONLY the fill program code/fill_LV5_v16.py (BED: v3 + at_many_E1 taking E1 edition 3) for code/fill_LV5_v3.py (FILL and the import). Nothing else.
# First written as prep_db2_lvfill_v5.py 477f65b436f6ebc6 on fill_LV5_v4.py 16c535f2aa49d8dc: both names are LYD's (work_LYD/speed/a4v4); 16 is the next free number of both.
# EDITION 4'S HEAD FOLLOWS.
# prep_db2_lvfill_v4.py (E1R for the JUDGE, 6 Oct 2026, PAPER F258; FOR E1R 23:40:12Z (3) and 23:40:49Z (4); DB2 dark): = work_DB2/drivers_v3/prep_db2_lvfill_v3.py 22721aaa442622b3
# with ONLY the fill program code/fill_LV5_v3.py (eafc582b4eef93a4, LYD 23:44:10Z: v2 + at_many_D4 passing mode='at') for code/fill_LV5_v2.py (FILL and the import). Nothing else.
"""prep_db2_lvfill_v3.py (DB2, the JUDGE lane, 6 Oct 2026; E1R's FOR JUDGE 21:50:19Z (O); the import fix split 21:41:50Z: DB2's drivers).
PAPER F258. = prep_db2_lvfill_v1.py b307b1be9bb5fe9e with ONLY: the fill program is INV2's code/fill_LV5_v2.py (871c200513f536f0: every
producer through code/edition_loader_v1.py, the newest row of registers/PRODUCER_EDITIONS.tsv) for FILL and the import, both from code/;
for a test only, DB2_LVF_SRC names another window folder (unset: work_LV5/fill). (v2 is another file: work_DB2/drivers_opt/prep_db2_lvfill_v2.py,
an OPT edition on another fill.) EDITION 1'S TEXT FOLLOWS (its fill is now fill_LV5_v2):
prep_db2_lvfill_v1.py (DB2, the JUDGE lane, 5 Oct 2026). PAPER F258. LEVELS's fill of ONE day D for the families given, by LV5's
work_LV5/fill_LV5_v1.py (a05ce4b1e6c3fd00) in place with its own call (fill <P,..> <workers> <D> <OUT> <flpacks> <farm> <check n> 1), into
a fill folder OUT of this day build that also holds links to every other day's fill of those families in work_LV5/fill (read only: the
window LEVELS reads), and its own fire list packs folder FLP of links to work_LV5/fl_packs (a pack missing there is built in FLP only, so two
fill steps of one day job never write the same pack). A family whose key folder (fill_LV5_v1.key_of: its editions) is not in work_LV5/fill
stops here: the window's fills were made by other editions.
  python3 prep_db2_lvfill_v1.py <P,P,...> <workers> <D> <OUT> <FLP> <farm> <check n>"""
import os, subprocess, sys
LV5 = '${DATA_DRIVE}/volat_year_20250910'; SRC = os.environ.get('DB2_LVF_SRC') or LV5 + '/fill'; FL = LV5 + '/fl_packs'
CODE = '${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/testbed/value_audit/code/L0_y52f11/value_audit/code'; FILL = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fill_LV5_v17.py')  # LVF18_CHANGED: v17 named code/fill_LV5_v16.py; now the fill beside this driver


def link_tree(src, dst, skip=None):
    n = 0
    for root, dirs, files in os.walk(src):
        rel = os.path.relpath(root, src)
        for f in files:
            if '.tmp' in f or (skip is not None and skip(f)):
                continue
            out = os.path.normpath(os.path.join(dst, rel, f))
            if os.path.lexists(out):
                continue
            os.makedirs(os.path.dirname(out), exist_ok=True); os.symlink(os.path.join(root, f), out); n += 1
    return n


def main():
    Ps, W, D, OUT, FLP, farm, nchk = sys.argv[1].split(','), sys.argv[2], sys.argv[3], sys.argv[4], sys.argv[5], sys.argv[6], sys.argv[7]
    inner = sys.argv[8] if len(sys.argv) > 8 else '1'  # LVF17
    sys.path.insert(0, CODE); sys.path.insert(0, os.path.dirname(FILL))  # LVF18_CHANGED: the fill's own folder first
    import fill_LV5_v17 as F  # LVF18_CHANGED: v17 imported fill_LV5_v16
    os.makedirs(OUT, exist_ok=True); os.makedirs(FLP)
    for P in Ps:
        k = '%s_%s' % (P, F.key_of(P)); src = os.path.join(SRC, k)
        if not os.path.isdir(src):
            sys.exit('STOP: %s is not in %s (the fills of the window were made by other editions: %s)' % (k, SRC, sorted(x for x in os.listdir(SRC) if x.startswith(P + '_'))))
        n = link_tree(src, os.path.join(OUT, k), skip=lambda f: f.startswith(D))
        print('LINKS %s: %d files of %s, every day but %s' % (P, n, src, D), flush=True)
    print('LINKS fl_packs: %d into %s' % (link_tree(FL, FLP), FLP), flush=True)
    cmd = [sys.executable, FILL, 'fill', ','.join(Ps), W, D, OUT, FLP, farm, nchk, inner]  # LVF17_CHANGED: v16 passed '1'
    print('FILL CALL %s' % ' '.join(cmd), flush=True)
    sys.exit(subprocess.run(cmd).returncode)


if __name__ == '__main__':
    main()
