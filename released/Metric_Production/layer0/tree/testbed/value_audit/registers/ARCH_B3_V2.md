# B3 trade_count: the architecture document (edition 2)

Edition 2 of this document (the JUDGE, 7 Oct 2026, PAPER F258) = ARCH_B3_V1.md 9d9701f5a2665043 with ONLY section 11 added (every edition of B3, the owner 21:05 Berlin). Sections 0 to 10 are unchanged.

ARC for the JUDGE, 6 Oct 2026, PAPER F258. Board PLAN_v58 item 4b. The form: registers/ARCH_A1_V1.md 9539daf3e0259a9b (the template; its section 13 ruled 6 Oct 10:1xZ, choices 1 to 5 A).

How to read this file: it points, it never defines; every definition is a line of the card, given by its line number; every fact names its source (a file with its sha16, a line, a job, a folder). A gap is written as a gap. Paths as in ARCH_A1_V1.md: code/ and registers/ of testbed/value_audit; work_<lane>/ is ${DATA_DRIVE}/judge_scratch/work_<lane>/; volat_l0b/<D> is the day's final folder. Written by one-off shell commands from the files named; no generator file is saved.

## 0. In force (registers/L0B_EDITIONS_V23.tsv 1ebab7f340067d30, row B3)

| piece | file | sha16 |
|---|---|---|
| card (edition 4, 231 lines) | registers/CARD_B3_V4.md | bdb2503e8091dc5a |
| settings | registers/SETTINGS_B3_V2.tsv | 92b562944b63de03 |
| edge cases (48) | registers/EDGES_B3_V1.tsv | 625b13d769f27385 |
| producer | code/prod_B3_v2.py | 20653ca19629f7b0 |
| the list of its names (6) | registers/METRIC_CLOCK_FIFTHS_V2.tsv, lines 207 to 212 | f0d591017d6df718 |
| day driver | work_DB2/drivers_v1/drive_l0b_B3_v2_day.py | 8c147fe5db236db7 |

Kind basic, needs -, status IN, MEM 4,000 MB, 22.7 s on 20 Jul (V23 row B3: kind, needs, status, mem_mb, seconds_20jul).

## 1. What it is (card part 1, lines 5 to 62)

| question | card lines |
|---|---|
| What it is | 7 to 8 |
| What it is used for | 9 to 10 |
| How to read it | 11 to 17 |
| Who reads it today, and by what rule | 18 to 24 |
| The five decisions | 25 to 34 |
| The settings | 35 to 50 |
| The scale and the limits (measured, 17 Sep 2026, T6) | 51 to 62 |

## 2. The metrics: 6 names in the register, each pointed to its card lines

Every name follows the card's processing rules (part 3, lines 95 to 133). Columns, each from its file:
- register line: its row in registers/METRIC_CLOCK_FIFTHS_V2.tsv f0d591017d6df718 (kind, unit, scope, clock, fifths, purpose, sources);
- definition: the line of its setting in the card's settings table;
- purpose: the card's "What it is used for" line, then the other part 1 lines that name the setting ("S01 to S06" names each of them);
- named in parts 2 and 3: the lines that name the setting, and for a variant the lines that name its word (for example strict_off);
- edge cases: the cases of EDGES_B3_V1.tsv whose targets column names the setting; for a variant, the cases whose variants column states it (its code, for example V-COV for .coverage);
- clock ruled / built: the register's columns clock_needed and clock_today;
- old names: the setting row's old-names column (the old record's names; never a source of a value);
- built 21 Jul: the name is in the name list of volat_l0b/20260721 (20260721_r5), parts/B3.manifest.tsv.

| name | register line | definition: card line | purpose: card lines | named in parts 2 and 3: card lines | edge cases (count) | clock ruled / built | fifths | old names | built 21 Jul |
|---|---|---|---|---|---|---|---|---|---|
| S01 | 207 | 39 | 7, 9, 12, 15, 22, 29, 59 | 76, 106, 108, 121 | E1 E2 E3 E4 E7 E12 E15 E22 E23 E24 E26 E28 E30 E32 E36 E38 E46 E50 E51 E101 E119 E120 (22) | 60 s / 60 s | YES | EF.ef_trades_n_1m | yes |
| S02 | 208 | 40 | 7, 9, 12, 13, 15, 22, 45, 46, 55, 59 | 76, 90, 106, 108, 121, 129, 130 | E1 E2 E3 E4 E7 E8 E9 E12 E15 E16 E17 E21 E22 E23 E24 E25 E26 E28 E30 E32 E36 E37 E38 E40 E46 E47 E50 E51 E101 E102 E105 E106 E107 E109 E110 E113 E114 E115 E116 E117 E119 E120 E121 (43) | 60 s / 60 s | YES | m9_trades_n, CUBE_EXTRA.trades_n_kline_1m | yes |
| S03 | 209 | 41 | 7, 9, 13, 15, 22, 56 | 76, 90, 106, 109, 121, 131 | E1 E2 E3 E4 E7 E12 E15 E22 E23 E24 E26 E28 E30 E32 E36 E38 E50 E101 E109 E110 E111 E112 E113 E119 (24) | 60 s / 60 s | YES | CUBE_EXTRA.aggtrades_n_1m | yes |
| S03.order_off | 210 | 41 | 7, 9, 13, 15, 22, 56 | 76, 90, 106, 109, 121, 131 | E110 (1) | 60 s / 60 s | YES | - | yes |
| S04 | 211 | 42 | 7, 9, 14, 15, 22, 33, 57, 60 | 69, 76, 90, 106, 110, 117, 121, 132 | E1 E2 E3 E4 E7 E8 E9 E12 E15 E16 E17 E21 E22 E23 E24 E25 E26 E28 E30 E32 E36 E37 E38 E40 E47 E50 E51 E101 E102 E103 E104 E105 E106 E107 E108 E114 E115 E121 (38) | 60 s / 60 s | YES | EF.ef_volbase | yes |
| S04.seen_at_e_off | 212 | 42 | 7, 9, 14, 15, 22, 33, 57, 60 | 69, 76, 90, 106, 110, 117, 121, 132 | E23 E24 E25 E37 E105 E106 E107 E114 (8) | 60 s / 60 s | YES | - | yes |

Notes, each with its source:
- 6 of the 6 register names are built on 21 Jul.
- Ruling 5 (DEFINITIONS_OWED_20261005.md bf5c67a0c8af4b52, ruled: keep 23, drop 48, as each row marks): section 7 "Built today on a JUDGE reading where the record has no words (values exist; the owner confirms or changes)": #58 "B3 CUBE.tick_n" dropped (card line 3, 45, 129, 228).

## 3. Inputs (card part 2, lines 63 to 94)

- Part 2's headings: **Inputs** line 65; **Outputs** line 75.
- Producers it needs in a day build (V23 column needs, read from their built parts): -.
- Producer code its edition names (grep of code/prod_B3_v2.py): prod_B3_v1 (NOT the edition in force: prod_B3_v2.py); prod_stamper_v2.
- Its driver work_DB2/drivers_v1/drive_l0b_B3_v2_day.py (sha16 on disk 8c147fe5db236db7) names: prod_B3_v1 (NOT the edition in force: prod_B3_v2.py); prod_B3_v2 (the edition in force).
- Its driver's NEEDS lines: "NEEDS = {'trades_v1': [-1, 0], 'reader_v6': [-2, -1, 0]}" / "for rdir, offs in sorted(NEEDS.items()):".
- Code of code/ it imports: paths_v1.py e76599a8904cc60c, prod_reader_liquidations_v6.py 8566228f82a32839, prod_reader_trades_v1.py 926b7ff5dfa16411, prod_stamper_v2.py 3dbca3dc161f813a.
- Settings files its code names: SETTINGS_B3_V2.tsv.
- The inputs of the 21 Jul final (volat_l0b/20260721 = 20260721_r5, parts/B3.inputs.tsv):

| kind | name | sha16 |
|---|---|---|
| job | 7030 | - |
| driver | drive_l0b_B3_v2_day.py | 8c147fe5db236db7 |
| driver | day_build_v30.py | 8ffa5df3558da5a6 |
| edition | prod_B3_v2.py | 20653ca19629f7b0 |
| settings | SETTINGS_B3_V2.tsv | 92b562944b63de03 |
| marker | trades_v1_20260720 | 6756a55419bd73cc |
| marker | trades_v1_20260721 | 582e6d2232dab31f |
| marker | liquidations_v6_20260719 | ab1b3c97ffb1e426 |
| marker | liquidations_v6_20260720 | fb6bab549056ee7e |
| marker | liquidations_v6_20260721 | 55feee6a80f492da |
| links | packs_7030_B3_20260721 | - |
| writer | l0b_write_v2.py | 42623d6e674bd988 |

## 4. Outputs (card part 2, lines 63 to 94)

- Part 2's output lines: **Outputs** line 75.
- Files of a built day, in volat_l0b/<D> (the form: registers/UI_DATA_INTERFACE_V2.md d11555ed2dc665d1, section 2): B3.tsv.gz (header 'name coin as_of_us value known_at_us stale empty_reason flags'); parts/B3.manifest.tsv (edition, rows, names, coins, file sha16, t5_hash, verdict, the name list); parts/B3.inputs.tsv; by_coin/<COIN>.tsv.gz; MANIFEST_<D>.tsv and SEAL_<D>.tsv.
- Size, from parts/B3.manifest.tsv of each day folder: 432,000 rows, 6 names, 50 coins on 20260706, 20260707, 20260708, 20260709, 20260710, 20260711, 20260712, 20260713, 20260714, 20260715, 20260716, 20260717, 20260718, 20260719, 20260720, 20260721; 414,720 rows, 6 names, 48 coins on 20260917.
- registers/UI_DATA_INTERFACE_V2.md lines naming B3: 148, 235, 520, 521, 522.

## 5. How it is computed (card part 3, lines 95 to 133)

- Part 3's headings: **Source.** line 97; **Processing.** line 106; **Open choices, ruled by the JUDGE (applied; for the owner).** line 128.
- In the code: 36 lines marked '# M:' (36 different names) in code/prod_B3_v2.py (grep).
- Lines of the card holding the word OPEN: -.

## 6. Edge cases (card part 4, lines 134 to 195; registers/EDGES_B3_V1.tsv 625b13d769f27385)

- 48 cases in EDGES_B3_V1.tsv: 0 shared input cases (N ids) and 48 own cases (E ids).
- Part 4's headings: **Shared: the stream cases of A1's card, by A1's id, with B3's answers.** line 138; **B3's own cases: every boundary of rules 1 to 15.** line 171.
- Per name: section 2, column edge cases.
- The check: code/edges_check_v14.py e19171305bb52189 with --card (case ids E<n> or N<n>).

## 7. Tests (card part 5, lines 196 to 231)

The test rows of part 5 (the first cell, its line, and the card's words, quoted, cut at 200 characters):

| test | card line | the card says |
|---|---|---|
| T1 Edge cases | 200 | "each case of EDGES_B3_V1.tsv planted as real files (plant_B_v1.py) and run through prod_B3_v2.py (edition 3; prod_B3_v1.py for edition 2): day() at m, at() at a fire / every target gives its exact ans" |
| T2 Two readings | 201 | "each case through the independent reading oracle_B3_v1.py (edges_check_v10.py --selftest) / it equals the hand answer" |
| T3 Real day | 202 | "17 Sep 2026: every setting at every minute end, BTC, ETH and a thin coin, against the independent reading run on the raw rows / every value equal, every difference explained" |
| T4 Stamps and empties | 203 | "every value of the day through stamp_rows / the 8 stamps filled; empty never 0; known_at never after as_of" |
| T5 Same bytes | 204 | "day() run twice / the same hash" |
| T6 Scale | 205 | "from T3 / the per-coin scale written into part 1 (the next edition)" |
| T2 | 213 | "edges_check_v10.py --selftest: ALL EXPECTATIONS HOLD; EDGES B3: 48 cases, 4 settings: PASS (4.7 s)" |
| T1 | 214 | "prove_B3_v1.py --root plants_B3_r1 --workers 3: 48 cases planted (15.3 s), PASS (40.1 s)" |
| Breaks | 215 | "5 of 5 caught: rule 1 window start included (11 failures in 3 cases); rule 1 received by e dropped (9 in 4); rule 4 half to even (2 in 2); rule 3 blocks without the price (1 in 2); rule 6 span B dropp" |
| T3 | 216 | "17 Sep, BTC, ETH and ATOM, every setting and variant at every minute end against oracle_B3_v1.py run on the raw rows (read apart with pandas, dollars exact from the strings): 25,920 coin-minutes, 0 di" |
| T4 | 217 | "414,720 rows stamped, 30 empty, 0 faults; the stamper refuses a value beside a reason, an empty value without one and a known_at after as_of" |
| T5 | 218 | "day() twice: 50d252ced8af8e5f and 50d252ced8af8e5f: the same" |
| Time | 219 | "day(20260917): 414,720 rows in 9.6 s with 3 workers (48 coins, 145 source files)" |
| T6 | 220 | "part 1, the scale" |

Files part 5 names, with their sha16 on disk today:

| file | sha16 | card lines |
|---|---|---|
| code/edges_check_v10.py | d6b578d2a0a39f88 | 201, 213 |
| code/edges_check_v14.py | e19171305bb52189 | 223 |
| code/oracle_B3_v1.py | a72b5655510a0708 | 201, 216 |
| code/oracle_B3_v2.py | b5e01101d9d7de59 | 222, 226 |
| code/plant_B_v1.py | bccc2fc481b21bb2 | 200 |
| code/prod_B3_v1.py | f32ca953b62aa6b1 | 200, 209 |
| code/prod_B3_v2.py | 20653ca19629f7b0 | 200, 222 |
| code/prove_B3_v1.py | eb021ecc643d9352 | 214 |
| code/prove_B3_v2.py | 094eb72fa407fd12 | 222 |
| code/t345_B_P1A_v2.py | NOT IN code/ | 227 |
| work_P1A/breaks_B_P1A.py | a7311999a3e3ac13 | 225 |
| work_P1A/t345_B_P1A_v2.py | ec20bd4e568a5e6e | 227 |
| work_P1A/t3_B_P1A.py | 236a8f69fcb879f9 | 226 |

Runner jobs part 5 names, and their logs:

| job | log | card lines |
|---|---|---|
| 5961 | orch1_20260817/runner/Q_BUILD/logs/5961_judge_P1A_B3v2_tests.log; orch1_20260817/runner/Q_BUILD/logs/5961_judge_P1A_B3v2_tests.status | 222, 227 |
| 5983 | orch1_20260817/runner/Q_V1/logs/5983_judge_P1A_B3v2_real.status; orch1_20260817/runner/Q_V1/logs/5983_judge_P1A_B3v2_real.log | 222, 227 |
| 5994 | orch1_20260817/runner/Q_V3/logs/5994_judge_l0b_B3.log; orch1_20260817/runner/Q_V3/logs/5994_judge_l0b_B3.status | 230 |
| 5995 | orch1_20260817/runner/Q_V1/logs/5995_judge_l0b_B3_20260720.status; orch1_20260817/runner/Q_V1/logs/5995_judge_l0b_B3_20260720.log | 230 |

## 8. Interfaces: who reads B3, and how

| reader | what it reads | how | source |
|---|---|---|---|
| FIFTHS (prod_FIFTHS_v6.py) | B3's built part | handed in by the day build | V23 row FIFTHS, column needs: B3 |
| HEALTH (prod_HEALTH_v5.py) | B3's built part | handed in by the day build | V23 row HEALTH, column needs: B3 |
| the UI | every name, per coin | u2_read.py 9e36daa49433e596 reads volat_l0b/<D> (by_coin/) | L0B_READERS_AUDIT_V1.md a2c7aea1c2de2448 line 32; UI_EVERY_METRIC_V1.md 10d26a8e60f7f1b8 (20 and 21 Jul: 44,245 of 44,245 producer and name pairs found) |

- Name only, no import line (a docstring, a comment or a string; nothing read through it): the edition or driver of B2 names prod_B3_v1.
- registers/L0B_READERS_AUDIT_V1.md a2c7aea1c2de2448 lines naming B3: 86.
- An import row says which edition's code the reader loads; ARCH_A1_V1.md and registers/A1_EDITION_USE_V1.md 8cb0638a01931ed5 show what such a row can mean for the values (A1).
- The card's own readers: part 1, "Who reads it today" (section 1).
- The engine: no file ARC read records the engine reading B3's built files (as ARCH_A1_V1.md section 8).

## 9. Build and days

- Every build and rebuild goes through code/day_build_v32.py f531637918e240c6 on the editions register (registers/DAY_BUILD_HOWTO_V4.md 7548cdd613ea1a71). B3's driver: work_DB2/drivers_v1/drive_l0b_B3_v2_day.py 8c147fe5db236db7, arguments '{D} {J}', packs style driver_links, MEM 4,000 MB (V23 row B3).
- The editions of B3 in code/:

| file | sha16 | written UTC | status |
|---|---|---|---|
| code/prod_B3_v1.py | f32ca953b62aa6b1 | 2026-10-04T20:36:48Z | older |
| code/prod_B3_v2.py | 20653ca19629f7b0 | 2026-10-05T09:11:19Z | in force (V23) |

- The days, from each day folder's parts/B3.manifest.tsv (read 2026-10-06T10:35:55Z; a final is the folder volat_l0b/<D> points to):

| day | folder | edition | rows | coins | B3.tsv.gz sha16 | t5_hash | verdict | written UTC | sealed |
|---|---|---|---|---|---|---|---|---|---|
| 20260706 | 20260706_r3 | prod_B3_v2.py | 432,000 | 50 | dba221f578f3e625 | 34ffb009e89dbd12 | NO_T5 | 2026-10-05T23:16:08Z | yes |
| 20260707 | 20260707_r3 | prod_B3_v2.py | 432,000 | 50 | 0bcbfb9af0e4ca16 | f132c7a9c8edb060 | NO_T5 | 2026-10-05T23:16:17Z | yes |
| 20260708 | 20260708_r3 | prod_B3_v2.py | 432,000 | 50 | 6f5726f0b6bf0349 | 9bc590a0579600ee | NO_T5 | 2026-10-05T23:16:20Z | yes |
| 20260709 | 20260709_r3 | prod_B3_v2.py | 432,000 | 50 | b8f5906c2aa1c890 | a681f1a0853eebdc | NO_T5 | 2026-10-05T23:16:19Z | yes |
| 20260710 | 20260710_r3 | prod_B3_v2.py | 432,000 | 50 | 13923c383700e4bd | e826035bfc8e6cc7 | NO_T5 | 2026-10-05T23:16:27Z | yes |
| 20260711 | 20260711_r3 | prod_B3_v2.py | 432,000 | 50 | eb4e2feadc6cd744 | e04292e580bda949 | NO_T5 | 2026-10-05T23:16:33Z | yes |
| 20260712 | 20260712_r3 | prod_B3_v2.py | 432,000 | 50 | 289762f6ae9af85b | 001e9b182406ae2e | NO_T5 | 2026-10-05T23:16:34Z | yes |
| 20260713 | 20260713_r3 | prod_B3_v2.py | 432,000 | 50 | 2df74868ce46eac1 | 2d6cb34f3f65c3bb | NO_T5 | 2026-10-05T23:16:36Z | yes |
| 20260714 | 20260714_r3 | prod_B3_v2.py | 432,000 | 50 | 8b42537b3a366b4e | 876efaecdd23cd07 | NO_T5 | 2026-10-05T23:16:37Z | yes |
| 20260715 | 20260715_r3 | prod_B3_v2.py | 432,000 | 50 | ec03db3abb9b1454 | 425d944274ca790c | NO_T5 | 2026-10-05T23:16:50Z | yes |
| 20260716 | 20260716_r3 | prod_B3_v2.py | 432,000 | 50 | 87dbba758eface27 | b1f8a108af1fe2b0 | NO_T5 | 2026-10-05T23:16:50Z | yes |
| 20260717 | 20260717_r3 | prod_B3_v2.py | 432,000 | 50 | 21499bde71fbf6df | d9e4bb56dd2011ad | NO_T5 | 2026-10-05T23:16:51Z | yes |
| 20260718 | 20260718_r3 | prod_B3_v2.py | 432,000 | 50 | 1e39d746652a1558 | b9c9dbc5505f1e66 | NO_T5 | 2026-10-05T23:16:50Z | yes |
| 20260719 | 20260719_r3 | prod_B3_v2.py | 432,000 | 50 | 58262f7cf405b857 | 3c3241749fc25fb0 | NO_T5 | 2026-10-05T23:16:51Z | yes |
| 20260720 | 20260720_r3 | prod_B3_v2.py | 432,000 | 50 | 64d54d5be12f95d8 | 86af7c3591026a68 | NO_T5 | 2026-10-06T00:18:35Z | yes |
| 20260721 | 20260721_r5 | prod_B3_v2.py | 432,000 | 50 | d66d110672b782a4 | 40fb0515eaea93eb | NO_T5 | 2026-10-06T00:29:12Z | yes |
| 20260722 | 20260722 | not built | - | - | - | - | - | - | no |
| 20260917 | 20260917 | prod_B3_v2.py | 414,720 | 48 | d525bdd9969653a7 | 50d252ced8af8e5f | EQUAL | 2026-10-05T09:35:09Z | no (no SEAL file) |

- NO_T5: no test hash is recorded for that day; EQUAL: the day's hash equals the recorded T5 (UI_DATA_INTERFACE_V2 line 106).

## 10. B3's baseline rows (what the push check will read)

The rows B3 gets in the s2 table of the unit testbed/value_audit/ARCHITECTURE.md (ARCH_A1_V1.md section 12, form A, ruled). Sealed UTC = the file's modification time (stat, UTC). The first row is this file; its sha16 is written in the unit table, as a file cannot hold its own hash.

| piece | path (from this folder) | sha16 | sealed UTC | test that proves it | receipt | does | use when | reads | writes | calls |
|---|---|---|---|---|---|---|---|---|---|---|
| B3 architecture V1 | registers/ARCH_B3_V1.md | (in the unit table) | (when written) | the owner's ruling of the form (ARCH_A1_V1.md section 13, ruled 6 Oct 10:1xZ) | hb/ARC.txt, ARC PACKAGE DONE | B3's architecture: every name to its card lines; inputs, outputs, edge cases, tests, readers, days | before reading or changing B3 | the registers it names | - | - |
| B3 card V4 | registers/CARD_B3_V4.md | bdb2503e8091dc5a | 2026-10-05T10:10:02Z | T2 (edges_check_v14 --card) | card part 5 | B3's definition, five parts | before reading or changing B3 | - | - | - |
| B3 settings V2 | registers/SETTINGS_B3_V2.tsv | 92b562944b63de03 | 2026-10-05T09:11:19Z | T1, T2 | card part 5 | the settings as data | read by code/prod_B3_v2.py | - | - | - |
| B3 edges V1 | registers/EDGES_B3_V1.tsv | 625b13d769f27385 | 2026-10-04T19:42:30Z | T2 | card part 5 | the 48 edge cases as data | T1 and T2 | - | - | - |
| B3 oracle_B3_v1.py | code/oracle_B3_v1.py | a72b5655510a0708 | 2026-10-04T19:42:30Z | named in card part 5 | card part 5, lines 201, 216 | oracle_B3_v1.py (the JUDGE, 4 Oct 2026). PAPER F258. STEP 3 (test): THE INDEPENDENT READING OF B3 trade_count (CARD_B3_V | the tests of card part 5 | - | - | - |
| B3 oracle_B3_v2.py | code/oracle_B3_v2.py | b5e01101d9d7de59 | 2026-10-05T09:11:19Z | named in card part 5 | card part 5, lines 222, 226 | oracle_B3_v2.py (P1A for the JUDGE, 5 Oct 2026; edition 2 = oracle_B3_v1.py a72b5655510a0708, every rule unchanged, for  | the tests of card part 5 | - | - | - |
| B3 prod_B3_v1.py | code/prod_B3_v1.py | f32ca953b62aa6b1 | 2026-10-04T20:36:48Z | - | - | prod_B3_v1.py (the JUDGE, 4 Oct 2026). PAPER F258. STEP 2 (build): THE PRODUCER OF B3 trade_count, written from its card | history; never for a new build | - | - | - |
| B3 prod_B3_v2.py | code/prod_B3_v2.py | 20653ca19629f7b0 | 2026-10-05T09:11:19Z | T1 to T5 (card part 5) | card part 5, lines 196 on | prod_B3_v2.py (P1A for the JUDGE, 5 Oct 2026; edition 2 = prod_B3_v1.py f32ca953b62aa6b1 reading the settings of edition | the edition in force (L0B_EDITIONS_V23) | - | - | paths_v1, prod_reader_liquidations_v6, prod_reader_trades_v1, prod_stamper_v2 |
| B3 prove_B3_v1.py | code/prove_B3_v1.py | eb021ecc643d9352 | 2026-10-04T20:36:48Z | named in card part 5 | card part 5, lines 214 | prove_B3_v1.py (the JUDGE, 4 Oct 2026). PAPER F258. Edition 1 = a copy of prove_A1_v2.py (1b8bc7000655f7f8) with the pro | the tests of card part 5 | - | - | - |
| B3 prove_B3_v2.py | code/prove_B3_v2.py | 094eb72fa407fd12 | 2026-10-05T09:11:19Z | named in card part 5 | card part 5, lines 222 | prove_B3_v2.py (P1A for the JUDGE, 5 Oct 2026; edition 2 = prove_B3_v1.py eb021ecc643d9352 run on the producer of editio | the tests of card part 5 | - | - | - |

Not rows (outside the repo, on the WDBLACK drive; ARCH_A1_V1.md open choice 3 A): the driver work_DB2/drivers_v1/drive_l0b_B3_v2_day.py 8c147fe5db236db7; work_P1A/breaks_B_P1A.py a7311999a3e3ac13; work_P1A/t345_B_P1A_v2.py ec20bd4e568a5e6e; work_P1A/t3_B_P1A.py 236a8f69fcb879f9.
The shared pieces it runs on get their rows in the unit's SHARED table: code/paths_v1.py, code/prod_reader_liquidations_v6.py, code/prod_reader_trades_v1.py, code/prod_stamper_v2.py; the checker code/edges_check_v14.py and the builder code/day_build_v32.py.

## 11. Every edition of B3 (the baseline of 7 Oct 2026)

Generated 2026-10-07T19:17Z by work_JUDGE/docs/arch_baseline_v3.py 28c116384d02e97a from registers/PRODUCER_EDITIONS.tsv b8cfa057f77ef30c (its 179 rows) and code/. The same rows are in REGISTER.tsv (editions.*).

**In force:** row 9 (2026-10-07T00:39:53Z, SEED): prod_B3_v2.py 20653ca19629f7b0; driver ${DATA_DRIVE}/judge_scratch/work_DB2/drivers_v1/drive_l0b_B3_v2_day.py 8c147fe5db236db7; card CARD_B3_V4.md bdb2503e8091dc5a; status IN.

### 11a. Every installed row of B3, oldest first

| row | installed (UTC) | kind | edition | sha16 | driver | driver sha16 | card | status | the installer's pass record | the newest part of the row's note |
|---|---|---|---|---|---|---|---|---|---|---|
| 9 | 2026-10-07T00:39:53Z | SEED | prod_B3_v2.py | 20653ca19629f7b0 | drive_l0b_B3_v2_day.py | 8c147fe5db236db7 | CARD_B3_V4.md | IN | SEED L0B_EDITIONS_E1_DRAFT_V8.tsv 176debbdb7a95b5a READY (E1R: Wed Oct 7 00:31:39 UTC 2026 E) | V3: WORK work_DAYB/links -> work_DB2/links |

### 11b. Every code file of its edition family in code/ (installed or not)

| file | sha16 | installed in rows | the file's own first line |
|---|---|---|---|
| prod_B3_v1.py | f32ca953b62aa6b1 | never | prod_B3_v1.py (the JUDGE, 4 Oct 2026). PAPER F258. STEP 2 (build): THE PRODUCER OF B3 trade_count, written from its card |
| prod_B3_v2.py | 20653ca19629f7b0 | 9 | prod_B3_v2.py (P1A for the JUDGE, 5 Oct 2026; edition 2 = prod_B3_v1.py f32ca953b62aa6b1 reading the settings of edition 2, SETTINGS_B3_V2.tsv, where CUBE.tick_n is dropped by the owner's ruling 5 of 5 Oct 2026; no rule changed). PAPER F258. STEP 2 (build): THE PRODUCER OF B3 trade_count, written fr ... |

A new edition of B3 adds its row to PRODUCER_EDITIONS (the installer) and a new edition of this document whose section 0 names its sha16 (arch_check) and whose section 11 adds the row.
