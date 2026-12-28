# SHAPE_PCTL24H: the card (edition 4)

**Edition 6 (A1E for the JUDGE, 6 Oct 2026, board gE; FOR A1E 21:52:59Z and 22:09:31Z: an import-only edition)** = CARD_SHAPE_PCTL24H_V5.md (6cd42f9a2f76f704) with this one line: the producer is the wrapper code/prod_SHAPE_PCTL24H_v4.py f607aaafd4cdc289 on the core code/prod_SHAPE_PCTL24H_v3.py e5e53dd7136e0854 (= edition 1's core with only its input layer code/prod_SHAPE_INPUT_v3.py dabaccb2c2a437b9: A1 through code/edition_loader_v1.py 175ef84d1e97c41a, A = EL.load('A1'), and A1's day rows read at the minute ends only, A1 edition 5 writing 5 s and 30 s rows too); the build chain work_A1E/sh1_common_fid_v5.py 2c33ef2a6edcd561, work_A1E/sh2_common_v4.py 1b9fa40d1737ae35 and work_A1E/drive_sh2_SHAPE_PCTL24H_v4.py d7511e34f93ea32e (the producer by EL.load('SHAPE_PCTL24H'), the prover code/prove_SHAPE_PCTL24H_v3.py b7cbbb6fa3b90898, its reading code/oracle_SHAPE_PCTL24H_v2.py 7810fa84fd1b024c by name). Every rule, value, setting, name and case unchanged (registers/EDGES_SHAPE_PCTL24H_V4.tsv 51a9de446716e082).

**Edition 5 (A1E for the JUDGE, 6 Oct 2026, board PLAN_v54 item 2f)** = CARD_SHAPE_PCTL24H_V4.md (0646015a7b2b05fe) with this one line and one answer: the built day's A1 inputs (the Source of part 3: A1's day rows of D and D-1, and A1's at() at each fire) are computed through A1's edition in force, code/prod_A1_v2.py c9f813ba60f4ac20 (CARD_A1_V4.md rule 16: every A1 value at a moment when the whole market's liquidation stream has been silent over T = 960 s is stale), by the build's common part ${DATA_DRIVE}/judge_scratch/work_A1E/sh1_common_fid_v3.py 168acda94cbd9d8e (= work_FID/sh1_common_fid_v2.py 7bc7ac363ab9cb95 with prod_A1_v2), so the build's P1 INPUTS check meets the built A1 file on a day with a rule 16 minute; case N1a's answer follows A1 rule 16: stale (its plant has no liquidation row, so A1 stamps the empty input stale and rule 3 passes an empty input's stale through; registers/EDGES_SHAPE_PCTL24H_V4.tsv 51a9de446716e082, the reading code/oracle_SHAPE_PCTL24H_v2.py 7810fa84fd1b024c, the cases run by code/prove_SHAPE_PCTL24H_v2.py cee9da023e80a073 on code/prod_SHAPE_INPUT_v2.py 982139790a3cefea); producer unchanged (code/prod_SHAPE_PCTL24H_v2.py 580ec454ce717b21); every rule, setting and other case unchanged.

**Edition 4 (SH2, the JUDGE lane, 5 Oct 2026, package SH2, board item 1t)** = CARD_SHAPE_PCTL24H_V3.md (128d7574906bc336) plus THE BUILT DAY AT EVERY MINUTE END (the owner's RULED 1 of 5 Oct 2026, 17:10Z, judge1_20260906/work/_judge_scratch/OWNER_RULINGS_20261005_CLOCK_V1.md 4746a192316f94e1: ruling 4 (the shapes at the fires only) reversed), nothing else changed: who reads the built day (part 1), the built day's rows (part 2), rule 17 (part 3), case E21 (part 4), the tests of this edition (part 5, at the end). Producer unchanged: code/prod_SHAPE_PCTL24H_v2.py (580ec454ce717b21), whose day() already gives every setting and variant at the 1,440 minute ends of D (edition 1's day()); the built day's writer is the driver ${DATA_DRIVE}/judge_scratch/work_SH2/drive_sh2_SHAPE_PCTL24H_v1.py (8d09d3e311194235) on work_SH2/sh2_common_v1.py (a972148cb5bc45b5), which takes the fire rows from FID's proven work_FID/sh1_common_fid_v2.py (7bc7ac363ab9cb95), imported, never copied. Settings registers/SETTINGS_SHAPE_PCTL24H_V1.tsv and the reading unchanged; edges registers/EDGES_SHAPE_PCTL24H_V3.tsv (ff0b484600c5c320). Staged: 20 Jul's 8 test inputs first, built and measured; the other 190 inputs only with the owner's yes after that measure.

**Edition 3 (FID, the JUDGE lane, 5 Oct 2026, package FID, board item 1g)** = CARD_SHAPE_PCTL24H_V2.md (570e0ac1fd4ec507) plus THE FIRE ID FORM, nothing else changed: rule 16 (part 3), the built day's rows (part 2), case E20 (part 4), the tests of this edition (part 5, at the end). Producer: code/prod_SHAPE_PCTL24H_v2.py (580ec454ce717b21) = code/prod_SHAPE_PCTL24H_v1.py (1d4262f104524224) imported whole and checked by its sha16 at import (every value, row, call and stamp of that edition unchanged), plus fire_row(F, r); the form's one helper code/l0b_fire_form_v1.py (ddabd763d8519738). Settings registers/SETTINGS_SHAPE_PCTL24H_V1.tsv and the reading code/oracle_SHAPE_PCTL24H_v1.py unchanged (the new case is a structure case: its exact flags are checked by T1).


Edition 2 = edition 1 (0029de7dd87e7396) with two things added at the end of part 5, nothing else changed (SH1, the JUDGE lane, 5 Oct 2026, package SH1): the T5 hashes of 17 Sep per test input (the pass rule: T5 written into the card), and the days built by the owner's ruling 4 of 5 Oct 2026 (the shapes at the fires only, one row per fire).

Producer SHAPE_PCTL24H: 224 metrics in 2 settings (the value over the 198 inputs, the count over 26). Input: any producer's values; the input is a setting. Test inputs: the 8 that A1 makes. Status: defined, built and tested by the JUDGE lane, 4 Oct 2026 (PAPER F258, brief registers/BRIEF_SHAPES_V1.md); every OPEN choice is applied with its option A and listed for the JUDGE (part 3).

## 1. Purpose and meaning

**What it is.** Where the input's value at the fire stands among the input's own values at the earlier minute ends of the same day: the percent of those base values strictly below the fire value, from 0 (none below) to 100 (all below). Beside it, a count: how many base points it used. One number per coin (a coin input) or for the market (a market input), at each of the 1,440 minute ends of a day and at a moment the caller names.

**What it is used for.** Is the input high or low against its own day so far. The record names PCTL24H among the readings that existed before 27 Jul 2026 (BUILD_EXPECTATIONS_20260727_V1 line 56) and among the fire-value readings that compare the value at the fire with the same day's history up to the fire minute (STAMPING_ARCHITECTURE_V1 line 32). It is none of the five shape words of the owner's vocabulary (F6625); these metrics are numbers, not words.

**How to read it.**
- 90 = 90% of the day's earlier minute ends were strictly below the fire value. 0 = none below: the fire value is at or under the day's lowest so far. 100 = above every earlier value. Empty is never 0: the reason says why.
- A value equal to the fire value is not below: an input mostly at 0 (a coin's 5 s liquidations) reads 0 at a fire value of 0, and any value above 0 reads at least the share of zeros.
- Early in the day the base is short: read the count beside it. At 00:00 the base is empty: FEW_POINTS.
- The base is the same UTC day from 00:00, not the trailing 24 hours (the record's line; OPEN D).
- At a fire the fire value is the input's own read at the fire second (a fire-second input) or its last full minute (a minute-end input).

**Who reads it.** Left out of this copy: which of our strategies and labels read these settings, and how. (The empty lines keep the line numbers that other documents name.)





**Who reads the built day (edition 4, SH2: every reader checked).** No producer reads the shapes' built files: registers/L0B_READER_MAP_V2.tsv (772838d595f234d1) has no row that reads a SHAPE file; no WORDS family reads a shape (registers/SETTINGS_WORDS_V6.tsv: its family SHAPE is an outcome family of the truth producers, not these numbers); the shapes are fifths NO in CLK's table (registers/METRIC_CLOCK_FIFTHS_V1.tsv b2fe2847661005db), so FIFTHS and LEVELS read none; the brief's census finds no reader of the 4,804 metrics. Three tools read the built rows and must change with this edition (hb/SH2.txt, its FOR lines): the day checker code/day_complete_v10.py (718deb675444bdd6: FORMS_CARD gives the shapes the form EVENT only, and its check B6 wants a fid on every row of an EVENT name: the minute rows have none), the UI (V1.50 riders 6 and 8: "these files have no 1,440-minute grid", "a row without a fid in a fire file is shown as NO_FID"), and the day build of other days (registers/L0B_EDITIONS_V7.tsv runs FID's driver for the shapes). A reader keyed by (name, coin, as_of_us, fid) gets, with a fid, exactly the fire rows of edition 3.

**The five decisions.** Left out of this copy: which setting helps with the entry, the side, fade or ride, the exit and the why. Every card has to say it for all five. (The empty lines keep the line numbers.)









**The settings.**

| Setting | Kind | Base | Value | Inputs | Metrics |
|---|---|---|---|---|---|
| S01 | value | the minute ends of D before the fire value | percent of the base strictly below the fire value | 198 | ES.<input>__PCTL24H |
| S02 | count | as S01 | base points used | 26 | ES.<input>__pctl24h_n |

Every PCTL24H row of REST_CLASSES_V1 (e4721f099c15a968, class shape, family PCTL24H) is in exactly one setting: 198 + 26 = 224. The inputs are listed in registers/SETTINGS_SHAPE_PCTL24H_V1.tsv (the 26 of S02 there too, the same 26 as BURST's plain count): 8 of the 198 are NOT FOUND, inputs with no producer: ef_range_300s, ef_range_300s_fix, mkt_breadth, mkt_breadth_n, mkt_mkt_funding, mkt_mkt_oi_n, mkt_mkt_spread, mkt_mkt_taker. Of the 8 test inputs, the 6 coin inputs carry the count; the two market inputs carry the value only (the producer gives the count for any input).

**The scale and the limits.** Filled by the test run (T6).

## 2. Inputs and outputs

**Inputs**, for a day D: the day rows of D of one setting of a producer (the rows of D-1 are never read: the base is the same day), and for a read at a moment e the input producer's read at e (the fire value). The same 8 test inputs as SHAPE_SLOPE part 2 (A1 S01 to S06, the coin inputs; S12 and S13, the market inputs).

**Outputs**, per setting:
- For each coin the input has rows for, or the market: a value at each of the 1,440 minute ends of D (00:00 to 23:59) and at a moment the caller names. A value (S01) is a decimal number from 0 to 100 with at most 6 decimals, a count (S02) a whole number; either may be empty with its reason.
- With every value, the 8 stamps (A1's table): producer SHAPE_PCTL24H with its input layer and stamper, each with sha16; source the input producer's manifest and the input name; as_of the minute end valued (the day call) or the fire value's own as_of (a read at e: the fire second for a fire-second input, the last full minute for a minute-end input); known_at the latest known_at of the fire value and the base points used, an empty value as_of; age_at_entry at a fire the fire second less as_of; max_staleness 60 s; stale only through a stale input reason (the input's own stale); empty_reason.
- Beside, switched off: 'S01.with_newest_off', the base read as the record's line words it, the history up to the last full minute, so that at a minute end the fire value is also in its own base (OPEN H, option B).
- Empty reasons: passed through from the input NO_ROSTER, NO_FILE, TRADES_HOLE, THIN_FEED, BAD_INPUT, ALL_COINS_EMPTY; the shape's own FEW_POINTS
- Flags: the fire value's flags pass through, here A1's USDC_MISSING, DUPLICATE_ROW, NO_RATE_BASE, BAD_INPUT

- **The built day (FID, rule 16)**: fire_row(F, r) gives the row the l0b driver writes for one fire F from at()'s row r of that fire (SH1's form, one row per fire, input and name: ruling 4): the fire's coin, the fire's t, at()'s value and stamps, the flags with fid=<the fire's fid> after them. Every row of a fire carries 'fid=<fid>' after its flags; the fid is the row's key, not a code of its value, so the reasons and flags lines of this part are unchanged.
- **The built day at every minute end (SH2, rule 17)**: the l0b file holds, per input and name, day()'s rows at the 1,440 minute ends of D for every coin the input's rows of D hold (a coin input) or for MARKET (a market input), without a fid, and beside them, under the same name, the fire rows of rule 16 unchanged; written by work_SH2/drive_sh2_SHAPE_PCTL24H_v1.py through l0b_write_v1.py. A reader keys a row by (name, coin, as_of_us, fid): with a fid, a fire's row (edition 3's rows, line for line); without, a minute row.

## 3. Where the information comes from, and how it is processed

**Source.** The input producer's day rows of D and its read at e, each read once; nothing else. The old code (shapes.py of words_frozen_20260912_v6, a2b3663496747909) is kept to check later, never a source of a definition or a level.

**Processing.** Each line is a requirement; its ruling is in brackets.
1. Per coin or market, as SLOPE rule 1: a coin's value uses that coin's rows alone, the market's the MARKET rows alone.
2. The fire value F and its moment tau, as BURST rule 2: in the day call at a minute end P, the input's row at P (tau = P); in a read at e, the input's read at e (tau = its as_of: e for a fire-second input, the last full minute for a minute-end input).
3. F empty: the value, its variant and the count empty with F's reason and stale; no flag (brief: an empty input passes its reason through).
4. The base: the minute ends of D, 00:00 onwards, strictly before tau; no minute end of D-1 (the record, STAMPING_ARCHITECTURE_V1 line 32: the same day's history; OPEN D, OPEN H).
5. Only base points with a value count; a base minute end that is empty or has no row is skipped (OPEN P).
6. n = the number of base points with a value: the count S02 (OPEN C).
7. b = the number of the n base values strictly below F; a base value equal to F is not below (OPEN K).
8. The value: 100 x b / n, exact, rounded once, half away from 0, to 6 decimals; shown without trailing zeros (0 as 0, 100 as 100) (OPEN U; OPEN R as SLOPE rule 7).
9. n = 0: the value empty FEW_POINTS, not stale; the count is 0 (OPEN M).
10. Flags: F's flags on every valued row (the value, its variant, the count); an empty row carries none. known_at: the latest known_at of F and the base points with a value (every one of them places F); an empty row: as_of.
11. The day call: every setting at each of the 1,440 minute ends of D, as_of the minute end.
12. The read at e: as rule 2; as_of = tau. A minute-end input gives the value of its last full minute.
13. Beside, switched off: 'S01.with_newest_off' = rules 4 to 10 with the base taken up to and including the minute end at tau when tau is a minute end (OPEN H, option B); equal to the value when tau is not a minute end.
14. No band and no bar inside the number: a word cut from it belongs to its reader.
15. The input's rows are read once per call; no clock, no randomness, no file written: the same rows give the same bytes.

**OPEN choices** (no record decides; A is applied, B is for the JUDGE):

| Id | Choice | A (applied) | B |
|---|---|---|---|
| D | the day | the same UTC day from 00:00 (the record's line: the same day's history up to the fire minute) | the trailing 24 hours, the name's 24H: the 1,440 minute ends before tau, those of D-1 from its rows |
| K | how it ranks | the share strictly below (as TENURE's bands): a fire value at the day's lowest reads 0 | the midrank: strictly below plus half the base values equal to F (a 0 on a day of zeros reads 50) |
| H | the base's last point | strictly before the fire value: never the fire value itself (as BURST A) | the record's line read word for word: the history up to the last full minute, which at a minute end holds the fire value (beside) |
| U | the unit | percent, 0 to 100 (the name: a percentile) | a share, 0 to 1 |
| P | a base point empty | skipped; the count says how many were used | every point needed, else FEW_POINTS |
| C | what the count counts | the base points with a value | every base minute end, with a value or not |
| M | the fewest points | 1 (a rank needs one point) | a minimum the owner sets |
| R, G | rounding; flags | as SLOPE A (6 decimals, half away from 0; the fire value's flags) | as SLOPE B |

16. **The fire id form** (FID): flags carries fid=<fid> of the row's fire: every row of the built day that belongs to a fire carries 'fid=<fid>' after any flag already there, comma joined (l0b_fire_form_v1.join), an empty row too (the row's key, not a word about its value), exactly one per row; the fid exactly as prod_reader_fire_list_v1.py writes it (the engine log's fid: <COIN>_<whole second>, with _w30 or _w40 for CUSUM_W30 and CUSUM_W40); a reader keys a fire row by (name, coin, as_of_us, fid). The fire is the one whose moment at() was read at. [the JUDGE's fire id form for every package, 5 Oct 2026, board item 1g; the owner's ruling 17 (both rows kept) now for every producer; DRAFT_UI_INTERFACE_V1_50_RIDER8_FIRE_ID.md]

17. **The built day at every minute end** (SH2): the l0b file of a day D holds, for each input and each name of day() ('A1.<input setting>.<setting>[.<variant>]'), day()'s row at each of the 1,440 minute ends of D, for every coin the input's rows of D hold (a coin input) or for MARKET (a market input), exactly as day() gives it, with no fid (a minute row belongs to no fire); and beside them, under the same name, the fire rows of rule 16 unchanged (one per fire, input and name of at(), through fire_row(): the fire's coin and t, fid=<fid> after the flags). Inside a name the minute rows come first, then the fire rows in the fire list's order; the one writer sorts by name, coin, as_of_us and keeps that order in a tie (a fire on its coin at a whole minute end: the minute row, then the fire row). The rows with a fid are exactly the fire rows of edition 3, line for line; the rows without are the minute rows. Staged: 20 Jul's 8 test inputs (A1 S01 to S06, S12, S13) first, built and measured; the other 190 inputs only with the owner's yes after that measure. [the owner's RULED 1 of 5 Oct 2026, 17:10Z, judge1_20260906/work/_judge_scratch/OWNER_RULINGS_20261005_CLOCK_V1.md 4746a192316f94e1: ruling 4 (the shapes at the fires only) reversed; part 1 of this card: "at each of the 1,440 minute ends of a day"; CLK's Q1, registers/METRIC_CLOCK_FIFTHS_V1.md 4df6216667b98088]

## 4. Edge cases

Each case is a small planted input and its exact answer (registers/EDGES_SHAPE_PCTL24H_V1.tsv holds them as data). The plant grammar, the day, m, the roster and the default input (ef_dl_liq_min_usd, A1 S12, a minute-end input) are SHAPE_SLOPE's (its part 4): 'mins:BTC:sell:a,b,c' gives the input a, b, c at m - 2, m - 1, m and 0 at every other minute end; a 'series' case gives the input's values straight to the shape (no A1 underneath, no other minute end has a row), said in its note. In the day call the fire value is the input at m; the count is S02; 'beside' is S01.with_newest_off.

**Shared input cases** (N3: the producer uses no floor; its own edges are E1 to E4 and E8):

| Case | Edge | Planted | Expected |
|---|---|---|---|
| N1a | input empty NO_FILE | coin input ef_liq_long_60s; BTC's USDT file of D missing | the value, beside and the count empty NO_FILE, stale (A1 rule 16: no liquidation row, the stream silent) |
| N1b | input empty TRADES_HOLE | coin input ef_liq_long_5s; BTC's trades stop 61 s before m | empty TRADES_HOLE, stale |
| N1c | input empty THIN_FEED | roster BTC, thin | empty THIN_FEED, stale |
| N1d | input empty BAD_INPUT | coin input ef_liq_long_30s; a BTC row with no price at -4 | empty BAD_INPUT, not stale |
| N1e | input empty ALL_COINS_EMPTY | BTC stopped, ETH thin | empty ALL_COINS_EMPTY, stale |
| N1f | input empty NO_ROSTER | no roster file | empty NO_ROSTER |
| N2 | input 0 | no rows | 0 (no value is below 0 on a day of zeros); count 720; known_at m |
| N4 | across 00:00 | m 00:02; 9,000 at 23:58 and 23:59 of D-1, then 1000, 3000, 6000 | 100 on the base 1000, 3000 (D-1 is not read); count 2; beside 66.666667 |
| N5 | read at a fire | coin input ef_liq_long_60s; 1000 at m - 1, 3000 at m, 5,000 dollars at +20; fire at +30 | the fire value 8000 against the 721 minute ends up to m: 100; count 721; known_at +20; beside 100 (tau is not a minute end) |
| N6 | too little history | m 00:00; the rows of D-1 not given | FEW_POINTS, not stale; count 0; beside 0 (its base is the fire value alone) |
| N7 | some coins unseen | ETH stops at -61; BTC 1000, 3000, 3000 and ETH 0, 0, 3000 | 99.861111: the market reads 3000 at m (ETH out), 719 of 720 below; with ETH it would be 100 |
| N8 | arrives after e | mins 1000, 3000, 1000; a row of 9,000 dollars stamped -10 received at +30 | 99.722222 (718 of 720 below): unchanged |

**The shape's own cases:**

| Case | Edge | Planted | Expected |
|---|---|---|---|
| E1 | the rank on a short day | m 00:03; mins 10, 20, 30, 25 | 66.666667 (2 of 3 below, rounded up); count 3; known_at -2; beside 50 |
| E2 | a tie is not below | m 00:03; mins 20, 25, 30, 25 | 33.333333 (the 25 of 00:01 is not below); beside 25 |
| E3 | at the day's lowest | m 00:03; mins 10, 20, 30, 10 | 0; count 3 |
| E4 | above every base value | 1000 at m alone | 100; count 720; beside 99.861304 |
| E5 | no base point, D-1 valued | m 00:00; 9,000 at 23:58 and 23:59 of D-1, 1000 at 00:00 | FEW_POINTS; count 0; beside 0 |
| E6 | one base point | m 00:01; mins 1000, 3000 | 100; count 1; beside 50 |
| E7 | an empty base point is skipped | series 0, 1000, TRADES_HOLE, 0, 3000, 2000 | 75 (3 of 4 below); count 4; beside 60 |
| E8 | half up | m 08:32; 5000 at m - 3, m - 2 and m - 1, 1000 at m | 99.414063 (509 of 512 below: 99.4140625 rounded up); count 512; beside 99.220273 |
| E9 | decimals and values below 0 | series -1.5, 2, 0.25, 0 | 33.333333; count 3; beside 25 |
| E10 | known_at from the base | ef_liq_long_60s; 1,000 dollars at -50 received at -1, 2,000 at -20; fire at +30 | 99.861304 (the fire value 2000; m holds 3000); count 721; known_at -1, not the fire value's -20 |
| E11 | flags pass | USDC missing, no rate base, the row of m repeated (6000 at m) | 100 and count 720, both flagged DUPLICATE_ROW, NO_RATE_BASE, USDC_MISSING on BTC; beside 99.861304 |
| E12 | an older flag | the row of m - 2 repeated (2000 there) | 100, no flag |
| E13 | minute-end input at a fire | mins 1000, 6000, 3000; 9,000 dollars at +20; fire at +30 | the last full minute, 3000: 99.861111; count 720; beside 99.722607 (tau is the minute end m) |
| E14 | last minute of D | m 23:59; mins 1000, 6000, 3000 | 99.930507 (1,438 of 1,439 below); count 1439 |
| E15 | fire on a minute end | mins 1000, 6000, 3000; fire at +0 | 99.861111; beside 99.722607: the two calls agree |
| E16 | a full day | market input | 1,440 rows per setting |
| E17 | a full day | coin input ef_liq_long_5s | 1,440 rows for BTC |
| E18 | the fire value empty at a fire | coin input ef_liq_long_60s; BTC's trades stop 20 s before m; mins 1000, 3000; fire at +50 | the value, beside and the count empty TRADES_HOLE, stale (m itself was seen) |
| E19 | a coin's reason as the market's flag | a BTC row with no price at -4; ETH 1000 at m | 100 and count 720, flagged BAD_INPUT:BTC (BTC out, ETH counted) |


The fire id form (FID):

| case | edge | planted | expected |
|---|---|---|---|
| E20 | two fires of one coin at one second and microsecond (CUSUM_W30 and CUSUM_W40) | in:ef_liq_long_60s; roster:BTC,ETH; mins:BTC:sell:1000,3000; liq:r9:BTC:T:20:sell:1:5000 | S01 rows=2 at BTC, m + 30.94 s: at()'s row twice, equal but fid=BTC_1787313630_w30 and fid=BTC_1787313630_w40 |

The built day at every minute end (SH2):

| case | edge | planted | expected |
|---|---|---|---|
| E21 | the built day at every minute end, the fire rows beside (the plant of E20: two fires of one coin at one moment, CUSUM_W30 and CUSUM_W40) | in:ef_liq_long_60s; roster:BTC,ETH; mins:BTC:sell:1000,3000; liq:r9:BTC:T:20:sell:1:5000 | S01 rows=2882: BTC and ETH, 1,440 minute rows each without a fid (day()'s rows), and the two fires' rows at BTC, m + 30.94 s, fid=BTC_1787313630_w30 and fid=BTC_1787313630_w40 (2 x 1,440 + 2) |

## 5. Test cases (run in the test step)

| Test | What runs | Passes when |
|---|---|---|
| T1 Edge cases | each case planted as raw liquidation files (plant_A1_v1.py) and read through A1's day() and at(), or as a series, then through prod_SHAPE_PCTL24H_v1 (prove_SHAPE_PCTL24H_v1.py) | every setting the case is about gives its exact answer, flags, stated stamps and stated variants |
| T2 Two readings | each case through the independent reading (oracle_SHAPE_PCTL24H_v1.py, on the input reading of oracle_SHAPE_SLOPE_v1.py), checked by edges_check_shape_v1.py | it equals the hand answer |
| T3 Real day | 17 Sep 2026: the 8 test inputs (A1's day rows of 17 Sep), every coin and the market, the value, its variant and the count at every minute end | every row equals the reading's own loop on the same rows, written apart from the producer |
| T4 Stamps and empties | every row of T3 through stamp_rows | the 8 stamps filled; empty never 0; known_at never after as_of; the stamper refuses a value beside a reason and a known_at after as_of |
| T5 Same bytes | day() run twice on the same rows | the same hash |
| T6 Levels | from T3 | the scale per input written into part 1 (not run in edition 1) |
| Breaks | one rule of the producer changed in memory (prove_SHAPE_PCTL24H_v1.py --break) | every break fails some case |

**Results (the JUDGE lane, 4 Oct 2026, on the files of this edition; built and tested at the second resume, 23:46 UTC to 00:25 UTC of 5 Oct):**
- T2: edges_check_shape_v1.py --selftest: SELFTEST: ALL EXPECTATIONS HOLD; EDGES SHAPE_PCTL24H: 31 cases, 2 settings: PASS; edges_check_v14.py --selftest gives the same. Every hand answer agreed with the reading on the first run.
- T1: 31 cases planted and run through prod_SHAPE_PCTL24H_v1 (root judge_scratch/plants_SH_PCTL24H_r1): PASS in 19.2 s.
- Breaks, each caught: B1 a base value equal to F counted as below (rule 7): 8 failures; B2 the base holds the fire value's own minute end, in the day call and in the read at e (rule 4): 49; B3 the base starts at 00:00 of D-1 (rule 4): 17; B4 rounding half to even (rule 8): 1 (E8); B5 known_at of the fire value alone (rule 10): 2 (E10).
- T3, 17 Sep 2026: the 8 test inputs from A1's day rows of 17 Sep (the rows file checked equal to A1's day() run again at the resume): 835,200 rows (the value with its variant, and the count) against the reading's own loop on the same rows (oracle real_day: the base as a count of each value, the values below summed): 0 differ. Not trivial: the market's long input reads 0 at 699 of 1,440 minute ends (its minutes with no liquidation), 100 at 6, between at 734 (the middle 78.387097), FEW_POINTS at 00:00; the coins' 60 s long input reads 0 at 67,048 of 69,120, 100 at 198, between at 1,826, FEW_POINTS at the 48 coins' 00:00; the variant differs from the value at 741 and 2,072 of them. at(e) at 5 moments for one coin of each input, the fire value from A1's at(): 80 of 80 equal the reading.
- T4: 1,252,800 rows stamped, 0 bad; the stamper refuses a value beside a reason and a known_at after as_of.
- T5: day() twice gives the same hash for each of the 8 inputs.
- Time: day() for the 8 inputs 2.6 s, 1,252,800 rows (values, variants, counts); a coin input with 48 coins 0.4 to 0.5 s.
- T6: not run in edition 1.

**T5 hashes (edition 2).** day(20260917) of each test input on A1's day rows of 17 and 16 Sep, hashed by prove_SHAPE_PCTL24H_v1.digest (sha256 of repr(sorted(out.items())), 16 hex): recorded twice the same by the test runs of 4 to 5 Oct 2026 ($HOME/judge_scratch/plants_SH_T3_PCTL24H_r1; copied into ${DATA_DRIVE}/judge_scratch/work_SH1/RECORDED_T5_SHAPES_20260917.tsv a26ec0912e7b3588) and computed again in the build job 6305 of 5 Oct 2026: EQUAL, 8 of 8.

| Input | A1 setting | T5 hash |
|---|---|---|
| ef_liq_long_5s | S01 | 6035c9bd470edb88 |
| ef_liq_short_5s | S02 | f9791d0e7fa0e70e |
| ef_liq_long_30s | S03 | 49c4ed34ef22346a |
| ef_liq_short_30s | S04 | 24d29ea24d3d6b90 |
| ef_liq_long_60s | S05 | 955c3cd62520ea8e |
| ef_liq_short_60s | S06 | b8e064e5a7880d53 |
| ef_dl_liq_min_usd | S12 | fbbc6abe9b3cc951 |
| ef_dl_liq_min_short_usd | S13 | 5259ff3481fb2023 |

Joined (sha16 of 'input=hash;' in this order; the l0b manifest's t5_hash on 17 Sep): 3ddc1a20f9379ab8.

**Built days (edition 2; the owner's ruling 4 of 5 Oct 2026: at the fires only; ruling 1: the engine's CUSUM EXHAUSTION triggers).** ${DATA_DRIVE}/volat_l0b/<D>/SHAPE_PCTL24H.tsv.gz, written through l0b_write_v1.py (6f2f1dbd37ef68f7) by the driver ${DATA_DRIVE}/judge_scratch/work_SH1/drive_l0b_SHAPE_PCTL24H.py on sh1_common_v1.py (896c8f760e10e792): one row per fire, test input and name of at() (name A1.<input setting>.<setting>[.<variant>], coin the fire's, as_of_us the fire's t). Before each write: the inputs (A1's day of D and D-1, and its read at each fire, computed in the job as the tests did) equal to the built A1 file of D; T5 per input (17 Sep); T3 at the fires against the test's own recompute of a read at e; the day computed a second time from the start: the same text; every row stamped. After: the files read back alone (check_file_SH1_v1.py 36e5398a7f580b13): form 0 faults.

| Day | Job | Verdict | Fires | Rows | file_sha16 | text_sha16 | T3 at the fires |
|---|---|---|---|---|---|---|---|
| 20260917 | 6305 | EQUAL | 213 | 4,572 | d4e41699494f473b | 2f62e2f8b62b7e26 | 3,048 setting rows, 0 differ |
| 20260720 | 6306 | NO_T5 (second run the same text) | 115 | 2,760 | 79f1061b5bd5d441 | 500b092c8224bd75 | 1,840 setting rows, 0 differ |

### FID, 5 Oct 2026: the tests of edition 3

| test | how | result |
|---|---|---|
| T2 | edges_check_v14 --producer SHAPE_PCTL24H --tag SHAPE_PCTL24H --card ../registers/CARD_SHAPE_PCTL24H_V3.md --selftest, job 6666 | in hb/FID.txt and the package return |
| T1 | work_FID/pair_fid_v4.py (4c3166c2f8672e38), job 6636: case E20 through prod_SHAPE_PCTL24H_v2 (P1 one fid per row, the planted fire's; P2 the two fires' rows equal but the fid; P3 the flags = join(the producer's flags, fid); P4 keys unique); the cases before E20: edition 1's T1 stands, day() and at() are its own function objects (identity printed True) | E20 PASS |
| breaks | job 6636: FB1 15 failures; FB2 12 failures; FB3 0 failures | FB1 CAUGHT, FB2 CAUGHT, FB3 NOT CAUGHT (FB3, the fid in place of the flags, is seen only where the case's rows carry a flag) |
| T3 20260917 | job 6633 (the l0b driver of the edition before, this edition's rows, into a scratch root; work_FID/t3_fid_v4.py against the built file and the fire list read apart): F1 4572 rows equal but the flag, the flags = join(old, fid); F2 every fid an engine CUSUM EXHAUSTION trigger of its coin, at or before its row; F3 keys unique; F4 1 pairs at one coin and microsecond | PASS |
| T3 20260720 | job 6634 (the l0b driver of the edition before, this edition's rows, into a scratch root; work_FID/t3_fid_v4.py against the built file and the fire list read apart): F1 2760 rows equal but the flag, the flags = join(old, fid); F2 every fid an engine CUSUM EXHAUSTION trigger of its coin, at or before its row; F3 keys unique; F4 3 pairs at one coin and microsecond | PASS |
| T4 20260917 | job 6659 (work_FID/t4_fid_v1.py on the written day): every row through prod_stamper_v2 with this edition's producer files | 4572 rows stamped, 0 refused, 0 without a fid: PASS |
| T4 20260720 | job 6659 (work_FID/t4_fid_v1.py on the written day): every row through prod_stamper_v2 with this edition's producer files | 2760 rows stamped, 0 refused, 0 without a fid: PASS |
| T5 20260917 | day() hash in job 6633, against the recorded T5 | 3ddc1a20f9379ab8 EQUAL (recorded 3ddc1a20f9379ab8); the written text 970ee09c57fb6147 (the rebuild must give the same text) |
| T5 20260720 | day() hash in job 6634, against the recorded T5 | edf6c93df28474f7 NO_T5 (recorded None); the written text f7b08f77638b7c89 (the rebuild must give the same text) |
| scale (T6) | unchanged: part 1 of edition 2 | the values are edition 1's |

### SH2, 5 Oct 2026: the tests of edition 4

| test | how | result |
|---|---|---|
| T2 | edges_check_v14 --producer SHAPE_PCTL24H --tag SHAPE_PCTL24H --card ../registers/CARD_SHAPE_PCTL24H_V4.md --selftest, job 6802 | in hb/SH2.txt and the package return (run on this file) |
| T1 new case | work_SH2/t1_sh2_v1.py (61fa64b3413f3926), job 6790: case E21 planted by the prover, through prod_SHAPE_PCTL24H_v2 (day(), at(), fire_row()) and sh2_common_v1.assemble (S1 to S5) | T1 SH2 SHAPE_PCTL24H E21: PASS (0 faults, 5.4 s); BREAK SB1 (the fire rows left out): 4 failures: CAUGHT; BREAK SB2 (the minute rows left out (ruling 4's form)): 7 failures: CAUGHT; BREAK SB3 (the first fire's fid joined on every minute row): 9 failures: CAUGHT; BREAK SB4 (the minute rows of the fire's coin only): 7 failures: CAUGHT |
| T1 counted cases | work_SH2/t1old_sh2_v1.py (e3e9a0690867c5c0), job 6790: every case of EDGES_SHAPE_PCTL24H_V3 but E20 and E21 (their own tools), through the prover's one() on prod_SHAPE_PCTL24H_v1 (edition 2's day() and at()), the workers loading the producer in their initializer; the prover's breaks | T1 SHAPE_PCTL24H: 31 cases planted (6.4 s) and run through prod_SHAPE_PCTL24H_v1: PASS (11.3 s); BREAK B1 (a base value equal to F counted as below (rule 7)): 8 failures: CAUGHT; BREAK B2 (the base holds the fire value own minute end (rule 4)): 49 failures: CAUGHT; BREAK B3 (the base starts at 00:00 of D-1 (rule 4)): 17 failures: CAUGHT; BREAK B4 (rounding half to even (rule 8)): 1 failures: CAUGHT; BREAK B5 (known_at of the fire value alone (rule 10)): 2 failures: CAUGHT |
| T1 fire id case | work_FID/pair_fid_v4.py (4c3166c2f8672e38), job 6790: case E20 on EDGES_SHAPE_PCTL24H_V3 | T1 FID SHAPE_PCTL24H E20: PASS (0 faults, 3.0 s); BREAK FB1 (the fid left out): 15 failures: CAUGHT; BREAK FB2 (the fid without its window): 12 failures: CAUGHT; BREAK FB3 (the fid in place of the flags): 0 failures: NOT CAUGHT |
| T3 20260917 | job 6786: work_SH2/drive_sh2_SHAPE_PCTL24H_v1.py into a scratch root (its proof before the write), then work_SH2/t3_sh2_v2.py (4f6b81c539c5a771, written apart: the reading through the prover's own T3 comparison) on the written file | driver: P1 417600 rows of the 8 A1 settings against the built A1 file (417600 rows, prod_A1_v2.py c9f813ba60f4ac20): 0 differ; P3 PCTL24H 20260917: 3048 setting rows against the reading (fr_row), 0 differ; 1524 variant rows (the producer only) []; P5 1257372 rows stamped (minute rows and fire rows), 0 bad; P6 1252800 minute rows, 4572 fire rows, 24 names; 0 faults []; P7 4572 rows with a fid here, 4572 rows in ${DATA_DRIVE}/volat_l0b/20260917/SHAPE_PCTL24H.tsv.gz EQUAL LINE FOR LINE; P4 SECOND RUN: 1257372 rows, text 057065ed4c6d891b against 057065ed4c6d891b: THE SAME TEXT (59.5 s); P2 T5 PCTL24H 20260917: joined computed 3ddc1a20f9379ab8, recorded 3ddc1a20f9379ab8: EQUAL; written 20260917 SHAPE_PCTL24H EQUAL rows 1257372 file_sha16 4302b8efe237c333 text_sha16 057065ed4c6d891b (132 s); checker: PCTL24H 20260917: 1252800 minute rows (835200 setting rows checked against the reading, their variants beside), 4572 fire rows; M1 0 differ; M2 0 grid faults; M3 fire rows EQUAL; M4 0 key faults; T4 1257372 rows stamped, 0 bad: PASS (40 s) |
| T3 20260720 | job 6785: work_SH2/drive_sh2_SHAPE_PCTL24H_v1.py into a scratch root (its proof before the write), then work_SH2/t3_sh2_v2.py (4f6b81c539c5a771, written apart: the reading through the prover's own T3 comparison) on the written file | driver: P1 434880 rows of the 8 A1 settings against the built A1 file (434880 rows, prod_A1_v2.py c9f813ba60f4ac20): 0 differ; P3 PCTL24H 20260720: 1840 setting rows against the reading (fr_row), 0 differ; 920 variant rows (the producer only) []; P5 1307400 rows stamped (minute rows and fire rows), 0 bad; P6 1304640 minute rows, 2760 fire rows, 24 names; 0 faults []; P7 2760 rows with a fid here, 2760 rows in ${DATA_DRIVE}/volat_l0b/20260720/SHAPE_PCTL24H.tsv.gz EQUAL LINE FOR LINE; P4 SECOND RUN: 1307400 rows, text bae00af6967294d9 against bae00af6967294d9: THE SAME TEXT (42.1 s); P2 T5 PCTL24H 20260720: joined computed edf6c93df28474f7, recorded None: NO_T5; written 20260720 SHAPE_PCTL24H NO_T5 rows 1307400 file_sha16 cdac07ad3ff1cb4c text_sha16 bae00af6967294d9 (114 s); checker: PCTL24H 20260720: 1304640 minute rows (869760 setting rows checked against the reading, their variants beside), 2760 fire rows; M1 0 differ; M2 0 grid faults; M3 fire rows EQUAL; M4 0 key faults; T4 1307400 rows stamped, 0 bad: PASS (45 s) |
| T4 | the T3 jobs: every row of the written file through the producer's stamp_rows (the driver's P5 before the write, the checker's T4 on the file) | 17 Sep: 1257372 rows stamped, 0 bad; 20 Jul: 1307400 rows stamped, 0 bad |
| T5 | the driver's P2 (day() of each input hashed as the tests hash it) and P4 (the whole day again from the start, hashed in the writer's order) | 17 Sep computed 3ddc1a20f9379ab8, recorded 3ddc1a20f9379ab8: EQUAL; 20 Jul computed edf6c93df28474f7, recorded None: NO_T5; the second run the same text on both days (17 Sep 057065ed4c6d891b, 20 Jul bae00af6967294d9): the build of 20 Jul must write the text bae00af6967294d9 |
| measure | the T3 run of 20 Jul (job 6785), the 8 test inputs | SHAPE_PCTL24H 20260720: rows 1307400 (minute 1304640, fire 2760), names 24, coins 51, file 8.5 MB (8485750 bytes); build 44.3 s = A1 inputs 26.4 + day() 3.8 + fire values and rows 8.9 + write 5.3; peak memory 1275 MB (this process), 208 MB (largest finished child); job 114 s; the build job's own numbers in work_SH2/REPORT_SH2_V1.md |
| scale (T6) | unchanged | the values are edition 1's |

### A1E, 6 Oct 2026: the tests of edition 5 (the build's A1 through prod_A1_v2: work_A1E/sh1_common_fid_v3.py 168acda94cbd9d8e, work_A1E/sh2_common_v2.py a277cfa4fd891e16, work_A1E/drive_sh2_SHAPE_PCTL24H_v2.py 84b83f1965cfea3b, run as in force by work_DB2/drivers_v3/drive_db2_ruled_v1.py 193b740d31eebcd5 in module mode; producer unchanged, code/prod_SHAPE_PCTL24H_v2.py 580ec454ce717b21; logs in ${DATA_DRIVE}/judge_scratch/work_A1E)

| test | how | result |
|---|---|---|
| T2 | edges_check_v14.py e19171305bb52189 --producer SHAPE_PCTL24H --tag SHAPE_PCTL24H --card (this card) --selftest, from code/ with registers/EDGES_SHAPE_PCTL24H_V4.tsv 51a9de446716e082 and the reading code/oracle_SHAPE_PCTL24H_v2.py 7810fa84fd1b024c (both first checked as drafts in the scratch copy work_A1E/t2s, as STEP3_TEST_SKILL_V4 says); control: the V3 cases with this reading fail only at N1a's stated stamps | SELFTEST: ALL EXPECTATIONS HOLD; EDGES SHAPE_PCTL24H: 33 cases, 2 settings: PASS (logs work_A1E/t2s/T2S_PCTL24H_draft.log, T2S_PCTL24H_ctl_V3cases.log; on this file work_A1E/T2F_SHAPE_PCTL24H.log) |
| T1 | code/prove_SHAPE_PCTL24H_v2.py cee9da023e80a073 (= prove_SHAPE_PCTL24H_v1 with A1 through code/prod_SHAPE_INPUT_v2.py 982139790a3cefea, that is prod_A1_v2) on registers/EDGES_SHAPE_PCTL24H_V4.tsv, 2 workers, in the workspace (fork: the prover loads the producer in main, so the Mac's spawn pool cannot run it) | every case the prover counts PASS, N1a included: 31 of 31; the 2 cases with their own tools (E20 the fire id form, E21 the built day at every minute end; rows= answers) are not run by the prover, as for the edition before (job 6790: work_FID/pair_fid_v4.py and work_SH2/t1_sh2_v1.py, PASS); they carry no A1 stamp, and the built days of job 8299 match the finals row for row (log work_A1E/T1_SH_PCTL24H_v2.log) |
| Breaks | code/prove_SHAPE_PCTL24H_v2.py --break, every case, in the workspace (fork) | B1 a base value equal to F counted as below (rule 7): 8 failures; B2 the base holds the fire value's own minute end (rule 4): 49; B3 the base starts at 00:00 of D-1 (rule 4): 17; B4 rounding half to even (rule 8): 1 (E8); B5 known_at of the fire value alone (rule 10): 2 (E10): all caught, each count equal to the edition before's (the 2 own-tool cases fail in every run and are not counted; logs work_A1E/BRK_SH_PCTL24H_v2_B<n>.log) |
| T3 14 Jul | P1 INPUTS of the build's common part (a1_inputs, then input_check against the built A1 file volat_l0b/20260714/A1.tsv.gz, prod_A1_v2), job 8299; the full build of 14 Jul cannot run: registers/RULED_FIRES_V2.tsv has no 14 Jul row and no shape was built on 6 to 19 Jul | sh1_common_fid_v3: 434,880 rows of the 8 A1 settings, 0 differ (the check passes); the control sh1_common_fid_v2 (prod_A1_v1): 164 differ, stale 0 where A1 says 1 (a build would stop there) |
| T3 20, 21 Jul | the full chain into the test root work_A1E/test_S_8299 (job 8299), each day against its final volat_l0b/<D>/SHAPE_PCTL24H.tsv.gz | 20 Jul: 1,307,400 rows; P1 0 differ; P3 2,760 fire rows 0 differ; rows after the banner 8d51b9952f563a9b and t5 edf6c93df28474f7: EQUAL. 21 Jul: 1,306,968 rows; P1 0 differ; P3 2,328 fire rows 0 differ; rows 4fd832d6f9a5fbce and t5 493836492113b665: EQUAL |
| T3 17 Sep | the same chain (job 8299) | 1,257,372 rows; P1 417,600 rows 0 differ; P3 4,572 fire rows 0 differ; P2 T5 3ddc1a20f9379ab8 EQUAL to the recorded T5 (work_SH1/RECORDED_T5_SHAPES_20260917.tsv) |
| T4 | the chain's P5 (every row through stamp_rows) and awk over the 3 test files (job 8356) | P5: 0 bad on each day; awk: 3,871,740 rows, 0 faults (8 fields, as_of and known_at filled, known_at never after as_of, stale 0 or 1, never a value beside a reason, never an empty without one) |
| T5 | the chain's P4 (the whole day again from the start) | THE SAME TEXT on each day: 20 Jul bae00af6967294d9, 21 Jul 9aa891b3d525738c, 17 Sep 057065ed4c6d891b |

### A1E, 6 Oct 2026: the tests of edition 6 (code/prod_SHAPE_PCTL24H_v4.py f607aaafd4cdc289: an import-only edition, THE FAST PATH of FOR ALL 21:41:50Z; logs in ${DATA_DRIVE}/judge_scratch/work_A1E)

| test | how | result |
|---|---|---|
| T1, T2 | carried: the same rules, cases (33) and reading as the edition before (the core differs from edition 1's only in its import lines) | T1 31 of 31 (2f, prove_SHAPE_PCTL24H_v2 on EDGES_SHAPE_PCTL24H_V4.tsv); T2 on this card: SELFTEST: ALL EXPECTATIONS HOLD |
| day() byte-equal | job 8645 (exit 0, 1,328 s, peak 3,314 MB, 5.9 cores): per day the 37-coin A1 built by prod_A1_v3 (its driver work_CLK/drivers/drive_l0b_A1v3_day.py ae79c1a9f18ef63a) into a version root, then this kind through the new chain in a pool member context (drive_db2_ruled_v1 module mode, DB2_PE = A1E's test list work_A1E/gE/PE_TEST_A1E_V1.tsv bfbbbd98da5b3d87), against the in-force chain's file of the same day (jobs 8546 c and 8587, A1 built by prod_A1_v2) | P1 0 differ (A1 read in the version root), P3 0, P4 THE SAME TEXT, P5 0, P6 0, VERDICT; rows after the banner 20 Jul 0a6fa43ae5aff2a3, 21 Jul d34c280f773083db: equal to the in force: PASS |
| T5 | job 8645: P4, the second run of the day in the same job | THE SAME TEXT, each day: PASS |

INSTALL PASS SHAPE_PCTL24H prod_SHAPE_PCTL24H_v4.py f607aaafd4cdc289 IMPORT FAST PATH PASS jobs 8645
