# TRUTH_MINUTE: the architecture document (edition 5)

Edition 4 of this document (the JUDGE, 7 Oct 2026, PAPER F258) = ARCH_TRUTH_MINUTE_V3.md e361a5adc051f2df with ONLY section 11 added (every edition of TRUTH_MINUTE, the owner 21:05 Berlin). Sections 0 to 10 are unchanged.

Edition 5 of this document (the JUDGE, 7 Oct 2026 19:5xZ) = ARCH_TRUTH_MINUTE_V4.md f4d2d278631b45a2 with ONLY this line in section 0: the edition in force from its install is **prod_TRUTH_MINUTE_v5.py fb86f95308d824c9** (rule 17c, one mark one row: a tie of two rows of one name and side on one 5 s mark moves the later one to the next free mark, later never earlier; card registers/CARD_TRUTH_MINUTE_V6.md; driver work_JUDGE/tm5/drive_l0b_TRUTH_MINUTE_v5_day.py 4200afc7d4d3ecb0; tests job 9457). Section 11 lists the rows up to the install; its row is the next of PRODUCER_EDITIONS.

CLK for the JUDGE, 7 Oct 2026 06:5xZ, PAPER F258 (FOR CLK 06:09:26Z and 06:41:09Z; FOR ALL 21:41:50Z: an edition change carries ARCH_<P>_V<n+1>.md naming its sha16 in section 0). = registers/ARCH_TRUTH_MINUTE_V2.md ecb4554e0b188a82 with section 0 for the edition now in force; sections 1 on are V2's as written.

## 0. In force (TRUTH_MINUTE code edition 4 = card edition 5: rule 17b, a shifted row never on a minute end; installed by the JUDGE through code/day_build --install into registers/PRODUCER_EDITIONS.tsv)

| piece | file | sha16 |
|---|---|---|
| card (edition 5) | registers/CARD_TRUTH_MINUTE_V5.md | in its install row |
| settings (unchanged) | registers/SETTINGS_TRUTH_MINUTE_V1.tsv | e409c7628f8ea8db |
| producer | code/prod_TRUTH_MINUTE_v4.py | cee47992d4dc6104 |
| edition before (every row but the 80 minute-end AT rows of 20 Jul unchanged) | code/prod_TRUTH_MINUTE_v3.py | 058287afe48c8795 |
| TRUTH_GRADE (and, in the driver, TRUTH_PATH), read through | code/edition_loader_v1.py | 175ef84d1e97c41a |
| day driver | work_CLK/drivers/drive_l0b_TRUTH_MINUTE_v4_day.py | 4f63aaf28ff39430 |
| the pass (T1 to T5, 20 Jul as T3) | job 8742; work_CLK/tm4/tm4_test_v4.py | f0405687c794b5d3 |

RULE 17b: rule 17 writes a row off the 5 s grid at the first mark at or after kv with AT:<kv>; when that mark is a minute end (the next minute's own row of the name sits there) the row goes to the next mark (+5 s). 20 Jul: 80 rows, 72 had shared a key with the minute row (day check B5 72, A3 16); after: 0.

ARCH_TRUTH_MINUTE_V2.md's section 0, as it was:
>
> | piece | file | sha16 |
> |---|---|---|
> | card (edition 4) | registers/CARD_TRUTH_MINUTE_V4.md | 3126b449cb0ef053 |
> | settings (unchanged) | registers/SETTINGS_TRUTH_MINUTE_V1.tsv | e409c7628f8ea8db |
> | producer | code/prod_TRUTH_MINUTE_v3.py | 058287afe48c8795 |
> | edition before (every row but the moved ones unchanged) | code/prod_TRUTH_MINUTE_v2.py | 513ca37b0ff486d8 |
> | TRUTH_GRADE (and, in the driver, TRUTH_PATH), read through | code/edition_loader_v1.py | 175ef84d1e97c41a |
> | day driver | work_CLK/drivers/drive_l0b_TRUTH_MINUTE_v3b_day.py | 3fd3b6e315916130 |
> | the pass (THE CLOCK FAST PATH, RESTAMP rule at) | jobs 8661 (20 Jul), 8662 (21 Jul); work_CLK/fastpath/clock_recompute_v4.py | b0e87e2a3241c2ac |
>
> THE ONE CLOCK (card rule 17): a row off the 5 s grid (S01 to S08, LONG and SHORT: a share or class whose as_of is its latest verdict's known_at) is written at the first 5 s mark at or after it, its moment kept as AT:<kv>; 20 Jul: 472 rows moved, 21 Jul: 568, every other row unchanged.
>
> ARCH_TRUTH_MINUTE_V1.md's section 0, as it was:
> > ## 0. In force (registers/L0B_EDITIONS_V23.tsv 1ebab7f340067d30, row TRUTH_MINUTE)
> >
> > | piece | file | sha16 |
> > |---|---|---|
> > | card (edition 3, 181 lines) | registers/CARD_TRUTH_MINUTE_V3.md | 8b803499e59466ce |
> > | settings | none named by V23 (the newest in registers/: SETTINGS_TRUTH_MINUTE_V1.tsv) | e409c7628f8ea8db |
> > | edge cases (40) | registers/EDGES_TRUTH_MINUTE_V1.tsv | c7b62f84747d8a04 |
> > | producer | code/prod_TRUTH_MINUTE_v2.py | 513ca37b0ff486d8 |
> > | the list of its names (30) | registers/METRIC_CLOCK_FIFTHS_V2.tsv, lines 10219 to 10248 | f0d591017d6df718 |
> > | day driver | work_B20/drive_l0b_TRUTH_MINUTE_day.py | c586137395cf7198 |
> >
> > Kind above, needs -, status IN, MEM 15,100 MB, 180 s on 20 Jul (V23 row TRUTH_MINUTE: kind, needs, status, mem_mb, seconds_20jul).
> >
> > Edition history: card lines 3, 5.

## 1. What it is (card part 1, lines 9 to 55)

| question | card lines |
|---|---|
| What it is | 11 to 12 |
| What it is used for | 13 to 14 |
| How to read it | 15 to 20 |
| Who reads it today, and by what rule | 21 to 29 |
| The five decisions | 30 to 31 |
| The settings | 32 to 53 |
| The scale and the limits | 54 to 55 |

## 2. The metrics: 30 names in the register, each pointed to its card lines

Every name follows the card's processing rules (part 3, lines 74 to 103). Columns, each from its file:
- register line: its row in registers/METRIC_CLOCK_FIFTHS_V2.tsv f0d591017d6df718 (kind, unit, scope, clock, fifths, purpose, sources);
- definition: the line of its setting in the card's settings table;
- purpose: the card's "What it is used for" line, then the other part 1 lines that name the setting ("S01 to S06" names each of them);
- named in parts 2 and 3: the lines that name the setting, and for a variant the lines that name its word (for example strict_off);
- edge cases: the cases of EDGES_TRUTH_MINUTE_V1.tsv whose targets column names the setting; for a variant, the cases whose variants column states it (its code, for example V-COV for .coverage);
- clock ruled / built: the register's columns clock_needed and clock_today;
- old names: the setting row's old-names column (the old record's names; never a source of a value);
- built 21 Jul: the name is in the name list of volat_l0b/20260721 (20260721_r5), parts/TRUTH_MINUTE.manifest.tsv.

| name | register line | definition: card line | purpose: card lines | named in parts 2 and 3: card lines | edge cases (count) | clock ruled / built | fifths | old names | built 21 Jul |
|---|---|---|---|---|---|---|---|---|---|
| S01:LONG | 10219 | 36 | 13, 25, 26, 30 | 68, 83, 85, 86, 88, 89, 90, 93 | N1a N1b N1c N1d N2 N3a N3b N4a N4b N5a N5b N5c N8 E1 E2 E3 E5 E6 E7 E8 E10 E12 E14 E15 E16 E17 E18 E19 E20 E24 E25 (31) | AT_FIRE (the fire minutes, per side) / irregular | NO | fade_ENTER_share | yes |
| S01:SHORT | 10220 | 36 | 13, 25, 26, 30 | 68, 83, 85, 86, 88, 89, 90, 93 | N1a N1b N1c N1d N2 N3a N3b N4a N4b N5a N5b N5c N8 E1 E2 E3 E5 E6 E7 E8 E10 E12 E14 E15 E16 E17 E18 E19 E20 E24 E25 (31) | AT_FIRE (the fire minutes, per side) / irregular | NO | fade_ENTER_share | yes |
| S02:LONG | 10221 | 37 | 13, 25, 26, 30 | 68, 83, 85, 86, 88, 89, 90, 93 | E1 E2 E4 E5 E9 (5) | AT_FIRE (the fire minutes, per side) / irregular | NO | fade_WAIT_share | yes |
| S02:SHORT | 10222 | 37 | 13, 25, 26, 30 | 68, 83, 85, 86, 88, 89, 90, 93 | E1 E2 E4 E5 E9 (5) | AT_FIRE (the fire minutes, per side) / irregular | NO | fade_WAIT_share | yes |
| S03:LONG | 10223 | 38 | 13, 25, 26, 30 | 68, 83, 85, 86, 88, 89, 90, 93 | E1 E2 E3 E6 E11 (5) | AT_FIRE (the fire minutes, per side) / irregular | NO | fade_SKIP_share | yes |
| S03:SHORT | 10224 | 38 | 13, 25, 26, 30 | 68, 83, 85, 86, 88, 89, 90, 93 | E1 E2 E3 E6 E11 (5) | AT_FIRE (the fire minutes, per side) / irregular | NO | fade_SKIP_share | yes |
| S04:LONG | 10225 | 39 | 13, 25, 26, 30 | 68, 83, 86, 87, 88, 89, 90, 93 | N1a N1c N2 N4a N5b N5c E1 E2 E3 E4 E5 E6 E9 E10 E11 E12 E16 E18 E23 (19) | AT_FIRE (the fire minutes, per side) / irregular | NO | fade_class | yes |
| S04:SHORT | 10226 | 39 | 13, 25, 26, 30 | 68, 83, 86, 87, 88, 89, 90, 93 | N1a N1c N2 N4a N5b N5c E1 E2 E3 E4 E5 E6 E9 E10 E11 E12 E16 E18 E23 (19) | AT_FIRE (the fire minutes, per side) / irregular | NO | fade_class | yes |
| S05:LONG | 10227 | 40 | 13, 25, 26, 30 | 68, 83, 85, 86, 88, 89, 90, 93 | N1c E1 E3 E4 (4) | AT_FIRE (the fire minutes, per side) / irregular | NO | ride_ENTER_share | yes |
| S05:SHORT | 10228 | 40 | 13, 25, 26, 30 | 68, 83, 85, 86, 88, 89, 90, 93 | N1c E1 E3 E4 (4) | AT_FIRE (the fire minutes, per side) / irregular | NO | ride_ENTER_share | yes |
| S06:LONG | 10229 | 41 | 13, 25, 26, 30 | 68, 83, 85, 86, 88, 89, 90, 93 | E1 E3 E23 (3) | AT_FIRE (the fire minutes, per side) / irregular | NO | ride_WAIT_share | yes |
| S06:SHORT | 10230 | 41 | 13, 25, 26, 30 | 68, 83, 85, 86, 88, 89, 90, 93 | E1 E3 E23 (3) | AT_FIRE (the fire minutes, per side) / irregular | NO | ride_WAIT_share | yes |
| S07:LONG | 10231 | 42 | 13, 25, 26, 30 | 68, 83, 85, 86, 88, 89, 90, 93 | E1 E5 E15 E18 (4) | AT_FIRE (the fire minutes, per side) / irregular | NO | ride_SKIP_share | yes |
| S07:SHORT | 10232 | 42 | 13, 25, 26, 30 | 68, 83, 85, 86, 88, 89, 90, 93 | E1 E5 E15 E18 (4) | AT_FIRE (the fire minutes, per side) / irregular | NO | ride_SKIP_share | yes |
| S08:LONG | 10233 | 43 | 13, 25, 26, 30 | 68, 83, 86, 87, 88, 89, 90, 93 | N1d N2 E1 E2 E3 E4 E5 E11 E23 (9) | AT_FIRE (the fire minutes, per side) / irregular | NO | ride_class | yes |
| S08:SHORT | 10234 | 43 | 13, 25, 26, 30 | 68, 83, 86, 87, 88, 89, 90, 93 | N1d N2 E1 E2 E3 E4 E5 E11 E23 (9) | AT_FIRE (the fire minutes, per side) / irregular | NO | ride_class | yes |
| S09:LONG | 10235 | 44 | 13, 27 | 68, 82, 83, 88, 89, 90, 93, 99 | N1a N1b N1c N1d N2 N3a N3b N4a N4b N4c N4d N5a N8 E1 E2 E6 E7 E8 E9 E10 E11 E12 E13 E14 E15 E16 E18 E20 E22 E24 E25 (31) | AT_FIRE (the fire minutes, per side) / 60 s | NO | n_fires_all | yes |
| S09:SHORT | 10236 | 44 | 13, 27 | 68, 82, 83, 88, 89, 90, 93, 99 | N1a N1b N1c N1d N2 N3a N3b N4a N4b N4c N4d N5a N8 E1 E2 E6 E7 E8 E9 E10 E11 E12 E13 E14 E15 E16 E18 E20 E22 E24 E25 (31) | AT_FIRE (the fire minutes, per side) / 60 s | NO | n_fires_all | yes |
| S10:LONG | 10237 | 45 | 13, 27 | 68, 82, 83, 88, 89, 90, 93 | N2 E1 E2 E6 E12 E13 (6) | AT_FIRE (the fire minutes, per side) / 60 s | NO | n_coins_all | yes |
| S10:SHORT | 10238 | 45 | 13, 27 | 68, 82, 83, 88, 89, 90, 93 | N2 E1 E2 E6 E12 E13 (6) | AT_FIRE (the fire minutes, per side) / 60 s | NO | n_coins_all | yes |
| S11:LONG | 10239 | 46 | 13, 28 | 68, 82, 83, 88, 89, 90, 93, 99 | N1a N2 E1 E13 E14 E19 (6) | AT_FIRE (the fire minutes, per side) / 60 s | NO | n_offroster_all | yes |
| S11:SHORT | 10240 | 46 | 13, 28 | 68, 82, 83, 88, 89, 90, 93, 99 | N1a N2 E1 E13 E14 E19 (6) | AT_FIRE (the fire minutes, per side) / 60 s | NO | n_offroster_all | yes |
| S12:LONG | 10241 | 47 | 13, 28 | 91, 92 | E21 E22 (2) | AT_FIRE (the fire minutes, per side) / 60 s | NO | metrics_disagree | yes |
| S12:SHORT | 10242 | 47 | 13, 28 | 91, 92 | E21 E22 (2) | AT_FIRE (the fire minutes, per side) / 60 s | NO | metrics_disagree | yes |
| S13:LONG | 10243 | 48 | 13, 28 | 91, 92 | E21 (1) | AT_FIRE (the fire minutes, per side) / 60 s | NO | readings_disagree | yes |
| S13:SHORT | 10244 | 48 | 13, 28 | 91, 92 | E21 (1) | AT_FIRE (the fire minutes, per side) / 60 s | NO | readings_disagree | yes |
| S14:LONG | 10245 | 49 | 13, 28, 30 | 91, 92 | E21 (1) | AT_FIRE (the fire minutes, per side) / 60 s | NO | why | yes |
| S14:SHORT | 10246 | 49 | 13, 28, 30 | 91, 92 | E21 (1) | AT_FIRE (the fire minutes, per side) / 60 s | NO | why | yes |
| S15:LONG | 10247 | 50 | 13, 28, 30 | 91, 92 | E21 (1) | AT_FIRE (the fire minutes, per side) / 60 s | NO | drivers | yes |
| S15:SHORT | 10248 | 50 | 13, 28, 30 | 91, 92 | E21 (1) | AT_FIRE (the fire minutes, per side) / 60 s | NO | drivers | yes |

Notes, each with its source:
- 30 of the 30 register names are built on 21 Jul.
- 30 names have a ruled clock other than the clock built today: S01:LONG, S01:SHORT, S02:LONG, S02:SHORT, S03:LONG, S03:SHORT, S04:LONG, S04:SHORT, S05:LONG, S05:SHORT, S06:LONG, S06:SHORT and 18 more (the table) (the register's column clock_why, on each name's row, says why).
- Fifths NO (register column fifths): 30 names: S01:LONG, S01:SHORT, S02:LONG, S02:SHORT, S03:LONG, S03:SHORT, S04:LONG, S04:SHORT, S05:LONG, S05:SHORT, S06:LONG, S06:SHORT and 18 more (the table).
- Ruling 5 (DEFINITIONS_OWED_20261005.md bf5c67a0c8af4b52, ruled: keep 23, drop 48, as each row marks): section 5 "TRUTH_MINUTE: 4 numbers empty NOT_DEFINED (settings S12 to S15)": #46 "S12 metrics_disagree" dropped (card line 47, 92, setting S12); #47 "S13 readings_disagree" dropped (card line 48, 92, setting S13); #48 "S14 why" dropped (card line 16, 25, 30, 49, 92, setting S14); #49 "S15 drivers" dropped (card line 50, 92, setting S15).
- Ruling 6 wins over ruling 5 for S12 to S15: they stay as names, empty, with empty_reason NOT_DEFINED (OWNER_RULINGS_20261005_RULED_V1.md, ruling 6).

## 3. Inputs (card part 2, lines 56 to 73)

- Part 2's headings: **Inputs** line 58; **Outputs** line 66.
- Producers it needs in a day build (V23 column needs, read from their built parts): -.
- Producer code its edition names (grep of code/prod_TRUTH_MINUTE_v2.py): prod_TRUTH_GRADE_v1 (NOT the edition in force: prod_TRUTH_GRADE_v2.py); prod_stamper_v2.
- Its driver work_B20/drive_l0b_TRUTH_MINUTE_day.py (sha16 on disk c586137395cf7198) names: prod_TRUTH_GRADE_v1 (NOT the edition in force: prod_TRUTH_GRADE_v2.py); prod_TRUTH_MINUTE_v2 (the edition in force); prod_TRUTH_PATH_v1 (NOT the edition in force: prod_TRUTH_PATH_v2.py).
- Code of code/ it imports: paths_v1.py e76599a8904cc60c, prod_TRUTH_GRADE_v1.py 8051b7eb374a6493, prod_reader_fire_list_v1.py bd163d9fe632c1b3, prod_stamper_v2.py 3dbca3dc161f813a.
- Settings files its code names: SETTINGS_TRUTH_MINUTE_V1.tsv.
- The inputs of the 21 Jul final (volat_l0b/20260721 = 20260721_r5, parts/TRUTH_MINUTE.inputs.tsv):

| kind | name | sha16 |
|---|---|---|
| job | 6881 | - |
| driver | drive_l0b_TRUTH_MINUTE_day.py | c586137395cf7198 |
| driver | day_build_v25.py | be9535529946ec83 |
| edition | prod_TRUTH_MINUTE_v2.py | 513ca37b0ff486d8 |
| settings | - | - |
| writer | l0b_write_v2.py | 42623d6e674bd988 |

## 4. Outputs (card part 2, lines 56 to 73)

- Part 2's output lines: **Outputs** line 66.
- Files of a built day, in volat_l0b/<D> (the form: registers/UI_DATA_INTERFACE_V2.md d11555ed2dc665d1, section 2): TRUTH_MINUTE.tsv.gz (header 'name coin as_of_us value known_at_us stale empty_reason flags'); parts/TRUTH_MINUTE.manifest.tsv (edition, rows, names, coins, file sha16, t5_hash, verdict, the name list); parts/TRUTH_MINUTE.inputs.tsv; by_coin/<COIN>.tsv.gz; MANIFEST_<D>.tsv and SEAL_<D>.tsv.
- Size, from parts/TRUTH_MINUTE.manifest.tsv of each day folder: 43,200 rows, 30 names, 1 coins on 20260720, 20260721, 20260917.
- registers/UI_DATA_INTERFACE_V2.md lines naming TRUTH_MINUTE: 187, 214, 274, 409, 468, 626, 627, 628, 629.

## 5. How it is computed (card part 3, lines 74 to 103)

- Part 3's headings: **Source.** line 76; **Processing.** line 78; **Choices no record decides** line 96.
- In the code: 32 lines marked '# M:' (32 different names) in code/prod_TRUTH_MINUTE_v2.py (grep).
- Lines of the card holding the word OPEN: 69, 82, 85, 96, 97, 98, 99, 100, 101, 102.

## 6. Edge cases (card part 4, lines 104 to 157; registers/EDGES_TRUTH_MINUTE_V1.tsv c7b62f84747d8a04)

- 40 cases in EDGES_TRUTH_MINUTE_V1.tsv: 15 shared input cases (N ids) and 25 own cases (E ids).
- Part 4's headings: **TRUTH_MINUTE's own cases:** line 128.
- Per name: section 2, column edge cases.
- The check: code/edges_check_v14.py e19171305bb52189 with --card (case ids E<n> or N<n>).

## 7. Tests (card part 5, lines 158 to 181)

The test rows of part 5 (the first cell, its line, and the card's words, quoted, cut at 200 characters):

| test | card line | the card says |
|---|---|---|
| T1 Edge cases | 162 | "each case's fire rows and TRUTH_GRADE verdict rows built from its plant and handed to TRUTH_MINUTE (day() at m, or at() for read<s>): code/prove_TRUTH_MINUTE_v2.py, in one process / every setting the " |
| T2 Two readings | 163 | "each case through the independent reading (code/oracle_TRUTH_MINUTE_v1.py, written from this card only): edges_check_v14.py --card / it equals the hand answer" |
| T3 Real day | 164 | "20260917: every minute end and side of the engine EXHAUSTION list (213 fires, and the fires of 16 Sep's last minute), the verdicts from TRUTH_GRADE run on TRUTH_PATH's rows, against a recompute writte" |
| T4 Stamps and empties | 165 | "every value of T3 through stamp_rows / the 8 stamps filled; empty never 0; known_at never after as_of" |
| T5 Same bytes | 166 | "the day built twice / the same hash" |
| T6 Levels | 167 | "from T3 / the scale written into part 1 (the next edition)" |

Files part 5 names, with their sha16 on disk today:

| file | sha16 | card lines |
|---|---|---|
| code/edges_check_v14.py | e19171305bb52189 | 163, 172 |
| code/oracle_TRUTH_MINUTE_v1.py | 67eb895003f92342 | 163, 172 |
| code/prove_TRUTH_MINUTE_v1.py | d7c68fe484fc09d5 | 173 |
| code/prove_TRUTH_MINUTE_v2.py | fac983107075b917 | 162, 173 |
| code/t3_recompute_TM_v2.py | NOT IN code/ | 175 |
| code/t3_recompute_TM_v3.py | NOT IN code/ | 164, 179, 180 |
| work_TM/JOB5125.log | b6582426327b4a17 | 180 |
| work_TM/t3_recompute_TM_v3.py | 5f398fc498a28a8b | 164 |

Runner jobs part 5 names, and their logs:

| job | log | card lines |
|---|---|---|
| 5120 | orch1_20260817/runner/Q_BUILD/logs/5120_judge_TRUTH_MINUTE_t3.log; orch1_20260817/runner/Q_BUILD/logs/5120_judge_TRUTH_MINUTE_t3.status | 175 |
| 5125 | orch1_20260817/runner/Q_V3/logs/5125_judge_TRUTH_MINUTE_v2_t3.log; orch1_20260817/runner/Q_V3/logs/5125_judge_TRUTH_MINUTE_v2_t3.status | 180 |

## 8. Interfaces: who reads TRUTH_MINUTE, and how

| reader | what it reads | how | source |
|---|---|---|---|
| the UI | every name, per coin | u2_read.py 9e36daa49433e596 reads volat_l0b/<D> (by_coin/) | L0B_READERS_AUDIT_V1.md a2c7aea1c2de2448 line 32; UI_EVERY_METRIC_V1.md 10d26a8e60f7f1b8 (20 and 21 Jul: 44,245 of 44,245 producer and name pairs found) |

- registers/L0B_READERS_AUDIT_V1.md a2c7aea1c2de2448 lines naming TRUTH_MINUTE: -.
- An import row says which edition's code the reader loads; ARCH_A1_V1.md and registers/A1_EDITION_USE_V1.md 8cb0638a01931ed5 show what such a row can mean for the values (A1).
- The card's own readers: part 1, "Who reads it today" (section 1).
- No producer edition in force, driver or V23 needs column reads TRUTH_MINUTE: no producer reads it today.
- The engine: no file ARC read records the engine reading TRUTH_MINUTE's built files (as ARCH_A1_V1.md section 8).

## 9. Build and days

- Every build and rebuild goes through code/day_build_v32.py f531637918e240c6 on the editions register (registers/DAY_BUILD_HOWTO_V4.md 7548cdd613ea1a71). TRUTH_MINUTE's driver: work_B20/drive_l0b_TRUTH_MINUTE_day.py c586137395cf7198, arguments '{D} --run {J}', packs style script, MEM 15,100 MB (V23 row TRUTH_MINUTE).
- The editions of TRUTH_MINUTE in code/:

| file | sha16 | written UTC | status |
|---|---|---|---|
| code/prod_TRUTH_MINUTE_v1.py | d6df1ae468c028db | 2026-10-05T05:56:33Z | older |
| code/prod_TRUTH_MINUTE_v2.py | 513ca37b0ff486d8 | 2026-10-05T06:11:57Z | in force (V23) |

- The days, from each day folder's parts/TRUTH_MINUTE.manifest.tsv (read 2026-10-06T10:35:55Z; a final is the folder volat_l0b/<D> points to):

| day | folder | edition | rows | coins | TRUTH_MINUTE.tsv.gz sha16 | t5_hash | verdict | written UTC | sealed |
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
| 20260720 | 20260720_r3 | prod_TRUTH_MINUTE_v2.py | 43,200 | 1 | ee3f267aba2b7bda | 3de77dc08f145e88 | NO_T5 | 2026-10-05T11:20:53Z | yes |
| 20260721 | 20260721_r5 | prod_TRUTH_MINUTE_v2.py | 43,200 | 1 | c0d102213a439ed5 | df1c838584080b1f | NO_T5 | 2026-10-05T21:19:48Z | yes |
| 20260722 | 20260722 | not built | - | - | - | - | - | - | no |
| 20260917 | 20260917 | prod_TRUTH_MINUTE_v2.py | 43,200 | 1 | a383e05d97ff93b7 | 6da091515d30022f | EQUAL | 2026-10-05T07:31:34Z | no (no SEAL file) |

- NO_T5: no test hash is recorded for that day; EQUAL: the day's hash equals the recorded T5 (UI_DATA_INTERFACE_V2 line 106).

## 10. TRUTH_MINUTE's baseline rows (what the push check will read)

The rows TRUTH_MINUTE gets in the s2 table of the unit testbed/value_audit/ARCHITECTURE.md (ARCH_A1_V1.md section 12, form A, ruled). Sealed UTC = the file's modification time (stat, UTC). The first row is this file; its sha16 is written in the unit table, as a file cannot hold its own hash.

| piece | path (from this folder) | sha16 | sealed UTC | test that proves it | receipt | does | use when | reads | writes | calls |
|---|---|---|---|---|---|---|---|---|---|---|
| TRUTH_MINUTE architecture V1 | registers/ARCH_TRUTH_MINUTE_V1.md | (in the unit table) | (when written) | the owner's ruling of the form (ARCH_A1_V1.md section 13, ruled 6 Oct 10:1xZ) | hb/ARC.txt, ARC PACKAGE DONE | TRUTH_MINUTE's architecture: every name to its card lines; inputs, outputs, edge cases, tests, readers, days | before reading or changing TRUTH_MINUTE | the registers it names | - | - |
| TRUTH_MINUTE card V3 | registers/CARD_TRUTH_MINUTE_V3.md | 8b803499e59466ce | 2026-10-05T06:25:28Z | T2 (edges_check_v14 --card) | card part 5 | TRUTH_MINUTE's definition, five parts | before reading or changing TRUTH_MINUTE | - | - | - |
| TRUTH_MINUTE settings V1 | registers/SETTINGS_TRUTH_MINUTE_V1.tsv | e409c7628f8ea8db | 2026-10-05T05:46:00Z | T1, T2 | card part 5 | the settings as data | read by code/prod_TRUTH_MINUTE_v2.py | - | - | - |
| TRUTH_MINUTE edges V1 | registers/EDGES_TRUTH_MINUTE_V1.tsv | c7b62f84747d8a04 | 2026-10-05T05:47:12Z | T2 | card part 5 | the 40 edge cases as data | T1 and T2 | - | - | - |
| TRUTH_MINUTE oracle_TRUTH_MINUTE_v1.py | code/oracle_TRUTH_MINUTE_v1.py | 67eb895003f92342 | 2026-10-05T05:50:57Z | named in card part 5 | card part 5, lines 163, 172 | oracle_TRUTH_MINUTE_v1.py (the JUDGE lane, 5 Oct 2026). PAPER F258. THE INDEPENDENT READING OF TRUTH_MINUTE, written fro | the tests of card part 5 | - | - | - |
| TRUTH_MINUTE prod_TRUTH_MINUTE_v1.py | code/prod_TRUTH_MINUTE_v1.py | d6df1ae468c028db | 2026-10-05T05:56:33Z | - | - | prod_TRUTH_MINUTE_v1.py (the JUDGE lane, 5 Oct 2026). PAPER F258. STEP 2 (build): THE PRODUCER OF TRUTH_MINUTE, written  | history; never for a new build | - | - | - |
| TRUTH_MINUTE prod_TRUTH_MINUTE_v2.py | code/prod_TRUTH_MINUTE_v2.py | 513ca37b0ff486d8 | 2026-10-05T06:11:57Z | T1 to T5 (card part 5) | card part 5, lines 158 on | prod_TRUTH_MINUTE_v2.py (the JUDGE lane, 5 Oct 2026). PAPER F258. EDITION 2 = v1 (d6df1ae468c028db) with the normal gap  | the edition in force (L0B_EDITIONS_V23) | - | - | paths_v1, prod_TRUTH_GRADE_v1, prod_reader_fire_list_v1, prod_stamper_v2 |
| TRUTH_MINUTE prove_TRUTH_MINUTE_v1.py | code/prove_TRUTH_MINUTE_v1.py | d7c68fe484fc09d5 | 2026-10-05T05:56:33Z | named in card part 5 | card part 5, lines 173 | prove_TRUTH_MINUTE_v1.py (the JUDGE lane, 5 Oct 2026). PAPER F258. STEP 3, T1 and the breaks of TRUTH_MINUTE: every case | the tests of card part 5 | - | - | - |
| TRUTH_MINUTE prove_TRUTH_MINUTE_v2.py | code/prove_TRUTH_MINUTE_v2.py | fac983107075b917 | 2026-10-05T06:11:57Z | named in card part 5 | card part 5, lines 162, 173 | prove_TRUTH_MINUTE_v2.py (the JUDGE lane, 5 Oct 2026). PAPER F258. Edition 2: v1 on prod_TRUTH_MINUTE_v2.py (the gap bre | the tests of card part 5 | - | - | - |

Not rows (outside the repo, on the WDBLACK drive; ARCH_A1_V1.md open choice 3 A): the driver work_B20/drive_l0b_TRUTH_MINUTE_day.py c586137395cf7198; work_TM/JOB5125.log b6582426327b4a17; work_TM/t3_recompute_TM_v3.py 5f398fc498a28a8b.
The shared pieces it runs on get their rows in the unit's SHARED table: code/paths_v1.py, code/prod_reader_fire_list_v1.py, code/prod_stamper_v2.py; the checker code/edges_check_v14.py and the builder code/day_build_v32.py.

## 11. Every edition of TRUTH_MINUTE (the baseline of 7 Oct 2026)

Generated 2026-10-07T19:17Z by work_JUDGE/docs/arch_baseline_v3.py 28c116384d02e97a from registers/PRODUCER_EDITIONS.tsv b8cfa057f77ef30c (its 179 rows) and code/. The same rows are in REGISTER.tsv (editions.*).

**In force:** row 82 (2026-10-07T09:59:07Z, INSTALL): prod_TRUTH_MINUTE_v4.py cee47992d4dc6104; driver ${DATA_DRIVE}/judge_scratch/work_CLK/drivers/drive_l0b_TRUTH_MINUTE_v4_day.py 4f63aaf28ff39430; card CARD_TRUTH_MINUTE_V5.md 196cd653bafd3089; status IN.

### 11a. Every installed row of TRUTH_MINUTE, oldest first

| row | installed (UTC) | kind | edition | sha16 | driver | driver sha16 | card | status | the installer's pass record | the newest part of the row's note |
|---|---|---|---|---|---|---|---|---|---|---|
| 56 | 2026-10-07T00:39:53Z | SEED | prod_TRUTH_MINUTE_v3.py | 058287afe48c8795 | drive_l0b_TRUTH_MINUTE_v3c_day.py | f6a3fd08bbcfe223 | CARD_TRUTH_MINUTE_V4.md | IN | SEED L0B_EDITIONS_E1_DRAFT_V8.tsv 176debbdb7a95b5a READY (E1R: Wed Oct 7 00:31:39 UTC 2026 E) | V7: B20's any-day driver, in place: TRUTH_PATH v1 and TRUTH_GRADE v1 of D-1 and D inside; its fire list and any pack missing everywhere built in work_B20/packs_<job>_* |
| 82 | 2026-10-07T09:59:07Z | INSTALL | prod_TRUTH_MINUTE_v4.py | cee47992d4dc6104 | drive_l0b_TRUTH_MINUTE_v4_day.py | 4f63aaf28ff39430 | CARD_TRUTH_MINUTE_V5.md | IN | INSTALL PASS TRUTH_MINUTE prod_TRUTH_MINUTE_v4.py cee47992d4dc6104 jobs 8742; card CARD_TRUTH_MINUTE_V5.md 196cd653bafd3089 | TRUTH_MINUTE edition 4 (CLK; CARD_TRUTH_MINUTE_V5 = V4 + rule 17b; ARCH_TRUTH_MINUTE_V3): a shifted row whose first 5 s mark is a minute end goes to the next mark (+5 s), AT kept; 20 Jul: 80 rows moved, key twice 72 -> 0 (day check v25 B5 72, A3 16), every other row equal to edition 3 (43,120); V7:  ... |

### 11b. Every code file of its edition family in code/ (installed or not)

| file | sha16 | installed in rows | the file's own first line |
|---|---|---|---|
| prod_TRUTH_MINUTE_v1.py | d6df1ae468c028db | never | prod_TRUTH_MINUTE_v1.py (the JUDGE lane, 5 Oct 2026). PAPER F258. STEP 2 (build): THE PRODUCER OF TRUTH_MINUTE, written from its card |
| prod_TRUTH_MINUTE_v2.py | 513ca37b0ff486d8 | never | prod_TRUTH_MINUTE_v2.py (the JUDGE lane, 5 Oct 2026). PAPER F258. EDITION 2 = v1 (d6df1ae468c028db) with the normal gap of |
| prod_TRUTH_MINUTE_v3.py | 058287afe48c8795 | 56 | prod_TRUTH_MINUTE_v3.py (CLK for the JUDGE, 6 Oct 2026 22:1xZ, board cf). PAPER F258. EDITION 3 = edition 2 (prod_TRUTH_MINUTE_v2.py |
| prod_TRUTH_MINUTE_v4.py | cee47992d4dc6104 | 82 | prod_TRUTH_MINUTE_v4.py (CLK for the JUDGE, 7 Oct 2026 06:3xZ, DRAFT; FOR CLK 06:09:26Z, the 20 Jul r6 day check B5 and A3). |

A new edition of TRUTH_MINUTE adds its row to PRODUCER_EDITIONS (the installer) and a new edition of this document whose section 0 names its sha16 (arch_check) and whose section 11 adds the row.
