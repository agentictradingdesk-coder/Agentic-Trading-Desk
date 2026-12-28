# SHAPE_SLOPE: the card (edition 5)

**Edition 7 (A1E for the JUDGE, 6 Oct 2026, board gE; FOR A1E 21:52:59Z and 22:09:31Z: an import-only edition)** = CARD_SHAPE_SLOPE_V6.md (e02c736528702076) with this one line: the producer is the wrapper code/prod_SHAPE_SLOPE_v4.py fcccd41926fbbd7a on the core code/prod_SHAPE_SLOPE_v3.py b2b15fbe5e6911c3 (= edition 1's core with only its input layer code/prod_SHAPE_INPUT_v3.py dabaccb2c2a437b9: A1 through code/edition_loader_v1.py 175ef84d1e97c41a, A = EL.load('A1'), and A1's day rows read at the minute ends only, A1 edition 5 writing 5 s and 30 s rows too); the build chain work_A1E/sh1_common_fid_v5.py 2c33ef2a6edcd561, work_A1E/sh2_common_v4.py 1b9fa40d1737ae35 and work_A1E/drive_sh2_SHAPE_SLOPE_v4.py f3f3ab6ec69b6ec8 (the producer by EL.load('SHAPE_SLOPE'), the prover code/prove_SHAPE_SLOPE_v3.py aa0c74178a916244, its reading code/oracle_SHAPE_SLOPE_v2.py 49b595d6272c2644 by name). Every rule, value, setting, name and case unchanged (registers/EDGES_SHAPE_SLOPE_V4.tsv a5e2fed9930065d3).

**Edition 6 (A1E for the JUDGE, 6 Oct 2026, board PLAN_v54 item 2f)** = CARD_SHAPE_SLOPE_V5.md (feafa3d03c3a2144) with this one line and one answer: the built day's A1 inputs (the Source of part 3: A1's day rows of D and D-1, and A1's at() at each fire) are computed through A1's edition in force, code/prod_A1_v2.py c9f813ba60f4ac20 (CARD_A1_V4.md rule 16: every A1 value at a moment when the whole market's liquidation stream has been silent over T = 960 s is stale), by the build's common part ${DATA_DRIVE}/judge_scratch/work_A1E/sh1_common_fid_v3.py 168acda94cbd9d8e (= work_FID/sh1_common_fid_v2.py 7bc7ac363ab9cb95 with prod_A1_v2), so the build's P1 INPUTS check meets the built A1 file on a day with a rule 16 minute; case N1a's answer follows A1 rule 16: stale (its plant has no liquidation row, so A1 stamps the empty input stale and rule 4 passes an empty input's stale through; registers/EDGES_SHAPE_SLOPE_V4.tsv a5e2fed9930065d3, the reading code/oracle_SHAPE_SLOPE_v2.py 49b595d6272c2644, the cases run by code/prove_SHAPE_SLOPE_v2.py 5d40a5781fc364e2 on code/prod_SHAPE_INPUT_v2.py 982139790a3cefea); producer unchanged (code/prod_SHAPE_SLOPE_v2.py 5052471c53405c1e); every rule, setting and other case unchanged.

**Edition 5 (SH2, the JUDGE lane, 5 Oct 2026, package SH2, board item 1t)** = CARD_SHAPE_SLOPE_V4.md (fe06616541a2f2b0) plus THE BUILT DAY AT EVERY MINUTE END (the owner's RULED 1 of 5 Oct 2026, 17:10Z, judge1_20260906/work/_judge_scratch/OWNER_RULINGS_20261005_CLOCK_V1.md 4746a192316f94e1: ruling 4 (the shapes at the fires only) reversed), nothing else changed: who reads the built day (part 1), the built day's rows (part 2), rule 17 (part 3), case E20 (part 4), the tests of this edition (part 5, at the end). Producer unchanged: code/prod_SHAPE_SLOPE_v2.py (5052471c53405c1e), whose day() already gives every setting and variant at the 1,440 minute ends of D (edition 1's day()); the built day's writer is the driver ${DATA_DRIVE}/judge_scratch/work_SH2/drive_sh2_SHAPE_SLOPE_v1.py (8ea4bc6d633d83a5) on work_SH2/sh2_common_v1.py (a972148cb5bc45b5), which takes the fire rows from FID's proven work_FID/sh1_common_fid_v2.py (7bc7ac363ab9cb95), imported, never copied. Settings registers/SETTINGS_SHAPE_SLOPE_V1.tsv and the reading unchanged; edges registers/EDGES_SHAPE_SLOPE_V3.tsv (0b2bfa95afb76612). Staged: 20 Jul's 8 test inputs first, built and measured; the other 190 inputs only with the owner's yes after that measure.

**Edition 4 (FID, the JUDGE lane, 5 Oct 2026, package FID, board item 1g)** = CARD_SHAPE_SLOPE_V3.md (e4d12ffc7a39935c) plus THE FIRE ID FORM, nothing else changed: rule 16 (part 3), the built day's rows (part 2), case E19 (part 4), the tests of this edition (part 5, at the end). Producer: code/prod_SHAPE_SLOPE_v2.py (5052471c53405c1e) = code/prod_SHAPE_SLOPE_v1.py (505ef3d641d8b12d) imported whole and checked by its sha16 at import (every value, row, call and stamp of that edition unchanged), plus fire_row(F, r); the form's one helper code/l0b_fire_form_v1.py (ddabd763d8519738). Settings registers/SETTINGS_SHAPE_SLOPE_V1.tsv and the reading code/oracle_SHAPE_SLOPE_v1.py unchanged (the new case is a structure case: its exact flags are checked by T1).


Edition 3 = edition 2 (1e374be56348c5e3) with two things added at the end of part 5, nothing else changed (SH1, the JUDGE lane, 5 Oct 2026, package SH1): the T5 hashes of 17 Sep per test input (the pass rule: T5 written into the card), and the days built by the owner's ruling 4 of 5 Oct 2026 (the shapes at the fires only, one row per fire).

Producer SHAPE_SLOPE: 792 metrics in 4 settings (one per window, each over the 198 inputs). Input: any producer's values; the input is a setting. Test inputs: the 8 that A1 makes. Status: defined, built and tested by the JUDGE lane, 4 Oct 2026 (PAPER F258, brief registers/BRIEF_SHAPES_V1.md); every OPEN choice is applied with its option A and listed for the JUDGE (part 3).

Edition 2 = edition 1 (ebf7c734472d461b) with one number corrected in part 5: the reads at e are 400 of 400 (the 2 market inputs: 5 moments x 4 settings; the 6 coin inputs: 5 moments x 3 coins x 4 settings), not 440; found when the checks of this card were run again at the second resume (4 Oct 2026, 23:17 to 23:23 UTC), where every test of part 5 gave its result again. Nothing else changed.

## 1. Purpose and meaning

**What it is.** How fast one input was moving over a fixed trailing window of 2, 5, 15 or 60 minutes: the least-squares slope through the input's values at the minute ends of the window that ends at the last full minute, in the input's own unit per minute (dollars per minute for A1's inputs). One number per coin (a coin input) or for the market (a market input), at each of the 1,440 minute ends of a day and at a moment the caller names.

**What it is used.** Is the input rising, falling or flat now, and over which span: the number the shape word RISING, FALLING or FLAT is cut. TURN is built on it.

**How to read it.**
- Above 0: the input rose over the window; below 0: it fell; 0: the line through the points is flat. Empty is never 0: the reason says why.
- The unit is the input's unit per minute: 450 on a dollar input = the line gains 450 dollars a minute.
- Compare a slope with the same input's own slopes: a 60 m slope of the market's dollars and a 2 m slope of one coin's 5 s window live on different scales.
- Thin where the input is mostly 0 (a coin's 5 s liquidation window): most windows hold no non-zero point and the slope is 0.
- At a fire it is the slope of the last full minute: the window ends at the minute end that closes the minute before the fire's minute.

**Who reads it.** Left out of this copy: which of our strategies and labels read these settings, and how. (The empty lines keep the line numbers that other documents name.)





**Who reads the built day (edition 5, SH2: every reader checked).** No producer reads the shapes' built files: registers/L0B_READER_MAP_V2.tsv (772838d595f234d1) has no row that reads a SHAPE file; no WORDS family reads a shape (registers/SETTINGS_WORDS_V6.tsv: its family SHAPE is an outcome family of the truth producers, not these numbers); the shapes are fifths NO in CLK's table (registers/METRIC_CLOCK_FIFTHS_V1.tsv b2fe2847661005db), so FIFTHS and LEVELS read none; the brief's census finds no reader of the 4,804 metrics. Three tools read the built rows and must change with this edition (hb/SH2.txt, its FOR lines): the day checker code/day_complete_v10.py (718deb675444bdd6: FORMS_CARD gives the shapes the form EVENT only, and its check B6 wants a fid on every row of an EVENT name: the minute rows have none), the UI (V1.50 riders 6 and 8: "these files have no 1,440-minute grid", "a row without a fid in a fire file is shown as NO_FID"), and the day build of other days (registers/L0B_EDITIONS_V7.tsv runs FID's driver for the shapes). A reader keyed by (name, coin, as_of_us, fid) gets, with a fid, exactly the fire rows of edition 4.

**The five decisions.** Left out of this copy: which setting helps with the entry, the side, fade or ride, the exit and the why. Every card has to say it for all five. (The empty lines keep the line numbers.)









**The settings.**

| Setting | Window | Points | Value | Inputs | Metrics |
|---|---|---|---|---|---|
| S01 | 2 m | 3 minute ends | slope per minute | the 198 inputs | ES.<input>__SLOPE_2m |
| S02 | 5 m | 6 minute ends | slope per minute | the 198 inputs | ES.<input>__SLOPE_5m |
| S03 | 15 m | 16 minute ends | slope per minute | the 198 inputs | ES.<input>__SLOPE_15m |
| S04 | 60 m | 61 minute ends | slope per minute | the 198 inputs | ES.<input>__SLOPE_60m |

Every SLOPE row of REST_CLASSES_V1 (e4721f099c15a968, class shape, family SLOPE) is in exactly one setting: 4 x 198 = 792. The inputs are listed in registers/SETTINGS_SHAPE_SLOPE_V1.tsv: 190 resolve to a basic number; 8 are NOT FOUND, inputs with no producer, whose metrics stay empty until one exists: ef_range_300s, ef_range_300s_fix, mkt_breadth, mkt_breadth_n, mkt_mkt_funding, mkt_mkt_oi_n, mkt_mkt_spread, mkt_mkt_taker.

**The scale and the limits.** Filled by the test run (T6).

## 2. Inputs and outputs

**Inputs**, for a day D:

| Input | What | Days read |
|---|---|---|
| the input setting | one setting of a producer, named by its input name: its day rows, one per coin (a coin input) or for the market at each of the 1,440 minute ends, each (coin or MARKET, as_of, value or empty, known_at, stale, empty_reason, flags) | D, and D-1 for the windows that cross 00:00 |

The 8 test inputs (A1's settings, registers/SETTINGS_A1_V2.tsv; the input name is REST_CLASSES_V1's input, the resolved name its input_resolved):

| Input name | Resolves to | A1 setting | Scope | Read at |
|---|---|---|---|---|
| ef_liq_long_5s | EF.ef_liq_long_5s | S01 | coin | fire second |
| ef_liq_short_5s | EF.ef_liq_short_5s | S02 | coin | fire second |
| ef_liq_long_30s | EF.ef_liq_long_30s | S03 | coin | fire second |
| ef_liq_short_30s | EF.ef_liq_short_30s | S04 | coin | fire second |
| ef_liq_long_60s | EF.ef_liq_long_60s | S05 | coin | fire second |
| ef_liq_short_60s | EF.ef_liq_short_60s | S06 | coin | fire second |
| ef_dl_liq_min_usd | long_liq_60s | S12 | market | minute end |
| ef_dl_liq_min_short_usd | short_liq_60s | S13 | market | minute end |

**Outputs**, per setting:
- For each coin the input has rows for (a coin input), or the market (a market input): a value at each of the 1,440 minute ends of D (00:00 to 23:59), and at a moment the caller names (the value of the last full minute). A value is a decimal number with at most 6 decimals, or empty with its reason. A coin the input gives no row for gets no row.
- With every value, the 8 stamps (A1's table):

| Stamp | Content |
|---|---|
| producer | SHAPE_SLOPE, its input layer and stamper, each with sha16 |
| source | the input producer's manifest of every file it read, by name and sha16, and the input name |
| as_of | the minute end valued (the day call), or the last full minute (a read at e) |
| known_at | the latest known_at of the points the value used; an empty value: as_of |
| age_at_entry | at a fire: the fire second less as_of |
| max_staleness | 60 s |
| stale | true when the value is empty because it passes through an input reason that is stale (the input's own stale) |
| empty_reason | none, or the reason |

- Beside, switched off: '<setting>.endtoend_off', the slope from the two end points (OPEN F, option B). Not built: a window ending at the fire second (OPEN W, option B).
- Empty reasons: passed through from the input NO_ROSTER, NO_FILE, TRADES_HOLE, THIN_FEED, BAD_INPUT, ALL_COINS_EMPTY; the shape's own FEW_POINTS
- Flags: the newest point's flags pass through, here A1's USDC_MISSING, DUPLICATE_ROW, NO_RATE_BASE, BAD_INPUT

- **The built day (FID, rule 16)**: fire_row(F, r) gives the row the l0b driver writes for one fire F from at()'s row r of that fire (SH1's form, one row per fire, input and name: ruling 4): the fire's coin, the fire's t, at()'s value and stamps, the flags with fid=<the fire's fid> after them. Every row of a fire carries 'fid=<fid>' after its flags; the fid is the row's key, not a code of its value, so the reasons and flags lines of this part are unchanged.
- **The built day at every minute end (SH2, rule 17)**: the l0b file holds, per input and name, day()'s rows at the 1,440 minute ends of D for every coin the input's rows of D hold (a coin input) or for MARKET (a market input), without a fid, and beside them, under the same name, the fire rows of rule 16 unchanged; written by work_SH2/drive_sh2_SHAPE_SLOPE_v1.py through l0b_write_v1.py. A reader keys a row by (name, coin, as_of_us, fid): with a fid, a fire's row (edition 4's rows, line for line); without, a minute row.

## 3. Where the information comes from, and how it is processed

**Source.** The input producer's two calls: its day rows of D and D-1 (A1: prod_A1_v1.day()), read once; nothing else. The old code (shapes.py of words_frozen_20260912_v6, a2b3663496747909) is kept to check later, never a source of a definition or a level.

**Processing.** Each line is a requirement; its ruling is in brackets. w is the window in minutes (2, 5, 15, 60); m0 is the minute end valued.
1. Per coin or market: a coin's slope uses that coin's rows of the input alone, the market's the MARKET rows alone (brief 4: one function over any producer's values).
2. The points: the w + 1 minute ends m0 - w, m0 - w + 1, ..., m0, one minute apart, numbered j = 0 (m0 - w) to j = w (m0) (OPEN W).
3. A window that crosses 00:00 reads the input's rows of D-1 (OPEN N; as A1 rule 13).
4. The newest point (m0) empty: the slope is empty with that point's reason and stale; no flag (brief: an empty input passes its reason through).
5. Any other point empty, or with no row (the rows of D-1 not given, or a coin with no row there): the slope is empty FEW_POINTS, not stale (OPEN P).
6. The value: the least-squares slope of the points against j: the sum over j of (2j - w) x_j, divided by w(w+1)(w+2)/6, computed exactly; for w = 2 this is (x_2 - x_0) / 2 (OPEN F).
7. Rounded once, at the end, half up (a half goes away from 0), to 6 decimals; shown without trailing zeros, and 0 as 0 (OPEN R; as A1 rule 2).
8. An input value is taken exactly as the input gives it (A1: whole dollars).
9. Flags: the newest point's flags; an empty value carries none (OPEN G; as A1 rule 10).
10. known_at: the latest known_at of the w + 1 points; an empty value: as_of.
11. The day call: every setting at each of the 1,440 minute ends of D, per coin and for the market as the input gives them (m0 = the minute end).
12. The read at e: the value of m0 = the last full minute end at or before e; nothing after m0 is read; as_of = m0 (the record, STAMPING_ARCHITECTURE_V1 line 31: the last minute read is the one before the fire minute; as A1 rule 12).
13. No flat band inside the number: the band that cuts RISING, FALLING and FLAT belongs to the word's reader (OPEN B).
14. Beside, switched off: '.endtoend_off' = (x_w - x_0) / w under rules 2 to 5 and 7 (OPEN F, option B).
15. The input's day is read once per call; no clock, no randomness, no file written: the same rows give the same bytes.

**OPEN choices** (no record decides; A is applied, B is for the JUDGE):

| Id | Choice | A (applied) | B |
|---|---|---|---|
| W | window edges | the w + 1 minute ends from m0 - w to m0: the line spans the whole window, on the minute rows the record names | the w + 1 moments e - w, ..., e back from the fire second, each a read of the input at that moment (not built: w + 1 reads at moments that are not minute ends) |
| N | a window across 00:00 | reads the input's rows of D-1 (the windows are fixed and trailing) | stops at 00:00: FEW_POINTS until the window fits in D |
| P | a point missing | every point needed, else FEW_POINTS | the points with a value, at least 2 |
| F | what the slope is fitted on | the least-squares line through all w + 1 points | the two end points only: (x_w - x_0) / w (beside) |
| R | rounding | 6 decimals, half away from 0 | 4 decimals |
| G | flags | the newest point's | the union of every point's |
| B | the flat band | none in the number | a band the owner sets, applied in the number |
| U | unit | per minute (windows comparable) | per window (the slope times w) |

16. **The fire id form** (FID): flags carries fid=<fid> of the row's fire: every row of the built day that belongs to a fire carries 'fid=<fid>' after any flag already there, comma joined (l0b_fire_form_v1.join), an empty row too (the row's key, not a word about its value), exactly one per row; the fid exactly as prod_reader_fire_list_v1.py writes it (the engine log's fid: <COIN>_<whole second>, with _w30 or _w40 for CUSUM_W30 and CUSUM_W40); a reader keys a fire row by (name, coin, as_of_us, fid). The fire is the one whose moment at() was read at. [the JUDGE's fire id form for every package, 5 Oct 2026, board item 1g; the owner's ruling 17 (both rows kept) now for every producer; DRAFT_UI_INTERFACE_V1_50_RIDER8_FIRE_ID.md]

17. **The built day at every minute end** (SH2): the l0b file of a day D holds, for each input and each name of day() ('A1.<input setting>.<setting>[.<variant>]'), day()'s row at each of the 1,440 minute ends of D, for every coin the input's rows of D hold (a coin input) or for MARKET (a market input), exactly as day() gives it, with no fid (a minute row belongs to no fire); and beside them, under the same name, the fire rows of rule 16 unchanged (one per fire, input and name of at(), through fire_row(): the fire's coin and t, fid=<fid> after the flags). Inside a name the minute rows come first, then the fire rows in the fire list's order; the one writer sorts by name, coin, as_of_us and keeps that order in a tie (a fire on its coin at a whole minute end: the minute row, then the fire row). The rows with a fid are exactly the fire rows of edition 4, line for line; the rows without are the minute rows. Staged: 20 Jul's 8 test inputs (A1 S01 to S06, S12, S13) first, built and measured; the other 190 inputs only with the owner's yes after that measure. [the owner's RULED 1 of 5 Oct 2026, 17:10Z, judge1_20260906/work/_judge_scratch/OWNER_RULINGS_20261005_CLOCK_V1.md 4746a192316f94e1: ruling 4 (the shapes at the fires only) reversed; part 1 of this card: "at each of the 1,440 minute ends of a day"; CLK's Q1, registers/METRIC_CLOCK_FIFTHS_V1.md 4df6216667b98088]

## 4. Edge cases

Each case is a small planted input and its exact answer (registers/EDGES_SHAPE_SLOPE_V1.tsv holds them as data). D = 2026-08-21, m = 12:00 unless m:HH:MM; roster BTC and ETH unless said; times in seconds from m. The input is ef_dl_liq_min_usd (A1 S12, the market's long dollars of the 60 s at each minute end) unless the case names another. A1 runs underneath (raw liquidation rows planted with plant_A1_v1.py): 'mins:BTC:sell:a,b,c' plants one sell row of a, b, c dollars (price 1, amount a) in the minutes ending at m - 2, m - 1 and m, each stamped 2 s before its minute end and received at its stamp, so the input reads a, b, c there and 0 at every other minute end. A 'series' case gives the input's values straight to the shape (no A1 underneath; the other minute ends have no row), said in its note.

**Shared input cases** (N3: the producer uses no floor; its own edges are E2 to E5):

| Case | Edge | Planted | Expected |
|---|---|---|---|
| N1a | input empty NO_FILE | coin input ef_liq_long_60s; BTC's USDT file of D missing | every setting empty NO_FILE, stale (A1 rule 16: no liquidation row, the stream silent) |
| N1b | input empty TRADES_HOLE | coin input ef_liq_long_5s; BTC's trades stop 61 s before m | every setting empty TRADES_HOLE, stale |
| N1c | input empty THIN_FEED | roster BTC, thin | empty THIN_FEED, stale |
| N1d | input empty BAD_INPUT | coin input ef_liq_long_30s; a BTC row with no price at -4 | empty BAD_INPUT, not stale |
| N1e | input empty ALL_COINS_EMPTY | BTC stopped, ETH thin | empty ALL_COINS_EMPTY, stale |
| N1f | input empty NO_ROSTER | no roster file | empty NO_ROSTER |
| N2 | input 0 | no rows | 0 in every window; known_at m |
| N4 | across 00:00 | m 00:00; mins 100, 0, 300 (23:58 and 23:59 of D-1, 00:00) | 100; 45.714286; 8.235294; 0.624008 (the rows of D-1 read) |
| N5 | read at a fire | mins 100, 400, 1000; a row of 5,000 dollars at +20; fire at +30 | the value of m: 450; 180; 31.323529; 2.347964; the row after m not read |
| N6 | too little history | m 00:01; the rows of D-1 not given | every setting FEW_POINTS, not stale |
| N7 | some coins unseen | ETH stops at -61; mins BTC 100, 400, 1000 and ETH 50, 50, 50 | the market reads 150, 450, 1000: 425; 185.714286; 33.088235; 2.498678 |
| N8 | arrives after e | mins 100, 400, 1000; a row stamped -10 received at +30 | 450 and 180: unchanged |

**The shape's own cases:**

| Case | Edge | Planted | Expected |
|---|---|---|---|
| E1 | one rise, four windows | mins 100, 400, 1000 | 450; 180; 31.323529; 2.347964; known_at -2; end points beside: 450; 200; 66.666667; 16.666667 |
| E2 | 2 m edges | 9,999 at m - 3, 5,000 at m - 2 | 2 m: -2500 (m - 2 in, m - 3 out); -142.828571; 213.222059; 21.680222 |
| E3 | 5 m edges | 9,999 at m - 6, 5,000 at m - 5 | 2 m 0; 5 m -714.285714 (m - 5 in, m - 6 out); end points beside -1000 |
| E4 | 15 m edges | 9,999 at m - 16, 5,000 at m - 15 | 15 m -110.294118; 60 m 11.368905; end points beside -333.333333 |
| E5 | 60 m edges | 9,999 at m - 61, 5,000 at m - 60 | 60 m -7.932311; the others 0; end points beside -83.333333 |
| E6 | rounding | 1 dollar at m | 0.5; 0.142857 (1/7); 0.022059; 0.001586 |
| E7 | half up | series 0, 0, 0.000001 | 2 m 0.000001 (0.0000005 rounded up); 5 m FEW_POINTS |
| E8 | half away from 0 | series 0.000001, 0, 0 | 2 m -0.000001 |
| E9 | an older point empty | series TRADES_HOLE, 40, 50 | 2 m FEW_POINTS, not stale: an older reason is not passed through |
| E10 | empty just outside | series TRADES_HOLE, 30, 40, 50 | 2 m 10; 5 m FEW_POINTS |
| E11 | a fall inside a rise | mins 1000, 400, 100 | -450; 77.142857; 26.029412; 2.252776; end points beside 5 m 20 |
| E12 | last minute of D | m 23:59; mins 100, 400, 1000 | 450; 60 m 2.347964 |
| E13 | flags pass | USDC missing, no rate base, a repeated row at m | 950; 322.857143; flagged DUPLICATE_ROW, NO_RATE_BASE, USDC_MISSING on BTC |
| E14 | an older flag | the row of m - 2 repeated | 400; 182.857143; no flag |
| E15 | coin input at a fire | ef_liq_long_5s; a row of 5,000 dollars at +28; fire at +30 | BTC 450; 180: the minute rows, not the fire's 5 s |
| E16 | fire on a minute end | mins 100, 400, 1000; fire at +0 | 450; 2.347964: the two calls agree |
| E17 | a full day | market input | 1,440 rows per setting |
| E18 | a full day | coin input ef_liq_long_5s | 1,440 rows for BTC |


The fire id form (FID):

| case | edge | planted | expected |
|---|---|---|---|
| E19 | two fires of one coin at one second and microsecond (CUSUM_W30 and CUSUM_W40) | roster:BTC,ETH; mins:BTC:sell:100,400,1000; liq:r9:BTC:T:20:sell:1:5000:21 | S01 rows=2 at BTC, m + 30.94 s: at()'s row twice, equal but fid=BTC_1787313630_w30 and fid=BTC_1787313630_w40 |

The built day at every minute end (SH2):

| case | edge | planted | expected |
|---|---|---|---|
| E20 | the built day at every minute end, the fire rows beside (the plant of E19: two fires of one coin at one moment, CUSUM_W30 and CUSUM_W40) | roster:BTC,ETH; mins:BTC:sell:100,400,1000; liq:r9:BTC:T:20:sell:1:5000:21 | S01 rows=1442: MARKET, 1,440 minute rows (a market input: the default ef_dl_liq_min_usd) without a fid (day()'s rows), and the two fires' rows at BTC, m + 30.94 s, fid=BTC_1787313630_w30 and fid=BTC_1787313630_w40 (1,440 + 2, the fire rows on the fire's coin BTC) |

## 5. Test cases (run in the test step)

| Test | What runs | Passes when |
|---|---|---|
| T1 Edge cases | each case planted as raw liquidation files (plant_A1_v1.py) and read through A1's day() and at(), or as a series, then through prod_SHAPE_SLOPE_v1 (prove_SHAPE_SLOPE_v1.py) | every setting the case is about gives its exact answer, flags, stated stamps and stated variants |
| T2 Two readings | each case through the independent reading (oracle_SHAPE_SLOPE_v1.py, on oracle_A1_v1.a1() for the input), checked by edges_check_shape_v1.py (edges_check_v10.py with one change: it sorts the case ids N1a to N1f, on which v10 stops) | it equals the hand answer |
| T3 Real day | 17 Sep 2026: the 8 test inputs (A1's day rows of 17 and 16 Sep), every coin and the market, every setting and variant at every minute end | every row equals the reading's recompute on the same rows, written apart from the producer |
| T4 Stamps and empties | every row of T3 through stamp_rows | the 8 stamps filled; empty never 0; known_at never after as_of; the stamper refuses a value beside a reason and a known_at after as_of |
| T5 Same bytes | day() run twice on the same rows | the same hash |
| T6 Levels | from T3 | the scale per input written into part 1 (not run in edition 1) |
| Breaks | one rule of the producer changed in memory (prove_SHAPE_SLOPE_v1.py --break) | every break fails some case |


**Results (the JUDGE lane, 4 Oct 2026, on the files of this edition):**
- T2: edges_check_shape_v1.py --selftest: SELFTEST: ALL EXPECTATIONS HOLD; EDGES SHAPE_SLOPE: 30 cases, 4 settings: PASS. edges_check_v10.py cannot take this card: it sorts missing case ids by int(x[1:]) and stops on N1a; the copy changes that one line (and the name it prints).
- T1: 30 cases planted and run through prod_SHAPE_SLOPE_v1 (root judge_scratch/plants_SH_SLOPE_r1): PASS in 12.8 s.
- Breaks, each caught: B1 rounding half to even (rule 7): 2 failures (E7, E8); B2 the window starts one minute later (rule 2): 24; B3 FEW_POINTS marked stale (rule 5): 2 (N6, E9); B4 the read at e takes the minute end after e (rule 12): 10.
- T3, 17 Sep 2026: the 8 test inputs from A1's day rows of 17 and 16 Sep (48 coins for the 6 coin inputs, the market for 2): 1,670,400 values and their end-points variants against the reading run on the same rows: 0 differ. A1 gives no empty row for these inputs on this day, so T3 covers the valued path and the windows across 00:00; the empty paths are T1's. at(e) at 5 moments for 3 coins of each input: 400 of 400 reads equal the day row of the last full minute.
- T4: 3,340,800 rows stamped, 0 bad (value beside a reason, or known_at after as_of); the stamper refuses a value beside a reason and a known_at after as_of.
- T5: day() twice gives the same hash for each of the 8 inputs.
- Time: day() for the 8 inputs 7.8 s, 3,340,800 rows (values and variants); a coin input with 48 coins 1.3 s (on A1's rows, read once).
- T6: not run in edition 1; the scale and the limits stay to be filled.

**T5 hashes (edition 3).** day(20260917) of each test input on A1's day rows of 17 and 16 Sep, hashed by prove_SHAPE_SLOPE_v1.digest (sha256 of repr(sorted(out.items())), 16 hex): recorded twice the same by the test runs of 4 to 5 Oct 2026 ($HOME/judge_scratch/plants_SH_T3_SLOPE_c3; copied into ${DATA_DRIVE}/judge_scratch/work_SH1/RECORDED_T5_SHAPES_20260917.tsv a26ec0912e7b3588) and computed again in the build job 6297 of 5 Oct 2026: EQUAL, 8 of 8.

| Input | A1 setting | T5 hash |
|---|---|---|
| ef_liq_long_5s | S01 | d70dcf0a6fce4c5f |
| ef_liq_short_5s | S02 | bdda19372a7b3538 |
| ef_liq_long_30s | S03 | df0c394e40706021 |
| ef_liq_short_30s | S04 | 175ebcf6eb4ae73c |
| ef_liq_long_60s | S05 | 9443226c8c1fcc47 |
| ef_liq_short_60s | S06 | 679670ffc75be958 |
| ef_dl_liq_min_usd | S12 | 576d9f9cdac6e009 |
| ef_dl_liq_min_short_usd | S13 | 2f471240cb9bbdd9 |

Joined (sha16 of 'input=hash;' in this order; the l0b manifest's t5_hash on 17 Sep): 636b8f372f3cfa62.

**Built days (edition 3; the owner's ruling 4 of 5 Oct 2026: at the fires only; ruling 1: the engine's CUSUM EXHAUSTION triggers).** ${DATA_DRIVE}/volat_l0b/<D>/SHAPE_SLOPE.tsv.gz, written through l0b_write_v1.py (6f2f1dbd37ef68f7) by the driver ${DATA_DRIVE}/judge_scratch/work_SH1/drive_l0b_SHAPE_SLOPE.py on sh1_common_v1.py (896c8f760e10e792): one row per fire, test input and name of at() (name A1.<input setting>.<setting>[.<variant>], coin the fire's, as_of_us the fire's t). Before each write: the inputs (A1's day of D and D-1, and its read at each fire, computed in the job as the tests did) equal to the built A1 file of D; T5 per input (17 Sep); T3 at the fires against the test's own recompute of a read at e; the day computed a second time from the start: the same text; every row stamped. After: the files read back alone (check_file_SH1_v1.py 36e5398a7f580b13): form 0 faults.

| Day | Job | Verdict | Fires | Rows | file_sha16 | text_sha16 | T3 at the fires |
|---|---|---|---|---|---|---|---|
| 20260917 | 6297 | EQUAL | 213 | 12,192 | e89dd4aa8776211a | 0c0e632fb7aa404e | 12,192 rows, 0 differ |
| 20260720 | 6298 | NO_T5 (second run the same text) | 115 | 7,360 | 604d7a087896725f | 855b9e2991da6097 | 7,360 rows, 0 differ |

### FID, 5 Oct 2026: the tests of edition 4

| test | how | result |
|---|---|---|
| T2 | edges_check_v14 --producer SHAPE_SLOPE --tag SHAPE_SLOPE --card ../registers/CARD_SHAPE_SLOPE_V4.md --selftest, job 6666 | in hb/FID.txt and the package return |
| T1 | work_FID/pair_fid_v4.py (4c3166c2f8672e38), job 6636: case E19 through prod_SHAPE_SLOPE_v2 (P1 one fid per row, the planted fire's; P2 the two fires' rows equal but the fid; P3 the flags = join(the producer's flags, fid); P4 keys unique); the cases before E19: edition 1's T1 stands, day() and at() are its own function objects (identity printed True) | E19 PASS |
| breaks | job 6636: FB1 40 failures; FB2 32 failures; FB3 0 failures | FB1 CAUGHT, FB2 CAUGHT, FB3 NOT CAUGHT (FB3, the fid in place of the flags, is seen only where the case's rows carry a flag) |
| T3 20260917 | job 6625 (the l0b driver of the edition before, this edition's rows, into a scratch root; work_FID/t3_fid_v4.py against the built file and the fire list read apart): F1 12192 rows equal but the flag, the flags = join(old, fid); F2 every fid an engine CUSUM EXHAUSTION trigger of its coin, at or before its row; F3 keys unique; F4 1 pairs at one coin and microsecond | PASS |
| T3 20260720 | job 6626 (the l0b driver of the edition before, this edition's rows, into a scratch root; work_FID/t3_fid_v4.py against the built file and the fire list read apart): F1 7360 rows equal but the flag, the flags = join(old, fid); F2 every fid an engine CUSUM EXHAUSTION trigger of its coin, at or before its row; F3 keys unique; F4 3 pairs at one coin and microsecond | PASS |
| T4 20260917 | job 6659 (work_FID/t4_fid_v1.py on the written day): every row through prod_stamper_v2 with this edition's producer files | 12192 rows stamped, 0 refused, 0 without a fid: PASS |
| T4 20260720 | job 6659 (work_FID/t4_fid_v1.py on the written day): every row through prod_stamper_v2 with this edition's producer files | 7360 rows stamped, 0 refused, 0 without a fid: PASS |
| T5 20260917 | day() hash in job 6625, against the recorded T5 | 636b8f372f3cfa62 EQUAL (recorded 636b8f372f3cfa62); the written text c09409ee1e6951d2 (the rebuild must give the same text) |
| T5 20260720 | day() hash in job 6626, against the recorded T5 | a65082ecd93e0564 NO_T5 (recorded None); the written text 50f4c6c564cb5653 (the rebuild must give the same text) |
| scale (T6) | unchanged: part 1 of edition 3 | the values are edition 1's |

### SH2, 5 Oct 2026: the tests of edition 5

| test | how | result |
|---|---|---|
| T2 | edges_check_v14 --producer SHAPE_SLOPE --tag SHAPE_SLOPE --card ../registers/CARD_SHAPE_SLOPE_V5.md --selftest, job 6802 | in hb/SH2.txt and the package return (run on this file) |
| T1 new case | work_SH2/t1_sh2_v1.py (61fa64b3413f3926), job 6790: case E20 planted by the prover, through prod_SHAPE_SLOPE_v2 (day(), at(), fire_row()) and sh2_common_v1.assemble (S1 to S5) | T1 SH2 SHAPE_SLOPE E20: PASS (0 faults, 3.9 s); BREAK SB1 (the fire rows left out): 9 failures: CAUGHT; BREAK SB2 (the minute rows left out (ruling 4's form)): 17 failures: CAUGHT; BREAK SB3 (the first fire's fid joined on every minute row): 24 failures: CAUGHT; BREAK SB4 (the minute rows of the fire's coin only): 17 failures: CAUGHT |
| T1 counted cases | work_SH2/t1old_sh2_v1.py (e3e9a0690867c5c0), job 6790: every case of EDGES_SHAPE_SLOPE_V3 but E19 and E20 (their own tools), through the prover's one() on prod_SHAPE_SLOPE_v1 (edition 2's day() and at()), the workers loading the producer in their initializer; the prover's breaks | T1 SHAPE_SLOPE: 30 cases planted (5.3 s) and run through prod_SHAPE_SLOPE_v1: PASS (9.4 s); BREAK B1 (rounding half to even (rule 7)): 2 failures: CAUGHT; BREAK B2 (the window starts one minute later: w points (rule 2)): 24 failures: CAUGHT; BREAK B3 (FEW_POINTS marked stale (rule 5)): 2 failures: CAUGHT; BREAK B4 (the read at e takes the minute end after e (rule 12)): 10 failures: CAUGHT |
| T1 fire id case | work_FID/pair_fid_v4.py (4c3166c2f8672e38), job 6790: case E19 on EDGES_SHAPE_SLOPE_V3 | T1 FID SHAPE_SLOPE E19: PASS (0 faults, 2.5 s); BREAK FB1 (the fid left out): 40 failures: CAUGHT; BREAK FB2 (the fid without its window): 32 failures: CAUGHT; BREAK FB3 (the fid in place of the flags): 0 failures: NOT CAUGHT |
| T3 20260917 | job 6780: work_SH2/drive_sh2_SHAPE_SLOPE_v1.py into a scratch root (its proof before the write), then work_SH2/t3_sh2_v2.py (4f6b81c539c5a771, written apart: the reading through the prover's own T3 comparison) on the written file | driver: P1 417600 rows of the 8 A1 settings against the built A1 file (417600 rows, prod_A1_v2.py c9f813ba60f4ac20): 0 differ; P3 SLOPE 20260917: 12192 rows (every name) against the day() row of the last full minute, 0 differ []; P5 3352992 rows stamped (minute rows and fire rows), 0 bad; P6 3340800 minute rows, 12192 fire rows, 64 names; 0 faults []; P7 12192 rows with a fid here, 12192 rows in ${DATA_DRIVE}/volat_l0b/20260917/SHAPE_SLOPE.tsv.gz EQUAL LINE FOR LINE; P4 SECOND RUN: 3352992 rows, text e970d9f2e7d6af4f against e970d9f2e7d6af4f: THE SAME TEXT (69.3 s); P2 T5 SLOPE 20260917: joined computed 636b8f372f3cfa62, recorded 636b8f372f3cfa62: EQUAL; written 20260917 SHAPE_SLOPE EQUAL rows 3352992 file_sha16 4a77b2fbad4b787f text_sha16 e970d9f2e7d6af4f (229 s); checker: SLOPE 20260917: 3340800 minute rows (1670400 setting rows checked against the reading, their variants beside), 12192 fire rows; M1 0 differ; M2 0 grid faults; M3 fire rows EQUAL; M4 0 key faults; T4 3352992 rows stamped, 0 bad: PASS (109 s) |
| T3 20260720 | job 6779: work_SH2/drive_sh2_SHAPE_SLOPE_v1.py into a scratch root (its proof before the write), then work_SH2/t3_sh2_v2.py (4f6b81c539c5a771, written apart: the reading through the prover's own T3 comparison) on the written file | driver: P1 434880 rows of the 8 A1 settings against the built A1 file (434880 rows, prod_A1_v2.py c9f813ba60f4ac20): 0 differ; P3 SLOPE 20260720: 7360 rows (every name) against the day() row of the last full minute, 0 differ []; P5 3486400 rows stamped (minute rows and fire rows), 0 bad; P6 3479040 minute rows, 7360 fire rows, 64 names; 0 faults []; P7 7360 rows with a fid here, 7360 rows in ${DATA_DRIVE}/volat_l0b/20260720/SHAPE_SLOPE.tsv.gz EQUAL LINE FOR LINE; P4 SECOND RUN: 3486400 rows, text 14b78d842c0a591c against 14b78d842c0a591c: THE SAME TEXT (62.1 s); P2 T5 SLOPE 20260720: joined computed a65082ecd93e0564, recorded None: NO_T5; written 20260720 SHAPE_SLOPE NO_T5 rows 3486400 file_sha16 ac9958a5b3e54a55 text_sha16 14b78d842c0a591c (209 s); checker: SLOPE 20260720: 3479040 minute rows (1739520 setting rows checked against the reading, their variants beside), 7360 fire rows; M1 0 differ; M2 0 grid faults; M3 fire rows EQUAL; M4 0 key faults; T4 3486400 rows stamped, 0 bad: PASS (122 s) |
| T4 | the T3 jobs: every row of the written file through the producer's stamp_rows (the driver's P5 before the write, the checker's T4 on the file) | 17 Sep: 3352992 rows stamped, 0 bad; 20 Jul: 3486400 rows stamped, 0 bad |
| T5 | the driver's P2 (day() of each input hashed as the tests hash it) and P4 (the whole day again from the start, hashed in the writer's order) | 17 Sep computed 636b8f372f3cfa62, recorded 636b8f372f3cfa62: EQUAL; 20 Jul computed a65082ecd93e0564, recorded None: NO_T5; the second run the same text on both days (17 Sep e970d9f2e7d6af4f, 20 Jul 14b78d842c0a591c): the build of 20 Jul must write the text 14b78d842c0a591c |
| measure | the T3 run of 20 Jul (job 6779), the 8 test inputs | SHAPE_SLOPE 20260720: rows 3486400 (minute 3479040, fire 7360), names 64, coins 51, file 21.6 MB (21623845 bytes); build 65.9 s = A1 inputs 41.2 + day() 15.3 + fire values and rows 1.6 + write 7.8; peak memory 2849 MB (this process), 200 MB (largest finished child); job 209 s; the build job's own numbers in work_SH2/REPORT_SH2_V1.md |
| scale (T6) | unchanged | the values are edition 1's |

### A1E, 6 Oct 2026: the tests of edition 6 (the build's A1 through prod_A1_v2: work_A1E/sh1_common_fid_v3.py 168acda94cbd9d8e, work_A1E/sh2_common_v2.py a277cfa4fd891e16, work_A1E/drive_sh2_SHAPE_SLOPE_v2.py 1dec24e7d49455a7, run as in force by work_DB2/drivers_v3/drive_db2_ruled_v1.py 193b740d31eebcd5 in module mode; producer unchanged, code/prod_SHAPE_SLOPE_v2.py 5052471c53405c1e; logs in ${DATA_DRIVE}/judge_scratch/work_A1E)

| test | how | result |
|---|---|---|
| T2 | edges_check_v14.py e19171305bb52189 --producer SHAPE_SLOPE --tag SHAPE_SLOPE --card (this card) --selftest, from code/ with registers/EDGES_SHAPE_SLOPE_V4.tsv a5e2fed9930065d3 and the reading code/oracle_SHAPE_SLOPE_v2.py 49b595d6272c2644 (both first checked as drafts in the scratch copy work_A1E/t2s, as STEP3_TEST_SKILL_V4 says); control: the V3 cases with this reading fail only at N1a's stated stamps | SELFTEST: ALL EXPECTATIONS HOLD; EDGES SHAPE_SLOPE: 32 cases, 4 settings: PASS (logs work_A1E/t2s/T2S_SLOPE_draft.log, T2S_SLOPE_ctl_V3cases.log; on this file work_A1E/T2F_SHAPE_SLOPE.log) |
| T1 | code/prove_SHAPE_SLOPE_v2.py 5d40a5781fc364e2 (= prove_SHAPE_SLOPE_v1 with A1 through code/prod_SHAPE_INPUT_v2.py 982139790a3cefea, that is prod_A1_v2) on registers/EDGES_SHAPE_SLOPE_V4.tsv, 2 workers, in the workspace (fork: the prover loads the producer in main, so the Mac's spawn pool cannot run it) | every case the prover counts PASS, N1a included: 30 of 30; the 2 cases with their own tools (E19 the fire id form, E20 the built day at every minute end; rows= answers) are not run by the prover, as for the edition before (job 6790: work_FID/pair_fid_v4.py and work_SH2/t1_sh2_v1.py, PASS); they carry no A1 stamp, and the built days of job 8299 match the finals row for row (log work_A1E/T1_SH_SLOPE_v2.log). Control: the edition before's prover (A1 v1) on the V4 cases fails N1a S01, stale is true, the producer gives false (log work_A1E/T1_SH_SLOPE_v1ctl_V4.log) |
| Breaks | code/prove_SHAPE_SLOPE_v2.py --break, every case, in the workspace (fork) | B1 rounding half to even (rule 7): 2 failures (E7, E8); B2 the window starts one minute later (rule 2): 24; B3 FEW_POINTS marked stale (rule 5): 2 (N6, E9); B4 the read at e takes the minute end after e (rule 12): 10: all caught, each count equal to the edition before's (the 2 own-tool cases fail in every run and are not counted; logs work_A1E/BRK_SH_SLOPE_v2_B<n>.log) |
| T3 14 Jul | P1 INPUTS of the build's common part (a1_inputs, then input_check against the built A1 file volat_l0b/20260714/A1.tsv.gz, prod_A1_v2), job 8299; the full build of 14 Jul cannot run: registers/RULED_FIRES_V2.tsv has no 14 Jul row and no shape was built on 6 to 19 Jul | sh1_common_fid_v3: 434,880 rows of the 8 A1 settings, 0 differ (the check passes); the control sh1_common_fid_v2 (prod_A1_v1): 164 differ, stale 0 where A1 says 1 (a build would stop there) |
| T3 20, 21 Jul | the full chain into the test root work_A1E/test_S_8299 (job 8299), each day against its final volat_l0b/<D>/SHAPE_SLOPE.tsv.gz | 20 Jul: 3,486,400 rows; P1 0 differ; P3 7,360 fire rows 0 differ; rows after the banner 43d008d6305dae5a and t5 a65082ecd93e0564: EQUAL. 21 Jul: 3,485,248 rows; P1 0 differ; P3 6,208 fire rows 0 differ; rows d6898ca81b44ac7c and t5 5b8fe2be1154c4b9: EQUAL |
| T3 17 Sep | the same chain (job 8299) | 3,352,992 rows; P1 417,600 rows 0 differ; P3 12,192 fire rows 0 differ; P2 T5 636b8f372f3cfa62 EQUAL to the recorded T5 (work_SH1/RECORDED_T5_SHAPES_20260917.tsv) |
| T4 | the chain's P5 (every row through stamp_rows) and awk over the 3 test files (job 8356) | P5: 0 bad on each day; awk: 10,324,640 rows, 0 faults (8 fields, as_of and known_at filled, known_at never after as_of, stale 0 or 1, never a value beside a reason, never an empty without one) |
| T5 | the chain's P4 (the whole day again from the start) | THE SAME TEXT on each day: 20 Jul 14b78d842c0a591c, 21 Jul aa118d7e61a11232, 17 Sep e970d9f2e7d6af4f |

### A1E, 6 Oct 2026: the tests of edition 7 (code/prod_SHAPE_SLOPE_v4.py fcccd41926fbbd7a: an import-only edition, THE FAST PATH of FOR ALL 21:41:50Z; logs in ${DATA_DRIVE}/judge_scratch/work_A1E)

| test | how | result |
|---|---|---|
| T1, T2 | carried: the same rules, cases (32) and reading as the edition before (the core differs from edition 1's only in its import lines) | T1 30 of 30 (2f, prove_SHAPE_SLOPE_v2 on EDGES_SHAPE_SLOPE_V4.tsv); T2 on this card: SELFTEST: ALL EXPECTATIONS HOLD |
| day() byte-equal | job 8645 (exit 0, 1,328 s, peak 3,314 MB, 5.9 cores): per day the 37-coin A1 built by prod_A1_v3 (its driver work_CLK/drivers/drive_l0b_A1v3_day.py ae79c1a9f18ef63a) into a version root, then this kind through the new chain in a pool member context (drive_db2_ruled_v1 module mode, DB2_PE = A1E's test list work_A1E/gE/PE_TEST_A1E_V1.tsv bfbbbd98da5b3d87), against the in-force chain's file of the same day (jobs 8546 c and 8587, A1 built by prod_A1_v2) | P1 0 differ (A1 read in the version root), P3 0, P4 THE SAME TEXT, P5 0, P6 0, VERDICT; rows after the banner 20 Jul e3805acbb83661e4, 21 Jul e6cc73247bf7a685: equal to the in force: PASS |
| T5 | job 8645: P4, the second run of the day in the same job | THE SAME TEXT, each day: PASS |

INSTALL PASS SHAPE_SLOPE prod_SHAPE_SLOPE_v4.py fcccd41926fbbd7a IMPORT FAST PATH PASS jobs 8645
