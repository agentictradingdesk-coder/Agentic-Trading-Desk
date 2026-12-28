"""gold_draw_v1.py (BUILD1, 23 Oct 2026, for LIVE5; ARCH_NEWS_CLASS_V2 sec 7.3; LIVE5 10:51:58Z; test_gold_draw_v1.py written first). THE GOLD
SET DRAW: from the classified history (out_root/sealed/day=D/<class name>/class.csv of every day), 600 GDELT items by a fixed seed,
STRATIFIED per half: DEV (Sep to Dec 2025) and TEST (Jan to May 2026), each 75 P1, 75 P2, 75 LOW_NAMED, 75 RANDOM.
  UNIT one gold row = one GDELT item (its level = its best row, story rows included; CALENDAR and FEED items are not in it)
  STRATA (disjoint, so every weight is clean): P1; P2; LOW_NAMED = best level P3 or P0 with a coin match or a kind word (to find misses);
         RANDOM = drawn evenly from the REST of the half (every item in no other stratum)
  DRAW the n smallest sha256(seed|half|stratum|item_id); a stratum with fewer items gives all of them and the shortfall is NAMED in
       the receipt (never filled from another stratum)
  OUT  GOLD_SET_V1.tsv (FIND's file: item_id, day, title, site, url, time_utc, day_coins; NO level, rule, coin, kind or stratum; rows
       ordered by sha256(seed|order|item_id)), GOLD_WEIGHTS_V1.tsv (item_id, half, stratum, population, drawn, weight =
       population / drawn; FIND never opens it), GOLD_RECEIPT_V1.txt (inputs by sha16, counts, shortfalls). Files written whole.
  NOT IN IT any label, any price, any classifier answer in FIND's file.
USE: python3 -B gold_draw_v1.py OUT_ROOT CLASS_NAME ROSTER_FOLDER OUT_DIR [--seed N] [--first YYYYMMDD] [--last YYYYMMDD] [--dev-last YYYYMMDD]
V1.2 (LIVE4 31 Oct 2026; layer L5): draw reads (nc_l2_inputs), draws (nc_l3_gold) and writes (nc_l4_store) as V1.1's draw did, in
the same order; main is V1.1's; the receipt names the code by nc_l0_base.code_sha16 (D2; V1.1: this file's sha16)."""
import os, sys

from nc_l0_base import KINDS, code_sha16, sha16_file, write_whole
from nc_l2_inputs import class_rows_text, rosters, sealed_class_files
from nc_l3_gold import DEV_LAST, MUTANT, SET_COLS, W_COLS, _h, draw_rows, gold_items
from nc_l4_store import write_table


def draw(out_root, cls, roster_folder, out_dir, seed=20261023, first=20250910, last=20260531, dev_last=DEV_LAST):
    assert KINDS[11] == 'other'
    files = sealed_class_files(out_root, cls, int(first), int(last))
    src = {p: sha16_file(p) for D, p in files}
    its = gold_items((D, class_rows_text(p)) for D, p in files)
    ros = {d: cs for d, (cs, _) in rosters(roster_folder).items()}            # V1.1 rosters_by_date: the same coins, read once (D4)
    gold, wrows, lines = draw_rows(its, ros, seed, dev_last)
    os.makedirs(out_dir, exist_ok=True)
    cols = SET_COLS + (['level'] if MUTANT['leak_level'] else [])
    write_table(os.path.join(out_dir, 'GOLD_SET_V1.tsv'), cols, gold, delimiter='\t')
    write_table(os.path.join(out_dir, 'GOLD_WEIGHTS_V1.tsv'), W_COLS, wrows, delimiter='\t')
    rc = ['GOLD_RECEIPT_V1 (gold_draw_v1.py %s; seed %s; window %s..%s; DEV to %s; class %s; %d class.csv days; inputs sha16 of the sorted list %s)' % (
          code_sha16(), seed, first, last, dev_last, cls, len(src), _h(*sorted('%s=%s' % kv for kv in src.items()))[:16])]
    rc += lines
    rc.append('GOLD_SET_V1.tsv %s; GOLD_WEIGHTS_V1.tsv %s' % (sha16_file(os.path.join(out_dir, 'GOLD_SET_V1.tsv')), sha16_file(os.path.join(out_dir, 'GOLD_WEIGHTS_V1.tsv'))))
    write_whole(os.path.join(out_dir, 'GOLD_RECEIPT_V1.txt'), '\n'.join(rc) + '\n')
    print('\n'.join(rc))
    return out_dir


def main(argv):
    pos = [a for a in argv if not a.startswith('--')]
    opt = lambda k, d: int(argv[argv.index(k) + 1]) if k in argv else d
    vals = {argv[argv.index(k) + 1] for k in ('--seed', '--first', '--last', '--dev-last') if k in argv}
    pos = [a for a in pos if a not in vals]
    if len(pos) != 4:
        print(__doc__); return 2
    if os.path.exists(os.path.join(pos[3], 'GOLD_SET_V1.tsv')):
        print('REFUSED: %s already holds a gold set (a new draw is a new version)' % pos[3]); return 2
    draw(pos[0], pos[1], pos[2], pos[3], seed=opt('--seed', 20261023), first=opt('--first', 20250910), last=opt('--last', 20260531),
         dev_last=opt('--dev-last', DEV_LAST))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
