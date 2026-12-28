# B2 vpin: the architecture document (edition 2)

Edition 2 of this document (the JUDGE, 7 Oct 2026, PAPER F258) = ARCH_B2_V1.md 18203b59b3ca7b8c with ONLY section 11 added (every edition of B2, the owner 21:05 Berlin). Sections 0 to 10 are unchanged.

ARC for the JUDGE, 6 Oct 2026, PAPER F258. Board PLAN_v58 item 4b. The form: registers/ARCH_A1_V1.md 9539daf3e0259a9b (the template; its section 13 ruled 6 Oct 10:1xZ, choices 1 to 5 A).

How to read this file: it points, it never defines; every definition is a line of the card, given by its line number; every fact names its source (a file with its sha16, a line, a job, a folder). A gap is written as a gap. Paths as in ARCH_A1_V1.md: code/ and registers/ of testbed/value_audit; work_<lane>/ is ${DATA_DRIVE}/judge_scratch/work_<lane>/; volat_l0b/<D> is the day's final folder. Written by one-off shell commands from the files named; no generator file is saved.

## 0. In force (registers/L0B_EDITIONS_V23.tsv 1ebab7f340067d30, row B2)

| piece | file | sha16 |
|---|---|---|
| card (edition 5, 207 lines) | registers/CARD_B2_V5.md | 2cf525c8b8f1e195 |
| settings | registers/SETTINGS_B2_V1.tsv | f4c509715e960810 |
| edge cases (39) | registers/EDGES_B2_V3.tsv | 1c3b7b5ce6380f40 |
| producer | code/prod_B2_v1.py | 4db4f27894c16938 |
| the list of its names (8) | registers/METRIC_CLOCK_FIFTHS_V2.tsv, lines 199 to 206 | f0d591017d6df718 |
| day driver | work_DB2/drivers_v2/drive_l0b_B2_day.py | a63e9bf2050a17e4 |

Kind basic, needs -, status IN, MEM 4,400 MB, 11.9 s on 20 Jul (V23 row B2: kind, needs, status, mem_mb, seconds_20jul).

## 1. What it is (card part 1, lines 5 to 62)

| question | card lines |
|---|---|
| What it is | 7 to 8 |
| What it is used for | 9 to 10 |
| How to read it | 11 to 17 |
| Who reads it today, and by what rule | 18 to 27 |
| The five decisions | 28 to 37 |
| The settings | 38 to 51 |
| The scale and the limits (measured, 17 Sep 2026, T6) | 52 to 62 |

## 2. The metrics: 8 names in the register, each pointed to its card lines

Every name follows the card's processing rules (part 3, lines 95 to 128). Columns, each from its file:
- register line: its row in registers/METRIC_CLOCK_FIFTHS_V2.tsv f0d591017d6df718 (kind, unit, scope, clock, fifths, purpose, sources);
- definition: the line of its setting in the card's settings table;
- purpose: the card's "What it is used for" line, then the other part 1 lines that name the setting ("S01 to S06" names each of them);
- named in parts 2 and 3: the lines that name the setting, and for a variant the lines that name its word (for example strict_off);
- edge cases: the cases of EDGES_B2_V3.tsv whose targets column names the setting; for a variant, the cases whose variants column states it (its code, for example V-COV for .coverage);
- clock ruled / built: the register's columns clock_needed and clock_today;
- old names: the setting row's old-names column (the old record's names; never a source of a value);
- built 21 Jul: the name is in the name list of volat_l0b/20260721 (20260721_r5), parts/B2.manifest.tsv.

| name | register line | definition: card line | purpose: card lines | named in parts 2 and 3: card lines | edge cases (count) | clock ruled / built | fifths | old names | built 21 Jul |
|---|---|---|---|---|---|---|---|---|---|
| S01 | 199 | 42 | 7, 9, 16, 26, 61 | 76, 90, 108, 112, 117 | E1 E2 E4 E24 E28 E30 E46 E50 E211 (9) | 60 s / 60 s | YES | EF.ef_vpin_1000t_20b | yes |
| S01.mean_off | 200 | 42 | 7, 9, 16, 26, 61 | 76, 90, 108, 112, 117, 124 | none (0) | 60 s / 60 s | YES | - | yes |
| S01.seen_at_e_off | 201 | 42 | 7, 9, 16, 26, 61 | 76, 90, 108, 112, 117, 126 | none (0) | 60 s / 60 s | YES | - | yes |
| S02 | 202 | 43 | 7, 9, 16, 26, 56, 61 | 76, 90, 108, 112, 114, 117 | E1 E2 E3 E4 E5 E7 E9 E15 E16 E21 E22 E23 E24 E26 E28 E30 E32 E36 E38 E40 E46 E50 E51 E201 E202 E203 E204 E205 E206 E207 E208 E209 E210 E211 E212 (35) | 60 s / 60 s | YES | CUBE.vpin | yes |
| S02.mean_off | 203 | 43 | 7, 9, 16, 26, 56, 61 | 76, 90, 108, 112, 114, 117, 124 | E3 E28 E201 E203 (4) | 60 s / 60 s | YES | - | yes |
| S02.seen_at_e_off | 204 | 43 | 7, 9, 16, 26, 56, 61 | 76, 90, 108, 112, 114, 117, 126 | E5 E23 E24 E208 E209 E212 (6) | 60 s / 60 s | YES | - | yes |
| S03 | 205 | 44 | 7, 9, 15, 16, 22, 23, 24, 25, 32, 34, 54, 58, 60 | 76, 84, 90, 93, 114, 115, 117, 120 | E1 E2 E3 E4 E5 E6 E15 E16 E22 E28 E30 E31 E32 E33 E39 E40 E50 E51 E204 E206 E211 E212 (22) | 60 s / 60 s | YES | one_sided_flow | yes |
| S03.coverage | 206 | 44 | 7, 9, 15, 16, 22, 23, 24, 25, 32, 34, 54, 58, 60 | 76, 84, 90, 93, 114, 115, 117, 120 | E2 E4 E15 E22 E31 E33 E39 E204 E206 (9) | 60 s / 60 s | NO | - | yes |

Notes, each with its source:
- 8 of the 8 register names are built on 21 Jul.
- Fifths NO (register column fifths): 1 names: S03.coverage.
- Ruling 5 (DEFINITIONS_OWED_20261005.md bf5c67a0c8af4b52, ruled: keep 23, drop 48, as each row marks): no row of that file is this producer's.

## 3. Inputs (card part 2, lines 63 to 94)

- Part 2's headings: **Inputs** line 65; **Outputs** line 75.
- Producers it needs in a day build (V23 column needs, read from their built parts): -.
- Producer code its edition names (grep of code/prod_B2_v1.py): prod_B3_v1 (NOT the edition in force: prod_B3_v2.py); prod_stamper_v2.
- Its driver work_DB2/drivers_v2/drive_l0b_B2_day.py (sha16 on disk a63e9bf2050a17e4) names: prod_B2_v1 (the edition in force).
- Its driver's NEEDS lines: "# DB2 (5 Oct 2026, 14:2xZ): ${DATA_DRIVE}/judge_scratch/work_DB2/drivers_v1/drive_l0b_B2_day.py 9ccc9bcc5d0b447b with NEEDS widened to registers/L0B_READER_MAP_V1.tsv (the days the producer reads; 17 Jul job 6641: this driver's reader built 50 liquidations_v6 packs of a day from the raw files, th" / "NEEDS = {'trades_v1': [-1, 0], 'reader_v6': [-2, -1, 0]}" / "for rdir, offs in sorted(NEEDS.items()):".
- Code of code/ it imports: paths_v1.py e76599a8904cc60c, prod_reader_liquidations_v6.py 8566228f82a32839, prod_reader_trades_v1.py 926b7ff5dfa16411, prod_stamper_v2.py 3dbca3dc161f813a.
- Settings files its code names: SETTINGS_B2_V1.tsv.
- The inputs of the 21 Jul final (volat_l0b/20260721 = 20260721_r5, parts/B2.inputs.tsv):

| kind | name | sha16 |
|---|---|---|
| job | 7030 | - |
| driver | drive_l0b_B2_day.py | a63e9bf2050a17e4 |
| driver | day_build_v30.py | 8ffa5df3558da5a6 |
| edition | prod_B2_v1.py | 4db4f27894c16938 |
| settings | SETTINGS_B2_V1.tsv | f4c509715e960810 |
| marker | trades_v1_20260720 | 6756a55419bd73cc |
| marker | trades_v1_20260721 | 582e6d2232dab31f |
| marker | liquidations_v6_20260719 | ab1b3c97ffb1e426 |
| marker | liquidations_v6_20260720 | fb6bab549056ee7e |
| marker | liquidations_v6_20260721 | 55feee6a80f492da |
| links | packs_7030_B2_20260721 | - |
| writer | l0b_write_v2.py | 42623d6e674bd988 |

## 4. Outputs (card part 2, lines 63 to 94)

- Part 2's output lines: **Outputs** line 75.
- Files of a built day, in volat_l0b/<D> (the form: registers/UI_DATA_INTERFACE_V2.md d11555ed2dc665d1, section 2): B2.tsv.gz (header 'name coin as_of_us value known_at_us stale empty_reason flags'); parts/B2.manifest.tsv (edition, rows, names, coins, file sha16, t5_hash, verdict, the name list); parts/B2.inputs.tsv; by_coin/<COIN>.tsv.gz; MANIFEST_<D>.tsv and SEAL_<D>.tsv.
- Size, from parts/B2.manifest.tsv of each day folder: 434,880 rows, 8 names, 51 coins on 20260706, 20260707, 20260708, 20260709, 20260710, 20260711, 20260712, 20260713, 20260714, 20260715, 20260716, 20260717, 20260718, 20260719, 20260720, 20260721; 417,600 rows, 8 names, 49 coins on 20260917.
- registers/UI_DATA_INTERFACE_V2.md lines naming B2: 147, 234, 517, 518, 519, 685.

## 5. How it is computed (card part 3, lines 95 to 128)

- Part 3's headings: **Source.** line 97; **Processing.** line 105; **Open choices, ruled by the JUDGE (applied; for the owner).** line 122.
- In the code: 34 lines marked '# M:' (34 different names) in code/prod_B2_v1.py (grep).
- Lines of the card holding the word OPEN: -.

## 6. Edge cases (card part 4, lines 129 to 181; registers/EDGES_B2_V3.tsv 1c3b7b5ce6380f40)

- 39 cases in EDGES_B2_V3.tsv: 0 shared input cases (N ids) and 39 own cases (E ids).
- Part 4's headings: **Shared: the stream cases of A1's card, by A1's id, with B2's answers.** line 133; **B2's own cases: every boundary of rules 1 to 15.** line 165.
- Per name: section 2, column edge cases.
- The check: code/edges_check_v14.py e19171305bb52189 with --card (case ids E<n> or N<n>).

## 7. Tests (card part 5, lines 182 to 207)

The test rows of part 5 (the first cell, its line, and the card's words, quoted, cut at 200 characters):

| test | card line | the card says |
|---|---|---|
| T1 Edge cases | 186 | "each case of EDGES_B2_V3.tsv planted as real files (plant_B_v2.py) and run through prod_B2_v1.py: day() at m, at() at a fire / every target gives its exact answer, flags, stated stamps and variants; a" |
| T2 Two readings | 187 | "each case through oracle_B2_v2.py (edges_check_v10.py --selftest) / it equals the hand answer" |
| T3 Real day | 188 | "17 Sep 2026: S01, S02 and their variants at every minute end for BTC, ETH and ATOM, against the independent reading run on the raw rows; S03 from those of every coin / every value equal, every differe" |
| T4 Stamps and empties | 189 | "every value of the day through stamp_rows / the 8 stamps filled; empty never 0; known_at never after as_of" |
| T5 Same bytes | 190 | "day() run twice / the same hash" |
| T6 Scale | 191 | "from T3 / the scale written into part 1 (the next edition)" |
| T2 | 199 | "edges_check_v10.py --selftest: ALL EXPECTATIONS HOLD; EDGES B2: 39 cases, 3 settings: PASS (5.5 s); again (4 Oct 23:18 UTC), edges_check_v10.py and edges_check_v14.py --card CARD_B2_V4.md --selftest: " |
| T1 | 200 | "39 cases planted and run through prod_B2_v1 (plants_B2/r1c, in short calls): PASS, 95.1 s of work; prove_B2_v1.py in one call was stopped by the shell. Again in one call (4 Oct 23:19 UTC): prove_B2_v1" |
| Breaks | 201 | "4 of 4 caught: rule 1 received by e dropped (3 failures, E2); rule 3 rounding cut instead of half up (3, E3 and E203); rule 9 the floor taken strictly (1, E204); rule 7 the span dropped (2, E208); the" |
| T3 | 202 | "17 Sep: S01, S02 and their variants of BTC, ETH and ATOM at every minute end against a recompute on the raw rows (t3_B2.py: real_tape_B.py, the window and buckets written apart): 25,920 coin-minutes, " |
| T4 | 203 | "417,600 rows stamped, 80 empty, 0 faults; the stamper refuses a value beside a reason, an empty value without one and a known_at after as_of (the same again, 4 Oct 23:21 UTC)" |
| T5 | 204 | "the day built twice (two folders of coin results): 018edb310ec5d9ab both; again, day() run twice in one call: 018edb310ec5d9ab and 018edb310ec5d9ab" |
| Time | 205 | "day(20260917): 417,600 rows; coin_job 17.9 to 22.7 s in one process over the 48 coins (summed over the calls); 145 source files; again in one call: 417,600 rows in 6.5 s with 3 workers" |
| T6 | 206 | "part 1, the scale" |

Files part 5 names, with their sha16 on disk today:

| file | sha16 | card lines |
|---|---|---|
| code/edges_check_v10.py | d6b578d2a0a39f88 | 187, 199 |
| code/edges_check_v14.py | e19171305bb52189 | 199 |
| code/oracle_B2_v2.py | 3d61c545c0952537 | 187 |
| code/plant_B_v2.py | fb1fadb5ca5534a9 | 186 |
| code/prod_B2_v1.py | 4db4f27894c16938 | 186 |
| code/prove_B2_v1.py | 6068cb463bddb281 | 195, 200 |

No runner job is named in part 5: the receipt of each result is the card's own part 5 (written by the lane that ran the tests).

## 8. Interfaces: who reads B2, and how

| reader | what it reads | how | source |
|---|---|---|---|
| FIFTHS (prod_FIFTHS_v6.py) | B2's built part | handed in by the day build | V23 row FIFTHS, column needs: B2 |
| HEALTH (prod_HEALTH_v5.py) | B2's built part | handed in by the day build | V23 row HEALTH, column needs: B2 |
| the UI | every name, per coin | u2_read.py 9e36daa49433e596 reads volat_l0b/<D> (by_coin/) | L0B_READERS_AUDIT_V1.md a2c7aea1c2de2448 line 32; UI_EVERY_METRIC_V1.md 10d26a8e60f7f1b8 (20 and 21 Jul: 44,245 of 44,245 producer and name pairs found) |

- registers/L0B_READERS_AUDIT_V1.md a2c7aea1c2de2448 lines naming B2: 86.
- An import row says which edition's code the reader loads; ARCH_A1_V1.md and registers/A1_EDITION_USE_V1.md 8cb0638a01931ed5 show what such a row can mean for the values (A1).
- The card's own readers: part 1, "Who reads it today" (section 1).
- The engine: no file ARC read records the engine reading B2's built files (as ARCH_A1_V1.md section 8).

## 9. Build and days

- Every build and rebuild goes through code/day_build_v32.py f531637918e240c6 on the editions register (registers/DAY_BUILD_HOWTO_V4.md 7548cdd613ea1a71). B2's driver: work_DB2/drivers_v2/drive_l0b_B2_day.py a63e9bf2050a17e4, arguments '{D} {J}', packs style driver_links, MEM 4,400 MB (V23 row B2).
- The editions of B2 in code/:

| file | sha16 | written UTC | status |
|---|---|---|---|
| code/prod_B2_v1.py | 4db4f27894c16938 | 2026-10-04T21:50:28Z | in force (V23) |

- The days, from each day folder's parts/B2.manifest.tsv (read 2026-10-06T10:35:55Z; a final is the folder volat_l0b/<D> points to):

| day | folder | edition | rows | coins | B2.tsv.gz sha16 | t5_hash | verdict | written UTC | sealed |
|---|---|---|---|---|---|---|---|---|---|
| 20260706 | 20260706_r3 | prod_B2_v1.py | 434,880 | 51 | 7bcdd8da86f54a83 | ee77c413618e5459 | NO_T5 | 2026-10-05T23:15:21Z | yes |
| 20260707 | 20260707_r3 | prod_B2_v1.py | 434,880 | 51 | 974a28dbcb05ab19 | f6c28dd62b0cbb75 | NO_T5 | 2026-10-05T23:15:21Z | yes |
| 20260708 | 20260708_r3 | prod_B2_v1.py | 434,880 | 51 | 684d43abba611fde | 8cef42cf4200364a | NO_T5 | 2026-10-05T23:15:21Z | yes |
| 20260709 | 20260709_r3 | prod_B2_v1.py | 434,880 | 51 | 1e5ff7eb4beab75a | 5bfddb58d8c85db8 | NO_T5 | 2026-10-05T23:15:20Z | yes |
| 20260710 | 20260710_r3 | prod_B2_v1.py | 434,880 | 51 | 4a3a7c5c47e439c3 | c50075c3e2b3919f | NO_T5 | 2026-10-05T23:15:39Z | yes |
| 20260711 | 20260711_r3 | prod_B2_v1.py | 434,880 | 51 | 8bb3e4dbd5f0717a | bf1daaa5e80ec5cc | NO_T5 | 2026-10-05T23:15:43Z | yes |
| 20260712 | 20260712_r3 | prod_B2_v1.py | 434,880 | 51 | 40a0965d4957c51f | c66fdf098f95a7f9 | NO_T5 | 2026-10-05T23:15:43Z | yes |
| 20260713 | 20260713_r3 | prod_B2_v1.py | 434,880 | 51 | 516c24fa045e8168 | 393bc930bd9b250f | NO_T5 | 2026-10-05T23:15:44Z | yes |
| 20260714 | 20260714_r3 | prod_B2_v1.py | 434,880 | 51 | 7bd71f642192730f | d8dfb2e7182e304d | NO_T5 | 2026-10-05T23:15:45Z | yes |
| 20260715 | 20260715_r3 | prod_B2_v1.py | 434,880 | 51 | 72eae8b8fa0f1ccd | 81170a855cbf984f | NO_T5 | 2026-10-05T23:15:45Z | yes |
| 20260716 | 20260716_r3 | prod_B2_v1.py | 434,880 | 51 | f89a0b9f5854ec7a | ff4f058a9b560cea | NO_T5 | 2026-10-05T23:15:57Z | yes |
| 20260717 | 20260717_r3 | prod_B2_v1.py | 434,880 | 51 | 387eac0fcc8014ac | 58e4ab89c7ddabd2 | NO_T5 | 2026-10-05T23:15:59Z | yes |
| 20260718 | 20260718_r3 | prod_B2_v1.py | 434,880 | 51 | 5435619feca7a9ba | ca95e36ee1c4baf8 | NO_T5 | 2026-10-05T23:15:59Z | yes |
| 20260719 | 20260719_r3 | prod_B2_v1.py | 434,880 | 51 | 3c437a1a629112ba | 5552ed16203afd62 | NO_T5 | 2026-10-05T23:15:59Z | yes |
| 20260720 | 20260720_r3 | prod_B2_v1.py | 434,880 | 51 | b860e70abcba94d2 | 6164b1ea29e283e7 | NO_T5 | 2026-10-06T00:18:03Z | yes |
| 20260721 | 20260721_r5 | prod_B2_v1.py | 434,880 | 51 | f1b05b7443dc785a | 008d861327c0c30f | NO_T5 | 2026-10-06T00:29:00Z | yes |
| 20260722 | 20260722 | not built | - | - | - | - | - | - | no |
| 20260917 | 20260917 | prod_B2_v1.py | 417,600 | 49 | 767d6bb433ebb625 | 018edb310ec5d9ab | EQUAL | 2026-10-05T05:51:47Z | no (no SEAL file) |

- NO_T5: no test hash is recorded for that day; EQUAL: the day's hash equals the recorded T5 (UI_DATA_INTERFACE_V2 line 106).

## 10. B2's baseline rows (what the push check will read)

The rows B2 gets in the s2 table of the unit testbed/value_audit/ARCHITECTURE.md (ARCH_A1_V1.md section 12, form A, ruled). Sealed UTC = the file's modification time (stat, UTC). The first row is this file; its sha16 is written in the unit table, as a file cannot hold its own hash.

| piece | path (from this folder) | sha16 | sealed UTC | test that proves it | receipt | does | use when | reads | writes | calls |
|---|---|---|---|---|---|---|---|---|---|---|
| B2 architecture V1 | registers/ARCH_B2_V1.md | (in the unit table) | (when written) | the owner's ruling of the form (ARCH_A1_V1.md section 13, ruled 6 Oct 10:1xZ) | hb/ARC.txt, ARC PACKAGE DONE | B2's architecture: every name to its card lines; inputs, outputs, edge cases, tests, readers, days | before reading or changing B2 | the registers it names | - | - |
| B2 card V5 | registers/CARD_B2_V5.md | 2cf525c8b8f1e195 | 2026-10-05T01:09:17Z | T2 (edges_check_v14 --card) | card part 5 | B2's definition, five parts | before reading or changing B2 | - | - | - |
| B2 settings V1 | registers/SETTINGS_B2_V1.tsv | f4c509715e960810 | 2026-10-04T21:11:06Z | T1, T2 | card part 5 | the settings as data | read by code/prod_B2_v1.py | - | - | - |
| B2 edges V3 | registers/EDGES_B2_V3.tsv | 1c3b7b5ce6380f40 | 2026-10-04T21:16:34Z | T2 | card part 5 | the 39 edge cases as data | T1 and T2 | - | - | - |
| B2 oracle_B2_v1.py | code/oracle_B2_v1.py | 8c594d283f3df113 | 2026-10-04T21:11:07Z | - | - | oracle_B2_v1.py (the JUDGE, 4 Oct 2026). PAPER F258. STEP 3 (test): THE INDEPENDENT READING OF B2 vpin (CARD_B2_V1.md, 1 | not named by the card in force or V23 | - | - | - |
| B2 oracle_B2_v2.py | code/oracle_B2_v2.py | 3d61c545c0952537 | 2026-10-04T21:15:51Z | named in card part 5 | card part 5, lines 187 | oracle_B2_v2.py (the JUDGE, 4 Oct 2026). PAPER F258. Edition 2 = edition 1 (8c594d283f3df113) with a value written witho | the tests of card part 5 | - | - | - |
| B2 prod_B2_v1.py | code/prod_B2_v1.py | 4db4f27894c16938 | 2026-10-04T21:50:28Z | T1 to T5 (card part 5) | card part 5, lines 182 on | prod_B2_v1.py (the JUDGE, 4 Oct 2026). PAPER F258. STEP 2 (build): THE PRODUCER OF B2 vpin, written from its card regist | the edition in force (L0B_EDITIONS_V23) | - | - | paths_v1, prod_reader_liquidations_v6, prod_reader_trades_v1, prod_stamper_v2 |
| B2 prove_B2_v1.py | code/prove_B2_v1.py | 6068cb463bddb281 | 2026-10-04T21:50:28Z | named in card part 5 | card part 5, lines 195, 200 | prove_B2_v1.py (the JUDGE, 4 Oct 2026). PAPER F258. Edition 1 = a copy of prove_A1_v2.py (1b8bc7000655f7f8) with the pro | the tests of card part 5 | - | - | - |

Not rows (outside the repo, on the WDBLACK drive; ARCH_A1_V1.md open choice 3 A): the driver work_DB2/drivers_v2/drive_l0b_B2_day.py a63e9bf2050a17e4.
The shared pieces it runs on get their rows in the unit's SHARED table: code/paths_v1.py, code/prod_reader_liquidations_v6.py, code/prod_reader_trades_v1.py, code/prod_stamper_v2.py; the checker code/edges_check_v14.py and the builder code/day_build_v32.py.

## 11. Every edition of B2 (the baseline of 7 Oct 2026)

Generated 2026-10-07T19:17Z by work_JUDGE/docs/arch_baseline_v3.py 28c116384d02e97a from registers/PRODUCER_EDITIONS.tsv b8cfa057f77ef30c (its 179 rows) and code/. The same rows are in REGISTER.tsv (editions.*).

**In force:** row 8 (2026-10-07T00:39:53Z, SEED): prod_B2_v1.py 4db4f27894c16938; driver ${DATA_DRIVE}/judge_scratch/work_DB2/drivers_v2/drive_l0b_B2_day.py a63e9bf2050a17e4; card CARD_B2_V5.md 2cf525c8b8f1e195; status IN.

### 11a. Every installed row of B2, oldest first

| row | installed (UTC) | kind | edition | sha16 | driver | driver sha16 | card | status | the installer's pass record | the newest part of the row's note |
|---|---|---|---|---|---|---|---|---|---|---|
| 8 | 2026-10-07T00:39:53Z | SEED | prod_B2_v1.py | 4db4f27894c16938 | drive_l0b_B2_day.py | a63e9bf2050a17e4 | CARD_B2_V5.md | IN | SEED L0B_EDITIONS_E1_DRAFT_V8.tsv 176debbdb7a95b5a READY (E1R: Wed Oct 7 00:31:39 UTC 2026 E) | V3: WORK work_DAYB/links -> work_DB2/links; V5: NEEDS widened (no pack built from the raw files when the shared one is there) |

### 11b. Every code file of its edition family in code/ (installed or not)

| file | sha16 | installed in rows | the file's own first line |
|---|---|---|---|
| prod_B2_v1.py | 4db4f27894c16938 | 8 | prod_B2_v1.py (the JUDGE, 4 Oct 2026). PAPER F258. STEP 2 (build): THE PRODUCER OF B2 vpin, written from its card registers/CARD_B2_V3.md |

A new edition of B2 adds its row to PRODUCER_EDITIONS (the installer) and a new edition of this document whose section 0 names its sha16 (arch_check) and whose section 11 adds the row.
