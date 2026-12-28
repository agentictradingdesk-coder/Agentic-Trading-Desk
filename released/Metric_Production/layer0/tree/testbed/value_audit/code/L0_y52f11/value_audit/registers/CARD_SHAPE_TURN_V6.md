# SHAPE_TURN: the card (edition 4)

**Edition 6 (A1E for the JUDGE, 6 Oct 2026, board gE; FOR A1E 21:52:59Z and 22:09:31Z: an import-only edition)** = CARD_SHAPE_TURN_V5.md (cbf8deeaf0cca5f5) with this one line: the producer is the wrapper code/prod_SHAPE_TURN_v4.py 5822909d6765268d on the core code/prod_SHAPE_TURN_v3.py 5ff32eb75d06b5fd (= edition 1's core with only its input layer code/prod_SHAPE_INPUT_v3.py dabaccb2c2a437b9: A1 through code/edition_loader_v1.py 175ef84d1e97c41a, A = EL.load('A1'), and A1's day rows read at the minute ends only, A1 edition 5 writing 5 s and 30 s rows too and SHAPE_SLOPE through the loader (SL = EL.load('SHAPE_SLOPE'))); the build chain work_A1E/sh1_common_fid_v5.py 2c33ef2a6edcd561, work_A1E/sh2_common_v4.py 1b9fa40d1737ae35 and work_A1E/drive_sh2_SHAPE_TURN_v4.py 7d796f686e665446 (the producer by EL.load('SHAPE_TURN'), the prover code/prove_SHAPE_TURN_v3.py 32ca145f93752c57, its reading code/oracle_SHAPE_TURN_v2.py 7967e1699f65fe9b by name). Every rule, value, setting, name and case unchanged (registers/EDGES_SHAPE_TURN_V4.tsv aa342e9bf8ae643b).

**Edition 5 (A1E for the JUDGE, 6 Oct 2026, board PLAN_v54 item 2f)** = CARD_SHAPE_TURN_V4.md (98576ce9d4000c4d) with this one line and one answer: the built day's A1 inputs (the Source of part 3: A1's day rows of D and D-1, and A1's at() at each fire) are computed through A1's edition in force, code/prod_A1_v2.py c9f813ba60f4ac20 (CARD_A1_V4.md rule 16: every A1 value at a moment when the whole market's liquidation stream has been silent over T = 960 s is stale), by the build's common part ${DATA_DRIVE}/judge_scratch/work_A1E/sh1_common_fid_v3.py 168acda94cbd9d8e (= work_FID/sh1_common_fid_v2.py 7bc7ac363ab9cb95 with prod_A1_v2), so the build's P1 INPUTS check meets the built A1 file on a day with a rule 16 minute; case N1a's answer follows A1 rule 16: stale (its plant has no liquidation row, so A1 stamps the empty input stale and rule 2 passes an empty input's stale through; registers/EDGES_SHAPE_TURN_V4.tsv aa342e9bf8ae643b, the reading code/oracle_SHAPE_TURN_v2.py 7967e1699f65fe9b, the cases run by code/prove_SHAPE_TURN_v2.py 7b55d89d5a215702 on code/prod_SHAPE_INPUT_v2.py 982139790a3cefea); producer unchanged (code/prod_SHAPE_TURN_v2.py 96fb17cbd20ab972); every rule, setting and other case unchanged.

**Edition 4 (SH2, the JUDGE lane, 5 Oct 2026, package SH2, board item 1t)** = CARD_SHAPE_TURN_V3.md (f61a1d95d63ea7a8) plus THE BUILT DAY AT EVERY MINUTE END (the owner's RULED 1 of 5 Oct 2026, 17:10Z, judge1_20260906/work/_judge_scratch/OWNER_RULINGS_20261005_CLOCK_V1.md 4746a192316f94e1: ruling 4 (the shapes at the fires only) reversed), nothing else changed: who reads the built day (part 1), the built day's rows (part 2), rule 12 (part 3), case E22 (part 4), the tests of this edition (part 5, at the end). Producer unchanged: code/prod_SHAPE_TURN_v2.py (96fb17cbd20ab972), whose day() already gives every setting and variant at the 1,440 minute ends of D (edition 1's day()); the built day's writer is the driver ${DATA_DRIVE}/judge_scratch/work_SH2/drive_sh2_SHAPE_TURN_v1.py (4d6f7ae19d9dbeb6) on work_SH2/sh2_common_v1.py (a972148cb5bc45b5), which takes the fire rows from FID's proven work_FID/sh1_common_fid_v2.py (7bc7ac363ab9cb95), imported, never copied. Settings registers/SETTINGS_SHAPE_TURN_V1.tsv and the reading unchanged; edges registers/EDGES_SHAPE_TURN_V3.tsv (238ae70555ebf2db). Staged: 20 Jul's 8 test inputs first, built and measured; the other 190 inputs only with the owner's yes after that measure.

**Edition 3 (FID, the JUDGE lane, 5 Oct 2026, package FID, board item 1g)** = CARD_SHAPE_TURN_V2.md (b7695f0bb1a5d15c) plus THE FIRE ID FORM, nothing else changed: rule 11 (part 3), the built day's rows (part 2), case E21 (part 4), the tests of this edition (part 5, at the end). Producer: code/prod_SHAPE_TURN_v2.py (96fb17cbd20ab972) = code/prod_SHAPE_TURN_v1.py (b73e754ba91dbc84) imported whole and checked by its sha16 at import (every value, row, call and stamp of that edition unchanged), plus fire_row(F, r); the form's one helper code/l0b_fire_form_v1.py (ddabd763d8519738). Settings registers/SETTINGS_SHAPE_TURN_V1.tsv and the reading code/oracle_SHAPE_TURN_v1.py unchanged (the new case is a structure case: its exact flags are checked by T1).


Edition 2 = edition 1 (2524252c8265ce63) with two things added at the end of part 5, nothing else changed (SH1, the JUDGE lane, 5 Oct 2026, package SH1): the T5 hashes of 17 Sep per test input (the pass rule: T5 written into the card), and the days built by the owner's ruling 4 of 5 Oct 2026 (the shapes at the fires only, one row per fire).

Producer SHAPE_TURN: 792 metrics in 4 settings (one per window, each over the 198 inputs). Built on SHAPE_SLOPE (registers/CARD_SHAPE_SLOPE_V1.md): its points, its empty rules and its least-squares slope. Input: any producer's values; the input is a setting. Test inputs: the 8 that A1 makes. Status: defined, built and tested by the JUDGE lane, 4 Oct 2026 (PAPER F258, brief registers/BRIEF_SHAPES_V1.md); every OPEN choice is applied with its option A and listed for the JUDGE (part 3).

## 1. Purpose and meaning

**What it is.** Whether the input's slope flipped its sign inside a fixed trailing window of 2, 5, 15 or 60 minutes: the window is cut into an early and a late half, each half gets its least-squares slope (SHAPE_SLOPE's), and when the two slopes have opposite signs the value is the late half's slope; else 0. One number per coin (a coin input) or for the market (a market input), at each of the 1,440 minute ends of a day and at a moment the caller names.

**What it is used.** Did the input just turn: the number the shape word TURNED_UP, TURNED_DOWN or NO_TURN is cut.

**How to read it.**
- Above 0: it was falling in the early half and rises in the late half (turned up); the size is the late half's speed, in the input's unit per minute. Below 0: it turned down. 0: no turn (the halves slope the same way, or one half is exactly flat). Empty is never 0.
- 0 says nothing about the slope itself: a steady rise reads 0 here and a large SLOPE.
- Thin where the input is mostly 0: a half of zeros has slope 0 and no sign, so most windows read 0.
- At a fire it is the turn of the last full minute.

**Who reads it.** Left out of this copy: which of our strategies and labels read these settings, and how. (The empty lines keep the line numbers that other documents name.)





**Who reads the built day (edition 4, SH2: every reader checked).** No producer reads the shapes' built files: registers/L0B_READER_MAP_V2.tsv (772838d595f234d1) has no row that reads a SHAPE file; no WORDS family reads a shape (registers/SETTINGS_WORDS_V6.tsv: its family SHAPE is an outcome family of the truth producers, not these numbers); the shapes are fifths NO in CLK's table (registers/METRIC_CLOCK_FIFTHS_V1.tsv b2fe2847661005db), so FIFTHS and LEVELS read none; the brief's census finds no reader of the 4,804 metrics. Three tools read the built rows and must change with this edition (hb/SH2.txt, its FOR lines): the day checker code/day_complete_v10.py (718deb675444bdd6: FORMS_CARD gives the shapes the form EVENT only, and its check B6 wants a fid on every row of an EVENT name: the minute rows have none), the UI (V1.50 riders 6 and 8: "these files have no 1,440-minute grid", "a row without a fid in a fire file is shown as NO_FID"), and the day build of other days (registers/L0B_EDITIONS_V7.tsv runs FID's driver for the shapes). A reader keyed by (name, coin, as_of_us, fid) gets, with a fid, exactly the fire rows of edition 3.

**The five decisions.** Left out of this copy: which setting helps with the entry, the side, fade or ride, the exit and the why. Every card has to say it for all five. (The empty lines keep the line numbers.)









**The settings.**

| Setting | Window | Halves (minute ends) | Value | Inputs | Metrics |
|---|---|---|---|---|---|
| S01 | 2 m | 2 and 2, sharing m0 - 1 | the late slope at a flip, else 0 | the 198 inputs | ES.<input>__TURN_2m |
| S02 | 5 m | 3 and 3 | the same | the 198 inputs | ES.<input>__TURN_5m |
| S03 | 15 m | 8 and 8 | the same | the 198 inputs | ES.<input>__TURN_15m |
| S04 | 60 m | 31 and 31, sharing m0 - 30 | the same | the 198 inputs | ES.<input>__TURN_60m |

Every TURN row of REST_CLASSES_V1 (e4721f099c15a968, class shape, family TURN) is in exactly one setting: 4 x 198 = 792. The inputs are listed in registers/SETTINGS_SHAPE_TURN_V1.tsv: 190 resolve to a basic number; 8 are NOT FOUND, inputs with no producer, whose metrics stay empty until one exists: ef_range_300s, ef_range_300s_fix, mkt_breadth, mkt_breadth_n, mkt_mkt_funding, mkt_mkt_oi_n, mkt_mkt_spread, mkt_mkt_taker. The record names TURN 5m, 15m and 60m among the readings that existed before 27 Jul 2026 (BUILD_EXPECTATIONS line 56); 2m is in REST_CLASSES and is built the same way.

**The scale and the limits.** Filled by the test run (T6).

## 2. Inputs and outputs

As SHAPE_SLOPE part 2: the same input (the day rows of D and D-1 of one setting of a producer), the same 8 test inputs (A1 S01 to S06, S12, S13), the same outputs (a value at each of the 1,440 minute ends of D and at a moment, decimal with at most 6 decimals, or empty with its reason) and the same 8 stamps (producer SHAPE_TURN with SHAPE_SLOPE, the input layer and the stamper; known_at = the latest known_at of the w + 1 points; max_staleness 60 s; stale only through a stale input reason).
- Beside, switched off: none (the B options of part 3 are described, not built).
- Empty reasons: passed through from the input NO_ROSTER, NO_FILE, TRADES_HOLE, THIN_FEED, BAD_INPUT, ALL_COINS_EMPTY; the shape's own FEW_POINTS
- Flags: the newest point's flags pass through, here A1's USDC_MISSING, DUPLICATE_ROW, NO_RATE_BASE, BAD_INPUT

- **The built day (FID, rule 11)**: fire_row(F, r) gives the row the l0b driver writes for one fire F from at()'s row r of that fire (SH1's form, one row per fire, input and name: ruling 4): the fire's coin, the fire's t, at()'s value and stamps, the flags with fid=<the fire's fid> after them. Every row of a fire carries 'fid=<fid>' after its flags; the fid is the row's key, not a code of its value, so the reasons and flags lines of this part are unchanged.
- **The built day at every minute end (SH2, rule 12)**: the l0b file holds, per input and name, day()'s rows at the 1,440 minute ends of D for every coin the input's rows of D hold (a coin input) or for MARKET (a market input), without a fid, and beside them, under the same name, the fire rows of rule 11 unchanged; written by work_SH2/drive_sh2_SHAPE_TURN_v1.py through l0b_write_v1.py. A reader keys a row by (name, coin, as_of_us, fid): with a fid, a fire's row (edition 3's rows, line for line); without, a minute row.

## 3. Where the information comes from, and how it is processed

**Source.** As SHAPE_SLOPE: the input producer's day rows of D and D-1, read once; the old code (shapes.py of words_frozen_20260912_v6) is never a source.

**Processing.** Each line is a requirement; its ruling is in brackets. w is the window in minutes; m0 the minute end valued; h = w / 2 rounded down (1, 2, 7, 30).
1. Per coin or market, as SLOPE rule 1.
2. The points: the w + 1 minute ends m0 - w to m0, every one needed: a window across 00:00 reads D-1; the newest point empty passes its reason and stale through, no flag; any other point empty or with no row gives FEW_POINTS, not stale (SLOPE rules 2 to 5).
3. The halves: the late half is the h + 1 minute ends m0 - h to m0; the early half the h + 1 minute ends m0 - w to m0 - w + h. For an even w they share the middle minute end m0 - w/2; for an odd w they are the first and the last h + 1 points (OPEN H).
4. a = the early half's slope, b = the late half's slope, each SLOPE rule 6 on its points: the early is SLOPE with a window of h minutes ending at m0 - (w - h), the late SLOPE with h minutes ending at m0; exact (built on SLOPE).
5. The value: b when a and b have strictly opposite signs (a < 0 < b, turned up; a > 0 > b, turned down), else 0. An exact 0 has no sign (OPEN T, OPEN B).
6. Rounded once, half away from 0, to 6 decimals; shown without trailing zeros (SLOPE rule 7).
7. Flags: the newest point's; known_at: the latest known_at of the w + 1 points; an empty value: as_of (SLOPE rules 9, 10).
8. The day call: every setting at each of the 1,440 minute ends of D (SLOPE rule 11).
9. The read at e: the value of m0, the last full minute end at or before e; nothing after m0 is read; as_of = m0 (SLOPE rule 12; the record, STAMPING_ARCHITECTURE_V1 line 31: TURN reads the minute rows, the last the one before the fire minute).
10. The input's day is read once per call; no clock, no randomness, no file written.

**OPEN choices** (no record decides; A is applied, B is for the JUDGE):

| Id | Choice | A (applied) | B |
|---|---|---|---|
| H | the two halves | the window cut at its middle moment; the middle minute end in both halves when w is even | the slope of the whole window now against the slope of the same window one window earlier (2w + 1 points) |
| T | the number | the late half's slope at a flip, else 0: its sign is the word, its size the new speed | the sign alone: 1 turned up, -1 turned down, 0 no turn |
| B | the flat band | none: only an exact 0 has no sign | a band the owner sets: a slope inside it has no sign |
| S | the halves' slopes | least squares (SLOPE's A) | the two end points of each half (SLOPE's B) |
| W, N, P, R, G, U | as SHAPE_SLOPE | SLOPE's A | SLOPE's B |

11. **The fire id form** (FID): flags carries fid=<fid> of the row's fire: every row of the built day that belongs to a fire carries 'fid=<fid>' after any flag already there, comma joined (l0b_fire_form_v1.join), an empty row too (the row's key, not a word about its value), exactly one per row; the fid exactly as prod_reader_fire_list_v1.py writes it (the engine log's fid: <COIN>_<whole second>, with _w30 or _w40 for CUSUM_W30 and CUSUM_W40); a reader keys a fire row by (name, coin, as_of_us, fid). The fire is the one whose moment at() was read at. [the JUDGE's fire id form for every package, 5 Oct 2026, board item 1g; the owner's ruling 17 (both rows kept) now for every producer; DRAFT_UI_INTERFACE_V1_50_RIDER8_FIRE_ID.md]

12. **The built day at every minute end** (SH2): the l0b file of a day D holds, for each input and each name of day() ('A1.<input setting>.<setting>[.<variant>]'), day()'s row at each of the 1,440 minute ends of D, for every coin the input's rows of D hold (a coin input) or for MARKET (a market input), exactly as day() gives it, with no fid (a minute row belongs to no fire); and beside them, under the same name, the fire rows of rule 11 unchanged (one per fire, input and name of at(), through fire_row(): the fire's coin and t, fid=<fid> after the flags). Inside a name the minute rows come first, then the fire rows in the fire list's order; the one writer sorts by name, coin, as_of_us and keeps that order in a tie (a fire on its coin at a whole minute end: the minute row, then the fire row). The rows with a fid are exactly the fire rows of edition 3, line for line; the rows without are the minute rows. Staged: 20 Jul's 8 test inputs (A1 S01 to S06, S12, S13) first, built and measured; the other 190 inputs only with the owner's yes after that measure. [the owner's RULED 1 of 5 Oct 2026, 17:10Z, judge1_20260906/work/_judge_scratch/OWNER_RULINGS_20261005_CLOCK_V1.md 4746a192316f94e1: ruling 4 (the shapes at the fires only) reversed; part 1 of this card: "at each of the 1,440 minute ends of a day"; CLK's Q1, registers/METRIC_CLOCK_FIFTHS_V1.md 4df6216667b98088]

## 4. Edge cases

Each case is a small planted input and its exact answer (registers/EDGES_SHAPE_TURN_V1.tsv holds them as data). The plant grammar, the day, m, the roster and the default input (ef_dl_liq_min_usd, A1 S12) are SHAPE_SLOPE's (its part 4): 'mins:BTC:sell:a,b,c' gives the input a, b, c at m - 2, m - 1, m and 0 elsewhere; a 'series' case gives the input's values straight to the shape (no A1 underneath), said in its note.

**Shared input cases** (N3: the producer uses no floor; its own edges are E3, E4, E6 to E9):

| Case | Edge | Planted | Expected |
|---|---|---|---|
| N1a | input empty NO_FILE | coin input ef_liq_long_60s; BTC's USDT file of D missing | every setting empty NO_FILE, stale (A1 rule 16: no liquidation row, the stream silent) |
| N1b | input empty TRADES_HOLE | coin input ef_liq_long_5s; BTC's trades stop 61 s before m | every setting empty TRADES_HOLE, stale |
| N1c | input empty THIN_FEED | roster BTC, thin | empty THIN_FEED, stale |
| N1d | input empty BAD_INPUT | coin input ef_liq_long_30s; a BTC row with no price at -4 | empty BAD_INPUT, not stale |
| N1e | input empty ALL_COINS_EMPTY | BTC stopped, ETH thin | empty ALL_COINS_EMPTY, stale |
| N1f | input empty NO_ROSTER | no roster file | empty NO_ROSTER |
| N2 | input 0 | no rows | 0 in every window |
| N4 | across 00:00 | m 00:00; mins 1000, 0, 1000 (23:58 and 23:59 of D-1, 00:00) | 2 m 1000 (turned up across midnight); the others 0 |
| N5 | read at a fire | mins 1000, 0, 1000; a row of 5,000 dollars at +20; fire at +30 | 1000, the value of m; known_at -2 |
| N6 | too little history | m 00:01; the rows of D-1 not given | every setting FEW_POINTS, not stale |
| N7 | some coins unseen | ETH stops at -61; mins BTC 1000, 0, 1000 and ETH 0, 0, 500 | 1000: the market reads 1000, 0, 1000 (ETH out at m) |
| N8 | arrives after e | mins 1000, 0, 1000; a row stamped -10 received at +30 | 1000: unchanged |

**The shape's own cases:**

| Case | Edge | Planted | Expected |
|---|---|---|---|
| E1 | turned up | mins 1000, 0, 1000 | 2 m 1000; 5, 15, 60 m 0 (their early halves are flat); known_at -2 |
| E2 | turned down | mins 0, 1000, 0 | 2 m -1000 |
| E3 | early half exactly flat | mins 500, 500, 1000 | 2 m 0: a = 0 has no sign |
| E4 | late half exactly flat | mins 1000, 0, 0 | 2 m 0 |
| E5 | same sign | mins 0, 500, 1500 | 2 m 0 |
| E6 | 5 m halves of 3 | mins 3000, 2000, 1000, 0, 1000, 2000 | 5 m 1000; 2 m 0 (rises in both halves) |
| E7 | the step between the 5 m halves | mins 3000, 2000, 1000, 5000, 6000, 7000 | 5 m 1000: the jump from j 2 to j 3 is in neither half |
| E8 | 15 m halves of 8 | 700, 600, ..., 0 at m - 15 to m - 8, then 100, ..., 800 | 15 m 100; 2, 5, 60 m 0 |
| E9 | 60 m halves share m - 30 | 100 x the distance from m - 30, at m - 60 to m | 60 m 100; 15 m 0 |
| E10 | rounding up | 7 dollars at m - 15, 1 dollar at m | 15 m 0.083333 (1/12) |
| E11 | rounding, turned down | 7 dollars at m - 8, 1 dollar at m - 7 | 15 m -0.083333 |
| E12 | no flat band | series 0.000001, 0, 5 | 2 m 5: a tiny fall still has a sign |
| E13 | an older point empty | series TRADES_HOLE, 0, 1000 | 2 m FEW_POINTS, not stale |
| E14 | last minute of D | m 23:59; mins 1000, 0, 1000 | 2 m 1000 |
| E15 | flags pass | USDC missing, no rate base, the row of m repeated (2000 at m) | 2 m 2000, flagged DUPLICATE_ROW, NO_RATE_BASE, USDC_MISSING on BTC |
| E16 | an older flag | the row of m - 2 repeated (2000 there) | 2 m 1000, no flag |
| E17 | coin input at a fire | ef_liq_long_5s; mins 1000, 0, 1000; 5,000 dollars at +28; fire at +30 | BTC 1000: the minute rows |
| E18 | fire on a minute end | mins 1000, 0, 1000; fire at +0 | 1000: the two calls agree |
| E19 | a full day | market input | 1,440 rows per setting |
| E20 | a full day | coin input ef_liq_long_5s | 1,440 rows for BTC |


The fire id form (FID):

| case | edge | planted | expected |
|---|---|---|---|
| E21 | two fires of one coin at one second and microsecond (CUSUM_W30 and CUSUM_W40) | roster:BTC,ETH; mins:BTC:sell:1000,0,1000; liq:r9:BTC:T:20:sell:1:5000:21 | S01 rows=2 at BTC, m + 30.94 s: at()'s row twice, equal but fid=BTC_1787313630_w30 and fid=BTC_1787313630_w40 |

The built day at every minute end (SH2):

| case | edge | planted | expected |
|---|---|---|---|
| E22 | the built day at every minute end, the fire rows beside (the plant of E21: two fires of one coin at one moment, CUSUM_W30 and CUSUM_W40) | roster:BTC,ETH; mins:BTC:sell:1000,0,1000; liq:r9:BTC:T:20:sell:1:5000:21 | S01 rows=1442: MARKET, 1,440 minute rows (a market input: the default ef_dl_liq_min_usd) without a fid (day()'s rows), and the two fires' rows at BTC, m + 30.94 s, fid=BTC_1787313630_w30 and fid=BTC_1787313630_w40 (1,440 + 2, the fire rows on the fire's coin BTC) |

## 5. Test cases (run in the test step)

| Test | What runs | Passes when |
|---|---|---|
| T1 Edge cases | each case planted as raw liquidation files (plant_A1_v1.py) and read through A1's day() and at(), or as a series, then through prod_SHAPE_TURN_v1 (prove_SHAPE_TURN_v1.py) | every setting the case is about gives its exact answer, flags and stated stamps |
| T2 Two readings | each case through the independent reading (oracle_SHAPE_TURN_v1.py, on the input reading of oracle_SHAPE_SLOPE_v1.py), checked by edges_check_shape_v1.py | it equals the hand answer |
| T3 Real day | 17 Sep 2026: the 8 test inputs (A1's day rows of 17 and 16 Sep), every coin and the market, every setting at every minute end | every row equals the reading's recompute on the same rows, written apart from the producer |
| T4 Stamps and empties | every row of T3 through stamp_rows | the 8 stamps filled; empty never 0; known_at never after as_of |
| T5 Same bytes | day() run twice on the same rows | the same hash |
| T6 Levels | from T3 | the scale per input written into part 1 (not run in edition 1) |
| Breaks | one rule of the producer changed in memory (prove_SHAPE_TURN_v1.py --break) | every break fails some case |

**Results (the JUDGE lane, 4 Oct 2026, on the files of this edition):**
- T2: edges_check_shape_v1.py --selftest: SELFTEST: ALL EXPECTATIONS HOLD; EDGES SHAPE_TURN: 32 cases, 4 settings: PASS.
- T1: 32 cases planted and run through prod_SHAPE_TURN_v1 (root judge_scratch/plants_SH_TURN_r1): PASS in 13.4 s.
- Breaks, each caught: B1 an exact 0 counted as a sign (rule 5): 6 failures; B2 the early half ends at m0 - h, not m0 - (w - h) (rule 3): 2 (E7, E10); B3 the early slope given, not the late (rule 5): 18; B4 the read at e takes the minute end after e (rule 9): 5.
- T3, 17 Sep 2026: the 8 test inputs from A1's day rows of 17 and 16 Sep: 1,670,400 values against the reading run on the same rows: 0 differ. The values are not mostly 0: the market's long input turns at 582, 431, 714 and 769 of its 1,440 minute ends (2, 5, 15, 60 m); the coins' 60 s long input at 1,845, 511, 2,113 and 8,274 of 69,120. at(e) at 5 moments for up to 3 coins of each input: 400 of 400 reads equal the day row of the last full minute.
- T4: 1,670,400 rows stamped, 0 bad; the stamper refuses a value beside a reason and a known_at after as_of.
- T5: day() twice gives the same hash for each of the 8 inputs.
- Time: day() for the 8 inputs 9.2 s, 1,670,400 rows; a coin input with 48 coins 1.5 to 1.6 s.
- T6: not run in edition 1.

**T5 hashes (edition 2).** day(20260917) of each test input on A1's day rows of 17 and 16 Sep, hashed by prove_SHAPE_TURN_v1.digest (sha256 of repr(sorted(out.items())), 16 hex): recorded twice the same by the test runs of 4 to 5 Oct 2026 ($HOME/judge_scratch/plants_SH_T3_TURN_c3; copied into ${DATA_DRIVE}/judge_scratch/work_SH1/RECORDED_T5_SHAPES_20260917.tsv a26ec0912e7b3588) and computed again in the build job 6299 of 5 Oct 2026: EQUAL, 8 of 8.

| Input | A1 setting | T5 hash |
|---|---|---|
| ef_liq_long_5s | S01 | 61e786e392378ec8 |
| ef_liq_short_5s | S02 | 9c833d9fe062e715 |
| ef_liq_long_30s | S03 | 5453b781cc23151d |
| ef_liq_short_30s | S04 | 5f44a136705fcdab |
| ef_liq_long_60s | S05 | 1a012c7b252ae615 |
| ef_liq_short_60s | S06 | 0472f996a22f9db7 |
| ef_dl_liq_min_usd | S12 | f24c631ebe40eb32 |
| ef_dl_liq_min_short_usd | S13 | 3a055dc25417edff |

Joined (sha16 of 'input=hash;' in this order; the l0b manifest's t5_hash on 17 Sep): 40972ed06772c99a.

**Built days (edition 2; the owner's ruling 4 of 5 Oct 2026: at the fires only; ruling 1: the engine's CUSUM EXHAUSTION triggers).** ${DATA_DRIVE}/volat_l0b/<D>/SHAPE_TURN.tsv.gz, written through l0b_write_v1.py (6f2f1dbd37ef68f7) by the driver ${DATA_DRIVE}/judge_scratch/work_SH1/drive_l0b_SHAPE_TURN.py on sh1_common_v1.py (896c8f760e10e792): one row per fire, test input and name of at() (name A1.<input setting>.<setting>[.<variant>], coin the fire's, as_of_us the fire's t). Before each write: the inputs (A1's day of D and D-1, and its read at each fire, computed in the job as the tests did) equal to the built A1 file of D; T5 per input (17 Sep); T3 at the fires against the test's own recompute of a read at e; the day computed a second time from the start: the same text; every row stamped. After: the files read back alone (check_file_SH1_v1.py 36e5398a7f580b13): form 0 faults.

| Day | Job | Verdict | Fires | Rows | file_sha16 | text_sha16 | T3 at the fires |
|---|---|---|---|---|---|---|---|
| 20260917 | 6299 | EQUAL | 213 | 6,096 | 22ad88e1dfcef73a | f519ecd4fd1ae14d | 6,096 rows, 0 differ |
| 20260720 | 6300 | NO_T5 (second run the same text) | 115 | 3,680 | 38b88736ae9618d2 | f2cafe2708db7559 | 3,680 rows, 0 differ |

### FID, 5 Oct 2026: the tests of edition 3

| test | how | result |
|---|---|---|
| T2 | edges_check_v14 --producer SHAPE_TURN --tag SHAPE_TURN --card ../registers/CARD_SHAPE_TURN_V3.md --selftest, job 6666 | in hb/FID.txt and the package return |
| T1 | work_FID/pair_fid_v4.py (4c3166c2f8672e38), job 6636: case E21 through prod_SHAPE_TURN_v2 (P1 one fid per row, the planted fire's; P2 the two fires' rows equal but the fid; P3 the flags = join(the producer's flags, fid); P4 keys unique); the cases before E21: edition 1's T1 stands, day() and at() are its own function objects (identity printed True) | E21 PASS |
| breaks | job 6636: FB1 20 failures; FB2 16 failures; FB3 0 failures | FB1 CAUGHT, FB2 CAUGHT, FB3 NOT CAUGHT (FB3, the fid in place of the flags, is seen only where the case's rows carry a flag) |
| T3 20260917 | job 6627 (the l0b driver of the edition before, this edition's rows, into a scratch root; work_FID/t3_fid_v4.py against the built file and the fire list read apart): F1 6096 rows equal but the flag, the flags = join(old, fid); F2 every fid an engine CUSUM EXHAUSTION trigger of its coin, at or before its row; F3 keys unique; F4 1 pairs at one coin and microsecond | PASS |
| T3 20260720 | job 6628 (the l0b driver of the edition before, this edition's rows, into a scratch root; work_FID/t3_fid_v4.py against the built file and the fire list read apart): F1 3680 rows equal but the flag, the flags = join(old, fid); F2 every fid an engine CUSUM EXHAUSTION trigger of its coin, at or before its row; F3 keys unique; F4 3 pairs at one coin and microsecond | PASS |
| T4 20260917 | job 6659 (work_FID/t4_fid_v1.py on the written day): every row through prod_stamper_v2 with this edition's producer files | 6096 rows stamped, 0 refused, 0 without a fid: PASS |
| T4 20260720 | job 6659 (work_FID/t4_fid_v1.py on the written day): every row through prod_stamper_v2 with this edition's producer files | 3680 rows stamped, 0 refused, 0 without a fid: PASS |
| T5 20260917 | day() hash in job 6627, against the recorded T5 | 40972ed06772c99a EQUAL (recorded 40972ed06772c99a); the written text 6693ef68f95a5c87 (the rebuild must give the same text) |
| T5 20260720 | day() hash in job 6628, against the recorded T5 | f1d7e6c56f05e06d NO_T5 (recorded None); the written text f25c8e866281c57d (the rebuild must give the same text) |
| scale (T6) | unchanged: part 1 of edition 2 | the values are edition 1's |

### SH2, 5 Oct 2026: the tests of edition 4

| test | how | result |
|---|---|---|
| T2 | edges_check_v14 --producer SHAPE_TURN --tag SHAPE_TURN --card ../registers/CARD_SHAPE_TURN_V4.md --selftest, job 6802 | in hb/SH2.txt and the package return (run on this file) |
| T1 new case | work_SH2/t1_sh2_v1.py (61fa64b3413f3926), job 6790: case E22 planted by the prover, through prod_SHAPE_TURN_v2 (day(), at(), fire_row()) and sh2_common_v1.assemble (S1 to S5) | T1 SH2 SHAPE_TURN E22: PASS (0 faults, 3.3 s); BREAK SB1 (the fire rows left out): 5 failures: CAUGHT; BREAK SB2 (the minute rows left out (ruling 4's form)): 9 failures: CAUGHT; BREAK SB3 (the first fire's fid joined on every minute row): 12 failures: CAUGHT; BREAK SB4 (the minute rows of the fire's coin only): 9 failures: CAUGHT |
| T1 counted cases | work_SH2/t1old_sh2_v1.py (e3e9a0690867c5c0), job 6790: every case of EDGES_SHAPE_TURN_V3 but E21 and E22 (their own tools), through the prover's one() on prod_SHAPE_TURN_v1 (edition 2's day() and at()), the workers loading the producer in their initializer; the prover's breaks | T1 SHAPE_TURN: 32 cases planted (4.6 s) and run through prod_SHAPE_TURN_v1: PASS (9.2 s); BREAK B1 (an exact 0 counted as a sign (rule 5)): 6 failures: CAUGHT; BREAK B2 (the early half ends at m0 - h, not m0 - (w - h) (rule 3)): 2 failures: CAUGHT; BREAK B3 (the early slope given, not the late (rule 5)): 18 failures: CAUGHT; BREAK B4 (the read at e takes the minute end after e (rule 9)): 5 failures: CAUGHT |
| T1 fire id case | work_FID/pair_fid_v4.py (4c3166c2f8672e38), job 6790: case E21 on EDGES_SHAPE_TURN_V3 | T1 FID SHAPE_TURN E21: PASS (0 faults, 4.3 s); BREAK FB1 (the fid left out): 20 failures: CAUGHT; BREAK FB2 (the fid without its window): 16 failures: CAUGHT; BREAK FB3 (the fid in place of the flags): 0 failures: NOT CAUGHT |
| T3 20260917 | job 6784: work_SH2/drive_sh2_SHAPE_TURN_v1.py into a scratch root (its proof before the write), then work_SH2/t3_sh2_v2.py (4f6b81c539c5a771, written apart: the reading through the prover's own T3 comparison) on the written file | driver: P1 417600 rows of the 8 A1 settings against the built A1 file (417600 rows, prod_A1_v2.py c9f813ba60f4ac20): 0 differ; P3 TURN 20260917: 6096 rows (every name) against the day() row of the last full minute, 0 differ []; P5 1676496 rows stamped (minute rows and fire rows), 0 bad; P6 1670400 minute rows, 6096 fire rows, 32 names; 0 faults []; P7 6096 rows with a fid here, 6096 rows in ${DATA_DRIVE}/volat_l0b/20260917/SHAPE_TURN.tsv.gz EQUAL LINE FOR LINE; P4 SECOND RUN: 1676496 rows, text ab3c1dc7bd126176 against ab3c1dc7bd126176: THE SAME TEXT (46.6 s); P2 T5 TURN 20260917: joined computed 40972ed06772c99a, recorded 40972ed06772c99a: EQUAL; written 20260917 SHAPE_TURN EQUAL rows 1676496 file_sha16 86f3a8e71b08bec1 text_sha16 ab3c1dc7bd126176 (129 s); checker: TURN 20260917: 1670400 minute rows (1670400 setting rows checked against the reading, their variants beside), 6096 fire rows; M1 0 differ; M2 0 grid faults; M3 fire rows EQUAL; M4 0 key faults; T4 1676496 rows stamped, 0 bad: PASS (85 s) |
| T3 20260720 | job 6783: work_SH2/drive_sh2_SHAPE_TURN_v1.py into a scratch root (its proof before the write), then work_SH2/t3_sh2_v2.py (4f6b81c539c5a771, written apart: the reading through the prover's own T3 comparison) on the written file | driver: P1 434880 rows of the 8 A1 settings against the built A1 file (434880 rows, prod_A1_v2.py c9f813ba60f4ac20): 0 differ; P3 TURN 20260720: 3680 rows (every name) against the day() row of the last full minute, 0 differ []; P5 1743200 rows stamped (minute rows and fire rows), 0 bad; P6 1739520 minute rows, 3680 fire rows, 32 names; 0 faults []; P7 3680 rows with a fid here, 3680 rows in ${DATA_DRIVE}/volat_l0b/20260720/SHAPE_TURN.tsv.gz EQUAL LINE FOR LINE; P4 SECOND RUN: 1743200 rows, text 307502c5bd711d9a against 307502c5bd711d9a: THE SAME TEXT (50.4 s); P2 T5 TURN 20260720: joined computed f1d7e6c56f05e06d, recorded None: NO_T5; written 20260720 SHAPE_TURN NO_T5 rows 1743200 file_sha16 6be86bc7fb9c21e6 text_sha16 307502c5bd711d9a (138 s); checker: TURN 20260720: 1739520 minute rows (1739520 setting rows checked against the reading, their variants beside), 3680 fire rows; M1 0 differ; M2 0 grid faults; M3 fire rows EQUAL; M4 0 key faults; T4 1743200 rows stamped, 0 bad: PASS (89 s) |
| T4 | the T3 jobs: every row of the written file through the producer's stamp_rows (the driver's P5 before the write, the checker's T4 on the file) | 17 Sep: 1676496 rows stamped, 0 bad; 20 Jul: 1743200 rows stamped, 0 bad |
| T5 | the driver's P2 (day() of each input hashed as the tests hash it) and P4 (the whole day again from the start, hashed in the writer's order) | 17 Sep computed 40972ed06772c99a, recorded 40972ed06772c99a: EQUAL; 20 Jul computed f1d7e6c56f05e06d, recorded None: NO_T5; the second run the same text on both days (17 Sep ab3c1dc7bd126176, 20 Jul 307502c5bd711d9a): the build of 20 Jul must write the text 307502c5bd711d9a |
| measure | the T3 run of 20 Jul (job 6783), the 8 test inputs | SHAPE_TURN 20260720: rows 1743200 (minute 1739520, fire 3680), names 32, coins 51, file 10.6 MB (10593352 bytes); build 54.4 s = A1 inputs 30.0 + day() 17.6 + fire values and rows 1.9 + write 5.0; peak memory 1641 MB (this process), 217 MB (largest finished child); job 138 s; the build job's own numbers in work_SH2/REPORT_SH2_V1.md |
| scale (T6) | unchanged | the values are edition 1's |

### A1E, 6 Oct 2026: the tests of edition 5 (the build's A1 through prod_A1_v2: work_A1E/sh1_common_fid_v3.py 168acda94cbd9d8e, work_A1E/sh2_common_v2.py a277cfa4fd891e16, work_A1E/drive_sh2_SHAPE_TURN_v2.py 37ceb58e14ad22cb, run as in force by work_DB2/drivers_v3/drive_db2_ruled_v1.py 193b740d31eebcd5 in module mode; producer unchanged, code/prod_SHAPE_TURN_v2.py 96fb17cbd20ab972; logs in ${DATA_DRIVE}/judge_scratch/work_A1E)

| test | how | result |
|---|---|---|
| T2 | edges_check_v14.py e19171305bb52189 --producer SHAPE_TURN --tag SHAPE_TURN --card (this card) --selftest, from code/ with registers/EDGES_SHAPE_TURN_V4.tsv aa342e9bf8ae643b and the reading code/oracle_SHAPE_TURN_v2.py 7967e1699f65fe9b (both first checked as drafts in the scratch copy work_A1E/t2s, as STEP3_TEST_SKILL_V4 says); control: the V3 cases with this reading fail only at N1a's stated stamps | SELFTEST: ALL EXPECTATIONS HOLD; EDGES SHAPE_TURN: 34 cases, 4 settings: PASS (logs work_A1E/t2s/T2S_TURN_draft.log, T2S_TURN_ctl_V3cases.log; on this file work_A1E/T2F_SHAPE_TURN.log) |
| T1 | code/prove_SHAPE_TURN_v2.py 7b55d89d5a215702 (= prove_SHAPE_TURN_v1 with A1 through code/prod_SHAPE_INPUT_v2.py 982139790a3cefea, that is prod_A1_v2) on registers/EDGES_SHAPE_TURN_V4.tsv, 2 workers, in the workspace (fork: the prover loads the producer in main, so the Mac's spawn pool cannot run it) | every case the prover counts PASS, N1a included: 32 of 32; the 2 cases with their own tools (E21 the fire id form, E22 the built day at every minute end; rows= answers) are not run by the prover, as for the edition before (job 6790: work_FID/pair_fid_v4.py and work_SH2/t1_sh2_v1.py, PASS); they carry no A1 stamp, and the built days of job 8299 match the finals row for row (log work_A1E/T1_SH_TURN_v2.log) |
| Breaks | code/prove_SHAPE_TURN_v2.py --break, every case, in the workspace (fork) | B1 an exact 0 counted as a sign (rule 5): 6 failures; B2 the early half ends at m0 - h, not m0 - (w - h) (rule 3): 2 (E7, E10); B3 the early slope given, not the late (rule 5): 18; B4 the read at e takes the minute end after e (rule 9): 5: all caught, each count equal to the edition before's (the 2 own-tool cases fail in every run and are not counted; logs work_A1E/BRK_SH_TURN_v2_B<n>.log) |
| T3 14 Jul | P1 INPUTS of the build's common part (a1_inputs, then input_check against the built A1 file volat_l0b/20260714/A1.tsv.gz, prod_A1_v2), job 8299; the full build of 14 Jul cannot run: registers/RULED_FIRES_V2.tsv has no 14 Jul row and no shape was built on 6 to 19 Jul | sh1_common_fid_v3: 434,880 rows of the 8 A1 settings, 0 differ (the check passes); the control sh1_common_fid_v2 (prod_A1_v1): 164 differ, stale 0 where A1 says 1 (a build would stop there) |
| T3 20, 21 Jul | the full chain into the test root work_A1E/test_S_8299 (job 8299), each day against its final volat_l0b/<D>/SHAPE_TURN.tsv.gz | 20 Jul: 1,743,200 rows; P1 0 differ; P3 3,680 fire rows 0 differ; rows after the banner 59921c0149ae3463 and t5 f1d7e6c56f05e06d: EQUAL. 21 Jul: 1,742,624 rows; P1 0 differ; P3 3,104 fire rows 0 differ; rows 4c54c2fc5693ed91 and t5 904127dea266b071: EQUAL |
| T3 17 Sep | the same chain (job 8299) | 1,676,496 rows; P1 417,600 rows 0 differ; P3 6,096 fire rows 0 differ; P2 T5 40972ed06772c99a EQUAL to the recorded T5 (work_SH1/RECORDED_T5_SHAPES_20260917.tsv) |
| T4 | the chain's P5 (every row through stamp_rows) and awk over the 3 test files (job 8356) | P5: 0 bad on each day; awk: 5,162,320 rows, 0 faults (8 fields, as_of and known_at filled, known_at never after as_of, stale 0 or 1, never a value beside a reason, never an empty without one) |
| T5 | the chain's P4 (the whole day again from the start) | THE SAME TEXT on each day: 20 Jul 307502c5bd711d9a, 21 Jul ebe9baaed78867e9, 17 Sep ab3c1dc7bd126176 |

### A1E, 6 Oct 2026: the tests of edition 6 (code/prod_SHAPE_TURN_v4.py 5822909d6765268d: an import-only edition, THE FAST PATH of FOR ALL 21:41:50Z; logs in ${DATA_DRIVE}/judge_scratch/work_A1E)

| test | how | result |
|---|---|---|
| T1, T2 | carried: the same rules, cases (34) and reading as the edition before (the core differs from edition 1's only in its import lines) | T1 32 of 32 (2f, prove_SHAPE_TURN_v2 on EDGES_SHAPE_TURN_V4.tsv); T2 on this card: SELFTEST: ALL EXPECTATIONS HOLD |
| day() byte-equal | job 8645 (exit 0, 1,328 s, peak 3,314 MB, 5.9 cores): per day the 37-coin A1 built by prod_A1_v3 (its driver work_CLK/drivers/drive_l0b_A1v3_day.py ae79c1a9f18ef63a) into a version root, then this kind through the new chain in a pool member context (drive_db2_ruled_v1 module mode, DB2_PE = A1E's test list work_A1E/gE/PE_TEST_A1E_V1.tsv bfbbbd98da5b3d87), against the in-force chain's file of the same day (jobs 8546 c and 8587, A1 built by prod_A1_v2) | P1 0 differ (A1 read in the version root), P3 0, P4 THE SAME TEXT, P5 0, P6 0, VERDICT; rows after the banner 20 Jul 25ff08ef516e6669, 21 Jul 71384f45cfdc9d38: equal to the in force: PASS |
| T5 | job 8645: P4, the second run of the day in the same job | THE SAME TEXT, each day: PASS |

INSTALL PASS SHAPE_TURN prod_SHAPE_TURN_v4.py 5822909d6765268d IMPORT FAST PATH PASS jobs 8645
