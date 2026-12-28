# A7 oi_since_wave: the card (edition 4)

**Edition 6 (A1E for the JUDGE, 6 Oct 2026, board gE; FOR ALL 21:41:50Z: an import-only edition)** = CARD_A7_V5.md (c111fe393a5fd817) with this one line: E2 and A4 are loaded through the one loader, code/edition_loader_v1.py 175ef84d1e97c41a (E2 = EL.load('E2'), A4 = EL.load('A4'): their newest rows in registers/PRODUCER_EDITIONS.tsv), never by a fixed file name; producer code/prod_A7_v3.py 2aab402dd1a90d58 (= code/prod_A7_v2.py 5cbf1d301c7305e9 with only those imports); day driver work_A1E/build/drive_l0b_A7v3_day_r2.py d32dfb6944aadd3b with its digest from code/prove_A7_v3.py 44e338ad08608ef1 (prove_A7_v2 with A7, A4, E2 through the loader). Every rule, value, setting, name and case unchanged (registers/EDGES_A7_V3.tsv 8319ad095128e757).

**Edition 5 (A1E for the JUDGE, 6 Oct 2026, board PLAN_v54 item 2f)** = CARD_A7_V4.md (ba7d9fce8783b94f) with this one line: A1 is computed through A1's edition in force, code/prod_A1_v2.py c9f813ba60f4ac20 (CARD_A1_V4.md rule 16: every A1 value at a moment when the whole market's liquidation stream has been silent over T = 960 s is stale), so the A1 rows A7 computes inside itself carry A1's own file's stale stamp (registers/A1_EDITION_USE_V1.md 8cb0638a01931ed5); producer code/prod_A7_v2.py 5cbf1d301c7305e9 (its A4 through code/prod_A4_v2.py 9dc12f30db93a01e); every rule, setting, case and answer unchanged.

Edition 4 (the JUDGE lane, T agent, 5 Oct 2026 04:2xZ) = edition 3 (CARD_A7_V3.md) with the results of the edition 3 runs written in part 5 (the lines marked edition 3); no rule, case or answer changed.

Edition 3 (the JUDGE lane, T agent, 5 Oct 2026 04:2xZ) = edition 2 (CARD_A7_V2.md 2fdffe40d72d5e6f) with E75, the case of OPEN O7, in part 4 and its data in registers/EDGES_A7_V3.tsv; the results of part 5 are edition 2's plus the lines marked edition 3.

Edition 2 (the JUDGE lane, T agent, 5 Oct 2026 03:3xZ) = edition 1 (CARD_A7_V1.md 51a97d9a13a47c2a) with the test results in part 5 and two choices the producer had to make that edition 1 did not write (OPEN O6 and O7, part 3); no rule, case or answer changed.

Producer A7: 14 metrics in 10 settings (4 coin.m5_* metrics are the coin settings read at a fire, with their twins). Built on E2 (S02, the open interest at each minute end) and A4 (S04 and S05, the age of the market's long and short liquidation wave); the mark price through the Binance derivative ticker reader. Status: defined, built and tested in one pass (steps 1 to 3, the JUDGE lane, 5 Oct 2026). Written from registers/BRIEF_A7_V1.md (its section 6 ignored; its section 4, the record's M5 card, is what each metric was meant to be), registers/CARD_E2_V1.md, registers/CARD_A4_V4.md and the example of A1 (registers/CARD_A1_V3.md). No measured level is written here: the scale and the limits come from the test run (T6).

## 1. Purpose and meaning

**What it is.** From the first minute of the market's running liquidation wave to the minute end m, how much of one coin's open interest has left (negative) or come in (positive): as a share of the open interest at the close of the minute before the wave began, and in dollars at the mark price of m; the same on the clock of the short wave (the squeeze). For the market: the summed dollars, their share of the summed starting dollars, and the median of the coins' shares. The wave and its age are A4's (a minute of 100,000 dollars or more of the roster's liquidations of the side; a wave runs while one lies in the last 15 minutes).

**What it is used for.** Has the leverage already left since the flush began (very negative: the flush is far along, fuel spent) or are positions still being opened into it (near 0 or positive: the flush has not done its work), per coin and across the market. Nobody reads it yet (the brief finds no reader). Built on it: none.

**How to read it.**
- Empty NO_WAVE = no wave running (A4: no wave minute in the last 15). Never read empty as 0. 0 = the open interest is where it was before the wave.
- A share of -0.05 = 5 percent of the open interest at the wave's start has left. Dollars at the mark price of m.
- The age is the market's (one clock for every coin); the open interest is each coin's own (E2).
- At a fire, every setting shows the last full minute end (the record: a fire reads the minute before it).

**Who reads it.** Left out of this copy: which of our strategies and labels read these settings, and how. (The empty lines keep the line numbers that other documents name.)







**The five decisions.** Left out of this copy: which setting helps with the entry, the side, fade or ride, the exit and the why. Every card has to say it for all five. (The empty lines keep the line numbers.)









**The settings.**

| Setting | Side | Measure | Scope | Read at | Aggregate | Metrics |
|---|---|---|---|---|---|---|
| S01 | long | share | coin | minute end | (OI(m) - OI(start)) / OI(start) | m5_long_oi_chg_share, coin.m5_long_oi_chg_share |
| S02 | long | dollars | coin | minute end | (OI(m) - OI(start)) x mark(m) | m5_long_oi_chg_usd, coin.m5_long_oi_chg_usd |
| S03 | short | share | coin | minute end | the same on the short wave's clock | m5_short_oi_chg_share, coin.m5_short_oi_chg_share |
| S04 | short | dollars | coin | minute end | the same | m5_short_oi_chg_usd, coin.m5_short_oi_chg_usd |
| S05 | long | share | market | minute end | the coins' dollars summed over their starting dollars summed | m5_mkt_long_oi_chg_share |
| S06 | long | median share | market | minute end | the median of the coins' S01 | m5_mkt_long_oi_chg_share_median |
| S07 | long | dollars | market | minute end | the sum of the coins' S02 | m5_mkt_long_oi_chg_usd_sum |
| S08 | short | share | market | minute end | as S05 on the short clock | m5_mkt_short_oi_chg_share |
| S09 | short | median share | market | minute end | as S06 | m5_mkt_short_oi_chg_share_median |
| S10 | short | dollars | market | minute end | as S07 | m5_mkt_short_oi_chg_usd_sum |

**The scale and the limits:** filled by the test run (T6).

## 2. Inputs and outputs

**Inputs**, for a day D:

| Input | From | Days read |
|---|---|---|
| the wave's age at each minute end, long and short | A4's S04 and S05 rows (value, reason, flags, known_at, stale), passed as arguments, else prod_A4_v1.day() | D |
| the open interest at each minute end | E2's S02 rows, passed as arguments, else prod_E2_v1.day() | D-1 and D (a wave that began on D-1) |
| the mark price | mark_price of derivative_ticker_<SYM>_<day>.csv.gz through code/prod_reader_derivative_ticker_v2.py (E2's reading rules 1 to 6 for the field) | D and D-1 |
| roster | knowledge/roster/ROSTER_<monday>.csv | the week of D |

**Outputs**, per setting: for each coin (S01 to S04) or the market (S05 to S10), a value at each of the 1,440 minute ends of D and at any moment the caller names (the last full minute end). A share is rounded once, half away from zero, to 6 decimals (E2's 4 decimals of a percent); dollars once, half up, to the whole dollar. Or empty with its reason. With every value the 8 stamps (A1's table); here known_at is the latest of A4's known_at, E2's known_at at m and at the start, and the mark's row; max_staleness 61.0 s (E2's); stale true when the value is empty for a stale input (A4's stale or STALE_VALUE).
- Beside, switched off: the coins counted (<market setting>.coverage). No fire-second variant (OPEN O4).
- Empty reasons: NO_ROSTER, NO_FILE, TRADES_HOLE, THIN_FEED, BAD_INPUT, ALL_COINS_EMPTY, NO_WAVE, NO_HISTORY, NO_VALUE, STALE_VALUE, ZERO_BASE.
- Flags: DUPLICATE_ROW, BAD_INPUT.

A4's reasons (A1's and NO_WAVE, NO_HISTORY) and E2's (NO_FILE, BAD_INPUT, NO_VALUE, STALE_VALUE) pass through; ZERO_BASE is E2's code for a start of 0. No new reason.

## 3. Where the information comes from, and how it is processed

**Source.** A4's S04 (long) and S05 (short) at each minute end of D: the wave's age in minutes, 0 on its first minute, or empty with A4's reason (CARD_A4_V4 rules 1 to 15). E2's S02: the coin's Binance open interest at each minute end (CARD_E2_V1 rules 1 to 6). The mark price: Binance's p "Mark price" (Q-B1) on the derivative ticker, read by E2's rules 1 to 6 for the field mark_price (level 61.0 s).

**Processing.** Each line is a requirement; its ruling is in brackets. m is a minute end of D; a is the side's wave age at m.
1. The wave: a = A4's S04 (long settings) or S05 (short settings) at m. Empty: every value of the side at m is empty with A4's reason, stale as A4's (A4 rule 4, 9).
2. The start: the close of the minute before the wave's first minute, the minute end m - (a + 1) x 60 s (the M5 card: "the coin's OI at the close of the minute before the wave began"); it may lie in D-1.
3. OI(m) and OI(start) = E2's S02 at m and at the start. Empty: the coin's value is empty with the reason of m first, then that of the start (E2 rule 8's order).
4. OI(start) = 0: the share empty ZERO_BASE (E2's code); the dollars stand.
5. Share (S01, S03) = (OI(m) - OI(start)) / OI(start), exact, rounded once, half away from zero, to 6 decimals.
6. Dollars (S02, S04) = (OI(m) - OI(start)) x mark(m), exact, rounded once, half up, to the whole dollar (A1 rule 2). mark(m) by E2's rules 1 to 6 on mark_price; empty: the dollars empty with its reason (after those of rules 1 and 3).
7. Market (S05 to S10) over the coins of D's roster whose value of the setting's kind has a value (the share and the dollars for S05 and S08):
   - S07, S10: the sum of the coins' exact dollars, rounded once;
   - S05, S08: the sum of the coins' exact dollars over the sum of their exact starting dollars OI(start) x mark(m); a sum of 0: empty ZERO_BASE;
   - S06, S09: the median of the coins' exact shares (the middle one, for an even count the mean of the two middle ones), rounded once;
   with the coverage beside (A1 O1). No coin counted: their common reason, else ALL_COINS_EMPTY (A1 rule 8); stale when every reason is stale.
8. known_at: the latest of A4's known_at at m, E2's known_at at m and at the start, and (dollars) the mark's row; for the market, the latest over the coins counted. An empty value: m.
9. Flags: DUPLICATE_ROW:<coin> when E2's S02 at m or at the start, or the mark's row, is a repeated line (E2 rule 11); on the market, the flags of the coins counted and BAD_INPUT:<coin> for a coin left out by BAD_INPUT while others count. An empty value carries no flag (A1 rule 10). A4's flags (A1's coins of the market minutes) are not passed (OPEN O3).
10. At a fire: every setting gives the last full minute end (the M5 card: a fire reads the minute before it; A4 rule 13 gives S04 and S05 no fire-second form).
11. The roster: D's week, by Binance symbols; without a roster file every value is empty NO_ROSTER (A1 rules 8 and 14).
12. A changed file stops the run (REFUSED), nothing written (A1 rule 15).
13. Built on others: day(D, ..., a4=None, e2=None) and at(...) take A4's rows of D and E2's rows of D-1 and D as arguments when the day builder has them (the step 2 skill), else compute them.

**Open choices (OPEN: the recommended one first, applied).**
- O1 The price of the dollars. (a) APPLIED: the coin's Binance mark price at m (the price that values open interest; the same ticker files as E2). (b) the minute's last trade price (the record's M1 price).
- O2 The share's rounding. (a) APPLIED: 6 decimals (E2's percent at 4 decimals). (b) 4 decimals.
- O3 A4's flags. (a) APPLIED: not passed (they name the coins of A1's market minutes, not the coin whose open interest moved). (b) passed through on every value.
- O4 The read at a fire. (a) APPLIED: the last full minute end. (b) the open interest at e against the same start.
- O5 The short side. (a) APPLIED: the same rules on the short wave's clock (the M5 card's mirror). (b) none.
- O6 A coin of D's roster with no E2 row at m or at the start (a coin not on the roster of D-1's week, when D is a Monday and the wave began on D-1). (a) APPLIED: the coin's value empty NO_VALUE (no open interest known at the start through E2; the M5 card's NO-OI-AT-START). (b) read E2's rule 1 for that coin at the start directly.
- O7 The DUPLICATE_ROW flag of a share (rule 9 names E2's rows and the mark's row). (a) APPLIED: a share is flagged by the rows it is read from (E2's at m and at the start), the dollars and the market's share and sums also by the mark's row. (b) every value of the coin flagged by any of the three rows.

## 4. Edge cases

Each case is a small planted input and its exact answer (the plant grammar: code/plant_E_v4.py's docstring; the data: registers/EDGES_A7_V3.tsv). Roster BTC and ETH unless said otherwise; times are seconds before (-) or after the minute end m (12:00 of 21 Aug 2026 unless said); a coin-scope answer is BTC's. The background: E2's open interest 1,000 and the mark 100 on every Binance ticker row of D-1 and D; a trade every second (A1's coins seen); no liquidation, so no wave. "A long wave minute at -30 s" is one long liquidation of 100 x 1,000 = 100,000 dollars stamped and received at -30 s: A1's market long dollars of the minute ending m are 100,000, a wave minute (A4 rule 2), and the wave begins at m (age 0, start m - 60 s).

**Shared with every producer built on another (the N cases) and A1's stream cases (by A1's ids):**

| Case | Edge | Planted | Expected |
|---|---|---|---|
| E1 | a changed file | BTC's Binance ticker file of D changed | every setting refused, nothing written |
| E28 | quiet | no planted row | every setting empty NO_WAVE, not stale |
| E30 | no roster | no roster file | every setting empty NO_ROSTER |
| E50 | a full day | a whole day | 1,440 rows per coin (S01) and for the market (S05) |
| N1 | the input empty | a long wave minute at -30 s; BTC's and ETH's trades stop at -61 s | S01 and S05 empty TRADES_HOLE, stale (A1's reason through A4) |
| N1b | the input thin | the same wave; both coins thin | S01 empty THIN_FEED, stale |
| N1c | two reasons | the same wave; BTC's trades stop at -61 s, ETH thin | S01 empty ALL_COINS_EMPTY, stale |
| N1d | a bad row | roster BTC; a liquidation of unknown side at -4 s | S01 empty BAD_INPUT (A1's, through A4), not stale |
| N2 | the input 0 | BTC's open interest 0 from D-1; the wave; 10 at -20 s | S01 empty ZERO_BASE; S02 1,000 (the dollars stand); S07 1,000; S05 0 (ETH alone), coverage 1 |
| N4 | across 00:00 | m 00:05; long wave minutes at -450 s (the minute ending 23:58 of D-1) and -30 s; 1,100 from -500 s, 1,210 from -20 s | S01 0.1 (age 7, the start 23:57 of D-1 at 1,100); S02 11,000 |
| N5 | the read at a fire | the wave; 950 at +20 s; a fire at +30 s | S01 0 (the last full minute) |
| N6 | too little history | m 00:00; a long wave minute every 14 minutes from 00:00:30 of D-1 to -690 s | S01 empty NO_HISTORY (A4's), not stale |
| N8 | an input after e | the wave; 950 at +10 s | S01 0 at m |

N3 (a floor) is A4's (its cases E64, E65): A7 adds none. N7 (coins unseen) is A4's market input.

**A7's own cases:**

| Case | Edge | Planted | Expected |
|---|---|---|---|
| E60 | a wave beginning at m | the wave; BTC 950 from -20 s | S01 -0.05; S02 -5,000; S05 -0.025 (-5,000 of 200,000); S06 -0.025; S07 -5,000; S03 and S08 empty NO_WAVE |
| E61 | a wave 10 minutes old | long wave minutes at -630 s and -30 s; BTC 1,100 from -700 s, 990 from -20 s | S01 -0.1 (age 10, the start m - 11 min at 1,100); S02 -11,000; S05 -0.052381 (-11,000 of 210,000); S06 -0.05; S07 -11,000 |
| E62 | the mark | the wave; BTC 950 and mark 200 from -20 s | S01 -0.05; S02 -10,000; S05 -0.033333 (-10,000 of 300,000) |
| E63 | the mark stale | the wave; BTC 950 from -30 s; BTC's mark empty from -70 s (a restart) | S01 -0.05; S02 empty STALE_VALUE, stale; S07 0 (ETH), coverage 1; S06 -0.025, coverage 2 |
| E64 | the short wave | a short liquidation of 100,000 dollars at -30 s; BTC 1,050 from -20 s | S03 0.05; S04 5,000; S08 0.025; S09 0.025; S10 5,000; S01 empty NO_WAVE |
| E65 | a wave lapsed | a long wave minute at -930 s (the minute ending m - 15 min) only | S01 empty NO_WAVE |
| E66 | just inside | a long wave minute at -870 s (m - 14 min); BTC 1,100 from -950 s, 1,000 from -30 s | S01 -0.090909 (age 14, the start m - 15 min); S02 -10,000 |
| E67 | rounding, a half up | the wave; BTC 1,000.0005 from -20 s | S01 0.000001 (exactly 0.0000005); S02 0 (0.05 dollars) |
| E68 | rounding below 0 | the wave; BTC 999.9995 from -20 s | S01 -0.000001; S02 0 |
| E69 | the median of three | roster BTC, ETH, SOL; the wave; BTC 950, ETH 1,020 from -20 s | S06 0; S07 -3,000; S05 -0.01 |
| E70 | the open interest at m empty | the wave; a bad ticker row of BTC at -0.5 s | S01 empty BAD_INPUT; S07 0 (ETH), flagged BAD_INPUT:BTC, coverage 1 |
| E71 | the start empty | m 00:01; BTC's Binance ticker file of D-1 missing; the wave | S01 empty NO_FILE (the start, 00:00 of D, reads D-1) |
| E72 | stale at m | the wave; no BTC ticker row after -62 s | S01 empty STALE_VALUE, stale |
| E73 | no value yet | m 00:00; BTC's Binance ticker file of D-1 has only its header; the wave | S01 empty NO_VALUE, not stale |
| E74 | a repeated row | the wave; BTC's last ticker row by m written twice | S01 0 and S07 0, flagged DUPLICATE_ROW:BTC |
| E75 | a repeated row carrying the mark, not the open interest (OPEN O7) | the wave; BTC's open interest empty on every row from -30 s (a restart); BTC's last ticker row by m written twice | S01 0 and S06 0, no flag (the open interest from the row at -30.95 s); S02 0, S05 0 and S07 0, flagged DUPLICATE_ROW:BTC (the mark from the repeated row) |

## 5. Test cases (run in the test step)

| Test | What runs | Passes when |
|---|---|---|
| T1 Edge cases | each case planted as real files (code/plant_E_v4.py), run through code/prod_A7_v1.py: day() at m, at() at a fire (code/prove_A7_v1.py) | every setting the case is about gives its exact answer, flags, stated stamps and variants; a changed file stops the run (REFUSED) |
| T2 Two readings | each case through the independent reading (code/oracle_A7_v1.py on oracle_A4_v1 and oracle_E2_v1), before building: code/edges_check_v14.py --card | it equals the hand answer; the checker's self-test holds |
| T3 Real day | 17 Sep 2026: every setting of 3 coins (BTC, PEPE, HYPE) and the market, at every minute end | every value equals the independent reading on the same A4 and E2 rows with the mark read apart from the reader; every difference explained to the row |
| T4 Stamps and empties | every value of the real day | the 8 stamps filled through stamp_rows; empty never 0; known_at never after as_of |
| T5 Same bytes | day() of 17 Sep run twice | the same hash |
| T6 Levels | from T3 | the per-coin and market scale written into part 1 (not in this pass) |

Breaks (step 3): one rule of the producer changed in memory, the cases it touches run; every break must fail.

**Results (5 Oct 2026, the JUDGE lane, T agent):**
- T2: edges_check_v14.py --card ../registers/CARD_A7_V1.md --selftest: SELFTEST: ALL EXPECTATIONS HOLD; EDGES A7: 28 cases, 10 settings: PASS (re-run 03:06Z).
- T1: prove_A7_v1.py --root ${DATA_DRIVE}/judge_scratch/plants_A7_r1 --workers 8 (job 5057): T1 A7: 28 cases planted (16.2 s) and run through prod_A7_v1 from EDGES_A7_V2.tsv: PASS (42.7 s).
- Breaks (job 5057, each on the cases it touches, the break applied in every pool worker): start_at_w0 (rule 2) caught, 5 differences (E60); share_over_m (rule 5) caught, 6 (E60, E61, E64); half_even (rule 5) caught, 2 (E67, E68); mark_any_age (rule 6) caught, 4 (E63); median_lower (rule 7) caught, 3 (E60, E61, E63); zero_base_both (rule 4) caught, 2 (N2).
- T3 (job 5059, 17 Sep 2026): 25,920 values of BTC, PEPE, HYPE (S01 to S04) and the market (S05 to S10, every roster coin recomputed) against oracle_A7_v2.real_day (the same A4 and E2 rows, the mark read from the raw files apart from the reader): 0 differ: EQUAL. The day: the long wave runs at 277 minute ends (1,163 NO_WAVE), the short wave at 526 (914 NO_WAVE); every coin valued at every wave minute.
- T4: 293,760 rows stamped through stamp_rows, 0 faults: PASS.
- T5: day() on the inputs and day() computing them: a4fc13d9a643f627 twice: PASS.
- Time: day() 11.0 s computing its inputs (A4, E2 of D-1 and D), 1.0 s on the inputs, 8 workers, 293,760 rows; inputs alone: A4 24.4 s (A1's packs built), E2 of 16 and 17 Sep 4.5 s.
- T6: not in this pass.
- Edition 3 (E75 added, EDGES_A7_V3.tsv): T2 edges_check_v14.py --card ../registers/CARD_A7_V3.md --selftest: SELFTEST: ALL EXPECTATIONS HOLD; EDGES A7: 29 cases, 10 settings: PASS. T1 (job 5071, root ${DATA_DRIVE}/judge_scratch/plants_A7_r2, prod_A7_v1 unchanged): T1 A7: 29 cases planted (16.2 s) and run through prod_A7_v1 from EDGES_A7_V3.tsv: PASS (43.3 s). T3, T4, T5 and the time: unchanged (the producer is the same file, d8d64e51341ddfbd).

### A1E, 6 Oct 2026: the tests of edition 5 (code/prod_A7_v2.py 5cbf1d301c7305e9, A4 through code/prod_A4_v2.py 9dc12f30db93a01e; logs in ${DATA_DRIVE}/judge_scratch/work_A1E)

| test | how | result |
|---|---|---|
| T2 | edges_check_v14.py --producer A7 --tag A7 --card (this card) --selftest, job 8297 | SELFTEST: ALL EXPECTATIONS HOLD; EDGES A7: 29 cases, 10 settings: PASS (0.9 s) |
| T1 | code/prove_A7_v2.py 28121f368c7c022c (prove_A7_v1 with the producer name changed), job 8297, 2 workers | T1 A7: 29 cases planted (19.5 s) and run through prod_A7_v2 from EDGES_A7_V3.tsv: PASS (106.4 s) |
| Breaks | prove_A7_v2.py --break, job 8333, all 29 cases | start_at_w0 FAIL, 24 in 9 cases; share_over_m FAIL, 12 in 8; half_even FAIL, 2 in 2; mark_any_age FAIL, 4 in 1; median_lower FAIL, 4 in 4; zero_base_both FAIL, 2 in 1: all caught |
| T3 | the driver copy work_A1E/drive_l0b_A7v2_day.py cecbdd534af6cc4c into work_A1E/test_A_8298 (job 8298, packs_l0b), each day against its final volat_l0b/<D>/A7.tsv.gz (edition 4) | 14 Jul, 20 Jul, 21 Jul: 305,280 rows each, 17 Sep 293,760; rows after the banner EQUAL (14 Jul 0b6dd5a3ba1fb15d) and t5 EQUAL (14 Jul 735ebb24fb7f1e11, 20 Jul fb3a4586bf47e00d, 21 Jul 8a9a272f482a35d1, 17 Sep a4fc13d9a643f627): 0 differences. At the 10 minute ends 12:47 to 12:56 of 14 Jul: 60 values stale 0 and 2,060 empties stale 0, as in the final (a value is never stale by this card) |
| T4 | awk over every row of the 5 test files (job 8356) | 1,514,880 rows: 0 faults (the 7 checks) |
| T5 | day('20260714') twice in one process on one links folder, and edition 4 on the same folder (job 8356) | prove_A7_v2.digest e65ad0b4d1b03f29 both times: SAME; edition 4 the same digest: EQUAL. Against 14 Jul's final t5 735ebb24fb7f1e11 the digest differs only by its manifest: the raw liquidation files of 11 Jul for GRAM, LDO, VIRTUAL (USDT) were added to the store at 11:00:39Z today, so a run after that builds 3 more reader_v6 packs; the rows stay equal |

### A1E, 6 Oct 2026: the tests of edition 6 (code/prod_A7_v3.py 2aab402dd1a90d58: an import-only edition, THE FAST PATH of FOR ALL 21:41:50Z; logs in ${DATA_DRIVE}/judge_scratch/work_A1E)

| test | how | result |
|---|---|---|
| T1, T2 | carried: the same rules, cases and reading as edition 5 (only the import lines differ: diff of code/prod_A7_v2.py and code/prod_A7_v3.py) | edition 5's results above |
| day() byte-equal | job 8650 (exit 0, 137 s, 8 workers): day() of 20 and 21 Jul on the 37 coins (VOLAT_FOR work_BLD/root_phase1, packs from packs_l0b_fill), the edition in force (code/prod_A7_v2.py: A4 v2, A1 v2 by name) against this edition (E2 = prod_E2_v1, A4 = code/prod_A4_v3.py 27ec6ef261b3724b with A1 = prod_A1_v3, through A1E's test list work_A1E/gE/PE_TEST_A1E_V2.tsv ebed14796ea8d1c0: the real list is not seeded yet); the new run loads only prod_A1_v3, prod_A4_v3, prod_A7_v3, prod_E2_v1, prove_A7_v3 | 20 Jul: HASH 16ff7b7706491a2a, rows after the banner b249dd1067626e37; 21 Jul: HASH 505a98e7ff79f084, rows 5e51ada0fae53bb5: equal in force and new: PASS (job 8648, the same with the first driver, which loaded prove_A7_v2: also equal, not the record) |
| T5 | job 8650: this edition's day() run twice per day | the same HASH and rows both times, each day: PASS |

INSTALL PASS A7 prod_A7_v3.py 2aab402dd1a90d58 IMPORT FAST PATH PASS jobs 8650
