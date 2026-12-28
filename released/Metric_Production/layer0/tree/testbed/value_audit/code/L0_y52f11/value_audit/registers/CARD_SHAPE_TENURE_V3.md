# SHAPE_TENURE: the card (edition 3)

**Edition 3 (FID, the JUDGE lane, 5 Oct 2026, package FID, board item 1g)** = CARD_SHAPE_TENURE_V2.md (3c66f665a415a6a0) plus THE FIRE ID FORM, nothing else changed: rule 13 (part 3), the built day's rows (part 2), case E17 (part 4), the tests of this edition (part 5, at the end). Producer: code/prod_SHAPE_TENURE_v2.py (212d90acf50df851) = code/prod_SHAPE_TENURE_v1.py (160dc505412c21ea) imported whole and checked by its sha16 at import (every value, row, call and stamp of that edition unchanged), plus fire_row(F, r); the form's one helper code/l0b_fire_form_v1.py (ddabd763d8519738). Settings registers/SETTINGS_SHAPE_TENURE_V1.tsv and the reading code/oracle_SHAPE_TENURE_v2.py unchanged (the new case is a structure case: its exact flags are checked by T1).


Edition 2 = edition 1 (afddbac062e43ec2) with two things added at the end of part 5, nothing else changed (SH1, the JUDGE lane, 5 Oct 2026, package SH1): the T5 hashes of 17 Sep per test input (the pass rule: T5 written into the card), and the days built by the owner's ruling 4 of 5 Oct 2026 (the shapes at the fires only, one row per fire).

Producer SHAPE_TENURE: 1,188 metrics in 6 settings (5 values and 1 count, each over the 198 inputs). Input: any producer's values; the input is a setting. Test inputs: the 8 that A1 makes. Status: defined, built and tested by the JUDGE lane, 4 Oct 2026 (PAPER F258, brief registers/BRIEF_SHAPES_V1.md); every OPEN choice is applied with its option A and listed for the JUDGE (part 3).

## 1. Purpose and meaning

**What it is.** How many minutes the input has stayed in the band it is in now. The bands are the thirds of the input's own base (the minute ends before the fire value: the day so far, or the last 2, 5, 15 or 60): low, middle or high by the share of the base strictly below a value. TENURE counts the base minute ends, newest first, whose value sits in the fire value's band, and stops at the first that does not. One whole number per coin (a coin input) or for the market (a market input), at each of the 1,440 minute ends of a day and at a moment the caller names; beside the plain value, a count: how many base points shaped the bands.

**What it is used.** Is the input's level fresh or held: the number the shape word FRESH or HELD is cut.

**How to read it.**
- 0: the minute before was in another band (or empty): the band is fresh. 12: the 12 minute ends before were all in this band. Empty is never 0.
- A windowed TENURE is at most its window (2, 5, 15 or 60).
- An input that is mostly 0 sits in the low band most of the day: TENURE then counts the run of zeros, and a value above every base value starts a fresh high band at 0.
- At a fire the fire value is the input's own read at the fire second (a fire-second input) or its last full minute (a minute-end input).

**Who reads it.** Left out of this copy: which of our strategies and labels read these settings, and how. (The empty lines keep the line numbers that other documents name.)





**The five decisions.** Left out of this copy: which setting helps with the entry, the side, fade or ride, the exit and the why. Every card has to say it for all five. (The empty lines keep the line numbers.)









**The settings.**

| Setting | Kind | Base | Value | Inputs | Metrics |
|---|---|---|---|---|---|
| S01 | value | the minute ends of D before the fire value | minutes the band held | 198 | ES.<input>__TENURE |
| S02 | value | the 2 minute ends before it | the same, at most 2 | 198 | ES.<input>__TENURE_2m |
| S03 | value | the 5 before it | at most 5 | 198 | ES.<input>__TENURE_5m |
| S04 | value | the 15 before it | at most 15 | 198 | ES.<input>__TENURE_15m |
| S05 | value | the 60 before it | at most 60 | 198 | ES.<input>__TENURE_60m |
| S06 | count | as S01 | base points with a value | 198 | ES.<input>__tenure_min_n |

Every TENURE row of REST_CLASSES_V1 (e4721f099c15a968, class shape, family TENURE) is in exactly one setting: 6 x 198 = 1,188. The inputs are listed in registers/SETTINGS_SHAPE_TENURE_V1.tsv: 8 are NOT FOUND, inputs with no producer: ef_range_300s, ef_range_300s_fix, mkt_breadth, mkt_breadth_n, mkt_mkt_funding, mkt_mkt_oi_n, mkt_mkt_spread, mkt_mkt_taker.

**The scale and the limits.** Filled by the test run (T6).

## 2. Inputs and outputs

As SHAPE_BURST part 2: the day rows of D and D-1 of the input setting, and at a moment e the input producer's read at e (the fire value); the same 8 test inputs; the same 8 stamps (producer SHAPE_TENURE; as_of the minute end, or the fire value's own as_of at a read at e; known_at the latest known_at of the fire value and the base points with a value; max_staleness 60 s; stale only through a stale input reason). A value or a count is a whole number, or empty with its reason.
- Beside, switched off: none (the B options of part 3 are described, not built).
- Empty reasons: passed through from the input NO_ROSTER, NO_FILE, TRADES_HOLE, THIN_FEED, BAD_INPUT, ALL_COINS_EMPTY; the shape's own FEW_POINTS
- Flags: the fire value's flags pass through, here A1's USDC_MISSING, DUPLICATE_ROW, NO_RATE_BASE, BAD_INPUT

- **The built day (FID, rule 13)**: fire_row(F, r) gives the row the l0b driver writes for one fire F from at()'s row r of that fire (SH1's form, one row per fire, input and name: ruling 4): the fire's coin, the fire's t, at()'s value and stamps, the flags with fid=<the fire's fid> after them. Every row of a fire carries 'fid=<fid>' after its flags; the fid is the row's key, not a code of its value, so the reasons and flags lines of this part are unchanged.

## 3. Where the information comes from, and how it is processed

**Source.** As SHAPE_BURST: the input producer's day rows of D and D-1 and its read at e, each read once; the old code (shapes.py of words_frozen_20260912_v6) is never a source.

**Processing.** Each line is a requirement; its ruling is in brackets. w is the window in minutes (2, 5, 15, 60).
1. Per coin or market, as SLOPE rule 1.
2. The fire value F and its moment tau, as BURST rule 2.
3. F empty: every setting empty with F's reason and stale; no flag (as BURST rule 3).
4. The base, as BURST rule 4: plain, the minute ends of D from 00:00 strictly before tau; windowed, the w minute ends before tau, those of D-1 read from its rows.
5. The bands: over the n base points with a value, the share below of a value x is s(x) = the number of base values strictly below x, divided by n; the band is low when s(x) < 1/3, middle when 1/3 <= s(x) < 2/3, high when s(x) >= 2/3. Every base point is banded with these same edges, cut at the fire (OPEN B, OPEN K).
6. The value: the number of base minute ends, counted from the latest one before tau backwards, whose value is in F's band; the first base minute end that is in another band, is empty or has no row stops the count; in minutes, one per minute end (OPEN E, OPEN U).
7. n = 0: the value is empty FEW_POINTS, not stale.
8. The count S06: n of the plain base (OPEN C).
9. Flags: F's flags on every valued row; an empty row carries none. known_at: the latest known_at of F and the base points with a value (all of them cut the bands); an empty row: as_of.
10. A value and a count are whole numbers; nothing is rounded.
11. The day call: every setting at each of the 1,440 minute ends of D, as_of the minute end. The read at e: as BURST rule 13.
12. The input's rows are read once per call; no clock, no randomness, no file written.

**OPEN choices** (no record decides; A is applied, B is for the JUDGE):

| Id | Choice | A (applied) | B |
|---|---|---|---|
| B | the bands | thirds by the share of the base strictly below (an input stuck at its lowest value is low) | thirds by the share at or below |
| K | when the edges are cut | once, at the fire, for every base point | each point banded with the edges known at its own minute |
| E | an empty point | stops the count (the band is not known to have held) | skipped |
| U | what it counts, in what unit | minute ends, in minutes | seconds from the oldest minute end of the run to tau |
| C | what the count counts | the plain base points with a value | the minute ends the count walked |
| H, N | the base's last point; a window across 00:00 | as BURST A | as BURST B |
| G | flags | as SLOPE A | as SLOPE B |

13. **The fire id form** (FID): flags carries fid=<fid> of the row's fire: every row of the built day that belongs to a fire carries 'fid=<fid>' after any flag already there, comma joined (l0b_fire_form_v1.join), an empty row too (the row's key, not a word about its value), exactly one per row; the fid exactly as prod_reader_fire_list_v1.py writes it (the engine log's fid: <COIN>_<whole second>, with _w30 or _w40 for CUSUM_W30 and CUSUM_W40); a reader keys a fire row by (name, coin, as_of_us, fid). The fire is the one whose moment at() was read at. [the JUDGE's fire id form for every package, 5 Oct 2026, board item 1g; the owner's ruling 17 (both rows kept) now for every producer; DRAFT_UI_INTERFACE_V1_50_RIDER8_FIRE_ID.md]

## 4. Edge cases

Each case is a small planted input and its exact answer (registers/EDGES_SHAPE_TENURE_V1.tsv holds them as data). The plant grammar, the day, m, the roster and the default input (ef_dl_liq_min_usd, A1 S12, a minute-end input) are SHAPE_SLOPE's (its part 4): 'mins:BTC:sell:a,b,c' gives the input a, b, c at m - 2, m - 1, m and 0 at every other minute end; a 'series' case gives the input's values straight to the shape (no A1 underneath, no other minute end has a row), said in its note. In the day call the fire value is the input at m.

**Shared input cases** (N3: the producer uses no floor; its own edges are E2, E3 and E6, E7):

| Case | Edge | Planted | Expected |
|---|---|---|---|
| N1a | input empty NO_FILE | coin input ef_liq_long_60s; BTC's USDT file of D missing | every value and the count empty NO_FILE, not stale |
| N1b | input empty TRADES_HOLE | coin input ef_liq_long_5s; BTC's trades stop 61 s before m | every setting empty TRADES_HOLE, stale |
| N1c | input empty THIN_FEED | roster BTC, thin | empty THIN_FEED, stale |
| N1d | input empty BAD_INPUT | coin input ef_liq_long_30s; a BTC row with no price at -4 | empty BAD_INPUT, not stale |
| N1e | input empty ALL_COINS_EMPTY | BTC stopped, ETH thin | empty ALL_COINS_EMPTY, stale |
| N1f | input empty NO_ROSTER | no roster file | empty NO_ROSTER |
| N2 | input 0 | no rows | low band held all day: 720; 2; 5; 15; 60; count 720 |
| N4 | across 00:00 | m 00:02; 9,000 at 23:58 and 23:59 of D-1, then 1000, 3000, 6000 | plain 0 (the day starts at 00:00); 2 m 0; 5 m 1; 15 m 4; 60 m 4; count 2 |
| N5 | read at a fire | coin input ef_liq_long_60s; 1000 at m - 1, 3000 at m, 5,000 dollars at +20; fire at +30 | the fire value 8000: plain 2; 2 m 0; 5 m 1; 15 m 2; 60 m 2; count 721; known_at +20 |
| N6 | too little history | m 00:00; the rows of D-1 not given | every value FEW_POINTS; count 0 |
| N7 | some coins unseen | ETH stops at -61; BTC 1000, 3000, 3000 and ETH 0, 0, 3000 | 2 m 1: the market reads 3000 at m (ETH out), not 6000 |
| N8 | arrives after e | mins 1000, 3000, 6000; a row stamped -10 received at +30 | plain 2; 2 m 0: unchanged |

**The shape's own cases:**

| Case | Edge | Planted | Expected |
|---|---|---|---|
| E1 | the five bases | m 00:03; mins 10, 20, 30, 25 | plain 1; 2 m 1; 5 m 1; 15 m 3; 60 m 3 (the zeros of D-1 widen the base); count 3 |
| E2 | the 1/3 edge | m 00:06; 60, 50, 40, 10, 20, 30 then 25 | plain 1: s(25) = 2/6 is middle |
| E3 | the 2/3 edge | m 00:06; 10, 20, 30, 60, 40, 50 then 45 | plain 1: s(45) = 4/6 is high |
| E4 | an empty point stops the count | series 0, 0, TRADES_HOLE, 0, 0, 0 | 2 in every window; count 4 |
| E5 | above every base value | 1000 at m alone | 0 in every window; count 720 |
| E6 | no base point | m 00:00 | plain FEW_POINTS, count 0; 2 m 2 (the zeros of D-1) |
| E7 | one base point | m 00:01; mins 1000, 3000 | plain 0, count 1; 2 m 0 |
| E8 | minute-end input at a fire | mins 1000, 3000, 6000; 9,000 dollars at +20; fire at +30 | the last full minute: plain 2; 2 m 0; count 720 |
| E9 | known_at from the base | ef_liq_long_60s; 1,000 dollars at -50 received at -1, 2,000 at -20; fire at +30 | 2 m 1; known_at -1, not the fire value's -20 |
| E10 | flags pass | USDC missing, no rate base, the row of m repeated (6000 at m) | plain 2 and count 720, both flagged DUPLICATE_ROW, NO_RATE_BASE, USDC_MISSING on BTC |
| E11 | an older flag | the row of m - 2 repeated (2000 there) | plain 2, no flag |
| E12 | last minute of D | m 23:59; mins 1000, 3000, 6000 | plain 2, count 1439 |
| E13 | fire on a minute end | mins 1000, 3000, 6000; fire at +0 | plain 2: the two calls agree |
| E14 | a full day | market input | 1,440 rows per setting |
| E15 | a full day | coin input ef_liq_long_5s | 1,440 rows for BTC |
| E16 | the day run stops at 00:00 | m 00:02, no rows | plain 2, count 2 (D-1 is not in the day base); 2 m 2; 5 m 5 |


The fire id form (FID):

| case | edge | planted | expected |
|---|---|---|---|
| E17 | two fires of one coin at one second and microsecond (CUSUM_W30 and CUSUM_W40) | in:ef_liq_long_60s; roster:BTC,ETH; mins:BTC:sell:1000,3000; liq:r9:BTC:T:20:sell:1:5000 | S01 rows=2 at BTC, m + 30.94 s: at()'s row twice, equal but fid=BTC_1787313630_w30 and fid=BTC_1787313630_w40 |

## 5. Test cases (run in the test step)

| Test | What runs | Passes when |
|---|---|---|
| T1 Edge cases | each case planted as raw liquidation files (plant_A1_v1.py) and read through A1's day() and at(), or as a series, then through prod_SHAPE_TENURE_v1 (prove_SHAPE_TENURE_v1.py) | every setting the case is about gives its exact answer, flags and stated stamps |
| T2 Two readings | each case through the independent reading (oracle_SHAPE_TENURE_v1.py, on the input reading of oracle_SHAPE_SLOPE_v1.py), checked by edges_check_shape_v1.py | it equals the hand answer |
| T3 Real day | 17 Sep 2026: the 8 test inputs (A1's day rows of 17 and 16 Sep), every coin and the market, every setting at every minute end | every row equals the reading's own loop on the same rows |
| T4 Stamps and empties | every row of T3 through stamp_rows | the 8 stamps filled; empty never 0; known_at never after as_of |
| T5 Same bytes | day() run twice on the same rows | the same hash |
| T6 Levels | from T3 | the scale per input written into part 1 (not run in edition 1) |
| Breaks | one rule of the producer changed in memory (prove_SHAPE_TENURE_v1.py --break) | every break fails some case |

**Results (the JUDGE lane, 4 Oct 2026, on the files of this edition; the tests begun at 22:26 UTC were stopped by a machine restart and run again in full at the second resume, 23:34 to 23:40 UTC):**
- T2: edges_check_shape_v1.py --selftest: SELFTEST: ALL EXPECTATIONS HOLD; EDGES SHAPE_TENURE: 28 cases, 6 settings: PASS; edges_check_v14.py --selftest gives the same. The reading is oracle_SHAPE_TENURE_v2.py: edition 1's answer() word for word, with a faster real_day() for T3 (the day base kept as a count of each value).
- T1: 28 cases planted and run through prod_SHAPE_TENURE_v1 (root judge_scratch/plants_SH_TENURE_r5): PASS in 14.2 s.
- Breaks, each caught: B1 the band by the share at or below (rule 5): 15 failures; B2 the 1/3 edge taken as low (rule 5): 1 (E2); B3 the fire value counted as held (rule 6): 48; B4 the day run goes on into D-1 (rule 4): 1 (E16); B5 known_at of the fire value alone (rule 9): 1 (E9).
- T3, 17 Sep 2026: the 8 test inputs from A1's day rows of 17 and 16 Sep (the rows file checked equal to A1's day() run again at the resume): 2,505,600 rows (5 values and the count) against the reading's own loop on the same rows: 0 differ. Not mostly 0: the market's long input (plain) holds its band 1 minute or more at 746 of 1,440 minute ends (693 at 0, 1 FEW_POINTS at 00:00, the longest 13); the coins' 60 s long input at 65,844 of 69,120 (3,228 at 0, 48 FEW_POINTS at 00:00, the longest 1,120, the middle 45). at(e) at 5 moments for one coin of each input, the fire value from A1's at(): 240 of 240 equal the reading.
- T4: 2,505,600 rows stamped, 0 bad; the stamper refuses a value beside a reason and a known_at after as_of.
- T5: day() twice gives the same hash for each of the 8 inputs.
- Time: day() for the 8 inputs 5.9 s, 2,505,600 rows; a coin input with 48 coins 0.9 to 1.0 s.
- T6: not run in edition 1.

**T5 hashes (edition 2).** day(20260917) of each test input on A1's day rows of 17 and 16 Sep, hashed by prove_SHAPE_TENURE_v1.digest (sha256 of repr(sorted(out.items())), 16 hex): recorded twice the same by the test runs of 4 to 5 Oct 2026 ($HOME/judge_scratch/plants_SH_T3_TENURE_c3; copied into ${DATA_DRIVE}/judge_scratch/work_SH1/RECORDED_T5_SHAPES_20260917.tsv a26ec0912e7b3588) and computed again in the build job 6303 of 5 Oct 2026: EQUAL, 8 of 8.

| Input | A1 setting | T5 hash |
|---|---|---|
| ef_liq_long_5s | S01 | e718ab8a508f1c6b |
| ef_liq_short_5s | S02 | c4e9c945ced24777 |
| ef_liq_long_30s | S03 | ef476b5125bac2bc |
| ef_liq_short_30s | S04 | 1b28ca36377db710 |
| ef_liq_long_60s | S05 | 6ce0327e90970390 |
| ef_liq_short_60s | S06 | dc58603d0048280c |
| ef_dl_liq_min_usd | S12 | 625d5ee2f1a2da45 |
| ef_dl_liq_min_short_usd | S13 | 64cdde5729ba9c2d |

Joined (sha16 of 'input=hash;' in this order; the l0b manifest's t5_hash on 17 Sep): 9b08654677858fd0.

**Built days (edition 2; the owner's ruling 4 of 5 Oct 2026: at the fires only; ruling 1: the engine's CUSUM EXHAUSTION triggers).** ${DATA_DRIVE}/volat_l0b/<D>/SHAPE_TENURE.tsv.gz, written through l0b_write_v1.py (6f2f1dbd37ef68f7) by the driver ${DATA_DRIVE}/judge_scratch/work_SH1/drive_l0b_SHAPE_TENURE.py on sh1_common_v1.py (896c8f760e10e792): one row per fire, test input and name of at() (name A1.<input setting>.<setting>[.<variant>], coin the fire's, as_of_us the fire's t). Before each write: the inputs (A1's day of D and D-1, and its read at each fire, computed in the job as the tests did) equal to the built A1 file of D; T5 per input (17 Sep); T3 at the fires against the test's own recompute of a read at e; the day computed a second time from the start: the same text; every row stamped. After: the files read back alone (check_file_SH1_v1.py 36e5398a7f580b13): form 0 faults.

| Day | Job | Verdict | Fires | Rows | file_sha16 | text_sha16 | T3 at the fires |
|---|---|---|---|---|---|---|---|
| 20260917 | 6303 | EQUAL | 213 | 9,144 | 27589fbd8eac8e68 | 0e01a9edce3c06b6 | 9,144 setting rows, 0 differ |
| 20260720 | 6304 | NO_T5 (second run the same text) | 115 | 5,520 | 9bbfe731cc03cfa1 | 101dd80151741063 | 5,520 setting rows, 0 differ |

### FID, 5 Oct 2026: the tests of edition 3

| test | how | result |
|---|---|---|
| T2 | edges_check_v14 --producer SHAPE_TENURE --tag SHAPE_TENURE --card ../registers/CARD_SHAPE_TENURE_V3.md --selftest, job 6666 | in hb/FID.txt and the package return |
| T1 | work_FID/pair_fid_v4.py (4c3166c2f8672e38), job 6636: case E17 through prod_SHAPE_TENURE_v2 (P1 one fid per row, the planted fire's; P2 the two fires' rows equal but the fid; P3 the flags = join(the producer's flags, fid); P4 keys unique); the cases before E17: edition 1's T1 stands, day() and at() are its own function objects (identity printed True) | E17 PASS |
| breaks | job 6636: FB1 30 failures; FB2 24 failures; FB3 0 failures | FB1 CAUGHT, FB2 CAUGHT, FB3 NOT CAUGHT (FB3, the fid in place of the flags, is seen only where the case's rows carry a flag) |
| T3 20260917 | job 6631 (the l0b driver of the edition before, this edition's rows, into a scratch root; work_FID/t3_fid_v4.py against the built file and the fire list read apart): F1 9144 rows equal but the flag, the flags = join(old, fid); F2 every fid an engine CUSUM EXHAUSTION trigger of its coin, at or before its row; F3 keys unique; F4 1 pairs at one coin and microsecond | PASS |
| T3 20260720 | job 6632 (the l0b driver of the edition before, this edition's rows, into a scratch root; work_FID/t3_fid_v4.py against the built file and the fire list read apart): F1 5520 rows equal but the flag, the flags = join(old, fid); F2 every fid an engine CUSUM EXHAUSTION trigger of its coin, at or before its row; F3 keys unique; F4 3 pairs at one coin and microsecond | PASS |
| T4 20260917 | job 6659 (work_FID/t4_fid_v1.py on the written day): every row through prod_stamper_v2 with this edition's producer files | 9144 rows stamped, 0 refused, 0 without a fid: PASS |
| T4 20260720 | job 6659 (work_FID/t4_fid_v1.py on the written day): every row through prod_stamper_v2 with this edition's producer files | 5520 rows stamped, 0 refused, 0 without a fid: PASS |
| T5 20260917 | day() hash in job 6631, against the recorded T5 | 9b08654677858fd0 EQUAL (recorded 9b08654677858fd0); the written text 49bcfa0197d8f6a8 (the rebuild must give the same text) |
| T5 20260720 | day() hash in job 6632, against the recorded T5 | 82be9343f4ab6fe4 NO_T5 (recorded None); the written text df00c217fa4fbbe8 (the rebuild must give the same text) |
| scale (T6) | unchanged: part 1 of edition 2 | the values are edition 1's |
