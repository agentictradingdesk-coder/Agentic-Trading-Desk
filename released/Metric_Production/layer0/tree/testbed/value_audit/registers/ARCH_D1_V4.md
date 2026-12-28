# D1 ofi_top: the architecture document (edition 4)

Edition 4 of this document (the JUDGE, 7 Oct 2026, PAPER F258) = ARCH_D1_V3.md 57b742191a9cbd46 with ONLY section 11 added (every edition of D1, the owner 21:05 Berlin). Sections 0 to 10 are unchanged.

ARC for the JUDGE, 6 Oct 2026, PAPER F258. Board PLAN_v58 item 4b. The form: registers/ARCH_A1_V1.md 9539daf3e0259a9b (the template; its section 13 ruled 6 Oct 10:1xZ, choices 1 to 5 A).

How to read this file: it points, it never defines; every definition is a line of the card, given by its line number; every fact names its source (a file with its sha16, a line, a job, a folder). A gap is written as a gap. Paths as in ARCH_A1_V1.md: code/ and registers/ of testbed/value_audit; work_<lane>/ is ${DATA_DRIVE}/judge_scratch/work_<lane>/; volat_l0b/<D> is the day's final folder. Written by one-off shell commands from the files named; no generator file is saved.


**Edition 2 of this document (ARC, 6 Oct 2026, FOR ARC 21:52:59Z, E1R (N) 21:49:49Z).** It names the edition of the rebuild of 20 and 21 Jul in section 0: code/prod_D1_v2.py 646ce6173c7d3a78 (edition 1 of this document, registers/ARCH_D1_V1.md 6c4bcbb7ea4630b6, named prod_D1_v1.py abd31664c1bc520c). Sections 1 to 10 below are edition 1's text unchanged: their card line numbers point to the card edition 1 named, not to registers/CARD_D1_V2.md; re-pointing them to this card is the next edition of this document (a gap, written). As implemented on 6 Oct 2026.

**Edition 3 of this document (CLK for the JUDGE, 7 Oct 2026; board spC, SPEED; the owner, 6 Oct 2026: the architecture document is updated whenever a producer is modified).** It names in section 0 the speed edition code/prod_D1_v4.py e872b4bf0ad5d0d0 (edition 2 of this document, registers/ARCH_D1_V2.md a43d3bd2bedbb811, named prod_D1_v2.py 646ce6173c7d3a78), its new module code/pool_budget_v2.py 387efcfaa653891e, the card edition 3 and the driver v4. The method is unchanged except: Book.__init__ reads D-1 (its tail copied) and lets the pack go before D; the flows are made with in-place operations; coin_job reads each setting through Book.ev_all (vectorized checks, np.searchsorted over all ends, np.add, np.maximum and np.logical_or reduceat over the windows' row ranges; ev() for a window with a late row or ending at the last row; the results kept per (W, at_e, points)); day(..., budget_mb) runs the coins through pool_budget_v2.run. Sections 1 to 10 below are edition 1's text unchanged (a gap, written, as in edition 2).

## 0. In force from the speed install (CLK's row file work_CLK/speed/install/ROW_D1_V3.tsv; the edition before: prod_D1_v2.py 646ce6173c7d3a78)

| piece | file | sha16 |
|---|---|---|
| card (edition 3, 236 lines) | registers/CARD_D1_V3.md | 4a05b7fcd813aa6a |
| settings | registers/SETTINGS_D1_V2.tsv | 299597cafc3fe2b7 |
| edge cases | registers/EDGES_D1_V2.tsv | 0eebb8caffb35d64 |
| producer | code/prod_D1_v4.py | e872b4bf0ad5d0d0 |
| its coin scheduler | code/pool_budget_v2.py | 387efcfaa653891e |
| the list of its names (30) | registers/METRIC_CLOCK_FIFTHS_V2.tsv, lines 595 to 624 | f0d591017d6df718 |
| day driver | work_CLK/drivers/drive_l0b_D1_v4_day.py | fb2c734aada3fc22 |

Kind basic, needs -, MEM 9500 MB, cores 1.4 (the row; measured by T5 job 8992: peak 8,650 MB on 20 Jul plus 10 percent; cpu 73.7 s over day() 53.3 s). Its pass: the card's line 'INSTALL PASS D1 prod_D1_v4.py e872b4bf0ad5d0d0 T1 PASS T2 PASS T3 PASS T4 PASS T5 PASS jobs 8926,8991,8992,9015'.

## 1. What it is (card part 1, lines 5 to 51)

| question | card lines |
|---|---|
| What it is | 7 to 8 |
| What it is used for | 9 to 10 |
| How to read it | 11 to 17 |
| Who reads it today, and by what rule | 18 to 24 |
| The five decisions | 25 to 34 |
| The settings | 35 to 49 |
| The scale and the limits | 50 to 51 |

## 2. The metrics: 30 names in the register, each pointed to its card lines

Every name follows the card's processing rules (part 3, lines 85 to 123). Columns, each from its file:
- register line: its row in registers/METRIC_CLOCK_FIFTHS_V2.tsv f0d591017d6df718 (kind, unit, scope, clock, fifths, purpose, sources);
- definition: the line of its setting in the card's settings table;
- purpose: the card's "What it is used for" line, then the other part 1 lines that name the setting ("S01 to S06" names each of them);
- named in parts 2 and 3: the lines that name the setting, and for a variant the lines that name its word (for example strict_off);
- edge cases: the cases of EDGES_D1_V1.tsv whose targets column names the setting; for a variant, the cases whose variants column states it (its code, for example V-COV for .coverage);
- clock ruled / built: the register's columns clock_needed and clock_today;
- old names: the setting row's old-names column (the old record's names; never a source of a value);
- built 21 Jul: the name is in the name list of volat_l0b/20260721 (20260721_r5), parts/D1.manifest.tsv.

| name | register line | definition: card line | purpose: card lines | named in parts 2 and 3: card lines | edge cases (count) | clock ruled / built | fifths | old names | built 21 Jul |
|---|---|---|---|---|---|---|---|---|---|
| S01 | 595 | 39 | 9, 22, 29, 30 | - | E1 E2 E3 E5 E8 E9 E11 E18 E19 E22 E31 E33 E34 E38 E42 (15) | 5 s / 60 s | YES | EF.ef_ofi_1s | yes |
| S01.quotes_off | 596 | 39 | 9, 22, 29, 30 | 78, 113 | none (0) | 5 s / 60 s | YES | - | yes |
| S01.seen_at_e_off | 597 | 39 | 9, 22, 29, 30 | 78, 104, 117 | none (0) | 5 s / 60 s | YES | - | yes |
| S02 | 598 | 40 | 9, 22, 29, 30, 31 | - | E1 E4 E8 E9 E10 E12 E14 E15 E17 E18 E19 E31 E35 E37 E38 E44 E46 (17) | 5 s / 60 s | YES | EF.ef_ofi_5s | yes |
| S02.quotes_off | 599 | 40 | 9, 22, 29, 30, 31 | 78, 113 | none (0) | 5 s / 60 s | YES | - | yes |
| S02.seen_at_e_off | 600 | 40 | 9, 22, 29, 30, 31 | 78, 104, 117 | none (0) | 5 s / 60 s | YES | - | yes |
| S03 | 601 | 41 | 9, 22, 29, 30 | - | E1 E2 E4 E5 E6 E12 E15 E17 E20 E23 E24 E25 E26 E31 E32 E35 E36 E37 E42 E44 E45 E46 (22) | 30 s / 60 s | YES | EF.ef_ofi_30s | yes |
| S03.quotes_off | 602 | 41 | 9, 22, 29, 30 | 78, 113 | E4 E5 (2) | 30 s / 60 s | YES | - | yes |
| S03.seen_at_e_off | 603 | 41 | 9, 22, 29, 30 | 78, 104, 117 | E4 E5 (2) | 30 s / 60 s | YES | - | yes |
| S04 | 604 | 42 | 9, 22, 30 | - | E1 E4 E6 E7 E8 E13 E14 E15 E16 E20 E21 E26 E27 E28 E29 E30 E31 E33 E35 E38 E39 E40 E41 E43 E47 (25) | 60 s / 60 s | YES | EF.ef_ofi_60s | yes |
| S04.quotes_off | 605 | 42 | 9, 22, 30 | 78, 113 | E43 (1) | 60 s / 60 s | YES | - | yes |
| S04.seen_at_e_off | 606 | 42 | 9, 22, 30 | 78, 104, 117 | E4 (1) | 60 s / 60 s | YES | - | yes |
| S05 | 607 | 43 | 9, 22, 30, 31 | - | E1 E5 E13 E22 E31 E34 E47 (7) | 60 s / 60 s | YES | EF.ef_ofi_120s | yes |
| S05.quotes_off | 608 | 43 | 9, 22, 30, 31 | 78, 113 | E22 (1) | 60 s / 60 s | YES | - | yes |
| S05.seen_at_e_off | 609 | 43 | 9, 22, 30, 31 | 78, 104, 117 | none (0) | 60 s / 60 s | YES | - | yes |
| S06 | 610 | 44 | 9, 22 | - | E1 E2 E3 E5 E8 E9 E11 E18 E19 E22 E31 (11) | 5 s / 60 s | YES | EF.ef_ofi_gross_1s | yes |
| S06.quotes_off | 611 | 44 | 9, 22 | 78, 113 | none (0) | 5 s / 60 s | YES | - | yes |
| S06.seen_at_e_off | 612 | 44 | 9, 22 | 78, 104, 117 | none (0) | 5 s / 60 s | YES | - | yes |
| S07 | 613 | 45 | 9, 22 | - | E1 E4 E8 E10 E11 E14 E15 E17 E18 E26 E31 E44 (12) | 5 s / 60 s | YES | EF.ef_ofi_gross_5s | yes |
| S07.quotes_off | 614 | 45 | 9, 22 | 78, 113 | none (0) | 5 s / 60 s | YES | - | yes |
| S07.seen_at_e_off | 615 | 45 | 9, 22 | 78, 104, 117 | none (0) | 5 s / 60 s | YES | - | yes |
| S08 | 616 | 46 | 9, 22 | - | E1 E2 E3 E4 E6 E10 E12 E15 E17 E20 E23 E24 E25 E26 E31 E32 E35 E36 E42 E44 E45 E46 (22) | 30 s / 60 s | YES | EF.ef_ofi_gross_30s | yes |
| S08.quotes_off | 617 | 46 | 9, 22 | 78, 113 | none (0) | 30 s / 60 s | YES | - | yes |
| S08.seen_at_e_off | 618 | 46 | 9, 22 | 78, 104, 117 | E4 (1) | 30 s / 60 s | YES | - | yes |
| S09 | 619 | 47 | 9, 22 | - | E1 E6 E7 E8 E12 E13 E14 E15 E16 E21 E26 E27 E28 E29 E30 E31 E33 E38 E39 E40 E41 E42 E43 (23) | 60 s / 60 s | YES | EF.ef_ofi_gross_60s | yes |
| S09.quotes_off | 620 | 47 | 9, 22 | 78, 113 | E43 (1) | 60 s / 60 s | YES | - | yes |
| S09.seen_at_e_off | 621 | 47 | 9, 22 | 78, 104, 117 | none (0) | 60 s / 60 s | YES | - | yes |
| S10 | 622 | 48 | 9, 22 | - | E1 E5 E13 E22 E31 E34 E47 (7) | 60 s / 60 s | YES | EF.ef_ofi_gross_120s | yes |
| S10.quotes_off | 623 | 48 | 9, 22 | 78, 113 | E5 (1) | 60 s / 60 s | YES | - | yes |
| S10.seen_at_e_off | 624 | 48 | 9, 22 | 78, 104, 117 | none (0) | 60 s / 60 s | YES | - | yes |

Notes, each with its source:
- 30 of the 30 register names are built on 21 Jul.
- 18 names are ruled to 5, 15 or 30 s but built at 60 s today: S01, S01.quotes_off, S01.seen_at_e_off, S02, S02.quotes_off, S02.seen_at_e_off, S03, S03.quotes_off, S03.seen_at_e_off, S06, S06.quotes_off, S06.seen_at_e_off and 6 more (the table). They move to their own step after 20 Jul is complete (OWNER_RULINGS_20261005_RULED_V1.md 8efd890e7bcba100, ruling 3 B).
- Ruling 5 (DEFINITIONS_OWED_20261005.md bf5c67a0c8af4b52, ruled: keep 23, drop 48, as each row marks): no row of that file is this producer's.

## 3. Inputs (card part 2, lines 52 to 84)

- Part 2's headings: **Inputs** line 54; **Outputs** line 65.
- Producers it needs in a day build (V23 column needs, read from their built parts): -.
- Producer code its edition names (grep of code/prod_D1_v1.py): prod_stamper_v2.
- Its driver work_DB2/drivers_v1/drive_l0b_D1_day.py (sha16 on disk aad29903e1efb6a5) names: prod_D1_v1 (the edition in force).
- Code of code/ it imports: paths_v1.py e76599a8904cc60c, prod_reader_book_ticker_v2.py 188dc357dba91bd1, prod_reader_quotes_v2.py ffaced29df3c7b2c, prod_stamper_v2.py 3dbca3dc161f813a.
- Settings files its code names: SETTINGS_D1_V1.tsv.
- The inputs of the 21 Jul final (volat_l0b/20260721 = 20260721_r5, parts/D1.inputs.tsv):

| kind | name | sha16 |
|---|---|---|
| job | 6108 | - |
| driver | drive_l0b_D1_day.py | aad29903e1efb6a5 |
| driver | day_build_v1.py | 9b5d541bf4ee0dbc |
| edition | prod_D1_v1.py | abd31664c1bc520c |
| settings | SETTINGS_D1_V1.tsv | f1cea831483bd10c |
| marker | book_ticker_v2_20260720 | a528b4c18de6212e |
| marker | book_ticker_v2_20260721 | 09b2a6c4ca82d979 |
| marker | quotes_v2_20260720 | 47c15cbddcedc911 |
| marker | quotes_v2_20260721 | 81d7b59c8c5944d3 |
| links | packs_D1_20260721 | - |
| writer | l0b_write_v2.py | 42623d6e674bd988 |

## 4. Outputs (card part 2, lines 52 to 84)

- Part 2's output lines: **Outputs** line 65.
- Files of a built day, in volat_l0b/<D> (the form: registers/UI_DATA_INTERFACE_V2.md d11555ed2dc665d1, section 2): D1.tsv.gz (header 'name coin as_of_us value known_at_us stale empty_reason flags'); parts/D1.manifest.tsv (edition, rows, names, coins, file sha16, t5_hash, verdict, the name list); parts/D1.inputs.tsv; by_coin/<COIN>.tsv.gz; MANIFEST_<D>.tsv and SEAL_<D>.tsv.
- Size, from parts/D1.manifest.tsv of each day folder: 2,160,000 rows, 30 names, 50 coins on 20260706, 20260707, 20260708, 20260709, 20260710, 20260711, 20260712, 20260713, 20260714, 20260715, 20260716, 20260717, 20260718, 20260719, 20260720, 20260721; 2,073,600 rows, 30 names, 48 coins on 20260917.
- registers/UI_DATA_INTERFACE_V2.md lines naming D1: 162, 201, 210, 249, 556.

## 5. How it is computed (card part 3, lines 85 to 123)

- Part 3's headings: **Source.** line 87; **Processing.** line 95; **OPEN choices** line 115.
- In the code: 36 lines marked '# M:' (36 different names) in code/prod_D1_v1.py (grep).
- Lines of the card holding the word OPEN: 78, 115.

## 6. Edge cases (card part 4, lines 124 to 184; registers/EDGES_D1_V1.tsv e8993b4a66dc27b3)

- 47 cases in EDGES_D1_V1.tsv: 0 shared input cases (N ids) and 47 own cases (E ids).
- Part 4's headings: **The stream cases (D1 reads book_ticker itself; each mirrors the A1 stream case n** line 128; **D1's own cases (every boundary of part 3):** line 165.
- Per name: section 2, column edge cases.
- The check: code/edges_check_v14.py e19171305bb52189 with --card (case ids E<n> or N<n>).

## 7. Tests (card part 5, lines 185 to 195)

The test rows of part 5 (the first cell, its line, and the card's words, quoted, cut at 200 characters):

| test | card line | the card says |
|---|---|---|
| T1 Edge cases | 189 | "each case planted as files (plant_Q4_v1.py), run through the producer (prove_D1_v1.py): a case at m through day(), a case at a fire through at() / every setting the case is about gives its exact answe" |
| T2 Two readings | 190 | "each case through the independent reading (oracle_D1_v1.py), before building: edges_check_v14.py --card / it equals the hand answer (EDGES D1 PASS, SELFTEST ALL EXPECTATIONS HOLD)" |
| T3 Real days | 191 | "17 Sep (then 28 Jul and 19 Aug): every setting and both variants, at every minute end, for 3 coins (BTC, PEPE and a thin coin) / every value, reason and flag equals the independent reading on the day'" |
| T4 Stamps and empties | 192 | "every value of a day() run / the 8 stamps filled through the stamper; empty never 0; known_at never after as_of; the stamper refuses a value beside a reason and a known_at after as_of" |
| T5 Same bytes | 193 | "day() run twice on 17 Sep / the same hash" |
| T6 Levels | 194 | "from T3 / the per-coin scale written into part 1 (not run in this edition)" |

Files part 5 names, with their sha16 on disk today:

| file | sha16 | card lines |
|---|---|---|
| code/edges_check_v14.py | e19171305bb52189 | 190 |
| code/oracle_D1_v1.py | 94c149a4ca15d053 | 190 |
| code/plant_Q4_v1.py | c29a98908cf5a9d4 | 189 |
| code/prove_D1_v1.py | 0c3efa1f6e6be767 | 189 |

No runner job is named in part 5: the receipt of each result is the card's own part 5 (written by the lane that ran the tests).

## 8. Interfaces: who reads D1, and how

| reader | what it reads | how | source |
|---|---|---|---|
| FIFTHS (prod_FIFTHS_v6.py) | D1's built part | handed in by the day build | V23 row FIFTHS, column needs: D1 |
| HEALTH (prod_HEALTH_v5.py) | D1's built part | handed in by the day build | V23 row HEALTH, column needs: D1 |
| the UI | every name, per coin | u2_read.py 9e36daa49433e596 reads volat_l0b/<D> (by_coin/) | L0B_READERS_AUDIT_V1.md a2c7aea1c2de2448 line 32; UI_EVERY_METRIC_V1.md 10d26a8e60f7f1b8 (20 and 21 Jul: 44,245 of 44,245 producer and name pairs found) |

- registers/L0B_READERS_AUDIT_V1.md a2c7aea1c2de2448 lines naming D1: -.
- An import row says which edition's code the reader loads; ARCH_A1_V1.md and registers/A1_EDITION_USE_V1.md 8cb0638a01931ed5 show what such a row can mean for the values (A1).
- The card's own readers: part 1, "Who reads it today" (section 1).
- The engine: no file ARC read records the engine reading D1's built files (as ARCH_A1_V1.md section 8).

## 9. Build and days

- Every build and rebuild goes through code/day_build_v32.py f531637918e240c6 on the editions register (registers/DAY_BUILD_HOWTO_V4.md 7548cdd613ea1a71). D1's driver: work_DB2/drivers_v1/drive_l0b_D1_day.py aad29903e1efb6a5, arguments '{D}', packs style driver_dir, MEM 14,900 MB (V23 row D1).
- The editions of D1 in code/:

| file | sha16 | written UTC | status |
|---|---|---|---|
| code/prod_D1_v1.py | abd31664c1bc520c | 2026-10-04T23:56:08Z | in force (V23) |

- The days, from each day folder's parts/D1.manifest.tsv (read 2026-10-06T10:35:55Z; a final is the folder volat_l0b/<D> points to):

| day | folder | edition | rows | coins | D1.tsv.gz sha16 | t5_hash | verdict | written UTC | sealed |
|---|---|---|---|---|---|---|---|---|---|
| 20260706 | 20260706_r3 | prod_D1_v1.py | 2,160,000 | 50 | 077be94d516528f3 | 670d486a2e347da6 | NO_T5 | 2026-10-05T15:40:42Z | yes |
| 20260707 | 20260707_r3 | prod_D1_v1.py | 2,160,000 | 50 | f88b35f9fc3573c0 | a5905bd210cf5815 | NO_T5 | 2026-10-05T15:58:39Z | yes |
| 20260708 | 20260708_r3 | prod_D1_v1.py | 2,160,000 | 50 | 9bbaa544191dcb6f | fd537d571eaec675 | NO_T5 | 2026-10-05T16:18:43Z | yes |
| 20260709 | 20260709_r3 | prod_D1_v1.py | 2,160,000 | 50 | f52ac58d7d4fe6e0 | 22502b4372b92836 | NO_T5 | 2026-10-05T16:44:41Z | yes |
| 20260710 | 20260710_r3 | prod_D1_v1.py | 2,160,000 | 50 | fd35e3b021f37288 | fff7713e89569aec | NO_T5 | 2026-10-05T16:57:40Z | yes |
| 20260711 | 20260711_r3 | prod_D1_v1.py | 2,160,000 | 50 | 5e0270517fd011e5 | 48ad9f152ff410ae | NO_T5 | 2026-10-05T16:41:10Z | yes |
| 20260712 | 20260712_r3 | prod_D1_v1.py | 2,160,000 | 50 | 1c25f95841f9cfc1 | 0a8f41348be24d02 | NO_T5 | 2026-10-05T16:16:56Z | yes |
| 20260713 | 20260713_r3 | prod_D1_v1.py | 2,160,000 | 50 | c22e3ba9a809ced0 | 2884ae04f0ab3f5b | NO_T5 | 2026-10-05T15:52:43Z | yes |
| 20260714 | 20260714_r3 | prod_D1_v1.py | 2,160,000 | 50 | d22040a80eef9b42 | 94d5139ecd04d3f9 | NO_T5 | 2026-10-05T15:27:35Z | yes |
| 20260715 | 20260715_r3 | prod_D1_v1.py | 2,160,000 | 50 | 5abb2c10b97c423f | 7716d89fa647ad33 | NO_T5 | 2026-10-05T15:15:55Z | yes |
| 20260716 | 20260716_r3 | prod_D1_v1.py | 2,160,000 | 50 | ccd4e02dfe2241ca | ce838496812dc449 | NO_T5 | 2026-10-05T15:01:01Z | yes |
| 20260717 | 20260717_r3 | prod_D1_v1.py | 2,160,000 | 50 | 9534ba164fc8e9dd | 7b7ba33fdf679254 | NO_T5 | 2026-10-05T14:26:46Z | yes |
| 20260718 | 20260718_r3 | prod_D1_v1.py | 2,160,000 | 50 | c682195dbe67c6a7 | d7d232c261605597 | NO_T5 | 2026-10-05T13:57:31Z | yes |
| 20260719 | 20260719_r3 | prod_D1_v1.py | 2,160,000 | 50 | 440ff475f213f30b | f620a8ab20e9ff6a | NO_T5 | 2026-10-05T13:58:56Z | yes |
| 20260720 | 20260720_r3 | prod_D1_v1.py | 2,160,000 | 50 | 66357a494cf8b8fc | d2144361bda60b09 | NO_T5 | 2026-10-05T07:12:53Z | yes |
| 20260721 | 20260721_r5 | prod_D1_v1.py | 2,160,000 | 50 | aa44274b7278d298 | d390e32c7b780c0b | NO_T5 | 2026-10-05T10:26:59Z | yes |
| 20260722 | 20260722 | not built | - | - | - | - | - | - | no |
| 20260917 | 20260917 | prod_D1_v1.py | 2,073,600 | 48 | e33ad4b059f0b135 | 227ea253de0234ea | EQUAL | 2026-10-05T06:20:55Z | no (no SEAL file) |

- NO_T5: no test hash is recorded for that day; EQUAL: the day's hash equals the recorded T5 (UI_DATA_INTERFACE_V2 line 106).

## 10. D1's baseline rows (what the push check will read)

The rows D1 gets in the s2 table of the unit testbed/value_audit/ARCHITECTURE.md (ARCH_A1_V1.md section 12, form A, ruled). Sealed UTC = the file's modification time (stat, UTC). The first row is this file; its sha16 is written in the unit table, as a file cannot hold its own hash.

| piece | path (from this folder) | sha16 | sealed UTC | test that proves it | receipt | does | use when | reads | writes | calls |
|---|---|---|---|---|---|---|---|---|---|---|
| D1 architecture V1 | registers/ARCH_D1_V1.md | (in the unit table) | (when written) | the owner's ruling of the form (ARCH_A1_V1.md section 13, ruled 6 Oct 10:1xZ) | hb/ARC.txt, ARC PACKAGE DONE | D1's architecture: every name to its card lines; inputs, outputs, edge cases, tests, readers, days | before reading or changing D1 | the registers it names | - | - |
| D1 card V1 | registers/CARD_D1_V1.md | e68f9d276717eb2a | 2026-10-04T23:35:27Z | T2 (edges_check_v14 --card) | card part 5 | D1's definition, five parts | before reading or changing D1 | - | - | - |
| D1 settings V1 | registers/SETTINGS_D1_V1.tsv | f1cea831483bd10c | 2026-10-04T23:39:08Z | T1, T2 | card part 5 | the settings as data | read by code/prod_D1_v1.py | - | - | - |
| D1 edges V1 | registers/EDGES_D1_V1.tsv | e8993b4a66dc27b3 | 2026-10-04T23:38:31Z | T2 | card part 5 | the 47 edge cases as data | T1 and T2 | - | - | - |
| D1 oracle_D1_v1.py | code/oracle_D1_v1.py | 94c149a4ca15d053 | 2026-10-04T23:42:12Z | named in card part 5 | card part 5, lines 190 | oracle_D1_v1.py (the JUDGE lane, Q4 agent, 5 Oct 2026). PAPER F258. STEP 3 (test), T2: THE INDEPENDENT READING OF D1 ofi | the tests of card part 5 | - | - | - |
| D1 oracle_D1_v2.py | code/oracle_D1_v2.py | 109656be6e0c4536 | 2026-10-05T00:17:41Z | - | - | oracle_D1_v2.py (the JUDGE lane, Q4 agent, 5 Oct 2026). PAPER F258. STEP 3 (test), T3. Edition 2 = edition 1 (oracle_D1_ | not named by the card in force or V23 | - | - | - |
| D1 prod_D1_v1.py | code/prod_D1_v1.py | abd31664c1bc520c | 2026-10-04T23:56:08Z | T1 to T5 (card part 5) | card part 5, lines 185 on | prod_D1_v1.py (the JUDGE lane, Q4 agent, 5 Oct 2026). PAPER F258. STEP 2 (build): THE PRODUCER OF D1 ofi_top, written fr | the edition in force (L0B_EDITIONS_V23) | - | - | paths_v1, prod_reader_book_ticker_v2, prod_reader_quotes_v2, prod_stamper_v2 |
| D1 prove_D1_v1.py | code/prove_D1_v1.py | 0c3efa1f6e6be767 | 2026-10-04T23:56:08Z | named in card part 5 | card part 5, lines 189 | prove_D1_v1.py (the JUDGE lane, Q4 agent, 5 Oct 2026). PAPER F258. A copy of prove_A1_v2.py (bdf8 layout: every case pla | the tests of card part 5 | - | - | - |
| D1 prove_D1_v2.py | code/prove_D1_v2.py | 7efb8e6b7a3abaf7 | 2026-10-05T00:17:41Z | - | - | prove_D1_v2.py (the JUDGE lane, Q4 agent, 5 Oct 2026). PAPER F258. STEP 3 (test) of D1 on a real day: T3, T4, T5 and the | not named by the card in force or V23 | - | - | - |

Not rows (outside the repo, on the WDBLACK drive; ARCH_A1_V1.md open choice 3 A): the driver work_DB2/drivers_v1/drive_l0b_D1_day.py aad29903e1efb6a5.
The shared pieces it runs on get their rows in the unit's SHARED table: code/paths_v1.py, code/prod_reader_book_ticker_v2.py, code/prod_reader_quotes_v2.py, code/prod_stamper_v2.py; the checker code/edges_check_v14.py and the builder code/day_build_v32.py.

## 11. Every edition of D1 (the baseline of 7 Oct 2026)

Generated 2026-10-07T19:17Z by work_JUDGE/docs/arch_baseline_v3.py 28c116384d02e97a from registers/PRODUCER_EDITIONS.tsv b8cfa057f77ef30c (its 179 rows) and code/. The same rows are in REGISTER.tsv (editions.*).

**In force:** row 105 (2026-10-07T13:09:33Z, INSTALL): prod_D1_v4.py e872b4bf0ad5d0d0; driver ${DATA_DRIVE}/judge_scratch/work_CLK/drivers/drive_l0b_D1_v4_day.py fb2c734aada3fc22; card CARD_D1_V3.md 4a05b7fcd813aa6a; status IN.

### 11a. Every installed row of D1, oldest first

| row | installed (UTC) | kind | edition | sha16 | driver | driver sha16 | card | status | the installer's pass record | the newest part of the row's note |
|---|---|---|---|---|---|---|---|---|---|---|
| 23 | 2026-10-07T00:39:53Z | SEED | prod_D1_v2.py | 646ce6173c7d3a78 | drive_l0b_D1_v2_day.py | 935beafcf21ffc0d | CARD_D1_V2.md | IN | SEED L0B_EDITIONS_E1_DRAFT_V8.tsv 176debbdb7a95b5a READY (E1R: Wed Oct 7 00:31:39 UTC 2026 E) | - |
| 105 | 2026-10-07T13:09:33Z | INSTALL | prod_D1_v4.py | e872b4bf0ad5d0d0 | drive_l0b_D1_v4_day.py | fb2c734aada3fc22 | CARD_D1_V3.md | IN | INSTALL PASS D1 prod_D1_v4.py e872b4bf0ad5d0d0 jobs 8926,8991,8992,9015; card CARD_D1_V3.md 4a05b7fcd813aa6a | SPEED edition (CLK, 7 Oct 2026): prod_D1_v4 = v2 with the same values from less memory and CPU (CARD_D1_V3); T5 job 8992: 19 Jul 7bd3ef58c3486a1a and 20 Jul 907726d47457615f, the finals byte for byte; cpu 53.1 / 73.7 s; the edition before: - |

### 11b. Every code file of its edition family in code/ (installed or not)

| file | sha16 | installed in rows | the file's own first line |
|---|---|---|---|
| prod_D1_v1.py | abd31664c1bc520c | never | prod_D1_v1.py (the JUDGE lane, Q4 agent, 5 Oct 2026). PAPER F258. STEP 2 (build): THE PRODUCER OF D1 ofi_top, written from its card |
| prod_D1_v2.py | 646ce6173c7d3a78 | 23 | prod_D1_v2.py (CLK for the JUDGE, 6 Oct 2026, board p4). PAPER F258. EDITION 2 = edition 1 (prod_D1_v1.py abd31664c1bc520c) + RULE 16 of |
| prod_D1_v4.py | e872b4bf0ad5d0d0 | 105 | prod_D1_v4.py (CLK for the JUDGE, 7 Oct 2026 13:1xZ, DRAFT; FOR CLK 12:31:06Z SPEED: cpu 160 s -> at most 100 s, the output byte-identical). |
| prod_D1_v5.py | 60ed658c71d8436c | never | prod_D1_v5.py (CLK for the JUDGE, 7 Oct 2026 13:2xZ, DRAFT; FOR CLK 12:31:06Z SPEED: a peak of 6 GB at most, the output byte-identical). |

A new edition of D1 adds its row to PRODUCER_EDITIONS (the installer) and a new edition of this document whose section 0 names its sha16 (arch_check) and whose section 11 adds the row.
