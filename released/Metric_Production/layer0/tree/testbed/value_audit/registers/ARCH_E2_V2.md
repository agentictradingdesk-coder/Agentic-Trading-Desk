# E2 open_interest: the architecture document (edition 2)

Edition 2 of this document (the JUDGE, 7 Oct 2026, PAPER F258) = ARCH_E2_V1.md cb7baa7be6522532 with ONLY section 11 added (every edition of E2, the owner 21:05 Berlin). Sections 0 to 10 are unchanged.

ARC for the JUDGE, 6 Oct 2026, PAPER F258. Board PLAN_v58 item 4b. The form: registers/ARCH_A1_V1.md 9539daf3e0259a9b (the template; its section 13 ruled 6 Oct 10:1xZ, choices 1 to 5 A).

How to read this file: it points, it never defines; every definition is a line of the card, given by its line number; every fact names its source (a file with its sha16, a line, a job, a folder). A gap is written as a gap. Paths as in ARCH_A1_V1.md: code/ and registers/ of testbed/value_audit; work_<lane>/ is ${DATA_DRIVE}/judge_scratch/work_<lane>/; volat_l0b/<D> is the day's final folder. Written by one-off shell commands from the files named; no generator file is saved.

## 0. In force (registers/L0B_EDITIONS_V23.tsv 1ebab7f340067d30, row E2)

| piece | file | sha16 |
|---|---|---|
| card (edition 1, 207 lines) | registers/CARD_E2_V1.md | 65b57ca4ad4c2bc0 |
| settings | registers/SETTINGS_E2_V1.tsv | a27366abe16a834b |
| edge cases (54) | registers/EDGES_E2_V1.tsv | 967bf3609af1b343 |
| producer | code/prod_E2_v1.py | b4a4448d6add1351 |
| the list of its names (13) | registers/METRIC_CLOCK_FIFTHS_V2.tsv, lines 699 to 711 | f0d591017d6df718 |
| day driver | work_DB2/drivers_v1/drive_l0b_E2_day.py | d72bcb0227bba55a |

Kind basic, needs -, status IN, MEM 1,500 MB, 1.9 s on 20 Jul (V23 row E2: kind, needs, status, mem_mb, seconds_20jul).

## 1. What it is (card part 1, lines 5 to 59)

| question | card lines |
|---|---|
| What it is | 7 to 8 |
| What it is used for | 9 to 10 |
| How to read it | 11 to 19 |
| Who reads it today, and by what rule | 20 to 31 |
| The five decisions | 32 to 43 |
| The settings | 44 to 57 |
| The scale and the limits: | 58 to 59 |

## 2. The metrics: 13 names in the register, each pointed to its card lines

Every name follows the card's processing rules (part 3, lines 94 to 124). Columns, each from its file:
- register line: its row in registers/METRIC_CLOCK_FIFTHS_V2.tsv f0d591017d6df718 (kind, unit, scope, clock, fifths, purpose, sources);
- definition: the line of its setting in the card's settings table;
- purpose: the card's "What it is used for" line, then the other part 1 lines that name the setting ("S01 to S06" names each of them);
- named in parts 2 and 3: the lines that name the setting, and for a variant the lines that name its word (for example strict_off);
- edge cases: the cases of EDGES_E2_V1.tsv whose targets column names the setting; for a variant, the cases whose variants column states it (its code, for example V-COV for .coverage);
- clock ruled / built: the register's columns clock_needed and clock_today;
- old names: the setting row's old-names column (the old record's names; never a source of a value);
- built 21 Jul: the name is in the name list of volat_l0b/20260721 (20260721_r5), parts/E2.manifest.tsv.

| name | register line | definition: card line | purpose: card lines | named in parts 2 and 3: card lines | edge cases (count) | clock ruled / built | fifths | old names | built 21 Jul |
|---|---|---|---|---|---|---|---|---|---|
| S01 | 699 | 48 | 9, 28 | 74, 88, 108 | E1 E2 E3 E7 E9 E16 E17 E21 E26 E28 E30 E32 E36 E38 E39 E40 E47 E48 E49 E60 E61 E64 E65 E66 E67 E68 E71 E72 E76 E82 E83 E84 E85 E86 E87 E91 (36) | 60 s / 60 s | YES | EF.ef_oi_bn_level | yes |
| S01.any_age_off | 700 | 48 | 9, 28 | 74, 88, 106, 108, 119 | E48 E61 E65 E68 (4) | 60 s / 60 s | YES | - | yes |
| S02 | 701 | 49 | 9, 27, 28, 56 | 74, 88, 108 | E1 E2 E3 E7 E8 E9 E16 E28 E30 E32 E38 E47 E48 E49 E50 E60 E61 E64 E82 E83 (20) | 60 s / 60 s | YES | m1_oi, m5_oi | yes |
| S02.any_age_off | 702 | 49 | 9, 27, 28, 56 | 74, 88, 106, 108, 119 | E48 E61 (2) | 60 s / 60 s | YES | - | yes |
| S03 | 703 | 50 | 9, 28 | 74, 110 | E1 E9 E28 E30 E32 E38 E48 E60 E61 E64 E65 E67 E68 E76 E77 (15) | 60 s / 60 s | NO | m1_oi_carried | yes |
| S04 | 704 | 51 | 9, 28, 36 | 74, 88, 109 | E1 E7 E28 E30 E32 E69 E70 E71 E72 E73 E74 E75 E82 E89 E90 (15) | 60 s / 60 s | YES | EF.ef_oi_bn_pct_10m | yes |
| S04.any_age_off | 705 | 51 | 9, 28, 36 | 74, 88, 106, 109, 119 | E90 (1) | 60 s / 60 s | YES | - | yes |
| S05 | 706 | 52 | 9, 28 | 74, 88, 108 | E1 E7 E9 E21 E28 E30 E50 E62 E63 E88 E91 (11) | 60 s / 60 s | YES | CUBE.hl_oi | yes |
| S05.any_age_off | 707 | 52 | 9, 28 | 74, 88, 106, 108, 119 | E63 (1) | 60 s / 60 s | YES | - | yes |
| S06 | 708 | 53 | 9, 28 | 74, 88, 109 | E1 E7 E28 E30 E88 E91 (6) | 60 s / 60 s | YES | EF.ef_oi_hl_pct_10m | yes |
| S06.any_age_off | 709 | 53 | 9, 28 | 74, 88, 106, 109, 119 | none (0) | 60 s / 60 s | YES | - | yes |
| S07 | 710 | 54 | 9, 24, 25, 26, 38, 42 | 74, 88, 109, 111 | E1 E2 E3 E7 E8 E9 E16 E17 E21 E26 E28 E30 E31 E32 E36 E39 E40 E47 E48 E50 E65 E66 E67 E72 E78 E79 E80 E81 E82 E84 (30) | 60 s / 60 s | YES | oi_vel | yes |
| S07.coverage | 711 | 54 | 9, 24, 25, 26, 38, 42 | 74, 88, 109, 111 | E17 E28 E31 E36 E39 E65 E67 E72 E78 E84 (10) | 60 s / 60 s | NO | - | yes |

Notes, each with its source:
- 13 of the 13 register names are built on 21 Jul.
- Fifths NO (register column fifths): 2 names: S03, S07.coverage.
- Ruling 5 (DEFINITIONS_OWED_20261005.md bf5c67a0c8af4b52, ruled: keep 23, drop 48, as each row marks): no row of that file is this producer's.

## 3. Inputs (card part 2, lines 60 to 93)

- Part 2's headings: **Inputs** line 62; **Outputs** line 73.
- Producers it needs in a day build (V23 column needs, read from their built parts): -.
- Producer code its edition names (grep of code/prod_E2_v1.py): prod_stamper_v2.
- Its driver work_DB2/drivers_v1/drive_l0b_E2_day.py (sha16 on disk d72bcb0227bba55a) names: prod_E2_v1 (the edition in force).
- Code of code/ it imports: paths_v1.py e76599a8904cc60c, prod_reader_derivative_ticker_v2.py eff8ca4dd522a81c, prod_reader_hl_derivative_ticker_v1.py 34d0d2cc7ddbcab5, prod_stamper_v2.py 3dbca3dc161f813a.
- Settings files its code names: SETTINGS_E2_V1.tsv.
- The inputs of the 21 Jul final (volat_l0b/20260721 = 20260721_r5, parts/E2.inputs.tsv):

| kind | name | sha16 |
|---|---|---|
| job | 6124 | - |
| driver | drive_l0b_E2_day.py | d72bcb0227bba55a |
| driver | day_build_v1.py | 9b5d541bf4ee0dbc |
| edition | prod_E2_v1.py | b4a4448d6add1351 |
| settings | SETTINGS_E2_V1.tsv | a27366abe16a834b |
| marker | derivative_ticker_v2_20260720 | 8820d20bfc7b3146 |
| marker | derivative_ticker_v2_20260721 | 93dbfdfa15fd438f |
| marker | hl_derivative_ticker_v1_20260720 | 58964dc63797c2a8 |
| marker | hl_derivative_ticker_v1_20260720_v2 | dc99a4f7965328fb |
| marker | hl_derivative_ticker_v1_20260721 | 5837035d7ba8488f |
| links | packs_E2_20260721 | - |
| writer | l0b_write_v2.py | 42623d6e674bd988 |

## 4. Outputs (card part 2, lines 60 to 93)

- Part 2's output lines: **Outputs** line 73.
- Files of a built day, in volat_l0b/<D> (the form: registers/UI_DATA_INTERFACE_V2.md d11555ed2dc665d1, section 2): E2.tsv.gz (header 'name coin as_of_us value known_at_us stale empty_reason flags'); parts/E2.manifest.tsv (edition, rows, names, coins, file sha16, t5_hash, verdict, the name list); parts/E2.inputs.tsv; by_coin/<COIN>.tsv.gz; MANIFEST_<D>.tsv and SEAL_<D>.tsv.
- Size, from parts/E2.manifest.tsv of each day folder: 794,880 rows, 13 names, 51 coins on 20260706, 20260707, 20260708, 20260709, 20260710, 20260711, 20260712, 20260713, 20260714, 20260715, 20260716, 20260717, 20260718, 20260719, 20260720, 20260721; 763,200 rows, 13 names, 49 coins on 20260917.
- registers/UI_DATA_INTERFACE_V2.md lines naming E2: 168, 255, 569, 570.

## 5. How it is computed (card part 3, lines 94 to 124)

- Part 3's headings: **Source.** line 96; **Processing.** line 101; **Open choices (OPEN: the recommended one first, applied).** line 118.
- In the code: 36 lines marked '# M:' (36 different names) in code/prod_E2_v1.py (grep).
- Lines of the card holding the word OPEN: 106, 109, 111, 118.

## 6. Edge cases (card part 4, lines 125 to 194; registers/EDGES_E2_V1.tsv 967bf3609af1b343)

- 54 cases in EDGES_E2_V1.tsv: 0 shared input cases (N ids) and 54 own cases (E ids).
- Part 4's headings: **E2's own cases:** line 158.
- Per name: section 2, column edge cases.
- The check: code/edges_check_v14.py e19171305bb52189 with --card (case ids E<n> or N<n>).

## 7. Tests (card part 5, lines 195 to 207)

The test rows of part 5 (the first cell, its line, and the card's words, quoted, cut at 200 characters):

| test | card line | the card says |
|---|---|---|
| T1 Edge cases | 199 | "each case planted as real files (code/plant_E_v1.py), run through code/prod_E2_v1.py: day() at m, at() at a fire (code/prove_E2_v1.py) / every setting the case is about gives its exact answer, flags, " |
| T2 Two readings | 200 | "each case through the independent reading (code/oracle_E2_v1.py), before building: code/edges_check_v14.py --card / it equals the hand answer; the checker's self-test holds" |
| T3 Real day | 201 | "17 Sep 2026: every setting of 3 coins (BTC, 1000PEPE, HYPE: a large, a 1000x and a 4 h funding coin) and the market, at every minute end / every value equals the independent reading run on the day's r" |
| T4 Stamps and empties | 202 | "every value of the real day / the 8 stamps filled through stamp_rows; empty never 0; known_at never after as_of" |
| T5 Same bytes | 203 | "day() of 17 Sep run twice / the same hash" |
| T6 Levels | 204 | "from T3 / the per-coin and market scale written into part 1 (not in this pass)" |

Files part 5 names, with their sha16 on disk today:

| file | sha16 | card lines |
|---|---|---|
| code/edges_check_v14.py | e19171305bb52189 | 200 |
| code/oracle_E2_v1.py | 663ca4746f333cba | 200 |
| code/plant_E_v1.py | 591d44a3c34cd58e | 199 |
| code/prod_E2_v1.py | b4a4448d6add1351 | 199 |
| code/prove_E2_v1.py | affdfdde01a1a49d | 199 |

No runner job is named in part 5: the receipt of each result is the card's own part 5 (written by the lane that ran the tests).

## 8. Interfaces: who reads E2, and how

| reader | what it reads | how | source |
|---|---|---|---|
| A6 (prod_A6_v1.py) | the code of prod_E2_v1 (an import) | prod_A6_v1.py imports prod_E2_v1: the edition in force |  grep of prod_A6_v1.py |
| A7 (prod_A7_v1.py) | the code of prod_E2_v1 (an import) | prod_A7_v1.py imports prod_E2_v1: the edition in force |  grep of prod_A7_v1.py |
| COIN_C2 (prod_COIN_C2_v2.py) | the code of prod_E2_v1 (an import) | drive_l0b_COIN_C2_v2_anyday.py imports prod_E2_v1: the edition in force |  grep of drive_l0b_COIN_C2_v2_anyday.py |
| COIN_C2 (prod_COIN_C2_v2.py) | the code of prod_E2_v1 (an import) | prod_COIN_C2_v2.py imports prod_E2_v1: the edition in force |  grep of prod_COIN_C2_v2.py |
| PREP_TCC1B (prod_COIN_C1B_v1.py) | the code of prod_E2_v1 (an import) | rows_TCin_v1.py imports prod_E2_v1: the edition in force |  grep of rows_TCin_v1.py |
| PREP_TCC1C3 (prod_COIN_C3_v1.py) | the code of prod_E2_v1 (an import) | rows_TCin_v1.py imports prod_E2_v1: the edition in force |  grep of rows_TCin_v1.py |
| FIFTHS (prod_FIFTHS_v6.py) | E2's built part | handed in by the day build | V23 row FIFTHS, column needs: E2 |
| HEALTH (prod_HEALTH_v5.py) | E2's built part | handed in by the day build | V23 row HEALTH, column needs: E2 |
| the UI | every name, per coin | u2_read.py 9e36daa49433e596 reads volat_l0b/<D> (by_coin/) | L0B_READERS_AUDIT_V1.md a2c7aea1c2de2448 line 32; UI_EVERY_METRIC_V1.md 10d26a8e60f7f1b8 (20 and 21 Jul: 44,245 of 44,245 producer and name pairs found) |

- Name only, no import line (a docstring, a comment or a string; nothing read through it): the edition or driver of COIN_C1B names prod_E2_v1.
- registers/L0B_READERS_AUDIT_V1.md a2c7aea1c2de2448 lines naming E2: -.
- An import row says which edition's code the reader loads; ARCH_A1_V1.md and registers/A1_EDITION_USE_V1.md 8cb0638a01931ed5 show what such a row can mean for the values (A1).
- The card's own readers: part 1, "Who reads it today" (section 1).
- The engine: no file ARC read records the engine reading E2's built files (as ARCH_A1_V1.md section 8).

## 9. Build and days

- Every build and rebuild goes through code/day_build_v32.py f531637918e240c6 on the editions register (registers/DAY_BUILD_HOWTO_V4.md 7548cdd613ea1a71). E2's driver: work_DB2/drivers_v1/drive_l0b_E2_day.py d72bcb0227bba55a, arguments '{D}', packs style driver_dir, MEM 1,500 MB (V23 row E2).
- The editions of E2 in code/:

| file | sha16 | written UTC | status |
|---|---|---|---|
| code/prod_E2_v1.py | b4a4448d6add1351 | 2026-10-04T22:30:07Z | in force (V23) |

- The days, from each day folder's parts/E2.manifest.tsv (read 2026-10-06T10:35:55Z; a final is the folder volat_l0b/<D> points to):

| day | folder | edition | rows | coins | E2.tsv.gz sha16 | t5_hash | verdict | written UTC | sealed |
|---|---|---|---|---|---|---|---|---|---|
| 20260706 | 20260706_r3 | prod_E2_v1.py | 794,880 | 51 | 0f66943fa10e0f58 | f06948faa6017099 | NO_T5 | 2026-10-05T15:35:00Z | yes |
| 20260707 | 20260707_r3 | prod_E2_v1.py | 794,880 | 51 | e798bd3764f699eb | 282959d056e2690f | NO_T5 | 2026-10-05T15:53:43Z | yes |
| 20260708 | 20260708_r3 | prod_E2_v1.py | 794,880 | 51 | d685ff94fc45c0c6 | 94cbad398d4bf499 | NO_T5 | 2026-10-05T16:13:42Z | yes |
| 20260709 | 20260709_r3 | prod_E2_v1.py | 794,880 | 51 | 78a0e4d41c4aef73 | f85c93fec864bfd5 | NO_T5 | 2026-10-05T16:37:36Z | yes |
| 20260710 | 20260710_r3 | prod_E2_v1.py | 794,880 | 51 | 762e93818140d67b | 7e722e7b620263cd | NO_T5 | 2026-10-05T16:48:51Z | yes |
| 20260711 | 20260711_r3 | prod_E2_v1.py | 794,880 | 51 | ee19670015767ccc | 8e0d3b53d2656cb3 | NO_T5 | 2026-10-05T16:25:04Z | yes |
| 20260712 | 20260712_r3 | prod_E2_v1.py | 794,880 | 51 | ad32158cc19a1f22 | 735ca03138e661a2 | NO_T5 | 2026-10-05T16:02:21Z | yes |
| 20260713 | 20260713_r3 | prod_E2_v1.py | 794,880 | 51 | bc18a55b5feef41c | c412cb420296d596 | NO_T5 | 2026-10-05T15:32:37Z | yes |
| 20260714 | 20260714_r3 | prod_E2_v1.py | 794,880 | 51 | 9c799b201034c8ef | 657ee841a1af486e | NO_T5 | 2026-10-05T15:20:09Z | yes |
| 20260715 | 20260715_r3 | prod_E2_v1.py | 794,880 | 51 | d9d358e4c2e43339 | 3406bbac0db397fd | NO_T5 | 2026-10-05T15:05:38Z | yes |
| 20260716 | 20260716_r3 | prod_E2_v1.py | 794,880 | 51 | 4e352346edb9daf7 | 21733074dfa00dc2 | NO_T5 | 2026-10-05T14:47:49Z | yes |
| 20260717 | 20260717_r3 | prod_E2_v1.py | 794,880 | 51 | 52b7649e06a95fe0 | 8f7520a397243e6f | NO_T5 | 2026-10-05T14:17:23Z | yes |
| 20260718 | 20260718_r3 | prod_E2_v1.py | 794,880 | 51 | cafbe8e89958b730 | e13ebfd856d399eb | NO_T5 | 2026-10-05T13:56:43Z | yes |
| 20260719 | 20260719_r3 | prod_E2_v1.py | 794,880 | 51 | 1b76855dc3038410 | 4be3f4246460c521 | NO_T5 | 2026-10-05T13:52:37Z | yes |
| 20260720 | 20260720_r3 | prod_E2_v1.py | 794,880 | 51 | 1a4d26dd04d98d49 | 3c19b44e3c72554f | NO_T5 | 2026-10-05T07:10:19Z | yes |
| 20260721 | 20260721_r5 | prod_E2_v1.py | 794,880 | 51 | cd6635bbbc3af2a7 | 7200b270bcab6a79 | NO_T5 | 2026-10-05T10:27:50Z | yes |
| 20260722 | 20260722 | not built | - | - | - | - | - | - | no |
| 20260917 | 20260917 | prod_E2_v1.py | 763,200 | 49 | 8e155f85c62daa53 | 43f46ed3f2a3b1cb | EQUAL | 2026-10-05T06:19:23Z | no (no SEAL file) |

- NO_T5: no test hash is recorded for that day; EQUAL: the day's hash equals the recorded T5 (UI_DATA_INTERFACE_V2 line 106).

## 10. E2's baseline rows (what the push check will read)

The rows E2 gets in the s2 table of the unit testbed/value_audit/ARCHITECTURE.md (ARCH_A1_V1.md section 12, form A, ruled). Sealed UTC = the file's modification time (stat, UTC). The first row is this file; its sha16 is written in the unit table, as a file cannot hold its own hash.

| piece | path (from this folder) | sha16 | sealed UTC | test that proves it | receipt | does | use when | reads | writes | calls |
|---|---|---|---|---|---|---|---|---|---|---|
| E2 architecture V1 | registers/ARCH_E2_V1.md | (in the unit table) | (when written) | the owner's ruling of the form (ARCH_A1_V1.md section 13, ruled 6 Oct 10:1xZ) | hb/ARC.txt, ARC PACKAGE DONE | E2's architecture: every name to its card lines; inputs, outputs, edge cases, tests, readers, days | before reading or changing E2 | the registers it names | - | - |
| E2 card V1 | registers/CARD_E2_V1.md | 65b57ca4ad4c2bc0 | 2026-10-04T22:13:02Z | T2 (edges_check_v14 --card) | card part 5 | E2's definition, five parts | before reading or changing E2 | - | - | - |
| E2 settings V1 | registers/SETTINGS_E2_V1.tsv | a27366abe16a834b | 2026-10-04T22:14:44Z | T1, T2 | card part 5 | the settings as data | read by code/prod_E2_v1.py | - | - | - |
| E2 edges V1 | registers/EDGES_E2_V1.tsv | 967bf3609af1b343 | 2026-10-04T22:16:56Z | T2 | card part 5 | the 54 edge cases as data | T1 and T2 | - | - | - |
| E2 oracle_E2_v1.py | code/oracle_E2_v1.py | 663ca4746f333cba | 2026-10-04T22:21:19Z | named in card part 5 | card part 5, lines 200 | oracle_E2_v1.py (the JUDGE lane, 4 Oct 2026). PAPER F258. STEP 3 (test), T2: THE INDEPENDENT READING OF E2 open_interest | the tests of card part 5 | - | - | - |
| E2 oracle_E2_v2.py | code/oracle_E2_v2.py | e40a4058e02acfd0 | 2026-10-04T22:57:52Z | - | - | oracle_E2_v2.py (the JUDGE lane, 5 Oct 2026). PAPER F258. STEP 3 (test), T3. Edition 2 = edition 1 (oracle_E2_v1.py 663c | not named by the card in force or V23 | - | - | - |
| E2 prod_E2_v1.py | code/prod_E2_v1.py | b4a4448d6add1351 | 2026-10-04T22:30:07Z | T1 to T5 (card part 5) | card part 5, lines 195 on | prod_E2_v1.py (the JUDGE lane, 4 Oct 2026). PAPER F258. STEP 2 (build): THE PRODUCER OF E2 open_interest, written from i | the edition in force (L0B_EDITIONS_V23) | - | - | paths_v1, prod_reader_derivative_ticker_v2, prod_reader_hl_derivative_ticker_v1, prod_stamper_v2 |
| E2 prove_E2_v1.py | code/prove_E2_v1.py | affdfdde01a1a49d | 2026-10-04T22:33:22Z | named in card part 5 | card part 5, lines 199 | prove_E2_v1.py (the JUDGE lane, 4 Oct 2026). PAPER F258. STEP 3 (test) of E2 open_interest, made from prove_A1_v2.py (58 | the tests of card part 5 | - | - | - |

Not rows (outside the repo, on the WDBLACK drive; ARCH_A1_V1.md open choice 3 A): the driver work_DB2/drivers_v1/drive_l0b_E2_day.py d72bcb0227bba55a.
The shared pieces it runs on get their rows in the unit's SHARED table: code/paths_v1.py, code/prod_reader_derivative_ticker_v2.py, code/prod_reader_hl_derivative_ticker_v1.py, code/prod_stamper_v2.py; the checker code/edges_check_v14.py and the builder code/day_build_v32.py.

## 11. Every edition of E2 (the baseline of 7 Oct 2026)

Generated 2026-10-07T19:17Z by work_JUDGE/docs/arch_baseline_v3.py 28c116384d02e97a from registers/PRODUCER_EDITIONS.tsv b8cfa057f77ef30c (its 179 rows) and code/. The same rows are in REGISTER.tsv (editions.*).

**In force:** row 29 (2026-10-07T00:39:53Z, SEED): prod_E2_v1.py b4a4448d6add1351; driver ${DATA_DRIVE}/judge_scratch/work_DB2/drivers_v1/drive_l0b_E2_day.py d72bcb0227bba55a; card CARD_E2_V1.md 65b57ca4ad4c2bc0; status IN.

### 11a. Every installed row of E2, oldest first

| row | installed (UTC) | kind | edition | sha16 | driver | driver sha16 | card | status | the installer's pass record | the newest part of the row's note |
|---|---|---|---|---|---|---|---|---|---|---|
| 29 | 2026-10-07T00:39:53Z | SEED | prod_E2_v1.py | b4a4448d6add1351 | drive_l0b_E2_day.py | d72bcb0227bba55a | CARD_E2_V1.md | IN | SEED L0B_EDITIONS_E1_DRAFT_V8.tsv 176debbdb7a95b5a READY (E1R: Wed Oct 7 00:31:39 UTC 2026 E) | - |

### 11b. Every code file of its edition family in code/ (installed or not)

| file | sha16 | installed in rows | the file's own first line |
|---|---|---|---|
| prod_E2_v1.py | b4a4448d6add1351 | 29 | prod_E2_v1.py (the JUDGE lane, 4 Oct 2026). PAPER F258. STEP 2 (build): THE PRODUCER OF E2 open_interest, written from its card |

A new edition of E2 adds its row to PRODUCER_EDITIONS (the installer) and a new edition of this document whose section 0 names its sha16 (arch_check) and whose section 11 adds the row.
