# C5 market_breadth: the card (edition 6)

**Edition 7 (ARC for the JUDGE, 6 Oct 2026, board im; FOR ALL 21:41:50Z and FOR ARC 21:41:50Z: an import-only edition)** = CARD_C5_V6.md (9cbacdebfd747ca6) with this one line: C1 is loaded through the one loader (the edition in force, prod_C1_v4 at the proof), never prod_C1_v2 by name, code/edition_loader_v1.py 175ef84d1e97c41a (EL.load(P): the newest row of P in registers/PRODUCER_EDITIONS.tsv), never by a fixed file name; producer code/prod_C5_v3.py c497998be4c2218d; its day driver work_ARC/im_ed/drivers/drive_l0b_C5_v3_day.py. Every rule, value, setting, case and name unchanged.

Producer C5: 15 metrics (edition 4: EF.ef_tide_multi, EF.ef_tide_multi_fix and EF.ef_basket_sync dropped); 11 in 10 settings built on C1 price_return (CARD_C1_V5.md, prod_C1_v2.py; editions 1 to 3 on CARD_C1_V2.md, prod_C1_v1.py, the same rules), and 4 (the cluster metrics) that read the engine's fire list, not C1, and are not built here (O1, for the JUDGE). Status: built and tested for its settings (steps 2 and 3, 5 Oct 2026; the results at the end of part 5). Edition 4 (5 Oct 2026, the P1A lane for the JUDGE) = edition 3 with the owner's ruling 5 of 5 Oct 2026 (OWNER_RULINGS_20261005_RULED_V1.md 8efd890e7bcba100; DEFINITIONS_OWED_20261005.md bf5c67a0c8af4b52, rows 65 to 68): EF.ef_tide_fix (S10) is kept with a CHANGED definition, E:30's tide rule on the roster's 15-minute moves with BTC out (E:33, E:36, the coins and window of S04), at the fire second: the up share when 60 percent or more rose, minus the down share when 60 percent or more fell, else 0 (rule 11); EF.ef_tide_multi (S11), EF.ef_tide_multi_fix (S12) and EF.ef_basket_sync (S13) are dropped and leave C5, with their rules 12 and 13 and the reason NO_DIRECTION; cases E12 and E13 (S13 only) left with them; N1e, N2, N5, E2 and E14 answer the new S10 and E17 to E21 are its boundaries (EDGES_C5_V4.tsv); the producer edition prod_C5_v2.py on C1's edition 2 and the tests ran again (part 5); the 4 cluster metrics wait for the JUDGE (O1). Edition 3 = edition 2 with the results; no rule and no case changed. Edition 2 (5 Oct 2026) = edition 1 with case N1e (the checker found NO_FILE the answer of no case; and with no coin at all, nothing left out, the value is not stale). Written 5 Oct 2026 by the Q2 lane for the JUDGE. PAPER F258. Edition 5 (5 Oct 2026, the P1A lane for the JUDGE) = edition 4 with its results (part 5) and the reading line of part 1 without NO_DIRECTION (it left with S13 in edition 4); no rule, setting, case or answer changed. Edition 6 (5 Oct 2026, P1A) = edition 5 with one count of part 5 said right (the zero values of the S10 apart check are counted over its 2,880 values, the book and the quotes together); nothing else changed.

## 1. Purpose and meaning

**What it is.** How the whole roster moved over a window ending at e: the share of coins moving one way (breadth, up share, the parts up and down by 0.6 percent or more over an hour), the tide (the share of the winning side when it is 60 percent or more, signed), how scattered the coins' moves are (the standard deviation across coins), and whether the same coins keep leading (the rank correlation of their 15 min moves now against 30 min ago). Every number is built from C1's coin returns, as C1 gives them.

**What it is used for.** One coin or the whole market: is a coin's move alone or with company, is the market one-sided, scattered or turning.

**How to read it.**
- A share from 0 to 1: S04 0.8 = 8 of 10 coins but BTC rose over 15 min; S05 0.4 = 4 of 10 coins rose 0.6 percent or more over the hour.
- breadth (S01): 0.5 to 1, the larger of the shares up and down (0.5 = split; 1 = every coin one way); with flat coins it can be under 0.5.
- The tide (S09, S10): 0 = no side reached 60 percent; 0.7 = 70 percent of coins rose; -0.7 = 70 percent fell. S09 over the roster's last minute, S10 over the 15 minutes ending at the fire, BTC out.
- disp_15m (S02) is a fraction (0.01 = 1 point of return); disp_24h (S03) is in percentage points; both 0 when every coin moved the same.
- rotation (S07): from -1 (the leaders and laggards swapped) to 1 (the same coins lead).
- 0 is a value; empty = C1 gave no value for any coin, or the measure has no meaning (every coin ranked the same: NO_SPREAD). Never read empty as 0.
- At a fire, a minute-end setting shows the last full minute; a fire-second setting the window ending at the fire.

**Who reads it.** Left out of this copy: which of our strategies and labels read these settings, and how. (The empty lines keep the line numbers that other documents name.)














**The five decisions.** Left out of this copy: which setting helps with the entry, the side, fade or ride, the exit and the why. Every card has to say it for all five. (The empty lines keep the line numbers.)









**The settings.** Every input is a C1 coin return (rounded to 6 decimals by C1's rule 8) of the roster coins with a value. Up = above 0; down = below 0; a coin at 0 is counted but neither up nor down. Shares, tides and the rank correlation are rounded once to 6 decimals; disp_15m to 8 decimals (a fraction); disp_24h to 6 (points).

| Setting | Window | Read at | Coins | Value | Input (C1) | Metrics |
|---|---|---|---|---|---|---|
| S01 | 300 s | fire second | roster | the larger of the shares up and down | S11 | breadth_5m |
| S02 | 900 s | fire second | roster | the standard deviation of the returns, as a fraction | S12 | disp_15m |
| S03 | 24 h | minute end | roster | the standard deviation of the returns, in points | S14 | disp_24h |
| S04 | 900 s | fire second | roster but BTC | the share up | S12 | one_sided_15m (up_share_15m) |
| S05 | 3600 s | minute end | roster | the share up 0.6 percent or more | S13 | part_up_1h |
| S06 | 3600 s | minute end | roster | the share down 0.6 percent or more | S13 | part_dn_1h |
| S07 | 900 s, now and 30 min before | fire second | roster | the rank correlation of the coins' returns ending at e and at e - 30 min | S12 | rotation |
| S08 | 900 s, now and 30 min before | fire second | roster but BTC | S04 at e less S04 at e - 30 min | S12 | d_up_share_30m |
| S09 | 60 s | minute end | roster | the tide: the share up when 60 percent or more rose, minus the share down when 60 percent or more fell, else 0 | S10 | tide_60s; CUBE.tide (its twin, O6) |
| S10 | 900 s | fire second | roster but BTC | the tide (rule 11) | S12 at e | EF.ef_tide_fix (O7, ruled: E:30's tide on the 15-minute moves, BTC out) |

**Not built here (O1):** cluster_30m, cluster_60m (the Hardiman-Bouchaud branching ratio of the engine's fire times in 30 s bins over 30 or 60 min), cluster_excess_30m, cluster_excess_60m (that ratio less its rolling 24 h median). They read the engine's fire list (prod_reader_fire_list_v1.py), not C1's returns.

**The scale (measured from raw).** Filled by the test run (T6): no measured number is written in step 1.

**Limits (measured).** Filled by the test run (T6). From C1: on 28 Jul the book_ticker stream has 35 outages, 5,908 s in all; the coins C1 gives no value there are left out, and the minutes with none are empty.

## 2. Inputs and outputs

**Inputs**, for a day D: C1's rows (S10 to S14 of every roster coin, each with its .quotes_off) at every point C5 needs: the 1,440 minute ends of D and, for S07 and S08, the minute ends 30 min before them (the last 30 minute ends of D-1 included), computed once by C1 and handed in as an argument (c1); at a moment e, the same at the last full minute, at e, and 30 min before each. The roster comes through C1 (its rule 11).

**Outputs**, per setting, for the market: a value at each of the 1,440 minute ends of D and at any moment the caller names, or empty with its reason. A row is (MARKET; as_of; value or None; known_at; stale; empty_reason; flags). The 8 stamps:

| Stamp | Content |
|---|---|
| producer | C5, C1 and its readers and the stamper, each with sha16 |
| source | every file C1 read, each with sha16 |
| as_of | e |
| known_at | the latest known_at of the C1 values used; empty: e |
| age_at_entry | at a fire: the fire second less as_of |
| max_staleness | 30 s (C1's) |
| stale | true when the value is empty and every coin left out is empty BOOK_HOLE |
| empty_reason | none, or the reason |

- Beside, switched off: <setting>.quotes_off (the same rules on C1's quotes values); <setting>.strict_off (empty unless every coin it needs has a value) and <setting>.coverage (the coins counted); at a fire, <setting>.fire_second_off for a minute-end setting.
- Empty reasons: NO_ROSTER, NO_FILE, BOOK_HOLE, ALL_COINS_EMPTY, NO_SPREAD.
- Flags: none (C1 writes none, and no rule of C5 adds one).

C1's reasons pass through with C1's meaning. NO_SPREAD (new: every coin has the same rank at one of the two moments, so S07's correlation has no meaning) has no name in A1. (NO_DIRECTION, C2's name for S13's median of exactly 0, left with S13 in edition 4.)

## 3. Where the information comes from, and how it is processed

**Source.** C1 price_return (CARD_C1_V2.md): the return of the mid of the top of book over a window ending at a point, per roster coin, rounded to 6 decimals, or empty with NO_ROSTER, NO_FILE or BOOK_HOLE. C5 reads C1's rows as C1 gives them, handed in as an argument (STEP2_BUILD_SKILL_V2), and no stream.

**Processing.** Each line is a requirement; its ruling is in brackets.
1. Inputs: C1's coin returns at the point (the minute end, or e at a fire): S10 (60 s), S11 (300 s), S12 (900 s), S13 (3600 s), S14 (24 h); for S07 and S08 also at the point less 1,800 s.
2. The coins: the roster coins with a C1 value at the point (for S07 at both points); BTC is a roster coin like any other, but S04, S08 and S10 leave it out ("BTC out": the words of S04 and S08, and the owner's ruling 5 of 5 Oct 2026 for S10) (O2). A coin with no value is left out; the coverage beside [C1 rule 9].
3. A counted coin is up when its return is above 0, down when below 0, flat at 0; every counted coin is in the denominator of a share (O3).
4. S01: the larger of (coins up) and (coins down), over the coins counted.
5. S02: the population standard deviation of the counted coins' returns (the square root of the mean squared distance to their mean; one coin gives 0), as a fraction: the return in percent divided by 100 (O4).
6. S03: the same of the 24 h returns, in percentage points.
7. S04: (coins up) over the coins counted, BTC out.
8. S05: the share of the counted coins whose 1 h return is 0.6 or more; S06: -0.6 or less (O5).
9. S07: the rank correlation of the coins counted at both points: each point's returns ranked 1 to n (equal returns share their average rank), the Pearson correlation of the two rank lists. One coin, or every coin with the same rank at a point: empty NO_SPREAD, not stale (O10).
10. S08: S04 at the point less S04 at the point less 1,800 s, each as rule 7 gives it; empty when either is empty, the later one's reason first.
11. The tide (S09, S10): the share up when it is 0.6 or more; minus the share down when that is 0.6 or more; else 0 (O9). S09 on the roster's 60 s returns (C1 S10) at the last full minute; S10 on the 15-minute returns (C1 S12) of the roster but BTC, on the window ending at the point, the fire second (the owner's ruling 5 of 5 Oct 2026 (OWNER_RULINGS_20261005_RULED_V1.md 8efd890e7bcba100; DEFINITIONS_OWED_20261005.md bf5c67a0c8af4b52, rows 65 to 68); E:30, E:33, E:36).
12. Dropped in edition 4 (the owner's ruling 5 of 5 Oct 2026, rows 66 and 67): S11 and S12 are no settings of C5 (edition 3: the mean of the three tides over 60 s, 300 s and 900 s).
13. Dropped in edition 4 (the owner's ruling 5 of 5 Oct 2026, row 68): S13 is no setting of C5 (edition 3: the share moving the median coin's way, empty NO_DIRECTION at a median of 0).
14. Rounding: once, at the end, a tie away from 0, never -0: shares, tides, the correlation and disp_24h to 6 decimals, disp_15m to 8. A square root is rounded exactly from its exact square [C1 rule 8].
15. Empty: when no coin is counted: their common reason, else ALL_COINS_EMPTY; stale when every coin left out is BOOK_HOLE (and some coin was left out). Without a roster, every setting is empty NO_ROSTER, not stale [C1 rules 9, 11].
16. known_at: the latest known_at of the C1 values used; empty: e.
17. At a fire: a minute-end setting (S03, S05, S06, S09) gives the last full minute, with <setting>.fire_second_off beside (the same rules on C1's values at e); a fire-second setting's windows end at the fire [C1 rule 12].
18. Beside, switched off: <setting>.quotes_off (the same rules on C1's .quotes_off values); <setting>.strict_off (empty unless every coin it needs has a value: their common reason, else ALL_COINS_EMPTY) and <setting>.coverage (the coins counted; for S07 the coins at both points).
19. A changed file stops C1, and so C5: nothing is written [C1 rule 15].

**OPEN choices** (the recommended one first, applied; for the JUDGE).
- O1 The cluster metrics (cluster_30m, cluster_60m, cluster_excess_30m, cluster_excess_60m). A (applied): not built in C5: they read the engine's fire list (prod_reader_fire_list_v1.py, its own OPEN-1 on which list), not C1's returns; a producer on the fire list builds them (the registry's group NOT-NAMED:UNNAMED put them here by name only). B: C5 builds them with the fire list as a second input.
- O2 BTC. A (applied): in every share and spread but S04 and S08, whose words say "BTC out". B: out everywhere.
- O3 A flat coin. A (applied): counted, neither up nor down. B: left out of the shares.
- O4 The standard deviation. A (applied): population (by the count), one coin 0. B: sample (by the count less 1), empty under 2 coins.
- O5 The 0.6 floors. A (applied): at or beyond ("up +0.6 % or more"). B: beyond.
- O6 CUBE.tide. A (applied): the twin of tide_60s (the same tide on the minute; the record's past ruling "exclude: empty on the TARDIS era" was about the old record being empty, not a definition). B: dropped.
- O7 EF.ef_tide_fix, EF.ef_tide_multi, EF.ef_tide_multi_fix (the record has no words for them). RULED by the owner, 5 Oct 2026 (ruling 5, DEFINITIONS_OWED_20261005 rows 65 to 67): EF.ef_tide_fix K with a changed definition, E:30's tide rule on the roster's 15-minute moves with BTC out, at the fire second (S10, rule 11); EF.ef_tide_multi and EF.ef_tide_multi_fix D, dropped (S11, S12 leave C5). Before the ruling: A (applied): "fix" = the tide on the window ending at the point (the fire second) rather than the last full minute; "multi" = the mean of the tides over 60 s, 300 s and 900 s. B: dropped until the owner says what they were.
- O8 EF.ef_basket_sync (no words either). RULED by the owner, 5 Oct 2026 (ruling 5, row 68): D, dropped (S13 leaves C5). Before the ruling: A (applied): the share of coins moving the median coin's way over 60 s at the fire second. B: the share moving BTC's way.
- O9 The tide's 60 percent. A (applied): 0.6 or more counts ("when 60 % or more rose"). B: more than 0.6.
- O10 rotation's earlier window. A (applied): the 15 min window ending 30 min before ("30 min ago"); B: the 15 min window just before (ending 15 min before).

## 4. Edge cases

Each case is a small planted input (the book grammar of code/plant_Q2_v2.py; C1's background: a top of mid 100 in every coin's book every 10 s) and its exact answer. Roster BTC, ETH, SOL, XRP, DOGE ("five") unless said; m 12:00; times in seconds from m; a planted top "102" is bid 101.99, ask 102.01, and a top at -5 s gives every C1 window 2 points; a coin with nothing planted returns 0. The EDGES file writes answers without trailing zeros.

**The input cases (C5 is built on C1):**

| Case | Edge | Planted | Expected |
|---|---|---|---|
| N1a | input NO_FILE | roster BTC, ETH; BTC's book file of D missing; ETH 102 | S01 1 and S09 1 (ETH alone), coverage 1, strict empty NO_FILE |
| N1b | input BOOK_HOLE | roster BTC, ETH; both quiet -45 to +1 s | S01, S09 empty BOOK_HOLE, stale |
| N1c | no roster | no roster file | S01, S03, S09 empty NO_ROSTER, not stale |
| N1e | input NO_FILE, the only coin | roster BTC only; BTC's book file of D missing | S01 empty NO_FILE, not stale; S04 and S10 empty ALL_COINS_EMPTY, not stale (no coin but BTC, none left out) |
| N1d | input ALL_COINS_EMPTY | roster BTC, ETH; BTC's book file of D missing, ETH's empty | S01 empty ALL_COINS_EMPTY, not stale; strict the same |
| N2 | inputs 0 | roster BTC, ETH; nothing | S01 to S06, S08 to S10: 0; S07 empty NO_SPREAD |
| N3 | the 0.6 floors | ETH 100.6, SOL 100.599999, XRP 99.4, DOGE 99.400001 | S05 0.2 (ETH only); S06 0.2 (XRP only) |
| N4 | midnight | m 00:00; roster BTC, ETH; ETH 102 at -30 s | S01 0.5; S04 1; S08 1 (30 min before: 23:30 of D-1, 0); S09 0; S07 empty NO_SPREAD |
| N5 | read at a fire | a fire at +30 s; roster BTC, ETH, SOL; ETH 102, SOL 103 at +20 s | S01 0.666667; S10 1 (ETH and SOL up over the 15 minutes ending at the fire, BTC out); S09 0, at the fire beside 0.666667 |
| N6 | too little history | m 00:30; roster BTC, ETH; ETH's book file of D-1 missing | S05 0 and S03 0 (BTC alone), coverage 1; S07 empty NO_SPREAD (one coin at both points) |
| N7 | a coin unseen | roster BTC, ETH, SOL; SOL's book file of D missing; BTC 101, ETH 102 | S01 1, coverage 2, strict empty NO_FILE; S09 1 |
| N8 | an input after e | roster BTC, ETH; ETH 102 stamped -1 s, received +5 s | S01 0; S09 0 |

**C5's own cases:**

| Case | Edge | Planted | Expected |
|---|---|---|---|
| E1 | a changed file | BTC's book file of D changed | every setting refused |
| E2 | every setting | five; BTC 101, ETH 102, SOL 103, XRP 99, DOGE nothing | S01 0.6; S02 0.01414214 (the square root of 2 points, as a fraction); S03 1.414214; S04 0.5; S05 0.6; S06 0.2; S07 empty NO_SPREAD (30 min before every coin was at 0); S08 0.5; S09 0.6 (exactly 60 percent up); S10 0 (BTC out: 2 of 4 up, 1 down: no side at 60 percent) |
| E3 | no side at 60 percent | five; BTC 101, ETH 102, XRP 99 | S01 0.4 (flat coins count); S09 0; S04 0.25 |
| E4 | down exactly 60 percent | five; BTC 99, ETH 98, SOL 97, XRP 101 | S09 -0.6; S01 0.6 |
| E5 | just under 60 percent | roster of seven (and ADA, BNB); BTC, ETH, SOL, XRP 101 | S09 0; S01 0.571429 |
| E6 | rotation: swapped | roster BTC, ETH, SOL; at -2,000 s 101, 102, 103; at -5 s 104.03, 104.04, 104.03 (now +3, +2, +1) | S07 -1; S08 0 |
| E7 | rotation: the same leaders | the same at -2,000 s; at -5 s 102.01, 104.04, 106.09 (now +1, +2, +3) | S07 1 |
| E8 | rotation: equal ranks | the same at -2,000 s; at -5 s 102.01, 103.02, 105.06 (now +1, +1, +2) | S07 0.866025 (ranks 1.5, 1.5, 3 against 1, 2, 3) |
| E9 | rotation: one coin | roster ETH; 102 at -2,000 s, 104.04 at -5 s | S07 empty NO_SPREAD |
| E10 | the up share 30 min before | roster BTC, ETH, SOL, XRP; ETH 102 and SOL 103 at -2,000 s | S04 0; S08 -0.666667 (0 less 0.666667) |
| E11 | one coin's spread | roster ETH; ETH 102 | S02 0; S03 0 |
| E14 | quotes beside | roster BTC, ETH, SOL; book ETH 102, SOL 103; quotes ETH 98, SOL 97 | S09 0.666667, quotes beside -0.666667; S01 0.666667; S10 1, quotes beside -1 |
| E15 | known_at | roster BTC, ETH; both quiet -15 to +1 s; ETH 102 stamped -12 s, received -9.5 s | S01 0.5 and S09 0, each known_at -9.5 |
| E16 | a full day | roster BTC, ETH; a whole day | 1,440 rows of the market |
| E17 | S10 exactly 60 percent up, BTC out | roster BTC, ETH, SOL, XRP, DOGE, ADA; BTC 101, ETH 102, SOL 103, XRP 101 | S10 0.6 (3 of 5 up, BTC out; BTC in would be 4 of 6), coverage 5; S04 0.6; S09 0.666667 (the 60 s tide counts BTC) |
| E18 | S10 just under 60 percent | roster BTC, ETH, SOL, XRP, DOGE, ADA, BNB, LINK; ETH, SOL, XRP, DOGE 101 | S10 0 (4 of 7 up, BTC out); S04 0.571429 |
| E19 | S10 down exactly 60 percent, BTC out | roster BTC, ETH, SOL, XRP, DOGE, ADA; BTC 101, ETH 98, SOL 97, XRP 99 | S10 -0.6 (3 of 5 down, BTC out; BTC in would be 3 of 6, 0); S04 0; S09 0 |
| E20 | S10 reads the 15 minutes | roster BTC, ETH, SOL; ETH 102 and SOL 103 from -500 s | S10 1 (inside the 900 s); S09 0 and S01 0 (outside their 60 s and 300 s) |
| E21 | S10 at a fire on a non-whole second | a fire at +30.5 s; roster BTC, ETH, SOL; ETH 102 and SOL 103 at +30.25 s | S10 1, known_at 30.25 |

## 5. Test cases (run in the test step)

| Test | What runs | Passes when |
|---|---|---|
| T1 Edge cases | each case planted as files (plant_Q2_v2.py), C1 then C5 run on them (prove_C5_v3.py on prod_C1_v2.py and prod_C5_v2.py; edition 3: prove_C5_v1.py and v2 on prod_C1_v1.py and prod_C5_v1.py) | every setting the case is about gives its exact answer, stamps and variants |
| T2 Two readings | each case through the independent reading (oracle_C5_v3.py, on oracle_C1_v5's reading of C1; edition 3: oracle_C5_v1.py and v2), with edges_check_v14.py --card | it equals the hand answer |
| T3 Real days | 17 Sep: every setting at every minute end, recomputed apart from C1's rows by the reading's rules | every value equal, or the difference explained to the row |
| T4 Stamps and empties | every row of a day | the 8 stamps filled; empty never 0; known_at never after as_of |
| T5 Same bytes | day() run twice on the same C1 rows | the same hash |
| T6 Levels | from T3 | the scale written into part 1 |

**Results of edition 3 (5 Oct 2026, the Q2 lane; runner jobs 5032 and 5043; prod_C5_v1.py, 13 settings).**
- T2: edges_check_v14.py --producer C5 --tag C5 --card CARD_C5_V2.md --selftest: SELFTEST: ALL EXPECTATIONS HOLD; EDGES C5: 28 cases, 13 settings: PASS (oracle_C5_v2.py; edition 1 of the card had no case whose answer was NO_FILE, and the reading was stale with no coin at all: case N1e and oracle_C5_v2).
- T1: T1 C5: 28 cases planted and run through prod_C1_v1 and prod_C5_v1 from EDGES_C5_V2.tsv: PASS (11.2 s, 8 workers).
- Breaks, each caught: exactly 0.6 no longer counting 7 failures; BTC counted in S04 and S08 7; 15 min before instead of 30 5; stale with no coin left out 1; equal returns ranked by their place 4 (job 5043; in job 5032 that break crashed, its ranks whole numbers that rule 9 divided as floats: a fault of the break, fixed in prove_C5_v2).
- T3 17 Sep: every setting at the 1,440 minute ends, book and quotes: 37,440 of 37,440 values equal to the independent reading on the same C1 rows (C1 at the 1,470 points C5 needs).
- T4: 74,880 rows of 17 Sep stamped, the 8 stamps each; the stamper refused a value beside a reason and a known_at after as_of (2 of 2): PASS.
- T5: C5.day() twice on the same C1 rows: 28cd6fcb638240f4 both times: PASS.
- day() of 17 Sep: 74,880 rows in 8.4 s in one process, on C1's rows at 1,470 points (51.6 s with 8 workers before it).
- T6: not run.

**Results of edition 4 (5 Oct 2026, the P1A lane; runner job 6049; prod_C5_v2.py f6016a35952b55bd on prod_C1_v2.py 886a2386d3473095, oracle_C5_v3.py bd7c2029217ac69f on oracle_C1_v5.py, prove_C5_v4.py ffc362e8a7fba2ad, SETTINGS_C5_V3.tsv 7df86c88da2040dc, EDGES_C5_V4.tsv e25418e9a845e391; prove_C5_v3.py f269fb277e35a69d was written first and is superseded by v4, which adds the two S10 breaks; EDGES_C5_V3.tsv was written without the coin column of E17 to E21, never used, renamed EDGES_C5_V3.tsv.bad_no_coin_column_P1A).**
- T2: edges_check_v14.py --producer C5 --tag C5 --card ../registers/CARD_C5_V4.md --selftest: SELFTEST: ALL EXPECTATIONS HOLD; EDGES C5: 31 cases, 10 settings: PASS (12.6 s). The hand answers of the new S10 (N1e, N2, N5, E2, E14, E17 to E21) were also read through oracle_C5_v2's rules on a draft S10 row before the files were written: every one equal.
- T1: 31 cases planted and run through prod_C1_v2 and prod_C5_v2 from EDGES_C5_V4.tsv: PASS (24.5 s, 8 workers).
- Breaks (prove_C5_v4 --break, applied in each worker with its case): 7 of 7 caught: floor_strict 6 failures; btc_in 20; rank_no_ties 4; back_15min 5; stale_vacuous 2; s10_btc_in (BTC counted in S10 alone) 10; s10_one_minute (S10 on the 60 s returns) 1 (E20).
- T3 17 Sep: every setting at the 1,440 minute ends, book and quotes: 28,800 values equal to oracle_C5_v3 on the same C1 rows (C1 at the 1,470 points C5 needs), 0 differ; and S10 written apart from its settings row (work_P1A/t3_C5_S10_P1A.py 68b3b12ddfc0034f: the tide over C1's S12 rows of the 47 roster coins but BTC, by the ruled rule): 2,880 values (S10 and S10.quotes_off), 0 differ; of those 2,880 values (the book and the quotes together) 668 were 0 and the others ran from -0.765957 to 0.957447 (the most frequent: 0.914894, 0.93617, 0.957447, -0.659574).
- T4: 57,600 rows of 17 Sep stamped (10 settings, each with .quotes_off, .strict_off, .coverage), the 8 stamps each; the stamper refused 2 of 2 planted faults: PASS.
- T5: C5.day() twice on the same C1 rows: b6882437ad24be90 both times: PASS (prod_C5_v1's 28cd6fcb638240f4 differs, as it must: S10 changed and S11 to S13 left).
- day() of 17 Sep: 57,600 rows in 8.2 s on C1's rows at 1,470 points (149.0 s with 8 workers before it).
- Built: 20260917 by job 6082, EQUAL to the T5 (file 17f8a03e13759cc6); 20260720 by job 6083, NO_T5 (hash 33852cefaf28baf1; 57,600 rows, 40 names; file 1295766cb7f28ad6; a second run gave the same text, 262c68eac90c6501). The prod_C5_v1 files are in <D>/_superseded.

### ARC, 6 Oct 2026: the tests of edition 7 (code/prod_C5_v3.py c497998be4c2218d: an import-only edition, THE FAST PATH of FOR ALL 21:41:50Z; logs and results in ${DATA_DRIVE}/judge_scratch/work_ARC/imf/JOB8640.log and R8640.tsv)

| test | how | result |
|---|---|---|
| T1, T2 | carried: the same rules, cases and reading as the edition in force (code/prod_C5_v2.py; only the import lines differ) | as the card above |
| day() byte-equal | job 8640 (exit 0, 257 s, 2 cores, peak 1,090 MB parent, 6,375 MB worker): points_of_day, c1_points and day(D, c1=c1) of 20 and 21 Jul on the 37 coins, the same links, the edition in force (prod_C5_v2 on C1 v2) against this edition (C1 v4 through the loader): 57,600 rows each day, 40 names, 0 differ, manifests equal | SAME: PASS |
| T5 | job 8640: day() twice per day: df296bde55e411cd and 6cf11582b76ea2e1 both times | PASS |

INSTALL PASS C5 prod_C5_v3.py c497998be4c2218d IMPORT FAST PATH PASS jobs 8640

## Card V8: the FRESH POOL driver (A1E for the JUDGE, 7 Oct 2026 14:0xZ, PAPER F258; FOR A1E 13:23:53Z (2): C5 11.8 GB to 6 GB at most, byte-identical)

CARD_C5_V8 = CARD_C5_V7 (d52b0a565124d667, above, unchanged) with this section only. The edition is unchanged (code/prod_C5_v3.py c497998be4c2218d, C1 through the loader, prod_C1_v4.py cea2f4525d925542). Only the driver changes: work_A1E/speed/clk/drive_l0b_C5_v3f1_day.py 3e4656f5bf4e6e31 = work_ARC/im_ed/drivers/drive_l0b_C5_v3_day.py d8be22fcc0627f7b (through drive_l0b_C5_v3w1_day.py 8676e97b91e152dd, workers 8 -> 1) with C1's own pool path (workers 2) taking a FRESH POOL: one process at a time, each child serving ONE coin (maxtasksperchild=1) and then replaced, so a coin's packs and arrays leave memory with its process. C1's jobs (BTC added when not on the roster), its map (chunksize 1, results in order) and every value are unchanged.

T5 (job 9100, the bodies, header and rows, against the built days): 20 Jul r7 EQUAL 5220fcacd4e0a47f (110.0 s wall, cpu 58.7 s; largest process 5,105 MB: the largest child 4,869 MB, the parent 989 MB at its own peak, after the children); 19 Jul r6 EQUAL c5677405c5a9662a (72.6 s wall; largest process 5,637 MB: child 5,375 MB, parent 1,039 MB after the children). Workers 1 without the fresh pool (job 9075): 20 Jul 6,466 MB, 19 Jul 5,979 MB, both EQUAL.

Cost: one coin at a time, so the wall is longer than with 8 workers (pool 21 Jul: 47.5 s wall, cpu 51.5 s).

INSTALL PASS C5 prod_C5_v3.py c497998be4c2218d T1 PASS T2 PASS T3 PASS T4 PASS T5 PASS jobs 9100
(T1 to T4: the edition's own, above (IMPORT FAST PATH PASS jobs 8640), unchanged; T5: job 9100 on 20 Jul r7 and 19 Jul r6.)

## Card V9: one lean fresh process (A1E for the JUDGE, 7 Oct 2026 14:3xZ, PAPER F258; FOR A1E 13:23:53Z (2): 6 GB at most)

CARD_C5_V9 = CARD_C5_V8 (e4077636b50d9ae9, above, unchanged) with this section only. The edition is unchanged (code/prod_C5_v3.py c497998be4c2218d, C1 through the loader, prod_C1_v4.py cea2f4525d925542). The driver: work_A1E/speed/clk/drive_l0b_C5_v3r1_day.py 9652acd68ea18356 = drive_l0b_C5_v3f1_day.py 3e4656f5bf4e6e31 (V8's, one fresh process at a time, one coin each) with each process (the parent too) running work_A1E/speed/clk/lean_clock_v2.py be22a9882bdc13d9 (its pool initializer):
- prod_C1_v4.standing (rule 2, the last good row in file order stamped and received by tau) computed in chunks of 4,194,304 rows: the same answer, without the whole-file temporaries. Checked against the rule's own code on 300 random files and BTC's 1,755,221 quote rows of 20 Jul: 0 differ.
- before a stream reader loads a day pack, the freed memory the allocator still holds is given back (macOS malloc_zone_pressure_relief; no value changes). Without it a C5 child of 19 Jul (up to 3 days of ETH and BTC packs read one after another) showed 2,584 to 5,381 MB from run to run (jobs 9120, 9133, 9141); with it 3,040 MB.

T5 (jobs 9145 and 9151, the bodies against the built days): 19 Jul r6 EQUAL c5677405c5a9662a (94.4 s wall, process group peak 2,923 MB summed as day_build does, largest child 3,042 MB); 20 Jul r7 EQUAL 5220fcacd4e0a47f (132.1 s wall while the Mac copied 13 GB of raw files, group 3,251 MB, largest child 3,259 MB). The bound: one child of at most about 3.3 GB and the parent (about 0.3 GB while the children run, 1.0 GB at its own peak after them): about 3.6 GB. Three at a time (job 9145: 79.7 s and 81.8 s, group 4,918 and 4,103 MB, bodies EQUAL) is faster but could pass 6 GB when BTC and ETH meet.

INSTALL PASS C5 prod_C5_v3.py c497998be4c2218d T1 PASS T2 PASS T3 PASS T4 PASS T5 PASS jobs 9145,9151
(T1 to T4: the edition's own, above, unchanged; T5: jobs 9145 (19 Jul r6) and 9151 (20 Jul r7).)
