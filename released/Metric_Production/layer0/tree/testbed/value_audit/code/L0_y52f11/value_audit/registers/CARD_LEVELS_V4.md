# LEVELS: the card (edition 4)

Producer SHARED-LEVELS of registers/PRODUCER_REGISTRY_V4.tsv, P = LEVELS. Status: edition 3 of the producer, code/prod_LEVELS_v3.py (c7024e0cf9da13c5), registers/SETTINGS_LEVELS_V3.tsv (1e283828e43a424f), built on edition 2 (prod_LEVELS_v2.py f881596d6423fce3: every rule and case of CARD_LEVELS_V3.md stands unless named here) with the owner's ruling of 5 Oct 2026 04:40 UTC and his goals of 05:27 UTC; run on real days on the runner for the settings whose fill is done (part 5). The JUDGE lane, 5 Oct 2026 05:34 to 06:4x UTC, PAPER F258.

Edition 4 of the card = edition 3 with:
1. **The fires (the owner, 5 Oct 2026 04:40 and 05:27 UTC, above OPEN H of edition 3).** The fires of a fires base are the engine's recorded CUSUM EXHAUSTION triggers: the engine list of code/prod_reader_fire_list_v1.py (raw VA/db/data_storage/layer2_fires_<D>.jsonl), mode EXHAUSTION, trigger_type CUSUM, CUSUM_W30 or CUSUM_W40 (the windows base, W30, W40), every window tagged. 17 Sep: 213 rows (SOURCE_SPEC_fire_list_V2 F1, F8), measured here on 184 distinct seconds (base 99, w30 65, w40 49). The replay is never read: edition 3's 'replay_exh' and 'replay_all' are gone; the replay EXHAUSTION fires of the 50 coins come later as a second list, tagged REPLAY, never mixed with the engine's (the fire list is an argument of the fill and of Fires, so it needs no new edition of the rules). Beside, switched off: 'engine_exh_base', the base window only (the base card's base-stream fires are a filter of the same list). The positions beside are not filled in this edition (OPEN N).
2. **The input's value at a fire is the fill's** (rules 11, 18): fill_LV3_v2.py on the runner computes the input producer's own at(e) at every engine fire second of a day and keeps one file per (producer, day) on the SSD, judge_scratch/levels_v3/cache/<P>_<key>/<D>.pkl.gz, key = the sha16 of the producer's files (name@sha16, KEY.txt beside): A2 392e71a6b13bf320, C5 dfa0576b33f64fa0, B1 4800e25054db893e, E1 07ec954df796d2a3. A2: A2's count() and count_row() over A1's coin rows at the second (edition 2's A1Source.fire_values, A2's at() function); C5: at(e, c1=C1's rows at the union of the day's at() points), C5's own argument; B1 and E1: one pass a day through their own _run and market rows at the points at(e) uses. Each day's file holds a check of two fires against the producer's plain at(e).
3. **Rule 19b (new): a point is in D's scale only when the fire and its value are both known by D 00:00** (the fire at its t, the value at its known_at); a value known after D 00:00 enters the days after D (the case of a fire whose producer value is known only after the fire; on real days every fire-second value is known by its second, so 19b removes none: part 5).
4. **Rule 20 (edition 4): the engine list covers day d when its file is there.** The engine files start 4 Jul 2026 and 5 Jul is missing: a fires-base window reaching before 4 Jul or holding 5 Jul is empty NOT_FILLED (28 Jul's 30 days, 28 Jun to 27 Jul, are NOT_FILLED). A day whose fill is missing, or lacks a fire second of the list, is NOT_FILLED the same way (not in the record). 16 Sep: the engine list is silent until 10:50:27 (F6), an outage, not a quiet market: the day counts as covered and the fires it has are used (OPEN M).
5. **fires_day(D), a new call**: the cuts and counts of D (one row each, MARKET, as_of D 00:00) and the fifth at every engine fire of D, one row per fire in the list's order (two fires in one second are two rows), with the variants beside ('.w7_off', '.w30_off', '.engine_exh_base_off', '.few_off'), and the fire tags (second, coin, window, t, known_at) beside. day() and at() as edition 2 (at(e) of a fires-base setting reads the fill at e when e is a fire second, else the producer's own at(e)).
6. **The settings** (SETTINGS_LEVELS_V3.tsv, 57 rows): each E1 row names its input producer and setting, mapped through E1_MEASURES_V2.tsv and the producers' SETTINGS old_names; fire_list 'engine_exh', fire_list_off 'engine_exh_base'; the 13 A1 rows unchanged.

Sources: the owner's rulings of 5 Oct 2026 04:40 and 05:27 UTC; registers/SOURCE_SPEC_fire_list_V2.md (F1, F6, F7, F8); CARD_LEVELS_V3.md; SETTINGS_LEVELS_V2.tsv; testbed/e1_market_weather/E1_MEASURES_V2.tsv and E1_LABELS_V2.tsv (column inputs); SETTINGS_B1_V1, C4_V1, C5_V2, C6_V1, D2_V1, D3_V1, D4_V1, E1_V1, E3_V1, A4_V2, Y3_V1 (old_names). Old cuts and old code are never a source.

## 1. The 44 fires-base settings: their input, and where each stands (5 Oct 2026 06:1x UTC)

Start order (the owner's): the inputs the waiting word families read (E1_LABELS_V2 column inputs): POSITIONING funding_z; FLOW taker, whale_net; STRETCH pos_6h; REGIME disp_15m; BOOKS depth_thin_z; WHY-DRIVER disp_15m, depth (and A1.S12, S13 at the minute ends, edition 2); WHY-SCOPE disp_15m.

| Measure (E1) | Input | Read by | Fill (engine fires, 46 days: 3 to 17 Sep, 14 to 28 Jul, 18 Aug to 2 Sep) |
|---|---|---|---|
| long_liq_coins_30s, short_liq_coins_30s | A2 S01, S02 | (no family yet) | DONE, job 5103 (46 days in 366 s, 12 workers); T3 EQUAL (part 5) |
| funding_z | E1 S07 | POSITIONING | running, job 5106 |
| taker, whale_net; taker_drift, taker_shift, whale_net_1000t, whale_flow | B1 S12, S15; S13, S14, S16, S17 | FLOW (taker, whale_net) | running, job 5118 (5105 stopped: its neighbour days built one trades pack at once) |
| disp_15m; breadth_5m, one_sided_15m, rotation, d_up_share_30m, tide_60s | C5 S02; S01, S04, S07, S08, S09 | REGIME, WHY-DRIVER, WHY-SCOPE (disp_15m) | running, job 5104 |
| pos_6h; vel, accel, accel_z, stretch_z, run_min | C6 S05; S01, S02, S03, S04, S06 | STRETCH (pos_6h) | not filled: C6's at(e) reads every roster coin's book_ticker for S08 at each call; needs a one-pass fill like B1's (next) |
| depth, depth_thin_z | D3 S16, S17 | WHY-DRIVER (depth), BOOKS (depth_thin_z) | not filled: book_snapshot_25 of every coin per at(e); needs a one-pass fill (next) |
| er_30m, er_2h, volx, dvol | C4 S06, S07, S10, S11 | | not filled |
| spread, spread_z | D2 S04, S05 | | not filled |
| book_imbalance | D4 S12 | | not filled |
| basis_vel_60s, basis_vel_300s | E3 S02, S03 | | not filled |
| wave_now | A4 S06 | | not filled |
| cofire_5m | Y3 S05 | | not filled (Y3's rows are per fire: a fires base on fires) |
| long_liq_z, short_liq_z | A2 S03, S04 | | no value: A2 v1 re-runs A1 inside (edition 3's note stands) |
| breadth_5m_bar, up_share_15m, up_share_15m_b, min_since_wave_cached, cluster_30m, cluster_60m, cluster_excess_30m, cluster_excess_60m | none yet | | none yet: no passed producer names them in its old_names (the 4 cluster measures wait for the JUDGE: CARD_C5_V3 O1) |

The scale is "filled by the test run (T6)": the cuts measured are in part 5.

## 4. Edge cases of edition 4 (written; not yet planted: oracle_LEVELS_v3 and prove_LEVELS_v3 are the next part)

Day D = 21 Aug 2026; m = 12:00. G(n) is n engine CUSUM EXHAUSTION rows on D-3 (trigger_type CUSUM, mode EXHAUSTION), one a minute from 00:00:30.25, values 1, 2, 3, 4 in turn at their whole seconds from a planted input producer (cuts 1.75, 2.5, 3.25 when n = 100). The engine files are planted for D-35 to D unless one is left out.

| Case | Edge | Planted | Expected |
|---|---|---|---|
| E53 | the value: the engine EXHAUSTION list, every window | G(40) as CUSUM, G(30) as CUSUM_W30, G(30) as CUSUM_W40 at the same minutes plus 10 s; 3 at m | 4 (n 100, cuts 1, 2, 3); engine_exh_base_off: empty FEW_VALUES (n 40) |
| E54 | IGNITION rows and the V2 types are no fire | G(100) as CUSUM IGNITION and 100 rows of a V2 type, mode EXHAUSTION; 3 at m | empty FEW_VALUES (n 0) |
| E55 | a fire whose input is empty | G(110), the first 10 with an empty value (NO_FILE); 3 at m | 4: n 100, n_empty 10 |
| E56 | two fires in one second | 50 rows of BTC and 50 of ETH at the same 50 seconds, values 1, 2, 3, 4 in turn; 3 at m | 4: n 100 (one point per fire), cuts 1, 2, 3 |
| E57 | a fire at a window's edge | G(99) on D-14 and one more row at D-15 23:59:59.99 (value 4) and one at D-14 00:00:00.00 (value 4); 3 at m | 4: n 100, cuts 1.75, 2.5, 3.25 (the D-14 00:00:00 row is in, the D-15 row out; with the D-15 row: n 101, cuts 2, 3, 4, fifth 3; without the D-14 row: n 99, FEW_VALUES) |
| E58 | a fire whose producer value is known only after the fire | G(100); one more fire at D-1 23:59:59 whose value, 4, is known at D 00:00:01; 3 at m | 4 with n 100, cuts 1.75, 2.5, 3.25 (rule 19b: the late value is in no point of D's scale; counted, n 101, cuts 2, 3, 4 and fifth 3) |
| E59 | the engine file of a day missing | G(100); no layer2_fires file of D-10 | empty NOT_FILLED; w7: 4 |

## 5. Test cases (run 5 Oct 2026)

| Test | What runs | Result |
|---|---|---|
| T3 Real days | runner job 5126 (t3_LV3_v1.py 253e88b4abcd4332): prod_LEVELS_v3.fires_day on 20260917 and 20260728 for E1.long_liq_coins_30s and E1.short_liq_coins_30s (A2's counts at the engine fires) over 7, 14, 30 days and the base window beside, against a recompute written apart (the engine packs read with numpy, the fill files with gzip and pickle, numpy.percentile linear, searchsorted side left) | EQUAL: 96 cut rows and 3,016 fifths, 0 differences (17 Sep: 213 fires; 28 Jul: 164 fires) |
| Breaks | three rules changed in memory, fires_day in one process (no pool), on 17 Sep | exhaustion_off (Fires.tags without the mode test): 1,732 differences, caught; whole_second_off (t kept to the microsecond): 1,752, caught; at_cut_upper (a value at cut 1 or 2 goes up): 213, caught |
| T4 Stamps | stamp_rows on every row of 17 Sep | 2,178 stamps; no refusal |
| T5 Same bytes | fires_day of 17 Sep twice | 6eacc8e306b3649f twice: SAME BYTES |
| Timing | fires_day, the two A2 settings, 3 windows and the base list | 17 Sep 2.2 s (213 fires, 58 names, 2,178 rows); 28 Jul 22.3 s the first time (164 fires, 1,688 rows); the VM 1.5 to 4.8 s |
| T1, T2 | the planted cases E53 to E59 through oracle_LEVELS_v3 and prove_LEVELS_v3 | NOT RUN: the oracle and the prover of edition 3 are not written yet (edition 2's E37 to E52 plant the replay lists, which edition 3 never reads: they must be re-planted as engine rows) |

**The scale measured (T6), A2's counts at the engine EXHAUSTION fires** (cuts, n non-zero, n_zero; n_empty 0 unless said):

| Setting | D | 14 days (the value) | 7 days | 30 days | base window only (14) |
|---|---|---|---|---|---|
| long_liq_coins_30s | 17 Sep | 2, 6, 21; 1,964; 1,451 | 2, 8, 26; 955; 647 | 2, 7, 24; 3,722; 2,426 | 2, 5, 20; 793; 624 |
| short_liq_coins_30s | 17 Sep | 1, 3, 9; 2,104; 1,311 | 2, 4, 14; 974; 628 | 2, 4, 11; 3,911; 2,237 | 1, 3, 10; 862; 555 |
| long_liq_coins_30s | 28 Jul | 1, 4, 14; 1,356; 1,077 | 1, 6, 20; 688; 489 | NOT_FILLED (28 Jun to 3 Jul have no engine file) | 1, 3, 15; 560; 496 |
| short_liq_coins_30s | 28 Jul | 1, 3, 7; 1,367; 1,066 | 1, 2, 4; 600; 577 | NOT_FILLED | 1, 2, 6; 585; 471 |

- The fifths of 17 Sep's 213 fires (the value): long 1: 136, 2: 47, 3: 19, 4: 11; short 1: 44, 2: 35, 3: 37, 4: 57, 5: 40. 28 Jul's 164 fires: long 1: 65, 2: 15, 3: 21, 4: 12, 5: 39, and 12 empty with A1's reasons (ALL_COINS_EMPTY 7, TRADES_HOLE 5: the Tardis outage of 28 Jul, carried, never 0).
- The 14 days before 17 Sep hold 3,415 engine EXHAUSTION fires (1,964 + 1,451); the 30 days 6,148.

**Open choices**, the recommended first, with the ruling applied:
- OPEN H (edition 3) is ruled by the owner (5 Oct 2026 04:40 and 05:27 UTC): the engine's recorded CUSUM EXHAUSTION list, every window tagged; the replay later as a separate list, tagged REPLAY, never mixed. Applied.
- OPEN M, a day with an engine outage (16 Sep: silent until 10:50:27, F6): A. the day counts as covered and its fires are used (the scale is of the values at the fires that happened; the outage loses fires, it does not make the market quiet); B. a window holding it is NOT_FILLED (17 Sep would have no 7, 14 or 30 day scale). Recommended A; applied A; B not built.
- OPEN N, the positions beside: A. not filled in this edition (the fill reads the engine seconds only); B. fill the positions' IDENTITY seconds too. Applied A: the positions are switched off, not computed; B is one more argument of the fill.
- OPEN I (min_count for the coins) as edition 3: put to the owner, not ruled.

**Not done in this slot** (the JUDGE lane, 06:3x UTC): the fills of E1 (job 5106), C5 (5104) and B1 (5118) were running at 06:16 UTC with no day finished: they build the stream packs of 46 days from the raw files first (E1 the derivative tickers of 21 days before each day for funding_z; C5 the book_ticker of every coin through C1; B1 the trades), on the SSD under levels_v3/packs; their fifths come from the same call (fires_day) once their days are in, and t3_LV3_v1.py checks them with the setting names as its argument. C6, D3, C4, D2, D4, E3, A4 and Y3 are not filled (C6 and D3 need a one-pass fill a day like B1's: their at(e) reads every coin's book per call). The planted cases E53 to E59 wait for oracle_LEVELS_v3 and prove_LEVELS_v3.

Files: code/prod_LEVELS_v3.py c7024e0cf9da13c5; registers/SETTINGS_LEVELS_V3.tsv 1e283828e43a424f; the SSD (judge_scratch/levels_v3): fill_LV3_v2.py b12f3e35bf9caaf4 (fill_LV3_v1.py, without B1's and E1's one pass, was never run), t3_LV3_v1.py 253e88b4abcd4332, cache/<P>_<key>/<D>.pkl.gz, fl_packs/engine (46 days), JOB5103.log, JOB5126.log.
