# C3 price_range: the architecture document (edition 4)

Edition 4 of this document (the JUDGE, 7 Oct 2026, PAPER F258) = ARCH_C3_V3.md a645d0fb9d5aa978 with ONLY section 11 added (every edition of C3, the owner 21:05 Berlin). Sections 0 to 10 are unchanged.

ARC for the JUDGE, 6 Oct 2026, PAPER F258. Board PLAN_v58 item 4b. The form: registers/ARCH_A1_V1.md 9539daf3e0259a9b (the template; its section 13 ruled 6 Oct 10:1xZ, choices 1 to 5 A).

How to read this file: it points, it never defines; every definition is a line of the card, given by its line number; every fact names its source (a file with its sha16, a line, a job, a folder). A gap is written as a gap. Paths as in ARCH_A1_V1.md: code/ and registers/ of testbed/value_audit; work_<lane>/ is ${DATA_DRIVE}/judge_scratch/work_<lane>/; volat_l0b/<D> is the day's final folder. Written by one-off shell commands from the files named; no generator file is saved.


**Edition 2 of this document (ARC, 6 Oct 2026, FOR ARC 21:52:59Z, E1R (N) 21:49:49Z).** It names the edition of the rebuild of 20 and 21 Jul in section 0: code/prod_C3_v3.py 8738d4506d4fbacc (edition 1 of this document, registers/ARCH_C3_V1.md ca0abfe84fb615ec, named prod_C3_v2.py 1c6376333179fdb9). Sections 1 to 10 below are edition 1's text unchanged: their card line numbers point to the card edition 1 named, not to registers/CARD_C3_V6.md; re-pointing them to this card is the next edition of this document (a gap, written). As implemented on 6 Oct 2026.

**Edition 3 of this document (CLK for the JUDGE, 7 Oct 2026; board spC, FOR CLK 11:05:18Z and 12:31:06Z SPEED; the owner, 6 Oct 2026: the architecture document is updated whenever a producer is modified).** It names in section 0 the speed edition code/prod_C3_v5.py a0f73ce8efa78969 (edition 2 of this document, registers/ARCH_C3_V2.md b263547dfbcf303c, named prod_C3_v3.py 8738d4506d4fbacc), its new module code/pool_budget_v2.py 387efcfaa653891e, the card edition 7 and the driver v5. The method is unchanged except where the producer holds and reuses data: (a) memory: per coin the book line is read and dropped before the quotes line; a line keeps of its first day only the moments from 10 minutes before the earliest window start (cut = min(points) - LONGEST - 10 min) and the one moment before; parts dropped as joined; Blocks without a padded copy; the coins run through pool_budget_v2.run (heaviest first by expected peak, at most budget_mb of expected peaks at once, one coin per process, results in roster order as Pool.map); (b) CPU: Line.window keeps its answers by (s, e) and drops them when the line changes (_join); day_of, shift and day_start keep their answers; Blocks.max and min through the arrays' own methods. Sections 1 to 10 below are edition 1's text unchanged (their card line numbers point to the card edition 1 named; a gap, written, as in edition 2).

## 0. In force from the speed install (CLK's row file work_CLK/speed/install/ROW_C3_V7.tsv; the edition before: prod_C3_v3.py 8738d4506d4fbacc, row 12)

| piece | file | sha16 |
|---|---|---|
| card (edition 7, 209 lines) | registers/CARD_C3_V7.md | 0e1e447a8d56ae34 |
| settings | registers/SETTINGS_C3_V2.tsv | a11c2b7b70ee6296 |
| edge cases | registers/EDGES_C3_V2.tsv | 5f7a119a5147f502 |
| producer | code/prod_C3_v5.py | a0f73ce8efa78969 |
| its coin scheduler | code/pool_budget_v2.py | 387efcfaa653891e |
| the list of its names (20) | registers/METRIC_CLOCK_FIFTHS_V2.tsv, lines 299 to 318 | f0d591017d6df718 |
| day driver | work_CLK/drivers/drive_l0b_C3_v5_day.py | 2c7f18ca2491696f |

Kind basic, needs -, MEM 6100 MB, cores 2 (the row: kind, needs, mem_mb, cores; measured by T5 job 8986: peak 5,548 MB on 20 Jul plus 10 percent; cpu 54.9 s over day() 29.4 s). Its pass: the card's line 'INSTALL PASS C3 prod_C3_v5.py a0f73ce8efa78969 T1 PASS T2 PASS T3 PASS T4 PASS T5 PASS jobs 8926,8985,8986,9000'.

## 1. What it is (card part 1, lines 5 to 53)

| question | card lines |
|---|---|
| What it is | 7 to 8 |
| What it is used for | 9 to 10 |
| How to read it | 11 to 18 |
| Who reads it today, and by what rule | 19 to 24 |
| The five decisions | 25 to 34 |
| The settings | 35 to 49 |
| The scale (measured from raw) | 50 to 51 |
| Limits (measured) | 52 to 53 |

## 2. The metrics: 20 names in the register, each pointed to its card lines

Every name follows the card's processing rules (part 3, lines 86 to 113). Columns, each from its file:
- register line: its row in registers/METRIC_CLOCK_FIFTHS_V2.tsv f0d591017d6df718 (kind, unit, scope, clock, fifths, purpose, sources);
- definition: the line of its setting in the card's settings table;
- purpose: the card's "What it is used for" line, then the other part 1 lines that name the setting ("S01 to S06" names each of them);
- named in parts 2 and 3: the lines that name the setting, and for a variant the lines that name its word (for example strict_off);
- edge cases: the cases of EDGES_C3_V1.tsv whose targets column names the setting; for a variant, the cases whose variants column states it (its code, for example V-COV for .coverage);
- clock ruled / built: the register's columns clock_needed and clock_today;
- old names: the setting row's old-names column (the old record's names; never a source of a value);
- built 21 Jul: the name is in the name list of volat_l0b/20260721 (20260721_r5), parts/C3.manifest.tsv.

| name | register line | definition: card line | purpose: card lines | named in parts 2 and 3: card lines | edge cases (count) | clock ruled / built | fifths | old names | built 21 Jul |
|---|---|---|---|---|---|---|---|---|---|
| S01 | 299 | 39 | 9, 23 | 95, 96 | E1 E2 E3 E4 E5 E6 E7 E8 E9 E10 E11 E12 E14 E16 E17 E18 E19 E20 E21 E22 E23 (21) | 60 s / 60 s | YES | CUBE.range_60s | yes |
| S01.quotes_off | 300 | 39 | 9, 23 | 80, 95, 96, 104 | E17 (1) | 60 s / 60 s | YES | - | yes |
| S02 | 301 | 40 | 9, 23 | 95 | E1 E2 E4 E8 E14 (5) | 60 s / 60 s | YES | CUBE.range_300s | yes |
| S02.quotes_off | 302 | 40 | 9, 23 | 80, 95, 104 | none (0) | 60 s / 60 s | YES | - | yes |
| S03 | 303 | 41 | 9, 14, 23 | 96, 108 | E1 E2 E14 E15 (4) | 60 s / 60 s | YES | CUBE.range_accel (O2, ruled K) | yes |
| S03.quotes_off | 304 | 41 | 9, 14, 23 | 80, 96, 104, 108 | none (0) | 60 s / 60 s | YES | - | yes |
| S04 | 305 | 42 | 9, 23, 29 | 95 | E1 E2 E14 E16 E19 (5) | 30 s / 60 s | YES | EF.ef_range_30s | yes |
| S04.quotes_off | 306 | 42 | 9, 23, 29 | 80, 95, 104 | none (0) | 30 s / 60 s | YES | - | yes |
| S05 | 307 | 43 | 9, 23, 29 | 95 | E1 E2 E14 E16 (4) | 60 s / 60 s | YES | EF.ef_range_120s | yes |
| S05.quotes_off | 308 | 43 | 9, 23, 29 | 80, 95, 104 | none (0) | 60 s / 60 s | YES | - | yes |
| S06 | 309 | 44 | 9, 23 | 95 | E1 E2 E8 E9 E10 E14 (6) | 30 s / 60 s | YES | N.mid_range_30s_bps | yes |
| S06.quotes_off | 310 | 44 | 9, 23 | 80, 95, 104 | none (0) | 30 s / 60 s | YES | - | yes |
| S07 | 311 | 45 | 9, 13, 23, 31 | 97 | E1 E2 E14 E15 (4) | 60 s / 60 s | YES | R.range60s_over_range300s | yes |
| S07.quotes_off | 312 | 45 | 9, 13, 23, 31 | 80, 97, 104 | none (0) | 60 s / 60 s | YES | - | yes |
| S08 | 313 | 46 | 9, 13, 23, 31 | 98, 109 | E1 E2 E14 E15 (4) | 60 s / 60 s | YES | R.range300s_over_atr300 (O3, ruled K) | yes |
| S08.quotes_off | 314 | 46 | 9, 13, 23, 31 | 80, 98, 104, 109 | none (0) | 60 s / 60 s | YES | - | yes |
| S09 | 315 | 47 | 9, 23 | 98, 109 | E1 E2 E11 E12 E14 (5) | 60 s / 60 s | YES | S.atr60_pct (O3, ruled K) | yes |
| S09.quotes_off | 316 | 47 | 9, 23 | 80, 98, 104, 109 | none (0) | 60 s / 60 s | YES | - | yes |
| S10 | 317 | 48 | 9, 15, 23, 31 | 99 | E1 E2 E13 E14 E16 E22 (6) | 60 s / 60 s | YES | EF.ef_range_pos (O4) | yes |
| S10.quotes_off | 318 | 48 | 9, 15, 23, 31 | 80, 99, 104 | none (0) | 60 s / 60 s | YES | - | yes |

Notes, each with its source:
- 20 of the 20 register names are built on 21 Jul.
- 4 names are ruled to 5, 15 or 30 s but built at 60 s today: S04, S04.quotes_off, S06, S06.quotes_off. They move to their own step after 20 Jul is complete (OWNER_RULINGS_20261005_RULED_V1.md 8efd890e7bcba100, ruling 3 B).
- Ruling 5 (DEFINITIONS_OWED_20261005.md bf5c67a0c8af4b52, ruled: keep 23, drop 48, as each row marks): section 7 "Built today on a JUDGE reading where the record has no words (values exist; the owner confirms or changes)": #62 "C3 CUBE.range_accel" kept (card line 3, 41, 108, setting S03); #63 "C3 R.range300s_over_atr300" kept (card line 3, 46, 109, setting S08); #64 "C3 S.atr60_pct" kept (card line 3, 47, 109, setting S09).

## 3. Inputs (card part 2, lines 54 to 85)

- Part 2's headings: **Inputs** line 56; **Outputs** line 67.
- Producers it needs in a day build (V23 column needs, read from their built parts): -.
- Producer code its edition names (grep of code/prod_C3_v2.py): prod_C3_v1 (NOT the edition in force: prod_C3_v2.py); prod_stamper_v2.
- Its driver work_DB2/drivers_v1/drive_l0b_C3_v2_day.py (sha16 on disk 4b03d377fac1e153) names: prod_C3_v1 (NOT the edition in force: prod_C3_v2.py); prod_C3_v2 (the edition in force).
- Code of code/ it imports: paths_v1.py e76599a8904cc60c, prod_reader_book_ticker_v2.py 188dc357dba91bd1, prod_reader_quotes_v2.py ffaced29df3c7b2c, prod_stamper_v2.py 3dbca3dc161f813a.
- Settings files its code names: SETTINGS_C3_V1.tsv.
- The inputs of the 21 Jul final (volat_l0b/20260721 = 20260721_r5, parts/C3.inputs.tsv):

| kind | name | sha16 |
|---|---|---|
| job | 6881 | - |
| driver | drive_l0b_C3_v2_day.py | 4b03d377fac1e153 |
| driver | day_build_v25.py | be9535529946ec83 |
| edition | prod_C3_v2.py | 1c6376333179fdb9 |
| settings | SETTINGS_C3_V1.tsv | 5e2cd70c29bce45f |
| marker | book_ticker_v2_20260719 | b1a76e4c47efc0bc |
| marker | book_ticker_v2_20260720 | a528b4c18de6212e |
| marker | book_ticker_v2_20260721 | 09b2a6c4ca82d979 |
| marker | quotes_v2_20260719 | a372d213623b435f |
| marker | quotes_v2_20260720 | 47c15cbddcedc911 |
| marker | quotes_v2_20260721 | 81d7b59c8c5944d3 |
| links | links_C3_6881_r2 | - |
| writer | l0b_write_v2.py | 42623d6e674bd988 |

## 4. Outputs (card part 2, lines 54 to 85)

- Part 2's output lines: **Outputs** line 67.
- Files of a built day, in volat_l0b/<D> (the form: registers/UI_DATA_INTERFACE_V2.md d11555ed2dc665d1, section 2): C3.tsv.gz (header 'name coin as_of_us value known_at_us stale empty_reason flags'); parts/C3.manifest.tsv (edition, rows, names, coins, file sha16, t5_hash, verdict, the name list); parts/C3.inputs.tsv; by_coin/<COIN>.tsv.gz; MANIFEST_<D>.tsv and SEAL_<D>.tsv.
- Size, from parts/C3.manifest.tsv of each day folder: 1,440,000 rows, 20 names, 50 coins on 20260706, 20260707, 20260708, 20260709, 20260710, 20260711, 20260712, 20260713, 20260714, 20260715, 20260716, 20260717, 20260718, 20260719, 20260720, 20260721; 1,382,400 rows, 20 names, 48 coins on 20260917.
- registers/UI_DATA_INTERFACE_V2.md lines naming C3: 151, 210, 238, 530, 531.

## 5. How it is computed (card part 3, lines 86 to 113)

- Part 3's headings: **Source.** line 88; **Processing.** line 90; **OPEN choices** line 107.
- In the code: 34 lines marked '# M:' (33 different names) in code/prod_C3_v2.py (grep).
- Lines of the card holding the word OPEN: 107.

## 6. Edge cases (card part 4, lines 114 to 143; registers/EDGES_C3_V1.tsv d22782620f10f4ed)

- 23 cases in EDGES_C3_V1.tsv: 0 shared input cases (N ids) and 23 own cases (E ids).
- Part 4's headings: none in bold.
- Per name: section 2, column edge cases.
- The check: code/edges_check_v14.py e19171305bb52189 with --card (case ids E<n> or N<n>).

## 7. Tests (card part 5, lines 144 to 173)

The test rows of part 5 (the first cell, its line, and the card's words, quoted, cut at 200 characters):

| test | card line | the card says |
|---|---|---|
| T1 Edge cases | 148 | "each case planted as files (plant_Q2_v2.py), run through the producer (prove_C3_v2.py on prod_C3_v2.py; edition 3: prove_C3_v1.py on prod_C3_v1.py) / every setting the case is about gives its exact an" |
| T2 Two readings | 149 | "each case through the independent reading (oracle_C3_v3.py; edition 3: oracle_C3_v1.py and v2), with edges_check_v14.py --card / it equals the hand answer" |
| T3 Real days | 150 | "17 Sep: every setting for 3 coins at every minute end, against the independent reading run on the day's rows (on the runner) / every value equal, or the difference explained to the row" |
| T4 Stamps and empties | 151 | "every row of a day / the 8 stamps filled; empty never 0; known_at never after as_of" |
| T5 Same bytes | 152 | "day() run twice / the same hash" |
| T6 Levels | 153 | "from T3 / the scale written into part 1" |

Files part 5 names, with their sha16 on disk today:

| file | sha16 | card lines |
|---|---|---|
| code/edges_check_v14.py | e19171305bb52189 | 149, 156, 166 |
| code/oracle_C3_v1.py | 00e125548d3f07c7 | 149, 156 |
| code/oracle_C3_v2.py | 3bf00753cfbe83f1 | 156 |
| code/oracle_C3_v3.py | b41eeebc62f25766 | 149, 165 |
| code/plant_Q2_v2.py | 9a4f837971a2bb6b | 148 |
| code/prod_C3_v1.py | db1e58a22c57044e | 148, 155 |
| code/prod_C3_v2.py | 1c6376333179fdb9 | 148, 165 |
| code/prove_C3_v1.py | 19cad94e7b697417 | 148 |
| code/prove_C3_v2.py | 80fe0500616433d2 | 148, 165 |

Runner jobs part 5 names, and their logs:

| job | log | card lines |
|---|---|---|
| 5036 | orch1_20260817/runner/Q_JUDGE/logs/5036_judge_C3_and_C2v2_t1_breaks_t3.status; orch1_20260817/runner/Q_JUDGE/logs/5036_judge_C3_and_C2v2_t1_breaks_t3.log | 155 |
| 6020 | orch1_20260817/runner/Q_FAST/logs/6020_judge_P1A_C3v2_tests.log; orch1_20260817/runner/Q_FAST/logs/6020_judge_P1A_C3v2_tests.status | 165 |
| 6059 | orch1_20260817/runner/Q_V3/logs/6059_judge_l0b_C3.status; orch1_20260817/runner/Q_V3/logs/6059_judge_l0b_C3.log | 172 |
| 6060 | orch1_20260817/runner/Q_BUILD/logs/6060_judge_l0b_C3_20260720.status; orch1_20260817/runner/Q_BUILD/logs/6060_judge_l0b_C3_20260720.log | 172 |

## 8. Interfaces: who reads C3, and how

| reader | what it reads | how | source |
|---|---|---|---|
| FIFTHS (prod_FIFTHS_v6.py) | C3's built part | handed in by the day build | V23 row FIFTHS, column needs: C3 |
| HEALTH (prod_HEALTH_v5.py) | C3's built part | handed in by the day build | V23 row HEALTH, column needs: C3 |
| the UI | every name, per coin | u2_read.py 9e36daa49433e596 reads volat_l0b/<D> (by_coin/) | L0B_READERS_AUDIT_V1.md a2c7aea1c2de2448 line 32; UI_EVERY_METRIC_V1.md 10d26a8e60f7f1b8 (20 and 21 Jul: 44,245 of 44,245 producer and name pairs found) |

- registers/L0B_READERS_AUDIT_V1.md a2c7aea1c2de2448 lines naming C3: -.
- An import row says which edition's code the reader loads; ARCH_A1_V1.md and registers/A1_EDITION_USE_V1.md 8cb0638a01931ed5 show what such a row can mean for the values (A1).
- The card's own readers: part 1, "Who reads it today" (section 1).
- The engine: no file ARC read records the engine reading C3's built files (as ARCH_A1_V1.md section 8).

## 9. Build and days

- Every build and rebuild goes through code/day_build_v32.py f531637918e240c6 on the editions register (registers/DAY_BUILD_HOWTO_V4.md 7548cdd613ea1a71). C3's driver: work_DB2/drivers_v1/drive_l0b_C3_v2_day.py 4b03d377fac1e153, arguments '{D}', packs style job_links, MEM 16,000 MB (V23 row C3).
- The editions of C3 in code/:

| file | sha16 | written UTC | status |
|---|---|---|---|
| code/prod_C3_v1.py | db1e58a22c57044e | 2026-10-05T01:40:24Z | older |
| code/prod_C3_v2.py | 1c6376333179fdb9 | 2026-10-05T09:41:38Z | in force (V23) |

- The days, from each day folder's parts/C3.manifest.tsv (read 2026-10-06T10:35:55Z; a final is the folder volat_l0b/<D> points to):

| day | folder | edition | rows | coins | C3.tsv.gz sha16 | t5_hash | verdict | written UTC | sealed |
|---|---|---|---|---|---|---|---|---|---|
| 20260706 | 20260706_r3 | prod_C3_v2.py | 1,440,000 | 50 | 6290c97b5142bda2 | 384dc05f6e9716b8 | NO_T5 | 2026-10-05T15:40:41Z | yes |
| 20260707 | 20260707_r3 | prod_C3_v2.py | 1,440,000 | 50 | baa76d50b11d7ed3 | a6f28a59cca563c5 | NO_T5 | 2026-10-05T16:02:20Z | yes |
| 20260708 | 20260708_r3 | prod_C3_v2.py | 1,440,000 | 50 | 5b06c2bb6a4822eb | a3939d5800869d4f | NO_T5 | 2026-10-05T16:17:18Z | yes |
| 20260709 | 20260709_r3 | prod_C3_v2.py | 1,440,000 | 50 | 968c8c69f4b34127 | c2b061ba3bb23beb | NO_T5 | 2026-10-05T16:43:18Z | yes |
| 20260710 | 20260710_r3 | prod_C3_v2.py | 1,440,000 | 50 | d7c6fd5701477356 | a67691beb98cac5d | NO_T5 | 2026-10-05T16:57:26Z | yes |
| 20260711 | 20260711_r3 | prod_C3_v2.py | 1,440,000 | 50 | 4711d73f554ed562 | e85161ef46886b2e | NO_T5 | 2026-10-05T16:39:02Z | yes |
| 20260712 | 20260712_r3 | prod_C3_v2.py | 1,440,000 | 50 | c4240652f0229673 | 57c100b9a1f41b4f | NO_T5 | 2026-10-05T16:15:17Z | yes |
| 20260713 | 20260713_r3 | prod_C3_v2.py | 1,440,000 | 50 | e98d16cceccc43d8 | 4637ecab88383f97 | NO_T5 | 2026-10-05T15:51:08Z | yes |
| 20260714 | 20260714_r3 | prod_C3_v2.py | 1,440,000 | 50 | b963d23e8f4ca60f | fbdd9bb0886ff7a8 | NO_T5 | 2026-10-05T15:26:44Z | yes |
| 20260715 | 20260715_r3 | prod_C3_v2.py | 1,440,000 | 50 | 4029b43fbe1e5080 | d67a8dc7662daabd | NO_T5 | 2026-10-05T15:14:58Z | yes |
| 20260716 | 20260716_r3 | prod_C3_v2.py | 1,440,000 | 50 | 0ab7f7f71824854c | 8067fa38f1539443 | NO_T5 | 2026-10-05T14:59:55Z | yes |
| 20260717 | 20260717_r3 | prod_C3_v2.py | 1,440,000 | 50 | 3ca0ce91d66b77bd | 0646a957a3546136 | NO_T5 | 2026-10-05T14:22:50Z | yes |
| 20260718 | 20260718_r3 | prod_C3_v2.py | 1,440,000 | 50 | 918f116c267b3af7 | 08200430ef2e8d80 | NO_T5 | 2026-10-05T13:55:18Z | yes |
| 20260719 | 20260719_r3 | prod_C3_v2.py | 1,440,000 | 50 | 0ef26e52b2a6abd0 | 49c41eaa5138d520 | NO_T5 | 2026-10-05T13:58:57Z | yes |
| 20260720 | 20260720_r3 | prod_C3_v2.py | 1,440,000 | 50 | 1ea41eaf808340ac | ac422bf02589c83a | NO_T5 | 2026-10-05T10:14:26Z | yes |
| 20260721 | 20260721_r5 | prod_C3_v2.py | 1,440,000 | 50 | 126de46b4ab4232e | 44a97799e39b184d | NO_T5 | 2026-10-05T21:19:04Z | yes |
| 20260722 | 20260722 | not built | - | - | - | - | - | - | no |
| 20260917 | 20260917 | prod_C3_v2.py | 1,382,400 | 48 | fe53813b54c993c4 | f71a9de2df2d7988 | EQUAL | 2026-10-05T10:09:14Z | no (no SEAL file) |

- NO_T5: no test hash is recorded for that day; EQUAL: the day's hash equals the recorded T5 (UI_DATA_INTERFACE_V2 line 106).

## 10. C3's baseline rows (what the push check will read)

The rows C3 gets in the s2 table of the unit testbed/value_audit/ARCHITECTURE.md (ARCH_A1_V1.md section 12, form A, ruled). Sealed UTC = the file's modification time (stat, UTC). The first row is this file; its sha16 is written in the unit table, as a file cannot hold its own hash.

| piece | path (from this folder) | sha16 | sealed UTC | test that proves it | receipt | does | use when | reads | writes | calls |
|---|---|---|---|---|---|---|---|---|---|---|
| C3 architecture V1 | registers/ARCH_C3_V1.md | (in the unit table) | (when written) | the owner's ruling of the form (ARCH_A1_V1.md section 13, ruled 6 Oct 10:1xZ) | hb/ARC.txt, ARC PACKAGE DONE | C3's architecture: every name to its card lines; inputs, outputs, edge cases, tests, readers, days | before reading or changing C3 | the registers it names | - | - |
| C3 card V5 | registers/CARD_C3_V5.md | 47e093dedf8f4fe7 | 2026-10-05T10:19:34Z | T2 (edges_check_v14 --card) | card part 5 | C3's definition, five parts | before reading or changing C3 | - | - | - |
| C3 settings V1 | registers/SETTINGS_C3_V1.tsv | 5e2cd70c29bce45f | 2026-10-05T01:25:08Z | T1, T2 | card part 5 | the settings as data | read by code/prod_C3_v2.py | - | - | - |
| C3 edges V1 | registers/EDGES_C3_V1.tsv | d22782620f10f4ed | 2026-10-05T01:25:38Z | T2 | card part 5 | the 23 edge cases as data | T1 and T2 | - | - | - |
| C3 oracle_C3_v1.py | code/oracle_C3_v1.py | 00e125548d3f07c7 | 2026-10-05T01:27:37Z | named in card part 5 | card part 5, lines 149, 156 | oracle_C3_v1.py (the Q2 lane for the JUDGE, 5 Oct 2026). PAPER F258. STEP 3 (test): THE INDEPENDENT READING OF C3 price_ | the tests of card part 5 | - | - | - |
| C3 oracle_C3_v2.py | code/oracle_C3_v2.py | 3bf00753cfbe83f1 | 2026-10-05T01:55:50Z | named in card part 5 | card part 5, lines 156 | oracle_C3_v2.py (the Q2 lane for the JUDGE, 5 Oct 2026). PAPER F258. EDITION 2 = edition 1 with the real-day reading mad | the tests of card part 5 | - | - | - |
| C3 oracle_C3_v3.py | code/oracle_C3_v3.py | b41eeebc62f25766 | 2026-10-05T09:41:38Z | named in card part 5 | card part 5, lines 149, 165 | oracle_C3_v3.py (P1A for the JUDGE, 5 Oct 2026). PAPER F258. EDITION 3 = edition 2 (3bf00753cfbe83f1) for CARD_C3_V4.md  | the tests of card part 5 | - | - | - |
| C3 prod_C3_v1.py | code/prod_C3_v1.py | db1e58a22c57044e | 2026-10-05T01:40:24Z | - | - | prod_C3_v1.py (the Q2 lane for the JUDGE, 5 Oct 2026). PAPER F258. STEP 2 (build): THE PRODUCER OF C3 price_range, writt | history; never for a new build | - | - | - |
| C3 prod_C3_v2.py | code/prod_C3_v2.py | 1c6376333179fdb9 | 2026-10-05T09:41:38Z | T1 to T5 (card part 5) | card part 5, lines 144 on | prod_C3_v2.py (P1A for the JUDGE, 5 Oct 2026; edition 2 = prod_C3_v1.py db1e58a22c57044e for CARD_C3_V4.md: the owner's  | the edition in force (L0B_EDITIONS_V23) | - | - | paths_v1, prod_reader_book_ticker_v2, prod_reader_quotes_v2, prod_stamper_v2 |
| C3 prove_C3_v1.py | code/prove_C3_v1.py | 19cad94e7b697417 | 2026-10-05T01:42:45Z | named in card part 5 | card part 5, lines 148 | prove_C3_v1.py (the Q2 lane for the JUDGE, 5 Oct 2026). PAPER F258. STEP 3 (test) of C3 price_range, = prove_C1_v2.py fo | the tests of card part 5 | - | - | - |
| C3 prove_C3_v2.py | code/prove_C3_v2.py | 80fe0500616433d2 | 2026-10-05T09:41:38Z | named in card part 5 | card part 5, lines 148, 165 | prove_C3_v2.py (P1A for the JUDGE, 5 Oct 2026; edition 2 = prove_C3_v1.py 19cad94e7b697417 on the producer of edition 2, | the tests of card part 5 | - | - | - |

Not rows (outside the repo, on the WDBLACK drive; ARCH_A1_V1.md open choice 3 A): the driver work_DB2/drivers_v1/drive_l0b_C3_v2_day.py 4b03d377fac1e153.
The shared pieces it runs on get their rows in the unit's SHARED table: code/paths_v1.py, code/prod_reader_book_ticker_v2.py, code/prod_reader_quotes_v2.py, code/prod_stamper_v2.py; the checker code/edges_check_v14.py and the builder code/day_build_v32.py.

## 11. Every edition of C3 (the baseline of 7 Oct 2026)

Generated 2026-10-07T19:17Z by work_JUDGE/docs/arch_baseline_v3.py 28c116384d02e97a from registers/PRODUCER_EDITIONS.tsv b8cfa057f77ef30c (its 179 rows) and code/. The same rows are in REGISTER.tsv (editions.*).

**In force:** row 93 (2026-10-07T13:03:53Z, INSTALL): prod_C3_v5.py a0f73ce8efa78969; driver ${DATA_DRIVE}/judge_scratch/work_CLK/drivers/drive_l0b_C3_v5_day.py 2c7f18ca2491696f; card CARD_C3_V7.md 0e1e447a8d56ae34; status IN.

### 11a. Every installed row of C3, oldest first

| row | installed (UTC) | kind | edition | sha16 | driver | driver sha16 | card | status | the installer's pass record | the newest part of the row's note |
|---|---|---|---|---|---|---|---|---|---|---|
| 12 | 2026-10-07T00:39:53Z | SEED | prod_C3_v3.py | 8738d4506d4fbacc | drive_l0b_C3_v3_day.py | 59e4d22f09e1ab76 | CARD_C3_V6.md | IN | SEED L0B_EDITIONS_E1_DRAFT_V8.tsv 176debbdb7a95b5a READY (E1R: Wed Oct 7 00:31:39 UTC 2026 E) | NEWEST edition (V3): byte copy (P1A) |
| 93 | 2026-10-07T13:03:53Z | INSTALL | prod_C3_v5.py | a0f73ce8efa78969 | drive_l0b_C3_v5_day.py | 2c7f18ca2491696f | CARD_C3_V7.md | IN | INSTALL PASS C3 prod_C3_v5.py a0f73ce8efa78969 jobs 8926,8985,8986,9000; card CARD_C3_V7.md 0e1e447a8d56ae34 | SPEED edition (CLK, 7 Oct 2026): prod_C3_v5 = v3 with the same values from less memory and CPU (CARD_C3_V7); T5 job 8986: 19 Jul a231e0ad4bd91b09 and 20 Jul d82eb13cd741d54c, the finals byte for byte; cpu 49.4 / 54.9 s (pool 8834 21 Jul: 182 s); the edition before: NEWEST edition (V3): byte copy (P1 ... |

### 11b. Every code file of its edition family in code/ (installed or not)

| file | sha16 | installed in rows | the file's own first line |
|---|---|---|---|
| prod_C3_v1.py | db1e58a22c57044e | never | prod_C3_v1.py (the Q2 lane for the JUDGE, 5 Oct 2026). PAPER F258. STEP 2 (build): THE PRODUCER OF C3 price_range, written from its card |
| prod_C3_v2.py | 1c6376333179fdb9 | never | prod_C3_v2.py (P1A for the JUDGE, 5 Oct 2026; edition 2 = prod_C3_v1.py db1e58a22c57044e for CARD_C3_V4.md: the owner's ruling 5 of 5 Oct 2026 keeps |
| prod_C3_v3.py | 8738d4506d4fbacc | 12 | prod_C3_v3.py (CLK for the JUDGE, 6 Oct 2026, board p4). PAPER F258. EDITION 3 = edition 2 (prod_C3_v2.py 1c6376333179fdb9) + RULE 16 of |
| prod_C3_v5.py | a0f73ce8efa78969 | 93 | prod_C3_v5.py (CLK for the JUDGE, 7 Oct 2026 13:0xZ, DRAFT; FOR CLK 12:31:06Z SPEED: cpu 182 s -> at most 100 s, the output byte-identical). |

A new edition of C3 adds its row to PRODUCER_EDITIONS (the installer) and a new edition of this document whose section 0 names its sha16 (arch_check) and whose section 11 adds the row.
