# COIN_C5 coin_history: the architecture document (edition 3)

Edition 3 of this document (the JUDGE, 7 Oct 2026, PAPER F258) = ARCH_COIN_C5_V2.md e10d6b3045d7fae9 with ONLY section 11 added (every edition of COIN_C5, the owner 21:05 Berlin). Sections 0 to 10 are unchanged.

CLK for the JUDGE, 6 Oct 2026 22:5xZ, PAPER F258 (FOR ALL 21:41:50Z: an edition change carries ARCH_<P>_V<n+1>.md naming its sha16 in section 0). = registers/ARCH_COIN_C5_V1.md (ARC) with section 0 for the edition now in force; sections 1 on are V1's text as written (their card line numbers are CARD_COIN_C5_V4.md's).

## 0. In force (COIN_C5 code edition 4 = card edition 5: pid= on every position row, Y1 through the loader; installed by code/day_build_v37.py --install into registers/PRODUCER_EDITIONS.tsv)

| piece | file | sha16 |
|---|---|---|
| card (edition 5) | registers/CARD_COIN_C5_V5.md | b5a1a6b50b1753c9 |
| settings (unchanged) | registers/SETTINGS_COIN_C5_V1.tsv | b753fa5dd592d952 |
| producer (editions 2 and 3 written out whole, with the two changes) | code/prod_COIN_C5_v4.py | 2f0362c4fa52023c |
| edition before | code/prod_COIN_C5_v3.py | 749a9a927cc05f7d |
| Y1, read through | code/edition_loader_v1.py (EL.load('Y1')) | 175ef84d1e97c41a |
| day driver | work_CLK/drivers/drive_fid_COIN_C5_v4.py | 712de0fb7295411b |
| its prep (Y1 rows and fires of a day) | work_CLK/drivers/rows_Y1_v2.py | a786c04b3763c730 |
| the pass (THE CLOCK FAST PATH, RESTAMP rule pid) | jobs 8669 (20 Jul, work_CLK/fastpath/clock_recompute_v6.py 35e2b455f452dafe), 8627 (21 Jul, clock_recompute_v4.py b0e87e2a3241c2ac) | - |

THE POSITION ID FORM (card rule 22): every position row (P:<pid>, '<S>.positions_off') written with pid=<pid> after its flags, every engine fire row with fid=<fid> (rule 21); 20 Jul: 864 position rows, 21 Jul: 846.

ARCH_COIN_C5_V1.md's section 0, as it was:
> ## 0. In force (registers/L0B_EDITIONS_V23.tsv 1ebab7f340067d30, row COIN_C5)
>
> | piece | file | sha16 |
> |---|---|---|
> | card (edition 4, 253 lines) | registers/CARD_COIN_C5_V4.md | 645481b01c9bf574 |
> | settings | none named by V23 (the newest in registers/: SETTINGS_COIN_C5_V1.tsv) | b753fa5dd592d952 |
> | edge cases (48) | registers/EDGES_COIN_C5_V4.tsv | 20f8194e2665bdfb |
> | producer | code/prod_COIN_C5_v3.py | 749a9a927cc05f7d |
> | the list of its names (38) | registers/METRIC_CLOCK_FIFTHS_V2.tsv, lines 1183 to 1220 | f0d591017d6df718 |
> | day driver | work_FID/drive_fid_COIN_C5_v2.py | f1b1989dd8047b95 |
>
> Kind above, needs PREP_Y1V2_DM1,PREP_Y1V2_D, status IN, MEM 4,000 MB, 30 s on 20 Jul (V23 row COIN_C5: kind, needs, status, mem_mb, seconds_20jul).
>
> Edition history: card lines 8.

## 1. What it is (card part 1, lines 12 to 74)

| question | card lines |
|---|---|
| What it is | 14 to 15 |
| What it is used for | 16 to 17 |
| How to read it | 18 to 26 |
| Who reads it today, and by what rule | 27 to 34 |
| The five decisions | 35 to 44 |
| The settings | 45 to 69 |
| The scale and the limits | 70 to 74 |

## 2. The metrics: 38 names in the register, each pointed to its card lines

Every name follows the card's processing rules (part 3, lines 108 to 145). Columns, each from its file:
- register line: its row in registers/METRIC_CLOCK_FIFTHS_V2.tsv f0d591017d6df718 (kind, unit, scope, clock, fifths, purpose, sources);
- definition: the line of its setting in the card's settings table;
- purpose: the card's "What it is used for" line, then the other part 1 lines that name the setting ("S01 to S06" names each of them);
- named in parts 2 and 3: the lines that name the setting, and for a variant the lines that name its word (for example strict_off);
- edge cases: the cases of EDGES_COIN_C5_V4.tsv whose targets column names the setting; for a variant, the cases whose variants column states it (its code, for example V-COV for .coverage);
- clock ruled / built: the register's columns clock_needed and clock_today;
- old names: the setting row's old-names column (the old record's names; never a source of a value);
- built 21 Jul: the name is in the name list of volat_l0b/20260721 (20260721_r5), parts/COIN_C5.manifest.tsv.

| name | register line | definition: card line | purpose: card lines | named in parts 2 and 3: card lines | edge cases (count) | clock ruled / built | fifths | old names | built 21 Jul |
|---|---|---|---|---|---|---|---|---|---|
| S01 | 1183 | 49 | 16, 33, 39 | 87, 117, 118 | N1 N1a N1c N2 N4a N4b N4c N5a N5b N5c E1 E2 E3 E4 E5 E6 E7 E7a E8 E9 E10 E19 E20 E19a E24 E25 E26 E27 E27a E29 (30) | at a fire / at a fire | NO | c5_since_last_s, c5_since_last_s_f | yes |
| S01.positions_off | 1184 | 49 | 16, 33, 39 | 82, 87, 100, 106, 110, 117, 118, 132 | none (0) | at a fire / irregular | NO | - | yes |
| S02 | 1185 | 50 | 16, 33, 40 | 87, 117, 119 | N1c N2 N4a N5c E5 E7 E8 E26 E27 (9) | at a fire / at a fire | NO | c5_last_side | yes |
| S02.positions_off | 1186 | 50 | 16, 33, 40 | 82, 87, 100, 106, 110, 117, 119, 132 | none (0) | at a fire / irregular | NO | - | yes |
| S03 | 1187 | 51 | 16, 32, 33, 41, 71 | 87, 117, 121, 123, 142 | N1 N1a N1c N2 N8 N8a N8b N8c E1 E2 E3 E4 E11 E22 E23 E25 (16) | at a fire / at a fire | NO | c5_last_net_pp, c5_last_net_pp_f | yes |
| S03.positions_off | 1188 | 51 | 16, 32, 33, 41, 71 | 82, 87, 100, 106, 110, 117, 121, 123, 132, 142 | none (0) | at a fire / irregular | NO | - | yes |
| S04 | 1189 | 52 | 16, 33, 41, 71, 72, 73 | 87, 100, 117, 120, 122 | N1a N1b N1c N2 N8c E4 E11 E12 E13 E22 E23 E25 (12) | at a fire / at a fire | NO | c5_last_reached_06 | yes |
| S04.minute_rule_off | 1190 | 52 | 16, 33, 41, 71, 72, 73 | 87, 100, 117, 120, 122, 136 | E23 (1) | at a fire / at a fire | NO | - | yes |
| S04.positions_off | 1191 | 52 | 16, 33, 41, 71, 72, 73 | 82, 87, 100, 106, 110, 117, 120, 122, 132 | none (0) | at a fire / irregular | NO | - | yes |
| S05 | 1192 | 53 | 16, 33, 41, 73 | 87, 100, 117, 120, 122 | N1a N1b N2 N8c E11 E12 E13 E22 E23 (9) | at a fire / at a fire | NO | c5_last_stopped | yes |
| S05.minute_rule_off | 1193 | 53 | 16, 33, 41, 73 | 87, 100, 117, 120, 122, 136 | E23 (1) | at a fire / at a fire | NO | - | yes |
| S05.positions_off | 1194 | 53 | 16, 33, 41, 73 | 82, 87, 100, 106, 110, 117, 120, 122, 132 | none (0) | at a fire / irregular | NO | - | yes |
| S06 | 1195 | 54 | 16, 33, 41, 71 | 87, 117, 123, 126, 142 | N1c N2 N8 N8a N8b E1 E2 E3 E4 E11 E22 (11) | at a fire / at a fire | NO | c5_last_known | yes |
| S06.positions_off | 1196 | 54 | 16, 33, 41, 71 | 82, 87, 100, 106, 110, 117, 123, 126, 132, 142 | none (0) | at a fire / irregular | NO | - | yes |
| S07 | 1197 | 55 | 16, 33, 71 | 87, 117, 126, 142 | N1c N2 N8 N8a E1 E3 E11 E22 (8) | at a fire / at a fire | NO | c5_last_known_w | yes |
| S07.positions_off | 1198 | 55 | 16, 33, 71 | 82, 87, 100, 106, 110, 117, 126, 132, 142 | none (0) | at a fire / irregular | NO | - | yes |
| S08 | 1199 | 56 | 16, 33 | 87, 117, 124, 126 | N2 N4a E14 E28 (4) | at a fire / at a fire | NO | c5_last_truncated | yes |
| S08.positions_off | 1200 | 56 | 16, 33 | 82, 87, 100, 106, 110, 117, 124, 126, 132 | none (0) | at a fire / irregular | NO | - | yes |
| S09 | 1201 | 57 | 16, 33 | 87, 117, 126 | N2 N4a E14 E28 (4) | at a fire / at a fire | NO | c5_last_truncated_w | yes |
| S09.positions_off | 1202 | 57 | 16, 33 | 82, 87, 100, 106, 110, 117, 126, 132 | none (0) | at a fire / irregular | NO | - | yes |
| S10 | 1203 | 58 | 16, 33 | 87, 117, 125, 126 | N1a N1b N2 E11 E14 E15 E22 E28 (8) | at a fire / at a fire | NO | c5_last_ungraded | yes |
| S10.positions_off | 1204 | 58 | 16, 33 | 82, 87, 100, 106, 110, 117, 125, 126, 132 | none (0) | at a fire / irregular | NO | - | yes |
| S11 | 1205 | 59 | 16, 33 | 87, 117, 126 | N1a N2 E11 E14 E15 E22 E28 (7) | at a fire / at a fire | NO | c5_last_ungraded_w | yes |
| S11.positions_off | 1206 | 59 | 16, 33 | 82, 87, 100, 106, 110, 117, 126, 132 | none (0) | at a fire / irregular | NO | - | yes |
| S12 | 1207 | 60 | 14, 16, 33, 39, 45 | 82, 87, 110, 122, 127, 137 | N1 N1c N2 N4a N4b N4c N5a N5b E1 E2 E3 E4 E5 E6 E7 E7a E8 E9 E10 E24 E25 E26 E27 E27a E29 (25) | at a fire / at a fire | NO | c5_fires_today_n, c5_fires_today_n_f | yes |
| S12.positions_off | 1208 | 60 | 14, 16, 33, 39, 45 | 82, 87, 100, 106, 110, 122, 127, 132, 137 | none (0) | at a fire / irregular | NO | - | yes |
| S13 | 1209 | 61 | 16, 33, 39 | 87, 127 | N1c N2 N4a N4b N5a E1 E2 E3 E4 E5 E6 E7 E26 E27 (14) | at a fire / at a fire | NO | c5_fires_4h_n, c5_fires_4h_n_f | yes |
| S13.positions_off | 1210 | 61 | 16, 33, 39 | 82, 87, 100, 106, 110, 127, 132 | none (0) | at a fire / irregular | NO | - | yes |
| S14 | 1211 | 62 | 14, 16, 32, 33, 41, 45, 71 | 82, 87, 110, 122, 128, 137, 142 | N1 N1c N2 N4a N5a N5c N8 N8a E1 E2 E3 E4 E7 E16 E21 E21a E25 (17) | at a fire / at a fire | NO | c5_open_own_n, c5_open_own_n_f | yes |
| S14.positions_off | 1212 | 62 | 14, 16, 32, 33, 41, 45, 71 | 82, 87, 100, 106, 110, 122, 128, 132, 137, 142 | none (0) | at a fire / irregular | NO | - | yes |
| S15 | 1213 | 63 | 16, 33, 41, 45, 71 | 87, 128, 142 | N1c N2 N4a N4b N4c N5a N8 N8a E1 E2 E3 E4 E16 E17 E21 E21a (16) | at a fire / at a fire | NO | c5_res_own_n, c5_res_own_n_f | yes |
| S15.positions_off | 1214 | 63 | 16, 33, 41, 45, 71 | 82, 87, 100, 106, 110, 128, 132, 142 | none (0) | at a fire / irregular | NO | - | yes |
| S16 | 1215 | 64 | 14, 16, 33, 41, 45, 71 | 82, 87, 110, 121, 128, 137, 142 | N1c N2 N4b N8 N8a E1 E3 E4 E16 E17 E18 E21 E21a (13) | at a fire / at a fire | NO | c5_res_own_net_pp, c5_res_own_net_pp_f | yes |
| S16.positions_off | 1216 | 64 | 14, 16, 33, 41, 45, 71 | 82, 87, 100, 106, 110, 121, 128, 132, 137, 142 | none (0) | at a fire / irregular | NO | - | yes |
| S17 | 1217 | 65 | 16, 32, 33, 41, 71 | 87, 128, 142 | N1 N1c N2 N4b N5a N8 N8a E1 E3 E4 E16 E17 E18 E21 E21a (15) | at a fire / at a fire | NO | c5_res_own_win_share, c5_res_own_win_share_f | yes |
| S17.positions_off | 1218 | 65 | 16, 32, 33, 41, 71 | 82, 87, 100, 106, 110, 128, 132, 142 | none (0) | at a fire / irregular | NO | - | yes |
| S18 | 1219 | 66 | 16, 33 | 87, 127 | N1a N1b N1c N2 E14 E15 E28 (7) | at a fire / at a fire | NO | c5_ungraded_own_n, c5_ungraded_own_n_f | yes |
| S18.positions_off | 1220 | 66 | 16, 33 | 82, 87, 100, 106, 110, 127, 132 | none (0) | at a fire / irregular | NO | - | yes |

Notes, each with its source:
- 38 of the 38 register names are built on 21 Jul.
- 18 names have a ruled clock other than the clock built today: S01.positions_off, S02.positions_off, S03.positions_off, S04.positions_off, S05.positions_off, S06.positions_off, S07.positions_off, S08.positions_off, S09.positions_off, S10.positions_off, S11.positions_off, S12.positions_off and 6 more (the table) (the register's column clock_why, on each name's row, says why).
- Fifths NO (register column fifths): 38 names: S01, S01.positions_off, S02, S02.positions_off, S03, S03.positions_off, S04, S04.minute_rule_off, S04.positions_off, S05, S05.minute_rule_off, S05.positions_off and 26 more (the table).
- Ruling 5 (DEFINITIONS_OWED_20261005.md bf5c67a0c8af4b52, ruled: keep 23, drop 48, as each row marks): no row of that file is this producer's.

## 3. Inputs (card part 2, lines 75 to 107)

- Part 2's headings: **Inputs** line 77; **Outputs.** line 87.
- Producers it needs in a day build (V23 column needs, read from their built parts): PREP_Y1V2_DM1,PREP_Y1V2_D.
- Producer code its edition names (grep of code/prod_COIN_C5_v3.py): prod_COIN_C5_v2 (NOT the edition in force: prod_COIN_C5_v3.py); prod_stamper_v2.
- Its driver work_FID/drive_fid_COIN_C5_v2.py (sha16 on disk f1b1989dd8047b95) names: prod_COIN_C5_v2 (NOT the edition in force: prod_COIN_C5_v3.py); prod_COIN_C5_v3 (the edition in force).
- Code of code/ it imports: l0b_fire_form_v1.py ddabd763d8519738, prod_COIN_C5_v2.py 2044fcbeac4acde3, prod_stamper_v2.py 3dbca3dc161f813a.
- The inputs of the 21 Jul final (volat_l0b/20260721 = 20260721_r5, parts/COIN_C5.inputs.tsv):

| kind | name | sha16 |
|---|---|---|
| job | 6881 | - |
| driver | drive_fid_COIN_C5_v2.py | f1b1989dd8047b95 |
| driver | day_build_v25.py | be9535529946ec83 |
| edition | prod_COIN_C5_v3.py | 749a9a927cc05f7d |
| settings | - | - |
| writer | l0b_write_v2.py | 42623d6e674bd988 |

## 4. Outputs (card part 2, lines 75 to 107)

- Part 2's output lines: **Outputs.** line 87.
- Files of a built day, in volat_l0b/<D> (the form: registers/UI_DATA_INTERFACE_V2.md d11555ed2dc665d1, section 2): COIN_C5.tsv.gz (header 'name coin as_of_us value known_at_us stale empty_reason flags'); parts/COIN_C5.manifest.tsv (edition, rows, names, coins, file sha16, t5_hash, verdict, the name list); parts/COIN_C5.inputs.tsv; by_coin/<COIN>.tsv.gz; MANIFEST_<D>.tsv and SEAL_<D>.tsv.
- Size, from parts/COIN_C5.manifest.tsv of each day folder: 3,164 rows, 38 names, 21 coins on 20260720; 2,846 rows, 38 names, 23 coins on 20260721; 6,222 rows, 38 names, 31 coins on 20260917.
- registers/UI_DATA_INTERFACE_V2.md lines naming COIN_C5: 178, 214, 265, 408, 418, 599, 600, 601.

## 5. How it is computed (card part 3, lines 108 to 145)

- Part 3's headings: **Source.** line 110; **Processing.** line 112; **Open choices** line 134.
- In the code: 1 lines marked '# M:' (1 different names) in code/prod_COIN_C5_v3.py (grep).
- Lines of the card holding the word OPEN: 14, 62, 100, 113, 114, 115, 120, 124, 125, 126, 128.

## 6. Edge cases (card part 4, lines 146 to 213; registers/EDGES_COIN_C5_V4.tsv 20f8194e2665bdfb)

- 48 cases in EDGES_COIN_C5_V4.tsv: 15 shared input cases (N ids) and 33 own cases (E ids).
- Part 4's headings: **Shared: the input cases of a producer built on others** line 150; **COIN_C5's own cases** line 170.
- Per name: section 2, column edge cases.
- The check: code/edges_check_v14.py e19171305bb52189 with --card (case ids E<n> or N<n>).

## 7. Tests (card part 5, lines 214 to 253)

The test rows of part 5 (the first cell, its line, and the card's words, quoted, cut at 200 characters):

| test | card line | the card says |
|---|---|---|
| T1 Edge cases | 218 | "each case of registers/EDGES_COIN_C5_V2.tsv planted as Y1 edition 2's rows and the fires (code/prove_COIN_C5_v2.py c5v2_plant: an engine fire's rows under the setting's name, a position's under '<S>.p" |
| T2 Two readings | 219 | "each case through the independent reading code/oracle_COIN_C5_v2.py (written from this card), checked by edges_check_v14.py --producer COIN_C5 --tag COIN_C5 --card ../registers/CARD_COIN_C5_V3.md --se" |
| Breaks | 220 | "one rule changed in memory, every case run again (one process, no pool): edition 2's five (rule 3 own at t_g <= t; rule 8 known before t + 60 s; rule 15 the 4 hours 14,399 s; rule 16 a net of 0 a win;" |
| T3 Real day | 221 | "20260917 (on the runner): Y1 edition 2's rows and fires of 16 and 17 Sep (rows_Y1v2_v1.py pickles, jobs 5964 and 5965), every setting, the minute rule beside and the positions beside at every fire of " |
| T4 Stamps and empties | 222 | "every row of the day through stamp_rows / the 8 stamps filled; empty never 0; known_at never after as_of" |
| T5 Same bytes | 223 | "day() twice on the rows and once with no inputs (Y1 edition 2 and the fires inside) / the same hash" |
| T6 Levels | 224 | "from T3 / the counts per list written into part 1" |
| T2 | 230 | "edges_check_v14.py (e19171305bb52189) --card --selftest with oracle_COIN_C5_v2.py e8002229e6a08afb, EDGES_COIN_C5_V2.tsv 1d0b30de005c4fc2, SETTINGS_COIN_C5_V1.tsv b753fa5dd592d952: the 8 planted fault" |
| T1 | 231 | "prove_COIN_C5_v2.py af492f614be5381c --t1 on prod_COIN_C5_v2.py 2044fcbeac4acde3 (on prod_Y1_v2.py 3f786fafa094e138): 47 cases PASS, in the workspace and in code/" |
| Breaks | 232 | "own_at_t (rule 3) 105 differences in 33 cases; known_minute (rule 8) 17 in 5; h4_14399 (rule 15) 2 in 2; zero_win (rule 16) 1 in 1; window_d (rule 3) 10 in 2; card_on_engine (rule 16) 5 in 2; lists_me" |
| T3 | 233 | "runner job 5992 (09:33:57Z to 09:39:08Z, 311 s, rc 0, peak RSS 11,856,756,736 bytes; log ${DATA_DRIVE}/judge_scratch/work_P2B/JOB5992.log): 20260917, 213 engine fires (the value) and 109 positions " |
| T4 | 234 | "6,222 rows stamped, 0 faults; the stamper refused 2 of 2 planted faults: PASS" |
| T5 | 235 | "day() on the rows twice: 08448f2409e46511 and 08448f2409e46511; day() with no inputs (Y1 edition 2 and the fires computed inside, 309.1 s): 08448f2409e46511: SAME, PASS" |
| T6 | 237 | "written into part 1" |
| T2 | 243 | "edges_check_v14 --producer COIN_C5 --tag COIN_C5 --card ../registers/CARD_COIN_C5_V4.md --selftest, job 6666 / in hb/FID.txt and the package return" |
| T1 | 244 | "work_FID/pair_fid_v4.py (4c3166c2f8672e38), job 6636: case E29 through prod_COIN_C5_v3 (P1 one fid per row, the planted fire's; P2 the two fires' rows equal but the fid; P3 the flags = join(the produc" |
| T3 20260917 | 246 | "job 6645 (the l0b driver of the edition before, this edition's rows, into a scratch root; work_FID/t3_fid_v4.py against the built file and the fire list read apart): F1 6222 rows equal but the flag, t" |
| T3 20260720 | 247 | "job 6646 (the l0b driver of the edition before, this edition's rows, into a scratch root; work_FID/t3_fid_v4.py against the built file and the fire list read apart): F1 3164 rows equal but the flag, t" |
| T4 20260917 | 248 | "job 6659 (work_FID/t4_fid_v1.py on the written day): every row through prod_stamper_v2 with this edition's producer files / 6222 rows stamped, 0 refused, 1962 without a fid: PASS" |
| T4 20260720 | 249 | "job 6659 (work_FID/t4_fid_v1.py on the written day): every row through prod_stamper_v2 with this edition's producer files / 3164 rows stamped, 0 refused, 864 without a fid: PASS" |
| T5 20260917 | 250 | "day() hash in job 6645, against the recorded T5 / 08448f2409e46511 EQUAL (recorded 08448f2409e46511); the written text f862bf893f6c6854 (the rebuild must give the same text)" |
| T5 20260720 | 251 | "day() hash in job 6646, against the recorded T5 / e5e9800d2a575867 NO_T5 (recorded None); the written text 5aae70b57b116987 (the rebuild must give the same text)" |

Files part 5 names, with their sha16 on disk today:

| file | sha16 | card lines |
|---|---|---|
| code/edges_check_v14.py | e19171305bb52189 | 219, 230 |
| code/oracle_COIN_C5_v2.py | e8002229e6a08afb | 219, 230 |
| code/pair_fid_v4.py | NOT IN code/ | 244 |
| code/prod_COIN_C5_v2.py | 2044fcbeac4acde3 | 231 |
| code/prod_Y1_v2.py | 3f786fafa094e138 | 231 |
| code/prove_COIN_C5_v2.py | af492f614be5381c | 218, 231 |
| code/rows_Y1v2_v1.py | NOT IN code/ | 221 |
| code/t3_fid_v4.py | NOT IN code/ | 246, 247 |
| code/t4_fid_v1.py | NOT IN code/ | 248, 249 |
| work_FID/pair_fid_v4.py | 4c3166c2f8672e38 | 244 |
| work_FID/t3_fid_v4.py | c2a7c0c58c341f06 | 246, 247 |
| work_FID/t4_fid_v1.py | b32c2f67d5eafa11 | 248, 249 |
| work_P2B/JOB5992.log | 314a6a0e2ca9701b | 233 |

Runner jobs part 5 names, and their logs:

| job | log | card lines |
|---|---|---|
| 5964 | orch1_20260817/runner/Q_FAST/logs/5964_judge_P2B_Y1v2rows_20260916.log; orch1_20260817/runner/Q_FAST/logs/5964_judge_P2B_Y1v2rows_20260916.status | 221, 236 |
| 5965 | orch1_20260817/runner/Q_HEAVY/logs/5965_judge_P2B_Y1v2rows_20260917.status; orch1_20260817/runner/Q_HEAVY/logs/5965_judge_P2B_Y1v2rows_20260917.log | 221, 236 |
| 5966 | orch1_20260817/runner/Q_V1/logs/5966_judge_P2B_Y1v2rows_20260719.status; orch1_20260817/runner/Q_V1/logs/5966_judge_P2B_Y1v2rows_20260719.log | 236 |
| 5967 | orch1_20260817/runner/Q_V2/logs/5967_judge_P2B_Y1v2rows_20260720.log; orch1_20260817/runner/Q_V2/logs/5967_judge_P2B_Y1v2rows_20260720.status | 236 |
| 5992 | orch1_20260817/runner/Q_V2/logs/5992_judge_P2B_C5v2_t3.log; orch1_20260817/runner/Q_V2/logs/5992_judge_P2B_C5v2_t3.status | 233 |
| 6636 | orch1_20260817/runner/Q_V3/logs/6636_judge_FID_t1_pairs.status; orch1_20260817/runner/Q_V3/logs/6636_judge_FID_t1_pairs.log | 244, 245 |
| 6645 | orch1_20260817/runner/Q_V1/logs/6645_judge_FID_t3_COIN_C5_20260917.status; orch1_20260817/runner/Q_V1/logs/6645_judge_FID_t3_COIN_C5_20260917.log | 246, 250 |
| 6646 | orch1_20260817/runner/Q_V3/logs/6646_judge_FID_t3_COIN_C5_20260720.status; orch1_20260817/runner/Q_V3/logs/6646_judge_FID_t3_COIN_C5_20260720.log | 247, 251 |
| 6659 | orch1_20260817/runner/Q_BUILD/logs/6659_judge_FID_t3tp_t4.status; orch1_20260817/runner/Q_BUILD/logs/6659_judge_FID_t3tp_t4.log | 248, 249 |
| 6666 | orch1_20260817/runner/Q_HEAVY/logs/6666_judge_FID_t2_cards.status; orch1_20260817/runner/Q_HEAVY/logs/6666_judge_FID_t2_cards.log | 243 |

Heartbeat lines named: hb/FID.txt.

## 8. Interfaces: who reads COIN_C5, and how

| reader | what it reads | how | source |
|---|---|---|---|
| PREP_TC4 (prod_TRUTH_COPIES_v2.py) | the code of prod_COIN_C5_v2 (an import) | prod_TRUTH_COPIES_v2.py imports prod_COIN_C5_v2: NOT the edition in force (prod_COIN_C5_v3.py); which of its functions it calls is not checked here |  grep of prod_TRUTH_COPIES_v2.py |
| PREP_TC4 (prod_TRUTH_COPIES_v2.py) | the code of prod_COIN_C5_v2 (an import) | t3_TC_v3.py imports prod_COIN_C5_v2: NOT the edition in force (prod_COIN_C5_v3.py); which of its functions it calls is not checked here |  grep of t3_TC_v3.py |
| the UI | every name, per coin | u2_read.py 9e36daa49433e596 reads volat_l0b/<D> (by_coin/) | L0B_READERS_AUDIT_V1.md a2c7aea1c2de2448 line 32; UI_EVERY_METRIC_V1.md 10d26a8e60f7f1b8 (20 and 21 Jul: 44,245 of 44,245 producer and name pairs found) |

- Name only, no import line (a docstring, a comment or a string; nothing read through it): the edition or driver of PREP_Y1V2_D, PREP_Y1V2_DM1 names prod_COIN_C5_v2.
- registers/L0B_READERS_AUDIT_V1.md a2c7aea1c2de2448 lines naming COIN_C5: -.
- An import row says which edition's code the reader loads; ARCH_A1_V1.md and registers/A1_EDITION_USE_V1.md 8cb0638a01931ed5 show what such a row can mean for the values (A1).
- The card's own readers: part 1, "Who reads it today" (section 1).
- The engine: no file ARC read records the engine reading COIN_C5's built files (as ARCH_A1_V1.md section 8).

## 9. Build and days

- Every build and rebuild goes through code/day_build_v32.py f531637918e240c6 on the editions register (registers/DAY_BUILD_HOWTO_V4.md 7548cdd613ea1a71). COIN_C5's driver: work_FID/drive_fid_COIN_C5_v2.py f1b1989dd8047b95, arguments '{D} - {PKL} -', packs style script, MEM 4,000 MB (V23 row COIN_C5).
- The editions of COIN_C5 in code/:

| file | sha16 | written UTC | status |
|---|---|---|---|
| code/prod_COIN_C5_v1.py | 413ce284788e36be | 2026-10-05T04:14:46Z | older |
| code/prod_COIN_C5_v2.py | 2044fcbeac4acde3 | 2026-10-05T09:31:05Z | older |
| code/prod_COIN_C5_v3.py | 749a9a927cc05f7d | 2026-10-05T13:22:14Z | in force (V23) |

- The days, from each day folder's parts/COIN_C5.manifest.tsv (read 2026-10-06T10:35:56Z; a final is the folder volat_l0b/<D> points to):

| day | folder | edition | rows | coins | COIN_C5.tsv.gz sha16 | t5_hash | verdict | written UTC | sealed |
|---|---|---|---|---|---|---|---|---|---|
| 20260706 | 20260706_r3 | not built | - | - | - | - | - | - | yes |
| 20260707 | 20260707_r3 | not built | - | - | - | - | - | - | yes |
| 20260708 | 20260708_r3 | not built | - | - | - | - | - | - | yes |
| 20260709 | 20260709_r3 | not built | - | - | - | - | - | - | yes |
| 20260710 | 20260710_r3 | not built | - | - | - | - | - | - | yes |
| 20260711 | 20260711_r3 | not built | - | - | - | - | - | - | yes |
| 20260712 | 20260712_r3 | not built | - | - | - | - | - | - | yes |
| 20260713 | 20260713_r3 | not built | - | - | - | - | - | - | yes |
| 20260714 | 20260714_r3 | not built | - | - | - | - | - | - | yes |
| 20260715 | 20260715_r3 | not built | - | - | - | - | - | - | yes |
| 20260716 | 20260716_r3 | not built | - | - | - | - | - | - | yes |
| 20260717 | 20260717_r3 | not built | - | - | - | - | - | - | yes |
| 20260718 | 20260718_r3 | not built | - | - | - | - | - | - | yes |
| 20260719 | 20260719_r3 | not built | - | - | - | - | - | - | yes |
| 20260720 | 20260720_r3 | prod_COIN_C5_v3.py | 3,164 | 21 | 8972123b2f55f103 | e5e9800d2a575867 | NO_T5 | 2026-10-05T14:34:45Z | yes |
| 20260721 | 20260721_r5 | prod_COIN_C5_v3.py | 2,846 | 23 | 5a3b659a8201c2a0 | 272e86d37f5093fd | NO_T5 | 2026-10-05T21:19:58Z | yes |
| 20260722 | 20260722 | not built | - | - | - | - | - | - | no |
| 20260917 | 20260917 | prod_COIN_C5_v3.py | 6,222 | 31 | 728d9187e1e4dbef | 08448f2409e46511 | EQUAL | 2026-10-05T14:32:25Z | no (no SEAL file) |

- NO_T5: no test hash is recorded for that day; EQUAL: the day's hash equals the recorded T5 (UI_DATA_INTERFACE_V2 line 106).

## 10. COIN_C5's baseline rows (what the push check will read)

The rows COIN_C5 gets in the s2 table of the unit testbed/value_audit/ARCHITECTURE.md (ARCH_A1_V1.md section 12, form A, ruled). Sealed UTC = the file's modification time (stat, UTC). The first row is this file; its sha16 is written in the unit table, as a file cannot hold its own hash.

| piece | path (from this folder) | sha16 | sealed UTC | test that proves it | receipt | does | use when | reads | writes | calls |
|---|---|---|---|---|---|---|---|---|---|---|
| COIN_C5 architecture V1 | registers/ARCH_COIN_C5_V1.md | (in the unit table) | (when written) | the owner's ruling of the form (ARCH_A1_V1.md section 13, ruled 6 Oct 10:1xZ) | hb/ARC.txt, ARC PACKAGE DONE | COIN_C5's architecture: every name to its card lines; inputs, outputs, edge cases, tests, readers, days | before reading or changing COIN_C5 | the registers it names | - | - |
| COIN_C5 card V4 | registers/CARD_COIN_C5_V4.md | 645481b01c9bf574 | 2026-10-05T14:23:49Z | T2 (edges_check_v14 --card) | card part 5 | COIN_C5's definition, five parts | before reading or changing COIN_C5 | - | - | - |
| COIN_C5 settings V1 | registers/SETTINGS_COIN_C5_V1.tsv | b753fa5dd592d952 | 2026-10-05T04:06:36Z | T1, T2 | card part 5 | the settings as data | read by the tests | - | - | - |
| COIN_C5 edges V4 | registers/EDGES_COIN_C5_V4.tsv | 20f8194e2665bdfb | 2026-10-05T13:49:00Z | T2 | card part 5 | the 48 edge cases as data | T1 and T2 | - | - | - |
| COIN_C5 oracle_COIN_C5_v1.py | code/oracle_COIN_C5_v1.py | 3907addb201a7592 | 2026-10-05T04:11:06Z | - | - | oracle_COIN_C5_v1.py (the JUDGE lane, agent CO2b, 5 Oct 2026). PAPER F258. STEP 3 (test): THE INDEPENDENT READING OF COI | not named by the card in force or V23 | - | - | - |
| COIN_C5 oracle_COIN_C5_v2.py | code/oracle_COIN_C5_v2.py | e8002229e6a08afb | 2026-10-05T09:31:05Z | named in card part 5 | card part 5, lines 219, 230 | oracle_COIN_C5_v2.py (the JUDGE lane P2B, 5 Oct 2026). PAPER F258. EDITION 2 = oracle_COIN_C5_v1.py (3907addb201a7592) r | the tests of card part 5 | - | - | - |
| COIN_C5 prod_COIN_C5_v1.py | code/prod_COIN_C5_v1.py | 413ce284788e36be | 2026-10-05T04:14:46Z | - | - | prod_COIN_C5_v1.py (the JUDGE lane, agent CO2b, 5 Oct 2026). PAPER F258. STEP 2 (build): THE PRODUCER OF COIN_C5 coin_hi | history; never for a new build | - | - | - |
| COIN_C5 prod_COIN_C5_v2.py | code/prod_COIN_C5_v2.py | 2044fcbeac4acde3 | 2026-10-05T09:31:05Z | - | - | prod_COIN_C5_v2.py (the JUDGE lane P2B, 5 Oct 2026). PAPER F258. EDITION 2 = prod_COIN_C5_v1.py (413ce284788e36be) on th | history; never for a new build | - | - | - |
| COIN_C5 prod_COIN_C5_v3.py | code/prod_COIN_C5_v3.py | 749a9a927cc05f7d | 2026-10-05T13:22:14Z | T1 to T5 (card part 5) | card part 5, lines 214 on | prod_COIN_C5_v3.py (FID, the JUDGE lane, 5 Oct 2026). PAPER F258. EDITION 3 = edition 2 (prod_COIN_C5_v2.py 2044fcbeac4a | the edition in force (L0B_EDITIONS_V23) | - | - | l0b_fire_form_v1, prod_COIN_C5_v2, prod_stamper_v2 |
| COIN_C5 prove_COIN_C5_v1.py | code/prove_COIN_C5_v1.py | 290e66cbb2b90b25 | 2026-10-05T04:16:26Z | - | - | prove_COIN_C5_v1.py (the JUDGE lane, agent CO2b, 5 Oct 2026). PAPER F258. STEP 3 (test) OF COIN_C5 coin_history, in the  | not named by the card in force or V23 | - | - | - |
| COIN_C5 prove_COIN_C5_v2.py | code/prove_COIN_C5_v2.py | af492f614be5381c | 2026-10-05T09:31:05Z | named in card part 5 | card part 5, lines 218, 231 | prove_COIN_C5_v2.py (the JUDGE lane P2B, 5 Oct 2026). PAPER F258. EDITION 2 = prove_COIN_C5_v1.py (290e66cbb2b90b25) for | the tests of card part 5 | - | - | - |

Not rows (outside the repo, on the WDBLACK drive; ARCH_A1_V1.md open choice 3 A): the driver work_FID/drive_fid_COIN_C5_v2.py f1b1989dd8047b95; work_FID/pair_fid_v4.py 4c3166c2f8672e38; work_FID/t3_fid_v4.py c2a7c0c58c341f06; work_FID/t4_fid_v1.py b32c2f67d5eafa11; work_P2B/JOB5992.log 314a6a0e2ca9701b.
The shared pieces it runs on get their rows in the unit's SHARED table: code/l0b_fire_form_v1.py, code/prod_stamper_v2.py; the checker code/edges_check_v14.py and the builder code/day_build_v32.py.

## 11. Every edition of COIN_C5 (the baseline of 7 Oct 2026)

Generated 2026-10-07T19:17Z by work_JUDGE/docs/arch_baseline_v3.py 28c116384d02e97a from registers/PRODUCER_EDITIONS.tsv b8cfa057f77ef30c (its 179 rows) and code/. The same rows are in REGISTER.tsv (editions.*).

**In force:** row 62 (2026-10-07T00:39:53Z, SEED): prod_COIN_C5_v4.py 2f0362c4fa52023c; driver ${DATA_DRIVE}/judge_scratch/work_CLK/drivers/drive_fid_COIN_C5_v4.py 712de0fb7295411b; card CARD_COIN_C5_V5.md b5a1a6b50b1753c9; status IN.

### 11a. Every installed row of COIN_C5, oldest first

| row | installed (UTC) | kind | edition | sha16 | driver | driver sha16 | card | status | the installer's pass record | the newest part of the row's note |
|---|---|---|---|---|---|---|---|---|---|---|
| 62 | 2026-10-07T00:39:53Z | SEED | prod_COIN_C5_v4.py | 2f0362c4fa52023c | drive_fid_COIN_C5_v4.py | 712de0fb7295411b | CARD_COIN_C5_V5.md | IN | SEED L0B_EDITIONS_E1_DRAFT_V8.tsv 176debbdb7a95b5a READY (E1R: Wed Oct 7 00:31:39 UTC 2026 E) | V8: FID's driver in place: '-' = NO_T5 (day() twice); Y1 edition 2 rows of D-1 and D from the prep pickles |

### 11b. Every code file of its edition family in code/ (installed or not)

| file | sha16 | installed in rows | the file's own first line |
|---|---|---|---|
| prod_COIN_C5_v1.py | 413ce284788e36be | never | prod_COIN_C5_v1.py (the JUDGE lane, agent CO2b, 5 Oct 2026). PAPER F258. STEP 2 (build): THE PRODUCER OF COIN_C5 coin_history, |
| prod_COIN_C5_v2.py | 2044fcbeac4acde3 | never | prod_COIN_C5_v2.py (the JUDGE lane P2B, 5 Oct 2026). PAPER F258. EDITION 2 = prod_COIN_C5_v1.py (413ce284788e36be) on the owner's |
| prod_COIN_C5_v3.py | 749a9a927cc05f7d | never | prod_COIN_C5_v3.py (FID, the JUDGE lane, 5 Oct 2026). PAPER F258. EDITION 3 = edition 2 (prod_COIN_C5_v2.py 2044fcbeac4acde3, imported |
| prod_COIN_C5_v4.py | 2f0362c4fa52023c | 62 | prod_COIN_C5_v4.py (CLK for the JUDGE, 6 Oct 2026 22:0xZ, board cf). PAPER F258. EDITION 4 = edition 3 (prod_COIN_C5_v3.py 749a9a927cc05f7d: |

A new edition of COIN_C5 adds its row to PRODUCER_EDITIONS (the installer) and a new edition of this document whose section 0 names its sha16 (arch_check) and whose section 11 adds the row.
