# A4 liq_wave: the card (edition 4)

**Edition 6 (A1E for the JUDGE, 6 Oct 2026, board gE; FOR ALL 21:41:50Z, FOR A1E 21:42:06Z and 21:52:59Z: an import-only edition)** = CARD_A4_V5.md (6ca214f56f7a5800) with this one line: A1 is loaded through the one loader, code/edition_loader_v1.py 175ef84d1e97c41a (A1 = EL.load('A1'): the newest row of A1 in registers/PRODUCER_EDITIONS.tsv), never by a fixed file name; producer code/prod_A4_v3.py 27ec6ef261b3724b (= code/prod_A4_v2.py 9dc12f30db93a01e with only that import); day driver work_A1E/build/drive_l0b_A4v3_day.py 136a513005b762d6. Every rule, value, setting, name and case unchanged (registers/EDGES_A4_V3.tsv 3709cbed2c12de57).

**Edition 5 (A1E for the JUDGE, 6 Oct 2026, board PLAN_v54 item 2f)** = CARD_A4_V4.md (1b05e4d3a8e346d0) with this one line and one answer: A1 is computed through A1's edition in force, code/prod_A1_v2.py c9f813ba60f4ac20 (CARD_A1_V4.md rule 16: every A1 value at a moment when the whole market's liquidation stream has been silent over T = 960 s is stale), so the A1 rows A4 computes inside itself carry A1's own file's stale stamp (registers/A1_EDITION_USE_V1.md 8cb0638a01931ed5); case N1's answer follows A1 rule 16: stale (its plant has no liquidation row, so A1's empty market minute is stale and rule 11 passes it; registers/EDGES_A4_V3.tsv 3709cbed2c12de57, the reading code/oracle_A4_v2.py 77a56a4d912d9630); producer code/prod_A4_v2.py 9dc12f30db93a01e; every rule, setting and other case unchanged.

Producer A4: 15 metrics in 6 settings. Built on A1 liq_dollars: it reads A1's market minute of each side and no file of its own. Status: defined, built and tested (4 Oct 2026): every test passes (part 5). Edition 4 = edition 3 with the test results (part 5) and the measured scale (part 1, T6). Edition 3 = edition 2 with the shared case ids renumbered N1 to N22 (the check sorts ids as numbers); edition 2 is the lean card of the three-step workflow (4 Oct 2026). The JUDGE ruled beforehand the choice the earlier card left open: a minute of the window whose A1 market minute is empty counts as no wave minute, with the window's coverage beside (rule 3). Every other open choice is applied as recommended and listed for the owner (part 3, O1 to O6).

## 1. Purpose and meaning

**What it is.** The market's liquidation wave, minute by minute. A wave minute is a clock minute in which the forced closes of one side over the whole market (A1's market minute: the sum over the week's roster) reach 100,000 dollars or more. From the wave minutes of the last 15 clock minutes A4 gives how many there were (S01), the fuel state they make (S02: NO_FUEL, FLUSH, CASCADE), the minutes since the last one (S03), the age of the running wave (S04 long, S05 short) and whether this minute is one (S06).

**What it is used for.** Is the market being force-sold (a long wave) or force-bought (a short wave, the mirror), how hard (1 to 3 wave minutes is a flush, 4 or more a cascade), since when, and is it over. Built on it: A7 oi_since_wave (the OI change since the wave began).

**How to read it.**
- S01 and S06 are counts: 0 = the minutes were seen and none was a wave minute. S02 is a word.
- S03, S04 and S05 are empty NO_WAVE when no wave runs: a value of meaning (no wave, by design), not missing data.
- Empty with one of A1's reasons (NO_FILE, TRADES_HOLE, ...) = the market minute ending at m was not seen. Never read empty as 0.
- A minute of the window that A1 could not see counts as no wave minute, so the count is then a floor. The coverage beside says how many minutes of the window were seen (15 of 15 = complete).
- The wave is the market's: the same for every coin. The coin metrics of S04 and S05 carry the market's age.
- At a fire every setting gives the last full minute (up to 60 s old); for S01, S02, S03 and S06 the same count over the 60 s windows ending at the fire is beside, switched off.
- The floor is in dollars of the whole market, and the market is mostly BTC and ETH (A1's card: 63.5% to 68.9% of the long dollars on its 3 days).

**Who reads it.** Left out of this copy: which of our strategies and labels read these settings, and how. (The empty lines keep the line numbers that other documents name.)

















**The five decisions.** Left out of this copy: which setting helps with the entry, the side, fade or ride, the exit and the why. Every card has to say it for all five. (The empty lines keep the line numbers.)









**The settings.** Every window ends at a minute end m and is made of A1's market minutes (60 s, minute end).

| Setting | Side | Window | Measure | Metrics |
|---|---|---|---|---|
| S01 | long | 15 min | count | wave_min_15m, wave_min_15m_w |
| S02 | long | 15 min | state | fuel, EF.ef_dl_fuel_state, EF.ef_dl_fuel_state_w |
| S03 | long | 15 min | minutes since | min_since_wave, min_since_wave_w |
| S04 | long | 15 min | age | m5_long_wave_age, coin.m5_long_wave_age, m5_mkt_long_wave_age |
| S05 | short | 15 min | age | m5_short_wave_age, coin.m5_short_wave_age, m5_mkt_short_wave_age |
| S06 | long | 1 min | count | wave_now, EF.ef_dl_wave |

- The shadow blank (the wide twin: a minute also counted when the 10th-percentile whale flow across coins is 1,000,000 dollars or more) is off in every setting. The owner dropped wave_min_15m_w and min_since_wave_w as exact duplicates (1 Oct 13:34Z): they go with their twins. EF.ef_dl_fuel_state_w (no E1 row) goes with its twin by its name (O3).
- EF.ef_dl_wave (no E1 row) is in S06 by its name (O4). wave_now (E1 unit: word) is written 1 or 0 (O5).
- S05 is the M5 lane's mirror for the squeeze: the same floor and memory on the short side; the owner's number is the long side's (the M5 card).

**The scale and the limits** (measured by the test run, T6; 19 Aug not run yet).

| | 17 Sep | 28 Jul |
|---|---|---|
| long wave minutes (S06 = 1) | 35 of 1,440 | 66 of 1,302 seen |
| minutes NO_FUEL / FLUSH / CASCADE (S02) | 1,163 / 258 / 19 | 912 / 288 / 102 |
| highest count (S01) | 9 | 7 |
| long waves begun / longest age in minutes (S04) | 16 / 30 | 14 / 54 |
| short waves begun / longest age in minutes (S05) | 20 / 58 | 17 / 38 |
| minutes with a short wave running (S05) | 526 | 352 |
| window seen 15 of 15 (S01 coverage) | 1,440 minutes | 1,286 (0 of 15 at 110, 1 to 14 at 44) |
| empty: the market minute at m not seen | 0 | 138 (TRADES_HOLE 78, ALL_COINS_EMPTY 47, THIN_FEED 13) |

- The long wave minutes are A1's market minutes at 100,000 dollars or more (A1's card: 35 and 66).
- Where the coverage is under 15 the count is a floor: 44 minutes on 28 Jul, right after the outage.

## 2. Inputs and outputs

**Inputs**, for a day D (A4 reads no file itself):

| Input | From | Read |
|---|---|---|
| A1 S12: the market long minute (60 s ending at a minute end), with its reason, flags, known_at, stale | prod_A1_v1.day() | D-1 and D: 2,880 minutes, each day read once |
| A1 S13: the market short minute, the same | prod_A1_v1.day() | the same two calls |
| A1 S12 at the fire second: the market long dollars of the 60 s ending at a moment | prod_A1_v1.at(), its S12.fire_second_off | at a fire e only: the 15 moments e, e - 60 s, ..., e - 840 s |
| the moment e | the caller (a fire second) | |

A1 reads the Tardis files (its card, part 2); its roster is the week's roster of each day, so a window crossing 00:00 of a Monday reads two rosters.

**Outputs**, per setting, for the market:
- a value at each of the 1,440 minute ends of D (00:00 to 23:59), and at any moment e the caller names: S01 and S06 a whole number, S02 a word (NO_FUEL, FLUSH, CASCADE), S03, S04 and S05 whole minutes; or empty with its reason;
- with every value, the 8 stamps and the flags:

| Stamp | Content |
|---|---|
| producer | A4, A1, A1's reader and the stamper, each with sha16 |
| source | every file A1 read for D-1 and D, each with sha16 |
| as_of | m, the minute end (e for the fire-second variant) |
| known_at | the latest known_at of the A1 minutes of the value's span (rule 11); m for an empty value |
| age_at_entry | at a fire: the fire second less as_of |
| max_staleness | 60 s (A1's) |
| stale | A1's stale of the minute ending at m when the value is empty for A1's reason; else false |
| empty_reason | none, or the reason |

- Beside, every minute: '<setting>.coverage', the minutes of the span that A1 saw (rule 10). At a fire, beside, switched off: '<setting>.fire_second_off' for S01, S02, S03 and S06 (rule 13).
- Empty reasons: NO_ROSTER, NO_FILE, TRADES_HOLE, THIN_FEED, BAD_INPUT, ALL_COINS_EMPTY (A1's, of the minute ending at m, passed through), NO_WAVE and NO_HISTORY (A4's own).
- Flags: USDC_MISSING, DUPLICATE_ROW, NO_RATE_BASE, BAD_INPUT (A1's flags of the minutes read, passed through).

## 3. Where the information comes from, and how it is processed

**Source.** A1's values only: prod_A1_v1.day() for the minute ends of D-1 and D, prod_A1_v1.at() at a fire. Never a Tardis file, the old record or old code.

**Processing.** Each line is a requirement; its ruling is in brackets. A minute is named by its end; "m - 3" is the minute ending 3 minutes before m.
1. The minutes read: the 2,880 minute ends of D-1 and D, the first being 00:00 of D-1. A minute's input is A1's market value of the side at its end: S12 for long, S13 for short, as A1 publishes it (whole dollars, rounded once, half up), or empty with A1's reason, with A1's flags, known_at and stale (A1 rules 1 to 15). Each day is A1's day, with its own roster.
2. A wave minute: a minute whose A1 value is 100,000 dollars or more; 99,999 is not one (E1 wave_min_15m, wave_now and min_since_wave; the M5 card's WAVE_USD). The floor is on A1's whole dollars: a raw 99,999.50 is A1's 100,000, a wave minute. The short side has the same floor (the M5 card's mirror).
3. An empty minute: a minute of the window whose A1 value is empty counts as no wave minute, and the window's coverage is written beside (rule 10) (the JUDGE, 4 Oct 2026, ruling the earlier card's open choice).
4. The minute ending at m itself empty: the value is empty with A1's reason, stale as A1's (O1: A).
5. The window: the 15 minutes m - 14 to m (S06: m alone). For the first 14 minutes of D it reaches into D-1.
6. S01: the number of wave minutes in the window, 0 to 15.
7. S02: NO_FUEL at a count of 0, FLUSH at 1 to 3, CASCADE at 4 or more (the E1 bands of wave_min_15m).
8. S03: m less the last wave minute of the window, in minutes, 0 to 14; empty NO_WAVE when the window has none (E1: no wave in the window, by design).
9. S04 (long) and S05 (short), the wave's age (the M5 card):
   - a wave runs at m when the window has a wave minute;
   - a wave minute w begins a wave when none of w - 14 to w - 1 is a wave minute;
   - the age = m less the latest beginning at or before m, in minutes (0 on the wave's first minute);
   - empty NO_WAVE when no wave runs;
   - empty NO_HISTORY when the beginning cannot be decided from the minutes read: the wave's minutes reach back, each within 14 minutes of the next, to a wave minute among the first 14 minutes of D-1 (00:00 to 00:13) with no wave minute before it (O2: A).
10. Coverage, beside every setting: the number of minutes of the span whose A1 value is not empty. The span: S01, S02, S03 the window of 15; S06 the minute m; S04 and S05 the minutes from 14 before the wave's first minute to m (the age plus 15), or the window when no wave runs. Empty NO_HISTORY when the age is.
11. known_at: the latest known_at of A1's minutes of the span; an empty value has known_at = m. stale: true only for a value empty for A1's reason when A1's minute ending at m is stale (rule 4).
12. Flags: A1's flags of the minutes of the span, each once, sorted (a flag names a coin of a counted minute, A1 rule 10). An empty value carries no flag.
13. At a fire e: every setting gives its value at the last full minute, the minute end at or before e (A1 rule 12; the M5 card: a fire reads the minute before it). Beside, switched off, for S01, S02, S03 and S06: rules 2 to 8 on the 60 s windows ending at e, e - 60 s, ..., e - 840 s (S06: e alone), each A1's market long dollars of the 60 s ending there (A1 at(), S12 at the fire second); "minutes" then count these windows. S04 and S05 have none (O6: A).
14. A changed file stops the run (A1 rule 15): every setting refused, nothing written.
15. The coin metrics of S04 and S05 read the market value, the same for every coin (the M5 card).

**Open choices** (the recommended one first; each applied as recommended, for the owner to rule):
- O1, the minute ending at m empty. A: the value empty with A1's reason. B: counted as no wave minute like the rest of the window, a value with its coverage. Why A: under B an outage reads as NO_FUEL (28 Jul: no coin seen for 138 minutes, A1's card).
- O2, too little history for the age. A: D-1 and D are read; a beginning that needs minutes before 00:00 of D-1 is empty NO_HISTORY. B: read further days back until a beginning is found (exact, but no bound on the days read).
- O3, EF.ef_dl_fuel_state_w (no E1 row; by its name the wide twin of EF.ef_dl_fuel_state). A: in S02 with its twin, as the owner did with the dropped wide twins. B: a setting of its own with the shadow on (it needs the whale flow, which is not an input of A4).
- O4, EF.ef_dl_wave (no E1 row). A: in S06 by its name (the wave of the minute). B: in S01.
- O5, wave_now (E1 unit: word). A: written 1 or 0 (S06 counts its one minute). B: two words.
- O6, the fire-second variant for S04 and S05. A: none (the M5 card reads the minute before the fire). B: the age on the 60 s windows ending at e, read back to the wave's beginning.

## 4. Edge cases

Each case is a small planted input (raw liquidation and trades rows, so A1 runs underneath) and its exact answer. Roster BTC and ETH unless said otherwise; m = 12:00 unless said; times are seconds from m; "a wave row" is 100,000 dollars of one side (price 100, amount 1,000), long unless said.

**Shared: the input cases of a producer built on A1** (the skill's N1 to N8: N1 to N6 are its N1, one per reason; N7 its N2; N8 to N12 its N3; N13 and N14 its N4; N15 and N16 its N5; N17 its N6; N18 to N20 its N7; N21 and N22 its N8).

| Case | Edge | Planted | Expected |
|---|---|---|---|
| N1 | input empty at m: NO_FILE | roster BTC; its USDT file of D missing | all six empty NO_FILE, stale (A1 rule 16: no liquidation row, the stream silent); coverage 0 |
| N2 | input empty at m: TRADES_HOLE | roster BTC; trades stop at -61; a wave row at -150 (m - 2) | all six empty TRADES_HOLE, stale (the wave of m - 2 does not make a value); coverage S01 14, S04 16 |
| N3 | input empty at m: THIN_FEED | roster BTC, thin | all six empty THIN_FEED, stale |
| N4 | input empty at m: BAD_INPUT | roster BTC; a row with no price at -4 | all six empty BAD_INPUT, not stale; coverage 14 |
| N5 | input empty at m: ALL_COINS_EMPTY | BTC trades stop at -61, ETH thin | all six empty ALL_COINS_EMPTY, stale; coverage 14 |
| N6 | input empty at m: NO_ROSTER | no roster file | all six empty NO_ROSTER; coverage 0 |
| N7 | input 0 | no rows | S01 0, S02 NO_FUEL, S03 S04 S05 empty NO_WAVE, S06 0; known_at m; coverage 15 (S06: 1) |
| N8 | just under the floor | 99,999 at -30 | S01 0, S02 NO_FUEL, S03 S04 empty NO_WAVE, S06 0 |
| N9 | exactly at the floor | 100,000 at -30 | S01 1, S02 FLUSH, S03 0, S04 0, S05 empty NO_WAVE, S06 1; S04 coverage 15 |
| N10 | A1's rounding at the floor | 99,999.50 at -30, 99,999.49 at -90 | m is a wave minute (A1's 100,000), m - 1 is not (99,999): S06 1, S01 1, S03 0 |
| N11 | the floor on the market sum | BTC 60,000 and ETH 40,000 at m | 100,000: S06 1, S01 1 |
| N12 | the short floor | short 99,999 at -30, short 100,000 at -90 | S05 1, S04 empty NO_WAVE, S01 0, S06 0 |
| N13 | a window crossing 00:00 | m = 00:05; a wave row at -630 (23:55 of D-1) | S01 1, S02 FLUSH, S03 10, S04 10, S06 0; coverage 15 |
| N14 | D-1's file missing across 00:00 | m = 00:05; roster BTC; its USDT file of D-1 missing | the 10 minutes 23:51 to 00:00 empty, so S01 0 with coverage 5; S03 empty NO_WAVE; S06 0 |
| N15 | the read at a fire | a wave row at -30, another at +20 received +21; a fire at +30 | the last full minute: S01 1, S02 FLUSH, S03 0, S06 1; fire-second beside: S01 2, S02 FLUSH, S03 0, S06 1 |
| N16 | a fire exactly at a minute end | a wave row at -30; a fire at +0 | S01 1, S03 0, S06 1, the fire-second variant equal |
| N17 | too little history | m = 00:00; a wave row every 14 minutes from 00:00:30 of D-1 to -690 | the wave reaches 00:01 of D-1: S04 empty NO_HISTORY, its coverage empty NO_HISTORY; S01 1, S02 FLUSH, S03 11, S06 0 |
| N18 | a coin unseen | ETH trades stop at -61; wave rows of BTC and ETH at -30 | the market is BTC's 100,000: S06 1, S01 1, S03 0; coverage 15 |
| N19 | the unseen coin's dollars | ETH trades stop at -61; a wave row of ETH at -30 | the market is 0: S06 0, S01 0, S03 empty NO_WAVE |
| N20 | a coin out on a bad row | BTC's amount negative at -4; a wave row of ETH at -30 | S01 1, S02 FLUSH, S03 0, S04 0, S06 1, each flagged BAD_INPUT:BTC |
| N21 | a row received after m | a wave row at -30 received at +5 | S06 0, S01 0, S03 empty NO_WAVE |
| N22 | a row received after its minute | a wave row at -90 received at -30 | counted in no minute (A1 rule 11): S01 0, S03 empty NO_WAVE, S06 0 |

**A4's own cases.**

| Case | Edge | Planted | Expected |
|---|---|---|---|
| E1 | a changed file | a file whose sha16 differs | every setting refused, nothing written |
| E2 | the window's far edge | a wave row at -840 (the end of m - 14) | in the window: S01 1, S02 FLUSH, S03 14, S04 14, S06 0 |
| E3 | just outside | a wave row at -900 (the end of m - 15) | out: S01 0, S02 NO_FUEL, S03 S04 empty NO_WAVE |
| E4 | just inside | a wave row at -899.999999 (m - 14) | S01 1, S03 14 |
| E5 | a count of 3 | wave rows in m, m - 1, m - 2 | S01 3, S02 FLUSH, S03 0, S04 2 |
| E6 | a count of 4 | wave rows in m to m - 3 | S01 4, S02 CASCADE, S04 3 |
| E7 | every minute a wave | wave rows in m to m - 14 | S01 15, S02 CASCADE, S03 0, S04 14, S06 1 |
| E8 | 14 minutes apart: one wave | wave rows in m - 20 and m - 6 | S04 20 (coverage 35), S01 1, S03 6 |
| E9 | 15 minutes apart: two waves | wave rows in m - 21 and m - 6 | S04 6 (coverage 21), S01 1, S03 6 |
| E10 | the wave lapses | wave rows in m - 17 and m - 15 | S04 S03 empty NO_WAVE (coverage 15), S01 0, S02 NO_FUEL |
| E11 | still running 14 minutes on | wave rows in m - 17 and m - 14 | S04 17, S03 14, S01 1 |
| E12 | the age across 00:00 | m = 00:05; wave rows in 23:40 and 23:54 of D-1 and 00:03 | S04 25 (coverage 40), S01 2, S03 2 |
| E13 | the short side | a short wave row at -30 | S05 0, S04 S03 empty NO_WAVE, S01 0, S02 NO_FUEL, S06 0 |
| E14 | an empty minute in the window (the JUDGE's ruling) | roster BTC; a wave row and a row with no price in m - 5 | m - 5 is empty and counts as no wave minute: S01 0 (coverage 14), S02 NO_FUEL, S03 S04 empty NO_WAVE (coverage 14), S06 0 |
| E15 | an empty minute breaks the wave | roster BTC; wave rows in m - 26 and m - 6; a wave row and a row with no price in m - 15 | m - 6 begins a wave: S04 6 (coverage 20 of 21), S01 1, S03 6 |
| E16 | an empty minute in the age's span | roster BTC; wave rows in m - 20 and m - 6; a row with no price in m - 30 | S04 20 (coverage 34 of 35), S01 1 (coverage 15) |
| E17 | a flag passes through | two equal rows of 60,000 in m - 1 | 120,000, a wave minute: S01 1, S03 1, S04 1, each flagged DUPLICATE_ROW:BTC; S06 0, no flag (its span is m); known_at m |
| E18 | a flag outside the span | two equal rows of 60,000 in m - 15 | S01 0, no flag; S03 S04 empty NO_WAVE |
| E19 | USDC missing | BTC's USDC file of D expected and missing; a wave row at -30 | S01 1 and S06 1, flagged USDC_MISSING:BTC; S05 empty NO_WAVE, no flag |
| E20 | no rate base | no BTC trades file on D-1; a wave row at -30 | S01 1, S03 0, S06 1, flagged NO_RATE_BASE:BTC |
| E21 | known_at | a wave row at -30 received -29.5; ETH 1,000 at -90 received -75 | S01 1, S04 0 and S06 1 with known_at -29.5; S05 empty NO_WAVE, known_at m |
| E22 | a full day | a whole day | 1,440 rows per setting |
| E23 | minutes since the last of two | wave rows in m - 5 and m - 1 | S03 1, S01 2, S04 5, S06 0 |
| E24 | the fire-second window empty | roster BTC; trades stop at -31; a wave row at -40; a fire at +30 | the last full minute: S01 1, S06 1; fire-second beside: empty TRADES_HOLE |

## 5. Test cases (run in the test step)

| Test | What runs | Passes when |
|---|---|---|
| T1 Edge cases | each case planted as Tardis files (plant_A1_v1.py; plant_A4_v1.py adds the spread rows of N17), run through prod_A4_v1.py: day() at m, at() at a fire | every setting the case is about gives its exact answer, flags, stated stamps and stated variants |
| T2 Two readings | each case through the independent reading oracle_A4_v1.py (A1's values from oracle_A1_v1.a1()), written from this card | it equals the hand answer (edges_check_v10.py --card, with its self-test) |
| T3 Real days | 17 Sep (then 28 Jul and 19 Aug): every setting at every minute end | every value and reason equals a recompute written apart (levels_A4_v1.py, the step 1 levels code); every difference explained to the minute |
| T4 Stamps and empties | every value of T3 | the 8 stamps filled through the stamper; empty never 0; known_at never after as_of; the stamper refuses a value beside a reason |
| T5 Same bytes | a day built twice | the same hash |
| T6 Levels | from T3 | the scale and the limits written into part 1 |

**Results (4 Oct 2026, the A4 lane).**
- T2: edges_check_v10.py --card CARD_A4_V3.md --selftest: SELFTEST ALL EXPECTATIONS HOLD; EDGES A4: 46 cases, 6 settings: PASS.
- T1: prove_A4_v1.py --workers 3: 46 cases planted (4.8 s) and run through prod_A4_v1 from EDGES_A4_V2.tsv: PASS (30.7 s).
- Breaks, each in memory: B1 the floor taken as more than 100,000: FAIL, 101 lines in 28 cases; B2c the 15-minute window one minute shorter: FAIL, 21 lines in 13 cases; B3 an empty minute counted as a wave minute (the JUDGE's ruling broken): FAIL, 11 lines in 4 cases (N14, E14, E15, E16); B4 the memory 15 minutes, every line: FAIL, 8 lines in 7 cases; B2, the window one minute longer, stops the run on an index error at the 15 fire-second windows.
- T3: 17 Sep: every setting equal to levels_A4_v1.compute() at 1,440 of 1,440 minutes, value and reason. 28 Jul: equal at 1,302 of 1,440; the other 138 are the outage minutes 06:30 to 08:49, empty on both sides, A1's reason (TRADES_HOLE 78, ALL_COINS_EMPTY 47, THIN_FEED 13) against the levels series' name NO_COIN_VISIBLE.
- T4: 17,280 rows a day stamped through stamp_rows, 0 faults (empty never 0, no value beside a reason, known_at never after as_of); the stamper refuses a value beside a reason and a known_at after as_of.
- T5: day() twice gives the same hash: a5cc124d00160340 (17 Sep), a17b48664fc6e52b (28 Jul).
- Time: day('20260917', workers=3) 16.3 s and 17.7 s for 17,280 rows (6 settings and their coverage, 1,440 each); at() at two fires with A1's days passed once: 4.8 s.

### A1E, 6 Oct 2026: the tests of edition 5 (code/prod_A4_v2.py 9dc12f30db93a01e; logs in ${DATA_DRIVE}/judge_scratch/work_A1E)

| test | how | result |
|---|---|---|
| T2 | edges_check_v14.py --producer A4 --tag A4 --card (this card) --selftest, with registers/EDGES_A4_V3.tsv 3709cbed2c12de57 and the reading code/oracle_A4_v2.py 77a56a4d912d9630 (A1's reading through rule 16: oracle_A1_v2.silent on an empty A1 minute), in the workspace 10:51Z | SELFTEST: ALL EXPECTATIONS HOLD; EDGES A4: 46 cases, 6 settings: PASS |
| T1 | code/prove_A4_v2.py 5c2661d2c00e047d (prove_A4_v1 with the producer name changed), 2 workers | job 8297 on EDGES_A4_V2: 45 of 46 PASS, N1 FAIL (S01 stale: the card said false, the producer gives true: A1 rule 16, the plant has no liquidation row); so EDGES_A4_V3 (N1 S01 stale=true, nothing else); on EDGES_A4_V3 in the workspace, plants work_A1E/plants_A4_w1 (22 cases, 28.6 s) and plants_A4_w2 (24 cases, 31.0 s): 46 of 46 PASS |
| Breaks | prove_A4_v2.py --break in the workspace (fork: the prover applies a break in the parent only, so on the Mac's spawn pool it would not reach the workers), each on the cases it touches | B1 (is_wave: more than the floor) on E1 to E8: FAIL 22; B2 (window_lo i - W) on E1 to E4: FAIL 4; B3 (an empty minute counted as a wave minute) on N14, E14, E15, E16: FAIL 11 (edition 4: 11 in 4 cases); B4 (MEM 15) on E14 to E20: FAIL 2: all caught |
| T3 | the driver copy work_A1E/drive_l0b_A4v2_day.py ed8ec2a06e482909 into work_A1E/test_A_8298 (job 8298, packs_l0b), each day against its final volat_l0b/<D>/A4.tsv.gz (edition 4) | 14 Jul, 20 Jul, 21 Jul, 17 Sep: 17,280 rows each; rows after the banner EQUAL (14 Jul 13d1132264845788) and t5 EQUAL (14 Jul 22339f879e839953, 20 Jul 7238509c9d45a443, 21 Jul 07ffb683a20d8a34, 17 Sep a5cc124d00160340): 0 differences. At the 10 minute ends 12:47 to 12:56 of 14 Jul: 90 values stale 0 and 30 empties stale 0, as in the final: rule 11 stamps stale only a value empty for A1's reason |
| T4 | awk over every row of the 5 test files (job 8356) | 86,400 rows: 0 faults (the 7 checks of A2's T4 line) |
| T5 | day('20260714') in job 8298 and again in job 8333 | 22339f879e839953 both times: SAME |

### A1E, 6 Oct 2026: the tests of edition 6 (code/prod_A4_v3.py 27ec6ef261b3724b: an import-only edition, THE FAST PATH of FOR ALL 21:41:50Z; logs in ${DATA_DRIVE}/judge_scratch/work_A1E)

| test | how | result |
|---|---|---|
| T1, T2 | carried: the same rules, cases and reading as edition 5 (only the import line differs: diff of code/prod_A4_v2.py and code/prod_A4_v3.py) | edition 5: job 8432: prove_A4_v2 on EDGES_A4_V3, 46 of 46 PASS; T2 SELFTEST: ALL EXPECTATIONS HOLD (above) |
| day() byte-equal | job 8625 (exit 0, 316 s, peak 3,499 MB, 4 cores): day() of 20 and 21 Jul on the 37 coins (VOLAT_FOR work_BLD/root_phase1, packs from packs_l0b_fill), the edition in force (code/prod_A4_v2.py, A1 = prod_A1_v2 by name) against this edition (A1 = EL.load('A1') = code/prod_A1_v3.py 98349a4fa1c99f12, through DB2's test list work_DB2/v36/t1/PRODUCER_EDITIONS.tsv 36a4200b302a5277: the real list is not seeded yet) | 20 Jul: HASH b7acdab564a87918, rows after the banner 01d5f51f532f9deb (17,280 rows), 21 Jul: HASH 18e50dea04ed7af4, rows 83e17bd34a520236: equal in force and new: PASS |
| T5 | job 8625: this edition's day() run twice per day | the same HASH and rows both times, each day: PASS |

INSTALL PASS A4 prod_A4_v3.py 27ec6ef261b3724b IMPORT FAST PATH PASS jobs 8625
