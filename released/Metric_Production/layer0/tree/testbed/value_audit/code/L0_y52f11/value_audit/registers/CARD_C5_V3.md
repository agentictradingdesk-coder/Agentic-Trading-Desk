# C5 market_breadth: the card (edition 3)

Producer C5: 18 metrics; 14 in 13 settings built on C1 price_return (CARD_C1_V2.md, prod_C1_v1.py), and 4 (the cluster metrics) that read the engine's fire list, not C1, and are not built here (O1, for the JUDGE). Status: built and tested for its 13 settings (steps 2 and 3, 5 Oct 2026; the results at the end of part 5); the 4 cluster metrics wait for the JUDGE (O1). Edition 3 = edition 2 with the results; no rule and no case changed. Edition 2 (5 Oct 2026) = edition 1 with case N1e (the checker found NO_FILE the answer of no case; and with no coin at all, nothing left out, the value is not stale). Written 5 Oct 2026 by the Q2 lane for the JUDGE. PAPER F258.

## 1. Purpose and meaning

**What it is.** How the whole roster moved over a window ending at e: the share of coins moving one way (breadth, up share, the parts up and down by 0.6 percent or more over an hour), the tide (the share of the winning side when it is 60 percent or more, signed), how scattered the coins' moves are (the standard deviation across coins), and whether the same coins keep leading (the rank correlation of their 15 min moves now against 30 min ago). Every number is built from C1's coin returns, as C1 gives them.

**What it is used for.** One coin or the whole market: is a coin's move alone or with company, is the market one-sided, scattered or turning.

**How to read it.**
- A share from 0 to 1: S04 0.8 = 8 of 10 coins but BTC rose over 15 min; S05 0.4 = 4 of 10 coins rose 0.6 percent or more over the hour.
- breadth (S01): 0.5 to 1, the larger of the shares up and down (0.5 = split; 1 = every coin one way); with flat coins it can be under 0.5.
- The tide (S09 to S12): 0 = no side reached 60 percent; 0.7 = 70 percent of coins rose; -0.7 = 70 percent fell.
- disp_15m (S02) is a fraction (0.01 = 1 point of return); disp_24h (S03) is in percentage points; both 0 when every coin moved the same.
- rotation (S07): from -1 (the leaders and laggards swapped) to 1 (the same coins lead).
- 0 is a value; empty = C1 gave no value for any coin, or the measure has no meaning (no coin moved: NO_DIRECTION; every coin ranked the same: NO_SPREAD). Never read empty as 0.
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
| S10 | 60 s | fire second | roster | the tide | S10 at e | EF.ef_tide_fix (O7) |
| S11 | 60 s, 300 s, 900 s | minute end | roster | the mean of the three tides | S10, S11, S12 | EF.ef_tide_multi (O7) |
| S12 | 60 s, 300 s, 900 s | fire second | roster | the mean of the three tides | the same at e | EF.ef_tide_multi_fix (O7) |
| S13 | 60 s | fire second | roster | the share whose return has the sign of the median return | S10 at e | EF.ef_basket_sync (O8) |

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
- Empty reasons: NO_ROSTER, NO_FILE, BOOK_HOLE, ALL_COINS_EMPTY, NO_DIRECTION, NO_SPREAD.
- Flags: none (C1 writes none, and no rule of C5 adds one).

C1's reasons pass through with C1's meaning. NO_DIRECTION (C2's name: the median return is exactly 0, so S13 has no sign to follow) and NO_SPREAD (new: every coin has the same rank at one of the two moments, so S07's correlation has no meaning) have no name in A1.

## 3. Where the information comes from, and how it is processed

**Source.** C1 price_return (CARD_C1_V2.md): the return of the mid of the top of book over a window ending at a point, per roster coin, rounded to 6 decimals, or empty with NO_ROSTER, NO_FILE or BOOK_HOLE. C5 reads C1's rows as C1 gives them, handed in as an argument (STEP2_BUILD_SKILL_V2), and no stream.

**Processing.** Each line is a requirement; its ruling is in brackets.
1. Inputs: C1's coin returns at the point (the minute end, or e at a fire): S10 (60 s), S11 (300 s), S12 (900 s), S13 (3600 s), S14 (24 h); for S07 and S08 also at the point less 1,800 s.
2. The coins: the roster coins with a C1 value at the point (for S07 at both points); BTC is a roster coin like any other, but S04 and S08 leave it out ("BTC out", their own words) (O2). A coin with no value is left out; the coverage beside [C1 rule 9].
3. A counted coin is up when its return is above 0, down when below 0, flat at 0; every counted coin is in the denominator of a share (O3).
4. S01: the larger of (coins up) and (coins down), over the coins counted.
5. S02: the population standard deviation of the counted coins' returns (the square root of the mean squared distance to their mean; one coin gives 0), as a fraction: the return in percent divided by 100 (O4).
6. S03: the same of the 24 h returns, in percentage points.
7. S04: (coins up) over the coins counted, BTC out.
8. S05: the share of the counted coins whose 1 h return is 0.6 or more; S06: -0.6 or less (O5).
9. S07: the rank correlation of the coins counted at both points: each point's returns ranked 1 to n (equal returns share their average rank), the Pearson correlation of the two rank lists. One coin, or every coin with the same rank at a point: empty NO_SPREAD, not stale (O10).
10. S08: S04 at the point less S04 at the point less 1,800 s, each as rule 7 gives it; empty when either is empty, the later one's reason first.
11. The tide (S09, S10): the share up when it is 0.6 or more; minus the share down when that is 0.6 or more; else 0 (O9). S09 on the last full minute, S10 on the window ending at the point (O7).
12. S11, S12: the mean of the three tides of rule 11 over 60 s, 300 s and 900 s, each exact; empty when one of them is empty, the shortest window's reason first (O7).
13. S13: the share of the counted coins whose 60 s return has the sign of their median 60 s return (the median as C1's rule 9: the mean of the two middle ones for an even count); the median exactly 0: empty NO_DIRECTION, not stale (O8).
14. Rounding: once, at the end, a tie away from 0, never -0: shares, tides, the correlation and disp_24h to 6 decimals, disp_15m to 8. A square root is rounded exactly from its exact square [C1 rule 8].
15. Empty: when no coin is counted: their common reason, else ALL_COINS_EMPTY; stale when every coin left out is BOOK_HOLE (and some coin was left out). Without a roster, every setting is empty NO_ROSTER, not stale [C1 rules 9, 11].
16. known_at: the latest known_at of the C1 values used; empty: e.
17. At a fire: a minute-end setting (S03, S05, S06, S09, S11) gives the last full minute, with <setting>.fire_second_off beside (the same rules on C1's values at e); a fire-second setting's windows end at the fire [C1 rule 12].
18. Beside, switched off: <setting>.quotes_off (the same rules on C1's .quotes_off values); <setting>.strict_off (empty unless every coin it needs has a value: their common reason, else ALL_COINS_EMPTY) and <setting>.coverage (the coins counted; for S07 the coins at both points).
19. A changed file stops C1, and so C5: nothing is written [C1 rule 15].

**OPEN choices** (the recommended one first, applied; for the JUDGE).
- O1 The cluster metrics (cluster_30m, cluster_60m, cluster_excess_30m, cluster_excess_60m). A (applied): not built in C5: they read the engine's fire list (prod_reader_fire_list_v1.py, its own OPEN-1 on which list), not C1's returns; a producer on the fire list builds them (the registry's group NOT-NAMED:UNNAMED put them here by name only). B: C5 builds them with the fire list as a second input.
- O2 BTC. A (applied): in every share and spread but S04 and S08, whose words say "BTC out". B: out everywhere.
- O3 A flat coin. A (applied): counted, neither up nor down. B: left out of the shares.
- O4 The standard deviation. A (applied): population (by the count), one coin 0. B: sample (by the count less 1), empty under 2 coins.
- O5 The 0.6 floors. A (applied): at or beyond ("up +0.6 % or more"). B: beyond.
- O6 CUBE.tide. A (applied): the twin of tide_60s (the same tide on the minute; the record's past ruling "exclude: empty on the TARDIS era" was about the old record being empty, not a definition). B: dropped.
- O7 EF.ef_tide_fix, EF.ef_tide_multi, EF.ef_tide_multi_fix (the record has no words for them). A (applied): "fix" = the tide on the window ending at the point (the fire second) rather than the last full minute; "multi" = the mean of the tides over 60 s, 300 s and 900 s. B: dropped until the owner says what they were.
- O8 EF.ef_basket_sync (no words either). A (applied): the share of coins moving the median coin's way over 60 s at the fire second. B: the share moving BTC's way.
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
| N1e | input NO_FILE, the only coin | roster BTC only; BTC's book file of D missing | S01 empty NO_FILE, not stale; S04 empty ALL_COINS_EMPTY, not stale (no coin but BTC, none left out) |
| N1d | input ALL_COINS_EMPTY | roster BTC, ETH; BTC's book file of D missing, ETH's empty | S01 empty ALL_COINS_EMPTY, not stale; strict the same |
| N2 | inputs 0 | roster BTC, ETH; nothing | S01 to S06, S08 to S12: 0; S07 empty NO_SPREAD; S13 empty NO_DIRECTION |
| N3 | the 0.6 floors | ETH 100.6, SOL 100.599999, XRP 99.4, DOGE 99.400001 | S05 0.2 (ETH only); S06 0.2 (XRP only) |
| N4 | midnight | m 00:00; roster BTC, ETH; ETH 102 at -30 s | S01 0.5; S04 1; S08 1 (30 min before: 23:30 of D-1, 0); S09 0; S07 empty NO_SPREAD |
| N5 | read at a fire | a fire at +30 s; roster BTC, ETH, SOL; ETH 102, SOL 103 at +20 s | S01, S10, S12 0.666667; S09 0, at the fire beside 0.666667; S11 0, beside 0.666667 |
| N6 | too little history | m 00:30; roster BTC, ETH; ETH's book file of D-1 missing | S05 0 and S03 0 (BTC alone), coverage 1; S07 empty NO_SPREAD (one coin at both points) |
| N7 | a coin unseen | roster BTC, ETH, SOL; SOL's book file of D missing; BTC 101, ETH 102 | S01 1, coverage 2, strict empty NO_FILE; S09 1 |
| N8 | an input after e | roster BTC, ETH; ETH 102 stamped -1 s, received +5 s | S01 0; S09 0 |

**C5's own cases:**

| Case | Edge | Planted | Expected |
|---|---|---|---|
| E1 | a changed file | BTC's book file of D changed | every setting refused |
| E2 | every setting | five; BTC 101, ETH 102, SOL 103, XRP 99, DOGE nothing | S01 0.6; S02 0.01414214 (the square root of 2 points, as a fraction); S03 1.414214; S04 0.5; S05 0.6; S06 0.2; S07 empty NO_SPREAD (30 min before every coin was at 0); S08 0.5; S09 to S12 0.6 (exactly 60 percent up); S13 0.6 |
| E3 | no side at 60 percent | five; BTC 101, ETH 102, XRP 99 | S01 0.4 (flat coins count); S09 0; S04 0.25 |
| E4 | down exactly 60 percent | five; BTC 99, ETH 98, SOL 97, XRP 101 | S09 -0.6; S01 0.6; S13 0.6 (the median coin fell) |
| E5 | just under 60 percent | roster of seven (and ADA, BNB); BTC, ETH, SOL, XRP 101 | S09 0; S01 0.571429 |
| E6 | rotation: swapped | roster BTC, ETH, SOL; at -2,000 s 101, 102, 103; at -5 s 104.03, 104.04, 104.03 (now +3, +2, +1) | S07 -1; S08 0 |
| E7 | rotation: the same leaders | the same at -2,000 s; at -5 s 102.01, 104.04, 106.09 (now +1, +2, +3) | S07 1 |
| E8 | rotation: equal ranks | the same at -2,000 s; at -5 s 102.01, 103.02, 105.06 (now +1, +1, +2) | S07 0.866025 (ranks 1.5, 1.5, 3 against 1, 2, 3) |
| E9 | rotation: one coin | roster ETH; 102 at -2,000 s, 104.04 at -5 s | S07 empty NO_SPREAD |
| E10 | the up share 30 min before | roster BTC, ETH, SOL, XRP; ETH 102 and SOL 103 at -2,000 s | S04 0; S08 -0.666667 (0 less 0.666667) |
| E11 | one coin's spread | roster ETH; ETH 102 | S02 0; S03 0 |
| E12 | no direction | roster BTC, ETH, SOL, XRP; BTC 101, ETH 99 | S13 empty NO_DIRECTION (the median is 0), not stale |
| E13 | the median falling | roster BTC, ETH, SOL; BTC 99, ETH 98, SOL 101 | S13 0.666667 |
| E14 | quotes beside | roster BTC, ETH, SOL; book ETH 102, SOL 103; quotes ETH 98, SOL 97 | S09 0.666667, quotes beside -0.666667; S01 0.666667 |
| E15 | known_at | roster BTC, ETH; both quiet -15 to +1 s; ETH 102 stamped -12 s, received -9.5 s | S01 0.5 and S09 0, each known_at -9.5 |
| E16 | a full day | roster BTC, ETH; a whole day | 1,440 rows of the market |

## 5. Test cases (run in the test step)

| Test | What runs | Passes when |
|---|---|---|
| T1 Edge cases | each case planted as files (plant_Q2_v2.py), C1 then C5 run on them (prove_C5_v1.py) | every setting the case is about gives its exact answer, stamps and variants |
| T2 Two readings | each case through the independent reading (oracle_C5_v1.py, on oracle_C1's reading of C1), with edges_check_v14.py --card | it equals the hand answer |
| T3 Real days | 17 Sep: every setting at every minute end, recomputed apart from C1's rows by the reading's rules | every value equal, or the difference explained to the row |
| T4 Stamps and empties | every row of a day | the 8 stamps filled; empty never 0; known_at never after as_of |
| T5 Same bytes | day() run twice on the same C1 rows | the same hash |
| T6 Levels | from T3 | the scale written into part 1 |

**Results (5 Oct 2026, the Q2 lane; runner jobs 5032 and 5043).**
- T2: edges_check_v14.py --producer C5 --tag C5 --card CARD_C5_V2.md --selftest: SELFTEST: ALL EXPECTATIONS HOLD; EDGES C5: 28 cases, 13 settings: PASS (oracle_C5_v2.py; edition 1 of the card had no case whose answer was NO_FILE, and the reading was stale with no coin at all: case N1e and oracle_C5_v2).
- T1: T1 C5: 28 cases planted and run through prod_C1_v1 and prod_C5_v1 from EDGES_C5_V2.tsv: PASS (11.2 s, 8 workers).
- Breaks, each caught: exactly 0.6 no longer counting 7 failures; BTC counted in S04 and S08 7; 15 min before instead of 30 5; stale with no coin left out 1; equal returns ranked by their place 4 (job 5043; in job 5032 that break crashed, its ranks whole numbers that rule 9 divided as floats: a fault of the break, fixed in prove_C5_v2).
- T3 17 Sep: every setting at the 1,440 minute ends, book and quotes: 37,440 of 37,440 values equal to the independent reading on the same C1 rows (C1 at the 1,470 points C5 needs).
- T4: 74,880 rows of 17 Sep stamped, the 8 stamps each; the stamper refused a value beside a reason and a known_at after as_of (2 of 2): PASS.
- T5: C5.day() twice on the same C1 rows: 28cd6fcb638240f4 both times: PASS.
- day() of 17 Sep: 74,880 rows in 8.4 s in one process, on C1's rows at 1,470 points (51.6 s with 8 workers before it).
- T6: not run.
