# D4 mlofi: the architecture document (edition 4)

CLK for the JUDGE, 6 Oct 2026 22:3xZ, PAPER F258 (FOR ALL 21:41:50Z: an edition change carries ARCH_<P>_V<n+1>.md naming its sha16 in section 0). = registers/ARCH_D4_V1.md (ARC) with section 0 for the edition now in force and one line on the clock; sections 1 to 10 are V1's text as written (their card line numbers are CARD_D4_V3.md's, kept unchanged in CARD_D4_V4.md parts 1 to 4 but for rule 17).

**Edition 4 of this document (CLK for the JUDGE, 7 Oct 2026 15:2xZ; FOR CLK 15:12:08Z, URGENT, a GO blocker: D4 back to row 26).** D4 edition 3 (code/prod_D4_v3.py ff9defe40f81420c, row 138, registers/ARCH_D4_V3.md f5b60ffe16a39d85) gives the day build the same values but breaks the LEVELS fill (fill_LV5_v10.py at_many_D4 -> prod_D4_v3.py _assemble: IndexError, LYD refill 9176): it is withdrawn. Edition 2 is in force again, exactly as row 26 (code/prod_D4_v2.py cb02c075075b7490, driver work_CLK/drivers/drive_l0b_D4_v2w4_day.py 7cd8f93edd655725, card registers/CARD_D4_V4.md aa7c3bd962b47565; its fill key's fills exist). Section 0 below is edition 2's, as registers/ARCH_D4_V2.md 90124292215c413b gives it; every other section is edition 2's unchanged. Edition 3, with the fill path fixed and a fill test (one window day through at_many_D4, FOR ALL 15:12:08Z), returns for 21 Jul's run.

## 0. In force (D4 edition 2: the clock; installed by code/day_build_v36.py --install into registers/PRODUCER_EDITIONS.tsv)

| piece | file | sha16 |
|---|---|---|
| card (edition 4) | registers/CARD_D4_V4.md | aa7c3bd962b47565 |
| settings (step_s added) | registers/SETTINGS_D4_V2.tsv | 07ce227809480339 |
| edge cases (61) | registers/EDGES_D4_V3.tsv | 6e8f790e6df4660f |
| producer | code/prod_D4_v2.py | cb02c075075b7490 |
| edition before (its minute-end rows unchanged) | code/prod_D4_v1.py | 9fb5a524582673ee |
| day driver | work_CLK/drivers/drive_l0b_D4_v2_day.py | 5d1d752e14b73b3f |
| the pass (THE CLOCK FAST PATH) | jobs 8589 (20 Jul), 8590 (21 Jul); work_CLK/fastpath/clock_recompute_v1.py | 9027abe2f0d4fbd2 |

THE CLOCK (card edition 4, rule 17): S01, S02, S06, S07, S11 and their .seen_at_e_off every 5 s (17,280 steps a coin a day), S03, S08 and theirs and the market S12 with its coverage every 30 s (2,880), every other name at the 1,440 minute ends; every as_of on the one 5 s grid from 00:00:00 UTC; a step's value is the setting's value with its window(s) ending there; at() unchanged. 20 Jul on root_phase1: 7,251,840 rows (edition 3: 1,175,040).

Edition history: card lines 3 to 9 (editions 4, 3, 2).

ARCH_D4_V1.md's section 0, as it was:
> ## 0. In force (registers/L0B_EDITIONS_V23.tsv 1ebab7f340067d30, row D4)
>
> | piece | file | sha16 |
> |---|---|---|
> | card (edition 3, 199 lines) | registers/CARD_D4_V3.md | 8262a0c54b96822c |
> | settings | registers/SETTINGS_D4_V1.tsv | 91e257411700c505 |
> | edge cases (52) | registers/EDGES_D4_V2.tsv | 3c5dc3e52d993704 |
> | producer | code/prod_D4_v1.py | 9fb5a524582673ee |
> | the list of its names (24) | registers/METRIC_CLOCK_FIFTHS_V2.tsv, lines 660 to 683 | f0d591017d6df718 |
> | day driver | work_DB2/drivers_v1/drive_l0b_D4_day.py | 8bc56fee2518be46 |
>
> Kind basic, needs -, status IN, MEM 15,100 MB, 12.2 s on 20 Jul (V23 row D4: kind, needs, status, mem_mb, seconds_20jul).
>
> The card: CARD_D4_V3.md is the newest card of this code edition; - (-) defined it. Both name prod_D4_v1.py (the JUDGE, FOR ARC 08:31:16Z: each document points to the newest card of its code edition).
>
> Edition history: card lines 3, 5.

## 1. What it is (card part 1, lines 9 to 60)

| question | card lines |
|---|---|
| What it is | 11 to 12 |
| What it is used for | 13 to 14 |
| How to read it | 15 to 21 |
| Who reads it today, and by what rule | 22 to 31 |
| The five decisions | 32 to 41 |
| The settings | 42 to 58 |
| The scale and the limits | 59 to 60 |

## 2. The metrics: 24 names in the register, each pointed to its card lines

Every name follows the card's processing rules (part 3, lines 91 to 122). Columns, each from its file:
- register line: its row in registers/METRIC_CLOCK_FIFTHS_V2.tsv f0d591017d6df718 (kind, unit, scope, clock, fifths, purpose, sources);
- definition: the line of its setting in the card's settings table;
- purpose: the card's "What it is used for" line, then the other part 1 lines that name the setting ("S01 to S06" names each of them);
- named in parts 2 and 3: the lines that name the setting, and for a variant the lines that name its word (for example strict_off);
- edge cases: the cases of EDGES_D4_V2.tsv whose targets column names the setting; for a variant, the cases whose variants column states it (its code, for example V-COV for .coverage);
- clock ruled / built: the register's columns clock_needed and clock_today;
- old names: the setting row's old-names column (the old record's names; never a source of a value);
- built 21 Jul: the name is in the name list of volat_l0b/20260721 (20260721_r5), parts/D4.manifest.tsv.

| name | register line | definition: card line | purpose: card lines | named in parts 2 and 3: card lines | edge cases (count) | clock ruled / built | fifths | old names | built 21 Jul |
|---|---|---|---|---|---|---|---|---|---|
| S01 | 660 | 46 | 13, 30, 37 | 73, 103 | E1 E2 E3 E5 E8 E9 E15 E16 E16a E18 E22 E24 E25 (13) | 5 s / 60 s | YES | EF.ef_mlofi_1s | yes |
| S01.seen_at_e_off | 661 | 46 | 13, 30, 37 | 73, 86, 103, 104 | none (0) | 5 s / 60 s | YES | - | yes |
| S02 | 662 | 47 | 13, 30, 37 | 73, 103 | E1 E4 E8 E9 E10 E14 E15 E16 E16a E22 (10) | 5 s / 60 s | YES | EF.ef_mlofi_5s | yes |
| S02.seen_at_e_off | 663 | 47 | 13, 30, 37 | 73, 86, 103, 104 | none (0) | 5 s / 60 s | YES | - | yes |
| S03 | 664 | 48 | 13, 30, 37 | 73, 103 | E1 E2 E4 E5 E6 E11 E14 E19 E20 E21 E22 E23 E26 E26a E27 E28 E33 (17) | 30 s / 60 s | YES | EF.ef_mlofi_30s | yes |
| S03.seen_at_e_off | 665 | 48 | 13, 30, 37 | 73, 86, 103, 104 | E4 E5 (2) | 30 s / 60 s | YES | - | yes |
| S04 | 666 | 49 | 13, 30, 37 | 73, 103 | E1 E6 E7 E12 E13 E17 E22 E24 E26 E29 E30 E31 E32 E34 E35 E36 E37 E38 E39 (19) | 60 s / 60 s | YES | EF.ef_mlofi_60s | yes |
| S04.seen_at_e_off | 667 | 49 | 13, 30, 37 | 73, 86, 103, 104 | none (0) | 60 s / 60 s | YES | - | yes |
| S05 | 668 | 50 | 13, 30, 37 | 73, 103 | E1 E5 E12 E18 E22 E25 (6) | 60 s / 60 s | YES | EF.ef_mlofi_120s | yes |
| S05.seen_at_e_off | 669 | 50 | 13, 30, 37 | 73, 86, 103, 104 | none (0) | 60 s / 60 s | YES | - | yes |
| S06 | 670 | 51 | 13, 30 | 73, 102 | E1 E2 E3 E5 E8 E9 E15 E22 (8) | 5 s / 60 s | YES | EF.ef_mlofi_gross_1s | yes |
| S06.seen_at_e_off | 671 | 51 | 13, 30 | 73, 86, 102, 104 | none (0) | 5 s / 60 s | YES | - | yes |
| S07 | 672 | 52 | 13, 30 | 73, 102 | E1 E8 E10 E15 E22 E44 (6) | 5 s / 60 s | YES | EF.ef_mlofi_gross_5s | yes |
| S07.seen_at_e_off | 673 | 52 | 13, 30 | 73, 86, 102, 104 | none (0) | 5 s / 60 s | YES | - | yes |
| S08 | 674 | 53 | 13, 30 | 73, 102 | E1 E4 E6 E10 E11 E14 E22 E26 E33 (9) | 30 s / 60 s | YES | EF.ef_mlofi_gross_30s | yes |
| S08.seen_at_e_off | 675 | 53 | 13, 30 | 73, 86, 102, 104 | none (0) | 30 s / 60 s | YES | - | yes |
| S09 | 676 | 54 | 13, 30 | 73, 102 | E1 E6 E7 E11 E12 E13 E17 E22 E24 E29 E30 E32 E33 E34 E35 E36 E37 E38 E39 (19) | 60 s / 60 s | YES | EF.ef_mlofi_gross_60s | yes |
| S09.seen_at_e_off | 677 | 54 | 13, 30 | 73, 86, 102, 104 | none (0) | 60 s / 60 s | YES | - | yes |
| S10 | 678 | 55 | 13, 30 | 73, 102 | E1 E5 E12 E22 (4) | 60 s / 60 s | YES | EF.ef_mlofi_gross_120s | yes |
| S10.seen_at_e_off | 679 | 55 | 13, 30 | 73, 86, 102, 104 | none (0) | 60 s / 60 s | YES | - | yes |
| S11 | 680 | 56 | 13, 30 | 73, 80, 87, 108, 110, 111 | E1 E5 E18 E22 E40 E41 E42 E43 E44 (9) | 5 s / 60 s | YES | EF.ef_flow_accel | yes |
| S11.seen_at_e_off | 681 | 56 | 13, 30 | 73, 80, 86, 87, 104, 108, 110, 111 | none (0) | 5 s / 60 s | YES | - | yes |
| S12 | 682 | 57 | 13, 26, 27, 28, 29, 36, 37, 38 | 73, 80, 86, 89, 109, 110 | E1 E22 E23 E31 E45 E46 E47 E48 E49 E50 (10) | 30 s / 60 s | YES | book_imbalance | yes |
| S12.coverage | 683 | 57 | 13, 26, 27, 28, 29, 36, 37, 38 | 73, 80, 86, 89, 109, 110 | E45 E46 E47 E48 (4) | 30 s / 60 s | NO | - | yes |

Notes, each with its source:
- 24 of the 24 register names are built on 21 Jul.
- 16 names are ruled to 5, 15 or 30 s but built at 60 s today: S01, S01.seen_at_e_off, S02, S02.seen_at_e_off, S03, S03.seen_at_e_off, S06, S06.seen_at_e_off, S07, S07.seen_at_e_off, S08, S08.seen_at_e_off and 4 more (the table). They move to their own step after 20 Jul is complete (OWNER_RULINGS_20261005_RULED_V1.md 8efd890e7bcba100, ruling 3 B).
- Fifths NO (register column fifths): 1 names: S12.coverage.
- Ruling 5 (DEFINITIONS_OWED_20261005.md bf5c67a0c8af4b52, ruled: keep 23, drop 48, as each row marks): no row of that file is this producer's.

## 3. Inputs (card part 2, lines 61 to 90)

- Part 2's headings: **Inputs** line 63; **Outputs** line 73.
- Producers it needs in a day build (V23 column needs, read from their built parts): -.
- Producer code its edition names (grep of code/prod_D4_v1.py): prod_stamper_v2.
- Its driver work_DB2/drivers_v1/drive_l0b_D4_day.py (sha16 on disk 8bc56fee2518be46) names: prod_D4_v1 (the edition in force).
- Code of code/ it imports: paths_v1.py e76599a8904cc60c, prod_reader_book_snapshot_25_v1.py dc08ebf5b8795e5b, prod_stamper_v2.py 3dbca3dc161f813a.
- Settings files its code names: SETTINGS_D4_V1.tsv.
- The inputs of the 21 Jul final (volat_l0b/20260721 = 20260721_r5, parts/D4.inputs.tsv):

| kind | name | sha16 |
|---|---|---|
| job | 6120 | - |
| driver | drive_l0b_D4_day.py | 8bc56fee2518be46 |
| driver | day_build_v1.py | 9b5d541bf4ee0dbc |
| edition | prod_D4_v1.py | 9fb5a524582673ee |
| settings | SETTINGS_D4_V1.tsv | 91e257411700c505 |
| marker | book_snapshot_25_v1_20260720 | 337c2923dd206c13 |
| marker | book_snapshot_25_v1_20260721 | a58bf2fcdab227f4 |
| links | packs_D4_20260721 | - |
| writer | l0b_write_v2.py | 42623d6e674bd988 |

## 4. Outputs (card part 2, lines 61 to 90)

- Part 2's output lines: **Outputs** line 73.
- Files of a built day, in volat_l0b/<D> (the form: registers/UI_DATA_INTERFACE_V2.md d11555ed2dc665d1, section 2): D4.tsv.gz (header 'name coin as_of_us value known_at_us stale empty_reason flags'); parts/D4.manifest.tsv (edition, rows, names, coins, file sha16, t5_hash, verdict, the name list); parts/D4.inputs.tsv; by_coin/<COIN>.tsv.gz; MANIFEST_<D>.tsv and SEAL_<D>.tsv.
- Size, from parts/D4.manifest.tsv of each day folder: 1,586,880 rows, 24 names, 51 coins on 20260706, 20260707, 20260708, 20260709, 20260710, 20260711, 20260712, 20260713, 20260714, 20260715, 20260716, 20260717, 20260718, 20260719, 20260720, 20260721; 1,523,520 rows, 24 names, 49 coins on 20260917.
- registers/UI_DATA_INTERFACE_V2.md lines naming D4: 165, 201, 210, 252, 561, 562.

## 5. How it is computed (card part 3, lines 91 to 122)

- Part 3's headings: **Source.** line 93; **Processing.** line 95; **OPEN choices** line 116.
- In the code: 44 lines marked '# M:' (44 different names) in code/prod_D4_v1.py (grep).
- Lines of the card holding the word OPEN: 7, 82, 96, 104, 116.

## 6. Edge cases (card part 4, lines 123 to 188; registers/EDGES_D4_V2.tsv 3c5dc3e52d993704)

- 52 cases in EDGES_D4_V2.tsv: 0 shared input cases (N ids) and 52 own cases (E ids).
- Part 4's headings: **D4's own cases (every boundary of part 3):** line 167.
- Per name: section 2, column edge cases.
- The check: code/edges_check_v14.py e19171305bb52189 with --card (case ids E<n> or N<n>).

## 7. Tests (card part 5, lines 189 to 199)

The test rows of part 5 (the first cell, its line, and the card's words, quoted, cut at 200 characters):

| test | card line | the card says |
|---|---|---|
| T1 Edge cases | 193 | "each case planted as files (plant_Q4_v3.py), run through the producer (prove_D4_v1.py): a case at m through day(), a case at a fire through at() / every setting the case is about gives its exact answe" |
| T2 Two readings | 194 | "each case through the independent reading (oracle_D4_v1.py): edges_check_v14.py --card / it equals the hand answer (EDGES D4 PASS, SELFTEST ALL EXPECTATIONS HOLD)" |
| T3 Real days | 195 | "17 Sep (then 28 Jul and 19 Aug): every setting and variant, at every minute end, for 3 coins and the market / every value, reason and flag equals the independent reading on the day's raw rows (oracle_" |
| T4 Stamps and empties | 196 | "every value of a day() run / the 8 stamps filled; empty never 0; known_at never after as_of; the stamper refuses a value beside a reason and a known_at after as_of" |
| T5 Same bytes | 197 | "day() run twice on 17 Sep / the same hash" |
| T6 Levels | 198 | "from T3 / the per-coin and market scale written into part 1 (not run in this edition)" |

Files part 5 names, with their sha16 on disk today:

| file | sha16 | card lines |
|---|---|---|
| code/edges_check_v14.py | e19171305bb52189 | 194 |
| code/oracle_D4_v1.py | 43029054ea9473d5 | 194 |
| code/plant_Q4_v3.py | 366b3e142be89049 | 193 |
| code/prove_D4_v1.py | 4c73ad842dae6010 | 193 |

No runner job is named in part 5: the receipt of each result is the card's own part 5 (written by the lane that ran the tests).

## 8. Interfaces: who reads D4, and how

| reader | what it reads | how | source |
|---|---|---|---|
| PREP_LVF_A2 (fill_LV5_v1.py) | the code of prod_D4_v1 (an import) | fill_LV5_v1.py imports prod_D4_v1: the edition in force |  grep of fill_LV5_v1.py |
| PREP_LVF_A4 (fill_LV5_v1.py) | the code of prod_D4_v1 (an import) | fill_LV5_v1.py imports prod_D4_v1: the edition in force |  grep of fill_LV5_v1.py |
| PREP_LVF_B1 (fill_LV5_v1.py) | the code of prod_D4_v1 (an import) | fill_LV5_v1.py imports prod_D4_v1: the edition in force |  grep of fill_LV5_v1.py |
| PREP_LVF_C4C6 (fill_LV5_v1.py) | the code of prod_D4_v1 (an import) | fill_LV5_v1.py imports prod_D4_v1: the edition in force |  grep of fill_LV5_v1.py |
| PREP_LVF_C5 (fill_LV5_v1.py) | the code of prod_D4_v1 (an import) | fill_LV5_v1.py imports prod_D4_v1: the edition in force |  grep of fill_LV5_v1.py |
| PREP_LVF_D2 (fill_LV5_v1.py) | the code of prod_D4_v1 (an import) | fill_LV5_v1.py imports prod_D4_v1: the edition in force |  grep of fill_LV5_v1.py |
| PREP_LVF_D3 (fill_LV5_v1.py) | the code of prod_D4_v1 (an import) | fill_LV5_v1.py imports prod_D4_v1: the edition in force |  grep of fill_LV5_v1.py |
| PREP_LVF_D4 (fill_LV5_v1.py) | the code of prod_D4_v1 (an import) | fill_LV5_v1.py imports prod_D4_v1: the edition in force |  grep of fill_LV5_v1.py |
| PREP_LVF_E1 (fill_LV5_v1.py) | the code of prod_D4_v1 (an import) | fill_LV5_v1.py imports prod_D4_v1: the edition in force |  grep of fill_LV5_v1.py |
| PREP_LVF_E3 (fill_LV5_v1.py) | the code of prod_D4_v1 (an import) | fill_LV5_v1.py imports prod_D4_v1: the edition in force |  grep of fill_LV5_v1.py |
| PREP_LVF_Y3 (fill_LV5_v1.py) | the code of prod_D4_v1 (an import) | fill_LV5_v1.py imports prod_D4_v1: the edition in force |  grep of fill_LV5_v1.py |
| FIFTHS (prod_FIFTHS_v6.py) | D4's built part | handed in by the day build | V23 row FIFTHS, column needs: D4 |
| HEALTH (prod_HEALTH_v5.py) | D4's built part | handed in by the day build | V23 row HEALTH, column needs: D4 |
| LEVELS, through PREP_LVF_D4 (fill_LV5_v1.py) | D4's values for the LEVELS fill | the PREP row runs before LEVELS in the day build | V23 rows PREP_LVF_D4 and LEVELS, column needs |
| the UI | every name, per coin | u2_read.py 9e36daa49433e596 reads volat_l0b/<D> (by_coin/) | L0B_READERS_AUDIT_V1.md a2c7aea1c2de2448 line 32; UI_EVERY_METRIC_V1.md 10d26a8e60f7f1b8 (20 and 21 Jul: 44,245 of 44,245 producer and name pairs found) |

- Name only, no import line (a docstring, a comment or a string; nothing read through it): the edition or driver of LEVELS names prod_D4_v1.
- registers/L0B_READERS_AUDIT_V1.md a2c7aea1c2de2448 lines naming D4: -.
- An import row says which edition's code the reader loads; ARCH_A1_V1.md and registers/A1_EDITION_USE_V1.md 8cb0638a01931ed5 show what such a row can mean for the values (A1).
- The card's own readers: part 1, "Who reads it today" (section 1).
- The engine: no file ARC read records the engine reading D4's built files (as ARCH_A1_V1.md section 8).

## 9. Build and days

- Every build and rebuild goes through code/day_build_v32.py f531637918e240c6 on the editions register (registers/DAY_BUILD_HOWTO_V4.md 7548cdd613ea1a71). D4's driver: work_DB2/drivers_v1/drive_l0b_D4_day.py 8bc56fee2518be46, arguments '{D}', packs style driver_dir, MEM 15,100 MB (V23 row D4).
- The editions of D4 in code/:

| file | sha16 | written UTC | status |
|---|---|---|---|
| code/prod_D4_v1.py | 9fb5a524582673ee | 2026-10-05T01:46:54Z | in force (V23) |

- The days, from each day folder's parts/D4.manifest.tsv (read 2026-10-06T10:35:55Z; a final is the folder volat_l0b/<D> points to):

| day | folder | edition | rows | coins | D4.tsv.gz sha16 | t5_hash | verdict | written UTC | sealed |
|---|---|---|---|---|---|---|---|---|---|
| 20260706 | 20260706_r3 | prod_D4_v1.py | 1,586,880 | 51 | d466d308b4a2e268 | 5c29ff369b1347ff | NO_T5 | 2026-10-05T15:40:53Z | yes |
| 20260707 | 20260707_r3 | prod_D4_v1.py | 1,586,880 | 51 | f26a149cc9668259 | 4e68b2e5925ca134 | NO_T5 | 2026-10-05T16:00:53Z | yes |
| 20260708 | 20260708_r3 | prod_D4_v1.py | 1,586,880 | 51 | 79abe55c2f3a7357 | b3ae3d10743641ca | NO_T5 | 2026-10-05T16:19:23Z | yes |
| 20260709 | 20260709_r3 | prod_D4_v1.py | 1,586,880 | 51 | 161a1232107f9603 | a704e591c6d2a2ac | NO_T5 | 2026-10-05T16:44:54Z | yes |
| 20260710 | 20260710_r3 | prod_D4_v1.py | 1,586,880 | 51 | 1bf39f242159b62b | b0b4f3c40fa6e9a7 | NO_T5 | 2026-10-05T16:56:09Z | yes |
| 20260711 | 20260711_r3 | prod_D4_v1.py | 1,586,880 | 51 | b5f42f8b1cfcd163 | ae402b228bd989a8 | NO_T5 | 2026-10-05T16:32:39Z | yes |
| 20260712 | 20260712_r3 | prod_D4_v1.py | 1,586,880 | 51 | 3f339c2f918e53ab | 0ce1cb9090430ed9 | NO_T5 | 2026-10-05T16:11:01Z | yes |
| 20260713 | 20260713_r3 | prod_D4_v1.py | 1,586,880 | 51 | bd6bb530f3e127c1 | d3594d84159c8924 | NO_T5 | 2026-10-05T15:44:15Z | yes |
| 20260714 | 20260714_r3 | prod_D4_v1.py | 1,586,880 | 51 | 2539b788ef8a6069 | ba8602e2d5626aec | NO_T5 | 2026-10-05T15:25:02Z | yes |
| 20260715 | 20260715_r3 | prod_D4_v1.py | 1,586,880 | 51 | cf33785c76b00cdc | 02b0a7d3771543de | NO_T5 | 2026-10-05T15:11:06Z | yes |
| 20260716 | 20260716_r3 | prod_D4_v1.py | 1,586,880 | 51 | 09a100cca6b801cd | 959336fa1f47f746 | NO_T5 | 2026-10-05T14:57:57Z | yes |
| 20260717 | 20260717_r3 | prod_D4_v1.py | 1,586,880 | 51 | 60661ce767dbf453 | 01f690bc74905d8e | NO_T5 | 2026-10-05T14:23:38Z | yes |
| 20260718 | 20260718_r3 | prod_D4_v1.py | 1,586,880 | 51 | 5e5a22186ad96025 | a4c17e56593468f2 | NO_T5 | 2026-10-05T13:59:49Z | yes |
| 20260719 | 20260719_r3 | prod_D4_v1.py | 1,586,880 | 51 | 89c907742f57e764 | 4ec3dbafd7f8ef79 | NO_T5 | 2026-10-05T13:59:06Z | yes |
| 20260720 | 20260720_r3 | prod_D4_v1.py | 1,586,880 | 51 | 0c4183a805cab51b | 41a52b116b81ecf9 | NO_T5 | 2026-10-05T07:14:54Z | yes |
| 20260721 | 20260721_r5 | prod_D4_v1.py | 1,586,880 | 51 | c1284209daccdbb5 | 21766f75df0d114d | NO_T5 | 2026-10-05T10:27:53Z | yes |
| 20260722 | 20260722 | not built | - | - | - | - | - | - | no |
| 20260917 | 20260917 | prod_D4_v1.py | 1,523,520 | 49 | 46e205a21a8a1f5a | 3ab89724718e1120 | EQUAL | 2026-10-05T06:22:06Z | no (no SEAL file) |

- NO_T5: no test hash is recorded for that day; EQUAL: the day's hash equals the recorded T5 (UI_DATA_INTERFACE_V2 line 106).

## 10. D4's baseline rows (what the push check will read)

The rows D4 gets in the s2 table of the unit testbed/value_audit/ARCHITECTURE.md (ARCH_A1_V1.md section 12, form A, ruled). Sealed UTC = the file's modification time (stat, UTC). The first row is this file; its sha16 is written in the unit table, as a file cannot hold its own hash.

| piece | path (from this folder) | sha16 | sealed UTC | test that proves it | receipt | does | use when | reads | writes | calls |
|---|---|---|---|---|---|---|---|---|---|---|
| D4 architecture V1 | registers/ARCH_D4_V1.md | (in the unit table) | (when written) | the owner's ruling of the form (ARCH_A1_V1.md section 13, ruled 6 Oct 10:1xZ) | hb/ARC.txt, ARC PACKAGE DONE | D4's architecture: every name to its card lines; inputs, outputs, edge cases, tests, readers, days | before reading or changing D4 | the registers it names | - | - |
| D4 card V3 | registers/CARD_D4_V3.md | 8262a0c54b96822c | 2026-10-05T01:28:26Z | T2 (edges_check_v14 --card) | card part 5 | D4's definition, five parts | before reading or changing D4 | - | - | - |
| D4 settings V1 | registers/SETTINGS_D4_V1.tsv | 91e257411700c505 | 2026-10-05T01:25:38Z | T1, T2 | card part 5 | the settings as data | read by code/prod_D4_v1.py | - | - | - |
| D4 edges V2 | registers/EDGES_D4_V2.tsv | 3c5dc3e52d993704 | 2026-10-05T01:29:08Z | T2 | card part 5 | the 52 edge cases as data | T1 and T2 | - | - | - |
| D4 oracle_D4_v1.py | code/oracle_D4_v1.py | 43029054ea9473d5 | 2026-10-05T01:27:20Z | named in card part 5 | card part 5, lines 194 | oracle_D4_v1.py (the JUDGE lane, Q4 agent, 5 Oct 2026). PAPER F258. STEP 3 (test), T2: THE INDEPENDENT READING OF D4 mlo | the tests of card part 5 | - | - | - |
| D4 oracle_D4_v2.py | code/oracle_D4_v2.py | 9a9d4b03886f1667 | 2026-10-05T01:29:08Z | - | - | oracle_D4_v2.py (the JUDGE lane, Q4 agent, 5 Oct 2026). PAPER F258. Edition 2 = edition 1 (cd: oracle_D4_v1.py) with one | not named by the card in force or V23 | - | - | - |
| D4 oracle_D4_v3.py | code/oracle_D4_v3.py | 3e0df86bb04c412f | 2026-10-05T02:08:52Z | - | - | oracle_D4_v3.py (the JUDGE lane, Q4 agent, 5 Oct 2026). PAPER F258. STEP 3 (test), T3. Edition 3 = edition 2 (oracle_D4_ | not named by the card in force or V23 | - | - | - |
| D4 prod_D4_v1.py | code/prod_D4_v1.py | 9fb5a524582673ee | 2026-10-05T01:46:54Z | T1 to T5 (card part 5) | card part 5, lines 189 on | prod_D4_v1.py (the JUDGE lane, Q4 agent, 5 Oct 2026). PAPER F258. STEP 2 (build): THE PRODUCER OF D4 mlofi, written from | the edition in force (L0B_EDITIONS_V23) | - | - | paths_v1, prod_reader_book_snapshot_25_v1, prod_stamper_v2 |
| D4 prove_D4_v1.py | code/prove_D4_v1.py | 4c73ad842dae6010 | 2026-10-05T01:46:54Z | named in card part 5 | card part 5, lines 193 | prove_D4_v1.py (the JUDGE lane, Q4 agent, 5 Oct 2026). PAPER F258. A copy of prove_D2_v1.py (a643fe958fddc546) for D4: t | the tests of card part 5 | - | - | - |
| D4 prove_D4_v2.py | code/prove_D4_v2.py | 28f0ee72d892417c | 2026-10-05T02:08:52Z | - | - | prove_D4_v2.py (the JUDGE lane, Q4 agent, 5 Oct 2026). PAPER F258. STEP 3 (test) of D4 on a real day: T3, T4, T5 and the | not named by the card in force or V23 | - | - | - |

Not rows (outside the repo, on the WDBLACK drive; ARCH_A1_V1.md open choice 3 A): the driver work_DB2/drivers_v1/drive_l0b_D4_day.py 8bc56fee2518be46.
The shared pieces it runs on get their rows in the unit's SHARED table: code/paths_v1.py, code/prod_reader_book_snapshot_25_v1.py, code/prod_stamper_v2.py; the checker code/edges_check_v14.py and the builder code/day_build_v32.py.
