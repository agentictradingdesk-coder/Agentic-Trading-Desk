# LEVELS: the card (edition 3)

Producer SHARED-LEVELS of registers/PRODUCER_REGISTRY_V4.tsv, P = LEVELS: "each number's scale per coin and for the market, from the 14 days before". One function over any producer's setting: its input is a setting. Status: edition 2 of the producer, defined, built and tested (the JUDGE lane, 4 and 5 Oct 2026, PAPER F258): code/prod_LEVELS_v2.py, code/oracle_LEVELS_v2.py, code/prove_LEVELS_v2.py; registers/SETTINGS_LEVELS_V2.tsv, EDGES_LEVELS_V2.tsv.

Edition 3 of the card = edition 2 (CARD_LEVELS_V2.md, producer edition 1, PASSED 4 Oct) with what the owner changed on 4 Oct evening; every rule and case of edition 2 stands unless it is named here:
1. The window is a setting: 7, 14, 30, 60, 90 and 200 days. 14 is the value the readers use (the owner's rule); the other five are written beside, switched off, '<setting>.w<days>_off'. A window reaching before 29 Sep 2025 is empty NOT_FILLED (rules 1, 2).
2. The fires baseline: the 45 measures of E1_MEASURES_V2.tsv whose baseline is 'fires' (min_count 100) take their scale from their values at the fires of the 14 days before, read through code/prod_reader_fire_list_v1.py (registers/SOURCE_SPEC_fire_list_V2.md). Which fire list is OPEN H, with the counts of each (rules 3, 16 to 21).
3. The every-second settings (A1's S01 to S04 and S07) are run on real days, on the runner (part 5, T3 and T6).
4. min_count for the coins: edition 2 applied E1's 2,016 to the coins, which leaves 45 of 48 coins without an S08 scale on 17 Sep. The count of non-zero values per coin per 14 days is measured for every A1 setting on 20260917 and 20260728 (T6, part 1); 2,016 stays the value (the owner's number) and the option the measurement supports is written beside, switched off, '<setting>.min_count_off', for the owner to rule (OPEN I).

Sources: registers/BRIEF_LEVELS_V1.md; CARD_LEVELS_V2.md; CARD_A1_V3.md lines 17 to 31; CARD_A2_V4.md (A2 S01 and S02 are E1's long_liq_coins_30s and short_liq_coins_30s); testbed/e1_market_weather/E1_MEASURES_V2.tsv (the 36 'minutes' rows give S12 and S13 their ruling, the 45 'fires' rows the new settings); registers/SOURCE_SPEC_fire_list_V2.md; the owner's four changes above. Old cuts and old code are never a source.

## 1. Purpose and meaning

**What it is.** For one setting of a producer, for each coin and for the market: its scale on day D, measured from its own values at the base points of the k UTC days before D (D-k to D-1; k = 14, the value; 7, 30, 60, 90 and 200 beside): three cuts, the quartiles of the non-zero values, and the count of values used. And the fifth of a value at a moment of D: 1 when the value is the setting's none value (0), else 2 to 5 for the quarter of the non-zero values it falls in. Fifth 4 starts above the middle cut. The base points are the minute ends (a window of 60 s or more), every second (a window under 60 s, owner O11) or the fires (E1's 'fires' measures: the fires of the day in the ruled fire list).

**What it is used for.** It gives every reader the same fifths: the strategies, the words and part 1 of every card (the scale, T6). It answers one question: is this value usual or heavy for this coin (or the market), against its own 14 days.

**How to read it.**
- Fifth 1 = the value is the none value 0 (for A1: the coin was seen and nobody of that side was forced out; for A2 S01: no coin had a long liquidation in the 30 s). Fifth 2 = up to cut 1; 3 = up to cut 2, the middle; 4 = up to cut 3; 5 = above cut 3, the top quarter of the non-zero values. A value exactly at a cut is in the lower fifth.
- A setting with no none value (E1's none_value empty: a z, a ratio, a return) has no fifth 1: every value is placed by its size, 0 included (a 0 is fifth 2).
- Empty = no fifth: the value is empty (its reason, passed on from the input), or the coin has no scale (FEW_VALUES: fewer than min_count non-zero values in its k days; NOT_FILLED: the k days are not all in the record, or a fires-base window has a day its fire list does not cover). A none value is fifth 1 even without a scale. Never read empty as fifth 1.
- The scale is per coin: the same dollars can be fifth 5 for one coin and fifth 2 for another. The market has its own scale, from its own values.
- The scale is fixed for the whole of D (the k days end at D 00:00); D's own values enter only the scales of the days after it. A fires-base scale holds only the fires known by D 00:00.
- A negative value is placed by its size; its fifth carries the sign (-2 to -5).
- The windows beside: a short window (7 days) follows a change of regime sooner and is thinner; a long one (90, 200 days) is steadier and slower. The readers use 14 days; the others are there to be compared (T6).

**Who reads it.** Left out of this copy: which of our strategies and labels read these settings, and how. (The empty lines keep the line numbers that other documents name.)












**The five decisions.** Left out of this copy: which setting helps with the entry, the side, fade or ride, the exit and the why. Every card has to say it for all five.

**The settings** (registers/SETTINGS_LEVELS_V2.tsv, 57 rows). Every setting: days 14 (the value) and 7, 30, 60, 90, 200 beside (days_off); signed as its row. The 13 A1 rows are edition 2's, unchanged but for the windows and min_count_off; the 44 E1 rows are new.

| Setting | Input | Scope | Base | none value | min_count | Beside | Ruling |
|---|---|---|---|---|---|---|---|
| A1.S01 to A1.S04, A1.S07 | A1 S01 to S04 (5 s and 30 s sums), S07 (the largest 30 s sum of 600 s), fire second | coin | every second | 0 | 2,016 | min_count_off | card default, O11 |
| A1.S05, A1.S06, A1.S08 to A1.S11 | A1 S05, S06 (60 s, fire second), S08 to S11 (60 s, minute end; S10, S11 USDC only) | coin | minute end | 0 | 2,016 | min_count_off | card default |
| A1.S12, A1.S13 | A1 S12, S13: the market long and short 60 s | market | minute end | 0 | 2,016 | | E1_MEASURES long_liq_60s, short_liq_60s |
| E1.long_liq_coins_30s, E1.short_liq_coins_30s | A2 S01, S02: the count of roster coins with long (short) liquidations in the last 30 s | market | fires | 0 | 100 | the fire lists | E1_MEASURES, their rows |
| E1.long_liq_z, E1.short_liq_z | A2 S03, S04: that count as a z against the last 6 h | market | fires | none | 100 | the fire lists | E1_MEASURES; not run on real days (A2 v1, note in the settings) |
| E1.tide_60s, E1.cofire_5m | no producer yet | market | fires | 0 | 100 | the fire lists | E1_MEASURES |
| the other 38 E1 rows: er_30m, er_2h, vel, accel, accel_z, pos_6h, stretch_z, run_min, volx, dvol, breadth_5m, breadth_5m_bar, up_share_15m, up_share_15m_b, d_up_share_30m, one_sided_15m, disp_15m, rotation, wave_now, min_since_wave_cached, whale_net, whale_net_1000t, whale_flow (its dropped duplicate whale_flow_1000t with it), taker, taker_shift, taker_drift, book_imbalance, funding_z, basis_vel_60s, basis_vel_300s, depth, spread, depth_thin_z, spread_z, cluster_30m, cluster_60m, cluster_excess_30m, cluster_excess_60m | no producer yet | market | fires | none | 100 | the fire lists | E1_MEASURES, one row each (signed as E1) |

**The scale and the limits** (T6, measured 4 and 5 Oct 2026 by prod_LEVELS_v2.day() and the recompute apart, t3_v2.py, runner job 5023; D = 17 Sep 2026; the value is the 14-day window, the others are beside).

A1.S12, the market long 60 s, by window (dollars; fifth 4 starts above cut 2):

| Window | Cut 1 | Cut 2 | Cut 3 | n |
|---|---|---|---|---|
| 14 days (the value) | 304.5 | 2,044 | 12,753 | 11,079 |
| 7 | 313 | 2,416 | 17,211 | 5,213 |
| 30 | 312 | 2,275 | 14,386 | 23,753 |
| 60 | 236 | 1,766 | 11,485 | 41,011 |
| 90 | 219 | 1,674 | 11,303.5 | 60,576 |
| 200 | 243 | 1,774 | 11,182 | 145,482 |

A1.S08, a coin's long 60 s: coins of the 48 with a scale (min_count 2,016): 0 (7 days), 3 (14), 14 (30), 25 (60), 34 (90), 42 (200). BTC: 554.75, 3,963.5, 30,503.5 from n 2,448 (14 days); FEW_VALUES with 1,403 (7); 699, 4,761, 37,667 from 5,533 (30); 570.5, 3,845, 28,929.5 from 9,671 (60); 562, 3,879, 29,699 from 15,039 (90); 610, 3,775, 26,568 from 37,083 (200). With min_count_off 100 (14 days): 46 of 48; AERO (38 values) and VVV (84) left out.

The every-second settings on real days (14 days, 3 to 16 Sep; the runner filled A1's value at every second of every coin, job 5005):

| Setting | Coins with a scale (2,016) | (100) | BTC n | BTC runs | BTC cuts | ATOM n | ATOM cuts |
|---|---|---|---|---|---|---|---|
| A1.S01 long 5 s | 40 of 48 | 48 | 21,405 | 3,770 | 530, 2,914, 16,941 | 599 | 61.5, 279, 1,018 (with 100) |
| A1.S02 short 5 s | 25 | 46 | 19,146 | 3,529 | 653, 3,361, 19,850 | 68 | FEW_VALUES |
| A1.S03 long 30 s | 47 | 48 | 88,643 | 2,159 | 539, 3,612, 24,151 | 3,490 | 68, 338, 1,603 |
| A1.S04 short 30 s | 46 | 48 | 83,507 | 2,081 | 773, 4,073, 26,050 | 493 | 149, 291, 1,521 (with 100) |
| A1.S07 largest 30 s of 600 s | 48 | 48 | 652,264 | 518 | 769, 6,181, 57,399 | 40,243 | 82, 619, 1,956 |

- A count of seconds is not a count of liquidations: a row stays in a 5 s window for 5 seconds, so BTC's 21,405 non-zero seconds of S01 are 3,770 separate stretches (runs), and S07's 652,264 seconds are 518. The seconds reach 2,016 sooner than the minutes, but they are not independent values.

The fires base, E1.long_liq_coins_30s and E1.short_liq_coins_30s (A2's count of roster coins with a long or short liquidation in the 30 s before the fire's second), by list and window:

| Setting | List | Days | Fires | n | n_zero | Cuts |
|---|---|---|---|---|---|---|
| long | replayed EXHAUSTION (the value) | 14 | 5,769 | 3,475 | 2,294 | 2, 5, 22 |
| long | replayed EXHAUSTION | 7 | 2,955 | 1,871 | 1,084 | 2, 6, 25 |
| long | replayed EXHAUSTION | 30 | 11,960 | 7,365 | 4,595 | 2, 6, 25 |
| long | positions (beside) | 14 | 1,546 | 842 | 704 | 1, 4, 16 |
| long | every replayed trigger (beside) | 14 | 50,699 | 25,663 | 25,036 | 1, 3, 8 |
| short | replayed EXHAUSTION (the value) | 14 | 5,769 | 3,636 | 2,133 | 1, 4, 10 |
| short | replayed EXHAUSTION | 7 | 2,955 | 1,841 | 1,114 | 2, 4, 11 |
| short | replayed EXHAUSTION | 30 | 11,960 | 7,770 | 4,190 | 2, 4, 11 |
| short | positions (beside) | 14 | 1,546 | 923 | 623 | 1, 3, 9 |
| short | every replayed trigger (beside) | 14 | 50,699 | 26,375 | 24,324 | 1, 2, 5 |

- The windows of 60 days and more of the fires base, and of 30 days and more of the every-second settings, were not run on real days: A1's values at the fire seconds were filled for 18 Aug to 16 Sep, and at every second for 3 to 16 Sep and 14 to 27 Jul.
- The 40 E1 settings with no producer yet, and A2's two z (S03, S04: A2 v1 re-runs A1 inside), have no value on a real day; their rules are proven on planted values (E37 to E51).

**min_count for the coins: measured, put to the owner** (OPEN I; mc_counts_1.tsv in the lane's work folder, written by m_mc1.py from A1's own rows in the cache: A1day for the minute ends, A1sec for every second). The count of non-zero values per coin in the 14 days before D, for every A1 coin setting, the 48 coins of D's roster:

| Setting | Base | 17 Sep: 2,016 or more | 1,000 | 500 | 200 | 100 | 28 Jul: 2,016 or more | 1,000 | 500 | 200 | 100 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| A1.S01 | every second | 40 | 43 | 46 | 48 | 48 | 24 | 42 | 47 | 47 | 47 |
| A1.S02 | every second | 25 | 36 | 45 | 46 | 46 | 12 | 27 | 38 | 45 | 47 |
| A1.S03 | every second | 47 | 48 | 48 | 48 | 48 | 47 | 47 | 47 | 48 | 48 |
| A1.S04 | every second | 46 | 46 | 46 | 48 | 48 | 42 | 46 | 47 | 47 | 48 |
| A1.S05, A1.S08 | minute end | 3 | 15 | 29 | 43 | 46 | 1 | 4 | 18 | 42 | 47 |
| A1.S06, A1.S09 | minute end | 3 | 7 | 22 | 37 | 45 | 2 | 3 | 10 | 27 | 41 |
| A1.S07 | every second | 48 | 48 | 48 | 48 | 48 | 48 | 48 | 48 | 48 | 48 |
| A1.S10 (USDC) | minute end | 0 | 0 | 0 | 6 | 13 | 0 | 0 | 0 | 3 | 7 |
| A1.S11 (USDC) | minute end | 0 | 0 | 1 | 4 | 7 | 0 | 0 | 0 | 2 | 4 |

- S05 and S08 have the same counts (both a 60 s sum read at the minute ends), so do S06 and S09.
- At 2,016 (the owner's number, E1's count for the market's minutes) 3 of 48 coins have an S08 scale on 17 Sep and 1 on 28 Jul. At 100, 46 and 47 do; the coins left out are those on the roster 1 to 7 days (17 Sep: AERO 38 values in 3 days, VVV 84 in 7; 28 Jul: MORPHO 16 in 1 day) and, for S06 and S09, thin coins seen all 14 days (17 Sep: HBAR 86; 28 Jul: ASTER 32, DASH 38 in 8 days, ETC 54 in 8, FET 59, TIA 60, GRAM 79).
- USDC only (S10, S11): most coins have no USDC file, so no value and no scale at any count.
- The option the measurement supports: min_count 100 for a coin, the count E1 itself rules for a scale from fires (E1_MEASURES_V2, the 45 fires rows): it gives every coin seen 7 days or more an S08 scale on both days, and each cut is still read from 100 values or more. Written beside, switched off: '<setting>.min_count_off' (SETTINGS_LEVELS_V2 column min_count_off, the 11 coin rows). Recommended: 100. Not ruled: 2,016 stays the value until the owner rules.

## 2. Inputs and outputs

**Inputs**, for a day D and one setting:

| Input | From | Days read |
|---|---|---|
| the setting's values at the minute ends | the input producer's day(): A1 prod_A1_v1.day(d); A2 S01, S02 through A2's count() over A1's day rows | D-k to D-1 for each window k (the scale), D (the fifths of D's minute ends) |
| the setting's values at every second (a window under 60 s, O11) | the function the input's day() and at() use: A1's Coin.ev at each second, through A1's own row maker coin_row | D-k to D-1 |
| the setting's values at the fires (a fires base) | the input's value at each fire second: A2 S01, S02 through A2's count() and count_row() over A1's coin rows of S03, S04 at that second (the function A2's at() uses) | D-k to D-1 |
| the fires of a day | code/prod_reader_fire_list_v1.py: 'replay' (FIRES_<d>.tsv named by the chain's index, 29 Sep 2025 to 20 Sep 2026) and 'positions' (rows_<d>.jsonl and rows_<d+1>.jsonl, 20 Jul to 21 Sep 2026) | D-k to D-1 |
| the value at a moment e | the input's at(e): prod_A1_v1.at(e, coin); prod_A2_v1.at(e) | the day of e |
| the record's first day | 29 Sep 2025: the raw files start on it (brief) | |
| the rulings | SETTINGS_LEVELS_V2.tsv (E1_MEASURES_V2 for S12, S13 and the 44 E1 rows) | |

A1's own inputs (the Tardis files, the roster) are read only by A1, through its reader. Each input day of a real day is read once and kept on the scratch disk (${DATA_DRIVE}/judge_scratch/levels_v2/cache; the VM sees it at ~/mnt/WDBLACK/...), keyed by A1's files and the cache format, never by a machine's path; a planted case keeps nothing. A setting whose producer is not built ('none yet'), and A2's z (S03, S04: A2 v1 re-runs A1 inside, so its value at a fire waits for an A2 edition that takes A1's rows), has no value: day() and at() give no row for it until its producer exists; its rules are proven on planted values.

**Outputs**, per setting, for each coin of D's roster (coin scope) or the market (market scope):
- the cuts of D: '<setting>.q1', '.q2', '.q3', exact, or empty with the reason; the counts '.n' (the non-zero values used), '.n_zero', '.n_empty'; one row each, as_of D 00:00; the same six for each window beside: '<setting>.w<k>_off.q1' to '<setting>.w<k>_off.n_empty' (k = 7, 30, 60, 90, 200), and for a fires base for each list beside: '<setting>.positions_off.q1' ... and '<setting>.replay_all_off.q1' ...; for a coin setting the cuts with the count beside: '<setting>.min_count_off.q1' to '.q3';
- the fifth '<setting>' at each of the 1,440 minute ends of D (00:00 to 23:59) where the input gives a minute-end row, and at a moment the caller names (at(e, coin)), or empty with its reason;
- beside, switched off: '<setting>.w<k>_off' (the fifth with the cuts of k days, k = 7, 30, 60, 90, 200); '<setting>.few_off' (the cuts of whatever non-zero values there are, min_count 1, OPEN C); '<setting>.min_count_off' (a coin setting: the cuts with min_count_off, OPEN I); '<setting>.positions_off' and '<setting>.replay_all_off' (a fires base: the scale from the other two lists, OPEN H); at a fire '<setting>.fire_second_off' (a minute-end setting: the fifth of the window ending at the fire, from A1's own variant). Each variant changes one thing from the value; the others stay the value's (14 days, the value's list, min_count).
- A row is (coin or MARKET, as_of_us, value or None, known_at_us, stale, empty_reason, flags), as A1.

| Stamp | Content |
|---|---|
| producer | LEVELS, its input producer (A1; A2 with A1), their readers (the liquidations reader, the fire list reader) and stamper, SETTINGS_LEVELS_V2.tsv, each with sha16 |
| source | every file the input read for the days of every window, and every fire list file read, each with sha16 |
| as_of | e for a fifth; D 00:00 for the cuts and counts |
| known_at | a fifth: the later of its value's known_at and the cuts' known_at; the cuts: the latest known_at of the values present (a fire's value: the later of the value's and the fire's own known_at), else D 00:00 |
| age_at_entry | at a fire: the fire second less as_of |
| max_staleness | 60 s (A1's: a fifth is as fresh as its value) |
| stale | a fifth: its value's stale; the cuts and counts: false |
| empty_reason | none, or the reason |

- Empty reasons: NO_ROSTER, NO_FILE, TRADES_HOLE, THIN_FEED, BAD_INPUT, ALL_COINS_EMPTY, FEW_VALUES, NOT_FILLED
- The first six are A1's (and A2's, which passes A1's on), passed on from the value; FEW_VALUES (fewer than min_count non-zero values) and NOT_FILLED (a window's days not all in the record, or a day of a fires-base window that its fire list does not cover) are LEVELS's own. No new reason: a list not covering a day is NOT_FILLED, the same "not in the record".
- Flags: USDC_MISSING, DUPLICATE_ROW, NO_RATE_BASE, BAD_INPUT
- These are A1's, passed on from the value to its fifth; an empty fifth carries none (A1 rule 10). LEVELS adds no flag.

## 3. Where the information comes from, and how it is processed

**Source.** The input producer, never the old record: A1's day(), at() and the function both use (Coin.ev with its row maker coin_row), with A1's store, roster and checksums; A2's count() and count_row() over A1's coin rows (S01, S02) and A2's at(); the fire lists through prod_reader_fire_list_v1.py (SOURCE_SPEC_fire_list_V2.md). The rulings of SETTINGS_LEVELS_V2.tsv: for A1.S12, A1.S13 and the 44 E1 rows the columns of E1_MEASURES_V2.tsv (baseline, none_value, min_count, signed; nan_means missing); for the other A1 rows this card's defaults; days 14 for every row (the owner).

**Processing.** Each line is a requirement; its ruling is in brackets.
1. The days: the scale of D for a window of k days comes from the k UTC days before D, D-k to D-1. The value uses k = 14 (the owner's rule; the brief: "from the 14 days before"); beside, switched off, k = 7, 30, 60, 90 and 200 ('<setting>.w<k>_off'). The values of D are never in D's own scale.
2. Filled: when D-k is before the record's first day (29 Sep 2025), the cuts and counts of that window are empty NOT_FILLED and nothing is read for it (old test F5). Each window is filled or not by itself: on 17 Sep 2026 the 200 days start on 1 Mar 2026; a D before 17 Apr 2026 has no 200-day scale.
3. The base points: a setting whose window is 60 s or more is read at the minute ends of each day (1,440 points, 00:00 to 23:59, as the input's day() gives them); a setting whose window is under 60 s is read at every second (86,400 points, 00:00:00 to 23:59:59, the window ending at each second) (owner, O11; S07's window is 30 s); a setting whose E1 baseline is 'fires' is read at the fires of each day (rules 16 to 20). A fires base is a market setting (every E1 fires measure is a market measure).
4. The values: at each base point, the input's row for the coin (coin scope) or its MARKET row (market scope): one market value per point, whatever the coin (old test F4). A point where the input gives no row for the coin (not on that day's roster) is no value. At a fire, the input's market value at the fire's second (rule 18).
5. Empty: an empty value, whatever its reason, is left out of the cuts and counted in n_empty, never taken as 0 (OPEN D: A; E1 nan_means missing).
6. The none value: a value equal to the setting's none_value (0 for the A1 rows, for A2's counts and for tide_60s and cofire_5m) is counted in n_zero and is not in the cuts (CARD_A1 line 17: "0 is its own class"). A setting whose none_value is empty (E1: the z's, the ratios, the returns) has no none class: every present value, 0 included, is in the cuts by its size, and n_zero is 0 (E1_MEASURES none_value; CARD_A2_V4 line 24: "the z has no none class").
7. The values in the cuts are taken by their size |v| (OPEN B: A); n is their count, the count of values used.
8. Too few: when n is under min_count (2,016 for the A1 rows; 100 for a fires base: E1), the cuts are empty FEW_VALUES (OPEN C: A; E1 min_count). Beside, switched off: the cuts with min_count 1 ('.few_off'), empty FEW_VALUES only when n is 0; and, for a coin setting, the cuts with the setting's min_count_off ('.min_count_off', OPEN I), empty FEW_VALUES when n is under it.
9. The cuts: with the n sizes sorted, x(0) to x(n-1), cut k (k = 1, 2, 3) is x(j) + f x (x(j+1) - x(j)), where h = (n - 1) x k / 4, j the whole part of h, f = h - j; exact, never rounded (OPEN F: A; old test F2, every digit). Cut 2 is the middle: fifth 4 starts above it (CARD_A1 line 17).
10. The fifth of a value v at a moment e of D, with D's cuts: empty with v's reason when v is empty; 1 when v is the none value, with or without cuts (OPEN G: A); else, with s = |v|: 2 when s is at most cut 1, 3 when at most cut 2, 4 when at most cut 3, 5 above cut 3 (a value exactly at a cut falls in the lower fifth: old test F3, OPEN E: A); negative when v is negative (OPEN B: A); empty with the cuts' reason when the cuts are empty and v is not the none value (OPEN A: A for the numbers 1 to 5).
11. The value at a moment is the input's: at a minute end of D its day() row; at a fire its at(e): a minute-end setting gives the last full minute, with the window ending at e beside ('.fire_second_off'); a fire-second setting gives the window ending at e (A1 rule 12); a fires-base setting reads the input at e, the fire's whole second, which the caller names (a position's IDENTITY second, a replayed trigger's t; A2 reads whole seconds, A2 rule 2). The cuts are those of the UTC day of e.
12. Flags: a fifth carries its value's flags; an empty fifth carries none (A1 rule 10).
13. Stamps: as_of, known_at and stale as the table of part 2; the 8 stamps through A1's stamper, which refuses a value beside a reason and a known_at after as_of.
14. A changed input file stops the run and nothing is written (A1 rule 15); so does a fire list file whose sha16 is not the one its index names (the reader's ChecksumError). D's own day is read first.
15. The cuts of (setting, who, D) are made once for each window, list and count; every fifth of D, by day() or at(), uses the same cuts and the same function.
16. The fire lists are read only through prod_reader_fire_list_v1.py: 'replay', the replayed triggers of FIRES_<d>.tsv as the chain's index RECEIPTS.tsv names them, checked against its fires_sha16; 'positions', the record's positions of day d, the cards of rows_<d>.jsonl and rows_<d+1>.jsonl whose fd is d, one per coin, second and side (the IDENTITY rule, the reader's).
17. The fires of a day, for the value: the replayed EXHAUSTION triggers, every row of the day's replay list whose mode is EXHAUSTION and that the reader marks neither bad nor repeated (OPEN H: A). Beside, switched off: '.positions_off', every position of the day that the reader marks not bad (p_bad: a bad card in it; a repeated card is the same position by the IDENTITY rule); '.replay_all_off', every replay row neither bad nor repeated, both modes and the three streams. One base point per fire: two fires in the same second are two points, each with the market value of that second (OPEN K: A).
18. A fire's second is the whole second its t falls in: a position's IDENTITY second (p_sec), a replayed trigger's t (on its whole-second grid) (OPEN J: A). The value at a fire is the input's value at that second (A2 reads a fire second: A2 rule 2).
19. Known by D 00:00: a fire is a point of D's scale only when it is known by D 00:00 (as A1 rule 1, "received by e"): a position when its first card was written (the earliest resolved_t of its cards; the reader's known()); a replayed trigger at its t (the spec's assumption A1, arr = t) (OPEN L: A). A position whose cards all resolved after D 00:00 is in no point of D's scale; it enters the scales of the days after D.
20. Coverage: a list covers day d when its files of d are there: replay when the index names d and its FIRES file is there; positions when rows_<d>.jsonl and rows_<d+1>.jsonl are both there (the reader's 'complete'). A window with a day its list does not cover is empty NOT_FILLED (rule 2: the days are not all in the record), each list by itself: replay covers 29 Sep 2025 to 20 Sep 2026, positions 20 Jul to 21 Sep 2026.
21. A variant changes one thing from the value, the window (rule 1), the list (rule 17) or the count (rule 8), and keeps every other rule.

**Open choices**, the recommended first. A to G as edition 2, ruled by the JUDGE (4 Oct 2026, the owner's delegation of the JUDGE seat): A 0 is fifth 1; B the cuts from the sizes, the sign kept; C too few is empty FEW_VALUES; D empty points left out; E a value at a cut in the lower fifth; F the linear quartile; G a none value is fifth 1 without a scale. New in edition 3:
- OPEN H, the fire list of a fires base. Counts of the 14 days (fire_counts_1.tsv; the reader's packs): before 17 Sep (3 to 16 Sep) the replayed EXHAUSTION triggers 5,769 (every one known by 17 Sep 00:00), the positions 1,552 (1,546 known by 17 Sep 00:00: 6 of 16 Sep resolved after midnight), every replayed trigger 50,699; before 28 Jul (14 to 27 Jul) 5,107, the positions not covering 14 to 19 Jul (541 on 20 to 27 Jul, 525 known by 28 Jul 00:00: NOT_FILLED), 42,948. A. the replayed EXHAUSTION triggers: the kind of fire the positions are (every position is an EXHAUSTION card: 109 of 109 on 17 Sep), on the whole year, one rule and one clock every day, known at their t. B. the positions: the readers' own moments, but from 20 Jul 2026 only (no 14-day scale before 3 Aug 2026) and known only when a card resolves, up to 7,259 s late. C. every replayed trigger: every moment the detector fires, 44,930 of the 50,699 IGNITION, not the fires we fade. Ruled A; B and C beside, switched off (rule 17).
- OPEN I, min_count for the coins: put to the owner, not ruled (the owner's number stays): see part 1.
- OPEN J, a fire's moment: A. the whole second (the IDENTITY second; the replay's grid); B. the exact t (positions to 0.1 s: 18 of 109 on whole seconds, 17 Sep). Ruled A: A2 reads a whole second, and the record keys a position by its second.
- OPEN K, fires in the same second: A. one point per fire (a value per reading; 5,769 fires on 3,642 distinct seconds before 17 Sep (the days' distinct seconds summed)); B. one point per second. Ruled A: the scale is of the values the readers read, one at each fire.
- OPEN L, a position resolved after D 00:00: A. left out of D's scale (nothing is read that was not known by D 00:00); B. counted (hindsight). Ruled A.

## 4. Edge cases

Each case is a planted input and its exact answer: the fifth of the setting's value at the moment, with the cuts, counts and variants beside where they are the point. Day D = 21 Aug 2026, m = 12:00 unless said; roster BTC unless said; times in seconds before or after m. The history H(n) is n long rows of BTC, one a minute from D-3 00:00:30, received at their stamps, of 100, 200, 300, 400 dollars in turn: its cuts are 175, 250 and 325 when n = 2,016 (h = 503.75, 1,007.5, 1,511.25). Every other point of the 14 days is a seen 0. The plant grammar is in code/oracle_LEVELS_v2.py.

Edition 3 keeps the 37 cases of edition 2 (N1 to N15, E1 to E22) with their answers unchanged (the value is still the 14-day window, the replayed EXHAUSTION list and min_count; E1, a changed file, answers REFUSED for the 44 E1 settings too, since ALL is now 57 settings) and adds E23 to E52 for the owner's four changes. The new plants: B(n) is n minute-end values of a planted input producer for BTC, 100, 200, 300, 400 in turn from D-3 00:01 (cuts 175, 250, 325 when n = 2,016); X(d) is one more value of 4,000 at d 00:01; F(n) is n replayed EXHAUSTION triggers on D-3, one a minute from 00:00:30, each with the planted market value 1, 2, 3, 4 in turn at its second (cuts 1.75, 2.5, 3.25 when n = 100; 1.5, 2, 3 when n = 99). The fire lists are planted as real files (rows_<d>.jsonl, FIRES_<d>.tsv and the chain's index) covering D-35 to D unless a file is left out, so a fires-base window of 60 days or more is NOT_FILLED in every case (rule 20). Variants: V-W<k> the fifth with the k-day window, V-N<k> its count, V-MC the fifth with min_count_off, V-POS and V-ALL the fifth with the positions and with every replayed trigger, V-FEW, V-FIRE, V-Q1 to V-Q3, V-N, V-ZERO, V-EMPTY as edition 2.

**Shared by every producer built on another producer (the input cases N1 to N8 of the skill):**

| Case | Edge | Planted | Expected |
|---|---|---|---|
| N1 | input empty, NO_FILE (N1) | H(2016); BTC's USDT file of D missing | S08 and S12 empty NO_FILE, not stale; the cuts still 250 in the middle, n 2,016 |
| N2 | input empty, TRADES_HOLE (N1) | H(2016); BTC's trades stop 61 s before m | empty TRADES_HOLE, stale |
| N3 | input empty, THIN_FEED (N1) | H(2016); BTC thin | empty THIN_FEED, stale |
| N4 | input empty, BAD_INPUT (N1) | H(2016); a row with no price | empty BAD_INPUT, not stale |
| N5 | input empty, ALL_COINS_EMPTY (N1) | BTC and ETH; BTC's trades stop, ETH thin | S12 and S13 empty ALL_COINS_EMPTY, stale |
| N6 | input empty, NO_ROSTER (N1) | no roster file | every setting empty NO_ROSTER |
| N7 | the input 0 (N2) | H(2016); no row at m | fifth 1; cuts 175, 250, 325; n 2,016, n_zero 18,144, n_empty 0; known_at m |
| N8 | just under min_count (N3) | H(2015); 251 dollars at m | empty FEW_VALUES; n 2,015; beside (few_off, cuts 150, 200, 300): 4 |
| N9 | exactly at min_count (N3) | H(2016); 251 at m | 4; n 2,016; known_at -30 |
| N10 | the 14 days at 00:00 (N4) | m 00:00; H(2015); 1,000 at D-15 23:59:30 and 1,000 at D-1 23:59:30 | 5: n 2,016 (the first row is in D-14 00:00, the second in D 00:00, outside D's scale); known_at -30 |
| N11 | the read at a fire (N5) | H(2016); 251 at -30, 76 at +20 received +21; a fire at +30 | S08 and S12: 4 (the last full minute), beside the window ending at the fire: 2; S05 at the fire: 2 |
| N12 | too little history (N6) | the record starts at D-13; H(2016); 251 at m | empty NOT_FILLED; n empty NOT_FILLED |
| N13 | just enough history (N6) | the record starts at D-14; H(2016); 251 at m | 4 |
| N14 | a market input with a coin unseen (N7) | BTC and ETH; H(2016); ETH's trades stop; 251 BTC at m | S12: 4 from BTC alone, n 2,016; S08 for ETH empty TRADES_HOLE, stale |
| N15 | an input that arrives after e (N8) | H(2016); a 700-dollar row at D-1 00:00:30 received 61 s late; 251 at -20; 500 at -10 received +30 | 4: n stays 2,016 and the value stays 251 |

**LEVELS's own cases:**

| Case | Edge | Planted | Expected |
|---|---|---|---|
| E1 | a changed file | H(2016); BTC's USDT file of D-1 changed after the list | every setting REFUSED, nothing written |
| E2 | at cut 1, just above | H(2016) long and short; long 175, short 176 at m | long 2, short 3 (S05, S06, S08, S09, S12, S13) |
| E3 | at the middle, just above | the same; long 250, short 251 | long 3, short 4: fifth 4 starts above the middle |
| E4 | at cut 3, just above | the same; long 325, short 326 | long 4, short 5 |
| E5 | cuts on order values | H(2017); 200 at m | 3; cuts 100, 200, 300 (h = 504, 1,008, 1,512) |
| E6 | a cut between two values, every digit | 2,016 rows of 10 and 11 dollars in turn; 11 at m | 4; cuts 10, 10.5, 11 |
| E7 | no non-zero value | no history row; 100 at m | empty FEW_VALUES; n 0, n_zero 20,160; beside: empty FEW_VALUES |
| E8 | empty points left out | H(2016); BTC's USDT file of D-10 missing; 251 at m | 4; n_empty 1,441 (D-10 and D-9 00:00), n_zero 16,703, cuts unchanged |
| E9 | D outside its own scale | H(2015); 720 rows of 100 on D before m | empty FEW_VALUES; n 2,015 |
| E10 | each coin its own scale | BTC and ETH; H(2016) and ETH's 2,016 rows of 1,000 to 4,000; 300 on each at m; the coin ETH | ETH S08: 2 (middle 2,500); S12: 2 (cuts 1,925, 2,750, 3,575 from 1,100 to 4,400) |
| E11 | every second, 5 s | 404 long and 404 short rows as H; long 251, short 175 at -2 | S01 4, S02 2; n 2,020 seconds, cuts 175, 250, 325, n_zero 1,207,580 |
| E12 | every second, 30 s | 68 long and 68 short rows as H; long 326, short 250 at -10 | S03 5, S04 3; n 2,040 |
| E13 | every second, S07 | 15 rows of 1,000 from D-5, 15 of 3,000 from D-4; 3,000 at -100 | 4; n 2,940, cuts 1,000, 2,000, 3,000 |
| E14 | a flag passes on | H(2016); the same 150-dollar row twice | 4, flagged DUPLICATE_ROW:BTC |
| E15 | flags on a 0; USDC only | USDC expected, its file of D missing; no trades file on D-1 | S08 and S12: 1, flagged NO_RATE_BASE:BTC and USDC_MISSING:BTC; S10 and S11 empty NO_FILE |
| E16 | a bad row's flag on the market | BTC and ETH; BTC a row of unknown side | S12: 1 (ETH), flagged BAD_INPUT:BTC; S08 empty BAD_INPUT |
| E17 | a fire exactly at a minute end | H(2016); 251 at -30; a fire at m | S08 and S05: 4; beside: 4 |
| E18 | one market fifth whatever the coin | BTC and ETH; H(2016); 251 BTC at -30; a fire at +30, asked for ETH | S12: 4, beside the window ending at the fire: 1; the same for BTC |
| E19 | a full day | a whole day | 1,440 fifths per coin and the market |
| E20 | a signed input (planted values) | values -100, 200, -300, 400 in turn, 2,016 of them; -251 at m | -4; cuts 175, 250, 325 from the sizes |
| E21 | signed, at a cut | the same; -175 at m | -2 |
| E22 | decimal values (planted values) | 0.25, 0.5, 0.75, 1 in turn, 2,016 of them; 0.625 at m | 3; cuts 0.4375, 0.625, 0.8125 |


**Edition 3's cases: the windows (rules 1, 2) and min_count_off (rule 8), through a planted input producer (LEVELS's own rules; A1 has no say in them):**

| Case | Edge | Planted | Expected |
|---|---|---|---|
| E23 | the first day of each window is in | B(2,016) and X(d) for d = D-7, D-14, D-30, D-60, D-90, D-200; 251 at m | A1.S08: 3; n 2,018 (w14); beside n 2,017 (w7), 2,019 (w30), 2,020 (w60), 2,021 (w90), 2,022 (w200) |
| E24 | the day before each window is out | B(2,016) and X(d) for d = D-8, D-15, D-31, D-61, D-91, D-201; 251 at m | 3 (n 2,017: cuts 200, 300, 400); beside w7: 4 (n 2,016: cuts 175, 250, 325), n 2,018 (w30), 2,019 (w60), 2,020 (w90), 2,021 (w200); X(D-201) is in no window |
| E25 | the record starts at D-7 | B(2,016); first D-7; 251 at m | empty NOT_FILLED; beside w7: 4, n 2,016 |
| E26 | the record starts at D-6 | the same, first D-6 | empty NOT_FILLED; w7 empty NOT_FILLED |
| E27 | the record starts at D-30 | B(2,016); first D-30; 251 at m | 4; w30: 4; w60 empty NOT_FILLED |
| E28 | the record starts at D-29 | the same, first D-29 | 4; w30 empty NOT_FILLED |
| E29 | the record starts at D-60 | first D-60 | 4; w60: 4; w90 empty NOT_FILLED |
| E30 | the record starts at D-59 | first D-59 | 4; w60 empty NOT_FILLED |
| E31 | the record starts at D-90 | first D-90 | 4; w90: 4; w200 empty NOT_FILLED |
| E32 | the record starts at D-89 | first D-89 | 4; w90 empty NOT_FILLED |
| E33 | the record starts at D-200 | first D-200 | 4; w200: 4 |
| E34 | the record starts at D-199 | first D-199 | 4; w200 empty NOT_FILLED |
| E35 | min_count_off exactly at 100 | B(100); 251 at m | A1.S08 empty FEW_VALUES (n 100 under 2,016); beside min_count_off: 4 (cuts 175, 250, 325); few_off: 4 |
| E36 | min_count_off just under | B(99); 251 at m | empty FEW_VALUES; min_count_off empty FEW_VALUES; few_off: 4 (cuts 150, 200, 300) |

**Edition 3's cases: the fires base (rules 3, 6, 16 to 21), the 44 E1 settings; values from a planted input producer unless said:**

| Case | Edge | Planted | Expected |
|---|---|---|---|
| E37 | the value: the replayed EXHAUSTION triggers | F(100); 3 at m | every E1 setting: 4 (n 100, cuts 1.75, 2.5, 3.25); every replayed trigger: 4; the positions: empty FEW_VALUES (none); w7 4 (n 100), w30 4; w60, w90, w200 empty NOT_FILLED (the lists cover D-35 to D) |
| E38 | IGNITION rows are no fire of the value | 100 replayed IGNITION triggers as F; 3 at m | empty FEW_VALUES (n 0); every replayed trigger: 4; positions: empty FEW_VALUES |
| E39 | the positions | 100 positions as F (one SL3_2h card each, resolved 60 s after t); 3 at m | empty FEW_VALUES; positions: 4; every replayed trigger: empty FEW_VALUES |
| E40 | min_count 100, just under | F(99); 3 at m | empty FEW_VALUES (n 99); few_off: 4 (cuts 1.5, 2, 3) |
| E41 | bad and repeated rows are no fire | F(100), each row written twice (the second repeats its fid); 5 bad replayed triggers (dir X) and 5 bad positions (resolved before t) on D-4 at values 4; 100 positions as F; 3 at m | 4 with n 100 (counted, the repeats give n 200 and the bad rows 105: fifth 3); positions: 4 (with the bad ones: 3); every replayed trigger: 4 |
| E42 | two fires in one second | 50 triggers of BTC and 50 of ETH at the same 50 seconds of D-3, values 1, 2, 3, 4 in turn; 3 at m | 4: one point per fire, n 100 (one per second: n 50, FEW_VALUES); cuts 1, 2, 3 |
| E43 | a position's second | 100 positions at t = D-3 00:00:30.4 + 60 j; the values at the whole seconds 00:00:30 + 60 j; 3 at m | positions: 4 (the fire's second is the whole second t falls in) |
| E44 | known by D 00:00 | 102 positions on D-1 from 21:58:20, one a second, each resolved 7,200 s after t (the last two at D 00:00 and 00:00:01); values 1, 2, 3, 4 in turn; 1.1 at m | positions: 3 (101 known: cuts 1, 2, 3; with the late one, cut 1 is 1.25 and 1.1 is fifth 2; without the one at D 00:00, the cuts are 1.75, 2.5, 3.25 and 1.1 is fifth 2) |
| E45 | the replay list misses a day | F(100); no FIRES file of D-10 | empty NOT_FILLED (n empty NOT_FILLED); every replayed trigger: empty NOT_FILLED; w7: 4; positions: empty FEW_VALUES |
| E46 | the positions miss a file | 100 positions as F; no rows_<D-5>.jsonl | positions: empty NOT_FILLED (D-6 and D-5 not complete); the value: empty FEW_VALUES |
| E47 | no none value, a negative value | 200 replayed EXHAUSTION triggers on D-3, one a minute; values -2, 4 in turn at every other one, 0 at the others; -3 at m | the 40 settings with no none value: -5 (n 200 with the 100 zeros, cuts 0, 1, 2.5); E1.tide_60s (none value 0): -3 (n 100, cuts 2, 3, 4) |
| E48 | no none value, a 0 at m | the same; 0 at m | no none value: 2 (0 is at most cut 1, 0); none value 0 (tide_60s, cofire_5m): 1 |
| E49 | empty values at fires left out | 110 triggers on D-3, the first 10 with an empty value (NO_FILE), the others 1, 2, 3, 4 in turn; 3 at m | 4: n 100, n_empty 10 |
| E50 | the read at a fire | F(100); 1 at m; 3 at m + 30 s; a fire at +30 | 4: the value at the fire's second (1 at m would be fifth 2) |
| E51 | a changed fire list file | F(100); FIRES_<D-3>.tsv changed after its index row | every fires-base setting REFUSED |
| E52 | the count through A1 and A2 | roster BTC, ETH; 100 BTC long rows of 100 dollars on D-3, one a minute from 00:00:30; F(100) at their seconds; BTC and ETH long rows of 100 dollars at -10 | E1.long_liq_coins_30s: 5 (2 coins at m; the 100 fires each count 1: cuts 1, 1, 1); E1.short_liq_coins_30s: 1 (0 at every fire, n 0) |

## 5. Test cases (run 4 and 5 Oct 2026)

| Test | What runs | Passes when | Result |
|---|---|---|---|
| T1 Edge cases | each case planted as real files under ${DATA_DRIVE}/judge_scratch/levels_v2/plants_T1_g1 to g6 (an A1 plant: Tardis files of D-17 to D with plant_A1_v1.py's writers; the fire lists as rows_<d>.jsonl, FIRES_<d>.tsv and the chain's index; vals, fval and fempty through a planted input producer), read through prod_LEVELS_v2: day() at m, at() at a fire (code/prove_LEVELS_v2.py) | every setting the case is about gives its exact fifth, flags, stamps and the cuts, counts and variants it states; a changed file is REFUSED | PASS: 67 cases in 6 runs (3 workers, the VM): the 32 planted-value cases in 6.1 s, the 35 A1 cases in 29.6, 37.0, 36.5, 26.6 and 58.4 s; F4 held at every fire |
| Breaks | one rule changed in memory (prove_LEVELS_v2.py --break) on the 32 planted-value cases and the A1 cases it touches | every break fails | at_cut_upper: 12 failures (8 cases); days_13: 5 (E23, N10); min_count_off: 101 (25 cases); empty_as_zero: 5 (E8, E49); window_start: 145 (30 cases); filled_by_14: 16 (8 cases); known_lt: 1 (E44); bad_kept: 5 (E41); per_second: 5 (E42); none_as_zero: 47 (E47, E48) |
| T2 Two readings | each case through the independent reading code/oracle_LEVELS_v2.py (written from this card; A1's values from oracle_A1_v1.py), checked by edges_check_v14.py --card | it equals the hand answer | SELFTEST: ALL EXPECTATIONS HOLD; EDGES LEVELS: 67 cases, 57 settings: PASS |
| T3 Real days | D = 20260917 on the runner (job 5023, t3_v2.py on the scratch disk): A1's caches afresh; A1.S12 and A1.S08 over the six windows and min_count_off; A1.S01 to S04 and S07 over 7 and 14 days; the two A2 counts at the fires over 7, 14, 30 days and the two lists beside; each against a recompute written apart (the cache files and the fire list packs read with numpy, A2's count recomputed, numpy percentile and searchsorted) | every value equal; every difference explained | A1's day of 16 Sep afresh, every second of BTC and ATOM, BTC at 1,809 fire seconds: EQUAL to the cache. Minute ends: 342 cut rows and 492,480 fifths EQUAL; every second: 720 cut rows and 691,200 fifths EQUAL; fires base: 10 cut rows and 14,400 fifths EQUAL. No difference. The 14-day value of S12 and S08 is edition 2's (fifth 4 of S12 starts above 2,044 dollars; the 1,618 of CARD_A1 line 31 explained there) |
| T4 Stamps and empties | every row of the three timed day() calls through stamp_rows | the 8 stamps filled; known_at never after as_of; no empty without a reason; the stamper refuses a value beside a reason and a known_at after as_of | PASS: 4,752,564 stamps |
| T5 Same bytes | each day() call twice | identical hash | 4ce56a9a1b02fded (8 minute-end settings), 24de045d526605bb (5 every-second), a18da14d5521c098 (2 fires base), each twice: SAME BYTES |
| T6 Levels | from T3 and mc_counts_1.tsv | the scale of every setting with a value, each window and list, and the counts for min_count, written into part 1 | written (part 1); OPEN I put to the owner |

Timing (the runner, from the cache, 17 Sep): the 8 minute-end settings over the six windows 2.1 s, 3,349,224 rows (28.0 s the first time, while A1's 200 day summaries were made and kept); the 5 every-second settings over 7 and 14 days 2.4 s, 1,386,000 rows; the 2 fires-base settings over 7, 14 and 30 days 5.8 s, 17,340 rows. In the VM: S12 and S08 over 14 and 7 days 3.4 s, 281,532 rows. The inputs were filled once by job 5005 on the runner (12 workers, 2,748 s): 10,067 reader packs, A1's day of 201 days (1 Mar to 17 Sep), 2,128 coin-days of A1's values at every second and at the fire seconds.

Not run on real days: the windows of 30 days and more of the every-second settings and of 60 days and more of the fires base (their inputs were not filled; the rules are proven on planted cases), and the 42 E1 settings with no value yet. at() of a fires-base setting takes e as the fire's whole second named by the caller; a non-whole e is not floored by the producer (A2's own at() refuses one); no case plants one.
