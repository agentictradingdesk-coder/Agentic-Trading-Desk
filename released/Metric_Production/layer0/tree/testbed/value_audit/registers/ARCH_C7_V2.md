# C7 market_dial: the architecture document (edition 2)

Edition 2 of this document (the JUDGE, 7 Oct 2026, PAPER F258) = ARCH_C7_V1.md 529cbfce08e6c8b1 with ONLY section 11 added (every edition of C7, the owner 21:05 Berlin). Sections 0 to 10 are unchanged.

ARC for the JUDGE, 6 Oct 2026, PAPER F258. Board PLAN_v58 item 4b. The form: registers/ARCH_A1_V1.md 9539daf3e0259a9b (the template; its section 13 ruled 6 Oct 10:1xZ, choices 1 to 5 A).

How to read this file: it points, it never defines; every definition is a line of the card, given by its line number; every fact names its source (a file with its sha16, a line, a job, a folder). A gap is written as a gap. Paths as in ARCH_A1_V1.md: code/ and registers/ of testbed/value_audit; work_<lane>/ is ${DATA_DRIVE}/judge_scratch/work_<lane>/; volat_l0b/<D> is the day's final folder. Written by one-off shell commands from the files named; no generator file is saved.

## 0. In force (registers/L0B_EDITIONS_V23.tsv 1ebab7f340067d30, row C7)

| piece | file | sha16 |
|---|---|---|
| card (edition 2, 204 lines) | registers/CARD_C7_V2.md | 39cd63ef724c3106 |
| settings | registers/SETTINGS_C7_V1.tsv | e1cda23230b7fb45 |
| edge cases (31) | registers/EDGES_C7_V1.tsv | c70542b305744efb |
| producer | code/prod_C7_v1.py | f30d00345f21806a |
| the list of its names (15) | registers/METRIC_CLOCK_FIFTHS_V2.tsv, lines 431 to 445 | f0d591017d6df718 |
| day driver | work_DB2/drivers_v1/drive_l0b_C7_day.py | 4f271ebced3635af |

Kind basic, needs -, status IN, MEM 10,500 MB, 78.6 s on 20 Jul (V23 row C7: kind, needs, status, mem_mb, seconds_20jul).

## 1. What it is (card part 1, lines 7 to 78)

| question | card lines |
|---|---|
| What it is | 9 to 10 |
| What it is used for | 11 to 12 |
| How to read it | 13 to 19 |
| Who reads it today, and by what rule | 20 to 39 |
| The five decisions | 40 to 49 |
| The settings | 50 to 62 |
| The scale and the limits | 63 to 78 |

## 2. The metrics: 15 names in the register, each pointed to its card lines

Every name follows the card's processing rules (part 3, lines 112 to 137). Columns, each from its file:
- register line: its row in registers/METRIC_CLOCK_FIFTHS_V2.tsv f0d591017d6df718 (kind, unit, scope, clock, fifths, purpose, sources);
- definition: the line of its setting in the card's settings table;
- purpose: the card's "What it is used for" line, then the other part 1 lines that name the setting ("S01 to S06" names each of them);
- named in parts 2 and 3: the lines that name the setting, and for a variant the lines that name its word (for example strict_off);
- edge cases: the cases of EDGES_C7_V1.tsv whose targets column names the setting; for a variant, the cases whose variants column states it (its code, for example V-COV for .coverage);
- clock ruled / built: the register's columns clock_needed and clock_today;
- old names: the setting row's old-names column (the old record's names; never a source of a value);
- built 21 Jul: the name is in the name list of volat_l0b/20260721 (20260721_r5), parts/C7.manifest.tsv.

| name | register line | definition: card line | purpose: card lines | named in parts 2 and 3: card lines | edge cases (count) | clock ruled / built | fifths | old names | built 21 Jul |
|---|---|---|---|---|---|---|---|---|---|
| S01 | 431 | 54 | 11, 24, 44, 46, 67 | 107, 119, 127 | E1 E2 E3 E4 E7 E8 E9 E16 E21 E21a E26 E26a E28 E30 E38 E40 E47 E48 E49 E50 E60 E61 E62 E63 E66 E67 E68 E68a E73 E74 (30) | 60 s / 60 s | YES | dial_1m | yes |
| S01.quotes_off | 432 | 54 | 11, 24, 44, 46, 67 | 107, 119, 127 | E74 (1) | 60 s / 60 s | YES | - | yes |
| S02 | 433 | 55 | 11, 25, 48, 68 | 107, 119, 127 | E1 E4 E28 E60 E62 (5) | 60 s / 60 s | YES | dial_5m | yes |
| S02.quotes_off | 434 | 55 | 11, 25, 48, 68 | 107, 119, 127 | none (0) | 60 s / 60 s | YES | - | yes |
| S03 | 435 | 56 | 11, 36, 69 | 107, 119, 127 | E1 E28 E60 (3) | 60 s / 60 s | YES | dial_10m | yes |
| S03.quotes_off | 436 | 56 | 11, 36, 69 | 107, 119, 127 | none (0) | 60 s / 60 s | YES | - | yes |
| S04 | 437 | 57 | 11, 26, 27, 28, 35, 44, 48, 70 | 107, 119, 127 | E1 E28 E60 (3) | 60 s / 60 s | YES | dial_15m | yes |
| S04.quotes_off | 438 | 57 | 11, 26, 27, 28, 35, 44, 48, 70 | 107, 119, 127 | none (0) | 60 s / 60 s | YES | - | yes |
| S05 | 439 | 58 | 11, 29, 44, 71 | 107, 119, 127 | E1 E28 E60 (3) | 60 s / 60 s | YES | dial_30m | yes |
| S05.quotes_off | 440 | 58 | 11, 29, 44, 71 | 107, 119, 127 | none (0) | 60 s / 60 s | YES | - | yes |
| S06 | 441 | 59 | 11, 29, 30, 31, 32, 44, 46, 72 | 107, 119, 127 | E1 E28 E60 E77 (4) | 60 s / 60 s | YES | dial_1h | yes |
| S06.quotes_off | 442 | 59 | 11, 29, 30, 31, 32, 44, 46, 72 | 107, 119, 127 | none (0) | 60 s / 60 s | YES | - | yes |
| S07 | 443 | 60 | 11, 31, 33, 34, 35, 44, 46, 73 | 107, 119, 125, 127 | E1 E7 E28 E50 E60 E77 (6) | 60 s / 60 s | YES | dial_2h | yes |
| S07.quotes_off | 444 | 60 | 11, 31, 33, 34, 35, 44, 46, 73 | 107, 119, 125, 127 | none (0) | 60 s / 60 s | YES | - | yes |
| S08 | 445 | 61 | 11, 36, 74 | 125 | E1 E9 E28 E50 (4) | 60 s / 60 s | NO | dial_pct30d | yes |

Notes, each with its source:
- 15 of the 15 register names are built on 21 Jul.
- Fifths NO (register column fifths): 1 names: S08.
- Ruling 5 (DEFINITIONS_OWED_20261005.md bf5c67a0c8af4b52, ruled: keep 23, drop 48, as each row marks): no row of that file is this producer's.

## 3. Inputs (card part 2, lines 79 to 111)

- Part 2's headings: **Inputs** line 81; **Outputs** line 92.
- Producers it needs in a day build (V23 column needs, read from their built parts): -.
- Producer code its edition names (grep of code/prod_C7_v1.py): prod_C4_v1 (the edition in force); prod_stamper_v2.
- Its driver work_DB2/drivers_v1/drive_l0b_C7_day.py (sha16 on disk 4f271ebced3635af) names: prod_C7_v1 (the edition in force).
- Code of code/ it imports: prod_C4_v1.py 9540eb256ac9d200.
- Settings files its code names: SETTINGS_C7_V1.tsv.
- The inputs of the 21 Jul final (volat_l0b/20260721 = 20260721_r5, parts/C7.inputs.tsv):

| kind | name | sha16 |
|---|---|---|
| job | 6101 | - |
| driver | drive_l0b_C7_day.py | 4f271ebced3635af |
| driver | day_build_v1.py | 9b5d541bf4ee0dbc |
| edition | prod_C7_v1.py | f30d00345f21806a |
| settings | SETTINGS_C7_V1.tsv | e1cda23230b7fb45 |
| marker | book_ticker_v2_20260719 | b1a76e4c47efc0bc |
| marker | book_ticker_v2_20260720 | a528b4c18de6212e |
| marker | book_ticker_v2_20260721 | 09b2a6c4ca82d979 |
| marker | quotes_v2_20260719 | a372d213623b435f |
| marker | quotes_v2_20260720 | 47c15cbddcedc911 |
| marker | quotes_v2_20260721 | 81d7b59c8c5944d3 |
| links | pn_C7_6101 | - |
| writer | l0b_write_v2.py | 42623d6e674bd988 |

## 4. Outputs (card part 2, lines 79 to 111)

- Part 2's output lines: **Outputs** line 92.
- Files of a built day, in volat_l0b/<D> (the form: registers/UI_DATA_INTERFACE_V2.md d11555ed2dc665d1, section 2): C7.tsv.gz (header 'name coin as_of_us value known_at_us stale empty_reason flags'); parts/C7.manifest.tsv (edition, rows, names, coins, file sha16, t5_hash, verdict, the name list); parts/C7.inputs.tsv; by_coin/<COIN>.tsv.gz; MANIFEST_<D>.tsv and SEAL_<D>.tsv.
- Size, from parts/C7.manifest.tsv of each day folder: 21,600 rows, 15 names, 1 coins on 20260706, 20260707, 20260708, 20260709, 20260710, 20260711, 20260712, 20260713, 20260714, 20260715, 20260716, 20260717, 20260718, 20260719, 20260720, 20260721, 20260917.
- registers/UI_DATA_INTERFACE_V2.md lines naming C7: 155, 201, 242, 540, 541.

## 5. How it is computed (card part 3, lines 112 to 137)

- Part 3's headings: **Source.** line 114; **Processing.** line 116; **OPEN choices** line 130.
- In the code: 20 lines marked '# M:' (20 different names) in code/prod_C7_v1.py (grep).
- Lines of the card holding the word OPEN: 5, 130.

## 6. Edge cases (card part 4, lines 138 to 182; registers/EDGES_C7_V1.tsv c70542b305744efb)

- 31 cases in EDGES_C7_V1.tsv: 0 shared input cases (N ids) and 31 own cases (E ids).
- Part 4's headings: **Shared: A1's stream cases, by A1's ids, planted on the book_ticker stream:** line 142; **C7's own cases:** line 167.
- Per name: section 2, column edge cases.
- The check: code/edges_check_v14.py e19171305bb52189 with --card (case ids E<n> or N<n>).

## 7. Tests (card part 5, lines 183 to 204)

The test rows of part 5 (the first cell, its line, and the card's words, quoted, cut at 200 characters):

| test | card line | the card says |
|---|---|---|
| T1 Edge cases | 187 | "each case planted as real files (plant_Q3_v1.py), run through the producer (prove_C7_v1.py): day() at m, at() at a fire / every exact answer, flag, stated stamp and variant; the changed file refused" |
| T2 Two readings | 188 | "each case through oracle_C7_v1.py: edges_check_v14.py --card --selftest / ALL EXPECTATIONS HOLD; EDGES PASS" |
| Breaks | 189 | "one rule changed in memory (the window start, the percent's base, the median of an even count, a coin out) / every break fails a case" |
| T3 Real day | 190 | "17 Sep: S01 to S07 and the quotes beside at every minute end over the 48 coins, against oracle_C7_v2.real_day on the runner / equal; every difference explained" |
| T4 Stamps and empties | 191 | "every value through stamp_rows / the 8 stamps filled; empty never 0; known_at never after as_of" |
| T5 Same bytes | 192 | "day() run twice on 17 Sep / the same hash" |
| T6 Levels | 193 | "from T3 / the scale written into part 1 (a later edition)" |

Files part 5 names, with their sha16 on disk today:

| file | sha16 | card lines |
|---|---|---|
| code/edges_check_v14.py | e19171305bb52189 | 188, 196 |
| code/oracle_C7_v1.py | eb190cf6a8f22df1 | 188 |
| code/plant_Q3_v1.py | 7642150e5ba76d44 | 187 |
| code/prove_C7_v1.py | 4c5f9ad6072f1060 | 187, 197, 198 |

Runner jobs part 5 names, and their logs:

| job | log | card lines |
|---|---|---|
| 5037 | orch1_20260817/runner/Q_JUDGE/logs/5037_judge_C7_realday.log; orch1_20260817/runner/Q_JUDGE/logs/5037_judge_C7_realday.status | 200 |

## 8. Interfaces: who reads C7, and how

| reader | what it reads | how | source |
|---|---|---|---|
| FIFTHS (prod_FIFTHS_v6.py) | C7's built part | handed in by the day build | V23 row FIFTHS, column needs: C7 |
| WORDS (prod_WORDS_v7.py) | C7's built part | handed in by the day build | V23 row WORDS, column needs: C7 |
| HEALTH (prod_HEALTH_v5.py) | C7's built part | handed in by the day build | V23 row HEALTH, column needs: C7 |
| the UI | every name, per coin | u2_read.py 9e36daa49433e596 reads volat_l0b/<D> (by_coin/) | L0B_READERS_AUDIT_V1.md a2c7aea1c2de2448 line 32; UI_EVERY_METRIC_V1.md 10d26a8e60f7f1b8 (20 and 21 Jul: 44,245 of 44,245 producer and name pairs found) |

- Name only, no import line (a docstring, a comment or a string; nothing read through it): the edition or driver of C6, WORDS names prod_C7_v1.
- registers/L0B_READERS_AUDIT_V1.md a2c7aea1c2de2448 lines naming C7: 36.
- An import row says which edition's code the reader loads; ARCH_A1_V1.md and registers/A1_EDITION_USE_V1.md 8cb0638a01931ed5 show what such a row can mean for the values (A1).
- The card's own readers: part 1, "Who reads it today" (section 1).
- The engine: no file ARC read records the engine reading C7's built files (as ARCH_A1_V1.md section 8).

## 9. Build and days

- Every build and rebuild goes through code/day_build_v32.py f531637918e240c6 on the editions register (registers/DAY_BUILD_HOWTO_V4.md 7548cdd613ea1a71). C7's driver: work_DB2/drivers_v1/drive_l0b_C7_day.py 4f271ebced3635af, arguments '{D} {PN}', packs style pn, MEM 10,500 MB (V23 row C7).
- The editions of C7 in code/:

| file | sha16 | written UTC | status |
|---|---|---|---|
| code/prod_C7_v1.py | f30d00345f21806a | 2026-10-05T01:38:30Z | in force (V23) |

- The days, from each day folder's parts/C7.manifest.tsv (read 2026-10-06T10:35:55Z; a final is the folder volat_l0b/<D> points to):

| day | folder | edition | rows | coins | C7.tsv.gz sha16 | t5_hash | verdict | written UTC | sealed |
|---|---|---|---|---|---|---|---|---|---|
| 20260706 | 20260706_r3 | prod_C7_v1.py | 21,600 | 1 | 562fdf14693ef832 | d1c82793f2e881f0 | NO_T5 | 2026-10-05T15:36:10Z | yes |
| 20260707 | 20260707_r3 | prod_C7_v1.py | 21,600 | 1 | e87e3d9f9352125b | 909cfb4ecde8356b | NO_T5 | 2026-10-05T15:57:18Z | yes |
| 20260708 | 20260708_r3 | prod_C7_v1.py | 21,600 | 1 | 9ddec7d51e1fea17 | 0db3fa79eb232f48 | NO_T5 | 2026-10-05T16:18:38Z | yes |
| 20260709 | 20260709_r3 | prod_C7_v1.py | 21,600 | 1 | 5c95eb93c5c6252e | 253d2d0a317d3ca1 | NO_T5 | 2026-10-05T16:36:27Z | yes |
| 20260710 | 20260710_r3 | prod_C7_v1.py | 21,600 | 1 | 009427e8d412b7b9 | e0231afde6ec15b3 | NO_T5 | 2026-10-05T16:55:13Z | yes |
| 20260711 | 20260711_r3 | prod_C7_v1.py | 21,600 | 1 | 7e5436dcfe62c8d8 | f7ed8a270b3cac69 | NO_T5 | 2026-10-05T16:32:18Z | yes |
| 20260712 | 20260712_r3 | prod_C7_v1.py | 21,600 | 1 | 21b7d184ddde9eee | 7fe8cd493ea821ed | NO_T5 | 2026-10-05T16:10:17Z | yes |
| 20260713 | 20260713_r3 | prod_C7_v1.py | 21,600 | 1 | de0b1aed9301e113 | aafd5012c865508f | NO_T5 | 2026-10-05T15:44:00Z | yes |
| 20260714 | 20260714_r3 | prod_C7_v1.py | 21,600 | 1 | 176c91592e35bc33 | 0e29c9df9a21b9fa | NO_T5 | 2026-10-05T15:22:50Z | yes |
| 20260715 | 20260715_r3 | prod_C7_v1.py | 21,600 | 1 | b985b82955cc573f | 05505d16bb0b716b | NO_T5 | 2026-10-05T15:10:46Z | yes |
| 20260716 | 20260716_r3 | prod_C7_v1.py | 21,600 | 1 | e7d7c42c2ea6dd5c | 8696711ab67bffd8 | NO_T5 | 2026-10-05T14:56:53Z | yes |
| 20260717 | 20260717_r3 | prod_C7_v1.py | 21,600 | 1 | 6e8a0636a0e995d6 | 063c6515326e5883 | NO_T5 | 2026-10-05T14:19:49Z | yes |
| 20260718 | 20260718_r3 | prod_C7_v1.py | 21,600 | 1 | 2ed342bc7c95c9a7 | c85de75404a561d2 | NO_T5 | 2026-10-05T13:56:43Z | yes |
| 20260719 | 20260719_r3 | prod_C7_v1.py | 21,600 | 1 | 536edf6cebd1a269 | 3d7cf28234a48d6b | NO_T5 | 2026-10-05T13:54:33Z | yes |
| 20260720 | 20260720_r3 | prod_C7_v1.py | 21,600 | 1 | 8d85395896d0b02c | 2206c5c625fe294f | NO_T5 | 2026-10-05T07:22:22Z | yes |
| 20260721 | 20260721_r5 | prod_C7_v1.py | 21,600 | 1 | 2040134c7dbce650 | d18adbd6a7c447c8 | NO_T5 | 2026-10-05T10:25:03Z | yes |
| 20260722 | 20260722 | not built | - | - | - | - | - | - | no |
| 20260917 | 20260917 | prod_C7_v1.py | 21,600 | 1 | 822f63e149d8790f | 78d4f7fe5c80eb91 | EQUAL | 2026-10-05T06:00:41Z | no (no SEAL file) |

- NO_T5: no test hash is recorded for that day; EQUAL: the day's hash equals the recorded T5 (UI_DATA_INTERFACE_V2 line 106).

## 10. C7's baseline rows (what the push check will read)

The rows C7 gets in the s2 table of the unit testbed/value_audit/ARCHITECTURE.md (ARCH_A1_V1.md section 12, form A, ruled). Sealed UTC = the file's modification time (stat, UTC). The first row is this file; its sha16 is written in the unit table, as a file cannot hold its own hash.

| piece | path (from this folder) | sha16 | sealed UTC | test that proves it | receipt | does | use when | reads | writes | calls |
|---|---|---|---|---|---|---|---|---|---|---|
| C7 architecture V1 | registers/ARCH_C7_V1.md | (in the unit table) | (when written) | the owner's ruling of the form (ARCH_A1_V1.md section 13, ruled 6 Oct 10:1xZ) | hb/ARC.txt, ARC PACKAGE DONE | C7's architecture: every name to its card lines; inputs, outputs, edge cases, tests, readers, days | before reading or changing C7 | the registers it names | - | - |
| C7 card V2 | registers/CARD_C7_V2.md | 39cd63ef724c3106 | 2026-10-05T02:29:23Z | T2 (edges_check_v14 --card) | card part 5 | C7's definition, five parts | before reading or changing C7 | - | - | - |
| C7 settings V1 | registers/SETTINGS_C7_V1.tsv | e1cda23230b7fb45 | 2026-10-05T01:33:55Z | T1, T2 | card part 5 | the settings as data | read by code/prod_C7_v1.py | - | - | - |
| C7 edges V1 | registers/EDGES_C7_V1.tsv | c70542b305744efb | 2026-10-05T01:33:55Z | T2 | card part 5 | the 31 edge cases as data | T1 and T2 | - | - | - |
| C7 oracle_C7_v1.py | code/oracle_C7_v1.py | eb190cf6a8f22df1 | 2026-10-05T01:36:19Z | named in card part 5 | card part 5, lines 188 | oracle_C7_v1.py (the JUDGE lane, 5 Oct 2026). PAPER F258. STEP 3 (test), the independent reading of C7 market_dial, writ | the tests of card part 5 | - | - | - |
| C7 oracle_C7_v2.py | code/oracle_C7_v2.py | a283b2fd93205350 | 2026-10-05T01:42:37Z | - | - | oracle_C7_v2.py (the JUDGE lane, 5 Oct 2026). PAPER F258. EDITION 2 = edition 1 (eb190cf6a8f22df1) + real_day(), the | not named by the card in force or V23 | - | - | - |
| C7 prod_C7_v1.py | code/prod_C7_v1.py | f30d00345f21806a | 2026-10-05T01:38:30Z | T1 to T5 (card part 5) | card part 5, lines 183 on | prod_C7_v1.py (the JUDGE lane, 5 Oct 2026). PAPER F258. STEP 2 (build): THE PRODUCER OF C7 market_dial, written from its | the edition in force (L0B_EDITIONS_V23) | - | - | prod_C4_v1 |
| C7 prove_C7_v1.py | code/prove_C7_v1.py | 4c5f9ad6072f1060 | 2026-10-05T01:40:33Z | named in card part 5 | card part 5, lines 187, 197, 198 | prove_C7_v1.py (the JUDGE lane, 5 Oct 2026). PAPER F258. prove_C4_v1.py (9acf809c2f1bdbe5) for C7 market_dial: prod_C7_v | the tests of card part 5 | - | - | - |
| C7 prove_C7_v2.py | code/prove_C7_v2.py | b151e83812f4f63b | 2026-10-05T01:42:37Z | - | - | prove_C7_v2.py (the JUDGE lane, 5 Oct 2026). PAPER F258. EDITION 2 = edition 1 (4c5f9ad6072f1060) + --real D: day() run | not named by the card in force or V23 | - | - | - |

Not rows (outside the repo, on the WDBLACK drive; ARCH_A1_V1.md open choice 3 A): the driver work_DB2/drivers_v1/drive_l0b_C7_day.py 4f271ebced3635af.
The shared pieces it runs on get their rows in the unit's SHARED table: none; the checker code/edges_check_v14.py and the builder code/day_build_v32.py.

## 11. Every edition of C7 (the baseline of 7 Oct 2026)

Generated 2026-10-07T19:17Z by work_JUDGE/docs/arch_baseline_v3.py 28c116384d02e97a from registers/PRODUCER_EDITIONS.tsv b8cfa057f77ef30c (its 179 rows) and code/. The same rows are in REGISTER.tsv (editions.*).

**In force:** row 155 (2026-10-07T14:34:19Z, INSTALL): prod_C7_v1.py f30d00345f21806a; driver ${DATA_DRIVE}/judge_scratch/work_A1E/speed/clk/drive_l0b_C7_v1f1_day.py f4853d300837db8d; card CARD_C7_V3.md 98a7ce91d835909c; status IN.

### 11a. Every installed row of C7, oldest first

| row | installed (UTC) | kind | edition | sha16 | driver | driver sha16 | card | status | the installer's pass record | the newest part of the row's note |
|---|---|---|---|---|---|---|---|---|---|---|
| 16 | 2026-10-07T00:39:53Z | SEED | prod_C7_v1.py | f30d00345f21806a | drive_l0b_C7_day.py | 4f271ebced3635af | CARD_C7_V2.md | IN | SEED L0B_EDITIONS_E1_DRAFT_V8.tsv 176debbdb7a95b5a READY (E1R: Wed Oct 7 00:31:39 UTC 2026 E) | - |
| 139 | 2026-10-07T13:57:15Z | INSTALL | prod_C7_v1.py | f30d00345f21806a | drive_l0b_C7_v1f1_day.py | f4853d300837db8d | CARD_C7_V3.md | IN | INSTALL PASS C7 prod_C7_v1.py f30d00345f21806a jobs 9100; card CARD_C7_V3.md 98a7ce91d835909c | A1E SPEED: FRESH POOL driver (CARD_C7_V3): pool 21 Jul 14,428 MB to about 5,000 MB; wall alone 93.8 s on 20 Jul (pool 21 Jul 26.9 s with 8 workers) |
| 153 | 2026-10-07T14:33:05Z | INSTALL | prod_C7_v1.py | f30d00345f21806a | drive_l0b_C7_v1r2_day.py | e72c4c9b4228da98 | CARD_C7_V4.md | IN | INSTALL PASS C7 prod_C7_v1.py f30d00345f21806a jobs 9151; card CARD_C7_V4.md d4ec3f8fd2318abe | A1E SPEED: two lean fresh processes (CARD_C7_V4): 62.1 s and 40.2 s wall (row 139: 93.8 s), group peak 4,118 MB (pool 21 Jul: 26.9 s, 14,428 MB) |
| 155 | 2026-10-07T14:34:19Z | INSTALL | prod_C7_v1.py | f30d00345f21806a | drive_l0b_C7_v1f1_day.py | f4853d300837db8d | CARD_C7_V3.md | IN | INSTALL PASS C7 prod_C7_v1.py f30d00345f21806a jobs 9100; card CARD_C7_V3.md 98a7ce91d835909c | A1E 14:3xZ: row 139 again (the FRESH POOL driver, no lean_clock): rows 153 and 154 import prod_C1_v4 by name through lean_clock_v2 and the guard stops them since C1 v5 (row 149); A1E SPEED: FRESH POOL driver (CARD_C7_V3): pool 21 Jul 14,428 MB to about 5,000 MB; wall alone 93.8 s on 20 Jul (pool 21  ... |

### 11b. Every code file of its edition family in code/ (installed or not)

| file | sha16 | installed in rows | the file's own first line |
|---|---|---|---|
| prod_C7_v1.py | f30d00345f21806a | 16, 139, 153, 155 | prod_C7_v1.py (the JUDGE lane, 5 Oct 2026). PAPER F258. STEP 2 (build): THE PRODUCER OF C7 market_dial, written from its card |
| prod_C7_v2.py | 5f690f78020397c9 | never | prod_C7_v2.py (LIVE4 for the JUDGE, 7 Oct 2026; FOR LIVE4 18:18:26Z (1) and FOR ALL 18:37:09Z: with CLK silent, LIVE4 takes the |

A new edition of C7 adds its row to PRODUCER_EDITIONS (the installer) and a new edition of this document whose section 0 names its sha16 (arch_check) and whose section 11 adds the row.
