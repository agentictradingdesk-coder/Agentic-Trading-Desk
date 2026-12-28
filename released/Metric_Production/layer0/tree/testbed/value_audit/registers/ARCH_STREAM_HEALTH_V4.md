# STREAM_HEALTH: the architecture document (edition 4)

Edition 4 of this document (the JUDGE, 7 Oct 2026, PAPER F258) = ARCH_STREAM_HEALTH_V3.md a519ddbe5bbf23ce with ONLY section 11 added (every edition of STREAM_HEALTH, the owner 21:05 Berlin). Sections 0 to 10 are unchanged.

Edition 3 (A1E for the JUDGE, 7 Oct 2026 13:2xZ, PAPER F258; SPEED spE; FOR A1E 13:01:23Z) = edition 2 (registers/ARCH_STREAM_HEALTH_V2.md f89c2fd1f4183066) with ONLY this paragraph in section 0: IN FORCE NOW code edition 5, code/prod_STREAM_HEALTH_v5.py c8c42187315ea9a7 (no rule changed; THE DIGEST: the build reads per file day the has flag, the last arrival at each minute end, the sources and the trades' minute-read counts, made once by the prep member PREP_SH_DIGEST with an independent check), card registers/CARD_STREAM_HEALTH_V4.md (its INSTALL PASS line: jobs 8893, 8898), day driver work_A1E/speed/sh/drivers/drive_STREAM_HEALTH_day_v7.py 0d6f82f3411b0324, prep driver drive_STREAM_HEALTH_digest_v2.py 401ef5dfe86a6694, the digests in {CACHE}/sh_digest_v1. Edition 2's text follows unchanged (its section 0 table is the edition before: code edition 4, 9bb4365dc5201e5d).


A1E for the JUDGE, 7 Oct 2026 08:3xZ, PAPER F258 (FOR A1E 08:18:22Z (1); FOR ALL 21:41:50Z: an edition change carries ARCH_<P>_V<n+1>.md naming its sha16 in section 0). = registers/ARCH_STREAM_HEALTH_V1.md 2dd94428806b1c6a with section 0 for the edition to be installed; sections 1 on are V1's as written (they point to card edition 2's lines; card edition 3 keeps edition 2's text word for word and marks its own parts "Edition 3").

## 0. In force (STREAM_HEALTH code edition 4 = card edition 3: rule 28, an event stream is never DOWN by its own silence (OPEN-8 B, OPEN-9 A); to be installed by the JUDGE through code/day_build --install into registers/PRODUCER_EDITIONS.tsv; nothing installed by A1E)

| piece | file | sha16 |
|---|---|---|
| card (edition 3, r2) | registers/CARD_STREAM_HEALTH_V3.md | 638d22ad256f5d44 |
| settings (unchanged) | registers/SETTINGS_STREAM_HEALTH_V3.tsv | ec8ed70d24fba861 |
| edge cases (106) | registers/EDGES_STREAM_HEALTH_V4.tsv | 26749bfc3e5876d8 |
| producer | code/prod_STREAM_HEALTH_v4.py | 9bb4365dc5201e5d |
| edition before (every row of 20 Jul but 3 at 23:02 unchanged; 21 Jul all unchanged) | code/prod_STREAM_HEALTH_v3.py | 6a726e4aa225de79 |
| the second reading (T2) | code/oracle_STREAM_HEALTH_v4.py | df2d8e9611d450e4 |
| the prover (T1, breaks) | code/prove_STREAM_HEALTH_v4.py | 616ceb5c1b16c849 |
| day driver | work_A1E/sh3/final/install/drivers/drive_STREAM_HEALTH_day_v5.py | b41a505e74cc0ac2 |
| the pass (T1 to T5) | jobs 8739, 8743, 8766; work_A1E/sh3/r2/tools/cmp_sh3_day_v5.py | 11181e4233796298 |

RULE 28: the liquidations, the fires and gdelt are ALIVE with a row of their own within alive_s; else DOWN when any source stream with a value is DOWN (the liquidations: trades, book_ticker, derivative_ticker; the fires: engine); else QUIET (NO_SOURCE, the fires NO_HEARTBEAT, when no source stream has a value); gdelt has no source and is never DOWN. 20 Jul: 3 rows change (23:02, the liquidations S01 DOWN to QUIET, S02 and S05 stale false); the 20 Jul file of the driver: 3c74eac5fd95a027, text b97089673cdc2b30 (job 8766, twice).

ARCH_STREAM_HEALTH_V1.md's section 0, as it was:
>
> ## 0. In force (registers/L0B_EDITIONS_V23.tsv 1ebab7f340067d30, row STREAM_HEALTH)
>
> | piece | file | sha16 |
> |---|---|---|
> | card (edition 2, 305 lines) | registers/CARD_STREAM_HEALTH_V2.md | ee67062422a365e0 |
> | settings | registers/SETTINGS_STREAM_HEALTH_V3.tsv | ec8ed70d24fba861 |
> | edge cases (92) | registers/EDGES_STREAM_HEALTH_V3.tsv | 15062ef997ff3a91 |
> | producer | code/prod_STREAM_HEALTH_v3.py | 6a726e4aa225de79 |
> | the list of its names (6) | registers/METRIC_CLOCK_FIFTHS_V2.tsv, lines 9824 to 9829 | f0d591017d6df718 |
> | day driver | work_SHP/drive_STREAM_HEALTH_day_v4.py | c62a19be86c0f623 |
>
> Kind above, needs -, status IN, MEM 15,200 MB, 34.3 s on 20 Jul (V23 row STREAM_HEALTH: kind, needs, status, mem_mb, seconds_20jul).
>
> Edition history: card lines 251.
>
## 1. What it is (card part 1, lines 5 to 54)

| question | card lines |
|---|---|
| What it is | 7 to 8 |
| Edition 2: the partial-outage alarm | 9 to 10 |
| What it is used for | 11 to 12 |
| How to read it | 13 to 23 |
| Who reads it today, and by what rule | 24 to 33 |
| The five decisions | 34 to 35 |
| The settings | 36 to 54 |

## 2. The metrics: 6 names in the register, each pointed to its card lines

Every name follows the card's processing rules (part 3, lines 96 to 145). Columns, each from its file:
- register line: its row in registers/METRIC_CLOCK_FIFTHS_V2.tsv f0d591017d6df718 (kind, unit, scope, clock, fifths, purpose, sources);
- definition: the line of its setting in the card's settings table;
- purpose: the card's "What it is used for" line, then the other part 1 lines that name the setting ("S01 to S06" names each of them);
- named in parts 2 and 3: the lines that name the setting, and for a variant the lines that name its word (for example strict_off);
- edge cases: the cases of EDGES_STREAM_HEALTH_V3.tsv whose targets column names the setting; for a variant, the cases whose variants column states it (its code, for example V-COV for .coverage);
- clock ruled / built: the register's columns clock_needed and clock_today;
- old names: the setting row's old-names column (the old record's names; never a source of a value);
- built 21 Jul: the name is in the name list of volat_l0b/20260721 (20260721_r5), parts/STREAM_HEALTH.manifest.tsv.

| name | register line | definition: card line | purpose: card lines | named in parts 2 and 3: card lines | edge cases (count) | clock ruled / built | fifths | old names | built 21 Jul |
|---|---|---|---|---|---|---|---|---|---|
| S01 | 9824 | 40 | 11, 28, 29, 30, 49 | 91, 94, 106, 107, 108, 114, 117, 118, 119, 122, 125 | E1 E2 E3 E4 E5 E6 E7 E8 E9 E10 E11 E12 E13 E14 E15 E16 E17 E18 E19 E20 E21 E23 E24 E25 E26 E27 E28 E29 E30 E31 E32 E33 E34 E35 E36 E39 E40 E41 E42 E43 E44 E45 E46 E47 E48 E49 E50 E51 E52 E53 E54 E55 E56 E57 E67 E69 (56) | 60 s / 60 s | NO | - | yes |
| S01.own_silence_off | 9825 | 40 | 11, 28, 29, 30, 49 | 91, 94, 106, 107, 108, 114, 117, 118, 119, 122, 125 | E30 E31 E32 E33 E34 E55 (6) | 60 s / 60 s | NO | - | yes |
| S02 | 9826 | 41 | 11, 18, 31 | 105, 107, 108, 114, 118, 125 | E1 E2 E3 E4 E5 E6 E7 E8 E9 E10 E11 E12 E13 E14 E15 E16 E23 E24 E25 E26 E27 E28 E29 E30 E31 E35 E36 E39 E40 E41 E42 E44 E46 E49 E50 E51 E52 E54 E56 E57 E67 (41) | 60 s / 60 s | NO | - | yes |
| S03 | 9827 | 42 | 11, 19, 31 | 94, 107, 108, 115, 116, 118, 122, 125, 127, 139 | E1 E16 E17 E18 E19 E20 E21 E22 E39 E41 E45 E47 E48 E49 E67 (15) | 60 s / 60 s | NO | - | yes |
| S04 | 9828 | 43 | 11, 19, 31 | 94, 107, 108, 115, 116, 118, 125 | E1 E16 E18 E19 E20 E21 E22 E39 E41 E47 E48 E67 (12) | 60 s / 60 s | NO | - | yes |
| S05 | 9829 | 44 | 11, 30, 31 | 78, 85, 87, 88, 94, 117, 119, 125 | E1 E17 E37 E38 E58 (5) | 60 s / 60 s | NO | - | yes |
| S06 | none (not in the register) | - | - | - | - | - | - | - | yes |
| S07 | none (not in the register) | - | - | - | - | - | - | - | yes |
| S08 | none (not in the register) | - | - | - | - | - | - | - | yes |

Notes, each with its source:
- 6 of the 6 register names are built on 21 Jul.
- 3 names are built on 21 Jul but have no row in METRIC_CLOCK_FIFTHS_V2: S06, S07, S08 (they go into its next edition, written by ARC after WORDS edition 7: the JUDGE, FOR ARC 08:31:16Z).
- Fifths NO (register column fifths): 6 names: S01, S01.own_silence_off, S02, S03, S04, S05.
- The register rows were written for prod_STREAM_HEALTH_v1.py; the edition in force is prod_STREAM_HEALTH_v3.py (V23).
- Ruling 5 (DEFINITIONS_OWED_20261005.md bf5c67a0c8af4b52, ruled: keep 23, drop 48, as each row marks): no row of that file is this producer's.

## 3. Inputs (card part 2, lines 55 to 95)

- Part 2's headings: **Inputs** line 57; **Edition 2 inputs (S06 to S08).** line 74; **Edition 2 outputs.** line 76; **Outputs** line 78.
- Producers it needs in a day build (V23 column needs, read from their built parts): -.
- Producer code its edition names (grep of code/prod_STREAM_HEALTH_v3.py): prod_STREAM_HEALTH_v1 (NOT the edition in force: prod_STREAM_HEALTH_v3.py); prod_STREAM_HEALTH_v2 (NOT the edition in force: prod_STREAM_HEALTH_v3.py); prod_stamper_v2.
- Its driver work_SHP/drive_STREAM_HEALTH_day_v4.py (sha16 on disk c62a19be86c0f623) names: prod_STREAM_HEALTH_v2 (NOT the edition in force: prod_STREAM_HEALTH_v3.py); prod_STREAM_HEALTH_v3 (the edition in force).
- Code of code/ it imports: paths_v1.py e76599a8904cc60c, prod_reader_book_snapshot_25_v1.py dc08ebf5b8795e5b, prod_reader_book_ticker_v2.py 188dc357dba91bd1, prod_reader_derivative_ticker_v2.py eff8ca4dd522a81c, prod_reader_fire_list_v1.py bd163d9fe632c1b3, prod_reader_hl_derivative_ticker_v1.py 34d0d2cc7ddbcab5, prod_reader_liquidations_v7.py 7b8d28b2543fe3cf, prod_reader_news_v1.py 3686aeac1ae2a21f, prod_reader_quotes_v2.py ffaced29df3c7b2c, prod_reader_trades_v1.py 926b7ff5dfa16411, prod_stamper_v2.py 3dbca3dc161f813a.
- Settings files its code names: SETTINGS_STREAM_HEALTH_V2.tsv, SETTINGS_STREAM_HEALTH_V3.tsv.
- The inputs of the 21 Jul final (volat_l0b/20260721 = 20260721_r5, parts/STREAM_HEALTH.inputs.tsv):

| kind | name | sha16 |
|---|---|---|
| job | 7030 | - |
| driver | drive_STREAM_HEALTH_day_v4.py | c62a19be86c0f623 |
| driver | day_build_v30.py | 8ffa5df3558da5a6 |
| edition | prod_STREAM_HEALTH_v3.py | 6a726e4aa225de79 |
| settings | SETTINGS_STREAM_HEALTH_V3.tsv | ec8ed70d24fba861 |
| links | pn_STREAM_HEALTH_7030_r2 | - |
| writer | l0b_write_v2.py | 42623d6e674bd988 |

## 4. Outputs (card part 2, lines 55 to 95)

- Part 2's output lines: **Edition 2 outputs.** line 76; **Outputs** line 78.
- Files of a built day, in volat_l0b/<D> (the form: registers/UI_DATA_INTERFACE_V2.md d11555ed2dc665d1, section 2): STREAM_HEALTH.tsv.gz (header 'name coin as_of_us value known_at_us stale empty_reason flags'); parts/STREAM_HEALTH.manifest.tsv (edition, rows, names, coins, file sha16, t5_hash, verdict, the name list); parts/STREAM_HEALTH.inputs.tsv; by_coin/<COIN>.tsv.gz; MANIFEST_<D>.tsv and SEAL_<D>.tsv.
- Size, from parts/STREAM_HEALTH.manifest.tsv of each day folder: 53,280 rows, 9 names, 11 coins on 20260720, 20260721, 20260917.
- registers/UI_DATA_INTERFACE_V2.md lines naming STREAM_HEALTH: 96, 107, 115, 173, 203, 260, 312, 368, 369, 389, 409, 460, 490, 580, 581, 582, 583, 584, 585, 586, 587, 588, 712.

## 5. How it is computed (card part 3, lines 96 to 145)

- Part 3's headings: **Source.** line 98; **Processing.** line 100; **Edition 2: S06 to S08, the partial-outage alarm** line 124; **Open choices** line 137.
- In the code: 51 lines marked '# M:' (50 different names) in code/prod_STREAM_HEALTH_v3.py (grep).
- Lines of the card holding the word OPEN: 70, 98, 101, 114, 115, 128, 138, 139, 140, 141, 142, 143, 144, 241, 246, 303.

## 6. Edge cases (card part 4, lines 146 to 248; registers/EDGES_STREAM_HEALTH_V3.tsv 15062ef997ff3a91)

- 92 cases in EDGES_STREAM_HEALTH_V3.tsv: 0 shared input cases (N ids) and 92 own cases (E ids).
- Part 4's headings: **Edition 2 cases, E59 to E92 (S06 to S08).** line 152.
- Per name: section 2, column edge cases.
- The check: code/edges_check_v14.py e19171305bb52189 with --card (case ids E<n> or N<n>).

## 7. Tests (card part 5, lines 249 to 305)

The test rows of part 5 (the first cell, its line, and the card's words, quoted, cut at 200 characters):

| test | card line | the card says |
|---|---|---|
| T1 Edge cases | 255 | "the 92 cases through code/prove_STREAM_HEALTH_v3.py (job 7004): the 84 planted as real files in the readers' forms and klines files (edition 1's 58, E66, E68 to E92), read through day() at m or at() a" |
| Breaks | 256 | "one rule's line replaced, recompiled in every pool worker by the initializer, on the 84 planted cases (job 7004) / all 24 caught: edition 1's 11 (received_by_e 4, down_at_threshold 7, alive_open 2, no" |
| T2 Two readings | 257 | "code/edges_check_v14.py --selftest with code/oracle_STREAM_HEALTH_v3.py on this card (the real cases read packs_l0b and extcheck with numpy, never through the producer) / SELFTEST: ALL EXPECTATIONS HO" |
| T3 Real days | 258 | "every row against the recompute of drive_STREAM_HEALTH_day_v4.py (rules 1 to 24 written again: numpy on the pack files the producer used, the raw logs and GDELT lines, and the klines JSON); --census: " |
| T4 Stamps and empties | 259 | "every row of T3 through stamp_rows; every value of its kind / 53,280 rows stamped each day, 0 faults (20 Jul, 21 Jul, 17 Sep)" |
| T5 Same bytes | 260 | "day() twice in two processes / 20 Jul e4ba6f5704b8d286 both runs (EQUAL); 21 Jul 4934c1c718af6c04 (EQUAL); 17 Sep f73568cac1edd847 (EQUAL)" |
| T6 Levels | 261 | "from T3 / S06 above 0 at 4 minute ends of 20 Jul (06:35 48 coins, 9,024 trades; 09:02 20, 37; 15:56 50, 10,165; 15:57 27, 399: 145 coin-minutes, 19,625 trades, the census's own), 7 of 21 Jul (00:15 43" |
| T1 Edge cases | 269 | "the 58 cases planted as real files in the readers' forms, read through day() at m or at() at m + s (code/prove_STREAM_HEALTH_v1.py 7d249df0a04c0705, job 6425) / T1 STREAM_HEALTH: 58 cases, 0 failing: " |
| Breaks | 270 | "one rule's line replaced, recompiled in every pool worker by the initializer (job 6425) / all 11 caught: received_by_e (4 cases fail: E3, E26, E29, E41), down_at_threshold (7), alive_open (2), no_d1 (" |
| T2 Two readings | 271 | "code/edges_check_v14.py --selftest with code/oracle_STREAM_HEALTH_v1.py da016612850620d1 (job 6425 on this card's draft 73d2b93d09ccf1b9; again in the workspace on this file) / SELFTEST: ALL EXPECTATI" |
| T3 Real days | 272 | "17 Sep and 20 Jul, every row of every setting, stream and minute against the independent recompute (work_SHL/drive_STREAM_HEALTH_day_v2.py 19ff052fbc9b9226, recompute(): the rules of part 3 written ag" |
| T3 catch test | 273 | "two days with recorded outages, every row (job 6442) / 14 Jul: 48,960 rows, 0 differences; DOWN minutes: quotes 22, book_snapshot_25 22, derivative_ticker 28, liquidations 11 (12:46 to 12:56: past 924" |
| T4 Stamps and empties | 274 | "every row of T3 through stamp_rows / 48,960 rows stamped each day, 0 faults (17 Sep, 20 Jul, 14 Jul)" |
| T5 Same bytes | 275 | "day() twice in two processes / 20 Jul 79b4af87ea414d5a both runs (EQUAL); 17 Sep f2e1828875252c68 both runs (EQUAL)" |
| T6 Levels | 276 | "from T3 / DOWN minutes on the built days: 0 on 17 Sep and on 20 Jul (no stream down); QUIET minutes: liquidations 226 (17 Sep) and 478 (20 Jul), fires 263 and 553; gdelt empty NO_FILE all of 17 Sep (n" |

Files part 5 names, with their sha16 on disk today:

| file | sha16 | card lines |
|---|---|---|
| code/analyze_silence_v3.py | NOT IN code/ | 282 |
| code/combine_silence_v2.py | NOT IN code/ | 282 |
| code/drive_STREAM_HEALTH_day_v2.py | NOT IN code/ | 272 |
| code/drive_STREAM_HEALTH_day_v3.py | NOT IN code/ | 251 |
| code/drive_STREAM_HEALTH_day_v4.py | NOT IN code/ | 251, 258 |
| code/edges_check_v14.py | e19171305bb52189 | 257, 271 |
| code/l0b_write_v1.py | 6f2f1dbd37ef68f7 | 263 |
| code/measure_silence_v1.py | NOT IN code/ | 282 |
| code/measure_silence_v2.py | NOT IN code/ | 282 |
| code/oracle_STREAM_HEALTH_v1.py | da016612850620d1 | 271 |
| code/oracle_STREAM_HEALTH_v2.py | be16a2cf646d0094 | 251 |
| code/oracle_STREAM_HEALTH_v3.py | 4dc3a9aab8e4ad2c | 251, 257 |
| code/prod_STREAM_HEALTH_v2.py | 7ba23dd2f6bb1592 | 251 |
| code/prod_STREAM_HEALTH_v3.py | 6a726e4aa225de79 | 251 |
| code/prove_STREAM_HEALTH_v1.py | 7d249df0a04c0705 | 269 |
| code/prove_STREAM_HEALTH_v2.py | dec164ebaff31eec | 251 |
| code/prove_STREAM_HEALTH_v3.py | 5b03c1c31d309016 | 251, 255 |
| work_AB1/packs_COIN_C2_5155 | DIR | 258 |
| work_SHL/JOB | a name pattern in the card (the text goes on with '<'), not one file | 265 |
| work_SHL/drive_STREAM_HEALTH_day_v2.py | 19ff052fbc9b9226 | 272 |
| work_SHP/JOB | a name pattern in the card (the text goes on with '<'), not one file | 249 |
| work_SHP/drive_STREAM_HEALTH_day_v4.py | c62a19be86c0f623 | 251 |

Runner jobs part 5 names, and their logs:

| job | log | card lines |
|---|---|---|
| 6310 | orch1_20260817/runner/Q_JUDGE/logs/6310_judge_SHL_ms_trades_junjul.status; orch1_20260817/runner/Q_JUDGE/logs/6310_judge_SHL_ms_trades_junjul.log | 282 |
| 6311 | orch1_20260817/runner/Q_BUILD/logs/6311_judge_SHL_ms_trades_sep.status; orch1_20260817/runner/Q_BUILD/logs/6311_judge_SHL_ms_trades_sep.log | 282 |
| 6312 | orch1_20260817/runner/Q_HEAVY/logs/6312_judge_SHL_ms_bt_jun.status; orch1_20260817/runner/Q_HEAVY/logs/6312_judge_SHL_ms_bt_jun.log | 282 |
| 6313 | orch1_20260817/runner/Q_V1/logs/6313_judge_SHL_ms_bt_jul.log; orch1_20260817/runner/Q_V1/logs/6313_judge_SHL_ms_bt_jul.status | 282 |
| 6314 | orch1_20260817/runner/Q_V2/logs/6314_judge_SHL_ms_bt_sep.status; orch1_20260817/runner/Q_V2/logs/6314_judge_SHL_ms_bt_sep.log | 282 |
| 6315 | orch1_20260817/runner/Q_V3/logs/6315_judge_SHL_ms_qu_junjul.log; orch1_20260817/runner/Q_V3/logs/6315_judge_SHL_ms_qu_junjul.status | 282 |
| 6316 | orch1_20260817/runner/Q_FAST/logs/6316_judge_SHL_ms_qu_sep.status; orch1_20260817/runner/Q_FAST/logs/6316_judge_SHL_ms_qu_sep.log | 282 |
| 6317 | orch1_20260817/runner/Q_JUDGE/logs/6317_judge_SHL_ms_bs_jun.status; orch1_20260817/runner/Q_JUDGE/logs/6317_judge_SHL_ms_bs_jun.log | 282 |
| 6318 | orch1_20260817/runner/Q_V1/logs/6318_judge_SHL_ms_bs_jul.status; orch1_20260817/runner/Q_V1/logs/6318_judge_SHL_ms_bs_jul.log | 282 |
| 6319 | orch1_20260817/runner/Q_V1/logs/6319_judge_SHL_ms_bs_sep.status; orch1_20260817/runner/Q_V1/logs/6319_judge_SHL_ms_bs_sep.log | 282 |
| 6320 | orch1_20260817/runner/Q_V3/logs/6320_judge_SHL_ms_light.log; orch1_20260817/runner/Q_V3/logs/6320_judge_SHL_ms_light.status | 282 |
| 6425 | orch1_20260817/runner/Q_FAST/logs/6425_judge_SHL_t1_breaks.log; orch1_20260817/runner/Q_FAST/logs/6425_judge_SHL_t1_breaks.status | 269, 270, 271 |
| 6426 | orch1_20260817/runner/Q_V1/logs/6426_judge_SHL_t3_l0b_20260720.log; orch1_20260817/runner/Q_V1/logs/6426_judge_SHL_t3_l0b_20260720.status | 272, 278 |
| 6427 | orch1_20260817/runner/Q_FAST/logs/6427_judge_SHL_t3_l0b_20260917.log; orch1_20260817/runner/Q_FAST/logs/6427_judge_SHL_t3_l0b_20260917.status | 272, 278 |
| 6442 | orch1_20260817/runner/Q_JUDGE/logs/6442_judge_SHL_catch_0713_0714.status; orch1_20260817/runner/Q_JUDGE/logs/6442_judge_SHL_catch_0713_0714.log | 273 |
| 6987 | orch1_20260817/runner/Q_V1/logs/6987_judge_SHP_t1_breaks.log; orch1_20260817/runner/Q_V1/logs/6987_judge_SHP_t1_breaks.status | 251 |
| 6988 | orch1_20260817/runner/Q_V2/logs/6988_judge_SHP_t3_20260720.status; orch1_20260817/runner/Q_V2/logs/6988_judge_SHP_t3_20260720.log | 251 |
| 6989 | orch1_20260817/runner/Q_V3/logs/6989_judge_SHP_t3_20260721.log; orch1_20260817/runner/Q_V3/logs/6989_judge_SHP_t3_20260721.status | 251 |
| 6990 | orch1_20260817/runner/Q_BUILD/logs/6990_judge_SHP_t3_20260917.log; orch1_20260817/runner/Q_BUILD/logs/6990_judge_SHP_t3_20260917.status | 251 |
| 6998 | orch1_20260817/runner/Q_JUDGE/logs/6998_judge_l0b_STREAM_HEALTH_20260720.log; orch1_20260817/runner/Q_JUDGE/logs/6998_judge_l0b_STREAM_HEALTH_20260720.status | 263 |
| 6999 | orch1_20260817/runner/Q_BUILD/logs/6999_judge_l0b_STREAM_HEALTH.log; orch1_20260817/runner/Q_BUILD/logs/6999_judge_l0b_STREAM_HEALTH.status | 263 |
| 7004 | orch1_20260817/runner/Q_JUDGE/logs/7004_judge_SHP_t1_breaks_v3.status; orch1_20260817/runner/Q_JUDGE/logs/7004_judge_SHP_t1_breaks_v3.log | 255, 256 |
| 7005 | orch1_20260817/runner/Q_JUDGE/logs/7005_judge_SHP_t3v4_20260720.log; orch1_20260817/runner/Q_JUDGE/logs/7005_judge_SHP_t3v4_20260720.status | 258 |
| 7006 | orch1_20260817/runner/Q_FAST/logs/7006_judge_SHP_t3v4_20260721.status; orch1_20260817/runner/Q_FAST/logs/7006_judge_SHP_t3v4_20260721.log | 258 |
| 7007 | orch1_20260817/runner/Q_HEAVY/logs/7007_judge_SHP_t3v4_20260917.status; orch1_20260817/runner/Q_HEAVY/logs/7007_judge_SHP_t3v4_20260917.log | 258 |

Heartbeat lines named: hb/SHP.txt.

## 8. Interfaces: who reads STREAM_HEALTH, and how

| reader | what it reads | how | source |
|---|---|---|---|
| the UI | every name, per coin | u2_read.py 9e36daa49433e596 reads volat_l0b/<D> (by_coin/) | L0B_READERS_AUDIT_V1.md a2c7aea1c2de2448 line 32; UI_EVERY_METRIC_V1.md 10d26a8e60f7f1b8 (20 and 21 Jul: 44,245 of 44,245 producer and name pairs found) |

- registers/L0B_READERS_AUDIT_V1.md a2c7aea1c2de2448 lines naming STREAM_HEALTH: -.
- An import row says which edition's code the reader loads; ARCH_A1_V1.md and registers/A1_EDITION_USE_V1.md 8cb0638a01931ed5 show what such a row can mean for the values (A1).
- The card's own readers: part 1, "Who reads it today" (section 1).
- No producer edition in force, driver or V23 needs column reads STREAM_HEALTH: no producer reads it today.
- The engine: no file ARC read records the engine reading STREAM_HEALTH's built files (as ARCH_A1_V1.md section 8).

## 9. Build and days

- Every build and rebuild goes through code/day_build_v32.py f531637918e240c6 on the editions register (registers/DAY_BUILD_HOWTO_V4.md 7548cdd613ea1a71). STREAM_HEALTH's driver: work_SHP/drive_STREAM_HEALTH_day_v4.py c62a19be86c0f623, arguments '{D} --ro ${DATA_DRIVE}/judge_scratch/packs_l0b --own {PN} --workers 4 --t3 --l0b-root {ROOT}', packs style pn_root, MEM 15,200 MB (V23 row STREAM_HEALTH).
- The editions of STREAM_HEALTH in code/:

| file | sha16 | written UTC | status |
|---|---|---|---|
| code/prod_STREAM_HEALTH_v1.py | 5cb06f2907a8bf59 | 2026-10-05T12:23:18Z | older |
| code/prod_STREAM_HEALTH_v2.py | 7ba23dd2f6bb1592 | 2026-10-05T21:44:36Z | older |
| code/prod_STREAM_HEALTH_v3.py | 6a726e4aa225de79 | 2026-10-05T22:03:12Z | in force (V23) |

- The days, from each day folder's parts/STREAM_HEALTH.manifest.tsv (read 2026-10-06T10:35:55Z; a final is the folder volat_l0b/<D> points to):

| day | folder | edition | rows | coins | STREAM_HEALTH.tsv.gz sha16 | t5_hash | verdict | written UTC | sealed |
|---|---|---|---|---|---|---|---|---|---|
| 20260706 | 20260706_r3 | not built | - | - | - | - | - | - | yes |
| 20260707 | 20260707_r3 | not built | - | - | - | - | - | - | yes |
| 20260708 | 20260708_r3 | not built | - | - | - | - | - | - | yes |
| 20260709 | 20260709_r3 | not built | - | - | - | - | - | - | yes |
| 20260710 | 20260710_r3 | not built | - | - | - | - | - | - | yes |
| 20260711 | 20260711_r3 | not built | - | - | - | - | - | - | yes |
| 20260712 | 20260712_r3 | not built | - | - | - | - | - | - | yes |
| 20260713 | 20260713_r3 | not built | - | - | - | - | - | - | yes |
| 20260714 | 20260714_r3 | not built | - | - | - | - | - | - | yes |
| 20260715 | 20260715_r3 | not built | - | - | - | - | - | - | yes |
| 20260716 | 20260716_r3 | not built | - | - | - | - | - | - | yes |
| 20260717 | 20260717_r3 | not built | - | - | - | - | - | - | yes |
| 20260718 | 20260718_r3 | not built | - | - | - | - | - | - | yes |
| 20260719 | 20260719_r3 | not built | - | - | - | - | - | - | yes |
| 20260720 | 20260720_r3 | prod_STREAM_HEALTH_v3.py | 53,280 | 11 | d35cf3a7f6caefd0 | e4ba6f5704b8d286 | EQUAL | 2026-10-05T22:37:48Z | yes |
| 20260721 | 20260721_r5 | prod_STREAM_HEALTH_v3.py | 53,280 | 11 | 0390f2498a8e4ea2 | 4934c1c718af6c04 | NO_T5 | 2026-10-06T00:29:23Z | yes |
| 20260722 | 20260722 | not built | - | - | - | - | - | - | no |
| 20260917 | 20260917 | prod_STREAM_HEALTH_v3.py | 53,280 | 11 | 12fcb844b6fa741d | f73568cac1edd847 | EQUAL | 2026-10-05T22:38:00Z | no (no SEAL file) |

- NO_T5: no test hash is recorded for that day; EQUAL: the day's hash equals the recorded T5 (UI_DATA_INTERFACE_V2 line 106).

## 10. STREAM_HEALTH's baseline rows (what the push check will read)

The rows STREAM_HEALTH gets in the s2 table of the unit testbed/value_audit/ARCHITECTURE.md (ARCH_A1_V1.md section 12, form A, ruled). Sealed UTC = the file's modification time (stat, UTC). The first row is this file; its sha16 is written in the unit table, as a file cannot hold its own hash.

| piece | path (from this folder) | sha16 | sealed UTC | test that proves it | receipt | does | use when | reads | writes | calls |
|---|---|---|---|---|---|---|---|---|---|---|
| STREAM_HEALTH architecture V1 | registers/ARCH_STREAM_HEALTH_V1.md | (in the unit table) | (when written) | the owner's ruling of the form (ARCH_A1_V1.md section 13, ruled 6 Oct 10:1xZ) | hb/ARC.txt, ARC PACKAGE DONE | STREAM_HEALTH's architecture: every name to its card lines; inputs, outputs, edge cases, tests, readers, days | before reading or changing STREAM_HEALTH | the registers it names | - | - |
| STREAM_HEALTH card V2 | registers/CARD_STREAM_HEALTH_V2.md | ee67062422a365e0 | 2026-10-05T22:40:23Z | T2 (edges_check_v14 --card) | card part 5 | STREAM_HEALTH's definition, five parts | before reading or changing STREAM_HEALTH | - | - | - |
| STREAM_HEALTH settings V3 | registers/SETTINGS_STREAM_HEALTH_V3.tsv | ec8ed70d24fba861 | 2026-10-05T22:03:12Z | T1, T2 | card part 5 | the settings as data | read by code/prod_STREAM_HEALTH_v3.py | - | - | - |
| STREAM_HEALTH edges V3 | registers/EDGES_STREAM_HEALTH_V3.tsv | 15062ef997ff3a91 | 2026-10-05T22:03:12Z | T2 | card part 5 | the 92 edge cases as data | T1 and T2 | - | - | - |
| STREAM_HEALTH oracle_STREAM_HEALTH_v1.py | code/oracle_STREAM_HEALTH_v1.py | da016612850620d1 | 2026-10-05T12:23:18Z | named in card part 5 | card part 5, lines 271 | oracle_STREAM_HEALTH_v1.py (SHL for the JUDGE lane, 5 Oct 2026). PAPER F258. THE INDEPENDENT READING of STREAM_HEALTH, w | the tests of card part 5 | - | - | - |
| STREAM_HEALTH oracle_STREAM_HEALTH_v2.py | code/oracle_STREAM_HEALTH_v2.py | be16a2cf646d0094 | 2026-10-05T21:44:36Z | named in card part 5 | card part 5, lines 251 | oracle_STREAM_HEALTH_v2.py (SHP for the JUDGE lane, 5 Oct 2026, board 1z). PAPER F258. THE INDEPENDENT READING of STREAM | the tests of card part 5 | - | - | - |
| STREAM_HEALTH oracle_STREAM_HEALTH_v3.py | code/oracle_STREAM_HEALTH_v3.py | 4dc3a9aab8e4ad2c | 2026-10-05T22:03:12Z | named in card part 5 | card part 5, lines 251, 257 | oracle_STREAM_HEALTH_v3.py (SHP for the JUDGE lane, 5 Oct 2026 22:0xZ, board 1z). PAPER F258. = oracle_STREAM_HEALTH_v2. | the tests of card part 5 | - | - | - |
| STREAM_HEALTH prod_STREAM_HEALTH_v1.py | code/prod_STREAM_HEALTH_v1.py | 5cb06f2907a8bf59 | 2026-10-05T12:23:18Z | - | - | prod_STREAM_HEALTH_v1.py (SHL for the JUDGE lane, 5 Oct 2026). PAPER F258. THE PRODUCER STREAM_HEALTH, edition 1, from | history; never for a new build | - | - | - |
| STREAM_HEALTH prod_STREAM_HEALTH_v2.py | code/prod_STREAM_HEALTH_v2.py | 7ba23dd2f6bb1592 | 2026-10-05T21:44:36Z | - | - | prod_STREAM_HEALTH_v2.py (SHP for the JUDGE lane, 5 Oct 2026, board 1z). PAPER F258. THE PRODUCER STREAM_HEALTH, edition | history; never for a new build | - | - | - |
| STREAM_HEALTH prod_STREAM_HEALTH_v3.py | code/prod_STREAM_HEALTH_v3.py | 6a726e4aa225de79 | 2026-10-05T22:03:12Z | T1 to T5 (card part 5) | card part 5, lines 249 on | prod_STREAM_HEALTH_v3.py (SHP for the JUDGE lane, 5 Oct 2026 22:0xZ, board 1z). PAPER F258. = prod_STREAM_HEALTH_v2.py ( | the edition in force (L0B_EDITIONS_V23) | - | - | paths_v1, prod_reader_book_snapshot_25_v1, prod_reader_book_ticker_v2, prod_reader_derivative_ticker_v2, prod_reader_fire_list_v1, prod_reader_hl_derivative_ticker_v1, prod_reader_liquidations_v7, prod_reader_news_v1, prod_reader_quotes_v2, prod_reader_trades_v1, prod_stamper_v2 |
| STREAM_HEALTH prove_STREAM_HEALTH_v1.py | code/prove_STREAM_HEALTH_v1.py | 7d249df0a04c0705 | 2026-10-05T12:23:18Z | named in card part 5 | card part 5, lines 269 | prove_STREAM_HEALTH_v1.py (SHL for the JUDGE lane, 5 Oct 2026). PAPER F258. T1 and the breaks of STREAM_HEALTH (step 3): | the tests of card part 5 | - | - | - |
| STREAM_HEALTH prove_STREAM_HEALTH_v2.py | code/prove_STREAM_HEALTH_v2.py | dec164ebaff31eec | 2026-10-05T21:44:36Z | named in card part 5 | card part 5, lines 251 | prove_STREAM_HEALTH_v2.py (SHP for the JUDGE lane, 5 Oct 2026, board 1z). PAPER F258. T1 and the breaks of STREAM_HEALTH | the tests of card part 5 | - | - | - |
| STREAM_HEALTH prove_STREAM_HEALTH_v3.py | code/prove_STREAM_HEALTH_v3.py | 5b03c1c31d309016 | 2026-10-05T22:03:12Z | named in card part 5 | card part 5, lines 251, 255 | prove_STREAM_HEALTH_v3.py (SHP for the JUDGE lane, 5 Oct 2026 22:0xZ, board 1z). PAPER F258. = prove_STREAM_HEALTH_v2.py | the tests of card part 5 | - | - | - |

Not rows (outside the repo, on the WDBLACK drive; ARCH_A1_V1.md open choice 3 A): the driver work_SHP/drive_STREAM_HEALTH_day_v4.py c62a19be86c0f623; work_SHL/drive_STREAM_HEALTH_day_v2.py 19ff052fbc9b9226; work_SHP/drive_STREAM_HEALTH_day_v4.py c62a19be86c0f623.
The shared pieces it runs on get their rows in the unit's SHARED table: code/paths_v1.py, code/prod_reader_book_snapshot_25_v1.py, code/prod_reader_book_ticker_v2.py, code/prod_reader_derivative_ticker_v2.py, code/prod_reader_fire_list_v1.py, code/prod_reader_hl_derivative_ticker_v1.py, code/prod_reader_liquidations_v7.py, code/prod_reader_news_v1.py, code/prod_reader_quotes_v2.py, code/prod_reader_trades_v1.py, code/prod_stamper_v2.py; the checker code/edges_check_v14.py and the builder code/day_build_v32.py.

## 11. Every edition of STREAM_HEALTH (the baseline of 7 Oct 2026)

Generated 2026-10-07T19:17Z by work_JUDGE/docs/arch_baseline_v3.py 28c116384d02e97a from registers/PRODUCER_EDITIONS.tsv b8cfa057f77ef30c (its 179 rows) and code/. The same rows are in REGISTER.tsv (editions.*).

**In force:** row 110 (2026-10-07T13:20:21Z, INSTALL): prod_STREAM_HEALTH_v5.py c8c42187315ea9a7; driver ${DATA_DRIVE}/judge_scratch/work_A1E/speed/sh/drivers/drive_STREAM_HEALTH_day_v7.py 0d6f82f3411b0324; card CARD_STREAM_HEALTH_V4.md 99979669df1dd48b; status IN.

### 11a. Every installed row of STREAM_HEALTH, oldest first

| row | installed (UTC) | kind | edition | sha16 | driver | driver sha16 | card | status | the installer's pass record | the newest part of the row's note |
|---|---|---|---|---|---|---|---|---|---|---|
| 34 | 2026-10-07T00:39:53Z | SEED | prod_STREAM_HEALTH_v3.py | 6a726e4aa225de79 | drive_STREAM_HEALTH_day_v4.py | c62a19be86c0f623 | CARD_STREAM_HEALTH_V2.md | IN | SEED L0B_EDITIONS_E1_DRAFT_V8.tsv 176debbdb7a95b5a READY (E1R: Wed Oct 7 00:31:39 UTC 2026 E) | V19: STREAM_HEALTH edition 2 (SHP PACKAGE DONE 22:43:09Z: S06 to S08; CARD_STREAM_HEALTH_V2 ee67062422a365e0); 21 Jul proven by SHP job 7006 (T5 4934c1c718af6c04 EQUAL); 20 Jul built in place by SHP |
| 85 | 2026-10-07T09:59:08Z | INSTALL | prod_STREAM_HEALTH_v4.py | 9bb4365dc5201e5d | drive_STREAM_HEALTH_day_v5.py | b41a505e74cc0ac2 | CARD_STREAM_HEALTH_V3.md | IN | INSTALL PASS STREAM_HEALTH prod_STREAM_HEALTH_v4.py 9bb4365dc5201e5d jobs 8739,8743,8766; card CARD_STREAM_HEALTH_V3.md 638d22ad256f5d44 | STREAM_HEALTH edition 3 (A1E SH3; CARD_STREAM_HEALTH_V3 r2: edition 2 + rule 28, an event stream is never DOWN by its own silence, OPEN-8 B, OPEN-9 A; ARCH_STREAM_HEALTH_V2): 20 Jul 3 rows change (23:02, the liquidations S01 DOWN to QUIET, S02 and S05 stale false), every other row equal to edition 2 ... |
| 110 | 2026-10-07T13:20:21Z | INSTALL | prod_STREAM_HEALTH_v5.py | c8c42187315ea9a7 | drive_STREAM_HEALTH_day_v7.py | 0d6f82f3411b0324 | CARD_STREAM_HEALTH_V4.md | IN | INSTALL PASS STREAM_HEALTH prod_STREAM_HEALTH_v5.py c8c42187315ea9a7 jobs 8893,8898; card CARD_STREAM_HEALTH_V4.md 99979669df1dd48b | STREAM_HEALTH code edition 5 (A1E SPEED spE; CARD_STREAM_HEALTH_V4: no rule changed, THE DIGEST): the 21 Jul r7 member was 164.6 s wall, cpu 81.6 s, peak 10,251 MB; now 2.1 s wall, 1.9 s cpu, 254 MB; T5 bodies EQUAL 20 Jul r7 1326fc0bb76b93dc and 21 Jul r7 758d814a882055e0 (the text sha16 differs on ... |

### 11b. Every code file of its edition family in code/ (installed or not)

| file | sha16 | installed in rows | the file's own first line |
|---|---|---|---|
| prod_STREAM_HEALTH_v1.py | 5cb06f2907a8bf59 | never | prod_STREAM_HEALTH_v1.py (SHL for the JUDGE lane, 5 Oct 2026). PAPER F258. THE PRODUCER STREAM_HEALTH, edition 1, from |
| prod_STREAM_HEALTH_v2.py | 7ba23dd2f6bb1592 | never | prod_STREAM_HEALTH_v2.py (SHP for the JUDGE lane, 5 Oct 2026, board 1z). PAPER F258. THE PRODUCER STREAM_HEALTH, edition 2 = edition 1 |
| prod_STREAM_HEALTH_v3.py | 6a726e4aa225de79 | 34 | prod_STREAM_HEALTH_v3.py (SHP for the JUDGE lane, 5 Oct 2026 22:0xZ, board 1z). PAPER F258. = prod_STREAM_HEALTH_v2.py (7ba23dd2f6bb1592) |
| prod_STREAM_HEALTH_v4.py | 9bb4365dc5201e5d | 85 | prod_STREAM_HEALTH_v4.py (A1E for the JUDGE, 7 Oct 2026, PAPER F258; FOR A1E 06:09:26Z, the owner:
| prod_STREAM_HEALTH_v5.py | c8c42187315ea9a7 | 110 | prod_STREAM_HEALTH_v5.py (A1E for the JUDGE, 7 Oct 2026, PAPER F258; SPEED spE: FOR A1E 11:05:18Z, FOR ALL 11:18:54Z, BUILD_FOLDER_V1 |

A new edition of STREAM_HEALTH adds its row to PRODUCER_EDITIONS (the installer) and a new edition of this document whose section 0 names its sha16 (arch_check) and whose section 11 adds the row.
