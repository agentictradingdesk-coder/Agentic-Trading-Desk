# TRUTH_COPIES (cf.*): the card (edition 10)

**Edition 10 (the JUDGE, 7 Oct 2026 20:5xZ, PAPER F258; ARC silent, the JUDGE takes over; a card edition, the producer and its driver unchanged)** = CARD_TRUTH_COPIES_V9.md (85a72448f9539dc0) with ONE change, in the line 'Passed through unchanged': it names STALE_VALUE among the reasons of the copied rows (a copied value older than its stream's silence level, empty STALE_VALUE in the copied COIN producer's own row). Rule 5 and edition 9 already copy every reason of the copied row unchanged; the day check's HEALTH (EMPTY) wants each reason a part holds written in its card: 28 Jul r4 (the recording's gaps of 06:29 to 08:44) gave TRUTH_COPIES 10 empty STALE_VALUE copies on S04 to S19 and listed them (and COIN_C1B, whose copies they are).


**Edition 9 (ARC for the JUDGE, 7 Oct 2026, board spA, PLAN_v98 goal 11; FOR ARC 11:41:29Z: a driver edition, the producer unchanged)** = CARD_TRUTH_COPIES_V8.md (bbe3efaefc622115) with ONE change, where the copied rows come from: the driver edition 4 (work_ARC/speed/tc6/drive_db2_TRUTH_COPIES_anyday_v4.py 8bc6d7da7da67ed2) reads them from the version's BUILT PARTS of D (<{ROOT}>/<D>/<P>.tsv.gz of COIN_C1, COIN_C1B, COIN_C2, COIN_C3, COIN_C5, COIN_C10, the root the builder passes, as HEALTH 7 does), so the three preps that rebuilt those producers' whole day a second time (PREP_TCC1B, PREP_TCC1C3, PREP_TC4) leave the register (a row with status OUT each). The producer code/prod_TRUTH_COPIES_v5.py 952cf97439f0673e, every rule, setting, value and stamp, unchanged. Only the rows a fire of D asks for are kept (minute producers: (setting, coin, the fire's minute start); fid producers: (setting, fid), COIN_C5 keyed 'E:'+fid as rule 7 reads it; a part row of no engine fire, without a fid word, is never copied); a part row goes back to the day row day() copies: the value its text (the writer writes a text verbatim, so the text copied is the text written; '' is None), known_at an integer, stale '1', the empty reason ('' is None), the flags (fid producers: without the trailing fid word that l0b_fire_form_v1.join put after them); a row asked twice stops the job. The roster: C13's roster(D) through the loader (as gather() computes it and rows_TCin_v2 pickled it); the engine fire list through the reader; day() twice, the fid form check and write_day_file as edition 3 of the driver. Needs: COIN_C1, COIN_C1B, COIN_C2, COIN_C3, COIN_C5, COIN_C10.

| test | job | result |
|---|---|---|
| T5 whole text | job 8894 (exit 0): the driver edition 4 on 20 Jul r7 and 21 Jul r7 (the read root volat_l0b/_r2roots/<D>_r7, the pool's banner: l0b_write_v1.BUILDER_SHA16 = l0b_write_v2's), the whole text sha16 of the file against the built part's text_sha16: 20 Jul 5d98950de060d202 = 5d98950de060d202 (8,378 rows), 21 Jul 9769e2a79de7eeff = 9769e2a79de7eeff (9,585 rows) | PASS |
| cost | job 8894: 20 Jul wall 3.2 s, cpu 3.1 s, peak 241 MB; 21 Jul wall 3.1 s, cpu 3.1 s, peak 235 MB (pool 8834 on 21 Jul: TRUTH_COPIES 3.1 s and 2,169 MB, after PREP_TCC1B 198.6 s cpu 640 s peak 22,868 MB, PREP_TCC1C3 93.3 s cpu 133 s peak 24,173 MB, PREP_TC4 4.7 s peak 2,414 MB) | the three preps gone |
| T1 to T4 | carried: the producer and its rules unchanged (edition 8's job 8644) | as below |

Edition 8 follows.

# TRUTH_COPIES (cf.*): the card (edition 7)

**Edition 8 (ARC for the JUDGE, 6 Oct 2026, board im; FOR ALL 21:41:50Z and FOR ARC 21:41:50Z: an import-only edition)** = CARD_TRUTH_COPIES_V7.md (b4894fa76b60bef9) with this one line: C13, COIN_C1, COIN_C2, COIN_C3, COIN_C10, COIN_C1B and COIN_C5 (read only when an input is not given) are loaded through the one loader (edition 4, the core = edition 2 with only that change; edition 5 = edition 3 wrapping edition 4), code/edition_loader_v1.py 175ef84d1e97c41a (EL.load(P): the newest row of P in registers/PRODUCER_EDITIONS.tsv), never by a fixed file name; producer code/prod_TRUTH_COPIES_v5.py 952cf97439f0673e on its core code/prod_TRUTH_COPIES_v4.py 78b01d17ba15fca3; its day driver work_ARC/im_ed/drivers/drive_db2_TRUTH_COPIES_anyday_v3.py. Every rule, value, setting, case and name unchanged.

**Edition 7 (FID, the JUDGE lane, 5 Oct 2026, package FID, board item 1g)** = CARD_TRUTH_COPIES_V6.md (00cafe048524318e) plus THE FIRE ID FORM, nothing else changed: rule 14 (part 3), the built day's rows (part 2), case E33 (part 4), the tests of this edition (part 5, at the end). Producer: code/prod_TRUTH_COPIES_v3.py (0b6fbc4506b26d5c) = code/prod_TRUTH_COPIES_v2.py (ef622f6a0e24fdf5) imported whole and checked by its sha16 at import (every value, row, call and stamp of that edition unchanged), plus l0b(D, out, inputs); the form's one helper code/l0b_fire_form_v1.py (ddabd763d8519738). Settings registers/SETTINGS_TRUTH_COPIES_V2.tsv and the reading code/oracle_TRUTH_COPIES_v2.py unchanged (the new case is a structure case: its exact flags are checked by T1).


**Edition 6 (CC2 for the JUDGE, 5 Oct 2026)** = edition 5 (CARD_TRUTH_COPIES_V5.md 0f27e4c4ed773ee8) with the results of its re-run on COIN_C2 EDITION 2 (code/prod_COIN_C2_v2.py 8ddfb95274f4afee, registers/CARD_COIN_C2_V4.md: rule 3 on LEVELS edition 4, the owner's ruling 9, min_count 100), written at the end of part 5: T3, T4, T5 and T6 of 17 Sep and 20 Jul and the two rebuilds. No rule, case, setting or answer changed; the producer is prod_TRUTH_COPIES_v2.py ef622f6a0e24fdf5, as edition 5. The results of edition 5 below are the old record (on COIN_C2 edition 1).

**Edition 5 (the JUDGE lane P2B, 5 Oct 2026)** = edition 4 (CARD_TRUTH_COPIES_V4.md 6521e0fda4ad813a) with: (1) OPEN-3 ruled B by the JUDGE (NIGHT_LOG_20261004 review of TC: ties by the fid, the same as TRUTH_MINUTE rule 8): rule 5 and cases E3 (now ETH), E12, E30; (2) COIN_C10 edition 2 (code/prod_COIN_C10_v2.py 0cd515c49a3d1b0a, CARD_COIN_C10_V4, the engine's CUSUM EXHAUSTION list) copied by the fid; (3) OPEN-4 settled: COIN_C5 edition 3 (code/prod_COIN_C5_v2.py 2044fcbeac4acde3, CARD_COIN_C5_V3, on Y1 edition 2: the engine list the value) copied by its row E:<fid> when its rows are passed (rules 7, 10; cases E17, E29, E31, E32); (4) with inputs None the producer computes COIN_C1B and COIN_C5 too (rule 10). The producer code/prod_TRUTH_COPIES_v2.py, the settings registers/SETTINGS_TRUTH_COPIES_V2.tsv (the states of S04 to S19 and S56 to S64 COPIED), the reading code/oracle_TRUTH_COPIES_v2.py, the cases registers/EDGES_TRUTH_COPIES_V3.tsv (42), the prover code/prove_TRUTH_COPIES_v2.py.

Edition 4 = edition 3 (ebb6b54adb8df5a8) with the test results in part 5, and two facts found in the test step: COIN_C1B passed its tests at 05:42 UTC (registers/CARD_COIN_C1B_V2.md: T1, T2, T3 EQUAL, T4, T5), before this producer was built (06:05 UTC), so its 16 copies are made from its rows (rule 10 as written: copied when its rows are passed; the state column NO_INPUT of S04 to S19 in SETTINGS_TRUTH_COPIES_V1.tsv, written at 05:47 UTC from CARD_COIN_C1B_V1, is outdated and not read by the code); and OPEN-3 measured on 17 Sep (part 3). No rule, case or answer changed.

Edition 3 = edition 2 (5ff5d6221979bd46) plus case E28 (a V2 type row marked EXHAUSTION: the trigger_type half of rule 2 alone; the break cusum_filter_off was caught by no case of edition 2) and its data file EDGES_TRUTH_COPIES_V2.tsv. Nothing else changed.

Edition 2 = edition 1 (7271a7b744f445f1) with OFF_ROSTER named as the reason of the variant V-ANY only (the value under rule A is never OFF_ROSTER: its first fire is a roster coin), found by edges_check_v14 EG6. Nothing else changed.

Producer TRUTH_COPIES: 71 metrics in 71 settings, class truth, family "coin column at the fire (a copy)" of registers/REST_CLASSES_V1.tsv (e4721f099c15a968), names cf.<metric>_f. Status: defined, built and tested in one run (the JUDGE lane, agent TC, 5 Oct 2026, PAPER F258). Built on the COIN producers that passed tonight: COIN_C1 (code/prod_COIN_C1_v1.py, CARD_COIN_C1_V2), COIN_C2 (prod_COIN_C2_v1, CARD_COIN_C2_V2), COIN_C3 (prod_COIN_C3_v1, CARD_COIN_C3_V2), COIN_C10 (edition 5: prod_COIN_C10_v2, CARD_COIN_C10_V4; edition 4 had prod_COIN_C10_v1); COIN_C1B (m1_dial, 16 metrics) passed at 05:42 UTC (CARD_COIN_C1B_V2.md): copied from its rows; COIN_C5 (9 metrics; edition 5: prod_COIN_C5_v2, CARD_COIN_C5_V3, the engine list): copied from its rows E:<fid>; EF.ef_rs_coin_state has no producer (L0-NO-PRODUCER): empty NO_INPUT. The fires: the owner's ruling of 5 Oct 2026, 04:40 and 05:27 UTC: the engine's recorded CUSUM EXHAUSTION triggers, every window, an argument of the producer; the replay EXHAUSTION list for 50 coins later as a second list tagged REPLAY, through the same code, never mixed with the engine's.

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
| S56 to S64 | cf.c5_since_last_s_f to cf.c5_ungraded_own_n_f (9) | COIN_C5 S01, S03, S12 to S18 (edition 3, the engine list) | the row of the fire's E:<fid> | copied (rule 10: when its rows are passed) |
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
| COIN_C10 rows | 'COIN_C10': {D: (rows, manifest)} | prod_COIN_C10_v2.day(D, 'engine') | D |
| COIN_C5 rows | 'COIN_C5': {D: (rows, manifest)}, keyed E:<fid> | prod_COIN_C5_v2.day(D) (its value rows, the engine list) | D |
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
- Passed through unchanged: every reason and flag of the copied row (SHORT_WINDOW, BOOK_HOLE, NO_WAVE, NO_ROSTER, STALE_VALUE and the others of the copied cards).
- Flags: none of its own.

- **The built day (FID, rule 14)**: l0b(D, out, inputs) gives the rows the l0b driver writes: day()'s rows, each with the fid of the fire it copies at after its flags. Every row of a fire carries 'fid=<fid>' after its flags; the fid is the row's key, not a code of its value, so the reasons and flags lines of this part are unchanged.

## 3. Where the information comes from, and how it is processed

**Source.** The engine's trigger rows of D as the fire list reader packs them (SOURCE_SPEC_fire_list_V2.md: t in exact microseconds, coin, dir, mode, trigger_type, fid, the bad and dup marks; F1: 213 CUSUM EXHAUSTION rows on 17 Sep; F6: 16 Sep silent until 10:50:27; F7: BTC never fed). The copied rows are the COIN producers' own day rows of D.

**Processing.** Each line is a requirement; its ruling is in brackets.
1. The fire list is the reader's pack of D, passed as FIRES with its list name (ENGINE); without it the producer reads pack('engine', D) [owner 04:40 and 05:27 UTC: build and prove on the engine list first; the replay later through the same argument].
2. A fire is a row with mode EXHAUSTION and trigger_type CUSUM, CUSUM_W30 or CUSUM_W40 (every window; the window kept: base, W30, W40), neither bad nor repeated [owner 04:40; F2]. IGNITION and the V2 types are never fires here.
3. The minute of a fire is the UTC clock minute holding its t: [M, M + 60 s), M = t less (t mod 60 s); a fire exactly at M is in minute M [OPEN-2 A; the record's minute label].
4. A fire's coin is on the roster when the week's roster of D holds that coin name (base names: PEPE, SHIB) [A1 rule 14].
5. The minute's first fire: among the minute's fires on a roster coin, the smallest t; at an equal t, the smallest fid (the source's <COIN>_<the whole second of t>, '_w30' or '_w40' for those windows) [OPEN-1 A: the record's "first ROSTER fire"; OPEN-3 B, the JUDGE's ruling: the same as TRUTH_MINUTE rule 8]. Beside, switched off (V-ANY): the first fire of any coin; when its coin is off the roster, every copy is empty OFF_ROSTER.
6. A minute without a fire on a roster coin has no row in day(); at(e) in such a minute, or before the minute's first fire, is empty NO_FIRE [OPEN-5 A].
7. The copy at the fire (e = its t, microseconds, a non-whole second kept): COIN_C1, COIN_C1B, COIN_C2, COIN_C3 (minute-end settings: their at(e) gives the last full minute, C1 rule 12, C2 rule 20, C3 rule 14): the copied producer's day row of the fire's coin at m_r = e less ((e less 00:00 of D) mod 60 s), which is M; COIN_C10 (a fire producer, one row per fire keyed by its fid): its row of the fire's fid, kind engine; COIN_C5 (a fire producer, its value rows keyed E:<fid>): its row of E:<the fire's fid>.
8. A copy never changes the copied value, its reason, its stale or its flags; its known_at is the copied row's; its as_of is the fire's t [the JUDGE's brief].
9. The copied producer's rows hold no row of that coin at m_r (or of that fid): empty NO_ROW, not stale.
10. COIN_C1B and COIN_C5 are copied when their rows are passed (with inputs None the producer computes both, COIN_C1B on COIN_C1's rows, COIN_C5 on Y1 edition 2 inside); when inputs are given without them, and always for EF.ef_rs_coin_state (no producer), the copies are empty NO_INPUT, not stale [the JUDGE's brief; OPEN-4 settled by COIN_C5 edition 3].
11. A day whose fire list has no file (the reader's has False): day() gives no row; at(e) is empty NO_FILE for every setting, not stale.
12. Only D's rows of each producer are read: m_r of a fire of D is a minute end of D (00:00 of D is D's first row).
13. No clock, no randomness, no file written: the same inputs give the same rows.

**Choices no record decides** (the recommended option first, applied):
- OPEN-1 Which fire of the minute. A: the first fire of a roster coin (the record's first ROSTER fire; an off-roster coin has no COIN rows). B: the first fire of any coin (beside, V-ANY).
- OPEN-2 The minute of a fire. A: the clock minute holding t, [M, M + 60 s) (the record's HH:MM label). B: the minute ending at or after t.
- OPEN-3 A tie at the first t. RULED B by the JUDGE (applied in edition 5). A: the file's order (the engine appends at the fire). B: the coin's name order (the fid order: TRUTH_MINUTE_V1 rule 8 takes the minute's first fire by t, then fid). Measured on 17 Sep: 11 of the 124 minutes have a first t shared by two roster coins; B picks another coin at 4 of them (UNI or LINK at 1789646399, WLD or DOGE at 1789647336, INJ or ETH at 1789653200, INJ or BCH at 1789653275). The two truth-minute producers should take one rule: the JUDGE rules.
- OPEN-4 COIN_C5 on the engine list. SETTLED: Y1 edition 2 and COIN_C5 edition 3 take the engine list; COIN_C5's value rows (E:<fid>) are copied. Edition 4's A (empty NO_INPUT until then) is gone.
- OPEN-5 A minute without a fire. A: no row. B: 1,440 rows a day, NO_FIRE where no fire.

14. **The fire id form** (FID): flags carries fid=<fid> of the row's fire: every row of the built day that belongs to a fire carries 'fid=<fid>' after any flag already there, comma joined (l0b_fire_form_v1.join), an empty row too (the row's key, not a word about its value), exactly one per row; the fid exactly as prod_reader_fire_list_v1.py writes it (the engine log's fid: <COIN>_<whole second>, with _w30 or _w40 for CUSUM_W30 and CUSUM_W40); a reader keys a fire row by (name, coin, as_of_us, fid). The row's fire is the one rule 5 names for its minute: the minute's first roster fire by t, then fid, for a setting; the minute's first fire of any coin for '<S>.any_coin_off' (first_fires of the same FIRES and ROSTER); a second fire of the same minute has no row, so of two fires at one moment only the smaller fid is written. [the JUDGE's fire id form for every package, 5 Oct 2026, board item 1g; the owner's ruling 17 (both rows kept) now for every producer; DRAFT_UI_INTERFACE_V1_50_RIDER8_FIRE_ID.md]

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
| E3 | a tie at the first t: the fid order | SOL and ETH at +10 s, SOL first in the file | 5: ETH, the fid order (the file order would give 6) |
| E4 | IGNITION is not a fire | ETH IGNITION at +5 s, SOL EXHAUSTION at +30 s | 6: SOL |
| E5 | every CUSUM window | SOL CUSUM_W40 EXHAUSTION at +5 s, ETH CUSUM at +30 s | 6: SOL (W40 counts) |
| E6 | a V2 type is not a fire | ETH SWEEP at +5 s, SOL at +30 s | 6: SOL |
| E7 | a bad row is not a fire | ETH marked bad at +5 s, SOL at +30 s | 6: SOL |
| E9 | a fire exactly at M | ETH at M exactly; rows at M (5) and M - 60 s (4) | 5: the row at M (m_r = e) |
| E10 | a fire at the last microsecond | ETH at M + 59.999999 s; rows at M (5) and M + 60 s (9) | 5: the row at M |
| E11 | one row per fire minute | fires at +50 s and +70 s | 2 rows, one per minute |
| E12 | the fid picks the COIN_C10 row | SOL base and W30 at +10 s, C10 rows 1.5 and 2.5 | 1.5: the base fire, SOL_<t> before SOL_<t>_w30 |
| E13 | known_at passes through | the copied row known 29.5 s before M | 5, known_at -29.5 |
| E14 | a stale reason passes through | the copied row empty BOOK_HOLE, stale | empty BOOK_HOLE, stale, known_at -31 |
| E15 | flags pass through | the copied row flagged | 1234, flagged USDC_MISSING:ETH |
| E16 | COIN_C1B not passed | no COIN_C1B rows passed | empty NO_INPUT, not stale |
| E17 | COIN_C5's rows not passed | every COIN_C5 copy | empty NO_INPUT |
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
| E29 | COIN_C5 copied by its row E:<fid> | ETH at +10 s; COIN_C5 rows passed, value n in setting Sn | S56 56, S57 57, S64 64 |
| E30 | the fid order against the file order inside one coin | SOL W30 then SOL base at +10 s, C10 rows 2.5 and 1.5 | 1.5: the base fire by the fid (the file order would give 2.5) |
| E31 | no COIN_C5 row of the first fire | SOL at +10 s, ETH at +20 s; COIN_C5 holds only ETH's row | empty NO_ROW |
| E32 | a COIN_C5 row passes through | ETH at +10 s; COIN_C5 S01 600 and S03 empty NO_CARD | S56 600, known_at +10; S57 empty NO_CARD |


The fire id form (FID):

| case | edge | planted | expected |
|---|---|---|---|
| E33 | two fires of one coin at one second and microsecond (CUSUM_W30 and CUSUM_W40) | fire:ETH,40.94,CUSUM_W30; fire:ETH,40.94,CUSUM_W40; row:COIN_C1.S01,ETH,0,5 | S01 rows=1: one row for the minute, 5 with fid=ETH_1789646440_w30 (the smaller fid of the tie at one t); the w40 fire has no row (rule 5) |

## 5. Test cases (run in the test step)

| Test | What runs | Passes when |
|---|---|---|
| T1 Edge cases | each case of registers/EDGES_TRUTH_COPIES_V3.tsv (42) planted as the producers' rows and the reader's pack (code/prove_TRUTH_COPIES_v2.py, in memory; COIN_C5's rows keyed E:<fid>), run through code/prod_TRUTH_COPIES_v2.py: day() at m, at() at fire+<s> | every target gives its exact answer, flags, stated stamps and stated variant |
| T2 Two readings | each case through the independent reading code/oracle_TRUTH_COPIES_v2.py: edges_check_v14.py --producer TRUTH_COPIES --tag TRUTH_COPIES --card ../registers/CARD_TRUTH_COPIES_V5.md --selftest | ALL EXPECTATIONS HOLD and EDGES TRUTH_COPIES: ... PASS |
| Breaks | one rule changed in the producer's source, recompiled in the process that runs the cases (no pool) | each break fails |
| T3 Real day | 20260917 and 20260720 on the runner (work_P2B/t3_TC_v2.py 61458f88903dd060 and t3_TC_v3.py 465b33ea2fdd7bc7, the same recompute reading a .jsonl.gz too): the copied producers' rows (COIN_C1, C1B, C2, C3 from pickles; COIN_C10 edition 2 and COIN_C5 edition 3 computed in the job); every fire minute against the recompute written apart: the fires read from the raw layer2_fires_<D> file with json, the roster csv read directly, the minute's first fire by its own loop (t, then the fid), each copy looked up apart; and three fires through COIN_C5.at(e) | every value equal; every difference explained to the row |
| T4 Stamps and empties | every value of T3 through stamp_rows | the 8 stamps filled; empty never 0; known_at never after as_of |
| T5 Same bytes | day() twice on the same inputs | the same hash |
| T6 Levels | from T3 | the counts written here (a copy has the copied producer's scale) |

**Results of edition 5 (the JUDGE lane P2B, 5 Oct 2026).**

| Test | Result |
|---|---|
| T2 | edges_check_v14.py (e19171305bb52189) --producer TRUTH_COPIES --tag TRUTH_COPIES --card --selftest with oracle_TRUTH_COPIES_v2.py 2dbde0777bdc2446, EDGES_TRUTH_COPIES_V3.tsv a21a21ff23acdeee, SETTINGS_TRUTH_COPIES_V2.tsv 573dd5a6090dd074: the 8 planted faults each caught, SELFTEST: ALL EXPECTATIONS HOLD; EDGES TRUTH_COPIES: 42 cases, 71 settings: PASS (on the draft text in a scratch copy, then in code/ on this card) |
| T1 | python3 prove_TRUTH_COPIES_v2.py (0a2f6e4d3a717192; code/, in memory, no pool) on prod_TRUTH_COPIES_v2.py ef622f6a0e24fdf5: T1 TRUTH_COPIES: 42 cases (EDGES_TRUTH_COPIES_V3.tsv): PASS |
| Breaks | 12, each one line of the producer's source replaced and the module compiled anew in the one process that runs every case: mode_filter_off caught (E4); cusum_filter_off (E28); bad_dup_kept (E7); roster_rule_off (E2, E26); tie_file_order, OPEN-3 A again (E3, E30); tie_fid_reversed (E3); next_minute_end (28 cases); known_at_of_fire (E1, E13, E14, N5); fid_last_row (E12, E27, E30, E31); c5_never (E29, E31, E32); c5_bare_fid (E29, E32); fire_after_e_counts (E20) |
| T3 17 Sep | runner job 6071 (37 s, rc 0, peak RSS 10,878,074,880 bytes): the raw layer2_fires_20260917.jsonl read with json: 213 EXHAUSTION CUSUM fires (3,379 rows of other modes; 0 bad, 0 repeated), 124 minutes with a roster fire, 141 with any fire, 20 whose first fire is off the roster; every one of the 124 minutes x 71 settings and the 141 x 71 of V-ANY against the recompute apart: 18,815 equal, 0 differ: PASS; the COIN_C5 copies of 3 fires (the first, middle and last fire minutes) against COIN_C5.at(e): 0 differ |
| T3 20 Jul | runner job 6081 (6 s, rc 0; job 6072 stopped in the recompute, not the producer: t3_TC_v2 opened layer2_fires_20260720.jsonl, which is .jsonl.gz; t3_TC_v3 reads both): 115 EXHAUSTION CUSUM fires (2,172 rows of other modes), 59 minutes with a roster fire, none off the roster first; 59 x 71 and 59 x 71 of V-ANY: 8,378 equal, 0 differ: PASS; COIN_C5 at(e) 0 differ. The COIN rows of 20 Jul: jobs 5974 (C13 of 19 and 20 Jul, COIN_C1, COIN_C3, the roster ROSTER_20260720.csv 07ee239e2f655e1d with 50 coins, COIN_C10 edition 2), 5975 (COIN_C1B, E2 of 15 days and A6 inside) and 5976 (COIN_C2, its A1, E2, C13 and LEVELS inputs inside, the LEVELS cache on the WDBLACK), the producers' proven editions unchanged |
| T4 | 18,815 rows (17 Sep) and 8,378 (20 Jul) through stamp_rows: 0 refused: PASS |
| T5 | day() twice on the same inputs: 7f87bd9b9e9f3d3c twice (17 Sep), c41f12130d0f7c3c twice (20 Jul): SAME, PASS |
| day() timed | 0.9 s (17 Sep) and 0.7 s (20 Jul) on the inputs passed |
| T6 17 Sep | the copies at the 124 minutes (the copied producers' own states): COIN_C1 372 values; COIN_C1B 1,984 values; COIN_C2 292 values, 1,428 FEW_VALUES, 16 NO_WAVE; COIN_C3 2,728 values; COIN_C10 3 values, 726 LEADER (the minute's first fire is its own leader, the owner's ruling 15), 15 NO_FILE; COIN_C5 496 values, 620 NO_CARD (a trigger has no card, CARD_COIN_C5_V3 O8); EF 124 NO_INPUT |
| T6 20 Jul | the 59 minutes: COIN_C1 177 values; COIN_C1B 944; COIN_C2 126 values, 696 FEW_VALUES, 4 NO_WAVE; COIN_C3 1,298; COIN_C10 354 LEADER (all); COIN_C5 235 values, 294 NO_CARD, 2 FIRST_TODAY; EF 59 NO_INPUT |
| Inputs of 17 Sep proven | the pickled rows of work_TC/rows_20260917 (jobs 5115 and 5129): COIN_C1, COIN_C2, COIN_C3 by their provers' digest EQUAL to their recorded T5 (0df79375956872e7, 5fc1e50b1464065f, 4c41738f7be053d8; build job 6086); COIN_C1B's digest 8d5a543f0ac30051 differs from its T5 8fd85ac039b0061a by the manifest only: its 1,105,920 rows are the built l0b 20260917/COIN_C1B.tsv.gz line by line, in order (runner job 6131, work_P2B/check_c1b_pickle_v1.py 6c1b2c4449af4eaf; the digest with an empty manifest aac6cebf1b1f2438) |

**Results of edition 6 (the re-run on COIN_C2 edition 2; CC2 for the JUDGE, 5 Oct 2026 12:10 to 12:2xZ; logs in ${DATA_DRIVE}/judge_scratch/work_CC2).**

| Test | Result |
|---|---|
| T3 17 Sep | runner job 6357 (work_P2B/t3_TC_v3.py 465b33ea2fdd7bc7, 6 s, rc 0, peak 2,652 MB): COIN_C2 from the edition 2 build's pickle work_CC2/rows_C2v2_20260917/COIN_C2.pkl 43c83aa855fad788 (its digest 771c23a7a6726619 = COIN_C2 v2's T5, job 6355); COIN_C1, COIN_C1B, COIN_C3 and the roster from work_TC/rows_20260917 as edition 5; COIN_C10 edition 2 from job 6071's pickle (09f04a9e6f9385a3); COIN_C5 edition 3 computed on Y1 edition 2's pickled rows: 213 EXHAUSTION CUSUM fires, 124 minutes with a roster fire, 141 with any fire: 18,815 equal, 0 differ: PASS; the COIN_C5 copies of 3 fires against COIN_C5.at(e): 0 differ |
| T3 20 Jul | runner job 6416 (17 s, rc 0, peak 2,549 MB): COIN_C2 from work_CC2/rows_C2v2_20260720/COIN_C2.pkl 29e36a1fda92fce3 (digest 5ddc2f46b86f1c40 = COIN_C2 v2's T5 of 20 Jul, job 6356); the other rows as edition 5 (jobs 5974, 5975; COIN_C10 from job 5974's pickle): 115 fires, 59 minutes: 8,378 equal, 0 differ: PASS; COIN_C5 at(e) 0 differ |
| T4 | 18,815 rows (17 Sep) and 8,378 (20 Jul) through stamp_rows: 0 refused: PASS |
| T5 | day() twice on the same inputs: de5e5d41e843d210 twice (17 Sep), f3a84ee039e074fb twice (20 Jul): SAME, PASS |
| T6 17 Sep | the 124 minutes: COIN_C2 984 values, 728 NO_WAVE, 24 FEW_VALUES (edition 5 on COIN_C2 edition 1: 292 values, 16 NO_WAVE, 1,428 FEW_VALUES); every other copy as edition 5 (COIN_C1 372; COIN_C1B 1,984; COIN_C3 2,728; COIN_C10 3 values, 726 LEADER, 15 NO_FILE; COIN_C5 496 values, 620 NO_CARD; EF 124 NO_INPUT) |
| T6 20 Jul | the 59 minutes: COIN_C2 448 values, 360 NO_WAVE, 18 FEW_VALUES (edition 5: 126, 4, 696); every other copy as edition 5 (COIN_C1 177; COIN_C1B 944; COIN_C3 1,298; COIN_C10 354 LEADER; COIN_C5 235 values, 294 NO_CARD, 2 FIRST_TODAY; EF 59 NO_INPUT) |
| Rebuild 17 Sep | runner job 6359, work_CC2/drive_l0b_TRUTH_COPIES_v4.py 11fdb4e8800a6a5d (P2B's edition 3 with COIN_C2's pickle proven by prove_COIN_C2_v2 against its T5): COIN_C1, COIN_C2, COIN_C3 EQUAL to their T5, COIN_C1B reported as edition 5 explains; day() twice de5e5d41e843d210, EQUAL to the T5 of job 6357; 18,815 rows; ${DATA_DRIVE}/volat_l0b/20260917/TRUTH_COPIES.tsv.gz b8e8b0e1676fe57c (P2B's 3d4ef5dbc814fd62 in _superseded/TRUTH_COPIES.tsv.gz.prod_TRUTH_COPIES_v2_3d4ef5dbc814fd62) |
| Rebuild 20 Jul | runner job 6360, filed 12:18Z (the same driver; COIN_C2 pickle proven against 5ddc2f46b86f1c40; the hash against the T5 f3a84ee039e074fb of job 6416, a stop if different): waiting at the dispatcher priority 3 (the 20 Jul build) when this card was written (12:32Z); its verdict in work_CC2/JOB6360.log and 20260720/parts/TRUTH_COPIES.manifest.tsv. P2B file 8f6bc5c6fb7d9839 is in 20260720/_superseded/TRUTH_COPIES.tsv.gz.prod_TRUTH_COPIES_v2_8f6bc5c6fb7d9839 |

### FID, 5 Oct 2026: the tests of edition 7

| test | how | result |
|---|---|---|
| T2 | edges_check_v14 --producer TRUTH_COPIES --tag TRUTH_COPIES --card ../registers/CARD_TRUTH_COPIES_V7.md --selftest, job 6666 | in hb/FID.txt and the package return |
| T1 | work_FID/pair_fid_v4.py (4c3166c2f8672e38), job 6636: case E33 through prod_TRUTH_COPIES_v3 (P1 one fid per row, the planted fire's; P2 the two fires' rows equal but the fid; P3 the flags = join(the producer's flags, fid); P4 keys unique); the cases before E33: edition 2's T1 stands, day() and at() are its own function objects (identity printed True) | E33 PASS |
| breaks | job 6636: FB1 426 failures; FB2 284 failures; FB3 0 failures | FB1 CAUGHT, FB2 CAUGHT, FB3 NOT CAUGHT (FB3, the fid in place of the flags, is seen only where the case's rows carry a flag) |
| T3 20260917 | job 6621 (the l0b driver of the edition before, this edition's rows, into a scratch root; work_FID/t3_fid_v4.py against the built file and the fire list read apart): F1 18815 rows equal but the flag, the flags = join(old, fid); F2 every fid an engine CUSUM EXHAUSTION trigger of its coin, at or before its row; F3 keys unique; F4 1 pairs at one coin and microsecond; t3_fid_v5 --first again on the written file: PASS | PASS |
| T3 20260720 | job 6622 (the l0b driver of the edition before, this edition's rows, into a scratch root; work_FID/t3_fid_v4.py against the built file and the fire list read apart): F1 8378 rows equal but the flag, the flags = join(old, fid); F2 every fid an engine CUSUM EXHAUSTION trigger of its coin, at or before its row; F3 keys unique; F4 3 pairs at one coin and microsecond; the job's own compare (t3_fid_v4) failed only F4: the later fid of each pair holds no row by rule 5; t3_fid_v5 --first on the job's written file (workspace, 14:05Z, hb/FID.txt): PASS | PASS |
| T4 20260917 | job 6659 (work_FID/t4_fid_v1.py on the written day): every row through prod_stamper_v2 with this edition's producer files | 18815 rows stamped, 0 refused, 0 without a fid: PASS |
| T4 20260720 | job 6659 (work_FID/t4_fid_v1.py on the written day): every row through prod_stamper_v2 with this edition's producer files | 8378 rows stamped, 0 refused, 0 without a fid: PASS |
| T5 20260917 | day() hash in job 6621, against the recorded T5 | de5e5d41e843d210 EQUAL (recorded de5e5d41e843d210); the written text 07dc3e18e457d1e6 (the rebuild must give the same text) |
| T5 20260720 | day() hash in job 6622, against the recorded T5 | f3a84ee039e074fb EQUAL (recorded f3a84ee039e074fb); the written text b077d44cd3fe8cb2 (the rebuild must give the same text) |
| scale (T6) | unchanged: part 1 of edition 6 | the values are edition 2's |

### ARC, 6 Oct 2026: the tests of edition 8 (code/prod_TRUTH_COPIES_v5.py 952cf97439f0673e: an import-only edition, THE FAST PATH of FOR ALL 21:41:50Z; logs and results in ${DATA_DRIVE}/judge_scratch/work_ARC/imf/JOB8644.log and R8644.tsv)

| test | how | result |
|---|---|---|
| T1, T2 | carried: the same rules, cases and reading as the edition in force (code/prod_TRUTH_COPIES_v3.py; only the import lines differ) | as the card above |
| day() byte-equal | job 8644 (exit 0, 8 s, 1 core, peak 3,452 MB): TC.day(D, inputs) of 20 and 21 Jul on the build's saved pickles (the copied producers, the roster, the engine fire list), the edition in force (prod_TRUTH_COPIES_v3) against this edition: 8,378 and 9,585 rows and l0b() rows, 0 differ, manifests equal | SAME: PASS |
| T5 | job 8644: day() twice per day: b69c0052aa1e8096 and cb8b6ff3ed368ab1 both times | PASS |

INSTALL PASS TRUTH_COPIES prod_TRUTH_COPIES_v5.py 952cf97439f0673e IMPORT FAST PATH PASS jobs 8644

INSTALL PASS TRUTH_COPIES prod_TRUTH_COPIES_v5.py 952cf97439f0673e IMPORT FAST PATH PASS jobs 8644,8894
