# PCTMAKER: the % tables maker (kanban 6.19, stage 1 deliverable 3; owner EDGE2; reviews LAB1 PASS, EDGE1 PASS WITH 1 on pct_day, the item waived by LAB1 10:14:20Z; landed 20 Oct 2026)

## What it is, the question it answers
For a day D of lab_days: PART PCT (the day's % tables, TABLE kind: PCTX for the add-on groups, PCT24 for the B groups) and the
BAND.<PART> parts (the band p of every cell of that part's codes). Question: "where does this value sit against its own last 14 or 30
days?" The rule is IMPORTED, never re-made: levels_x1_v1 / levels_bin_v4 rows_for (EDGE1's year rules, OFFICIAL_RULES_V1), lab3/bands.py
p_window (pct_read_v3's band, none values NONE_VALUES_V1, reason grades REASON_GRADES_V3). Only the input (lab3.days) and output (lab3.tb) are new.

## Files (sha16 at the landing; BASELINE.tsv holds them)
- LIVE (BASELINE, 20 Oct 16:3x Berlin, LAB1): pct_maker.py b49acc2e (edition 5), pct_day.py 735945a4 (--stage, --group), band_maker.py
  f4baec4b, pct_inputs.py 2ba0c968, pct_strip_v1.py ffdba337. The shas in the rows below are edition 2's, kept for the receipts.
- code/pct_inputs.py 2ba0c968bcf64098: rows of a code-day rebuilt from lab_days cells (rows_from_days_np: numpy, no per-row Python).
- code/pct_maker.py aa96c937aec82d48: summary (per name), pct_rows (by name; ONE window list D-1..D-W), pct24_rows, make_pct_day.
- code/pct_day.py 9582b9beb2063e24: THE day command make_day(root, D): PCT, then every BAND part; refusals named (FLOWX NOT_BUILT; no ruled part:
  NOT_BUILT); SKIP built unless rebuild=True (the writer moves the old part aside).
- code/band_maker.py f4baec4be1bf0d18: make_band_day; reasons graded by lab3.reader._grade_reason as the grid edition 2.
- Imports: lab3 (team/LAB3/code/lab3: days, write, tb, bands, reader), EDGE1 levels_x1_v1, levels_bin_v2, levels_bin_v4.

## Inputs, outputs, order (ARCH 14.4)
Reads (purpose 'build', fixed in code): X1.<G> parts of D and D-1..D-30 (PCTX), BASE parts (PCT24), PCT of D (BAND). Writes PCT of D,
then BAND.<PART> of D. PCT of D waits every graded maker through D-1; a value part never waits a table. FLOWX: no % rule in
OFFICIAL_RULES: BAND.X1.FLOWX is NOT BUILT, named (ARCH 14.13 S6). A part with no PCT row reads -128 (NO_BAND).
AS RULED 20 Oct: PCT of D is written ONCE and whole (LAB1 09:28:23Z, 12:54:02Z), after BASE(D) and D's 6 ruled X1 parts (RETX, LIQX,
POSX, VOLX, COST, BOOKX); it NEVER waits FLOWX (no % rule; the owner 15:58 Berlin: PCT, BAND, LAB start as each day's parts land).
Windows 14 and 30 only for now (the owner 13:10 Berlin); the cuts 0.1, 1, 5 .. 95, 99, 99.9 and n per metric and owner (lean).

## How to run (a runner job, analyst venv, under TREE's guard_rss_v2; one process a day or a few days in date order)
  cd team/LAB3/code && PYTHONPATH=team/LAB3/code:team/BED/seats/EDGE1/proposals/pctx:team/BED/seats/EDGE1/proposals/pct:team/LAB3/code/lab[:testbed/value_audit/code for --pct24] \
    python3 -B team/PCTMAKER/code/pct_day.py [--expect=G1,G2] [--pct24] <lab_days root> team/LAB/code/lab <D> [<D> ...]
  rc 3 = a refused day (PARTIAL: a wanted group missing, nothing written; NOT_BUILT: none yet), named in the log; the run stops there.
Days in date order per root (PCT of D reads X1 parts D-30..D). Proof drivers (compare with the published tables): scripts/proof_pct_v1.py,
proof_band_v1.py in EDGE2's seat (receipts below). Mac smoke of the command: J20260655 (3 built days: SKIP, rc 0).

## Tests (seconds; VM: PYTHONPATH=<pyarrow>; lab3 and EDGE1's levels found from the team home, or LAB3_DIR, LEVELS, X1LEV)
tests/test_rows_from_days_v1 90dcca3e (6), test_pct_maker_v1 043d0bed (8), test_pct24_b_v1 102b3a00 (4), test_band_maker_v1 52a84fda (7),
test_summary_same_v1 949aa2a1 (1), test_pct_day_v1 bb7c035a (8): 34 of 34 OK at edition 2. The staged copies differ from the reviewed ones
only in how a test finds the team home (_team: the first folder above holding LAB3/code). Mutants and proof drivers stay in EDGE2's seat
(proposals/pct_6_19/mutants_v2, scripts/proof_pct_v1.py, proof_band_v1.py): pct_inputs 4/4, pct_maker 7/8 (pm8 memory only), band_maker 5/5, pct_day 7/7.

## Last receipts
PCT, 1, 2, 3 Dec 2025, 6 ruled groups (BOOKX COST LIQX POSX RETX VOLX) vs pctx_v1 by bits: rows mode J20260596 to 602 (22,977 rows,
0 differ); make mode (PART PCT through lab3.tb, read back) J20260603 to 605 (old root) and J20260620 to 622 (root b): 7,659 rows a day,
0 differ, 117 to 146 s, 2.3 GB. BAND, same days, vs the grid edition 2 p (lab_v3_grid_x1_e2g) at every minute end: J20260631 to 633,
49 codes a day, 10,147,680 cells, 0 differ. Production-shaped parts (METRICS store clocks + MARKET rows, root d): J20260648 to 650 PCT
6,915 rows a day incl. 21 MARKET, 0 differ; BAND J20260654 9,072,000 cells, 0 differ, extra coins NO_BAND.

## Limits (named)
MARKET rows: proven on root d (coin + MARKET rows, as production parts hold them). Clocks: 12 ruled codes are stored at 5 s and
graded by their rule at 60 s or 30 s (BOOKX S05 S06 S08 S10, LIQX S01 S03 to S06, POSX S02 S07 S08): the maker reads the part at its
own clock and the rule keeps only its own steps (summarize_fast: as_of % step == 0), so the rows are the same at either clock. PCT24 (base tables, edition 2, LAB1 10:14:20Z (b); PASS LAB4 10:26:46Z, LAB1 10:27:10Z): pct_day --pct24 (B rules = prod_FIFTHS_v11.Rules()
from testbed/value_audit/code on PYTHONPATH); only the names Rules.lst grades (fifths YES), name = the code less 'G.' (dotted names whole).
Real proof: LAB3 J27560 (pct24_y52v3, 20250925 to 27; BAND.BASE 20250925). A changed input after a PCT is built is refused by name when
read (lab3.tb StaleInput); pct_day does not yet rebuild on it (EDGE1 item, waived; draft in EDGE2's seat). Memory: by name, at most about 2 GB a group-day.

## Edition 4 (LANDED 2026-10-20T11:26:52Z by LAB3; LAB1 PASS 11:24:45Z)
- code/pct_maker.py a3f94c8665e06429: EDGE2's pct24_range (091b3e48: each name read once, its BASE days in date order, window slid and dropped at D-W, no file of values) plus lean(rows) applied before _table for PCTX and PCT24 (LAB1 LEAN SPEC 11:15:49Z, superseded on 2 points 11:17:18Z): columns kept metric, owner, window, side, code, empty, n, c_*; dropped f1..f4, n_none, n_empty, min_count; every row kept; a row whose code is UNSIGNED keeps no cut (all c_* null).
- code/pct_day.py 068b4b28043e705a: --windows= (14,30 per LAB1 11:10:31Z), range rows made first.
- tests/test_pct24_b_v1.py d7c6b22ada8b03f8. Twins: *.pre_LAB3_20261020T112652Z (edition 2: pct_maker aa96c937, pct_day 9582b9be).
- Note: lab3/bands.py fifth_grade and pct_read_v3 read f1..f4, which lean drops; no live caller (tests only).
- Proof: LAB1 11:24:45Z plan (20251025..27, D1 timing job then all groups, cmp_pct_kept_v2 vs pct24_y52v3 and pctx_v1).

## Edition 4, option (a) (LAB1 PASS + RULED 11:43:00Z; landed by EDGE2)
- code/pct_maker.py 39950057245a6b00: lean() keeps the cuts of an UNSIGNED minus/plus row (in the source they are pooled's copy). Why: lab3/bands.py
  grade_cells and pct_read_v2.pct_grade (pct_rule_v2.grade_signed) grade v > 0 by the plus row and v < 0 by the minus row whatever its code; with the
  nulls of the 11:15:49Z spec, BAND.BASE of 20251025 differed from the grid e2 p in 7,218,737 of 24,429,600 cells (J20260752; v equal in every cell,
  J20260753); with pooled's cuts there, 0 differ (J20260755). tests/test_pct24_b_v1.py b3e9af45: class L (lean rows grade = source rows grade).
- BAND.BASE size (J20260751): 951 CLOCK codes, 100,264,320 cells a day, 107 s, peak 716 MB; the grid e2 holds 590 of them: 322 more are banded
  from PCT24 rows the grid never had, 64 have no % row (NO_BAND) (J20260757).

## N4 + N5: the 181 days STRIPPED (LANDED by LAB3; EDGE2 PASS 12:18:03Z; the owner 13:14, 14:00, 14:12 Berlin: strip, never recompute)
- code/pct_strip_v1.py: PCT of D = pct24_y52v3/day=D/*.parquet (table PCT24) + pctx_v1/day=D/X1.parquet (table PCTX, ruled groups only) through THIS folder's lean() and _table(); then pct_day.make_day makes every BAND.<PART> from it (it SKIPs the stripped PCT). --no-bands: PCT only.
- LINEAGE: the PCT index key 'sources' = every published file with its sha16 (the true source); 'inputs' names D's BASE and ruled X1 only (the parts the maker reads for D; the published rows came from the window D-W..D). TB._commit is wrapped for the one call to hand the extra key (restored in finally); a 'sources' argument in lab3.tb is the lasting form (LAB2's home).
- TIMEX is ruled but has no X1 part: expect = the ruled groups present on D, named (NOTE line). FLOWX: no band rule (NOT_BUILT, named).
- Run (one job a 3-day block): python3 -B code/pct_strip_v1.py [--no-bands] code <lab_days> team/LAB/code/lab <pct24_y52v3> <pctx_v1> <D> ...
- A day: strip 2.3 s, bands 80 s, 806 MB peak; PCT 13 MB + bands 54 MB = 67 MB a day.

## Edition 5: PCT24 by producer, staged (kanban N6; LAB3 PASS 12:19:49Z, item closed 12:28:42Z; landed by EDGE2 12:33:58Z: pct_maker b49acc2e, pct_day 735945a4, test_pct24_b_v1 32c32724)
Why: pct_day --pct24 over all 33 B producers in one process passed the 3800 MB cap (LAB3 J27670). Now one process a producer:
  pct_day --pct24 --windows=14,30 --stage=<dir> --group=<P> <lab_days> <lab> <days...>   stages P's PCT24 rows of the days (pct24_range,
  each name-day read once): <dir>/<D>/PCT24.<P>.arrow = the rows (cuts only, never a value) + each input (day, part) with its index sha16.
  pct_day --pct24 --windows=14,30 --stage=<dir> --expect=<ruled groups with a part> <lab_days> <lab> <days...>   writes PCT of D whole from
  the staged rows of every producer, then the bands. A producer not staged (StageMissing) or an input rewritten since staging (StageStale)
  = PARTIAL rc 3, named, nothing written. Stage dir in use: ${HOME_DIR}/volat_store/pct_stage_EDGE2 (10 Mar to 19 Jul).
Tests: test_pct24_b_v1 class S (staged part = direct part, schema and inputs; missing named; rows only; input rewritten after staging refused).

- pct_day 5b (LANDED by LAB3 2026-10-20T17:15:14Z; EDGE2 PASS 17:03:42Z): with --stage the staged PCT24 rows are read and sha-checked ONE DAY AT A TIME right before that day's PCT (run_stage_days), then dropped; the old form held every day's rows of all producers (J20260874 killed at 3,800 MB). A write job of many days now fits guard 3800 (J27931: 2,131 MB). Test tests/test_pct_day_lazy_v1.py.
