# FIFTHS: the architecture document (edition 4)

Edition 4 of this document (the JUDGE, 7 Oct 2026, PAPER F258) = ARCH_FIFTHS_V3.md 555f1f36c184b9d3 with ONLY section 11 added (every edition of FIFTHS, the owner 21:05 Berlin). Sections 0 to 10 are unchanged.

CLK for the JUDGE, 7 Oct 2026 07:3xZ, PAPER F258 (FOR CLK 07:07:54Z, the owner adopted FIF9 09:07 Berlin; FOR ALL 21:41:50Z: an edition change carries ARCH_<P>_V<n+1>.md naming its sha16 in section 0). = registers/ARCH_FIFTHS_V2.md with section 0 for the edition now in force; its preface and sections 1 on are V2's.

## 0. In force (FIFTHS code edition 9 = card edition 9: each sign its own fifths, the base on the metric's own clock, no none value for FIFTHS_NONE_V1, the none value by owner for FIFTHS_NONE_VALUE_V1, fifths NO for FIFTHS_NO_V1, the SLOW rows; installed by the JUDGE through code/day_build --install)

| piece | file | sha16 |
|---|---|---|
| producer | code/prod_FIFTHS_v9.py | b4c61906c4fe1017 |
| the fifths rule, read once (FIFTHS and LEVELS) | code/fifths_rule_v2.py | 1057542b1307362f |
| card (edition 9) | registers/CARD_FIFTHS_V9.md | in its install row |
| settings (F06, F07, F08 added) | registers/SETTINGS_FIFTHS_V9.tsv | ede04319e989965e |
| the none value by owner (rule 6e: E1 S01, S09, Binance's default funding rate) | registers/FIFTHS_NONE_VALUE_V1.tsv | e70a207fe0cdad2a |
| no none value (rule 6d; the list may grow before the install, its sha16 in the install job) | registers/FIFTHS_NONE_V1.tsv | ac919f485af5ca18 |
| fifths NO (rule 5b; 21 names, the owner 09:07 and 09:49 Berlin) | registers/FIFTHS_NO_V1.tsv | 9ca84509810e0f79 |
| the daily check C5 (the day check reads it) | work_CLK/fif9/fifths_c5_v3.py | 222825a88cf3ee67 |
| edition before | code/prod_FIFTHS_v8.py | 5d2596e918184bb9 |
| day driver | work_CLK/drivers/drive_l0b_FIFTHS_v9.py | 728c1d80ac01d307 |
| the pass (T1 to T5, 20 Jul as T3, on the lists above) | job 8790; work_CLK/fif9/fif9_t5_v5.py | 7666c79c4e76a080 |

ARCH_FIFTHS_V2.md's preface and section 0, as they were:
>
> ARC for the JUDGE, 6 Oct 2026, PAPER F258. Board PLAN_v58 item 4b. The form: registers/ARCH_A1_V1.md 9539daf3e0259a9b (the template; its section 13 ruled 6 Oct 10:1xZ, choices 1 to 5 A; choice 4 A as corrected 08:20:13Z: one row per setting or name pattern for FIFTHS, HEALTH, LEVELS and WORDS).
>
> **As implemented on 6 Oct 2026.** This file documents FIFTHS as it is implemented and built on 6 Oct 2026: the editions and sha16 in force are in section 0 (registers/L0B_EDITIONS_V24.tsv c197804d5f8537d0, row FIFTHS, the same row as in V23 1ebab7f340067d30: V24 adds only NAUTILUS); the built days are in section 9 (the finals 20260720_r4 and 20260721_r6). The changes coming are not in it: the metric registry (lane MRG) and FIFTHS's combined edition (lane FIF, the JUDGE 13:07:39Z: true fifths of 20 percent each, 0 as 'none' apart, a rule per type); each lands later as a new edition of this file (ARCH_FIFTHS_V2.md).
>
> How to read this file: it points, it never defines; every definition is a line of a card, given by its line number; every fact names its source (a file with its sha16, a line, a job, a folder). A gap is written as a gap. Paths as in ARCH_A1_V1.md: code/ and registers/ of testbed/value_audit; work_<lane>/ is ${DATA_DRIVE}/judge_scratch/work_<lane>/; volat_l0b/<D> is the day's final folder. Written by one-off shell commands from the files named; no generator file is saved.
>
>
> **Edition 2 of this document (ARC, 6 Oct 2026, FOR ARC 21:52:59Z, E1R (N) 21:49:49Z).** It names the edition of the rebuild of 20 and 21 Jul in section 0: code/prod_FIFTHS_v8.py 5d2596e918184bb9 (edition 1 of this document, registers/ARCH_FIFTHS_V1.md dbf6279f82a71ddf, named prod_FIFTHS_v6.py 61be65f40255219a). Sections 1 to 10 below are edition 1's text unchanged: their card line numbers point to the card edition 1 named, not to registers/CARD_FIFTHS_V8.md; re-pointing them to this card is the next edition of this document (a gap, written). As implemented on 6 Oct 2026.
> ## 0. In force for the rebuild of 20 and 21 Jul (E1R's draft row: work_E1R/E1_ROWS_V9.tsv 8af61fcff0421b7d, member FIFTHS, state PENDING)
>
> | piece | file | sha16 |
> |---|---|---|
> | card (edition 8, 359 lines) | registers/CARD_FIFTHS_V8.md | ad27f5287255e16b |
> | settings | registers/SETTINGS_FIFTHS_V7.tsv | 48aea18d7f352853 |
> | edge cases | registers/EDGES_FIFTHS_V10.tsv | 0bcb74142a4e7a05 |
> | producer | code/prod_FIFTHS_v8.py | 5d2596e918184bb9 |
> | the list of its names (0) | registers/METRIC_CLOCK_FIFTHS_V2.tsv: none of its names (a gap, section 2) | f0d591017d6df718 |
> | day driver | work_FIF/v8/drive_l0b_FIFTHS_v8.py | e19762c2ce246a45 |
>
> Kind above, needs A1,A2,A4,A5,A6,A7,B1,B2,B3,C1,C2,C3,C4,C5,C6,C7,C8,C9,C10,C11,C12,D1,D2,D3,D4,E1,E2,E3,COIN_C1,COIN_C1B,COIN_C2,COIN_C3,Y3, MEM 15800 MB, cores 5.7 (the row: kind, needs, mem_mb, cores). Its pass: hb/FIF.txt 17:55:03Z 'FIF V8 DONE' (T2 PASS 164, T1 PASS 164, breaks 33 of 33, T3 EQUAL on 20 Jul, 21 Jul, 17 Sep, T4, T5 SAME BYTES).

## 1. What it is (card part 1, lines 16 to 88)

| question | card lines |
|---|---|
| What it is | 18 to 19 |
| What it is used for | 20 to 21 |
| How to read it | 22 to 32 |
| Who reads it today, and by what rule | 33 to 34 |
| The five decisions | 35 to 36 |
| The settings | 37 to 47 |
| The owner's two rulings of 5 Oct 2026 20:3xZ in edition 4 | 48 to 68 |
| The JUDGE's ruling of 5 Oct 2026 21:41:37Z in edition 5 (OPEN K, rule  | 69 to 86 |
| The scale and the limits: | 87 to 88 |

## 2. The metrics: 33,536 names built on 21 Jul, in 52 name patterns (none in the register)

FIFTHS writes, for each metric M = '<P>.<name>' that its list marks fifths YES (660: card line 47; the classes F01 to F05, lines 41 to 45), the cuts and counts of M's scale as rows named '<M>|<part>' (part 2, Outputs, lines 103 to 108; rule 13, line 148). What it is used for: line 20. The name list read: volat_l0b/20260721 (20260721_r6), parts/FIFTHS.manifest.tsv. One row per name pattern (ruling 4 A):

| name pattern | names built 21 Jul | defined at: card lines | in the register |
|---|---|---|---|
| <M>\|min_count | 660 | 104, 105, 106, 148 | no |
| <M>\|n | 660 | 104, 148 | no |
| <M>\|n_empty | 660 | 104, 148 | no |
| <M>\|n_zero | 660 | 104, 148 | no |
| <M>\|none | 660 | 104, 105, 128, 148 | no |
| <M>\|q1 | 660 | 104, 106, 146, 148 | no |
| <M>\|q2 | 660 | 104, 106, 148 | no |
| <M>\|q3 | 660 | 104, 106, 146, 148 | no |
| <M>\|min_count_off\|min_count | 464 | 99, 104, 105, 106, 109, 146, 148 | no |
| <M>\|min_count_off\|q1 | 464 | 99, 104, 106, 109, 146, 148 | no |
| <M>\|min_count_off\|q2 | 464 | 99, 104, 106, 109, 146, 148 | no |
| <M>\|min_count_off\|q3 | 464 | 99, 104, 106, 109, 146, 148 | no |
| <M>\|w200_off\|min_count | 660 | 104, 105, 106, 148 | no |
| <M>\|w200_off\|n | 660 | 104, 105, 148 | no |
| <M>\|w200_off\|n_empty | 660 | 104, 105, 148 | no |
| <M>\|w200_off\|n_zero | 660 | 104, 105, 148 | no |
| <M>\|w200_off\|none | 660 | 104, 105, 128, 148 | no |
| <M>\|w200_off\|q1 | 660 | 104, 105, 106, 146, 148 | no |
| <M>\|w200_off\|q2 | 660 | 104, 105, 106, 148 | no |
| <M>\|w200_off\|q3 | 660 | 104, 105, 106, 146, 148 | no |
| <M>\|w30_off\|min_count | 660 | 104, 105, 106, 148 | no |
| <M>\|w30_off\|n | 660 | 104, 105, 148 | no |
| <M>\|w30_off\|n_empty | 660 | 104, 105, 148 | no |
| <M>\|w30_off\|n_zero | 660 | 104, 105, 148 | no |
| <M>\|w30_off\|none | 660 | 104, 105, 128, 148 | no |
| <M>\|w30_off\|q1 | 660 | 104, 105, 106, 146, 148 | no |
| <M>\|w30_off\|q2 | 660 | 104, 105, 106, 148 | no |
| <M>\|w30_off\|q3 | 660 | 104, 105, 106, 146, 148 | no |
| <M>\|w60_off\|min_count | 660 | 104, 105, 106, 107, 148 | no |
| <M>\|w60_off\|n | 660 | 104, 105, 107, 148 | no |
| <M>\|w60_off\|n_empty | 660 | 104, 105, 107, 148 | no |
| <M>\|w60_off\|n_zero | 660 | 104, 105, 107, 148 | no |
| <M>\|w60_off\|none | 660 | 104, 105, 107, 128, 148 | no |
| <M>\|w60_off\|q1 | 660 | 104, 105, 106, 107, 146, 148 | no |
| <M>\|w60_off\|q2 | 660 | 104, 105, 106, 107, 148 | no |
| <M>\|w60_off\|q3 | 660 | 104, 105, 106, 107, 146, 148 | no |
| <M>\|w7_off\|min_count | 660 | 104, 105, 106, 148 | no |
| <M>\|w7_off\|n | 660 | 104, 105, 148 | no |
| <M>\|w7_off\|n_empty | 660 | 104, 105, 148 | no |
| <M>\|w7_off\|n_zero | 660 | 104, 105, 148 | no |
| <M>\|w7_off\|none | 660 | 104, 105, 128, 148 | no |
| <M>\|w7_off\|q1 | 660 | 104, 105, 106, 146, 148 | no |
| <M>\|w7_off\|q2 | 660 | 104, 105, 106, 148 | no |
| <M>\|w7_off\|q3 | 660 | 104, 105, 106, 146, 148 | no |
| <M>\|w90_off\|min_count | 660 | 104, 105, 106, 148 | no |
| <M>\|w90_off\|n | 660 | 104, 105, 148 | no |
| <M>\|w90_off\|n_empty | 660 | 104, 105, 148 | no |
| <M>\|w90_off\|n_zero | 660 | 104, 105, 148 | no |
| <M>\|w90_off\|none | 660 | 104, 105, 128, 148 | no |
| <M>\|w90_off\|q1 | 660 | 104, 105, 106, 146, 148 | no |
| <M>\|w90_off\|q2 | 660 | 104, 105, 106, 148 | no |
| <M>\|w90_off\|q3 | 660 | 104, 105, 106, 146, 148 | no |

The classes (the card's settings, lines 39 to 46; registers/SETTINGS_FIFTHS_V5.tsv; each name's class in registers/FIFTHS_METRICS_V5.tsv):

| class | card line | edge cases of EDGES_FIFTHS_V6.tsv targeting it |
|---|---|---|
| F01 | 41 | 92: N1 N1a N2 N3 N3a N3b N3c N4 N5 N6 N6a N7 N8 N8a E1 E2 E3 E4 E5 E7 ... |
| F02 | 42 | 33: N2 E2 E3 E4 E6 E12 E13 E14 E30 E32a E33a E37 E38 E40a E43 E47 E48 E49 E51 E51a ... |
| F03 | 43 | 3: E31 E31a E48 |
| F04 | 44 | 4: E36 E37 E53f E55f |
| F05 | 45 | 2: E42 E42a |

The metrics read, per input producer (from the name list of 21 Jul; the definition of each M is in its producer's card and document):

| producer | metrics M | names | its document |
|---|---|---|---|
| A1 | 19 | 964 | registers/ARCH_A1_V1.md |
| A2 | 20 | 960 | registers/ARCH_A2_V1.md |
| A4 | 4 | 192 | registers/ARCH_A4_V1.md |
| A5 | 10 | 496 | registers/ARCH_A5_V1.md |
| A6 | 47 | 2,348 | registers/ARCH_A6_V1.md |
| A7 | 10 | 496 | registers/ARCH_A7_V1.md |
| B1 | 25 | 1,260 | registers/ARCH_B1_V1.md |
| B2 | 7 | 360 | registers/ARCH_B2_V1.md |
| B3 | 6 | 312 | registers/ARCH_B3_V1.md |
| C1 | 53 | 2,720 | registers/ARCH_C1_V1.md |
| C10 | 51 | 2,592 | registers/ARCH_C10_V1.md |
| C11 | 7 | 364 | registers/ARCH_C11_V1.md |
| C12 | 4 | 208 | registers/ARCH_C12_V1.md |
| C2 | 25 | 1,240 | registers/ARCH_C2_V1.md |
| C3 | 20 | 1,040 | registers/ARCH_C3_V1.md |
| C4 | 33 | 1,716 | registers/ARCH_C4_V1.md |
| C5 | 30 | 1,440 | registers/ARCH_C5_V1.md |
| C6 | 20 | 1,020 | registers/ARCH_C6_V1.md |
| C7 | 14 | 672 | registers/ARCH_C7_V1.md |
| C8 | 6 | 300 | registers/ARCH_C8_V1.md |
| C9 | 30 | 1,524 | registers/ARCH_C9_V1.md |
| COIN_C1 | 9 | 468 | registers/ARCH_COIN_C1_V1.md |
| COIN_C1B | 16 | 832 | registers/ARCH_COIN_C1B_V1.md |
| COIN_C2 | 32 | 1,664 | registers/ARCH_COIN_C2_V1.md |
| COIN_C3 | 54 | 2,808 | registers/ARCH_COIN_C3_V1.md |
| D1 | 30 | 1,560 | registers/ARCH_D1_V1.md |
| D2 | 8 | 400 | registers/ARCH_D2_V1.md |
| D3 | 20 | 1,024 | registers/ARCH_D3_V1.md |
| D4 | 23 | 1,192 | registers/ARCH_D4_V1.md |
| E1 | 10 | 500 | registers/ARCH_E1_V1.md |
| E2 | 11 | 568 | registers/ARCH_E2_V1.md |
| E3 | 4 | 200 | registers/ARCH_E3_V1.md |
| Y3 | 2 | 96 | registers/ARCH_Y3_V1.md |

Notes, each with its source:
- Every name follows the card's processing rules (part 3, lines 131 to 168).
- Gap: none of FIFTHS's names has a row in registers/METRIC_CLOCK_FIFTHS_V2.tsv; they go into its next edition, written by ARC after WORDS edition 7 lands (the JUDGE, FOR ARC 08:31:16Z).
- 48 patterns hold 660 names each (the 8 parts for the 14 days and for each of the 5 windows beside); the 4 min_count_off patterns hold 464 (coin metrics only: line 106).
- Ruling 5 (DEFINITIONS_OWED_20261005.md bf5c67a0c8af4b52): no row of that file is this producer's.

## 3. Inputs (card part 2, lines 89 to 130)

- Part 2's headings: **Inputs** line 91; **Outputs** line 103; **The 8 stamps** line 113; **Calls.** line 126.
- Producers it needs in a day build (V23 column needs, read from their built parts): A1,A2,A4,A5,A6,A7,B1,B2,B3,C1,C2,C3,C4,C5,C6,C7,C8,C9,C10,C11,C12,D1,D2,D3,D4,E1,E2,E3,COIN_C1,COIN_C1B,COIN_C2,COIN_C3,Y3.
- Producer code its edition names (grep of code/prod_FIFTHS_v6.py): prod_FIFTHS_v2 (NOT the edition in force: prod_FIFTHS_v6.py); prod_FIFTHS_v3 (NOT the edition in force: prod_FIFTHS_v6.py); prod_FIFTHS_v4 (NOT the edition in force: prod_FIFTHS_v6.py); prod_FIFTHS_v5 (NOT the edition in force: prod_FIFTHS_v6.py); prod_LEVELS_v4 (NOT the edition in force: prod_LEVELS_v8.py); prod_stamper_v2.
- Its driver work_FIF/v5/drive_l0b_FIFTHS_v6.py (sha16 on disk 05f801a26b510c51) names: prod_FIFTHS_v4 (NOT the edition in force: prod_FIFTHS_v6.py); prod_FIFTHS_v5 (NOT the edition in force: prod_FIFTHS_v6.py); prod_FIFTHS_v6 (the edition in force).
- Code of code/ it imports: prod_LEVELS_v4.py a0ffb5c1a6cfcc45, prod_stamper_v2.py 3dbca3dc161f813a.
- Settings files its code names: SETTINGS_FIFTHS_V3.tsv, SETTINGS_FIFTHS_V4.tsv, SETTINGS_FIFTHS_V5.tsv, SETTINGS_LEVELS_V5.tsv.
- The inputs of the 21 Jul final (volat_l0b/20260721 = 20260721_r6, parts/FIFTHS.inputs.tsv), 6 rows; by kind: driver 2, edition 1, job 1, settings 1, writer 1. The first 40:

| kind | name | sha16 |
|---|---|---|
| job | 7030 | - |
| driver | drive_l0b_FIFTHS_v6.py | 05f801a26b510c51 |
| driver | day_build_v30.py | 8ffa5df3558da5a6 |
| edition | prod_FIFTHS_v6.py | 61be65f40255219a |
| settings | SETTINGS_FIFTHS_V5.tsv | cecdbce965611519 |
| writer | l0b_write_v2.py | 42623d6e674bd988 |

## 4. Outputs (card part 2, lines 89 to 130)

- Part 2's output lines: **Outputs** line 103; **The 8 stamps** line 113; **Calls.** line 126.
- Files of a built day, in volat_l0b/<D> (the form: registers/UI_DATA_INTERFACE_V2.md d11555ed2dc665d1, section 2): FIFTHS.tsv.gz; parts/FIFTHS.manifest.tsv (the name list); parts/FIFTHS.inputs.tsv; by_coin/<COIN>.tsv.gz; MANIFEST_<D>.tsv and SEAL_<D>.tsv.
- Size, from parts/FIFTHS.manifest.tsv of each day folder: 1,101,148 rows, 33,536 names, 51 coins on 20260720, 20260721.
- registers/UI_DATA_INTERFACE_V2.md lines naming FIFTHS: 81, 197, 205, 284, 290, 314, 325, 326, 332, 340, 360, 362, 364, 462, 474, 490, 686, 687, 688, 689, 690, 691, 692, 693, 694, 695, 696, 697, 698, 699, 700.

## 5. How it is computed (card part 3, lines 131 to 168)

- Part 3's headings: **Source.** line 133; **Processing.** line 135; **Open choices** line 155.
- In the code: 52 lines marked '# M:' (51 different names) in code/prod_FIFTHS_v6.py (grep).
- Lines of the card holding the word OPEN: 3, 5, 7, 11, 18, 23, 24, 30, 37, 41, 42, 45, 50, 65, 69, 82, 99, 126, 140, 141, 148, 156, 157, 158, 159, 160, 161, 162, 163, 166, 167, 169, 171, 278, 315, 322.

## 6. Edge cases (card part 4, lines 169 to 300; registers/EDGES_FIFTHS_V6.tsv baf5ff3eebd009af)

- 125 rows in EDGES_FIFTHS_V6.tsv: 14 shared input cases (N ids), 111 own cases (E ids).
- Part 4's headings: none in bold.
- Per name pattern or family: section 2.
- The check: code/edges_check_v14.py e19171305bb52189 with --card (case ids E<n> or N<n>).

## 7. Tests (card part 5, lines 301 to 324)

Every row of part 5's test table (the first cell, its line, and the card's words, quoted, cut at 200 characters):

| test | card line | the card says |
|---|---|---|
| The classes | 307 | "edition 5's, unchanged by rule 4c: registers/FIFTHS_METRICS_V5.tsv 840e15c816002bdb / 10,426 names: F01 157 (6c_sum 78, 6c_share 24), F02 502, F03 1, F04 9,766, F05 0" |
| T2 hand answers against the reading | 308 | "edges_check_v14.py --producer FIFTHS --tag FIFTHS --card ../registers/CARD_FIFTHS_V6.md --selftest; oracle_FIFTHS_v6.py 0ca12d3c183b5f5c, EDGES_FIFTHS_V6.tsv baf5ff3eebd009af, SETTINGS_FIFTHS_V5.tsv c" |
| T1 every case through the producer | 309 | "prove_FIFTHS_v7.py 18a85442a69d1b26 --root work_FIF/v5/plants_r2 --workers 12, job 7021 (125 cases planted by work_FIF/v5/plant_FIFTHS_v6.py b4bd9e9b39c1ec50, with the owner presence rows and the unse" |
| Breaks | 310 | "prove_FIFTHS_v7.py --break all, job 7021 / BREAKS 31 of 31 caught. Edition 6's one: owner_presence_off 13 failure lines (rule 4c: E56, E56b, E56c, E56g, E56h); presence_off (rule 4b) still caught, on " |
| T5 same bytes (real values) | 311 | "t3_FIF_v8.py t45 (work_FIF/v5/t3_FIF_v8.py 1dff9f27e1457fa0), job 7021, on the rehearsal (cache work_FIF/v5/reh6_cache) / 1,057,572 rows, 33,536 names; cold 65.2 s, warm 6.2 s, no cache 128.8 s; b8f69" |
| T4 stamps | 312 | "the same run / 1,057,572 stamps, 0 faults; both planted faults refused: PASS (9.2 s)" |
| T3 real values, the rehearsal | 313 | "t3_FIF_v8.py t3, job 7021: the recompute apart (its reading oracle_FIFTHS_v6; rule 4c written apart in the recompute, a coin's row of the name on each day of a window); owners BTC, ETH and ARB, ETHFI," |
| T3 real day 17 Sep | 314 | "the same, job 7021, on ${DATA_DRIVE}/volat_l0b (its 14 days before not built: every window NOT_FILLED); owners BTC, ETH, BCH, VVV, WLFI, MARKET / EQUAL: 120,688 cut rows and 93,440 fifths of 33 pro" |
| The names and owners the rulings move (edition 4 against edition 6) | 315 | "the classes (24 names, OPEN K, part 1 and edition 5's part 5 with its sample); rule 4c: the coins of each producer's own files (read only: A5's files of 6 to 19 Jul r2 and of 20 Jul) / OPEN K: 24 name" |
| 20 and 21 Jul; T6 | 316 | "the JUDGE's 22:34:07Z line: 20 Jul's FIFTHS is built INSIDE DB2's 20 Jul final command with the newest READY edition (this one: work_FIF/v5/drive_l0b_FIFTHS_v6.py 05f801a26b510c51), after the 14 days'" |

Files part 5 names, with their sha16 on disk today:

| file | sha16 | card lines |
|---|---|---|
| code/drive_l0b_FIFTHS_v6.py | NOT IN code/ | 316, 324 |
| code/edges_check_v14.py | e19171305bb52189 | 308 |
| code/oracle_FIFTHS_v6.py | 0ca12d3c183b5f5c | 308, 324 |
| code/plant_FIFTHS_v6.py | NOT IN code/ | 309, 324 |
| code/prod_FIFTHS_v6.py | 61be65f40255219a | 324 |
| code/prove_FIFTHS_v7.py | 18a85442a69d1b26 | 309, 310, 324 |
| code/t3_FIF_v8.py | NOT IN code/ | 311, 313, 324 |
| work_FIF/v3/reh3_l0b | a folder | 303 |
| work_FIF/v5/JOB7021.log | 4f79872896af998a | 301 |
| work_FIF/v5/card/CARD_FIFTHS_V6.draft1.md | b0a3434c2a7b1ed5 | 308 |
| work_FIF/v5/drive_l0b_FIFTHS_v6.py | 05f801a26b510c51 | 316, 324 |
| work_FIF/v5/plant_FIFTHS_v6.py | b4bd9e9b39c1ec50 | 309, 324 |
| work_FIF/v5/plants_r2 | a folder | 309 |
| work_FIF/v5/reh6_cache | a folder | 311 |
| work_FIF/v5/sb3 | a folder | 308 |
| work_FIF/v5/sb4 | a folder | 309 |
| work_FIF/v5/t3_FIF_v8.py | 1dff9f27e1457fa0 | 311, 324 |

Runner jobs part 5 names, and their logs:

| job | log | card lines |
|---|---|---|
| 7013 | orch1_20260817/runner/Q_HEAVY/logs/7013_judge_FIF_v5_tests.log; orch1_20260817/runner/Q_HEAVY/logs/7013_judge_FIF_v5_tests.status | 301, 318 |
| 7021 | orch1_20260817/runner/Q_BUILD/logs/7021_judge_FIF_v5_tests_e6.log; orch1_20260817/runner/Q_BUILD/logs/7021_judge_FIF_v5_tests_e6.status | 301, 309, 310, 311, 313, 314, 318 |


## 8. Interfaces: who reads FIFTHS, and how

| reader | what it reads | how | source |
|---|---|---|---|
| the UI | every name, per coin | u2_read.py 9e36daa49433e596 reads volat_l0b/<D> (by_coin/) | L0B_READERS_AUDIT_V1.md a2c7aea1c2de2448 line 32; UI_EVERY_METRIC_V1.md 10d26a8e60f7f1b8 (20 and 21 Jul: 44,245 of 44,245 producer and name pairs found) |

- registers/L0B_READERS_AUDIT_V1.md a2c7aea1c2de2448 lines naming FIFTHS: 9.
- An import row says which edition's code the reader loads; ARCH_A1_V1.md and registers/A1_EDITION_USE_V1.md 8cb0638a01931ed5 show what such a row can mean for the values (A1).
- The card's own readers: part 1, "Who reads it today" (section 1).
- No producer edition in force, driver or needs column reads FIFTHS (grep of the 59 rows of L0B_EDITIONS_V24, NAUTILUS included, 13:3xZ): no producer reads it today.
- The engine: no file ARC read records the engine reading FIFTHS's built files (as ARCH_A1_V1.md section 8).

## 9. Build and days

- Every build and rebuild goes through code/day_build_v32.py f531637918e240c6 on the editions register (registers/DAY_BUILD_HOWTO_V4.md 7548cdd613ea1a71). FIFTHS's driver: work_FIF/v5/drive_l0b_FIFTHS_v6.py 05f801a26b510c51, arguments '{D} {EMPTY}', packs style script, MEM 15,800 MB (V23 row FIFTHS).
- The editions of FIFTHS in code/:

| file | sha16 | written UTC | status |
|---|---|---|---|
| code/prod_FIFTHS_v1.py | 31aafb431c760541 | 2026-10-05T13:48:25Z | older |
| code/prod_FIFTHS_v2.py | b36ffe8537eb2500 | 2026-10-05T14:21:16Z | older |
| code/prod_FIFTHS_v3.py | c664460eaad91988 | 2026-10-05T17:42:43Z | older |
| code/prod_FIFTHS_v4.py | c2eaf099f2594264 | 2026-10-05T21:21:06Z | older |
| code/prod_FIFTHS_v5.py | e484e85af393bbcb | 2026-10-05T22:39:26Z | older |
| code/prod_FIFTHS_v6.py | 61be65f40255219a | 2026-10-05T22:56:42Z | in force (V23) |

- The days, from each day folder's parts/FIFTHS.manifest.tsv (read 2026-10-06T10:35:56Z on the finals of then, 20260720_r3 and 20260721_r5; read again 13:32Z on the finals of now, 20260720_r4 and 20260721_r6: the same; the finals of 12 to 19 Jul moved to <D>_r4 at 14:36 to 14:52Z, registers/FINAL_DAYS_LOG.tsv, jobs 8371 and 8378: no FIFTHS row in their MANIFEST nor in r3's, checked 15:4xZ; a final is the folder volat_l0b/<D> points to):

| day | folder | edition | rows | coins | FIFTHS.tsv.gz sha16 | t5_hash | verdict | written UTC | sealed |
|---|---|---|---|---|---|---|---|---|---|
| 20260706 | 20260706_r3 | not built | - | - | - | - | - | - | yes |
| 20260707 | 20260707_r3 | not built | - | - | - | - | - | - | yes |
| 20260708 | 20260708_r3 | not built | - | - | - | - | - | - | yes |
| 20260709 | 20260709_r3 | not built | - | - | - | - | - | - | yes |
| 20260710 | 20260710_r3 | not built | - | - | - | - | - | - | yes |
| 20260711 | 20260711_r3 | not built | - | - | - | - | - | - | yes |
| 20260712 | 20260712_r4 | not built | - | - | - | - | - | - | yes |
| 20260713 | 20260713_r4 | not built | - | - | - | - | - | - | yes |
| 20260714 | 20260714_r4 | not built | - | - | - | - | - | - | yes |
| 20260715 | 20260715_r4 | not built | - | - | - | - | - | - | yes |
| 20260716 | 20260716_r4 | not built | - | - | - | - | - | - | yes |
| 20260717 | 20260717_r4 | not built | - | - | - | - | - | - | yes |
| 20260718 | 20260718_r4 | not built | - | - | - | - | - | - | yes |
| 20260719 | 20260719_r4 | not built | - | - | - | - | - | - | yes |
| 20260720 | 20260720_r4 | prod_FIFTHS_v6.py | 1,101,148 | 51 | 659bd90034596b15 | 474c9e5f3711f5fe | NO_T5 | 2026-10-06T00:22:58Z | yes |
| 20260721 | 20260721_r6 | prod_FIFTHS_v6.py | 1,101,148 | 51 | 08a2a6b9f1b0c96c | c40d661d978ba16e | NO_T5 | 2026-10-06T00:38:10Z | yes |
| 20260722 | 20260722 | not built | - | - | - | - | - | - | no |
| 20260917 | 20260917 | not built | - | - | - | - | - | - | no |

- NO_T5: no test hash is recorded for that day; EQUAL: the day's hash equals the recorded T5 (UI_DATA_INTERFACE_V2 line 106).
- The finals now (registers/FINAL_DAYS_LOG.tsv 12:02:02Z and 12:04:22Z, jobs 8340 and 8343, code/day_build_v32.py f531637918e240c6): 20260720 -> 20260720_r4 and 20260721 -> 20260721_r6, each the final of 10:25Z (20260720_r3, 20260721_r5) with NAUTILUS added; r3 and r5 moved, sealed, to ${DATA_DRIVE}/volat_l0b_old/. Checked 13:32Z: the MANIFEST files differ only in the NAUTILUS row and the producer count; parts/FIFTHS.manifest.tsv and parts/FIFTHS.inputs.tsv are byte-equal to r3's and r5's; FIFTHS.tsv.gz re-hashed: 659bd90034596b15 (20 Jul), 08a2a6b9f1b0c96c (21 Jul). Both finals are sealed on L0B_EDITIONS_V24 c197804d5f8537d0 (SEAL_<D>.tsv).

## 10. FIFTHS's baseline rows (what the push check will read)

The rows FIFTHS gets in the s2 table of the unit testbed/value_audit/ARCHITECTURE.md (ARCH_A1_V1.md section 12, form A, ruled). Sealed UTC = the file's modification time (stat, UTC). The first row is this file; its sha16 is written in the unit table, as a file cannot hold its own hash.

| piece | path (from this folder) | sha16 | sealed UTC | test that proves it | receipt | does | use when | reads | writes | calls |
|---|---|---|---|---|---|---|---|---|---|---|
| FIFTHS architecture V1 | registers/ARCH_FIFTHS_V1.md | (in the unit table) | (when written) | the owner's ruling of the form (ARCH_A1_V1.md section 13, ruled 6 Oct 10:1xZ) | hb/ARC.txt, ARC PACKAGE DONE | FIFTHS's architecture: every name pattern to its card lines; inputs, outputs, edge cases, tests, readers, days | before reading or changing FIFTHS | the registers it names | - | - |
| FIFTHS card V6 | registers/CARD_FIFTHS_V6.md | 56d915c9cbf19b6f | 2026-10-05T23:05:55Z | T2 (edges_check_v14 --card) | card part 5 | FIFTHS's definition | before reading or changing FIFTHS | - | - | - |
| FIFTHS settings V5 | registers/SETTINGS_FIFTHS_V5.tsv | cecdbce965611519 | 2026-10-05T22:39:26Z | T1, T2 | card part 5 | the settings as data | read by code/prod_FIFTHS_v6.py | - | - | - |
| FIFTHS edges V6 | registers/EDGES_FIFTHS_V6.tsv | baf5ff3eebd009af | 2026-10-05T22:56:42Z | T2 | card part 5 | the 125 edge cases as data | T1 and T2 | - | - | - |
| FIFTHS oracle_FIFTHS_v1.py | code/oracle_FIFTHS_v1.py | 0540ce7522da2961 | 2026-10-05T13:48:25Z | - | - | oracle_FIFTHS_v1.py (the JUDGE lane FIF, 5 Oct 2026). PAPER F258. THE INDEPENDENT READING of registers/CARD_FIFTHS_V1.md | not named by the card in force or V23 | - | - | - |
| FIFTHS oracle_FIFTHS_v3.py | code/oracle_FIFTHS_v3.py | 489ed3a354ea26c7 | 2026-10-05T17:42:43Z | - | - | oracle_FIFTHS_v3.py (the JUDGE lane FIF, 5 Oct 2026 17:3xZ). PAPER F258. THE INDEPENDENT READING of registers/CARD_FIFTH | not named by the card in force or V23 | - | - | - |
| FIFTHS oracle_FIFTHS_v4.py | code/oracle_FIFTHS_v4.py | ebba8d493bced149 | 2026-10-05T21:21:06Z | - | - | oracle_FIFTHS_v4.py (the JUDGE lane FIF, 5 Oct 2026 21:2xZ). PAPER F258. EDITION 4 = oracle_FIFTHS_v3.py (489ed3a354ea26 | not named by the card in force or V23 | - | - | - |
| FIFTHS oracle_FIFTHS_v5.py | code/oracle_FIFTHS_v5.py | 6cf3ed7b359ec655 | 2026-10-05T22:39:26Z | - | - | oracle_FIFTHS_v5.py (the JUDGE lane FIF, 5 Oct 2026 22:1xZ). PAPER F258. EDITION 5 = oracle_FIFTHS_v4.py (ebba8d493bced1 | not named by the card in force or V23 | - | - | - |
| FIFTHS oracle_FIFTHS_v6.py | code/oracle_FIFTHS_v6.py | 0ca12d3c183b5f5c | 2026-10-05T22:56:42Z | named in card part 5 | card part 5, lines 308, 324 | oracle_FIFTHS_v6.py (the JUDGE lane FIF, 5 Oct 2026 22:5xZ). PAPER F258. EDITION 6 = oracle_FIFTHS_v5.py (6cf3ed7b359ec6 | the tests of card part 5 | - | - | - |
| FIFTHS plant_FIFTHS_v1.py | code/plant_FIFTHS_v1.py | f90098e001705748 | 2026-10-05T13:48:25Z | - | - | plant_FIFTHS_v1.py (the JUDGE lane FIF, 5 Oct 2026). PAPER F258. Plants one case of registers/EDGES_FIFTHS_V1.tsv as rea | not named by the card in force or V23 | - | - | - |
| FIFTHS plant_FIFTHS_v3.py | code/plant_FIFTHS_v3.py | aa5661d3c1ac5391 | 2026-10-05T17:42:43Z | - | - | plant_FIFTHS_v3.py (the JUDGE lane FIF, 5 Oct 2026 17:3xZ). PAPER F258. plant_FIFTHS_v1.py (f90098e001705748) for editio | not named by the card in force or V23 | - | - | - |
| FIFTHS prod_FIFTHS_v1.py | code/prod_FIFTHS_v1.py | 31aafb431c760541 | 2026-10-05T13:48:25Z | - | - | prod_FIFTHS_v1.py (the JUDGE lane FIF, 5 Oct 2026). PAPER F258. STEP 2 (build): THE FIFTHS PRODUCER, edition 1, from its | history; never for a new build | - | - | - |
| FIFTHS prod_FIFTHS_v2.py | code/prod_FIFTHS_v2.py | b36ffe8537eb2500 | 2026-10-05T14:21:16Z | - | - | prod_FIFTHS_v2.py (the JUDGE lane FIF, 5 Oct 2026 14:2xZ). PAPER F258. EDITION 2 = edition 1 (prod_FIFTHS_v1.py 31aafb43 | history; never for a new build | - | - | - |
| FIFTHS prod_FIFTHS_v3.py | code/prod_FIFTHS_v3.py | c664460eaad91988 | 2026-10-05T17:42:43Z | - | - | prod_FIFTHS_v3.py (the JUDGE lane FIF, 5 Oct 2026 17:2xZ). PAPER F258. EDITION 3 = edition 2 (prod_FIFTHS_v2.py b36ffe85 | history; never for a new build | - | - | - |
| FIFTHS prod_FIFTHS_v4.py | code/prod_FIFTHS_v4.py | c2eaf099f2594264 | 2026-10-05T21:21:06Z | - | - | prod_FIFTHS_v4.py (the JUDGE lane FIF, 5 Oct 2026 21:1xZ). PAPER F258. EDITION 4 = edition 3 (prod_FIFTHS_v3.py c664460e | history; never for a new build | - | - | - |
| FIFTHS prod_FIFTHS_v5.py | code/prod_FIFTHS_v5.py | e484e85af393bbcb | 2026-10-05T22:39:26Z | - | - | prod_FIFTHS_v5.py (the JUDGE lane FIF, 5 Oct 2026 22:1xZ). PAPER F258. EDITION 5 = edition 4 (prod_FIFTHS_v4.py c2eaf099 | history; never for a new build | - | - | - |
| FIFTHS prod_FIFTHS_v6.py | code/prod_FIFTHS_v6.py | 61be65f40255219a | 2026-10-05T22:56:42Z | T1 to T5 (card part 5) | card part 5, lines 301 to 324 | prod_FIFTHS_v6.py (the JUDGE lane FIF, 5 Oct 2026 22:5xZ). PAPER F258. EDITION 6 = edition 5 (prod_FIFTHS_v5.py e484e85a | the edition in force (L0B_EDITIONS_V23) | - | - | prod_LEVELS_v4, prod_stamper_v2 |
| FIFTHS prove_FIFTHS_v1.py | code/prove_FIFTHS_v1.py | c99964e88173650e | 2026-10-05T13:48:25Z | - | - | prove_FIFTHS_v1.py (the JUDGE lane FIF, 5 Oct 2026). PAPER F258. T1 and the breaks of registers/CARD_FIFTHS_V1.md: every | not named by the card in force or V23 | - | - | - |
| FIFTHS prove_FIFTHS_v2.py | code/prove_FIFTHS_v2.py | f8dc5309eade02d3 | 2026-10-05T14:21:16Z | - | - | prove_FIFTHS_v2.py (the JUDGE lane FIF, 5 Oct 2026 14:2xZ): prove_FIFTHS_v1.py for prod_FIFTHS_v2 (the cut rows named <M | not named by the card in force or V23 | - | - | - |
| FIFTHS prove_FIFTHS_v3.py | code/prove_FIFTHS_v3.py | 79c2b250623afb08 | 2026-10-05T17:42:43Z | - | - | prove_FIFTHS_v3.py (the JUDGE lane FIF, 5 Oct 2026 17:3xZ): prove_FIFTHS_v2.py (f8dc5309eade02d3) for prod_FIFTHS_v3 (th | not named by the card in force or V23 | - | - | - |
| FIFTHS prove_FIFTHS_v4.py | code/prove_FIFTHS_v4.py | d798a1683b396b4c | 2026-10-05T17:54:06Z | - | - | prove_FIFTHS_v4.py (the JUDGE lane FIF, 5 Oct 2026 17:5xZ): prove_FIFTHS_v3.py (79c2b250623afb08) with two fixes found b | not named by the card in force or V23 | - | - | - |
| FIFTHS prove_FIFTHS_v5.py | code/prove_FIFTHS_v5.py | 8d22824d7ae7ecdb | 2026-10-05T21:21:06Z | - | - | prove_FIFTHS_v5.py (the JUDGE lane FIF, 5 Oct 2026 21:3xZ): prove_FIFTHS_v4.py (d798a1683b396b4c) for prod_FIFTHS_v4 (re | not named by the card in force or V23 | - | - | - |
| FIFTHS prove_FIFTHS_v6.py | code/prove_FIFTHS_v6.py | 532dc1936876ec09 | 2026-10-05T22:39:26Z | - | - | prove_FIFTHS_v6.py (the JUDGE lane FIF, 5 Oct 2026 22:2xZ): prove_FIFTHS_v5.py (8d22824d7ae7ecdb) for prod_FIFTHS_v5 (re | not named by the card in force or V23 | - | - | - |
| FIFTHS prove_FIFTHS_v7.py | code/prove_FIFTHS_v7.py | 18a85442a69d1b26 | 2026-10-05T22:56:42Z | named in card part 5 | card part 5, lines 309, 310, 324 | prove_FIFTHS_v7.py (the JUDGE lane FIF, 5 Oct 2026 22:5xZ): prove_FIFTHS_v6.py (532dc1936876ec09) for prod_FIFTHS_v6 (re | the tests of card part 5 | - | - | - |

Not rows (outside the repo, on the WDBLACK drive; ARCH_A1_V1.md open choice 3 A): the driver work_FIF/v5/drive_l0b_FIFTHS_v6.py 05f801a26b510c51; work_FIF/v5/JOB7021.log 4f79872896af998a; work_FIF/v5/card/CARD_FIFTHS_V6.draft1.md b0a3434c2a7b1ed5; work_FIF/v5/plant_FIFTHS_v6.py b4bd9e9b39c1ec50; work_FIF/v5/t3_FIF_v8.py 1dff9f27e1457fa0.
The shared pieces it runs on get their rows in the unit's SHARED table: code/prod_stamper_v2.py; the checker code/edges_check_v14.py and the builder code/day_build_v32.py.

## 11. Every edition of FIFTHS (the baseline of 7 Oct 2026)

Generated 2026-10-07T19:17Z by work_JUDGE/docs/arch_baseline_v3.py 28c116384d02e97a from registers/PRODUCER_EDITIONS.tsv b8cfa057f77ef30c (its 179 rows) and code/. The same rows are in REGISTER.tsv (editions.*).

**In force:** row 83 (2026-10-07T09:59:07Z, INSTALL): prod_FIFTHS_v9.py b4c61906c4fe1017; driver ${DATA_DRIVE}/judge_scratch/work_CLK/drivers/drive_l0b_FIFTHS_v9.py 728c1d80ac01d307; card CARD_FIFTHS_V9.md f981b50dd1494954; status IN.

### 11a. Every installed row of FIFTHS, oldest first

| row | installed (UTC) | kind | edition | sha16 | driver | driver sha16 | card | status | the installer's pass record | the newest part of the row's note |
|---|---|---|---|---|---|---|---|---|---|---|
| 41 | 2026-10-07T00:39:53Z | SEED | prod_FIFTHS_v8.py | 5d2596e918184bb9 | drive_l0b_FIFTHS_v8.py | e19762c2ce246a45 | CARD_FIFTHS_V8.md | IN | SEED L0B_EDITIONS_E1_DRAFT_V8.tsv 176debbdb7a95b5a READY (E1R: Wed Oct 7 00:31:39 UTC 2026 E) | FIFTHS edition 8 (true fifths, the none value apart as grade 0, EMPTY_GRADE, rule 7b, the type rows; registers/CARD_FIFTHS_V8.md ad27f5287255e16b, ruled by the owner 6 Oct 2026 16:41Z, all 6 as recommended); needs the 33 producers only; built only inside the clean rebuild of 20 and 21 Jul (choice 4) ... |
| 83 | 2026-10-07T09:59:07Z | INSTALL | prod_FIFTHS_v9.py | b4c61906c4fe1017 | drive_l0b_FIFTHS_v9.py | 728c1d80ac01d307 | CARD_FIFTHS_V9.md | IN | INSTALL PASS FIFTHS prod_FIFTHS_v9.py b4c61906c4fe1017 jobs 8790; card CARD_FIFTHS_V9.md f981b50dd1494954 | FIFTHS edition 9 (CLK; CARD_FIFTHS_V9; ARCH_FIFTHS_V3): each sign its own fifths (12c, code/fifths_rule_v2.py 1057542b1307362f), the base on the metric's own clock (7b), no none value for FIFTHS_NONE_V1 ac919f485af5ca18 (6d, F06; 74 names; the list may grow before the install), fifths NO for FIFTHS_ ... |

### 11b. Every code file of its edition family in code/ (installed or not)

| file | sha16 | installed in rows | the file's own first line |
|---|---|---|---|
| prod_FIFTHS_v1.py | 31aafb431c760541 | never | prod_FIFTHS_v1.py (the JUDGE lane FIF, 5 Oct 2026). PAPER F258. STEP 2 (build): THE FIFTHS PRODUCER, edition 1, from its card |
| prod_FIFTHS_v2.py | b36ffe8537eb2500 | never | prod_FIFTHS_v2.py (the JUDGE lane FIF, 5 Oct 2026 14:2xZ). PAPER F258. EDITION 2 = edition 1 (prod_FIFTHS_v1.py 31aafb431c760541, |
| prod_FIFTHS_v3.py | c664460eaad91988 | never | prod_FIFTHS_v3.py (the JUDGE lane FIF, 5 Oct 2026 17:2xZ). PAPER F258. EDITION 3 = edition 2 (prod_FIFTHS_v2.py b36ffe8537eb2500, |
| prod_FIFTHS_v4.py | c2eaf099f2594264 | never | prod_FIFTHS_v4.py (the JUDGE lane FIF, 5 Oct 2026 21:1xZ). PAPER F258. EDITION 4 = edition 3 (prod_FIFTHS_v3.py c664460eaad91988, |
| prod_FIFTHS_v5.py | e484e85af393bbcb | never | prod_FIFTHS_v5.py (the JUDGE lane FIF, 5 Oct 2026 22:1xZ). PAPER F258. EDITION 5 = edition 4 (prod_FIFTHS_v4.py c2eaf099f2594264, |
| prod_FIFTHS_v6.py | 61be65f40255219a | never | prod_FIFTHS_v6.py (the JUDGE lane FIF, 5 Oct 2026 22:5xZ). PAPER F258. EDITION 6 = edition 5 (prod_FIFTHS_v5.py e484e85af393bbcb, |
| prod_FIFTHS_v7.py | 0cbc006e8556b8d4 | never | prod_FIFTHS_v7.py (the JUDGE lane FIF, 6 Oct 2026 10:5xZ). PAPER F258. EDITION 7 = edition 6 (prod_FIFTHS_v6.py 61be65f40255219a, |
| prod_FIFTHS_v8.py | 5d2596e918184bb9 | 41 | prod_FIFTHS_v8.py (the JUDGE lane FIF, 6 Oct 2026 16:3xZ, draft 2). PAPER F258. EDITION 8 = edition 7 (prod_FIFTHS_v7.py |
| prod_FIFTHS_v9.py | b4c61906c4fe1017 | 83 | prod_FIFTHS_v9.py (CLK for the JUDGE, 7 Oct 2026 07:1xZ, DRAFT; FOR CLK 06:46:57Z; work_JUDGE/review/FIFTHS_SENSE_REPORT_20260720_V2.md). |

A new edition of FIFTHS adds its row to PRODUCER_EDITIONS (the installer) and a new edition of this document whose section 0 names its sha16 (arch_check) and whose section 11 adds the row.
