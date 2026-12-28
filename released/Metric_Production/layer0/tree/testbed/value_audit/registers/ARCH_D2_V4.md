# D2 top_of_book: the architecture document (edition 4)

Edition 4 of this document (the JUDGE, 7 Oct 2026, PAPER F258) = ARCH_D2_V3.md 89fa9ba1dc8e959a with ONLY section 11 added (every edition of D2, the owner 21:05 Berlin). Sections 0 to 10 are unchanged.

ARC for the JUDGE, 6 Oct 2026, PAPER F258. Board PLAN_v58 item 4b. The form: registers/ARCH_A1_V1.md 9539daf3e0259a9b (the template; its section 13 ruled 6 Oct 10:1xZ, choices 1 to 5 A).

How to read this file: it points, it never defines; every definition is a line of the card, given by its line number; every fact names its source (a file with its sha16, a line, a job, a folder). A gap is written as a gap. Paths as in ARCH_A1_V1.md: code/ and registers/ of testbed/value_audit; work_<lane>/ is ${DATA_DRIVE}/judge_scratch/work_<lane>/; volat_l0b/<D> is the day's final folder. Written by one-off shell commands from the files named; no generator file is saved.

**Edition 2 of this document (CLK for the JUDGE, 7 Oct 2026; SPEED; the owner, 6 Oct 2026: the architecture document is updated whenever a producer is modified).** It names in section 0 the speed edition code/prod_D2_v2.py c497655d54510ff0 (edition 1 of this document, registers/ARCH_D2_V1.md a9018de153fc513d, named prod_D2_v1.py cba24c4137322f2b), its module code/pool_budget_v2.py 387efcfaa653891e, the card edition 2 and the driver v2. The method is unchanged except: coin_tops reads D-1's pack, reads D-1's own moments, keeps the tail's columns (t, arr, bad, bid_px, bid_qty, ask_px, ask_qty, own from i0) and lets the pack go before reading D; _inforce skips the carried stamps when every row is its own, copies the caller's columns only when it must change them, and skips the stable argsort when the keys are already in order; _run and day take budget_mb (pool_budget_v2.run). Sections 1 on are edition 1's text unchanged (their card line numbers point to card edition 1: a line n of edition 1 is line n + 3 of edition 2).

**Edition 3 of this document (CLK, 7 Oct 2026)** = edition 2 (registers/ARCH_D2_V2.md af9900aa4c000d37) with section 0 naming the card edition 3 (registers/CARD_D2_V3.md: edition 2 with the pass line's jobs 9093, 9084, 9107) and the row file ROW_D2_V3.tsv; the producer and everything else as edition 2.

## 0. In force from the speed install (CLK's row file work_CLK/speed/install/ROW_D2_V3.tsv; the edition before: prod_D2_v1.py cba24c4137322f2b, row 24)

| piece | file | sha16 |
|---|---|---|
| card (edition 3, 194 lines) | registers/CARD_D2_V3.md | 80f0a6d271bf5610 |
| settings | registers/SETTINGS_D2_V1.tsv | 64d5823a95e5e801 |
| edge cases (44) | registers/EDGES_D2_V1.tsv | 67c62131b77a1abb |
| producer | code/prod_D2_v2.py | c497655d54510ff0 |
| its coin scheduler | code/pool_budget_v2.py | 387efcfaa653891e |
| the list of its names (12) | registers/METRIC_CLOCK_FIFTHS_V2.tsv, lines 625 to 636 | f0d591017d6df718 |
| day driver | work_CLK/drivers/drive_l0b_D2_v2_day.py | eb03cb25d0e0e0cc |

Kind basic, needs -, MEM 6300 MB, cores 1.5 (the row; T5 job 9084: peak 5,651 MB on 20 Jul plus 10 percent; cpu 39.7 s over day() 25.7 s). Its pass: the card's line 'INSTALL PASS D2 prod_D2_v2.py c497655d54510ff0 T1 PASS T2 PASS T3 PASS T4 PASS T5 PASS jobs 9093,9084,9107'.

## 1. What it is (card part 1, lines 5 to 49)

| question | card lines |
|---|---|
| What it is | 7 to 8 |
| What it is used for | 9 to 10 |
| How to read it | 11 to 19 |
| Who reads it today, and by what rule | 20 to 27 |
| The five decisions | 28 to 37 |
| The settings | 38 to 47 |
| The scale and the limits | 48 to 49 |

## 2. The metrics: 12 names in the register, each pointed to its card lines

Every name follows the card's processing rules (part 3, lines 81 to 112). Columns, each from its file:
- register line: its row in registers/METRIC_CLOCK_FIFTHS_V2.tsv f0d591017d6df718 (kind, unit, scope, clock, fifths, purpose, sources);
- definition: the line of its setting in the card's settings table;
- purpose: the card's "What it is used for" line, then the other part 1 lines that name the setting ("S01 to S06" names each of them);
- named in parts 2 and 3: the lines that name the setting, and for a variant the lines that name its word (for example strict_off);
- edge cases: the cases of EDGES_D2_V1.tsv whose targets column names the setting; for a variant, the cases whose variants column states it (its code, for example V-COV for .coverage);
- clock ruled / built: the register's columns clock_needed and clock_today;
- old names: the setting row's old-names column (the old record's names; never a source of a value);
- built 21 Jul: the name is in the name list of volat_l0b/20260721 (20260721_r5), parts/D2.manifest.tsv.

| name | register line | definition: card line | purpose: card lines | named in parts 2 and 3: card lines | edge cases (count) | clock ruled / built | fifths | old names | built 21 Jul |
|---|---|---|---|---|---|---|---|---|---|
| S01 | 625 | 42 | 9, 26 | 63, 92 | E1 E2 E3 E4 E5 E6 E7 E8 E9 E10 E11 E12 E13 E14 E15 E16 E17 E18 E19 E20 E21 E22 E23 E24 E25 E26 E27 E28 E29 E30 E43 (31) | 60 s / 60 s | NO | EF.ef_microprice | yes |
| S01.quotes_off | 626 | 42 | 9, 26 | 63, 76, 92, 102 | E4 E19 E43 (3) | 60 s / 60 s | NO | - | yes |
| S02 | 627 | 43 | 9, 26, 32, 33 | 63, 93 | E1 E3 E4 E13 E18 E27 E28 E29 E30 (9) | 60 s / 60 s | YES | EF.ef_micro_dev | yes |
| S02.quotes_off | 628 | 43 | 9, 26, 32, 33 | 63, 76, 93, 102 | none (0) | 60 s / 60 s | YES | - | yes |
| S03 | 629 | 44 | 9, 26, 32, 33 | 63, 94 | E1 E2 E3 E4 E8 E13 E18 E27 E28 E30 (10) | 60 s / 60 s | YES | EF.ef_ob_imb | yes |
| S03.quotes_off | 630 | 44 | 9, 26, 32, 33 | 63, 76, 94, 102 | none (0) | 60 s / 60 s | YES | - | yes |
| S04 | 631 | 45 | 9, 26 | 63, 76, 96, 97, 98 | E1 E15 E23 E24 E31 E32 E33 E34 E35 E36 E37 E38 E39 E40 E44 (15) | 60 s / 60 s | YES | spread | yes |
| S04.coverage | 632 | 45 | 9, 26 | 63, 76, 96, 97, 98 | E15 E31 E32 E44 (4) | 60 s / 60 s | NO | - | yes |
| S04.quotes_off | 633 | 45 | 9, 26 | 63, 76, 96, 97, 98, 102 | none (0) | 60 s / 60 s | YES | - | yes |
| S05 | 634 | 46 | 9, 24, 25, 32, 36 | 56, 63, 76, 77, 97, 98, 109 | E1 E23 E33 E36 E37 E38 E39 E40 E41 E42 (10) | 60 s / 60 s | YES | spread_z | yes |
| S05.coverage | 635 | 46 | 9, 24, 25, 32, 36 | 56, 63, 76, 77, 96, 97, 98, 109 | none (0) | 60 s / 60 s | NO | - | yes |
| S05.quotes_off | 636 | 46 | 9, 24, 25, 32, 36 | 56, 63, 76, 77, 97, 98, 102, 109 | none (0) | 60 s / 60 s | YES | - | yes |

Notes, each with its source:
- 12 of the 12 register names are built on 21 Jul.
- Fifths NO (register column fifths): 4 names: S01, S01.quotes_off, S04.coverage, S05.coverage.
- Ruling 5 (DEFINITIONS_OWED_20261005.md bf5c67a0c8af4b52, ruled: keep 23, drop 48, as each row marks): no row of that file is this producer's.

## 3. Inputs (card part 2, lines 50 to 80)

- Part 2's headings: **Inputs** line 52; **Outputs** line 63.
- Producers it needs in a day build (V23 column needs, read from their built parts): -.
- Producer code its edition names (grep of code/prod_D2_v1.py): prod_stamper_v2.
- Its driver work_DB2/drivers_v1/drive_l0b_D2_day.py (sha16 on disk 42bed3561bd9af5f) names: prod_D2_v1 (the edition in force).
- Code of code/ it imports: paths_v1.py e76599a8904cc60c, prod_reader_book_ticker_v2.py 188dc357dba91bd1, prod_reader_quotes_v2.py ffaced29df3c7b2c, prod_stamper_v2.py 3dbca3dc161f813a.
- Settings files its code names: SETTINGS_D2_V1.tsv.
- The inputs of the 21 Jul final (volat_l0b/20260721 = 20260721_r5, parts/D2.inputs.tsv):

| kind | name | sha16 |
|---|---|---|
| job | 6107 | - |
| driver | drive_l0b_D2_day.py | 42bed3561bd9af5f |
| driver | day_build_v1.py | 9b5d541bf4ee0dbc |
| edition | prod_D2_v1.py | cba24c4137322f2b |
| settings | SETTINGS_D2_V1.tsv | 64d5823a95e5e801 |
| marker | book_ticker_v2_20260720 | a528b4c18de6212e |
| marker | book_ticker_v2_20260721 | 09b2a6c4ca82d979 |
| marker | quotes_v2_20260720 | 47c15cbddcedc911 |
| marker | quotes_v2_20260721 | 81d7b59c8c5944d3 |
| links | packs_D2_20260721 | - |
| writer | l0b_write_v2.py | 42623d6e674bd988 |

## 4. Outputs (card part 2, lines 50 to 80)

- Part 2's output lines: **Outputs** line 63.
- Files of a built day, in volat_l0b/<D> (the form: registers/UI_DATA_INTERFACE_V2.md d11555ed2dc665d1, section 2): D2.tsv.gz (header 'name coin as_of_us value known_at_us stale empty_reason flags'); parts/D2.manifest.tsv (edition, rows, names, coins, file sha16, t5_hash, verdict, the name list); parts/D2.inputs.tsv; by_coin/<COIN>.tsv.gz; MANIFEST_<D>.tsv and SEAL_<D>.tsv.
- Size, from parts/D2.manifest.tsv of each day folder: 440,640 rows, 12 names, 51 coins on 20260706, 20260707, 20260708, 20260709, 20260710, 20260711, 20260712, 20260713, 20260714, 20260715, 20260716, 20260717, 20260718, 20260719, 20260720, 20260721; 423,360 rows, 12 names, 49 coins on 20260917.
- registers/UI_DATA_INTERFACE_V2.md lines naming D2: 163, 201, 250, 557, 558.

## 5. How it is computed (card part 3, lines 81 to 112)

- Part 3's headings: **Source.** line 83; **Processing.** line 85; **OPEN choices** line 104.
- In the code: 39 lines marked '# M:' (38 different names) in code/prod_D2_v1.py (grep).
- Lines of the card holding the word OPEN: 104.

## 6. Edge cases (card part 4, lines 113 to 170; registers/EDGES_D2_V1.tsv 67c62131b77a1abb)

- 44 cases in EDGES_D2_V1.tsv: 0 shared input cases (N ids) and 44 own cases (E ids).
- Part 4's headings: **D2's own cases (every boundary of part 3):** line 148.
- Per name: section 2, column edge cases.
- The check: code/edges_check_v14.py e19171305bb52189 with --card (case ids E<n> or N<n>).

## 7. Tests (card part 5, lines 171 to 181)

The test rows of part 5 (the first cell, its line, and the card's words, quoted, cut at 200 characters):

| test | card line | the card says |
|---|---|---|
| T1 Edge cases | 175 | "each case planted as files (plant_Q4_v2.py), run through the producer (prove_D2_v1.py): a case at m through day(), a case at a fire through at() / every setting the case is about gives its exact answe" |
| T2 Two readings | 176 | "each case through the independent reading (oracle_D2_v1.py): edges_check_v14.py --card / it equals the hand answer (EDGES D2 PASS, SELFTEST ALL EXPECTATIONS HOLD)" |
| T3 Real days | 177 | "17 Sep (then 28 Jul and 19 Aug): every setting and the quotes beside, at every minute end, for 3 coins and the market / every value, reason and flag equals the independent reading on the day's raw row" |
| T4 Stamps and empties | 178 | "every value of a day() run / the 8 stamps filled through the stamper; empty never 0; known_at never after as_of; the stamper refuses a value beside a reason and a known_at after as_of" |
| T5 Same bytes | 179 | "day() run twice on 17 Sep / the same hash" |
| T6 Levels | 180 | "from T3 / the per-coin and market scale written into part 1 (not run in this edition)" |

Files part 5 names, with their sha16 on disk today:

| file | sha16 | card lines |
|---|---|---|
| code/edges_check_v14.py | e19171305bb52189 | 176 |
| code/oracle_D2_v1.py | a006913d429b145d | 176 |
| code/plant_Q4_v2.py | 0ca4f913548274d6 | 175 |
| code/prove_D2_v1.py | a643fe958fddc546 | 175 |

No runner job is named in part 5: the receipt of each result is the card's own part 5 (written by the lane that ran the tests).

## 8. Interfaces: who reads D2, and how

| reader | what it reads | how | source |
|---|---|---|---|
| D5 (prod_D5_v1.py) | the code of prod_D2_v1 (an import) | prod_D5_v1.py imports prod_D2_v1: the edition in force |  grep of prod_D5_v1.py |
| PREP_LVF_A2 (fill_LV5_v1.py) | the code of prod_D2_v1 (an import) | fill_LV5_v1.py imports prod_D2_v1: the edition in force |  grep of fill_LV5_v1.py |
| PREP_LVF_A4 (fill_LV5_v1.py) | the code of prod_D2_v1 (an import) | fill_LV5_v1.py imports prod_D2_v1: the edition in force |  grep of fill_LV5_v1.py |
| PREP_LVF_B1 (fill_LV5_v1.py) | the code of prod_D2_v1 (an import) | fill_LV5_v1.py imports prod_D2_v1: the edition in force |  grep of fill_LV5_v1.py |
| PREP_LVF_C4C6 (fill_LV5_v1.py) | the code of prod_D2_v1 (an import) | fill_LV5_v1.py imports prod_D2_v1: the edition in force |  grep of fill_LV5_v1.py |
| PREP_LVF_C5 (fill_LV5_v1.py) | the code of prod_D2_v1 (an import) | fill_LV5_v1.py imports prod_D2_v1: the edition in force |  grep of fill_LV5_v1.py |
| PREP_LVF_D2 (fill_LV5_v1.py) | the code of prod_D2_v1 (an import) | fill_LV5_v1.py imports prod_D2_v1: the edition in force |  grep of fill_LV5_v1.py |
| PREP_LVF_D3 (fill_LV5_v1.py) | the code of prod_D2_v1 (an import) | fill_LV5_v1.py imports prod_D2_v1: the edition in force |  grep of fill_LV5_v1.py |
| PREP_LVF_D4 (fill_LV5_v1.py) | the code of prod_D2_v1 (an import) | fill_LV5_v1.py imports prod_D2_v1: the edition in force |  grep of fill_LV5_v1.py |
| PREP_LVF_E1 (fill_LV5_v1.py) | the code of prod_D2_v1 (an import) | fill_LV5_v1.py imports prod_D2_v1: the edition in force |  grep of fill_LV5_v1.py |
| PREP_LVF_E3 (fill_LV5_v1.py) | the code of prod_D2_v1 (an import) | fill_LV5_v1.py imports prod_D2_v1: the edition in force |  grep of fill_LV5_v1.py |
| PREP_LVF_Y3 (fill_LV5_v1.py) | the code of prod_D2_v1 (an import) | fill_LV5_v1.py imports prod_D2_v1: the edition in force |  grep of fill_LV5_v1.py |
| FIFTHS (prod_FIFTHS_v6.py) | D2's built part | handed in by the day build | V23 row FIFTHS, column needs: D2 |
| HEALTH (prod_HEALTH_v5.py) | D2's built part | handed in by the day build | V23 row HEALTH, column needs: D2 |
| LEVELS, through PREP_LVF_D2 (fill_LV5_v1.py) | D2's values for the LEVELS fill | the PREP row runs before LEVELS in the day build | V23 rows PREP_LVF_D2 and LEVELS, column needs |
| the UI | every name, per coin | u2_read.py 9e36daa49433e596 reads volat_l0b/<D> (by_coin/) | L0B_READERS_AUDIT_V1.md a2c7aea1c2de2448 line 32; UI_EVERY_METRIC_V1.md 10d26a8e60f7f1b8 (20 and 21 Jul: 44,245 of 44,245 producer and name pairs found) |

- Name only, no import line (a docstring, a comment or a string; nothing read through it): the edition or driver of LEVELS names prod_D2_v1.
- registers/L0B_READERS_AUDIT_V1.md a2c7aea1c2de2448 lines naming D2: -.
- An import row says which edition's code the reader loads; ARCH_A1_V1.md and registers/A1_EDITION_USE_V1.md 8cb0638a01931ed5 show what such a row can mean for the values (A1).
- The card's own readers: part 1, "Who reads it today" (section 1).
- The engine: no file ARC read records the engine reading D2's built files (as ARCH_A1_V1.md section 8).

## 9. Build and days

- Every build and rebuild goes through code/day_build_v32.py f531637918e240c6 on the editions register (registers/DAY_BUILD_HOWTO_V4.md 7548cdd613ea1a71). D2's driver: work_DB2/drivers_v1/drive_l0b_D2_day.py 42bed3561bd9af5f, arguments '{D}', packs style driver_dir, MEM 11,600 MB (V23 row D2).
- The editions of D2 in code/:

| file | sha16 | written UTC | status |
|---|---|---|---|
| code/prod_D2_v1.py | cba24c4137322f2b | 2026-10-05T01:09:16Z | in force (V23) |

- The days, from each day folder's parts/D2.manifest.tsv (read 2026-10-06T10:35:55Z; a final is the folder volat_l0b/<D> points to):

| day | folder | edition | rows | coins | D2.tsv.gz sha16 | t5_hash | verdict | written UTC | sealed |
|---|---|---|---|---|---|---|---|---|---|
| 20260706 | 20260706_r3 | prod_D2_v1.py | 440,640 | 51 | 6c5a38833024ed32 | ea15968a72cf2e9c | NO_T5 | 2026-10-05T15:36:16Z | yes |
| 20260707 | 20260707_r3 | prod_D2_v1.py | 440,640 | 51 | fadd64967f6479af | 27470fc71a195741 | NO_T5 | 2026-10-05T15:55:50Z | yes |
| 20260708 | 20260708_r3 | prod_D2_v1.py | 440,640 | 51 | 7834ac05d56ea261 | baffba464f13ade8 | NO_T5 | 2026-10-05T16:15:29Z | yes |
| 20260709 | 20260709_r3 | prod_D2_v1.py | 440,640 | 51 | c75611d5510f145a | b36dc4f1cca73912 | NO_T5 | 2026-10-05T16:38:03Z | yes |
| 20260710 | 20260710_r3 | prod_D2_v1.py | 440,640 | 51 | 64ad8d9145fc4552 | b60df9b23589e20f | NO_T5 | 2026-10-05T16:55:18Z | yes |
| 20260711 | 20260711_r3 | prod_D2_v1.py | 440,640 | 51 | f90896356ef5c3db | 848bf9a31d6b79e7 | NO_T5 | 2026-10-05T16:32:24Z | yes |
| 20260712 | 20260712_r3 | prod_D2_v1.py | 440,640 | 51 | 1b406c62e12b10d2 | 30ddec9cb1ad406d | NO_T5 | 2026-10-05T16:09:38Z | yes |
| 20260713 | 20260713_r3 | prod_D2_v1.py | 440,640 | 51 | c02fd9e4d6b93d4e | 847972a8d99ae121 | NO_T5 | 2026-10-05T15:42:55Z | yes |
| 20260714 | 20260714_r3 | prod_D2_v1.py | 440,640 | 51 | 9a86010ca48b0648 | 1daa5920a8b9f189 | NO_T5 | 2026-10-05T15:22:55Z | yes |
| 20260715 | 20260715_r3 | prod_D2_v1.py | 440,640 | 51 | c9d4d078f10f4492 | 227db129597d1d29 | NO_T5 | 2026-10-05T15:10:52Z | yes |
| 20260716 | 20260716_r3 | prod_D2_v1.py | 440,640 | 51 | bcee25186a484f2b | 89e87a4826fd6cc5 | NO_T5 | 2026-10-05T14:55:52Z | yes |
| 20260717 | 20260717_r3 | prod_D2_v1.py | 440,640 | 51 | e727e9a5006c68c2 | d392d55931cff8a3 | NO_T5 | 2026-10-05T14:19:55Z | yes |
| 20260718 | 20260718_r3 | prod_D2_v1.py | 440,640 | 51 | 3bf2be7554d31dd2 | 3dc70d1c52f04fa5 | NO_T5 | 2026-10-05T13:57:32Z | yes |
| 20260719 | 20260719_r3 | prod_D2_v1.py | 440,640 | 51 | 8312282514d12b89 | 45377db1a1dc2402 | NO_T5 | 2026-10-05T13:56:08Z | yes |
| 20260720 | 20260720_r3 | prod_D2_v1.py | 440,640 | 51 | 074550299cff3498 | 5de7ef4b14b89504 | NO_T5 | 2026-10-05T07:13:21Z | yes |
| 20260721 | 20260721_r5 | prod_D2_v1.py | 440,640 | 51 | 822771584cebeeeb | 8448bc4e6f973838 | NO_T5 | 2026-10-05T10:26:01Z | yes |
| 20260722 | 20260722 | not built | - | - | - | - | - | - | no |
| 20260917 | 20260917 | prod_D2_v1.py | 423,360 | 49 | 257df5826fce2cb2 | 22e3ac10100984af | EQUAL | 2026-10-05T06:19:32Z | no (no SEAL file) |

- NO_T5: no test hash is recorded for that day; EQUAL: the day's hash equals the recorded T5 (UI_DATA_INTERFACE_V2 line 106).

## 10. D2's baseline rows (what the push check will read)

The rows D2 gets in the s2 table of the unit testbed/value_audit/ARCHITECTURE.md (ARCH_A1_V1.md section 12, form A, ruled). Sealed UTC = the file's modification time (stat, UTC). The first row is this file; its sha16 is written in the unit table, as a file cannot hold its own hash.

| piece | path (from this folder) | sha16 | sealed UTC | test that proves it | receipt | does | use when | reads | writes | calls |
|---|---|---|---|---|---|---|---|---|---|---|
| D2 architecture V1 | registers/ARCH_D2_V1.md | (in the unit table) | (when written) | the owner's ruling of the form (ARCH_A1_V1.md section 13, ruled 6 Oct 10:1xZ) | hb/ARC.txt, ARC PACKAGE DONE | D2's architecture: every name to its card lines; inputs, outputs, edge cases, tests, readers, days | before reading or changing D2 | the registers it names | - | - |
| D2 card V1 | registers/CARD_D2_V1.md | 98f320720cef7de3 | 2026-10-05T00:40:09Z | T2 (edges_check_v14 --card) | card part 5 | D2's definition, five parts | before reading or changing D2 | - | - | - |
| D2 settings V1 | registers/SETTINGS_D2_V1.tsv | 64d5823a95e5e801 | 2026-10-05T00:46:00Z | T1, T2 | card part 5 | the settings as data | read by code/prod_D2_v1.py | - | - | - |
| D2 edges V1 | registers/EDGES_D2_V1.tsv | 67c62131b77a1abb | 2026-10-05T00:45:53Z | T2 | card part 5 | the 44 edge cases as data | T1 and T2 | - | - | - |
| D2 oracle_D2_v1.py | code/oracle_D2_v1.py | a006913d429b145d | 2026-10-05T00:53:03Z | named in card part 5 | card part 5, lines 176 | oracle_D2_v1.py (the JUDGE lane, Q4 agent, 5 Oct 2026). PAPER F258. STEP 3 (test), T2: THE INDEPENDENT READING OF D2 top | the tests of card part 5 | - | - | - |
| D2 oracle_D2_v2.py | code/oracle_D2_v2.py | 4eae1468129be2c3 | 2026-10-05T01:16:32Z | - | - | oracle_D2_v2.py (the JUDGE lane, Q4 agent, 5 Oct 2026). PAPER F258. STEP 3 (test), T3. Edition 2 = edition 1 (oracle_D2_ | not named by the card in force or V23 | - | - | - |
| D2 prod_D2_v1.py | code/prod_D2_v1.py | cba24c4137322f2b | 2026-10-05T01:09:16Z | T1 to T5 (card part 5) | card part 5, lines 171 on | prod_D2_v1.py (the JUDGE lane, Q4 agent, 5 Oct 2026). PAPER F258. STEP 2 (build): THE PRODUCER OF D2 top_of_book, writte | the edition in force (L0B_EDITIONS_V23) | - | - | paths_v1, prod_reader_book_ticker_v2, prod_reader_quotes_v2, prod_stamper_v2 |
| D2 prove_D2_v1.py | code/prove_D2_v1.py | a643fe958fddc546 | 2026-10-05T01:09:16Z | named in card part 5 | card part 5, lines 175 | prove_D2_v1.py (the JUDGE lane, Q4 agent, 5 Oct 2026). PAPER F258. A copy of prove_D1_v1.py (0c3efa1f6e6be767) for D2: t | the tests of card part 5 | - | - | - |
| D2 prove_D2_v2.py | code/prove_D2_v2.py | 4109e7020fe30070 | 2026-10-05T01:16:32Z | - | - | prove_D2_v2.py (the JUDGE lane, Q4 agent, 5 Oct 2026). PAPER F258. STEP 3 (test) of D2 on a real day: T3, T4, T5 and the | not named by the card in force or V23 | - | - | - |

Not rows (outside the repo, on the WDBLACK drive; ARCH_A1_V1.md open choice 3 A): the driver work_DB2/drivers_v1/drive_l0b_D2_day.py 42bed3561bd9af5f.
The shared pieces it runs on get their rows in the unit's SHARED table: code/paths_v1.py, code/prod_reader_book_ticker_v2.py, code/prod_reader_quotes_v2.py, code/prod_stamper_v2.py; the checker code/edges_check_v14.py and the builder code/day_build_v32.py.

## 11. Every edition of D2 (the baseline of 7 Oct 2026)

Generated 2026-10-07T19:17Z by work_JUDGE/docs/arch_baseline_v3.py 28c116384d02e97a from registers/PRODUCER_EDITIONS.tsv b8cfa057f77ef30c (its 179 rows) and code/. The same rows are in REGISTER.tsv (editions.*).

**In force:** row 147 (2026-10-07T14:00:37Z, INSTALL): prod_D2_v2.py c497655d54510ff0; driver ${DATA_DRIVE}/judge_scratch/work_CLK/drivers/drive_l0b_D2_v2_day.py eb03cb25d0e0e0cc; card CARD_D2_V3.md 80f0a6d271bf5610; status IN.

### 11a. Every installed row of D2, oldest first

| row | installed (UTC) | kind | edition | sha16 | driver | driver sha16 | card | status | the installer's pass record | the newest part of the row's note |
|---|---|---|---|---|---|---|---|---|---|---|
| 24 | 2026-10-07T00:39:53Z | SEED | prod_D2_v1.py | cba24c4137322f2b | drive_l0b_D2_day.py | 42bed3561bd9af5f | CARD_D2_V1.md | IN | SEED L0B_EDITIONS_E1_DRAFT_V8.tsv 176debbdb7a95b5a READY (E1R: Wed Oct 7 00:31:39 UTC 2026 E) | - |
| 147 | 2026-10-07T14:00:37Z | INSTALL | prod_D2_v2.py | c497655d54510ff0 | drive_l0b_D2_v2_day.py | eb03cb25d0e0e0cc | CARD_D2_V3.md | IN | INSTALL PASS D2 prod_D2_v2.py c497655d54510ff0 jobs 9093,9084,9107; card CARD_D2_V3.md 80f0a6d271bf5610 | SPEED edition (CLK, 7 Oct 2026): prod_D2_v2 = v1 with the same values from less memory and CPU (CARD_D2_V3); T5 job 9084: 19 Jul 44e9a06dca1da0d8 and 20 Jul 0c9a60f41b2ba423, the finals byte for byte; cpu 34.6 / 39.7 s; the edition before: - |

### 11b. Every code file of its edition family in code/ (installed or not)

| file | sha16 | installed in rows | the file's own first line |
|---|---|---|---|
| prod_D2_v1.py | cba24c4137322f2b | 24 | prod_D2_v1.py (the JUDGE lane, Q4 agent, 5 Oct 2026). PAPER F258. STEP 2 (build): THE PRODUCER OF D2 top_of_book, written from its card |
| prod_D2_v2.py | c497655d54510ff0 | 147 | prod_D2_v2.py (CLK for the JUDGE, 7 Oct 2026 13:4xZ, DRAFT; FOR CLK 12:31:06Z and 13:23:53Z SPEED: a peak of 6 GB at most, the output |

A new edition of D2 adds its row to PRODUCER_EDITIONS (the installer) and a new edition of this document whose section 0 names its sha16 (arch_check) and whose section 11 adds the row.
