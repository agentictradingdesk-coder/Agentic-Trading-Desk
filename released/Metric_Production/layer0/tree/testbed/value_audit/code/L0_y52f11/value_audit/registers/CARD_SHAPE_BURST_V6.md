# SHAPE_BURST: the card (edition 4)

**Edition 6 (A1E for the JUDGE, 6 Oct 2026, board gE; FOR A1E 21:52:59Z and 22:09:31Z: an import-only edition)** = CARD_SHAPE_BURST_V5.md (d7af1ec4637f8248) with this one line: the producer is the wrapper code/prod_SHAPE_BURST_v4.py 7f455b35ef28304a on the core code/prod_SHAPE_BURST_v3.py c99617178421c46b (= edition 1's core with only its input layer code/prod_SHAPE_INPUT_v3.py dabaccb2c2a437b9: A1 through code/edition_loader_v1.py 175ef84d1e97c41a, A = EL.load('A1'), and A1's day rows read at the minute ends only, A1 edition 5 writing 5 s and 30 s rows too); the build chain work_A1E/sh1_common_fid_v5.py 2c33ef2a6edcd561, work_A1E/sh2_common_v4.py 1b9fa40d1737ae35 and work_A1E/drive_sh2_SHAPE_BURST_v4.py 5788feb8792b4d7a (the producer by EL.load('SHAPE_BURST'), the prover code/prove_SHAPE_BURST_v3.py 6f181abab0dd54bc, its reading code/oracle_SHAPE_BURST_v2.py cd8ec86ee9411712 by name). Every rule, value, setting, name and case unchanged (registers/EDGES_SHAPE_BURST_V4.tsv 53a3660f5f301743).

**Edition 5 (A1E for the JUDGE, 6 Oct 2026, board PLAN_v54 item 2f)** = CARD_SHAPE_BURST_V4.md (251205d4c1f45e60) with this one line and one answer: the built day's A1 inputs (the Source of part 3: A1's day rows of D and D-1, and A1's at() at each fire) are computed through A1's edition in force, code/prod_A1_v2.py c9f813ba60f4ac20 (CARD_A1_V4.md rule 16: every A1 value at a moment when the whole market's liquidation stream has been silent over T = 960 s is stale), by the build's common part ${DATA_DRIVE}/judge_scratch/work_A1E/sh1_common_fid_v3.py 168acda94cbd9d8e (= work_FID/sh1_common_fid_v2.py 7bc7ac363ab9cb95 with prod_A1_v2), so the build's P1 INPUTS check meets the built A1 file on a day with a rule 16 minute; case N1a's answer follows A1 rule 16: stale (its plant has no liquidation row, so A1 stamps the empty input stale and rule 3 passes an empty input's stale through; registers/EDGES_SHAPE_BURST_V4.tsv 53a3660f5f301743, the reading code/oracle_SHAPE_BURST_v2.py cd8ec86ee9411712, the cases run by code/prove_SHAPE_BURST_v2.py 1cd6d01c84db7047 on code/prod_SHAPE_INPUT_v2.py 982139790a3cefea); producer unchanged (code/prod_SHAPE_BURST_v2.py ac704ff9a45711fe); every rule, setting and other case unchanged.

**Edition 4 (SH2, the JUDGE lane, 5 Oct 2026, package SH2, board item 1t)** = CARD_SHAPE_BURST_V3.md (a4b2bac6ddf232a8) plus THE BUILT DAY AT EVERY MINUTE END (the owner's RULED 1 of 5 Oct 2026, 17:10Z, judge1_20260906/work/_judge_scratch/OWNER_RULINGS_20261005_CLOCK_V1.md 4746a192316f94e1: ruling 4 (the shapes at the fires only) reversed), nothing else changed: who reads the built day (part 1), the built day's rows (part 2), rule 18 (part 3), case E23 (part 4), the tests of this edition (part 5, at the end). Producer unchanged: code/prod_SHAPE_BURST_v2.py (ac704ff9a45711fe), whose day() already gives every setting and variant at the 1,440 minute ends of D (edition 1's day()); the built day's writer is the driver ${DATA_DRIVE}/judge_scratch/work_SH2/drive_sh2_SHAPE_BURST_v1.py (e5c7d230513d1341) on work_SH2/sh2_common_v1.py (a972148cb5bc45b5), which takes the fire rows from FID's proven work_FID/sh1_common_fid_v2.py (7bc7ac363ab9cb95), imported, never copied. Settings registers/SETTINGS_SHAPE_BURST_V1.tsv and the reading unchanged; edges registers/EDGES_SHAPE_BURST_V3.tsv (5521c0659dbdf96f). Staged: 20 Jul's 8 test inputs first, built and measured; the other 190 inputs only with the owner's yes after that measure.

**Edition 3 (FID, the JUDGE lane, 5 Oct 2026, package FID, board item 1g)** = CARD_SHAPE_BURST_V2.md (b4ae9fcc8f4f5a2d) plus THE FIRE ID FORM, nothing else changed: rule 17 (part 3), the built day's rows (part 2), case E22 (part 4), the tests of this edition (part 5, at the end). Producer: code/prod_SHAPE_BURST_v2.py (ac704ff9a45711fe) = code/prod_SHAPE_BURST_v1.py (ce75e69f7d0a7ab5) imported whole and checked by its sha16 at import (every value, row, call and stamp of that edition unchanged), plus fire_row(F, r); the form's one helper code/l0b_fire_form_v1.py (ddabd763d8519738). Settings registers/SETTINGS_SHAPE_BURST_V1.tsv and the reading code/oracle_SHAPE_BURST_v1.py unchanged (the new case is a structure case: its exact flags are checked by T1).


Edition 2 = edition 1 (a2c708539f588dae) with two things added at the end of part 5, nothing else changed (SH1, the JUDGE lane, 5 Oct 2026, package SH1): the T5 hashes of 17 Sep per test input (the pass rule: T5 written into the card), and the days built by the owner's ruling 4 of 5 Oct 2026 (the shapes at the fires only, one row per fire).

Producer SHAPE_BURST: 1,808 metrics in 10 settings (5 values and 5 counts; each value over the 198 inputs, the counts over 198 inputs, the plain count over 26). Input: any producer's values; the input is a setting. Test inputs: the 8 that A1 makes. Status: defined, built and tested by the JUDGE lane, 4 Oct 2026 (PAPER F258, brief registers/BRIEF_SHAPES_V1.md); every OPEN choice is applied with its option A and listed for the JUDGE (part 3).

## 1. Purpose and meaning

**What it is.** How far the input's value at the fire stands from its own recent past, in standard deviations: z = (fire value - mean of the base) / standard deviation of the base. The base is the input's values at the minute ends before the fire value: the whole day so far (plain), or the last 2, 5, 15 or 60 minute ends. Beside each value, a count: how many base points it used. One number per coin (a coin input) or for the market (a market input), at each of the 1,440 minute ends of a day and at a moment the caller names.

**What it is used.** Is the input spiking now against its own trailing base: the number the shape word SPIKED or QUIET is cut from with a bar. The number carries no bar.

**How to read it.**
- 3 = three standard deviations above the base's mean; -1 = one below; 0 = at the mean. Empty is never 0: the reason says why.
- FLAT_BASE: every base value was the same, so there is no spread to measure against. For a liquidation input this is the common case (a coin's 5 s window is mostly 0): a burst on a flat zero base is empty, not infinite.
- FEW_POINTS: fewer than 2 base points with a value (the first minutes of the day for the plain form).
- A short window gives a wild z: the 2 m base is 2 points. Read the count beside it.
- At a fire the fire value is the input's own read at the fire second (a fire-second input) or its last full minute (a minute-end input).

**Who reads it.** Left out of this copy: which of our strategies and labels read these settings, and how. (The empty lines keep the line numbers that other documents name.)





**Who reads the built day (edition 4, SH2: every reader checked).** No producer reads the shapes' built files: registers/L0B_READER_MAP_V2.tsv (772838d595f234d1) has no row that reads a SHAPE file; no WORDS family reads a shape (registers/SETTINGS_WORDS_V6.tsv: its family SHAPE is an outcome family of the truth producers, not these numbers); the shapes are fifths NO in CLK's table (registers/METRIC_CLOCK_FIFTHS_V1.tsv b2fe2847661005db), so FIFTHS and LEVELS read none; the brief's census finds no reader of the 4,804 metrics. Three tools read the built rows and must change with this edition (hb/SH2.txt, its FOR lines): the day checker code/day_complete_v10.py (718deb675444bdd6: FORMS_CARD gives the shapes the form EVENT only, and its check B6 wants a fid on every row of an EVENT name: the minute rows have none), the UI (V1.50 riders 6 and 8: "these files have no 1,440-minute grid", "a row without a fid in a fire file is shown as NO_FID"), and the day build of other days (registers/L0B_EDITIONS_V7.tsv runs FID's driver for the shapes). A reader keyed by (name, coin, as_of_us, fid) gets, with a fid, exactly the fire rows of edition 3.

**The five decisions.** Left out of this copy: which setting helps with the entry, the side, fade or ride, the exit and the why. Every card has to say it for all five. (The empty lines keep the line numbers.)









**The settings.**

| Setting | Kind | Base | Value | Inputs | Metrics |
|---|---|---|---|---|---|
| S01 | value | the minute ends of D before the fire value | z | 198 | ES.<input>__BURST |
| S02 | value | the 2 minute ends before it | z | 198 | ES.<input>__BURST_2m |
| S03 | value | the 5 before it | z | 198 | ES.<input>__BURST_5m |
| S04 | value | the 15 before it | z | 198 | ES.<input>__BURST_15m |
| S05 | value | the 60 before it | z | 198 | ES.<input>__BURST_60m |
| S06 | count | as S01 | base points used | 26 | ES.<input>__burst_z_n |
| S07 | count | as S02 | base points used | 198 | ES.<input>__burst_z_2m_n |
| S08 | count | as S03 | base points used | 198 | ES.<input>__burst_z_5m_n |
| S09 | count | as S04 | base points used | 198 | ES.<input>__burst_z_15m_n |
| S10 | count | as S05 | base points used | 198 | ES.<input>__burst_z_60m_n |

Every BURST row of REST_CLASSES_V1 (e4721f099c15a968, class shape, family BURST) is in exactly one setting: 5 x 198 + 4 x 198 + 26 = 1,808. The inputs are listed in registers/SETTINGS_SHAPE_BURST_V1.tsv (the 26 of S06 there too): 8 of the 198 are NOT FOUND, inputs with no producer: ef_range_300s, ef_range_300s_fix, mkt_breadth, mkt_breadth_n, mkt_mkt_funding, mkt_mkt_oi_n, mkt_mkt_spread, mkt_mkt_taker.

**The scale and the limits.** Filled by the test run (T6).

## 2. Inputs and outputs

**Inputs**, for a day D: as SHAPE_SLOPE part 2 (the day rows of D and D-1 of one setting of a producer; the same 8 test inputs, A1 S01 to S06, S12, S13), and for a read at a moment e the input producer's read at e (A1's at(), the row of the coin or the market): the fire value.

**Outputs**, per setting:
- For each coin the input has rows for, or the market: a value at each of the 1,440 minute ends of D (00:00 to 23:59) and at a moment the caller names. A value (S01 to S05) is a decimal number with at most 6 decimals, a count (S06 to S10) a whole number; either may be empty with its reason.
- With every value, the 8 stamps (A1's table): producer SHAPE_BURST with its input layer and stamper; source the input producer's manifest and the input name; as_of the minute end valued (the day call) or the fire value's own as_of (a read at e: the fire second for a fire-second input, the last full minute for a minute-end input); known_at the latest known_at of the fire value and the base points used, an empty value as_of; age_at_entry at a fire the fire second less as_of; max_staleness 60 s; stale only through a stale input reason; empty_reason.
- Beside, switched off: '<setting>.with_newest_off' for S01 to S05, the base read as the record's line words it, the history up to the last full minute, so that at a minute end the fire value is also in its own base (OPEN H, option B).
- Empty reasons: passed through from the input NO_ROSTER, NO_FILE, TRADES_HOLE, THIN_FEED, BAD_INPUT, ALL_COINS_EMPTY; the shape's own FEW_POINTS and FLAT_BASE
- Flags: the fire value's flags pass through, here A1's USDC_MISSING, DUPLICATE_ROW, NO_RATE_BASE, BAD_INPUT

- **The built day (FID, rule 17)**: fire_row(F, r) gives the row the l0b driver writes for one fire F from at()'s row r of that fire (SH1's form, one row per fire, input and name: ruling 4): the fire's coin, the fire's t, at()'s value and stamps, the flags with fid=<the fire's fid> after them. Every row of a fire carries 'fid=<fid>' after its flags; the fid is the row's key, not a code of its value, so the reasons and flags lines of this part are unchanged.
- **The built day at every minute end (SH2, rule 18)**: the l0b file holds, per input and name, day()'s rows at the 1,440 minute ends of D for every coin the input's rows of D hold (a coin input) or for MARKET (a market input), without a fid, and beside them, under the same name, the fire rows of rule 17 unchanged; written by work_SH2/drive_sh2_SHAPE_BURST_v1.py through l0b_write_v1.py. A reader keys a row by (name, coin, as_of_us, fid): with a fid, a fire's row (edition 3's rows, line for line); without, a minute row.

## 3. Where the information comes from, and how it is processed

**Source.** The input producer's day rows of D and D-1 and its read at e, each read once; nothing else. The old code (shapes.py of words_frozen_20260912_v6) is kept to check later, never a source.

**Processing.** Each line is a requirement; its ruling is in brackets. w is the window in minutes (2, 5, 15, 60).
1. Per coin or market, as SLOPE rule 1.
2. The fire value F and its moment tau: in the day call at a minute end P, the input's row at P (tau = P); in a read at e, the input's read at e (tau = its as_of: e for a fire-second input, the last full minute for a minute-end input) (the record, STAMPING_ARCHITECTURE_V1 line 32: the fire value against the same day's history).
3. F empty: every setting (values and counts) empty with F's reason and stale; no flag (brief: an empty input passes its reason through).
4. The base, plain: the minute ends of D, 00:00 onwards, strictly before tau. Windowed: the w minute ends t with tau - w x 60 s <= t < tau, those of D-1 read from the rows of D-1 (OPEN H, OPEN N).
5. Only base points with a value count; a base minute end that is empty or has no row is skipped (OPEN P).
6. n = the number of base points with a value: the count setting of the same window (OPEN C).
7. mu = the mean of the n base values; sigma = their standard deviation dividing by n (OPEN D).
8. The value: z = (F - mu) / sigma, computed exactly up to the square root, rounded once, half away from 0, to 6 decimals (as SLOPE rule 7).
9. n under 2: the value empty FEW_POINTS, not stale; the count is n (OPEN M).
10. sigma = 0 (every base value equal): the value empty FLAT_BASE, not stale; the count is n (OPEN F).
11. Flags: F's flags on every valued row; an empty row carries none. known_at: the latest known_at of F and the base points with a value; an empty row: as_of.
12. The day call: every setting at each of the 1,440 minute ends of D, as_of the minute end.
13. The read at e: as rule 2; as_of = tau. A minute-end input gives the value of its last full minute.
14. No bar inside the number (OPEN B).
15. Beside, switched off: '.with_newest_off' = rules 4 to 10 with the base taken up to and including the minute end at tau when tau is a minute end (OPEN H, option B); equal to the value when tau is not a minute end.
16. The input's rows are read once per call; no clock, no randomness, no file written.

**OPEN choices** (no record decides; A is applied, B is for the JUDGE):

| Id | Choice | A (applied) | B |
|---|---|---|---|
| H | the base's last point | strictly before the fire value: never the fire value itself | the record's line read word for word: the history up to the last full minute, which at a minute end holds the fire value (beside) |
| N | a window across 00:00 | reads D-1 (the windows are fixed and trailing); the plain base is the same day (the record) | every base stops at 00:00 |
| P | a base point empty | skipped; n says how many were used | every point needed, else FEW_POINTS |
| C | what the count counts | the base points with a value | every base minute end, with a value or not |
| D | the spread | dividing by n | dividing by n - 1 |
| M | the fewest points | 2 (a spread needs two) | a minimum the owner sets |
| F | a flat base | empty FLAT_BASE | 0 when F equals the base level, else empty |
| B | the bar | none in the number (SPIKED is cut by its reader) | a bar the owner sets, applied in the number |
| R, G | rounding; flags | as SLOPE A (6 decimals; the fire value's flags) | as SLOPE B |

17. **The fire id form** (FID): flags carries fid=<fid> of the row's fire: every row of the built day that belongs to a fire carries 'fid=<fid>' after any flag already there, comma joined (l0b_fire_form_v1.join), an empty row too (the row's key, not a word about its value), exactly one per row; the fid exactly as prod_reader_fire_list_v1.py writes it (the engine log's fid: <COIN>_<whole second>, with _w30 or _w40 for CUSUM_W30 and CUSUM_W40); a reader keys a fire row by (name, coin, as_of_us, fid). The fire is the one whose moment at() was read at. [the JUDGE's fire id form for every package, 5 Oct 2026, board item 1g; the owner's ruling 17 (both rows kept) now for every producer; DRAFT_UI_INTERFACE_V1_50_RIDER8_FIRE_ID.md]

18. **The built day at every minute end** (SH2): the l0b file of a day D holds, for each input and each name of day() ('A1.<input setting>.<setting>[.<variant>]'), day()'s row at each of the 1,440 minute ends of D, for every coin the input's rows of D hold (a coin input) or for MARKET (a market input), exactly as day() gives it, with no fid (a minute row belongs to no fire); and beside them, under the same name, the fire rows of rule 17 unchanged (one per fire, input and name of at(), through fire_row(): the fire's coin and t, fid=<fid> after the flags). Inside a name the minute rows come first, then the fire rows in the fire list's order; the one writer sorts by name, coin, as_of_us and keeps that order in a tie (a fire on its coin at a whole minute end: the minute row, then the fire row). The rows with a fid are exactly the fire rows of edition 3, line for line; the rows without are the minute rows. Staged: 20 Jul's 8 test inputs (A1 S01 to S06, S12, S13) first, built and measured; the other 190 inputs only with the owner's yes after that measure. [the owner's RULED 1 of 5 Oct 2026, 17:10Z, judge1_20260906/work/_judge_scratch/OWNER_RULINGS_20261005_CLOCK_V1.md 4746a192316f94e1: ruling 4 (the shapes at the fires only) reversed; part 1 of this card: "at each of the 1,440 minute ends of a day"; CLK's Q1, registers/METRIC_CLOCK_FIFTHS_V1.md 4df6216667b98088]

## 4. Edge cases

Each case is a small planted input and its exact answer (registers/EDGES_SHAPE_BURST_V1.tsv holds them as data). The plant grammar, the day, m, the roster and the default input (ef_dl_liq_min_usd, A1 S12, a minute-end input) are SHAPE_SLOPE's (its part 4): 'mins:BTC:sell:a,b,c' gives the input a, b, c at m - 2, m - 1, m and 0 at every other minute end; a 'series' case gives the input's values straight to the shape (no A1 underneath, no other minute end has a row), said in its note. In the day call the fire value is the input at m; the counts are S06 to S10.

**Shared input cases** (N3: the producer uses no floor; its own edges are E2 to E8):

| Case | Edge | Planted | Expected |
|---|---|---|---|
| N1a | input empty NO_FILE | coin input ef_liq_long_60s; BTC's USDT file of D missing | every value and count empty NO_FILE, stale (A1 rule 16: no liquidation row, the stream silent) |
| N1b | input empty TRADES_HOLE | coin input ef_liq_long_5s; BTC's trades stop 61 s before m | every setting empty TRADES_HOLE, stale |
| N1c | input empty THIN_FEED | roster BTC, thin | empty THIN_FEED, stale |
| N1d | input empty BAD_INPUT | coin input ef_liq_long_30s; a BTC row with no price at -4 | empty BAD_INPUT, not stale |
| N1e | input empty ALL_COINS_EMPTY | BTC stopped, ETH thin | empty ALL_COINS_EMPTY, stale |
| N1f | input empty NO_ROSTER | no roster file | empty NO_ROSTER |
| N2 | input 0 | no rows | every value FLAT_BASE; counts 720, 2, 5, 15, 60 |
| N4 | across 00:00 | m 00:02; 9,000 at 23:58 and 23:59 of D-1, then 1000, 3000, 6000 | plain 4 (the day starts at 00:00); 2 m 4; 5 m 0.412568; 15 m 1.485297; 60 m 3.408062; counts 2, 2, 5, 15, 60 |
| N5 | read at a fire | coin input ef_liq_long_60s; 1000 at m - 1, 3000 at m, 5,000 dollars at +20; fire at +30 | the fire value 8000 against a base that holds m: plain 67.957713; 2 m 6; 5 m 6.173949; 15 m 10.020874; 60 m 19.69702; counts 721, 2, 5, 15, 60; known_at +20 |
| N6 | too little history | m 00:00; the rows of D-1 not given | every value FEW_POINTS; every count 0 |
| N7 | some coins unseen | ETH stops at -61; BTC 1000, 3000, 3000 and ETH 0, 0, 3000 | 2 m 1: the market reads 3000 at m (ETH out), not 6000 |
| N8 | arrives after e | mins 1000, 3000, 6000; a row stamped -10 received at +30 | 2 m 4: unchanged |

**The shape's own cases:**

| Case | Edge | Planted | Expected |
|---|---|---|---|
| E1 | the five bases | m 00:03; mins 1000, 2000, 3000, 5000 | plain 3.674235 (the square root of 13.5); 2 m 5; 5 m 3.258473; 15 m 5.230877; 60 m 10.368581; counts 3, 2, 5, 15, 60; beside, with the newest: 1.521278 and 1.336306 |
| E2 | flat zero base | 1000 at m alone | every value FLAT_BASE; counts 720, 2, 5, 15, 60; beside 2 m 1.414214 |
| E3 | the plain base empty | m 00:00 | plain FEW_POINTS, count 0; 2 m FLAT_BASE (the zeros of D-1), count 2 |
| E4 | one base point | m 00:01; mins 1000, 3000 | plain FEW_POINTS, count 1; 2 m 5; 5 m 7 |
| E5 | 2 m edges | 9000 at m - 3, 1000 at m - 2, 3000 at m - 1, 6000 at m | 2 m 4 (m - 2 in, m - 3 and m out); beside 1.297771 |
| E6 | 5 m edges | 9000 at m - 6, 1000 at m - 5, 3000 at m - 1, 6000 at m | 5 m 4.458963 |
| E7 | 15 m edges | 9000 at m - 16, 1000 at m - 15, 3000 at m - 1, 6000 at m | 15 m 7.429268 |
| E8 | 60 m edges | 9000 at m - 61, 1000 at m - 60, 3000 at m - 1, 6000 at m | 60 m 14.731385 |
| E9 | minute-end input at a fire | mins 1000, 3000, 6000; 9,000 dollars at +20; fire at +30 | the last full minute: plain 50.921158; 2 m 4; counts 720, 2; beside 2 m 1.297771 |
| E10 | a base point empty | series 0, 1000, TRADES_HOLE, 0, 3000, 6000 | plain, 5, 15, 60 m 4.082483 on 4 points; 2 m 3 |
| E11 | below the base | mins 1000, 3000, 0 | 2 m -2 |
| E12 | half up | series 0, 2, 1.0000005 | every value 0.000001 (z = 0.0000005); counts 2 |
| E13 | half away from 0 | series 0, 2, 0.9999995 | 2 m -0.000001 |
| E14 | known_at from the base | ef_liq_long_60s; 1,000 dollars at -50 received at -1, 2,000 at -20; fire at +30 | 2 m 0.333333; 5 m 1.166667; known_at -1, not the fire value's -20 |
| E15 | flags pass | USDC missing, no rate base, the row of m repeated (6000 at m) | 2 m 4, count 2, both flagged DUPLICATE_ROW, NO_RATE_BASE, USDC_MISSING on BTC |
| E16 | an older flag | the row of m - 2 repeated (2000 there) | 2 m 7, no flag |
| E17 | last minute of D | m 23:59; mins 1000, 3000, 6000 | plain 71.981679, count 1439; 2 m 4 |
| E18 | the plain base reaches past 60 m | 5000 at m - 100, 1000 at m - 1, 3000 at m | plain 15.758351; 60 m 23.303815; 2 m 5 |
| E19 | fire on a minute end | mins 1000, 3000, 6000; fire at +0 | 2 m 4; plain 50.921158: the two calls agree |
| E20 | a full day | market input | 1,440 rows per setting |
| E21 | a full day | coin input ef_liq_long_5s | 1,440 rows for BTC |


The fire id form (FID):

| case | edge | planted | expected |
|---|---|---|---|
| E22 | two fires of one coin at one second and microsecond (CUSUM_W30 and CUSUM_W40) | in:ef_liq_long_60s; roster:BTC,ETH; mins:BTC:sell:1000,3000; liq:r9:BTC:T:20:sell:1:5000 | S01 rows=2 at BTC, m + 30.94 s: at()'s row twice, equal but fid=BTC_1787313630_w30 and fid=BTC_1787313630_w40 |

The built day at every minute end (SH2):

| case | edge | planted | expected |
|---|---|---|---|
| E23 | the built day at every minute end, the fire rows beside (the plant of E22: two fires of one coin at one moment, CUSUM_W30 and CUSUM_W40) | in:ef_liq_long_60s; roster:BTC,ETH; mins:BTC:sell:1000,3000; liq:r9:BTC:T:20:sell:1:5000 | S01 rows=2882: BTC and ETH, 1,440 minute rows each without a fid (day()'s rows), and the two fires' rows at BTC, m + 30.94 s, fid=BTC_1787313630_w30 and fid=BTC_1787313630_w40 (2 x 1,440 + 2) |

## 5. Test cases (run in the test step)

| Test | What runs | Passes when |
|---|---|---|
| T1 Edge cases | each case planted as raw liquidation files (plant_A1_v1.py) and read through A1's day() and at(), or as a series, then through prod_SHAPE_BURST_v1 (prove_SHAPE_BURST_v1.py) | every setting the case is about gives its exact answer, flags, stated stamps and stated variants |
| T2 Two readings | each case through the independent reading (oracle_SHAPE_BURST_v1.py, on the input reading of oracle_SHAPE_SLOPE_v1.py), checked by edges_check_shape_v1.py | it equals the hand answer |
| T3 Real day | 17 Sep 2026: the 8 test inputs (A1's day rows of 17 and 16 Sep), every coin and the market, every setting and the variant at every minute end | every row equals the reading's recompute on the same rows, written apart from the producer |
| T4 Stamps and empties | every row of T3 through stamp_rows | the 8 stamps filled; empty never 0; known_at never after as_of |
| T5 Same bytes | day() run twice on the same rows | the same hash |
| T6 Levels | from T3 | the scale per input written into part 1 (not run in edition 1) |
| Breaks | one rule of the producer changed in memory (prove_SHAPE_BURST_v1.py --break) | every break fails some case |

**Results (the JUDGE lane, 4 Oct 2026, on the files of this edition):**
- T2: edges_check_shape_v1.py --selftest: SELFTEST: ALL EXPECTATIONS HOLD; EDGES SHAPE_BURST: 33 cases, 10 settings: PASS.
- T1: 33 cases planted and run through prod_SHAPE_BURST_v1 (root judge_scratch/plants_SH_BURST_r1): PASS in 13.2 s.
- Breaks, each caught: B1 the base holds the fire value's own minute end (rule 4): 112 failures; B2 the spread divided by n - 1 (rule 7): 54; B3 the plain base starts at 00:00 of D-1 (rule 4): 9; B4 rounding half to even (rule 8): 6 (E12, E13).
- T3, 17 Sep 2026: the 8 test inputs from A1's day rows of 17 and 16 Sep: 4,176,000 rows (values with their variant, and counts) against the reading's own loop on the same rows (oracle real_day: the day base as running sums, the windows point by point, the root rounded on whole numbers): 0 differ. Not mostly empty: the market's long input has a z at 1,438 of 1,440 minute ends (plain; 2 FEW_POINTS at 00:00 and 00:01) and at 1,018 (2 m; 422 FLAT_BASE); the coins' 60 s long input at 62,868 of 69,120 (plain) and 3,640 (2 m; 65,480 FLAT_BASE). at(e) at 5 moments for one coin of each input, the fire value from A1's at(): 400 of 400 equal the reading.
- T4: 6,264,000 rows stamped, 0 bad; the stamper refuses a value beside a reason and a known_at after as_of.
- T5: day() twice gives the same hash for each of the 8 inputs.
- Time: day() for the 8 inputs 22.0 s, 6,264,000 rows (values, variants, counts); a coin input with 48 coins 2.2 to 4.7 s (the machine shared with other lanes).
- T6: not run in edition 1.

**T5 hashes (edition 2).** day(20260917) of each test input on A1's day rows of 17 and 16 Sep, hashed by prove_SHAPE_BURST_v1.digest (sha256 of repr(sorted(out.items())), 16 hex): recorded twice the same by the test runs of 4 to 5 Oct 2026 ($HOME/judge_scratch/plants_SH_T3_BURST_c3; copied into ${DATA_DRIVE}/judge_scratch/work_SH1/RECORDED_T5_SHAPES_20260917.tsv a26ec0912e7b3588) and computed again in the build job 6301 of 5 Oct 2026: EQUAL, 8 of 8.

| Input | A1 setting | T5 hash |
|---|---|---|
| ef_liq_long_5s | S01 | 817f3493f8e9d45f |
| ef_liq_short_5s | S02 | d66f9a19e808f6dd |
| ef_liq_long_30s | S03 | 25fd6226b95b071a |
| ef_liq_short_30s | S04 | 6ebbacdfd892309e |
| ef_liq_long_60s | S05 | d023c75a7a533737 |
| ef_liq_short_60s | S06 | 361edbf26c734308 |
| ef_dl_liq_min_usd | S12 | a2238e874a24ae5f |
| ef_dl_liq_min_short_usd | S13 | c3750d3e525566d5 |

Joined (sha16 of 'input=hash;' in this order; the l0b manifest's t5_hash on 17 Sep): 7d55d074682d42bd.

**Built days (edition 2; the owner's ruling 4 of 5 Oct 2026: at the fires only; ruling 1: the engine's CUSUM EXHAUSTION triggers).** ${DATA_DRIVE}/volat_l0b/<D>/SHAPE_BURST.tsv.gz, written through l0b_write_v1.py (6f2f1dbd37ef68f7) by the driver ${DATA_DRIVE}/judge_scratch/work_SH1/drive_l0b_SHAPE_BURST.py on sh1_common_v1.py (896c8f760e10e792): one row per fire, test input and name of at() (name A1.<input setting>.<setting>[.<variant>], coin the fire's, as_of_us the fire's t). Before each write: the inputs (A1's day of D and D-1, and its read at each fire, computed in the job as the tests did) equal to the built A1 file of D; T5 per input (17 Sep); T3 at the fires against the test's own recompute of a read at e; the day computed a second time from the start: the same text; every row stamped. After: the files read back alone (check_file_SH1_v1.py 36e5398a7f580b13): form 0 faults.

| Day | Job | Verdict | Fires | Rows | file_sha16 | text_sha16 | T3 at the fires |
|---|---|---|---|---|---|---|---|
| 20260917 | 6301 | EQUAL | 213 | 22,860 | e9652413ceb3f0b2 | e31d0f16bffe89db | 15,240 setting rows, 0 differ |
| 20260720 | 6302 | NO_T5 (second run the same text) | 115 | 13,800 | 713d82f71c3ece65 | d7e35f228b977621 | 9,200 setting rows, 0 differ |

### FID, 5 Oct 2026: the tests of edition 3

| test | how | result |
|---|---|---|
| T2 | edges_check_v14 --producer SHAPE_BURST --tag SHAPE_BURST --card ../registers/CARD_SHAPE_BURST_V3.md --selftest, job 6666 | in hb/FID.txt and the package return |
| T1 | work_FID/pair_fid_v4.py (4c3166c2f8672e38), job 6636: case E22 through prod_SHAPE_BURST_v2 (P1 one fid per row, the planted fire's; P2 the two fires' rows equal but the fid; P3 the flags = join(the producer's flags, fid); P4 keys unique); the cases before E22: edition 1's T1 stands, day() and at() are its own function objects (identity printed True) | E22 PASS |
| breaks | job 6636: FB1 75 failures; FB2 60 failures; FB3 0 failures | FB1 CAUGHT, FB2 CAUGHT, FB3 NOT CAUGHT (FB3, the fid in place of the flags, is seen only where the case's rows carry a flag) |
| T3 20260917 | job 6629 (the l0b driver of the edition before, this edition's rows, into a scratch root; work_FID/t3_fid_v4.py against the built file and the fire list read apart): F1 22860 rows equal but the flag, the flags = join(old, fid); F2 every fid an engine CUSUM EXHAUSTION trigger of its coin, at or before its row; F3 keys unique; F4 1 pairs at one coin and microsecond | PASS |
| T3 20260720 | job 6630 (the l0b driver of the edition before, this edition's rows, into a scratch root; work_FID/t3_fid_v4.py against the built file and the fire list read apart): F1 13800 rows equal but the flag, the flags = join(old, fid); F2 every fid an engine CUSUM EXHAUSTION trigger of its coin, at or before its row; F3 keys unique; F4 3 pairs at one coin and microsecond | PASS |
| T4 20260917 | job 6659 (work_FID/t4_fid_v1.py on the written day): every row through prod_stamper_v2 with this edition's producer files | 22860 rows stamped, 0 refused, 0 without a fid: PASS |
| T4 20260720 | job 6659 (work_FID/t4_fid_v1.py on the written day): every row through prod_stamper_v2 with this edition's producer files | 13800 rows stamped, 0 refused, 0 without a fid: PASS |
| T5 20260917 | day() hash in job 6629, against the recorded T5 | 7d55d074682d42bd EQUAL (recorded 7d55d074682d42bd); the written text b4f59d9a80521a28 (the rebuild must give the same text) |
| T5 20260720 | day() hash in job 6630, against the recorded T5 | e9eac89dcc8b36c9 NO_T5 (recorded None); the written text 10fb76fee4fe2782 (the rebuild must give the same text) |
| scale (T6) | unchanged: part 1 of edition 2 | the values are edition 1's |

### SH2, 5 Oct 2026: the tests of edition 4

| test | how | result |
|---|---|---|
| T2 | edges_check_v14 --producer SHAPE_BURST --tag SHAPE_BURST --card ../registers/CARD_SHAPE_BURST_V4.md --selftest, job 6802 | in hb/SH2.txt and the package return (run on this file) |
| T1 new case | work_SH2/t1_sh2_v1.py (61fa64b3413f3926), job 6790: case E23 planted by the prover, through prod_SHAPE_BURST_v2 (day(), at(), fire_row()) and sh2_common_v1.assemble (S1 to S5) | T1 SH2 SHAPE_BURST E23: PASS (0 faults, 7.2 s); BREAK SB1 (the fire rows left out): 16 failures: CAUGHT; BREAK SB2 (the minute rows left out (ruling 4's form)): 31 failures: CAUGHT; BREAK SB3 (the first fire's fid joined on every minute row): 45 failures: CAUGHT; BREAK SB4 (the minute rows of the fire's coin only): 31 failures: CAUGHT |
| T1 counted cases | work_SH2/t1old_sh2_v1.py (e3e9a0690867c5c0), job 6790: every case of EDGES_SHAPE_BURST_V3 but E22 and E23 (their own tools), through the prover's one() on prod_SHAPE_BURST_v1 (edition 2's day() and at()), the workers loading the producer in their initializer; the prover's breaks | T1 SHAPE_BURST: 33 cases planted (11.8 s) and run through prod_SHAPE_BURST_v1: PASS (26.4 s); BREAK B1 (the base holds the fire value own minute end (rule 4)): 112 failures: CAUGHT; BREAK B2 (the spread divided by n - 1 (rule 7)): 54 failures: CAUGHT; BREAK B3 (the plain base starts at 00:00 of D-1 (rule 4)): 9 failures: CAUGHT; BREAK B4 (rounding half to even (rule 8)): 6 failures: CAUGHT |
| T1 fire id case | work_FID/pair_fid_v4.py (4c3166c2f8672e38), job 6790: case E22 on EDGES_SHAPE_BURST_V3 | T1 FID SHAPE_BURST E22: PASS (0 faults, 3.3 s); BREAK FB1 (the fid left out): 75 failures: CAUGHT; BREAK FB2 (the fid without its window): 60 failures: CAUGHT; BREAK FB3 (the fid in place of the flags): 0 failures: NOT CAUGHT |
| T3 20260917 | job 6778: work_SH2/drive_sh2_SHAPE_BURST_v1.py into a scratch root (its proof before the write), then work_SH2/t3_sh2_v2.py (4f6b81c539c5a771, written apart: the reading through the prover's own T3 comparison) on the written file | driver: P1 417600 rows of the 8 A1 settings against the built A1 file (417600 rows, prod_A1_v2.py c9f813ba60f4ac20): 0 differ; P3 BURST 20260917: 15240 setting rows against the reading (fr_row), 0 differ; 7620 variant rows (the producer only) []; P5 6286860 rows stamped (minute rows and fire rows), 0 bad; P6 6264000 minute rows, 22860 fire rows, 120 names; 0 faults []; P7 22860 rows with a fid here, 22860 rows in ${DATA_DRIVE}/volat_l0b/20260917/SHAPE_BURST.tsv.gz EQUAL LINE FOR LINE; P4 SECOND RUN: 6286860 rows, text dae931d0ef18229c against dae931d0ef18229c: THE SAME TEXT (107.0 s); P2 T5 BURST 20260917: joined computed 7d55d074682d42bd, recorded 7d55d074682d42bd: EQUAL; written 20260917 SHAPE_BURST EQUAL rows 6286860 file_sha16 3c5db3950bf58ba1 text_sha16 dae931d0ef18229c (433 s); checker: BURST 20260917: 6264000 minute rows (4176000 setting rows checked against the reading, their variants beside), 22860 fire rows; M1 0 differ; M2 0 grid faults; M3 fire rows EQUAL; M4 0 key faults; T4 6286860 rows stamped, 0 bad: PASS (81 s) |
| T3 20260720 | job 6777: work_SH2/drive_sh2_SHAPE_BURST_v1.py into a scratch root (its proof before the write), then work_SH2/t3_sh2_v2.py (4f6b81c539c5a771, written apart: the reading through the prover's own T3 comparison) on the written file | driver: P1 434880 rows of the 8 A1 settings against the built A1 file (434880 rows, prod_A1_v2.py c9f813ba60f4ac20): 0 differ; P3 BURST 20260720: 9200 setting rows against the reading (fr_row), 0 differ; 4600 variant rows (the producer only) []; P5 6537000 rows stamped (minute rows and fire rows), 0 bad; P6 6523200 minute rows, 13800 fire rows, 120 names; 0 faults []; P7 13800 rows with a fid here, 13800 rows in ${DATA_DRIVE}/volat_l0b/20260720/SHAPE_BURST.tsv.gz EQUAL LINE FOR LINE; P4 SECOND RUN: 6537000 rows, text 759601404b75289d against 759601404b75289d: THE SAME TEXT (117.0 s); P2 T5 BURST 20260720: joined computed e9eac89dcc8b36c9, recorded None: NO_T5; written 20260720 SHAPE_BURST NO_T5 rows 6537000 file_sha16 b87fb3438f635ee8 text_sha16 759601404b75289d (430 s); checker: BURST 20260720: 6523200 minute rows (4348800 setting rows checked against the reading, their variants beside), 13800 fire rows; M1 0 differ; M2 0 grid faults; M3 fire rows EQUAL; M4 0 key faults; T4 6537000 rows stamped, 0 bad: PASS (87 s) |
| T4 | the T3 jobs: every row of the written file through the producer's stamp_rows (the driver's P5 before the write, the checker's T4 on the file) | 17 Sep: 6286860 rows stamped, 0 bad; 20 Jul: 6537000 rows stamped, 0 bad |
| T5 | the driver's P2 (day() of each input hashed as the tests hash it) and P4 (the whole day again from the start, hashed in the writer's order) | 17 Sep computed 7d55d074682d42bd, recorded 7d55d074682d42bd: EQUAL; 20 Jul computed e9eac89dcc8b36c9, recorded None: NO_T5; the second run the same text on both days (17 Sep dae931d0ef18229c, 20 Jul 759601404b75289d): the build of 20 Jul must write the text 759601404b75289d |
| measure | the T3 run of 20 Jul (job 6777), the 8 test inputs | SHAPE_BURST 20260720: rows 6537000 (minute 6523200, fire 13800), names 120, coins 51, file 42.1 MB (42119307 bytes); build 118.9 s = A1 inputs 26.0 + day() 53.9 + fire values and rows 13.3 + write 25.7; peak memory 4136 MB (this process), 201 MB (largest finished child); job 430 s; the build job's own numbers in work_SH2/REPORT_SH2_V1.md |
| scale (T6) | unchanged | the values are edition 1's |

### A1E, 6 Oct 2026: the tests of edition 5 (the build's A1 through prod_A1_v2: work_A1E/sh1_common_fid_v3.py 168acda94cbd9d8e, work_A1E/sh2_common_v2.py a277cfa4fd891e16, work_A1E/drive_sh2_SHAPE_BURST_v2.py 445d159824c644be, run as in force by work_DB2/drivers_v3/drive_db2_ruled_v1.py 193b740d31eebcd5 in module mode; producer unchanged, code/prod_SHAPE_BURST_v2.py ac704ff9a45711fe; logs in ${DATA_DRIVE}/judge_scratch/work_A1E)

| test | how | result |
|---|---|---|
| T2 | edges_check_v14.py e19171305bb52189 --producer SHAPE_BURST --tag SHAPE_BURST --card (this card) --selftest, from code/ with registers/EDGES_SHAPE_BURST_V4.tsv 53a3660f5f301743 and the reading code/oracle_SHAPE_BURST_v2.py cd8ec86ee9411712 (both first checked as drafts in the scratch copy work_A1E/t2s, as STEP3_TEST_SKILL_V4 says); control: the V3 cases with this reading fail only at N1a's stated stamps | SELFTEST: ALL EXPECTATIONS HOLD; EDGES SHAPE_BURST: 35 cases, 10 settings: PASS (logs work_A1E/t2s/T2S_BURST_draft.log, T2S_BURST_ctl_V3cases.log; on this file work_A1E/T2F_SHAPE_BURST.log) |
| T1 | code/prove_SHAPE_BURST_v2.py 1cd6d01c84db7047 (= prove_SHAPE_BURST_v1 with A1 through code/prod_SHAPE_INPUT_v2.py 982139790a3cefea, that is prod_A1_v2) on registers/EDGES_SHAPE_BURST_V4.tsv, 2 workers, in the workspace (fork: the prover loads the producer in main, so the Mac's spawn pool cannot run it) | every case the prover counts PASS, N1a included: 33 of 33; the 2 cases with their own tools (E22 the fire id form, E23 the built day at every minute end; rows= answers) are not run by the prover, as for the edition before (job 6790: work_FID/pair_fid_v4.py and work_SH2/t1_sh2_v1.py, PASS); they carry no A1 stamp, and the built days of job 8299 match the finals row for row (log work_A1E/T1_SH_BURST_v2.log) |
| Breaks | code/prove_SHAPE_BURST_v2.py --break, every case, in the workspace (fork) | B1 the base holds the fire value's own minute end (rule 4): 112 failures; B2 the spread divided by n - 1 (rule 7): 54; B3 the plain base starts at 00:00 of D-1 (rule 4): 9; B4 rounding half to even (rule 8): 6 (E12, E13): all caught, each count equal to the edition before's (the 2 own-tool cases fail in every run and are not counted; logs work_A1E/BRK_SH_BURST_v2_B<n>.log) |
| T3 14 Jul | P1 INPUTS of the build's common part (a1_inputs, then input_check against the built A1 file volat_l0b/20260714/A1.tsv.gz, prod_A1_v2), job 8299; the full build of 14 Jul cannot run: registers/RULED_FIRES_V2.tsv has no 14 Jul row and no shape was built on 6 to 19 Jul | sh1_common_fid_v3: 434,880 rows of the 8 A1 settings, 0 differ (the check passes); the control sh1_common_fid_v2 (prod_A1_v1): 164 differ, stale 0 where A1 says 1 (a build would stop there) |
| T3 20, 21 Jul | the full chain into the test root work_A1E/test_S_8299 (job 8299), each day against its final volat_l0b/<D>/SHAPE_BURST.tsv.gz | 20 Jul: 6,537,000 rows; P1 0 differ; P3 13,800 fire rows 0 differ; rows after the banner ba0d24710aa14d8e and t5 e9eac89dcc8b36c9: EQUAL. 21 Jul: 6,534,840 rows; P1 0 differ; P3 11,640 fire rows 0 differ; rows 90cc0d2ca2c318f0 and t5 e64ec59fc983dbda: EQUAL |
| T3 17 Sep | the same chain (job 8299) | 6,286,860 rows; P1 417,600 rows 0 differ; P3 22,860 fire rows 0 differ; P2 T5 7d55d074682d42bd EQUAL to the recorded T5 (work_SH1/RECORDED_T5_SHAPES_20260917.tsv) |
| T4 | the chain's P5 (every row through stamp_rows) and awk over the 3 test files (job 8356) | P5: 0 bad on each day; awk: 19,358,700 rows, 0 faults (8 fields, as_of and known_at filled, known_at never after as_of, stale 0 or 1, never a value beside a reason, never an empty without one) |
| T5 | the chain's P4 (the whole day again from the start) | THE SAME TEXT on each day: 20 Jul 759601404b75289d, 21 Jul 0468dffeaa6ee260, 17 Sep dae931d0ef18229c |

### A1E, 6 Oct 2026: the tests of edition 6 (code/prod_SHAPE_BURST_v4.py 7f455b35ef28304a: an import-only edition, THE FAST PATH of FOR ALL 21:41:50Z; logs in ${DATA_DRIVE}/judge_scratch/work_A1E)

| test | how | result |
|---|---|---|
| T1, T2 | carried: the same rules, cases (35) and reading as the edition before (the core differs from edition 1's only in its import lines) | T1 33 of 33 (2f, prove_SHAPE_BURST_v2 on EDGES_SHAPE_BURST_V4.tsv); T2 on this card: SELFTEST: ALL EXPECTATIONS HOLD |
| day() byte-equal | job 8645 (exit 0, 1,328 s, peak 3,314 MB, 5.9 cores): per day the 37-coin A1 built by prod_A1_v3 (its driver work_CLK/drivers/drive_l0b_A1v3_day.py ae79c1a9f18ef63a) into a version root, then this kind through the new chain in a pool member context (drive_db2_ruled_v1 module mode, DB2_PE = A1E's test list work_A1E/gE/PE_TEST_A1E_V1.tsv bfbbbd98da5b3d87), against the in-force chain's file of the same day (jobs 8546 c and 8587, A1 built by prod_A1_v2) | P1 0 differ (A1 read in the version root), P3 0, P4 THE SAME TEXT, P5 0, P6 0, VERDICT; rows after the banner 20 Jul eba8f3033b2493b3, 21 Jul 9726ca1c08a89b00: equal to the in force: PASS |
| T5 | job 8645: P4, the second run of the day in the same job | THE SAME TEXT, each day: PASS |

INSTALL PASS SHAPE_BURST prod_SHAPE_BURST_v4.py 7f455b35ef28304a IMPORT FAST PATH PASS jobs 8645
