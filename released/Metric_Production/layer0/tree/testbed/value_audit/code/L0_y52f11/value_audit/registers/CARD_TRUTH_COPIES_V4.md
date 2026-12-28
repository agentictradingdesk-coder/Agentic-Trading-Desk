# TRUTH_COPIES (cf.*): the card (edition 4)

Edition 4 = edition 3 (ebb6b54adb8df5a8) with the test results in part 5, and two facts found in the test step: COIN_C1B passed its tests at 05:42 UTC (registers/CARD_COIN_C1B_V2.md: T1, T2, T3 EQUAL, T4, T5), before this producer was built (06:05 UTC), so its 16 copies are made from its rows (rule 10 as written: copied when its rows are passed; the state column NO_INPUT of S04 to S19 in SETTINGS_TRUTH_COPIES_V1.tsv, written at 05:47 UTC from CARD_COIN_C1B_V1, is outdated and not read by the code); and OPEN-3 measured on 17 Sep (part 3). No rule, case or answer changed.

Edition 3 = edition 2 (5ff5d6221979bd46) plus case E28 (a V2 type row marked EXHAUSTION: the trigger_type half of rule 2 alone; the break cusum_filter_off was caught by no case of edition 2) and its data file EDGES_TRUTH_COPIES_V2.tsv. Nothing else changed.

Edition 2 = edition 1 (7271a7b744f445f1) with OFF_ROSTER named as the reason of the variant V-ANY only (the value under rule A is never OFF_ROSTER: its first fire is a roster coin), found by edges_check_v14 EG6. Nothing else changed.

Producer TRUTH_COPIES: 71 metrics in 71 settings, class truth, family "coin column at the fire (a copy)" of registers/REST_CLASSES_V1.tsv (e4721f099c15a968), names cf.<metric>_f. Status: defined, built and tested in one run (the JUDGE lane, agent TC, 5 Oct 2026, PAPER F258). Built on the COIN producers that passed tonight: COIN_C1 (code/prod_COIN_C1_v1.py, CARD_COIN_C1_V2), COIN_C2 (prod_COIN_C2_v1, CARD_COIN_C2_V2), COIN_C3 (prod_COIN_C3_v1, CARD_COIN_C3_V2), COIN_C10 (prod_COIN_C10_v1, CARD_COIN_C10_V2); COIN_C1B (m1_dial, 16 metrics) passed at 05:42 UTC (CARD_COIN_C1B_V2.md): copied from its rows; COIN_C5 (9 metrics) has no engine list: its copies are empty NO_INPUT; EF.ef_rs_coin_state has no producer (L0-NO-PRODUCER): empty NO_INPUT. The fires: the owner's ruling of 5 Oct 2026, 04:40 and 05:27 UTC: the engine's recorded CUSUM EXHAUSTION triggers, every window, an argument of the producer; the replay EXHAUSTION list for 50 coins later as a second list tagged REPLAY, through the same code, never mixed with the engine's.

What the record says (a description, never a definition): testbed/e2/registers/TRUTH_MINUTES_V5.md (22f76c8a3d7b14bc) header: "71 coin-layer columns (cf.*) from COIN_FIRES_V1.tsv 22b0d5401a7fa222 joined by the same first pid", the first ROSTER fire of the minute; its minute key is the clock minute "YYYYMMDD HH:MM".

## 1. Purpose and meaning

**What it is.** For each minute of D that holds a fire, the coin columns of the minute's first fire: each one is the value a COIN producer gives for that fire's coin at that fire's moment, through that producer's own at(e), copied unchanged (value, empty reason, stale, flags, known_at).

**What it is used for.** The truth-minute table: which coin opened the minute and what its own coin layer said at that moment, beside the minute's market numbers (TRUTH_MINUTE) and the truth of that fire (TRUTH_PATH, TRUTH_GRADE, TRUTH_NET).

**How to read it.**
- A copy means exactly what the copied metric means: read its producer's card (0 against empty, high and low, thin) there. Nothing is recomputed here.
- It describes ONE fire: the minute's first fire of a roster coin. The other fires of the minute are not in it.
- A minute without a fire has no row. Empty NO_INPUT means the copied producer is not available today, never that the coin had nothing.
- The copy is known when the copied row was known (its known_at), at or before the fire: no hindsight is added by the copy.

**Who reads it.** Left out of this copy: which of our strategies and labels read these settings, and how. (The empty lines keep the line numbers that other documents name.)







**The five decisions.** None is answered here: the copies are context of the minute's first fire; each decision is answered by the copied producer's own card (COIN_C1 the dial, COIN_C2 the wave, COIN_C3 the strength, COIN_C10 the leader).

**The settings.** Each setting is one metric; the full table is registers/SETTINGS_TRUTH_COPIES_V1.tsv (setting, metric, input, input_setting, read, state).

| Settings | Metrics | Copied from | Read at the fire (rule 7) | State today |
|---|---|---|---|---|
| S01 to S03 | cf.c1_dial_2h_f, cf.c1_dial_15m_f, cf.c1_heat_f | COIN_C1 S01 to S03 | the row of the minute end m_r | copied |
| S04 to S19 | cf.c1_long_05dial_usd_f to cf.c1_short_3dial_share_f (16) | COIN_C1B S01 to S16 | the row of the minute end m_r | copied (passed 05:42 UTC; edition 3 said NO_INPUT) |
| S20 to S33 | cf.c2_liq_long_usd_f to cf.c2_short_oi_chg_usd_f (14) | COIN_C2 S01 to S14 | the row of the minute end m_r | copied |
| S34 to S55 | cf.c3_ret_5_f to cf.c3_rank_240_f (22) | COIN_C3 S01 to S22 | the row of the minute end m_r | copied |
| S56 to S64 | cf.c5_since_last_s_f to cf.c5_ungraded_own_n_f (9) | COIN_C5 S01, S03, S12 to S18 | the fire second | NO_INPUT (rule 10, OPEN-4) |
| S65 to S70 | cf.c10_secs_after_leader_f to cf.c10_leader_mae_pp_f (6) | COIN_C10 S03 to S08, kind engine | the row of the fire's fid | copied |
| S71 | cf.ef_rs_coin_state | EF.ef_rs_coin_state | none | NO_INPUT (no producer) |

**The scale and the limits.** Filled by the test run (T6): no measured number is written in step 1. The counts of 17 Sep are in part 5.

## 2. Inputs and outputs

**Inputs**, for a day D, each passed as an argument (inputs=); with inputs None the producer calls the reader and the producers itself:

| Input | Argument | From | Days |
|---|---|---|---|
| the fire list | 'FIRES': the reader's pack of D | code/prod_reader_fire_list_v1.py (bd163d9fe632c1b3) pack(kind, D), kind 'engine' (VA/db/data_storage/layer2_fires_<D>.jsonl); 'LIST' names it (ENGINE today, REPLAY later) | D |
| the roster | 'ROSTER': (path, sha16, [(coin, symbol)]) | prod_C13_v1.roster(D): knowledge/roster/ROSTER_<monday>.csv | the week of D |
| COIN_C1 rows | 'COIN_C1': {D: (rows, manifest)} | prod_COIN_C1_v1.day(D) | D |
| COIN_C2 rows | 'COIN_C2': {D: (rows, manifest)} | prod_COIN_C2_v1.day(D) | D |
| COIN_C3 rows | 'COIN_C3': {D: (rows, manifest)} | prod_COIN_C3_v1.day(D) | D |
| COIN_C10 rows | 'COIN_C10': {D: (rows, manifest)} | prod_COIN_C10_v1.day(D, 'engine') | D |
| COIN_C1B rows | 'COIN_C1B': {D: (rows, manifest)}, only when passed | prod_COIN_C1B_v1.day(D), once its card shows its tests passed | D |

**Outputs.** day(D): one row per minute of D that holds a fire on a roster coin, per setting, in minute order; first_fires(D, pack, roster) names the fire of each minute (minute, fid, coin, t, trigger_type, dir, window). at(e): the copy at the first roster fire of the minute holding e, at or before e. A row is (coin, as_of_us, value or None, known_at_us, stale, empty_reason, flags): coin and as_of are the fire's coin and t; value, known_at, stale, empty_reason and flags are the copied row's.

| Stamp | Content |
|---|---|
| producer | TRUTH_COPIES, the reader and the copied producers, each with sha16 |
| source | the manifests of the fire list, the roster and every copied producer's day |
| as_of | the fire's t (at(e) before the minute's first fire: e) |
| known_at | the copied row's known_at; an empty of its own: as_of |
| age_at_entry | at a fire: the fire second less as_of |
| max_staleness | 60 s (a minute-end copy is up to 60 s old at the fire) |
| stale | the copied row's; false for an empty of its own |
| empty_reason | none, the copied row's reason, or its own |

- Beside, switched off: '<S>.any_coin_off' (V-ANY): rule 5 without the roster (the minute's first fire of any coin; a coin off the roster gives every copy empty OFF_ROSTER).
- Empty reasons: NO_INPUT, NO_ROW, NO_FIRE, NO_FILE.
- The variant V-ANY adds one reason of its own: OFF_ROSTER (its first fire is a coin off the roster).
- Passed through unchanged: every reason and flag of the copied row (SHORT_WINDOW, BOOK_HOLE, NO_WAVE, NO_ROSTER and the others of the copied cards).
- Flags: none of its own.

## 3. Where the information comes from, and how it is processed

**Source.** The engine's trigger rows of D as the fire list reader packs them (SOURCE_SPEC_fire_list_V2.md: t in exact microseconds, coin, dir, mode, trigger_type, fid, the bad and dup marks; F1: 213 CUSUM EXHAUSTION rows on 17 Sep; F6: 16 Sep silent until 10:50:27; F7: BTC never fed). The copied rows are the COIN producers' own day rows of D.

**Processing.** Each line is a requirement; its ruling is in brackets.
1. The fire list is the reader's pack of D, passed as FIRES with its list name (ENGINE); without it the producer reads pack('engine', D) [owner 04:40 and 05:27 UTC: build and prove on the engine list first; the replay later through the same argument].
2. A fire is a row with mode EXHAUSTION and trigger_type CUSUM, CUSUM_W30 or CUSUM_W40 (every window; the window kept: base, W30, W40), neither bad nor repeated [owner 04:40; F2]. IGNITION and the V2 types are never fires here.
3. The minute of a fire is the UTC clock minute holding its t: [M, M + 60 s), M = t less (t mod 60 s); a fire exactly at M is in minute M [OPEN-2 A; the record's minute label].
4. A fire's coin is on the roster when the week's roster of D holds that coin name (base names: PEPE, SHIB) [A1 rule 14].
5. The minute's first fire: among the minute's fires on a roster coin, the smallest t; at an equal t, the first in the file's order [OPEN-1 A: the record's "first ROSTER fire"; OPEN-3 A]. Beside, switched off (V-ANY): the first fire of any coin; when its coin is off the roster, every copy is empty OFF_ROSTER.
6. A minute without a fire on a roster coin has no row in day(); at(e) in such a minute, or before the minute's first fire, is empty NO_FIRE [OPEN-5 A].
7. The copy at the fire (e = its t, microseconds, a non-whole second kept): COIN_C1, COIN_C1B, COIN_C2, COIN_C3 (minute-end settings: their at(e) gives the last full minute, C1 rule 12, C2 rule 20, C3 rule 14): the copied producer's day row of the fire's coin at m_r = e less ((e less 00:00 of D) mod 60 s), which is M; COIN_C10 (a fire producer, one row per fire keyed by its fid): its row of the fire's fid, kind engine.
8. A copy never changes the copied value, its reason, its stale or its flags; its known_at is the copied row's; its as_of is the fire's t [the JUDGE's brief].
9. The copied producer's rows hold no row of that coin at m_r (or of that fid): empty NO_ROW, not stale.
10. COIN_C1B is copied only when its rows are passed (its card shows no test result: not passed today); COIN_C5 reads the positions and the replay only (prod_Y1_v1.fires): no engine list; EF.ef_rs_coin_state has no producer: their copies are empty NO_INPUT, not stale [the JUDGE's brief; OPEN-4 A].
11. A day whose fire list has no file (the reader's has False): day() gives no row; at(e) is empty NO_FILE for every setting, not stale.
12. Only D's rows of each producer are read: m_r of a fire of D is a minute end of D (00:00 of D is D's first row).
13. No clock, no randomness, no file written: the same inputs give the same rows.

**Choices no record decides** (the recommended option first, applied):
- OPEN-1 Which fire of the minute. A: the first fire of a roster coin (the record's first ROSTER fire; an off-roster coin has no COIN rows). B: the first fire of any coin (beside, V-ANY).
- OPEN-2 The minute of a fire. A: the clock minute holding t, [M, M + 60 s) (the record's HH:MM label). B: the minute ending at or after t.
- OPEN-3 A tie at the first t. A: the file's order (the engine appends at the fire). B: the coin's name order (the fid order: TRUTH_MINUTE_V1 rule 8 takes the minute's first fire by t, then fid). Measured on 17 Sep: 11 of the 124 minutes have a first t shared by two roster coins; B picks another coin at 4 of them (UNI or LINK at 1789646399, WLD or DOGE at 1789647336, INJ or ETH at 1789653200, INJ or BCH at 1789653275). The two truth-minute producers should take one rule: the JUDGE rules.
- OPEN-4 COIN_C5 on the engine list. A: empty NO_INPUT until Y1 and COIN_C5 take the engine list (a new edition of each). B: COIN_C5 on the positions (the engine's cards) beside, switched off.
- OPEN-5 A minute without a fire. A: no row. B: 1,440 rows a day, NO_FIRE where no fire.

## 4. Edge cases

Each case is a small planted input and its exact answer (registers/EDGES_TRUTH_COPIES_V1.tsv; the plant grammar in code/oracle_TRUTH_COPIES_v1.py). D is 20260917, M is 12:00 unless the case says, the roster is ETH and SOL, XYZ is off the roster; times are seconds after M; known_at is in seconds from M. The copied rows are planted as the producers' day rows, the fire list as the reader's pack: the producer reads no file when its inputs are passed.

**Shared by every producer built on another producer (the input cases).** N3 has no case: the producer uses no floor. A repeated row has no case either: it repeats its first row's coin, second and fid, so it cannot change a copy (rule 2 keeps the reader's mark).

| Case | Edge | Planted | Expected |
|---|---|---|---|
| N1a | input empty NO_FILE | the copied row empty NO_FILE | empty NO_FILE |
| N1b | input empty TRADES_HOLE | the copied row empty TRADES_HOLE, stale | empty TRADES_HOLE, stale |
| N1c | input empty THIN_FEED | the copied row empty THIN_FEED, stale | empty THIN_FEED, stale |
| N1d | input empty BAD_INPUT | the copied row empty BAD_INPUT | empty BAD_INPUT |
| N1e | input empty ALL_COINS_EMPTY | the copied row empty ALL_COINS_EMPTY | empty ALL_COINS_EMPTY |
| N2 | input 0 | the copied value 0 | 0 |
| N4 | midnight | a fire at 00:00:30 of D; rows at 00:00 of D (7) and 23:59 of D-1 (8) | 7: the row of D at 00:00 |
| N5 | the read at a fire | a fire at M + 12.34 s | S34 0.5 (the row at M); S65 12.34 |
| N6 | too little history | the copied row empty SHORT_WINDOW | empty SHORT_WINDOW |
| N7 | a market input with a coin unseen | the copied x_med row flagged for SOL | -0.25, flagged BOOK_HOLE:SOL |
| N8 | a later fire leaves the copy | ETH at +10 s, SOL at +20 s, read at +25 s | 3: ETH, unchanged by SOL |

**TRUTH_COPIES's own cases.**

| Case | Edge | Planted | Expected |
|---|---|---|---|
| E1 | first by t | two roster fires, SOL at +10 s, ETH at +40 s | 6: SOL, the smallest t |
| E2 | off the roster first (rule A) | XYZ (off the roster) at +5 s, ETH at +20 s | 5 (ETH); V-ANY: empty OFF_ROSTER |
| E3 | a tie at the first t | SOL and ETH at +10 s, SOL first in the file | 6: SOL, the file order |
| E4 | IGNITION is not a fire | ETH IGNITION at +5 s, SOL EXHAUSTION at +30 s | 6: SOL |
| E5 | every CUSUM window | SOL CUSUM_W40 EXHAUSTION at +5 s, ETH CUSUM at +30 s | 6: SOL (W40 counts) |
| E6 | a V2 type is not a fire | ETH SWEEP at +5 s, SOL at +30 s | 6: SOL |
| E7 | a bad row is not a fire | ETH marked bad at +5 s, SOL at +30 s | 6: SOL |
| E9 | a fire exactly at M | ETH at M exactly; rows at M (5) and M - 60 s (4) | 5: the row at M (m_r = e) |
| E10 | a fire at the last microsecond | ETH at M + 59.999999 s; rows at M (5) and M + 60 s (9) | 5: the row at M |
| E11 | one row per fire minute | fires at +50 s and +70 s | 2 rows, one per minute |
| E12 | the fid picks the COIN_C10 row | SOL base and W30 at +10 s, C10 rows 1.5 and 2.5 | 1.5: the base fire, first in the file |
| E13 | known_at passes through | the copied row known 29.5 s before M | 5, known_at -29.5 |
| E14 | a stale reason passes through | the copied row empty BOOK_HOLE, stale | empty BOOK_HOLE, stale, known_at -31 |
| E15 | flags pass through | the copied row flagged | 1234, flagged USDC_MISSING:ETH |
| E16 | COIN_C1B not passed | no COIN_C1B rows passed | empty NO_INPUT, not stale |
| E17 | COIN_C5 has no engine list | every COIN_C5 copy | empty NO_INPUT |
| E18 | EF has no producer | EF.ef_rs_coin_state | empty NO_INPUT |
| E19 | no row of the coin | SOL fires; COIN_C1 holds only ETH | empty NO_ROW, known_at the fire |
| E20 | at(e) before the first fire | at M + 20 s, the fire at M + 30 s | empty NO_FIRE, as_of e |
| E21 | at(e) at the fire | at M + 30 s exactly | 5 |
| E22 | no fire list file | no layer2_fires file of D | empty NO_FILE |
| E23 | decimals unchanged | a 6-decimal value | -0.123457 |
| E24 | every setting | every copied producer holds the coin; value n in setting Sn | Sn = n where copied; NO_INPUT for COIN_C1B, COIN_C5, EF |
| E25 | COIN_C1B rows passed | COIN_C1B rows passed | 2500 |
| E26 | only an off-roster fire | XYZ alone in the minute | empty NO_FIRE; V-ANY: empty OFF_ROSTER |
| E27 | no COIN_C10 row of the fid | C10 holds only the second fire | empty NO_ROW |
| E28 | a V2 type marked EXHAUSTION is not a fire | ETH SWEEP with mode EXHAUSTION at +5 s, SOL at +30 s | 6: SOL |

## 5. Test cases (run in the test step)

| Test | What runs | Passes when |
|---|---|---|
| T1 Edge cases | each case planted as the producers' rows and the reader's pack (code/prove_TRUTH_COPIES_v1.py), run through code/prod_TRUTH_COPIES_v1.py: day() at m, at() at fire+<s> | every target gives its exact answer, flags, stated stamps and stated variant |
| T2 Two readings | each case through the independent reading code/oracle_TRUTH_COPIES_v1.py: edges_check_v14.py --producer TRUTH_COPIES --tag TRUTH_COPIES --card ../registers/CARD_TRUTH_COPIES_V1.md --selftest | ALL EXPECTATIONS HOLD and EDGES TRUTH_COPIES: ... PASS |
| Breaks | one rule changed in the producer's source, recompiled in the process that runs the cases (no pool) | each break fails |
| T3 Real day | 20260917 on the runner: the COIN producers' day rows computed once; every fire minute against a recompute written apart: the fires read from the raw layer2_fires_20260917.jsonl with json (not through the reader), the roster csv read directly, the copy looked up apart; and a sample of fires through each copied producer's own at(e) | every value equal; every difference explained to the row |
| T4 Stamps and empties | every value of T3 through stamp_rows | the 8 stamps filled; empty never 0; known_at never after as_of |
| T5 Same bytes | day() twice on the same inputs | the same hash |
| T6 Levels | from T3 | the counts written here (a copy has the copied producer's scale) |

**Results (the test run, 5 Oct 2026, 06:00 to 06:3x UTC; the JUDGE lane, agent TC).**

| Test | Result |
|---|---|
| T2 | edges_check_v14.py --producer TRUTH_COPIES --tag TRUTH_COPIES --card ../registers/CARD_TRUTH_COPIES_V3.md --selftest: the 8 planted faults each caught, SELFTEST: ALL EXPECTATIONS HOLD; EDGES TRUTH_COPIES: 38 cases, 71 settings: PASS (0.1 s). Edition 1 of the card failed EG6 once (OFF_ROSTER is the variant's reason only): edition 2 |
| T1 | python3 prove_TRUTH_COPIES_v1.py (code/, in memory, no pool): T1 TRUTH_COPIES: 38 cases (EDGES_TRUTH_COPIES_V2.tsv): PASS (first run; 37 cases of V1 also PASS) |
| Breaks | 9, each one line of the producer's source replaced and the module compiled anew in the one process that runs every case (no pool, so no worker can miss it): mode_filter_off caught (E4); cusum_filter_off caught (E28; with EDGES V1 it was caught by no case: E28 added); bad_dup_kept caught (E7); roster_rule_off caught (E2, E26); tie_last_in_file caught (E3, E12); next_minute_end caught (28 cases); known_at_of_fire caught (E1, E13, E14, N5); fid_last_row caught (E12, E27); fire_after_e_counts caught (E20) |
| T3 rows | job 5115 (717 s, MEM 12,000 MB): the copied producers' day rows of 20260917 once: COIN_C1 622,080 rows (C13 of 16 and 17 Sep inside, 138 s), COIN_C3 3,732,480, the roster ROSTER_20260914.csv (e7b5115f7fa2f868, 48 coins), COIN_C10 kind engine 42,930 (18 names, 2,385 fires each), COIN_C2 3,041,280 (its own inputs inside: 502 s) |
| T3 | job 5127 (t3_TC_v1.py 3eee57e4a2b48141): the raw layer2_fires_20260917.jsonl read with json: 213 EXHAUSTION CUSUM fires (99 base, 65 W30, 49 W40; 3,379 rows of other modes; 0 bad, 0 repeated), 141 minutes with a fire, 124 with a roster fire, 20 minutes whose first fire is off the roster (OP 8, STX 8, FET 6, ALGO 4, TIA 4 fires: off the roster of the week); every one of the 124 minutes x 71 settings and the 141 x 71 of V-ANY against the recompute apart: 18,815 equal, 0 differ: PASS |
| T4 | 18,815 rows through stamp_rows: 0 refused (the 8 stamps filled, empty never 0, known_at never after as_of): PASS |
| T5 | day() twice on the same inputs: 98e0d7ee59325273 and 98e0d7ee59325273: SAME, PASS |
| day() timed | 20260917: 18,815 rows, 142 names (71 and 71 beside), 124 fire minutes, 2.01 s on the inputs passed |
| T6 | the copies at the 124 minutes (the copied producers' own states, passed through): COIN_C1 372 of 372 values; COIN_C3 2,728 of 2,728 values; COIN_C2 280 values, 1,440 FEW_VALUES (45 of 48 coins have no floor: CARD_COIN_C2_V2 line 65), 16 NO_WAVE; COIN_C10 224 values, 450 LEADER (the minute's first fire is its own leader: CARD_COIN_C10_V2 rule 4), 40 OWN_COIN_LED, 30 NO_FILE; COIN_C5 1,116 and EF 124 NO_INPUT |
| T3 at(e) | the copies against each copied producer's OWN at(e) on the runner: job 5143 (t3at_TC_v2.py c4f1130daca2ab48): 3 fires (DOT_1789603821 CUSUM, CRV_1789652963 CUSUM, TAO_1789688022_w40 CUSUM_W40: the first fires of the day's first, middle and last fire minutes) through COIN_C1.at, COIN_C3.at and COIN_C10.at kind engine: 93 copies equal (value, known_at, stale, reason, flags), 0 differ: PASS (138 s); job 5144: the first of them through COIN_C2.at (its inputs computed inside, 531 s): 14 copies equal, 0 differ: PASS |
| T3 COIN_C1B | job 5129 (t3c1b_TC_v2.py 30e7bc7f0ad2d50f; edition 1 of the script was never run: COIN_C1B takes COIN_C1's rows bare): COIN_C1B.day(20260917) once (COIN_C1's rows of job 5115 passed, E2 inside), then TRUTH_COPIES.day with every input: S04 to S19 at the 124 fire minutes against the recompute apart: 1,984 equal (1,984 values, none empty), 0 differ: PASS; one fire (CRV_1789652963) through COIN_C1B.at(e): 16 copies, 0 differ: PASS (job 818 s) |
| Not tested | COIN_C5's 9 copies and EF's 1 are NO_INPUT by rule 10 (no engine list; no producer); with inputs None the producer computes COIN_C1, C2, C3, C10 itself but never COIN_C1B (its rows must be passed: edition 2 of the producer should call it) |
