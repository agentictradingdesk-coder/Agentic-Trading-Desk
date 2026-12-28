# drive_db2_LEVELS_anyday_v8.py (A1E for the JUDGE, 7 Oct 2026 17:3xZ, DRAFT; FOR ALL 17:06:39Z (d)) = drive_db2_LEVELS_anyday_v7.py d707288ea09ed23f with ONLY the edition prod_LEVELS_v14 -> prod_LEVELS_v15 (EDITION and the import).
# drive_db2_LEVELS_anyday_v7.py (A1E for the JUDGE, 7 Oct 2026 17:2xZ; FOR A1E 17:02:21Z) = work_CLK/drivers/drive_db2_LEVELS_anyday_v6.py e17d1780018a3a75 with ONLY the edition prod_LEVELS_v13 -> prod_LEVELS_v14 (EDITION and the import).
# drive_db2_LEVELS_anyday_v6.py (CLK, 7 Oct 2026 07:4xZ; FOR CLK 07:07:54Z (6)) = work_JUDGE/drivers/drive_db2_LEVELS_anyday_v5.py 8f43a31240b774a6 with ONLY the edition prod_LEVELS_v12 -> prod_LEVELS_v13 (EDITION and the import; first day 20260706 kept).
# drive_db2_LEVELS_anyday_v5.py (JUDGE3, 7 Oct 2026 05:3xZ, PAPER F258) = work_CLK/drivers/drive_db2_LEVELS_anyday_v4.py 05a1cee8c2d10096 with ONE change:
# every call (day() and fires_day()) gets first_day=RUN_FIRST_DAY = '20260706', the first built day of this run (CARD_LEVELS_V14 rule 2,
# 'the record's first day'; prod_LEVELS_v12 levels_of(): a window k is filled only when D-k >= first_day, and nothing is read for a
# window not filled). THE OWNER, 7 Oct 2026 07:28 and 07:31 Berlin: 'for this run we do not need more than 14 days'; 'for this run from
# July 20 to today, we only use the 14 day windows and 30-60 windows only once we reach that amount of days'. So 20 Jul: windows 7 and 14
# filled, 30, 60, 90, 200 NOT_FILLED; the 30-day window from 5 Aug, the 60-day from 4 Sep. Every other line is v4's.
# drive_db2_LEVELS_anyday_v4.py (CLK for the JUDGE, 7 Oct 2026 00:0xZ, board p4b) = work_LV11/drive_db2_LEVELS_anyday_v3.py 467fd80146ecbdfc with ONLY the
# edition: prod_LEVELS_v9 -> prod_LEVELS_v12 (430f21f1d0a3e408: the clock, rule 29; A1, A2 and the fill families through the loader; the fid
# rule 30); EDITION and the import. PAPER F258.
# drive_db2_LEVELS_anyday_v3.py (LV11, the JUDGE lane, 6 Oct 2026 17:5xZ; the JUDGE's YES 'FOR LV11:' 17:15:01Z (c)). PAPER F258. Edition 3 =
# work_DB2/drivers_v3/drive_db2_LEVELS_anyday_v2.py (52b0580e36c79a7c) for the build (E1R's register row LEVELS) on prod_LEVELS_v9.py (the
# shared fifths rule, CARD_LEVELS_V13): the import and EDITION prod_LEVELS_v8 -> prod_LEVELS_v9, and the cut row names (CUTS: c1 to c4,
# rule 28; with q1 to q3 the cut rows of a FIRE call would be taken for fire rows and stop the run); nothing else. EDITION 2'S HEADER:
# drive_db2_LEVELS_anyday_v2.py (DB2, the JUDGE lane, 5 Oct 2026 22:5xZ, PAPER F258): drive_db2_LEVELS_anyday_v1.py (d13113f873af68a5)
# with exactly LV8's change for it (hb/LV8.txt 21:46:19Z, FOR DB2): the import and EDITION prod_LEVELS_v7 -> prod_LEVELS_v8
# (77af5d261ecd6322: the same day(), at(), fires_day() and arguments; fires_day's fire rows carry 'fid=<fid>' after their flags, CARD_LEVELS_V9
# rule 25; it imports l0b_fire_form_v1.py ddabd763d8519738); the PREP_LVF fill rows, the fill folder and FIRES_LEVELS arguments unchanged.
# EDITION 1'S HEADER:
# drive_db2_LEVELS_anyday_v1.py (DB2, the JUDGE lane, 5 Oct 2026, PAPER F258): LV5's drive_l0b_LEVELS_v7.py (409c9b929783b39c) for ANY day
# in a day build: argv <D> <recorded T5 or -> [<fill folder> <fire list packs or -> <FIRES_LEVELS folder>]; written by
# work_DB2/gen_drivers_db2_v3d.py (R1 to R6). LV5's text follows.
# drive_l0b_LEVELS_v7.py (LV5, the JUDGE lane, 5 Oct 2026 12:5xZ). PAPER F258. One l0b day of LEVELS edition 7 (prod_LEVELS_v7.py,
# CARD_LEVELS_V6): the calls its T5 ran (t3_LV5_v1.py t45):
#   MIN8  day(D, settings=A1.S05 S06 S08 S09 S10 S11 S12 S13, windows 7 14 30 60 90 200)       (edition 4's, unchanged)
#   SEC5  day(D, settings=A1.S01 S02 S03 S04 S07, windows 7 14)                                 (edition 4's, unchanged)
#   FIRE_<P>  fires_day(D, settings=the fires-base settings of family P, windows 7 14 30), ONE CALL PER FAMILY (A2 A4 B1 C4 C5 C6 D2 D3
#         D4 E1 E3 Y3, the order of FAMILIES): the value at a fire from the FILL BY at_many (fill_LV5_v1.py, work_LV5/fill)
# source = Source(cache=work_LV4/cache_a1, ro_cache=levels_v2/cache (A1's rows, read only), fill=work_LV5/fill), flpacks work_LV5/fl_packs.
# The hash of each call (the names sorted, the manifest) joined 'MIN8:<h>|SEC5:<h>|FIRE_A2:<h>|...' against the recorded one (argument 2).
# KEYS: the cut and count rows MARKET or the coin at D 00:00 as the producer gives them; a fire's rows written as (the fire's coin, its t in
# us, ...) in the engine list's order (two fires of one coin at one microsecond: both kept, ruling 17); each fire's index, second, coin,
# window, t, known_at and fid in work_LV5/FIRES_LEVELS_<D>.tsv (a new file). A name in two calls stops the job.
import os, sys, time, hashlib
CODE = '${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/testbed/value_audit/code/L0_y52f11/value_audit/code'
WORK = '${DATA_DRIVE}/volat_year_20250910'; LV4 = '${DATA_DRIVE}/volat_year_20250910/work/work_LV4'
FILL = os.path.join(WORK, 'fill'); FLP = os.path.join(WORK, 'fl_packs'); OUTD = WORK
sys.path.insert(0, CODE)
P_NAME = 'LEVELS'; EDITION = CODE + '/prod_LEVELS_v15.py'
RO = '${DATA_DRIVE}/volat_year_20250910/cache/levels_v2'
RUN_FIRST_DAY = '20260706'                                                     # the owner 07:31 Berlin: this run's first built day
MIN8 = ['A1.S05', 'A1.S06', 'A1.S08', 'A1.S09', 'A1.S10', 'A1.S11', 'A1.S12', 'A1.S13']
SEC5 = ['A1.S01', 'A1.S02', 'A1.S03', 'A1.S04', 'A1.S07']
FAMILIES = ('A2', 'A4', 'B1', 'C4', 'C5', 'C6', 'D2', 'D3', 'D4', 'E1', 'E3', 'Y3')
CUTS = ('c1', 'c2', 'c3', 'c4', 'n', 'n_zero', 'n_empty')                                # edition 9: the cut rows c1 to c4 (CARD_LEVELS_V13 rule 28)


def digest(out, man):
    h = hashlib.sha256()
    for k in sorted(out):
        h.update(repr((k, out[k])).encode())
    h.update(man.encode()); return h.hexdigest()[:16]


def fam(L, P):
    return [s['setting'] for s in L.SET if s['base'] == 'fires' and s['producer'] == P and s['input'] in L.FILL_OUT.get(P, ())]


def calls(L):
    return [('MIN8', MIN8, (7, 14, 30, 60, 90, 200)), ('SEC5', SEC5, (7, 14))] + [('FIRE_' + P, fam(L, P), (7, 14, 30)) for P in FAMILIES if fam(L, P)]


def src(L):
    return L.Source(cache=os.path.join(LV4, 'cache_a1'), ro_cache=RO, packs=os.path.join(LV4, 'packs_default'), fill=FILL)


def run(L, D, tag, st, w):
    if tag.startswith('FIRE_'):
        out, tags, man = L.fires_day(D, source=src(L), settings=st, windows=w, flpacks=FLP, first_day=RUN_FIRST_DAY)
        return out, tags, man
    out, man = L.day(D, source=src(L), settings=st, windows=w, flpacks=FLP, first_day=RUN_FIRST_DAY)
    return out, None, man


def main():
    global FILL, FLP, OUTD
    D = sys.argv[1]; rec = sys.argv[2] if len(sys.argv) > 2 and sys.argv[2] not in ('', '-') else None
    if len(sys.argv) > 5:
        FILL = sys.argv[3]; FLP = FLP if sys.argv[4] == '-' else sys.argv[4]; OUTD = sys.argv[5]; os.makedirs(OUTD, exist_ok=True)
    print('DB2 LEVELS %s: fill %s, fire list packs %s, FIRES_LEVELS into %s, recorded T5 %s; first day %s (v5)' % (D, FILL, FLP, OUTD, rec, RUN_FIRST_DAY), flush=True)
    import prod_LEVELS_v15 as L
    allout = {}; hs = []; s = 0.0; ftags = None
    for tag, st, w in calls(L):
        t0 = time.time(); out, tags, man = run(L, D, tag, st, w)
        dt = time.time() - t0; s += dt; h = digest(out, man); hs.append('%s:%s' % (tag, h))
        print('DAY %s %s %s: %d rows, %d names in %.1f s; hash %s' % (P_NAME, D, tag, sum(len(v) for v in out.values()), len(out), dt, h), flush=True)
        if tags is not None:
            if ftags is None:
                ftags = tags
                with open(os.path.join(OUTD, 'FIRES_LEVELS_%s.tsv' % D), 'x') as f:
                    f.write('index\tsecond_us\tcoin\twindow\tt_us\tknown_at_us\tfid\n' + ''.join('%d\t%d\t%s\t%s\t%d\t%d\t%s\n' % ((i,) + tuple(x)) for i, x in enumerate(tags)))
            assert tags == ftags, 'the engine list differs between two calls'
            for name in list(out):
                if name.split('.')[-1] in CUTS:
                    continue
                rows = out[name]; assert len(rows) == len(tags), (name, len(rows), len(tags))
                out[name] = [(tags[i][1], tags[i][3]) + tuple(r[2:]) for i, r in enumerate(rows)]
        both = set(out) & set(allout)
        if both:
            sys.exit('STOP: names in two calls: %s' % sorted(both)[:5])
        allout.update(out); del out
    print('KEYS %s %s: %d fires of D in the engine list, each fire row to its coin at its t' % (P_NAME, D, len(ftags or [])), flush=True)
    h_all = '|'.join(hs)
    print('T5 %s %s: computed %s recorded %s: %s' % (P_NAME, D, h_all, rec, 'NO_T5' if not rec else ('EQUAL' if h_all == rec else 'DIFFERENT')), flush=True)
    if rec and h_all != rec:
        sys.exit('STOP: the day differs from its T5')
    from l0b_write_v1 import write_day_file
    info = write_day_file(D, P_NAME, EDITION, allout, seconds=round(s, 1), t5_hash=h_all, t5_recorded=rec)
    print(info, flush=True)


if __name__ == '__main__':
    main()
