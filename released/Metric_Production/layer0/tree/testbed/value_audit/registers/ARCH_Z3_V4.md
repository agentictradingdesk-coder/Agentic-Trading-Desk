# Z3 funding_clock: the architecture document (edition 4)

Edition 4 of this document (BED for the JUDGE, 8 Oct 2026, PAPER F258; the JUDGE 20:11:48Z (2)) = ARCH_Z3_V3.md 03291976c377095d with ONLY section 0 for THE DRIVER EDITION (Z3 reads E1's day file; producer edition 2 unchanged): its pieces, the member's row, its resources and its pass; edition 3's section 0 is kept unchanged below it as 0b, under a heading of its own. Sections 1 to 11 are edition 3's text unchanged; their card line numbers point to CARD_Z3_V1/V2 as before (a gap, written). CARD_Z3_V4.md holds CARD_Z3_V3's text unchanged from its line 11: CARD_Z3_V3's line L is CARD_Z3_V4's line L + 10. Edition 3's words follow.

Edition 3 of this document (the JUDGE, 7 Oct 2026, PAPER F258) = ARCH_Z3_V2.md b7beb53d9018165c with ONLY section 11 added (every edition of Z3, the owner 21:05 Berlin). Sections 0 to 10 are unchanged.

ARC for the JUDGE, 6 Oct 2026, PAPER F258. Board PLAN_v58 item 4b. The form: registers/ARCH_A1_V1.md 9539daf3e0259a9b (the template; its section 13 ruled 6 Oct 10:1xZ, choices 1 to 5 A).

How to read this file: it points, it never defines; every definition is a line of the card, given by its line number; every fact names its source (a file with its sha16, a line, a job, a folder). A gap is written as a gap. Paths as in ARCH_A1_V1.md: code/ and registers/ of testbed/value_audit; work_<lane>/ is ${DATA_DRIVE}/judge_scratch/work_<lane>/; volat_l0b/<D> is the day's final folder. Written by one-off shell commands from the files named; no generator file is saved.


**Edition 2 of this document (ARC, 6 Oct 2026, board im and ad).** It names the import-only edition code/prod_Z3_v2.py 545c9a2eb58b98ee in section 0 (edition 1 of this document, registers/ARCH_Z3_V1.md 673008c0f37ebdaa, named code/prod_Z3_v1.py 4e40ca9e6082c17b). That edition changes only how Z3 loads E1: through code/edition_loader_v1.py; every rule, value and name is edition 1's, proven byte-equal on 20 and 21 Jul (jobs 8608, 8668). Sections 1 to 10 below are edition 1's text unchanged; their card line numbers point to CARD_Z3_V1/V2 (a gap, written). As implemented on 6 Oct 2026.

## 0. In force once installed: the driver edition (step 4, wave (i), installed with E1 edition 3 in the same install job, after layer 0's last SEAL)

| piece | file | sha16 |
|---|---|---|
| card (register edition 4, 179 lines) | registers/CARD_Z3_V4.md | 78cc454b27dc6ad6 |
| settings | registers/SETTINGS_Z3_V1.tsv | dcf0df595f1bacdf |
| edge cases | registers/EDGES_Z3_V1.tsv | 5999cd08e1fa20ea |
| producer (edition 2, unchanged) | code/prod_Z3_v2.py | 545c9a2eb58b98ee |
| the one loader | code/edition_loader_v1.py | 175ef84d1e97c41a |
| the list of its names (3) | registers/METRIC_CLOCK_FIFTHS_V2.tsv, lines 767 to 769 | f0d591017d6df718 |
| day driver, edition 3 (reads E1's day file; no E1 inside) | work_BED/drive_l0b_Z3_v3_day.py (where the JUDGE places it) | c62c131b1a830501 |
| its maker, and its diff from edition 2 | work_BED/mk_drive_l0b_Z3_v3_v2.py; work_BED/DIFF_Z3_DRIVER_V2_V3.txt | b64ede7daccc3b13; c0e9026f1ff43c2e |
| its unit (job 10190) and the unit's table | work_BED/bed_z3_v3_unit_v1.py; work_BED/z3v3_unit/UNIT_Z3V3.tsv | 620077025fde6fc1; d30985009734f6d1 |
| day driver, edition 2 (E1's whole day inside; kept, no longer the row's) | work_ARC/im_ed/drivers/drive_l0b_Z3_v2_day.py | 06333ac0fc736dc5 |

The member's row (work_BED/INSTALL_ROWS_E1V3_PASS_DRAFT4.tsv, Z3's line): kind basic; needs E1 (the pool starts Z3 after E1's rc 0); packs_style script; argv '{D} --l0b-root={ROOT}' (E1's day file read from the builder's write root, the root Z3's part is written into, as HEALTH's driver); no packs (job_links -); env VOLAT_FOR, the phase-1 root (the 37-coin roster), as before; mem_mb 600 and cores 1.0 (below).

Resources (DAY_BUILD_PROCESS_V16 1.9 R2, R3 and R10; measured by job 10190 on 20 Jul, 21 Jul, 3 Aug and 4 Aug, the driver alone, one process): E1's S03 rows read from E1's day file in 0.2 s (53,280 of its 489,600 rows; the file 4.7 to 4.8 MB, hashed once), day() 0.6 s, wall 1.06 to 1.13 s, CPU over wall 0.8, max RSS 136 to 139 MB, written about 1.1 MB a day (Z3.tsv.gz and its manifest); no pack read, no worker. Edition 2's driver computed E1 edition 2's whole day inside Z3's member (its row: 71.3 s, 3,600 MB, 1.1 cores; with E1 edition 3 it would have needed E1's own 6,500 MB and 8 workers a second time): a part never recomputes an upstream inside itself (R2, R3); E1's day is computed once, by E1's member. The row's mem_mb 600 is the measured 139 MB with room for the member process's own load; the pool's sampler measures the first day of wave (i).

Its pass: CARD_Z3_V4's last line 'INSTALL PASS Z3 prod_Z3_v2.py 545c9a2eb58b98ee IMPORT FAST PATH PASS jobs 8608,8668,10190' (8608 and 8668: the import-only edition, as before; 10190: the driver edition: 6 planted cases PASS, then every line of Z3's day file EQUAL, byte for byte as text, to the built Z3 of the sealed day on the 4 days).

### 0b. Edition 3's section 0, kept unchanged: in force once installed: the import-only edition (board im, THE FAST PATH; jobs 8608 and 8668 PASS)

| piece | file | sha16 |
|---|---|---|
| card (edition 3, 163 lines) | registers/CARD_Z3_V3.md | 489703d6618c4e30 |
| settings | registers/SETTINGS_Z3_V1.tsv | dcf0df595f1bacdf |
| edge cases | registers/EDGES_Z3_V1.tsv | 5999cd08e1fa20ea |
| producer | code/prod_Z3_v2.py | 545c9a2eb58b98ee |
| the one loader | code/edition_loader_v1.py | 175ef84d1e97c41a |
| the list of its names (3) | registers/METRIC_CLOCK_FIFTHS_V2.tsv, lines 767 to 769 | f0d591017d6df718 |
| day driver | work_ARC/im_ed/drivers/drive_l0b_Z3_v2_day.py | 06333ac0fc736dc5 |

Its pass: the card's line 'INSTALL PASS Z3 prod_Z3_v2.py 545c9a2eb58b98ee IMPORT FAST PATH PASS jobs 8608,8668'.

## 1. What it is (card part 1, lines 7 to 48)

| question | card lines |
|---|---|
| What it is | 9 to 10 |
| What it is used for | 11 to 12 |
| How to read it | 13 to 19 |
| Who reads it today, and by what rule | 20 to 27 |
| The five decisions | 28 to 37 |
| The settings | 38 to 46 |
| The scale and the limits: | 47 to 48 |

## 2. The metrics: 3 names in the register, each pointed to its card lines

Every name follows the card's processing rules (part 3, lines 66 to 91). Columns, each from its file:
- register line: its row in registers/METRIC_CLOCK_FIFTHS_V2.tsv f0d591017d6df718 (kind, unit, scope, clock, fifths, purpose, sources);
- definition: the line of its setting in the card's settings table;
- purpose: the card's "What it is used for" line, then the other part 1 lines that name the setting ("S01 to S06" names each of them);
- named in parts 2 and 3: the lines that name the setting, and for a variant the lines that name its word (for example strict_off);
- edge cases: the cases of EDGES_Z3_V1.tsv whose targets column names the setting; for a variant, the cases whose variants column states it (its code, for example V-COV for .coverage);
- clock ruled / built: the register's columns clock_needed and clock_today;
- old names: the setting row's old-names column (the old record's names; never a source of a value);
- built 21 Jul: the name is in the name list of volat_l0b/20260721 (20260721_r5), parts/Z3.manifest.tsv.

| name | register line | definition: card line | purpose: card lines | named in parts 2 and 3: card lines | edge cases (count) | clock ruled / built | fifths | old names | built 21 Jul |
|---|---|---|---|---|---|---|---|---|---|
| S01 | 767 | 42 | 9, 11, 15, 16, 17, 24, 35, 45 | 59, 60, 71, 72, 73, 74, 76, 77, 78, 84, 89 | E1 E30 N1 N1b N1c N1d N4 N5 N8 E60 E50 E61 E62 E63 E64 E65 E66 E67 E68 E69 E70 E71 (22) | 60 s / 60 s | NO | L.min_to_settle_8h | yes |
| S01.clock_8h_off | 768 | 42 | 9, 11, 15, 16, 17, 24, 35, 45 | 59, 60, 71, 72, 73, 74, 76, 77, 78, 84, 89 | N4 E60 E61 E62 E64 E70 (6) | 60 s / 60 s | NO | - | yes |
| S02 | 769 | 43 | 9, 11, 24, 33, 35, 45 | 59, 60, 75, 76, 77, 78, 88, 89, 90 | E1 E30 N1 N4 N5 E60 E50 E62 E63 E64 E65 E70 E71 (13) | 60 s / 60 s | NO | L.min_to_settle_1h | yes |

Notes, each with its source:
- 3 of the 3 register names are built on 21 Jul.
- Fifths NO (register column fifths): 3 names: S01, S01.clock_8h_off, S02.
- Ruling 5 (DEFINITIONS_OWED_20261005.md bf5c67a0c8af4b52, ruled: keep 23, drop 48, as each row marks): no row of that file is this producer's.

## 3. Inputs (card part 2, lines 49 to 65)

- Part 2's headings: **Inputs** line 51; **Outputs** line 59.
- Producers it needs in a day build (V23 column needs, read from their built parts): -.
- Producer code its edition names (grep of code/prod_Z3_v1.py): prod_E1_v1 (NOT the edition in force: prod_E1_v2.py); prod_stamper_v2.
- Its driver work_DB2/drivers_v1/drive_l0b_Z3_day.py (sha16 on disk b5d5c818bbca21df) names: prod_E1_v1 (NOT the edition in force: prod_E1_v2.py); prod_Z3_v1 (the edition in force).
- Code of code/ it imports: paths_v1.py e76599a8904cc60c, prod_E1_v1.py b9d01d805c0a25f0, prod_stamper_v2.py 3dbca3dc161f813a.
- Settings files its code names: SETTINGS_Z3_V1.tsv.
- The inputs of the 21 Jul final (volat_l0b/20260721 = 20260721_r5, parts/Z3.inputs.tsv):

| kind | name | sha16 |
|---|---|---|
| job | 6104 | - |
| driver | drive_l0b_Z3_day.py | b5d5c818bbca21df |
| driver | day_build_v1.py | 9b5d541bf4ee0dbc |
| edition | prod_Z3_v1.py | 4e40ca9e6082c17b |
| settings | SETTINGS_Z3_V1.tsv | dcf0df595f1bacdf |
| marker | derivative_ticker_v2_20260720 | 8820d20bfc7b3146 |
| marker | derivative_ticker_v2_20260721 | 93dbfdfa15fd438f |
| marker | hl_derivative_ticker_v1_20260628 | 743480d65665d800 |
| marker | hl_derivative_ticker_v1_20260628_v2 | 27fbed86fff1b660 |
| marker | hl_derivative_ticker_v1_20260629 | 0500c2537392de7f |
| marker | hl_derivative_ticker_v1_20260629_v2 | dfcffe64961c1c82 |
| marker | hl_derivative_ticker_v1_20260630 | 44c611fa59ede38a |
| marker | hl_derivative_ticker_v1_20260630_v2 | b8509d1561f2a524 |
| marker | hl_derivative_ticker_v1_20260701 | d2740860b1e6d1e8 |
| marker | hl_derivative_ticker_v1_20260701_v2 | 1afdbe7a5bd78a2d |
| marker | hl_derivative_ticker_v1_20260702 | 7c21bbe52f82c199 |
| marker | hl_derivative_ticker_v1_20260702_v2 | 69b1cf9add3530d1 |
| marker | hl_derivative_ticker_v1_20260703 | 674d98ae2268258f |
| marker | hl_derivative_ticker_v1_20260703_v2 | 4dc864f493a1df34 |
| marker | hl_derivative_ticker_v1_20260704 | 12c0d2ac6eda53d1 |
| marker | hl_derivative_ticker_v1_20260704_v2 | 0d29f52ccaacfe52 |
| marker | hl_derivative_ticker_v1_20260705 | b3482334ba8ecb65 |
| marker | hl_derivative_ticker_v1_20260705_v2 | 02d7191751d5c7e9 |
| marker | hl_derivative_ticker_v1_20260706 | f82c071b3bedc955 |
| marker | hl_derivative_ticker_v1_20260706_v2 | 72f6fbdb582de638 |
| marker | hl_derivative_ticker_v1_20260707 | 9c135facf94c0836 |
| marker | hl_derivative_ticker_v1_20260707_v2 | ecd0b33a9a2572a7 |
| marker | hl_derivative_ticker_v1_20260708 | 7a989dce7614d9ea |
| marker | hl_derivative_ticker_v1_20260708_v2 | 2d6d785019371b22 |
| marker | hl_derivative_ticker_v1_20260709 | 5c3516ceba0704ff |
| marker | hl_derivative_ticker_v1_20260709_v2 | a5d39f5c61be1445 |
| marker | hl_derivative_ticker_v1_20260710 | 40ca49cc76d69e75 |
| marker | hl_derivative_ticker_v1_20260710_v2 | 2b69b4d0246d5d6c |
| marker | hl_derivative_ticker_v1_20260711 | a7f144be2452d599 |
| marker | hl_derivative_ticker_v1_20260711_v2 | a9d5eae899b65534 |
| marker | hl_derivative_ticker_v1_20260712 | 22522efd062a189f |
| marker | hl_derivative_ticker_v1_20260712_v2 | 0abfb537eb0795d3 |
| marker | hl_derivative_ticker_v1_20260713 | 37d4c73391dbb528 |
| marker | hl_derivative_ticker_v1_20260713_v2 | ba182be39e3f4429 |
| marker | hl_derivative_ticker_v1_20260714 | 2c770e9e0248fe88 |
| ... | 16 more rows in the file | - |

## 4. Outputs (card part 2, lines 49 to 65)

- Part 2's output lines: **Outputs** line 59.
- Files of a built day, in volat_l0b/<D> (the form: registers/UI_DATA_INTERFACE_V2.md d11555ed2dc665d1, section 2): Z3.tsv.gz (header 'name coin as_of_us value known_at_us stale empty_reason flags'); parts/Z3.manifest.tsv (edition, rows, names, coins, file sha16, t5_hash, verdict, the name list); parts/Z3.inputs.tsv; by_coin/<COIN>.tsv.gz; MANIFEST_<D>.tsv and SEAL_<D>.tsv.
- Size, from parts/Z3.manifest.tsv of each day folder: 145,440 rows, 3 names, 51 coins on 20260706, 20260707, 20260708, 20260709, 20260710, 20260711, 20260712, 20260713, 20260714, 20260715, 20260716, 20260717, 20260718, 20260719, 20260720, 20260721; 139,680 rows, 3 names, 49 coins on 20260917.
- registers/UI_DATA_INTERFACE_V2.md lines naming Z3: 172, 259, 579.

## 5. How it is computed (card part 3, lines 66 to 91)

- Part 3's headings: **Source.** line 68; **Processing.** line 70; **Open choices (OPEN: the recommended one first, applied).** line 83.
- In the code: 19 lines marked '# M:' (19 different names) in code/prod_Z3_v1.py (grep).
- Lines of the card holding the word OPEN: 9, 15, 16, 18, 45, 72, 73, 74, 75, 78, 83.

## 6. Edge cases (card part 4, lines 92 to 129; registers/EDGES_Z3_V1.tsv 5999cd08e1fa20ea)

- 22 cases in EDGES_Z3_V1.tsv: 7 shared input cases (N ids) and 15 own cases (E ids).
- Part 4's headings: **Z3's own cases:** line 113.
- Per name: section 2, column edge cases.
- The check: code/edges_check_v14.py e19171305bb52189 with --card (case ids E<n> or N<n>).

## 7. Tests (card part 5, lines 130 to 152)

The test rows of part 5 (the first cell, its line, and the card's words, quoted, cut at 200 characters):

| test | card line | the card says |
|---|---|---|
| T1 Edge cases | 134 | "each case planted as real files (code/plant_E_v4.py), run through code/prod_Z3_v1.py: day() at m, at() at a fire (code/prove_Z3_v1.py) / every setting the case is about gives its exact answer, flags, " |
| T2 Two readings | 135 | "each case through the independent reading (code/oracle_Z3_v1.py on oracle_E1_v2), before building: code/edges_check_v14.py --card / it equals the hand answer; the checker's self-test holds" |
| T3 Real day | 136 | "17 Sep 2026: S01 (and its 8 h clock) of BTC, PEPE and HYPE (HYPE a 4 h coin, F10) and S02, at every minute end / every value equals the independent reading (the funding_timestamp read from the raw Bin" |
| T4 Stamps and empties | 137 | "every value of the real day / the 8 stamps filled through stamp_rows; empty never 0; known_at never after as_of" |
| T5 Same bytes | 138 | "day() of 17 Sep run twice / the same hash" |
| T6 Levels | 139 | "from T3 / the scale written into part 1 (not in this pass)" |

Files part 5 names, with their sha16 on disk today:

| file | sha16 | card lines |
|---|---|---|
| code/edges_check_v14.py | e19171305bb52189 | 135, 144 |
| code/oracle_Z3_v1.py | 0eef0e54771a1b11 | 135 |
| code/plant_E_v4.py | aa303eb905327a17 | 134 |
| code/prod_Z3_v1.py | 4e40ca9e6082c17b | 134 |
| code/prove_Z3_v1.py | 3f669019607363a3 | 134, 145 |

Runner jobs part 5 names, and their logs:

| job | log | card lines |
|---|---|---|
| 5068 | orch1_20260817/runner/Q_JUDGE/logs/5068_judge_Z3_realday.status; orch1_20260817/runner/Q_JUDGE/logs/5068_judge_Z3_realday.log | 147 |

## 8. Interfaces: who reads Z3, and how

| reader | what it reads | how | source |
|---|---|---|---|
| HEALTH (prod_HEALTH_v5.py) | Z3's built part | handed in by the day build | V23 row HEALTH, column needs: Z3 |
| the UI | every name, per coin | u2_read.py 9e36daa49433e596 reads volat_l0b/<D> (by_coin/) | L0B_READERS_AUDIT_V1.md a2c7aea1c2de2448 line 32; UI_EVERY_METRIC_V1.md 10d26a8e60f7f1b8 (20 and 21 Jul: 44,245 of 44,245 producer and name pairs found) |

- registers/L0B_READERS_AUDIT_V1.md a2c7aea1c2de2448 lines naming Z3: -.
- An import row says which edition's code the reader loads; ARCH_A1_V1.md and registers/A1_EDITION_USE_V1.md 8cb0638a01931ed5 show what such a row can mean for the values (A1).
- The card's own readers: part 1, "Who reads it today" (section 1).
- The engine: no file ARC read records the engine reading Z3's built files (as ARCH_A1_V1.md section 8).

## 9. Build and days

- Every build and rebuild goes through code/day_build_v32.py f531637918e240c6 on the editions register (registers/DAY_BUILD_HOWTO_V4.md 7548cdd613ea1a71). Z3's driver: work_DB2/drivers_v1/drive_l0b_Z3_day.py b5d5c818bbca21df, arguments '{D}', packs style driver_dir, MEM 2,600 MB (V23 row Z3).
- The editions of Z3 in code/:

| file | sha16 | written UTC | status |
|---|---|---|---|
| code/prod_Z3_v1.py | 4e40ca9e6082c17b | 2026-10-05T04:01:05Z | in force (V23) |

- The days, from each day folder's parts/Z3.manifest.tsv (read 2026-10-06T10:35:55Z; a final is the folder volat_l0b/<D> points to):

| day | folder | edition | rows | coins | Z3.tsv.gz sha16 | t5_hash | verdict | written UTC | sealed |
|---|---|---|---|---|---|---|---|---|---|
| 20260706 | 20260706_r3 | prod_Z3_v1.py | 145,440 | 51 | 29ebd90635d8d30e | d1cf277380ce2284 | NO_T5 | 2026-10-05T15:37:18Z | yes |
| 20260707 | 20260707_r3 | prod_Z3_v1.py | 145,440 | 51 | 8f7667f21038ca4f | c0ffe7ecfa86a10b | NO_T5 | 2026-10-05T16:01:55Z | yes |
| 20260708 | 20260708_r3 | prod_Z3_v1.py | 145,440 | 51 | f429c2ea731019ef | 97b00c652e02221d | NO_T5 | 2026-10-05T16:19:26Z | yes |
| 20260709 | 20260709_r3 | prod_Z3_v1.py | 145,440 | 51 | 398eae7274287315 | 36cd3c0be377793c | NO_T5 | 2026-10-05T16:44:22Z | yes |
| 20260710 | 20260710_r3 | prod_Z3_v1.py | 145,440 | 51 | 2b92683e9362f9b1 | 9aac10c277c99158 | NO_T5 | 2026-10-05T16:50:38Z | yes |
| 20260711 | 20260711_r3 | prod_Z3_v1.py | 145,440 | 51 | d0dd756f7ec41a24 | ca55bc519f61044b | NO_T5 | 2026-10-05T16:25:32Z | yes |
| 20260712 | 20260712_r3 | prod_Z3_v1.py | 145,440 | 51 | 226360f2318706df | 5c1e3a0c9699c8c7 | NO_T5 | 2026-10-05T16:02:22Z | yes |
| 20260713 | 20260713_r3 | prod_Z3_v1.py | 145,440 | 51 | 50b45aa45ed4adc5 | 7afb28e6e039b99f | NO_T5 | 2026-10-05T15:37:20Z | yes |
| 20260714 | 20260714_r3 | prod_Z3_v1.py | 145,440 | 51 | 447562c85b70c436 | 995fbe0f6cf9f5da | NO_T5 | 2026-10-05T15:19:29Z | yes |
| 20260715 | 20260715_r3 | prod_Z3_v1.py | 145,440 | 51 | 42ea3bf19e3c6b5e | 5be5be20c8617655 | NO_T5 | 2026-10-05T15:06:26Z | yes |
| 20260716 | 20260716_r3 | prod_Z3_v1.py | 145,440 | 51 | 6d238219fd80b756 | 5aa7721479cb401f | NO_T5 | 2026-10-05T14:49:25Z | yes |
| 20260717 | 20260717_r3 | prod_Z3_v1.py | 145,440 | 51 | 6db9f6211e2d1970 | e562c99efb3dbbfd | NO_T5 | 2026-10-05T14:17:03Z | yes |
| 20260718 | 20260718_r3 | prod_Z3_v1.py | 145,440 | 51 | ed90fa6c7b175e6b | 37b201fef8349b2f | NO_T5 | 2026-10-05T13:56:35Z | yes |
| 20260719 | 20260719_r3 | prod_Z3_v1.py | 145,440 | 51 | 80eaf1cce7c2043f | 1d85698eb01ab3f3 | NO_T5 | 2026-10-05T13:52:25Z | yes |
| 20260720 | 20260720_r3 | prod_Z3_v1.py | 145,440 | 51 | 2a3e8f9a68974e0c | fb857dbc714dc350 | NO_T5 | 2026-10-05T07:17:39Z | yes |
| 20260721 | 20260721_r5 | prod_Z3_v1.py | 145,440 | 51 | f50e66640f6f35ec | 0eee2c178a3bf5fd | NO_T5 | 2026-10-05T10:25:08Z | yes |
| 20260722 | 20260722 | not built | - | - | - | - | - | - | no |
| 20260917 | 20260917 | prod_Z3_v1.py | 139,680 | 49 | 9dc6b8dee0667d25 | 96b553745232c984 | EQUAL | 2026-10-05T06:24:06Z | no (no SEAL file) |

- NO_T5: no test hash is recorded for that day; EQUAL: the day's hash equals the recorded T5 (UI_DATA_INTERFACE_V2 line 106).

## 10. Z3's baseline rows (what the push check will read)

The rows Z3 gets in the s2 table of the unit testbed/value_audit/ARCHITECTURE.md (ARCH_A1_V1.md section 12, form A, ruled). Sealed UTC = the file's modification time (stat, UTC). The first row is this file; its sha16 is written in the unit table, as a file cannot hold its own hash.

| piece | path (from this folder) | sha16 | sealed UTC | test that proves it | receipt | does | use when | reads | writes | calls |
|---|---|---|---|---|---|---|---|---|---|---|
| Z3 architecture V1 | registers/ARCH_Z3_V1.md | (in the unit table) | (when written) | the owner's ruling of the form (ARCH_A1_V1.md section 13, ruled 6 Oct 10:1xZ) | hb/ARC.txt, ARC PACKAGE DONE | Z3's architecture: every name to its card lines; inputs, outputs, edge cases, tests, readers, days | before reading or changing Z3 | the registers it names | - | - |
| Z3 card V2 | registers/CARD_Z3_V2.md | a3f15eafc9eb0c00 | 2026-10-05T04:14:46Z | T2 (edges_check_v14 --card) | card part 5 | Z3's definition, five parts | before reading or changing Z3 | - | - | - |
| Z3 settings V1 | registers/SETTINGS_Z3_V1.tsv | dcf0df595f1bacdf | 2026-10-05T03:50:37Z | T1, T2 | card part 5 | the settings as data | read by code/prod_Z3_v1.py | - | - | - |
| Z3 edges V1 | registers/EDGES_Z3_V1.tsv | 5999cd08e1fa20ea | 2026-10-05T03:50:37Z | T2 | card part 5 | the 22 edge cases as data | T1 and T2 | - | - | - |
| Z3 oracle_Z3_v1.py | code/oracle_Z3_v1.py | 0eef0e54771a1b11 | 2026-10-05T03:59:22Z | named in card part 5 | card part 5, lines 135 | oracle_Z3_v1.py (the JUDGE lane, T agent, 5 Oct 2026). PAPER F258. STEP 3 (test), T2: THE INDEPENDENT READING OF Z3 fund | the tests of card part 5 | - | - | - |
| Z3 oracle_Z3_v2.py | code/oracle_Z3_v2.py | ebf6be003dbf7a2e | 2026-10-05T04:02:56Z | - | - | oracle_Z3_v2.py (the JUDGE lane, T agent, 5 Oct 2026). PAPER F258. STEP 3 (test), T3. Edition 2 = edition 1 (oracle_Z3_v | not named by the card in force or V23 | - | - | - |
| Z3 prod_Z3_v1.py | code/prod_Z3_v1.py | 4e40ca9e6082c17b | 2026-10-05T04:01:05Z | T1 to T5 (card part 5) | card part 5, lines 130 on | prod_Z3_v1.py (the JUDGE lane, T agent, 5 Oct 2026). PAPER F258. STEP 2 (build): THE PRODUCER OF Z3 funding_clock, writt | the edition in force (L0B_EDITIONS_V23) | - | - | paths_v1, prod_E1_v1, prod_stamper_v2 |
| Z3 prove_Z3_v1.py | code/prove_Z3_v1.py | 3f669019607363a3 | 2026-10-05T04:02:56Z | named in card part 5 | card part 5, lines 134, 145 | prove_Z3_v1.py (the JUDGE lane, T agent, 5 Oct 2026). PAPER F258. STEP 3 (test) of Z3 funding_clock, made from prove_A7_ | the tests of card part 5 | - | - | - |

Not rows (outside the repo, on the WDBLACK drive; ARCH_A1_V1.md open choice 3 A): the driver work_DB2/drivers_v1/drive_l0b_Z3_day.py b5d5c818bbca21df.
The shared pieces it runs on get their rows in the unit's SHARED table: code/paths_v1.py, code/prod_stamper_v2.py; the checker code/edges_check_v14.py and the builder code/day_build_v32.py.

## 11. Every edition of Z3 (the baseline of 7 Oct 2026)

Generated 2026-10-07T19:17Z by work_JUDGE/docs/arch_baseline_v3.py 28c116384d02e97a from registers/PRODUCER_EDITIONS.tsv b8cfa057f77ef30c (its 179 rows) and code/. The same rows are in REGISTER.tsv (editions.*).

**In force:** row 33 (2026-10-07T00:39:53Z, SEED): prod_Z3_v2.py 545c9a2eb58b98ee; driver ${DATA_DRIVE}/judge_scratch/work_ARC/im_ed/drivers/drive_l0b_Z3_v2_day.py 06333ac0fc736dc5; card CARD_Z3_V3.md 489703d6618c4e30; status IN.

### 11a. Every installed row of Z3, oldest first

| row | installed (UTC) | kind | edition | sha16 | driver | driver sha16 | card | status | the installer's pass record | the newest part of the row's note |
|---|---|---|---|---|---|---|---|---|---|---|
| 33 | 2026-10-07T00:39:53Z | SEED | prod_Z3_v2.py | 545c9a2eb58b98ee | drive_l0b_Z3_v2_day.py | 06333ac0fc736dc5 | CARD_Z3_V3.md | IN | SEED L0B_EDITIONS_E1_DRAFT_V8.tsv 176debbdb7a95b5a READY (E1R: Wed Oct 7 00:31:39 UTC 2026 E) | - |

### 11b. Every code file of its edition family in code/ (installed or not)

| file | sha16 | installed in rows | the file's own first line |
|---|---|---|---|
| prod_Z3_v1.py | 4e40ca9e6082c17b | never | prod_Z3_v1.py (the JUDGE lane, T agent, 5 Oct 2026). PAPER F258. STEP 2 (build): THE PRODUCER OF Z3 funding_clock, written from its |
| prod_Z3_v2.py | 545c9a2eb58b98ee | 33 | prod_Z3_v2.py (ARC for the JUDGE, 6 Oct 2026). PAPER F258. EDITION 2 = edition 1 (prod_Z3_v1.py 4e40ca9e6082c17b) with ONLY its |

A new edition of Z3 adds its row to PRODUCER_EDITIONS (the installer) and a new edition of this document whose section 0 names its sha16 (arch_check) and whose section 11 adds the row.
