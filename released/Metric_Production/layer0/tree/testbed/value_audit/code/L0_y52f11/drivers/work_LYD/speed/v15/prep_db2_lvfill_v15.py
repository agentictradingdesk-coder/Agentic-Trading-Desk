#!/usr/bin/env python3
# prep_db2_lvfill_v15.py (LYD, 7 Oct 2026, PAPER F258; board spL): = work_LYD/speed/v13/prep_db2_lvfill_v13.py 3c46b49c9a47169b with ONLY the fill program
# code/fill_LV5_v15.py (6614f8a6198e5f0d: v13 + Y3's check through prod_Y3_v4's fid_row (v14), and every _run keep_run replaced restored after the check (v15)) for fill_LV5_v13. Nothing else.
# prep_db2_lvfill_v13.py (LYD, 7 Oct 2026, PAPER F258; board spL): = work_LYD/speed/v10/prep_db2_lvfill_v10.py 020b30fe4fc92a7e with ONLY the fill program
# code/fill_LV5_v13.py (804028019215511f: v10 + A1's days on disk once per day for A2 and A4, A2's check on the fill's own A1 states) for fill_LV5_v10. Nothing else.
# prep_db2_lvfill_v10.py (LYD, 7 Oct 2026, PAPER F258; board spL): = work_LYD/speed/v9/prep_db2_lvfill_v9.py 2fec958de84360f6 with ONLY the fill program
# code/fill_LV5_v10.py (6e55a7d0d75b9ea3) for fill_LV5_v9. Nothing else.
# prep_db2_lvfill_v9.py (LYD, 7 Oct 2026, PAPER F258; board spL): = work_LYD/speed/v7/prep_db2_lvfill_v7.py 253d4a88c6f505c3 with ONLY the fill program
# code/fill_LV5_v9.py (959f6ac1a8db7aa4: v7 + C6's one top read and BTC-only check (v8) + D2, D3 checks on the fill's own states (v9)) for fill_LV5_v7. Nothing else.
# prep_db2_lvfill_v7.py (LYD, 7 Oct 2026, PAPER F258; board spL and FOR LYD 12:09:17Z (2)): = work_LYD/speed/b1v5/prep_db2_lvfill_v6.py 9fabfcaf8562257d with ONLY
# the fill program code/fill_LV5_v7.py (6790b8252bc7fe8b: A4's A1 days once, B1's key names its trades packs root, A2's checks read A1's days once) for fill_LV5_v5. Nothing else.
# prep_db2_lvfill_v6.py (LYD, 7 Oct 2026, PAPER F258; FOR LYD 12:09:17Z (2)): = work_LYD/speed/a4v4/prep_db2_lvfill_v5.py daac5e8411c5a819 with ONLY:
# the fill program code/fill_LV5_v5.py (e9a2a56f4912a926: v4 + the KEY names a non packs_l0b trades packs root) for fill_LV5_v4, and the key of the window
# folder from the member's farm (F.key_of(P, farm)), as the fill computes it. Nothing else.
# prep_db2_lvfill_v5.py (LYD, 7 Oct 2026, board spL, PAPER F258; FOR LYD 11:05:18Z SPEED): = work_E1R/drivers/prep_db2_lvfill_v4.py f75512f0dd7ae0d1
# with ONLY the fill program code/fill_LV5_v4.py (689b8e93d95ac96b: v3 + A4's A1 days read once per fill) for code/fill_LV5_v3.py. Nothing else.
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
CODE = '${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/testbed/value_audit/code/L0_y52f11/value_audit/code'; FILL = CODE + '/fill_LV5_v15.py'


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
    sys.path.insert(0, CODE)
    import fill_LV5_v15 as F
    os.makedirs(OUT, exist_ok=True); os.makedirs(FLP)
    for P in Ps:
        k = '%s_%s' % (P, F.key_of(P, farm)); src = os.path.join(SRC, k)
        if not os.path.isdir(src):
            sys.exit('STOP: %s is not in %s (the fills of the window were made by other editions: %s)' % (k, SRC, sorted(x for x in os.listdir(SRC) if x.startswith(P + '_'))))
        n = link_tree(src, os.path.join(OUT, k), skip=lambda f: f.startswith(D))
        print('LINKS %s: %d files of %s, every day but %s' % (P, n, src, D), flush=True)
    print('LINKS fl_packs: %d into %s' % (link_tree(FL, FLP), FLP), flush=True)
    cmd = [sys.executable, FILL, 'fill', ','.join(Ps), W, D, OUT, FLP, farm, nchk, '1']
    print('FILL CALL %s' % ' '.join(cmd), flush=True)
    sys.exit(subprocess.run(cmd).returncode)


if __name__ == '__main__':
    main()
