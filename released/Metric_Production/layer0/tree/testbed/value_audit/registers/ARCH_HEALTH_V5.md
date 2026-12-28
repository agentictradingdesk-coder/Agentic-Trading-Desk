# HEALTH: the architecture document (edition 5)

The JUDGE3, 8 Oct 2026, PAPER F258. **Edition 5 of this document** = registers/ARCH_HEALTH_V4.md 5c981ab9641e0ce6 (edition 4: edition 3 with section 11, every edition of HEALTH) with a new section 0 for HEALTH edition 9, code/prod_HEALTH_v9.py 94af2d34d5f98a86, and section 11c (editions 8 and 9). Edition 8 (code/prod_HEALTH_v8.py 38facfaa862d88a3) was written and tested and never installed. Three rules change (registers/CARD_HEALTH_V9.md, its two blocks at the top): rule 5b (edition 8): a minute end empty with a quiet reason of the setting (its input card's reason for nothing happening) is never counted in stale_or_empty, and rule 10a reads a whole day with no value as STOPPED only when stale_or_empty is above 0; rule 10c's slack (edition 9): STALE only when stale_or_empty is above the level by more than 15 minute ends; rule 11b (edition 9): the flag MISSING_<n>:<who> on a state OK or STALE whose stale_or_empty n is above the level, the warning the UI shows as "n minutes missing". The settings file registers/SETTINGS_HEALTH_V6.tsv 3bbb132f48b0a0df adds the column quiet and holds 47 levels measured again with rule 5b. The owner asked why most days showed 2 to 4 metrics not OK per coin (8 Oct 06:09 Berlin), agreed to the fix (06:29), and ruled the slack and the warning (07:11, 07:13: "STALE for 0.2% is a strong word"). Every section after this section 0 is edition 4's text below, unchanged (it documents edition 7: the inputs, outputs, names and interfaces are edition 7's), then section 11c at the end.

## 0. In force once installed: HEALTH edition 9 and its driver on the build root

| piece | file | sha16 |
|---|---|---|
| card (editions 8 and 9) | registers/CARD_HEALTH_V9.md | its own sha16 in the install row |
| settings (the column quiet; 47 levels measured again) | registers/SETTINGS_HEALTH_V6.tsv | 3bbb132f48b0a0df |
| the E5 file (unchanged) | registers/HEALTH_E5_V1.tsv | 216c40175cb83d65 |
| edge cases (EDGES_HEALTH_V8's 219 read again by oracle_HEALTH_v9, E571 to E573; 222 cases) | registers/EDGES_HEALTH_V9.tsv | 4743e5aec89d2acf |
| code | code/prod_HEALTH_v9.py | 94af2d34d5f98a86 |
| driver | ${DATA_DRIVE}/judge_scratch/work_JUDGE/health8/drive_l0b_HEALTH_v10_day.py (= drive_l0b_HEALTH_v8_day.py 1fcbdd77e78fca0a with the edition prod_HEALTH_v9.py and the settings SETTINGS_HEALTH_V6.tsv) | 98ad477681d861e8 |
| the prover (T1, the breaks, T2, T3 to T5) | work_JUDGE/health8/t2code/prove_HEALTH_v9.py (= prove_HEALTH_v7.py 5765d018f77c762b on edition 9; the breaks quiet_counted, no_slack, no_missing_flag; settings_v3 cannot run: the V3 file has no quiet column) | 17560816f3cf28e0 |
| the prover, edition 10 (T3 to T5 on the real days) | work_JUDGE/health8/t2code/prove_HEALTH_v10.py (= prove_HEALTH_v9.py with card rule 1b in the recompute apart(): a row off the minute end is not read, as prod_HEALTH_v9._minute_ends does; job 9650's T3 had read the 5-second rows of A1, A2, B1, C1, C3, C12, D1, D4: 24 of 99 not EQUAL on zero, zero_share and known_at only) | ff3d9c6cc5aaee05 |
| the reading (T2, T3) | work_JUDGE/health8/t2code/oracle_HEALTH_v9.py (= oracle_HEALTH_v7.py 69a1066459735369 with rules 5b, 10c's slack, 11b) | 83a73542d1eb7050 |
| the tests | work_JUDGE/health8/test_health_v8.py 840e979a158bd28e (job 9561), test_health_v8c.py 229e46cfe6d65f2f (job 9562); job 9645 (edition 8: T1, T2); job 9650 (edition 9: T1, the 17 breaks, T2, T3 to T5; R9650.tsv); job 9651 (T1 PASS on gen_edges_v9b's cases); job 9656 (T3 to T5 again by prove_HEALTH_v10) | |

**What edition 9 changes in the outputs:** the names are edition 7's. A setting with no quiet reason keeps '.stale_or_empty' and every count byte for byte; its state may move from STALE to OK within the slack, and its state row may carry the flag MISSING_<n>. A setting with a quiet reason may also change its '.stale_or_empty'. On the built days (edition 8, job 9562): 11 Aug the metrics not OK per coin fall from 2 to 5 to 0 on 25 coins; with the slack, 19 Aug's 26 STALE of D3 and D4 (1 to 3 minute ends) read OK with MISSING_1 to MISSING_3; 28 Jul's recording gaps (135 minutes) stay STALE.

**Who reads it:** as edition 3's section 8 (the UI's HEALTH list per coin; the day check's HEALTH check). Nothing in the build reads HEALTH, so the install needs only HEALTH's own part rebuilt on the built days. The UI must show the MISSING flags as warnings apart from the not-OK states.

---

# HEALTH: the architecture document (edition 3, DRAFT)

Edition 4 of this document (the JUDGE, 7 Oct 2026, PAPER F258) = ARCH_HEALTH_V3.md 4d64bdeee82e0622 with ONLY section 11 added (every edition of HEALTH, the owner 21:05 Berlin). Sections 0 to 10 are unchanged.

ARC for the JUDGE, 7 Oct 2026, PAPER F258 (FOR JUDGE (AB) 08:06:01Z by E1R and (AC) by ARC). DRAFT in work_ARC/drafts/arch_next, not in registers/: it lands as registers/ARCH_HEALTH_V3.md with HEALTH edition 7, after the JUDGE's ruling on (AC).

**Edition 3 of this document.** It names HEALTH edition 7, code/prod_HEALTH_v7.py a86cf42672b69f91, in section 0 (edition 2, registers/ARCH_HEALTH_V2.md 21a8cac7269cf0c8, named code/prod_HEALTH_v6.py 6732dbb58058887d). Two changes: (1) card rule 1b (CARD_HEALTH_V7.md, its edition 7 block, lines 3 to 12): an input row off the minute end is not read, so the producers on a finer clock (A1 v3, A2 v5, B1 v3, C1 v4, C3 v3, C12 v3, D1 v2, D4 v2 on 20 Jul r6) are graded at their minute ends; (2) the day driver reads every input part and LEVELS from the root being built (--l0b-root={ROOT}), not from the day pointer volat_l0b/<D> (which for 20 Jul is 20260720_r4, the old 51-coin final). Sections 1 to 10 below are edition 1's text as edition 2 kept it. GAP: their card line numbers point to CARD_HEALTH_V5.md and V6 (the V7 card puts 12 lines before them: add 12 to each card line number of sections 1 to 10 (rule 1: V6 line 284 is V7 line 296)).


ARC for the JUDGE, 6 Oct 2026, PAPER F258. Board PLAN_v58 item 4b. The form: registers/ARCH_A1_V1.md 9539daf3e0259a9b (the template; its section 13 ruled 6 Oct 10:1xZ, choices 1 to 5 A; choice 4 A as corrected 08:20:13Z: one row per setting or name pattern for FIFTHS, HEALTH, LEVELS and WORDS).

**As implemented on 6 Oct 2026.** This file documents HEALTH as it is implemented and built on 6 Oct 2026: the editions and sha16 in force are in section 0 (registers/L0B_EDITIONS_V24.tsv c197804d5f8537d0, row HEALTH, the same row as in V23 1ebab7f340067d30: V24 adds only NAUTILUS); the built days are in section 9 (the finals 20260720_r4 and 20260721_r6, and 20260917). HEALTH's definition is its card read whole, registers/CARD_HEALTH_V5.md (edition 5's own lines 1 to 41, then edition 4's 42 to 98, then edition 3's 99 to 523 with edition 2 kept inside it), and the five part cards that give the settings, levels, cases and tests of 29 of the 33 input producers it checks (section 1). The changes coming are not in it: the metric registry with its health check definition (lane MRG; the owner's priority 3 of about 14:22Z, hb/JUDGE.txt 14:25:15Z, board PLAN_v66 0fefb77fb37450db) lands later as a new edition of this file (ARCH_HEALTH_V2.md).

How to read this file: it points, it never defines; every definition is a line of a card, given by its line number; every fact names its source (a file with its sha16, a line, a job, a folder). A gap is written as a gap. Paths as in ARCH_A1_V1.md: code/ and registers/ of testbed/value_audit; work_<lane>/ is ${DATA_DRIVE}/judge_scratch/work_<lane>/; volat_l0b/<D> is the day's final folder. Written by one-off shell commands from the files named; no generator file is saved.


**Edition 2 of this document (ARC, 6 Oct 2026, board im and ad).** It names the import-only edition code/prod_HEALTH_v6.py 6732dbb58058887d in section 0 (edition 1 of this document, registers/ARCH_HEALTH_V1.md 826e94fa1ad74bda, named code/prod_HEALTH_v5.py 38603063fcac86d6). That edition changes only how HEALTH loads other producers: through code/edition_loader_v1.py, the newest passed edition of each; every rule, value and name is the earlier edition's, proven byte-equal on 20 and 21 Jul (job 8631). Sections 1 to 10 below are edition 1's text unchanged; their card line numbers point to the card edition 1 named (the new card adds its edition paragraph after the title, so its lines are shifted; a gap, written). As implemented on 6 Oct 2026.

## 0. In force once installed: HEALTH edition 7 (rule 1b) and its driver on the build root

| piece | file | sha16 |
|---|---|---|
| card (edition 7, 549 lines; DRAFT) | registers/CARD_HEALTH_V7.md (from work_ARC/h7/registers_draft4) | 48ab6ca39716e84b |
| settings (unchanged) | registers/SETTINGS_HEALTH_V5.tsv | e93ff58861d9cac7 |
| the E5 file (unchanged) | registers/HEALTH_E5_V1.tsv | 216c40175cb83d65 |
| edge cases (214: V5's 211 and E563 to E565, rule 1b) | registers/EDGES_HEALTH_V7.tsv (from work_ARC/h7/registers_draft4) | 09e56baf61fed813 |
| the prover (T1 and the breaks) | code/prove_HEALTH_v7.py (from work_ARC/h7/code) | 5765d018f77c762b |
| producer | code/prod_HEALTH_v7.py (from work_ARC/h7/code) | a86cf42672b69f91 |
| edition before | code/prod_HEALTH_v6.py | 6732dbb58058887d |
| the one loader | code/edition_loader_v1.py | 175ef84d1e97c41a |
| the list of its names (6898, unchanged) | registers/METRIC_CLOCK_FIFTHS_V2.tsv, lines 1239 to 8136 | f0d591017d6df718 |
| day driver | work_ARC/im_ed/drivers/drive_l0b_HEALTH_v8_day.py | 1fcbdd77e78fca0a |
| install row | work_ARC/im_ed/rows/ROW_HEALTH_V5.tsv (argv {D} /dev/null --l0b-root={ROOT}, patch -) | 93b5749539219fdd |

Its pass: the card's line 'INSTALL PASS HEALTH prod_HEALTH_v7.py a86cf42672b69f91 MINUTE ENDS RULE 1B PASS jobs 8768,8774,8807' (work_ARC/imh/R8768.tsv, work_ARC/h7/R8774.tsv, work_ARC/h7/R8807.tsv: T1 214 cases PASS, 15 breaks caught): byte-equal to edition 6 on the minute-clock days (20 Jul r4, 21 Jul r6: 199,566 rows each, 0 differ); on 20 Jul r6 edition 6 REFUSES 8 producers, edition 7 builds all 33; T5 99 of 99.

Readers: unchanged (section 8). Rebuild: HEALTH is in the r7 closure of {STREAM_HEALTH, TRUTH_MINUTE, HEALTH, FIFTHS, LEVELS} (FOR E1R 07:52:40Z (a)); with edition 6 the r7 member fails on 20 Jul (REFUSED), or, with the v6 driver, grades r4's parts.

ARCH_HEALTH_V2.md's section 0, as it was:
> ## 0. In force once installed: the import-only edition (board im, THE FAST PATH; job 8631 PASS)
>
> | piece | file | sha16 |
> |---|---|---|
> | card (edition 6, 535 lines) | registers/CARD_HEALTH_V6.md | bd6a4028f06e8682 |
> | settings | registers/SETTINGS_HEALTH_V5.tsv | e93ff58861d9cac7 |
> | edge cases | registers/EDGES_HEALTH_V5.tsv | 603f589e8bf5dc0e |
> | producer | code/prod_HEALTH_v6.py | 6732dbb58058887d |
> | the one loader | code/edition_loader_v1.py | 175ef84d1e97c41a |
> | the list of its names (6898) | registers/METRIC_CLOCK_FIFTHS_V2.tsv, lines 1239 to 8136 | f0d591017d6df718 |
> | day driver | work_ARC/im_ed/drivers/drive_l0b_HEALTH_v6_day.py | 05c6f3ed4347d8aa |
>
> Its pass: the card's line 'INSTALL PASS HEALTH prod_HEALTH_v6.py 6732dbb58058887d IMPORT FAST PATH PASS jobs 8631' (work_ARC/imf/R8631.tsv).
>

## 1. What it is (card part 1, lines 109 to 228; edition 5's own lines 1 to 41 and edition 4's 42 to 98; the five part cards)

| question | card lines |
|---|---|
| What it is | 111 to 112 |
| What it is used for | 113 to 114 |
| How to read it | 115 to 126 |
| Who reads it today, and by what rule | 127 to 133 |
| The five decisions | 134 to 135 |
| The settings | 136 to 151 |
| The levels, measured | 152 to 167 |
| A1's levels, from edition 1 (CARD_HEALTH_V1 | 168 to 169 |
| The levels, measured | 170 to 185 |
| Put to the owner | 186 to 191 |
| Put to the owner, edition 2 | 192 to 195 |
| The scale and the limits, edition 2 | 196 to 211 |
| A1's scale and limits, from edition 1 (word for word): | 212 to 213 |
| The scale and the limits | 214 to 228 |
| Edition 5: what it is, its files | 3 to 5 |
| Edition 5: rule 21, each coin's own level, beside (ruling 10) | 7 to 9 |
| Edition 5: rule 22, the dead-stream check (ruling 14, rule 10e) | 11 to 16 |
| Edition 5: open choices D, C and E | 18 to 22 |
| Edition 5: its files in place of edition 4's | 40 |
| Edition 4: what it is, its files | 44 to 46 |
| Edition 4: rule 20, the settings file an argument | 48 to 54 |
| Edition 4: how a part tests (the five sets) | 56 to 73 |
| Edition 4: what the skills and cards lacked | 90 to 95 |
| Edition 3, part 6: the plan for the other producers (the five sets), put to the owner | 462 to 523 |

The five part cards (how a part is made and tested: edition 4's lines 56 to 73; a part's settings file is SETTINGS_HEALTH_V3.tsv whole and its own rows, its edges file EDGES_HEALTH_V5_BASE.tsv whole and its own cases: line 5; code/merge_health_v2.py e7f367743950d528 merges them into SETTINGS_HEALTH_V5.tsv, 396 settings, and EDGES_HEALTH_V5.tsv, 211 cases). Lines are the part card's own; rows counted 15:5xZ, the header and comment lines left out:

| part | input producers | part card, sha16 (lines) | settings | levels | cases | tests | its settings file, sha16 (rows) | its edges file, sha16 (cases) |
|---|---|---|---|---|---|---|---|---|
| P1 | A2, A4, A5, A6, A7 | registers/CARD_HEALTH_P1.md ef99ff4e9b6cf23b (93) | 5 to 20 | 21 to 48 | 49 to 80 (E101 to E124) | 81 to 93 | registers/SETTINGS_HEALTH_P1.tsv ac6769533af0438c (110) | registers/EDGES_HEALTH_P1.tsv 904bdf6ca573d11f (116) |
| P2 | B1, B3, E2, E3, Z1, Z2, Z3 | registers/CARD_HEALTH_P2.md 76b62431e0a7a071 (99) | 5 to 22 | 23 to 50 | 51 to 85 (E201 to E227) | 86 to 99 | registers/SETTINGS_HEALTH_P2.tsv 698c050f3db250cd (82) | registers/EDGES_HEALTH_P2.tsv bade0796aa056988 (119) |
| P3 | C1, C2, C3, C5, C6, C7 | registers/CARD_HEALTH_P3.md 7f8496b9da291246 (86) | 5 to 18 | 19 to 41 | 57 to 86 (E301 to E352) | 42 to 56 | registers/SETTINGS_HEALTH_P3.tsv 614bb6574337d413 (103) | registers/EDGES_HEALTH_P3.tsv 5dd0088d36b69ad0 (118) |
| P4 | C8, C9, C10, C11 | registers/CARD_HEALTH_P4.md cfa78a996f1c11bd (100) | 5 to 19 | 20 to 56 | 57 to 85 (E401 to E421) | 86 to 100 | registers/SETTINGS_HEALTH_P4.tsv a84927d2d77d03f6 (130) | registers/EDGES_HEALTH_P4.tsv 27b5151e56a3e8d4 (113) |
| P5 | C4, C12, D1, D2, D3, D4, D5 | registers/CARD_HEALTH_P5.md 774519a05909d27b (79) | 5 to 19 | 20 to 39 | 55 to 79 (E501 to E562) | 40 to 54 | registers/SETTINGS_HEALTH_P5.tsv 945105d8d2298707 (87) | registers/EDGES_HEALTH_P5.tsv f7c9353c096ece71 (113) |
| in this card | A1, C13, B2, E1 | registers/CARD_HEALTH_V5.md (523) | 136 to 151 | 152 to 185 | 320 to 428; 24 to 34 (E64 to E70) | 429 to 461; 36 to 38 | registers/SETTINGS_HEALTH_V3.tsv e90ec86c850b8ef1 (29) | registers/EDGES_HEALTH_V5_BASE.tsv 012d25ded6c91794 (92) |

## 2. The metrics: 6,898 names built on 21 Jul, in 58 name patterns over 396 settings (all in the register)

A HEALTH name is '<setting>' (the state of one setting of an input producer on D: OK, STALE or STOPPED) or '<setting>.<part>' (a count or a share behind the state, or a variant beside, switched off); a setting is '<input producer>.<its setting>', 396 of them over 33 producers. The outputs table: card part 2, lines 244 to 257; edition 5's coin_level_off: lines 9 and 13. Name list: volat_l0b/20260721 (20260721_r5), parts/HEALTH.manifest.tsv.

One row per name pattern (ruling 4 A):

| name pattern | names built 21 Jul | defined at: card lines |
|---|---|---|
| <setting> | 396 | 248; 13, 16 (edition 5, rule 22: STOPPED, flagged DEAD_STREAM) |
| <setting>.coin_level_off | 396 | 9, 13 (edition 5) |
| <setting>.coverage | 396 | 249 |
| <setting>.last_value | 396 | 256 |
| <setting>.longest_gap | 396 | 255 |
| <setting>.never_off | 396 | 257 |
| <setting>.stale | 396 | 251 |
| <setting>.stale_or_empty | 396 | 252 |
| <setting>.zero | 396 | 253 |
| <setting>.zero_share | 396 | 254 |
| <setting>.empty.ALL_COINS_EMPTY | 326 | 250 |
| <setting>.empty.BAD_INPUT | 291 | 250 |
| <setting>.empty.BASELINE_HOLE | 5 | 250 |
| <setting>.empty.BOOK_HOLE | 104 | 250 |
| <setting>.empty.FEW_COINS | 12 | 250 |
| <setting>.empty.FLAT | 5 | 250 |
| <setting>.empty.FLAT_BASE | 6 | 250 |
| <setting>.empty.FLAT_HISTORY | 23 | 250 |
| <setting>.empty.NOT_COVERED | 13 | 250 |
| <setting>.empty.NO_BASELINE | 8 | 250 |
| <setting>.empty.NO_DIAL | 87 | 250 |
| <setting>.empty.NO_DIRECTION | 10 | 250 |
| <setting>.empty.NO_FILE | 396 | 250 |
| <setting>.empty.NO_FLOW | 12 | 250 |
| <setting>.empty.NO_HISTORY | 36 | 250 |
| <setting>.empty.NO_INPUT | 12 | 250 |
| <setting>.empty.NO_INTERVAL | 8 | 250 |
| <setting>.empty.NO_LEVELS | 17 | 250 |
| <setting>.empty.NO_LIQ | 10 | 250 |
| <setting>.empty.NO_LONG_LIQ | 10 | 250 |
| <setting>.empty.NO_MOVE | 23 | 250 |
| <setting>.empty.NO_PREV_CLOSE | 6 | 250 |
| <setting>.empty.NO_PRICE | 49 | 250 |
| <setting>.empty.NO_PRIOR_DAY | 8 | 250 |
| <setting>.empty.NO_PRIOR_LEG | 57 | 250 |
| <setting>.empty.NO_PULLBACK | 57 | 250 |
| <setting>.empty.NO_RANGE | 101 | 250 |
| <setting>.empty.NO_READER | 11 | 250 |
| <setting>.empty.NO_ROSTER | 378 | 250 |
| <setting>.empty.NO_ROWS | 5 | 250 |
| <setting>.empty.NO_SPREAD | 39 | 250 |
| <setting>.empty.NO_SWING | 57 | 250 |
| <setting>.empty.NO_TAKER_BUY | 10 | 250 |
| <setting>.empty.NO_TAKER_SELL | 29 | 250 |
| <setting>.empty.NO_TRADE | 6 | 250 |
| <setting>.empty.NO_VALUE | 79 | 250 |
| <setting>.empty.NO_VALUES | 12 | 250 |
| <setting>.empty.NO_WAVE | 16 | 250 |
| <setting>.empty.SHORT_HISTORY | 28 | 250 |
| <setting>.empty.STALE_VALUE | 79 | 250 |
| <setting>.empty.STAMP_MISSING | 5 | 250 |
| <setting>.empty.THIN_FEED | 177 | 250 |
| <setting>.empty.THIN_HISTORY | 23 | 250 |
| <setting>.empty.TOP_HOLE | 33 | 250 |
| <setting>.empty.TRADES_HOLE | 177 | 250 |
| <setting>.empty.ZERO_BASE | 66 | 250 |
| <setting>.empty.ZERO_SPREAD | 8 | 250 |
| <setting>.empty.ZERO_WEIGHT | 8 | 250 |

One row per setting (the input's definition is the line of that setting in the input producer's newest card; its own document is registers/ARCH_<producer>_V1.md):

| setting | names built 21 Jul | register lines | the input's definition |
|---|---|---|---|
| A1.S01 | 16 | 1239 to 1254 | CARD_A1_V4.md line 68 |
| A1.S02 | 16 | 1255 to 1270 | CARD_A1_V4.md line 69 |
| A1.S03 | 16 | 1271 to 1286 | CARD_A1_V4.md line 70 |
| A1.S04 | 16 | 1287 to 1302 | CARD_A1_V4.md line 71 |
| A1.S05 | 16 | 1303 to 1318 | CARD_A1_V4.md line 72 |
| A1.S06 | 16 | 1319 to 1334 | CARD_A1_V4.md line 73 |
| A1.S07 | 16 | 1335 to 1350 | CARD_A1_V4.md line 74 |
| A1.S08 | 16 | 1351 to 1366 | CARD_A1_V4.md line 75 |
| A1.S09 | 16 | 1367 to 1382 | CARD_A1_V4.md line 76 |
| A1.S10 | 16 | 1383 to 1398 | CARD_A1_V4.md line 77 |
| A1.S11 | 16 | 1399 to 1414 | CARD_A1_V4.md line 78 |
| A1.S12 | 16 | 1415 to 1430 | CARD_A1_V4.md line 79 |
| A1.S13 | 16 | 1431 to 1446 | CARD_A1_V4.md line 80 |
| A2.S01 | 18 | 1447 to 1464 | CARD_A2_V4.md line 49 |
| A2.S02 | 18 | 1465 to 1482 | CARD_A2_V4.md line 50 |
| A2.S03 | 18 | 1483 to 1500 | CARD_A2_V4.md line 51 |
| A2.S04 | 18 | 1501 to 1518 | CARD_A2_V4.md line 52 |
| A2.S05 | 18 | 1519 to 1536 | CARD_A2_V4.md line 53 |
| A2.S06 | 18 | 1537 to 1554 | CARD_A2_V4.md line 54 |
| A4.S01 | 18 | 1555 to 1572 | CARD_A4_V4.md line 52 |
| A4.S02 | 18 | 1573 to 1590 | CARD_A4_V4.md line 53 |
| A4.S03 | 18 | 1591 to 1608 | CARD_A4_V4.md line 54 |
| A4.S04 | 18 | 1609 to 1626 | CARD_A4_V4.md line 55 |
| A4.S05 | 18 | 1627 to 1644 | CARD_A4_V4.md line 56 |
| A4.S06 | 18 | 1645 to 1662 | CARD_A4_V4.md line 57 |
| A5.S01 | 20 | 1663 to 1682 | CARD_A5_V3.md line 45 |
| A5.S02 | 20 | 1683 to 1702 | CARD_A5_V3.md line 46 |
| A5.S03 | 20 | 1703 to 1722 | CARD_A5_V3.md line 47 |
| A5.S04 | 20 | 1723 to 1742 | CARD_A5_V3.md line 48 |
| A5.S05 | 20 | 1743 to 1762 | CARD_A5_V3.md line 49 |
| A5.S06 | 20 | 1763 to 1782 | CARD_A5_V3.md line 50 |
| A5.S07 | 20 | 1783 to 1802 | CARD_A5_V3.md line 51 |
| A5.S08 | 20 | 1803 to 1822 | CARD_A5_V3.md line 52 |
| A5.S09 | 20 | 1823 to 1842 | CARD_A5_V3.md line 53 |
| A5.S10 | 20 | 1843 to 1862 | CARD_A5_V3.md line 54 |
| A6.S01 | 18 | 1863 to 1880 | CARD_A6_V3.md line 46 |
| A6.S02 | 18 | 1881 to 1898 | CARD_A6_V3.md line 47 |
| A6.S03 | 18 | 1899 to 1916 | CARD_A6_V3.md line 48 |
| A6.S04 | 18 | 1917 to 1934 | CARD_A6_V3.md line 49 |
| A6.S05 | 18 | 1935 to 1952 | CARD_A6_V3.md line 50 |
| A6.S06 | 18 | 1953 to 1970 | CARD_A6_V3.md line 51 |
| A6.S07 | 18 | 1971 to 1988 | CARD_A6_V3.md line 52 |
| A6.S08 | 18 | 1989 to 2006 | CARD_A6_V3.md line 53 |
| A6.S09 | 18 | 2007 to 2024 | CARD_A6_V3.md line 54 |
| A6.S10 | 18 | 2025 to 2042 | CARD_A6_V3.md line 55 |
| A6.S11 | 18 | 2043 to 2060 | CARD_A6_V3.md line 56 |
| A6.S12 | 18 | 2061 to 2078 | CARD_A6_V3.md line 57 |
| A6.S13 | 18 | 2079 to 2096 | CARD_A6_V3.md line 58 |
| A6.S14 | 18 | 2097 to 2114 | CARD_A6_V3.md line 59 |
| A6.S15 | 18 | 2115 to 2132 | CARD_A6_V3.md line 60 |
| A6.S16 | 18 | 2133 to 2150 | CARD_A6_V3.md line 61 |
| A6.S17 | 18 | 2151 to 2168 | CARD_A6_V3.md line 62 |
| A6.S18 | 18 | 2169 to 2186 | CARD_A6_V3.md line 63 |
| A6.S19 | 18 | 2187 to 2204 | CARD_A6_V3.md line 64 |
| A6.S20 | 18 | 2205 to 2222 | CARD_A6_V3.md line 65 |
| A6.S21 | 18 | 2223 to 2240 | CARD_A6_V3.md line 66 |
| A6.S22 | 18 | 2241 to 2258 | CARD_A6_V3.md line 67 |
| A6.S23 | 18 | 2259 to 2276 | CARD_A6_V3.md line 68 |
| A6.S24 | 18 | 2277 to 2294 | CARD_A6_V3.md line 69 |
| A6.S25 | 18 | 2295 to 2312 | CARD_A6_V3.md line 70 |
| A6.S26 | 18 | 2313 to 2330 | CARD_A6_V3.md line 71 |
| A6.S27 | 18 | 2331 to 2348 | CARD_A6_V3.md line 72 |
| A6.S28 | 18 | 2349 to 2366 | CARD_A6_V3.md line 73 |
| A6.S29 | 18 | 2367 to 2384 | CARD_A6_V3.md line 74 |
| A6.S30 | 18 | 2385 to 2402 | CARD_A6_V3.md line 75 |
| A6.S31 | 18 | 2403 to 2420 | CARD_A6_V3.md line 76 |
| A6.S32 | 18 | 2421 to 2438 | CARD_A6_V3.md line 77 |
| A6.S33 | 18 | 2439 to 2456 | CARD_A6_V3.md line 78 |
| A6.S34 | 18 | 2457 to 2474 | CARD_A6_V3.md line 79 |
| A6.S35 | 18 | 2475 to 2492 | CARD_A6_V3.md line 80 |
| A6.S36 | 18 | 2493 to 2510 | CARD_A6_V3.md line 81 |
| A6.S37 | 18 | 2511 to 2528 | CARD_A6_V3.md line 82 |
| A6.S38 | 18 | 2529 to 2546 | CARD_A6_V3.md line 83 |
| A6.S39 | 18 | 2547 to 2564 | CARD_A6_V3.md line 84 |
| A6.S40 | 18 | 2565 to 2582 | CARD_A6_V3.md line 85 |
| A6.S41 | 18 | 2583 to 2600 | CARD_A6_V3.md line 86 |
| A6.S42 | 18 | 2601 to 2618 | CARD_A6_V3.md line 87 |
| A6.S43 | 18 | 2619 to 2636 | CARD_A6_V3.md line 88 |
| A6.S44 | 18 | 2637 to 2654 | CARD_A6_V3.md line 89 |
| A6.S45 | 18 | 2655 to 2672 | CARD_A6_V3.md line 90 |
| A6.S46 | 18 | 2673 to 2690 | CARD_A6_V3.md line 91 |
| A6.S47 | 18 | 2691 to 2708 | CARD_A6_V3.md line 92 |
| A6.S48 | 18 | 2709 to 2726 | CARD_A6_V3.md line 93 |
| A6.S49 | 18 | 2727 to 2744 | CARD_A6_V3.md line 94 |
| A7.S01 | 21 | 2745 to 2765 | CARD_A7_V4.md line 45 |
| A7.S02 | 21 | 2766 to 2786 | CARD_A7_V4.md line 46 |
| A7.S03 | 21 | 2787 to 2807 | CARD_A7_V4.md line 47 |
| A7.S04 | 21 | 2808 to 2828 | CARD_A7_V4.md line 48 |
| A7.S05 | 21 | 2829 to 2849 | CARD_A7_V4.md line 49 |
| A7.S06 | 21 | 2850 to 2870 | CARD_A7_V4.md line 50 |
| A7.S07 | 21 | 2871 to 2891 | CARD_A7_V4.md line 51 |
| A7.S08 | 21 | 2892 to 2912 | CARD_A7_V4.md line 52 |
| A7.S09 | 21 | 2913 to 2933 | CARD_A7_V4.md line 53 |
| A7.S10 | 21 | 2934 to 2954 | CARD_A7_V4.md line 54 |
| B1.S01 | 19 | 2955 to 2973 | CARD_B1_V6.md line 52 |
| B1.S02 | 19 | 2974 to 2992 | CARD_B1_V6.md line 53 |
| B1.S03 | 19 | 2993 to 3011 | CARD_B1_V6.md line 54 |
| B1.S04 | 19 | 3012 to 3030 | CARD_B1_V6.md line 55 |
| B1.S05 | 19 | 3031 to 3049 | CARD_B1_V6.md line 56 |
| B1.S06 | 19 | 3050 to 3068 | CARD_B1_V6.md line 57 |
| B1.S07 | 19 | 3069 to 3087 | CARD_B1_V6.md line 58 |
| B1.S08 | 19 | 3088 to 3106 | CARD_B1_V6.md line 59 |
| B1.S09 | 19 | 3107 to 3125 | CARD_B1_V6.md line 60 |
| B1.S10 | 19 | 3126 to 3144 | CARD_B1_V6.md line 61 |
| B1.S11 | 19 | 3145 to 3163 | CARD_B1_V6.md line 62 |
| B1.S12 | 19 | 3164 to 3182 | CARD_B1_V6.md line 63 |
| B1.S13 | 19 | 3183 to 3201 | CARD_B1_V6.md line 64 |
| B1.S14 | 19 | 3202 to 3220 | CARD_B1_V6.md line 65 |
| B1.S15 | 19 | 3221 to 3239 | CARD_B1_V6.md line 66 |
| B1.S16 | 19 | 3240 to 3258 | CARD_B1_V6.md line 67 |
| B1.S17 | 19 | 3259 to 3277 | CARD_B1_V6.md line 68 |
| B1.S18 | 19 | 3278 to 3296 | CARD_B1_V6.md line 69 |
| B1.S19 | 19 | 3297 to 3315 | CARD_B1_V6.md line 70 |
| B2.S01 | 17 | 3316 to 3332 | CARD_B2_V5.md line 42 |
| B2.S02 | 17 | 3333 to 3349 | CARD_B2_V5.md line 43 |
| B2.S03 | 17 | 3350 to 3366 | CARD_B2_V5.md line 44 |
| B3.S01 | 15 | 3367 to 3381 | CARD_B3_V4.md line 39 |
| B3.S02 | 15 | 3382 to 3396 | CARD_B3_V4.md line 40 |
| B3.S03 | 15 | 3397 to 3411 | CARD_B3_V4.md line 41 |
| B3.S04 | 15 | 3412 to 3426 | CARD_B3_V4.md line 42 |
| C1.S01 | 14 | 3427 to 3440 | CARD_C1_V9.md line 52 |
| C1.S02 | 14 | 3441 to 3454 | CARD_C1_V9.md line 53 |
| C1.S03 | 14 | 3455 to 3468 | CARD_C1_V9.md line 54 |
| C1.S04 | 14 | 3469 to 3482 | CARD_C1_V9.md line 55 |
| C1.S05 | 14 | 3483 to 3496 | CARD_C1_V9.md line 56 |
| C1.S06 | 14 | 3497 to 3510 | CARD_C1_V9.md line 57 |
| C1.S07 | 14 | 3511 to 3524 | CARD_C1_V9.md line 58 |
| C1.S08 | 14 | 3525 to 3538 | CARD_C1_V9.md line 59 |
| C1.S09 | 14 | 3539 to 3552 | CARD_C1_V9.md line 60 |
| C1.S10 | 14 | 3553 to 3566 | CARD_C1_V9.md line 61 |
| C1.S11 | 14 | 3567 to 3580 | CARD_C1_V9.md line 62 |
| C1.S12 | 14 | 3581 to 3594 | CARD_C1_V9.md line 63 |
| C1.S13 | 14 | 3595 to 3608 | CARD_C1_V9.md line 64 |
| C1.S14 | 14 | 3609 to 3622 | CARD_C1_V9.md line 65 |
| C1.S15 | 14 | 3623 to 3636 | CARD_C1_V9.md line 66 |
| C1.S16 | 14 | 3637 to 3650 | CARD_C1_V9.md line 67 |
| C1.S17 | 14 | 3651 to 3664 | CARD_C1_V9.md line 68 |
| C1.S18 | 14 | 3665 to 3678 | CARD_C1_V9.md line 69 |
| C1.S19 | 14 | 3679 to 3692 | CARD_C1_V9.md line 70 |
| C1.S20 | 14 | 3693 to 3706 | CARD_C1_V9.md line 71 |
| C1.S21 | 14 | 3707 to 3720 | CARD_C1_V9.md line 72 |
| C1.S22 | 14 | 3721 to 3734 | CARD_C1_V9.md line 73 |
| C1.S23 | 14 | 3735 to 3748 | CARD_C1_V9.md line 74 |
| C1.S24 | 14 | 3749 to 3762 | CARD_C1_V9.md line 75 |
| C10.S01 | 21 | 3763 to 3783 | CARD_C10_V2.md line (no settings row) |
| C10.S02 | 21 | 3784 to 3804 | CARD_C10_V2.md line (no settings row) |
| C10.S03 | 21 | 3805 to 3825 | CARD_C10_V2.md line (no settings row) |
| C10.S04 | 21 | 3826 to 3846 | CARD_C10_V2.md line (no settings row) |
| C10.S05 | 21 | 3847 to 3867 | CARD_C10_V2.md line (no settings row) |
| C10.S06 | 21 | 3868 to 3888 | CARD_C10_V2.md line (no settings row) |
| C10.S07 | 21 | 3889 to 3909 | CARD_C10_V2.md line (no settings row) |
| C10.S08 | 21 | 3910 to 3930 | CARD_C10_V2.md line (no settings row) |
| C10.S09 | 21 | 3931 to 3951 | CARD_C10_V2.md line (no settings row) |
| C10.S10 | 21 | 3952 to 3972 | CARD_C10_V2.md line (no settings row) |
| C10.S11 | 21 | 3973 to 3993 | CARD_C10_V2.md line (no settings row) |
| C10.S12 | 21 | 3994 to 4014 | CARD_C10_V2.md line (no settings row) |
| C10.S13 | 21 | 4015 to 4035 | CARD_C10_V2.md line (no settings row) |
| C10.S14 | 21 | 4036 to 4056 | CARD_C10_V2.md line (no settings row) |
| C10.S15 | 21 | 4057 to 4077 | CARD_C10_V2.md line (no settings row) |
| C10.S16 | 21 | 4078 to 4098 | CARD_C10_V2.md line (no settings row) |
| C10.S17 | 21 | 4099 to 4119 | CARD_C10_V2.md line (no settings row) |
| C10.S18 | 21 | 4120 to 4140 | CARD_C10_V2.md line (no settings row) |
| C10.S19 | 21 | 4141 to 4161 | CARD_C10_V2.md line (no settings row) |
| C10.S20 | 21 | 4162 to 4182 | CARD_C10_V2.md line (no settings row) |
| C10.S21 | 21 | 4183 to 4203 | CARD_C10_V2.md line (no settings row) |
| C10.S22 | 21 | 4204 to 4224 | CARD_C10_V2.md line (no settings row) |
| C10.S23 | 21 | 4225 to 4245 | CARD_C10_V2.md line (no settings row) |
| C10.S24 | 21 | 4246 to 4266 | CARD_C10_V2.md line (no settings row) |
| C10.S25 | 21 | 4267 to 4287 | CARD_C10_V2.md line (no settings row) |
| C10.S26 | 21 | 4288 to 4308 | CARD_C10_V2.md line (no settings row) |
| C10.S27 | 21 | 4309 to 4329 | CARD_C10_V2.md line (no settings row) |
| C10.S28 | 21 | 4330 to 4350 | CARD_C10_V2.md line (no settings row) |
| C10.S29 | 21 | 4351 to 4371 | CARD_C10_V2.md line (no settings row) |
| C10.S30 | 21 | 4372 to 4392 | CARD_C10_V2.md line (no settings row) |
| C10.S31 | 21 | 4393 to 4413 | CARD_C10_V2.md line (no settings row) |
| C10.S32 | 21 | 4414 to 4434 | CARD_C10_V2.md line (no settings row) |
| C10.S33 | 21 | 4435 to 4455 | CARD_C10_V2.md line (no settings row) |
| C10.S34 | 21 | 4456 to 4476 | CARD_C10_V2.md line (no settings row) |
| C10.S35 | 21 | 4477 to 4497 | CARD_C10_V2.md line (no settings row) |
| C10.S36 | 21 | 4498 to 4518 | CARD_C10_V2.md line (no settings row) |
| C10.S37 | 21 | 4519 to 4539 | CARD_C10_V2.md line (no settings row) |
| C10.S38 | 21 | 4540 to 4560 | CARD_C10_V2.md line (no settings row) |
| C10.S39 | 21 | 4561 to 4581 | CARD_C10_V2.md line (no settings row) |
| C10.S40 | 21 | 4582 to 4602 | CARD_C10_V2.md line (no settings row) |
| C10.S41 | 21 | 4603 to 4623 | CARD_C10_V2.md line (no settings row) |
| C10.S42 | 21 | 4624 to 4644 | CARD_C10_V2.md line (no settings row) |
| C10.S43 | 21 | 4645 to 4665 | CARD_C10_V2.md line (no settings row) |
| C10.S44 | 21 | 4666 to 4686 | CARD_C10_V2.md line (no settings row) |
| C10.S45 | 21 | 4687 to 4707 | CARD_C10_V2.md line (no settings row) |
| C10.S46 | 21 | 4708 to 4728 | CARD_C10_V2.md line (no settings row) |
| C10.S47 | 21 | 4729 to 4749 | CARD_C10_V2.md line (no settings row) |
| C10.S48 | 21 | 4750 to 4770 | CARD_C10_V2.md line (no settings row) |
| C10.S49 | 21 | 4771 to 4791 | CARD_C10_V2.md line (no settings row) |
| C10.S50 | 21 | 4792 to 4812 | CARD_C10_V2.md line (no settings row) |
| C10.S51 | 21 | 4813 to 4833 | CARD_C10_V2.md line (no settings row) |
| C10.S52 | 21 | 4834 to 4854 | CARD_C10_V2.md line (no settings row) |
| C10.S53 | 21 | 4855 to 4875 | CARD_C10_V2.md line (no settings row) |
| C10.S54 | 21 | 4876 to 4896 | CARD_C10_V2.md line (no settings row) |
| C10.S55 | 21 | 4897 to 4917 | CARD_C10_V2.md line (no settings row) |
| C10.S56 | 21 | 4918 to 4938 | CARD_C10_V2.md line (no settings row) |
| C10.S57 | 21 | 4939 to 4959 | CARD_C10_V2.md line (no settings row) |
| C11.S01 | 17 | 4960 to 4976 | CARD_C11_V2.md line 45 |
| C11.S02 | 17 | 4977 to 4993 | CARD_C11_V2.md line 46 |
| C11.S03 | 17 | 4994 to 5010 | CARD_C11_V2.md line 47 |
| C11.S04 | 17 | 5011 to 5027 | CARD_C11_V2.md line 48 |
| C11.S05 | 17 | 5028 to 5044 | CARD_C11_V2.md line 49 |
| C11.S06 | 17 | 5045 to 5061 | CARD_C11_V2.md line 50 |
| C11.S07 | 17 | 5062 to 5078 | CARD_C11_V2.md line 51 |
| C11.S08 | 17 | 5079 to 5095 | CARD_C11_V2.md line 52 |
| C12.S01 | 13 | 5096 to 5108 | CARD_C12_V3.md line 43 |
| C12.S02 | 13 | 5109 to 5121 | CARD_C12_V3.md line 44 |
| C13.S01 | 16 | 5122 to 5137 | CARD_C13_V3.md line 41 |
| C13.S02 | 16 | 5138 to 5153 | CARD_C13_V3.md line 42 |
| C13.S03 | 16 | 5154 to 5169 | CARD_C13_V3.md line 43 |
| C13.S04 | 16 | 5170 to 5185 | CARD_C13_V3.md line 44 |
| C13.S05 | 16 | 5186 to 5201 | CARD_C13_V3.md line 45 |
| C2.S01 | 15 | 5202 to 5216 | CARD_C2_V6.md line 47 |
| C2.S02 | 15 | 5217 to 5231 | CARD_C2_V6.md line 48 |
| C2.S03 | 15 | 5232 to 5246 | CARD_C2_V6.md line 49 |
| C2.S04 | 15 | 5247 to 5261 | CARD_C2_V6.md line 50 |
| C2.S05 | 15 | 5262 to 5276 | CARD_C2_V6.md line 51 |
| C2.S06 | 15 | 5277 to 5291 | CARD_C2_V6.md line 52 |
| C2.S07 | 15 | 5292 to 5306 | CARD_C2_V6.md line 53 |
| C2.S08 | 15 | 5307 to 5321 | CARD_C2_V6.md line 54 |
| C2.S09 | 15 | 5322 to 5336 | CARD_C2_V6.md line 55 |
| C2.S10 | 15 | 5337 to 5351 | CARD_C2_V6.md line 56 |
| C3.S01 | 14 | 5352 to 5365 | CARD_C3_V5.md line 39 |
| C3.S02 | 14 | 5366 to 5379 | CARD_C3_V5.md line 40 |
| C3.S03 | 14 | 5380 to 5393 | CARD_C3_V5.md line 41 |
| C3.S04 | 14 | 5394 to 5407 | CARD_C3_V5.md line 42 |
| C3.S05 | 14 | 5408 to 5421 | CARD_C3_V5.md line 43 |
| C3.S06 | 14 | 5422 to 5435 | CARD_C3_V5.md line 44 |
| C3.S07 | 14 | 5436 to 5449 | CARD_C3_V5.md line 45 |
| C3.S08 | 14 | 5450 to 5463 | CARD_C3_V5.md line 46 |
| C3.S09 | 14 | 5464 to 5477 | CARD_C3_V5.md line 47 |
| C3.S10 | 14 | 5478 to 5491 | CARD_C3_V5.md line 48 |
| C4.S01 | 15 | 5492 to 5506 | CARD_C4_V2.md line 52 |
| C4.S02 | 15 | 5507 to 5521 | CARD_C4_V2.md line 53 |
| C4.S03 | 15 | 5522 to 5536 | CARD_C4_V2.md line 54 |
| C4.S04 | 15 | 5537 to 5551 | CARD_C4_V2.md line 55 |
| C4.S05 | 15 | 5552 to 5566 | CARD_C4_V2.md line 56 |
| C4.S06 | 15 | 5567 to 5581 | CARD_C4_V2.md line 57 |
| C4.S07 | 15 | 5582 to 5596 | CARD_C4_V2.md line 58 |
| C4.S08 | 15 | 5597 to 5611 | CARD_C4_V2.md line 59 |
| C4.S09 | 15 | 5612 to 5626 | CARD_C4_V2.md line 60 |
| C4.S10 | 15 | 5627 to 5641 | CARD_C4_V2.md line 61 |
| C4.S11 | 15 | 5642 to 5656 | CARD_C4_V2.md line 62 |
| C5.S01 | 15 | 5657 to 5671 | CARD_C5_V6.md line 49 |
| C5.S02 | 15 | 5672 to 5686 | CARD_C5_V6.md line 50 |
| C5.S03 | 15 | 5687 to 5701 | CARD_C5_V6.md line 51 |
| C5.S04 | 15 | 5702 to 5716 | CARD_C5_V6.md line 52 |
| C5.S05 | 15 | 5717 to 5731 | CARD_C5_V6.md line 53 |
| C5.S06 | 15 | 5732 to 5746 | CARD_C5_V6.md line 54 |
| C5.S07 | 15 | 5747 to 5761 | CARD_C5_V6.md line 55 |
| C5.S08 | 15 | 5762 to 5776 | CARD_C5_V6.md line 56 |
| C5.S09 | 15 | 5777 to 5791 | CARD_C5_V6.md line 57 |
| C5.S10 | 15 | 5792 to 5806 | CARD_C5_V6.md line 58 |
| C6.S01 | 19 | 5807 to 5825 | CARD_C6_V4.md line 59 |
| C6.S02 | 19 | 5826 to 5844 | CARD_C6_V4.md line 60 |
| C6.S03 | 19 | 5845 to 5863 | CARD_C6_V4.md line 61 |
| C6.S04 | 19 | 5864 to 5882 | CARD_C6_V4.md line 62 |
| C6.S05 | 19 | 5883 to 5901 | CARD_C6_V4.md line 63 |
| C6.S06 | 19 | 5902 to 5920 | CARD_C6_V4.md line 64 |
| C6.S07 | 19 | 5921 to 5939 | CARD_C6_V4.md line 65 |
| C6.S08 | 19 | 5940 to 5958 | CARD_C6_V4.md line 66 |
| C6.S09 | 19 | 5959 to 5977 | CARD_C6_V4.md line 67 |
| C6.S10 | 19 | 5978 to 5996 | CARD_C6_V4.md line 68 |
| C6.S11 | 19 | 5997 to 6015 | CARD_C6_V4.md line 69 |
| C6.S12 | 19 | 6016 to 6034 | CARD_C6_V4.md line 70 |
| C7.S01 | 15 | 6035 to 6049 | CARD_C7_V2.md line 54 |
| C7.S02 | 15 | 6050 to 6064 | CARD_C7_V2.md line 55 |
| C7.S03 | 15 | 6065 to 6079 | CARD_C7_V2.md line 56 |
| C7.S04 | 15 | 6080 to 6094 | CARD_C7_V2.md line 57 |
| C7.S05 | 15 | 6095 to 6109 | CARD_C7_V2.md line 58 |
| C7.S06 | 15 | 6110 to 6124 | CARD_C7_V2.md line 59 |
| C7.S07 | 15 | 6125 to 6139 | CARD_C7_V2.md line 60 |
| C7.S08 | 15 | 6140 to 6154 | CARD_C7_V2.md line 61 |
| C8.S01 | 19 | 6155 to 6173 | CARD_C8_V2.md line 47 |
| C8.S02 | 19 | 6174 to 6192 | CARD_C8_V2.md line 48 |
| C8.S03 | 19 | 6193 to 6211 | CARD_C8_V2.md line 49 |
| C8.S04 | 19 | 6212 to 6230 | CARD_C8_V2.md line 50 |
| C8.S05 | 19 | 6231 to 6249 | CARD_C8_V2.md line 51 |
| C8.S06 | 19 | 6250 to 6268 | CARD_C8_V2.md line 52 |
| C9.S01 | 18 | 6269 to 6286 | CARD_C9_V2.md line (no settings row) |
| C9.S02 | 18 | 6287 to 6304 | CARD_C9_V2.md line (no settings row) |
| C9.S03 | 18 | 6305 to 6322 | CARD_C9_V2.md line (no settings row) |
| C9.S04 | 18 | 6323 to 6340 | CARD_C9_V2.md line (no settings row) |
| C9.S05 | 18 | 6341 to 6358 | CARD_C9_V2.md line (no settings row) |
| C9.S06 | 18 | 6359 to 6376 | CARD_C9_V2.md line (no settings row) |
| C9.S07 | 18 | 6377 to 6394 | CARD_C9_V2.md line (no settings row) |
| C9.S08 | 18 | 6395 to 6412 | CARD_C9_V2.md line (no settings row) |
| C9.S09 | 18 | 6413 to 6430 | CARD_C9_V2.md line (no settings row) |
| C9.S10 | 18 | 6431 to 6448 | CARD_C9_V2.md line (no settings row) |
| C9.S11 | 18 | 6449 to 6466 | CARD_C9_V2.md line (no settings row) |
| C9.S12 | 18 | 6467 to 6484 | CARD_C9_V2.md line (no settings row) |
| C9.S13 | 18 | 6485 to 6502 | CARD_C9_V2.md line (no settings row) |
| C9.S14 | 18 | 6503 to 6520 | CARD_C9_V2.md line (no settings row) |
| C9.S15 | 18 | 6521 to 6538 | CARD_C9_V2.md line (no settings row) |
| C9.S16 | 18 | 6539 to 6556 | CARD_C9_V2.md line (no settings row) |
| C9.S17 | 18 | 6557 to 6574 | CARD_C9_V2.md line (no settings row) |
| C9.S18 | 18 | 6575 to 6592 | CARD_C9_V2.md line (no settings row) |
| C9.S19 | 18 | 6593 to 6610 | CARD_C9_V2.md line (no settings row) |
| C9.S20 | 18 | 6611 to 6628 | CARD_C9_V2.md line (no settings row) |
| C9.S21 | 18 | 6629 to 6646 | CARD_C9_V2.md line (no settings row) |
| C9.S22 | 18 | 6647 to 6664 | CARD_C9_V2.md line (no settings row) |
| C9.S23 | 18 | 6665 to 6682 | CARD_C9_V2.md line (no settings row) |
| C9.S24 | 18 | 6683 to 6700 | CARD_C9_V2.md line (no settings row) |
| C9.S25 | 18 | 6701 to 6718 | CARD_C9_V2.md line (no settings row) |
| C9.S26 | 18 | 6719 to 6736 | CARD_C9_V2.md line (no settings row) |
| C9.S27 | 18 | 6737 to 6754 | CARD_C9_V2.md line (no settings row) |
| C9.S28 | 18 | 6755 to 6772 | CARD_C9_V2.md line (no settings row) |
| C9.S29 | 18 | 6773 to 6790 | CARD_C9_V2.md line (no settings row) |
| C9.S30 | 18 | 6791 to 6808 | CARD_C9_V2.md line (no settings row) |
| D1.S01 | 14 | 6809 to 6822 | CARD_D1_V1.md line 39 |
| D1.S02 | 14 | 6823 to 6836 | CARD_D1_V1.md line 40 |
| D1.S03 | 14 | 6837 to 6850 | CARD_D1_V1.md line 41 |
| D1.S04 | 14 | 6851 to 6864 | CARD_D1_V1.md line 42 |
| D1.S05 | 14 | 6865 to 6878 | CARD_D1_V1.md line 43 |
| D1.S06 | 14 | 6879 to 6892 | CARD_D1_V1.md line 44 |
| D1.S07 | 14 | 6893 to 6906 | CARD_D1_V1.md line 45 |
| D1.S08 | 14 | 6907 to 6920 | CARD_D1_V1.md line 46 |
| D1.S09 | 14 | 6921 to 6934 | CARD_D1_V1.md line 47 |
| D1.S10 | 14 | 6935 to 6948 | CARD_D1_V1.md line 48 |
| D2.S01 | 17 | 6949 to 6965 | CARD_D2_V1.md line 42 |
| D2.S02 | 17 | 6966 to 6982 | CARD_D2_V1.md line 43 |
| D2.S03 | 17 | 6983 to 6999 | CARD_D2_V1.md line 44 |
| D2.S04 | 17 | 7000 to 7016 | CARD_D2_V1.md line 45 |
| D2.S05 | 17 | 7017 to 7033 | CARD_D2_V1.md line 46 |
| D3.S01 | 18 | 7034 to 7051 | CARD_D3_V4.md line 49 |
| D3.S02 | 18 | 7052 to 7069 | CARD_D3_V4.md line 50 |
| D3.S03 | 18 | 7070 to 7087 | CARD_D3_V4.md line 51 |
| D3.S04 | 18 | 7088 to 7105 | CARD_D3_V4.md line 52 |
| D3.S05 | 18 | 7106 to 7123 | CARD_D3_V4.md line 53 |
| D3.S06 | 18 | 7124 to 7141 | CARD_D3_V4.md line 54 |
| D3.S07 | 18 | 7142 to 7159 | CARD_D3_V4.md line 55 |
| D3.S08 | 18 | 7160 to 7177 | CARD_D3_V4.md line 56 |
| D3.S09 | 18 | 7178 to 7195 | CARD_D3_V4.md line 57 |
| D3.S10 | 18 | 7196 to 7213 | CARD_D3_V4.md line 58 |
| D3.S11 | 18 | 7214 to 7231 | CARD_D3_V4.md line 59 |
| D3.S12 | 18 | 7232 to 7249 | CARD_D3_V4.md line 60 |
| D3.S13 | 18 | 7250 to 7267 | CARD_D3_V4.md line 61 |
| D3.S14 | 18 | 7268 to 7285 | CARD_D3_V4.md line 62 |
| D3.S15 | 18 | 7286 to 7303 | CARD_D3_V4.md line 63 |
| D3.S16 | 18 | 7304 to 7321 | CARD_D3_V4.md line 64 |
| D3.S17 | 18 | 7322 to 7339 | CARD_D3_V4.md line 65 |
| D4.S01 | 16 | 7340 to 7355 | CARD_D4_V3.md line 46 |
| D4.S02 | 16 | 7356 to 7371 | CARD_D4_V3.md line 47 |
| D4.S03 | 16 | 7372 to 7387 | CARD_D4_V3.md line 48 |
| D4.S04 | 16 | 7388 to 7403 | CARD_D4_V3.md line 49 |
| D4.S05 | 16 | 7404 to 7419 | CARD_D4_V3.md line 50 |
| D4.S06 | 16 | 7420 to 7435 | CARD_D4_V3.md line 51 |
| D4.S07 | 16 | 7436 to 7451 | CARD_D4_V3.md line 52 |
| D4.S08 | 16 | 7452 to 7467 | CARD_D4_V3.md line 53 |
| D4.S09 | 16 | 7468 to 7483 | CARD_D4_V3.md line 54 |
| D4.S10 | 16 | 7484 to 7499 | CARD_D4_V3.md line 55 |
| D4.S11 | 16 | 7500 to 7515 | CARD_D4_V3.md line 56 |
| D4.S12 | 16 | 7516 to 7531 | CARD_D4_V3.md line 57 |
| D5.S01 | 17 | 7532 to 7548 | CARD_D5_V1.md line 42 |
| E1.S01 | 20 | 7549 to 7568 | CARD_E1_V5.md line 60 |
| E1.S02 | 20 | 7569 to 7588 | CARD_E1_V5.md line 61 |
| E1.S03 | 20 | 7589 to 7608 | CARD_E1_V5.md line 62 |
| E1.S04 | 20 | 7609 to 7628 | CARD_E1_V5.md line 63 |
| E1.S05 | 20 | 7629 to 7648 | CARD_E1_V5.md line 64 |
| E1.S06 | 20 | 7649 to 7668 | CARD_E1_V5.md line 65 |
| E1.S07 | 20 | 7669 to 7688 | CARD_E1_V5.md line 66 |
| E1.S08 | 20 | 7689 to 7708 | CARD_E1_V5.md line 67 |
| E2.S01 | 17 | 7709 to 7725 | CARD_E2_V1.md line 48 |
| E2.S02 | 17 | 7726 to 7742 | CARD_E2_V1.md line 49 |
| E2.S03 | 17 | 7743 to 7759 | CARD_E2_V1.md line 50 |
| E2.S04 | 17 | 7760 to 7776 | CARD_E2_V1.md line 51 |
| E2.S05 | 17 | 7777 to 7793 | CARD_E2_V1.md line 52 |
| E2.S06 | 17 | 7794 to 7810 | CARD_E2_V1.md line 53 |
| E2.S07 | 17 | 7811 to 7827 | CARD_E2_V1.md line 54 |
| E3.S01 | 16 | 7828 to 7843 | CARD_E3_V1.md line 43 |
| E3.S02 | 16 | 7844 to 7859 | CARD_E3_V1.md line 44 |
| E3.S03 | 16 | 7860 to 7875 | CARD_E3_V1.md line 45 |
| Z1.S01 | 12 | 7876 to 7887 | CARD_Z1_V2.md line 40 |
| Z1.S02 | 12 | 7888 to 7899 | CARD_Z1_V2.md line 41 |
| Z1.S03 | 12 | 7900 to 7911 | CARD_Z1_V2.md line 42 |
| Z1.S04 | 12 | 7912 to 7923 | CARD_Z1_V2.md line 43 |
| Z1.S05 | 12 | 7924 to 7935 | CARD_Z1_V2.md line 44 |
| Z1.S06 | 12 | 7936 to 7947 | CARD_Z1_V2.md line 45 |
| Z1.S07 | 12 | 7948 to 7959 | CARD_Z1_V2.md line 46 |
| Z1.S08 | 12 | 7960 to 7971 | CARD_Z1_V2.md line 47 |
| Z1.S09 | 12 | 7972 to 7983 | CARD_Z1_V2.md line 48 |
| Z1.S10 | 12 | 7984 to 7995 | CARD_Z1_V2.md line 49 |
| Z1.S11 | 12 | 7996 to 8007 | CARD_Z1_V2.md line 50 |
| Z1.S12 | 12 | 8008 to 8019 | CARD_Z1_V2.md line 51 |
| Z1.S13 | 12 | 8020 to 8031 | CARD_Z1_V2.md line 52 |
| Z2.S01 | 15 | 8032 to 8046 | CARD_Z2_V3.md line 40 |
| Z2.S02 | 15 | 8047 to 8061 | CARD_Z2_V3.md line 41 |
| Z2.S03 | 15 | 8062 to 8076 | CARD_Z2_V3.md line 42 |
| Z2.S04 | 15 | 8077 to 8091 | CARD_Z2_V3.md line 43 |
| Z2.S05 | 15 | 8092 to 8106 | CARD_Z2_V3.md line 44 |
| Z3.S01 | 15 | 8107 to 8121 | CARD_Z3_V2.md line 42 |
| Z3.S02 | 15 | 8122 to 8136 | CARD_Z3_V2.md line 43 |

Notes, each with its source:
- Every name follows the card's processing rules (part 3, lines 277 to 319), with edition 4's rule 20 (lines 48 to 54) and edition 5's rules 21 and 22 (lines 7 to 16).
- The settings of each input producer, with their levels and cases: the five part cards and, for A1, C13, B2 and E1, card part 1 (the tables of section 1).
- Fifths: HEALTH's names are fifths NO and once a day in the register (every row of METRIC_CLOCK_FIFTHS_V2 lines 1239 to 8136).
- The '.empty.<R>' patterns: one per empty reason of the input's card, so their counts differ by input (card line 250).
- Ruling 5 (DEFINITIONS_OWED_20261005.md bf5c67a0c8af4b52): no row of that file is this producer's.

## 3. Inputs (card part 2, lines 229 to 276)

- Part 2's headings: **Inputs** line 231; **Outputs** line 244.
- Producers it needs in a day build (V23 column needs, read from their built parts): A1,A2,A4,A5,A6,A7,B1,B2,B3,C1,C2,C3,C4,C5,C6,C7,C8,C9,C10,C11,C12,C13,D1,D2,D3,D4,D5,E1,E2,E3,Z1,Z2,Z3,LEVELS.
- Producer code its edition names (grep of code/prod_HEALTH_v5.py): prod_A1_v1 (NOT the edition in force: prod_A1_v2.py); prod_HEALTH_v1 (NOT the edition in force: prod_HEALTH_v5.py); prod_HEALTH_v2 (NOT the edition in force: prod_HEALTH_v5.py); prod_HEALTH_v3 (NOT the edition in force: prod_HEALTH_v5.py); prod_HEALTH_v4 (NOT the edition in force: prod_HEALTH_v5.py); prod_LEVELS_v1 (NOT the edition in force: prod_LEVELS_v8.py); prod_stamper_v2.
- Its driver work_H1/tools/drive_l0b_HEALTH_v5c.py (sha16 on disk 2aaa1b86988b468e) names: prod_HEALTH_v5 (the edition in force).
- Code of code/ it imports: paths_v1.py e76599a8904cc60c, prod_A1_v1.py a3a48073381fae4a, prod_LEVELS_v1.py c75831b5989c5694, prod_stamper_v2.py 3dbca3dc161f813a.
- Settings files its code names: SETTINGS_HEALTH_V2.tsv, SETTINGS_HEALTH_V3.tsv, SETTINGS_HEALTH_V4.tsv, SETTINGS_HEALTH_V5.tsv, SETTINGS_LEVELS_V1.tsv.
- The E5 file, an argument as the settings file is (card line 9; None reads it): registers/HEALTH_E5_V1.tsv 216c40175cb83d65, 119 rows of kind coin_level (rule 21) and 2 of kind dead_witness (rule 22, line 13).
- The inputs of the 21 Jul final (volat_l0b/20260721 = 20260721_r6, parts/HEALTH.inputs.tsv, byte-equal to 20260721_r5's), 6 rows; by kind: driver 2, edition 1, job 1, settings 1, writer 1. The first 40:

| kind | name | sha16 |
|---|---|---|
| job | 7030 | - |
| driver | drive_l0b_HEALTH_v5c.py | 2aaa1b86988b468e |
| driver | day_build_v30.py | 8ffa5df3558da5a6 |
| edition | prod_HEALTH_v5.py | 38603063fcac86d6 |
| settings | SETTINGS_HEALTH_V5.tsv | e93ff58861d9cac7 |
| writer | l0b_write_v2.py | 42623d6e674bd988 |

## 4. Outputs (card part 2, lines 229 to 276)

- Part 2's output lines: **Outputs** line 244.
- Files of a built day, in volat_l0b/<D> (the form: registers/UI_DATA_INTERFACE_V2.md d11555ed2dc665d1, section 2): HEALTH.tsv.gz; parts/HEALTH.manifest.tsv (the name list); parts/HEALTH.inputs.tsv; by_coin/<COIN>.tsv.gz; MANIFEST_<D>.tsv and SEAL_<D>.tsv.
- Size, from parts/HEALTH.manifest.tsv of each day folder: 199,566 rows, 6,898 names, 51 coins on 20260720, 20260721; 191,702 rows, 6,898 names, 49 coins on 20260917.
- registers/UI_DATA_INTERFACE_V2.md lines naming HEALTH: 196, 283, 290, 313, 395, 396, 401, 402, 409, 468, 490, 671, 672, 673, 674, 675, 676, 677, 678, 679, 680, 681, 682, 683, 684, 685, 706.

## 5. How it is computed (card part 3, lines 277 to 319; rule 20 lines 48 to 54; rules 21 and 22 lines 7 to 16)

- Part 3's headings: **Source.** line 279; **Processing.** line 281; **Open choices** line 307.
- Edition 4's rule 20: lines 48 to 54; edition 5's rules 21 and 22: lines 7 to 16 (in the code: the lines marked '# M:r21_' and '# M:r22_' in code/prod_HEALTH_v5.py, grep).
- In the code: 64 lines marked '# M:' (63 different names) in code/prod_HEALTH_v5.py (grep).
- Lines of the card holding the word OPEN: 20, 21, 22, 66, 143, 179, 181, 193, 236, 290, 293, 294, 296, 297, 298, 303, 308, 309, 310, 311, 312, 313, 314, 315, 316, 317, 318, 453, 522.

## 6. Edge cases (card part 4, lines 320 to 428; edition 5's lines 24 to 34; the part cards' case tables; registers/EDGES_HEALTH_V5.tsv 603f589e8bf5dc0e)

- 211 rows in EDGES_HEALTH_V5.tsv: 17 shared input cases (N ids), 194 own cases (E ids).
- By source (ids counted 15:5xZ): 92 of the base (registers/EDGES_HEALTH_V5_BASE.tsv: EDGES_HEALTH_V3.tsv's 85 and edition 5's E64 to E70, card lines 24 to 34), then each part's own: P1 24 (E1nn), P2 27 (E2nn), P3 26 (E3nn), P4 21 (E4nn), P5 21 (E5nn), merged by code/merge_health_v2.py (card line 5); each part's case table: section 1.
- Part 4's headings: **HEALTH's own cases:** line 346; **Edition 2: the cases of the new inputs (C13, B2, E1) and of the input as a setti** line 383; **Edition 3: an input with rows per fire or per day (rule 1, gap e of edition 2):** line 421.
- Per name pattern or family: section 2.
- The check: code/edges_check_v14.py e19171305bb52189 with --card (case ids E<n> or N<n>).

## 7. Tests (card part 5, lines 429 to 445, 446 to 461; edition 5's tests lines 36 to 38; edition 4's part 0 lines 75 to 88; the part cards' results)

Every row of the card's test tables (edition 3's part 5, edition 2's part 5 kept, edition 4's part 0) and edition 5's test line (the first cell, its line, and the card's words, quoted, cut at 200 characters):

| test | card line | the card says |
|---|---|---|
| T1 Edge cases | 433 | "the 85 cases of EDGES_HEALTH_V3.tsv through prod_HEALTH_v3 (prove_HEALTH_v3.py, job 5150 on the Mac, 6 workers, plants health3_plants_final_r1); before it 10 cases in the workspace (E23, E28, E30, E41" |
| Breaks | 434 | "one rule changed in memory, applied ONCE in each pool worker by the pool's initializer (edition 2 applied it at every case, so a break wrapped the one before) / every break fails / level_of_producer (" |
| T2 Two readings | 435 | "each case through code/oracle_HEALTH_v3.py (producers and stale reasons read from the settings file, reasons from each input's card), edges_check_v14.py --card / ALL EXPECTATIONS HOLD and PASS / SELFT" |
| T3 Real days | 436 | "edition 2's T3 days: C13, B2 and E1 on 17 Sep, 28 Jul, 16 Sep, 27 Jul, 18 Aug, 19 Aug, from job 5075's cached rows (jobs 5151, 5152, 5153): every output against the recompute written apart (oracle_HEA" |
| T4 Stamps and empties | 437 | "every row of each day() through stamp_rows / the 8 stamps filled; known_at never after as_of; the stamper refuses 2 of 2 / PASS on 18 input days: 51,792 stamps (C13 21,000, B2 9,056, E1 21,736), 0 fau" |
| T5 Same bytes | 438 | "day() twice / the same hash, and edition 2's / C13: 17 Sep 6c6611219ab2550c, 28 Jul 0f95bc9009063a18, 16 Sep 16bfcd188cc883a2, 27 Jul 942f22630032b409, 18 Aug e48feb27ce759f37, 19 Aug 14ca0142edc30167" |
| T6 Levels | 439 | "edition 2's (part 1), unchanged /  / kept: no input added in edition 3" |
| T1 Edge cases | 450 | "each case through prod_HEALTH_v2 (code/prove_HEALTH_v2.py): a case planted as files is written as real Tardis files by plant_A1_v1.py and read by A1 inside HEALTH, with the expected list; a case plant" |
| Breaks | 451 | "one rule of the producer changed in memory (prove_HEALTH_v2.py --break, applied in the pool worker at the start of each case, so every worker has it) / every break fails / in the new input reading: st" |
| T2 Two readings | 452 | "each case through the independent reading code/oracle_HEALTH_v2.py (written from this card; the reasons read from each input's card), checked by edges_check_v14.py --card / it equals the hand answer /" |
| T3 Real days | 453 | "C13, B2 and E1 on the 6 standard days (job 5117 on the Mac, the final bytes; before it jobs 5078, 5084 and 5086 on the drafts, the same code and the same hashes): every output of every pair against a " |
| T4 Stamps and empties | 454 | "every row of each timed day() through stamp_rows / the 8 stamps filled; known_at never after as_of; the stamper refuses a value beside a reason and a known_at after as_of / PASS on 18 input days (3 in" |
| T5 Same bytes | 455 | "day() run twice / the same hash / C13: 17 Sep 6c6611219ab2550c, 28 Jul 0f95bc9009063a18, 16 Sep 16bfcd188cc883a2, 27 Jul 942f22630032b409, 18 Aug e48feb27ce759f37, 19 Aug 14ca0142edc30167. B2: 5ed8453" |
| T6 Levels | 456 | "part 1 / the levels measured and the states of the 6 days written / written (part 1)" |
| edition 5: T1, T2 and the breaks on the drafts; where the runner's tests are | 38 | "In the workspace on the drafts (work_H2/e5/d2 and d3): the reading oracle_HEALTH_v5 gives every hand answer, flag and stated variant of V3's 85 cases and E64 to E70 (163 targets, 0 faults); T1 on E64 " |
| edition 4, part 0: T1 Edge cases | 79 | "the 85 cases of EDGES_HEALTH_V3.tsv through prod_HEALTH_v4 with --settings SETTINGS_HEALTH_V3.tsv (job 5950 on the Mac, 6 workers, plants health4_plants_p0_r1); before it 10 cases in the workspace (E2" |
| edition 4, part 0: Breaks | 80 | "edition 3's two, applied once in each pool worker after the settings file / each fails as in edition 3 / level_of_producer: FAIL (7): N3a A1.S07, N3b A1.S12, E30 and E31 C13.S05, E41 and E45 B2.S03, E" |
| edition 4, part 0: T2 Two readings | 81 | "edges_check_v14.py through prove_HEALTH_v4.py --t2, pointed at SETTINGS_HEALTH_V3.tsv and EDGES_HEALTH_V3.tsv, the reading oracle_HEALTH_v4 (the newest beside the checker) / ALL EXPECTATIONS HOLD and " |
| edition 4, part 0: T3 against edition 3 | 82 | "C13, B2, E1 on 17 Sep, 28 Jul, 16 Sep, 27 Jul, 18 Aug, 19 Aug from job 5075's cached rows (job 5950): every output against oracle_HEALTH_v4.health on the same rows, the step 1 measure, and prod_HEALTH" |
| edition 4, part 0: T4 Stamps | 83 | "every row through stamp_rows / 8 stamps, known_at never after as_of, 2 refusals / PASS on 18 input days, 0 faults, refused 2 of 2 on each" |
| edition 4, part 0: T5 Same bytes | 84 | "day() twice / the same hash, and edition 3's / C13: 17 Sep 6c6611219ab2550c, 28 Jul 0f95bc9009063a18, 16 Sep 16bfcd188cc883a2, 27 Jul 942f22630032b409, 18 Aug e48feb27ce759f37, 19 Aug 14ca0142edc30167" |
| edition 4, part 0: Rule 20 | 85 | "in the workspace / refusals / no file named and no V4: refused (the default is missing); a missing file: refused; a file naming a setting twice: refused; use(V3): 29 settings, producers A1, B2, C13, E" |

The part cards' test rows (each part on edition 5; the first cell, its line in that part card, the words quoted, cut at 200 characters):

| part | test | part card line | the part card says |
|---|---|---|---|
| P1 | T2 Two readings | 85 | "prove_HEALTH_v5.py --t2 on SETTINGS_HEALTH_P1.tsv and EDGES_HEALTH_P1.tsv, CARD_HEALTH_V5.md joined with this card, edges_check_v14 e19171305bb52189, the reading oracle_HEALTH_v5 82b6dd16c9b341a0 / AL" |
| P1 | T1 Edge cases | 86 | "the 116 cases through prod_HEALTH_v5 (job 6062, 6 workers, plants ${DATA_DRIVE}/judge_scratch/health5_plants_P1_r1); before it the 24 part cases in the workspace (PASS) / every case exact / PASS: 1" |
| P1 | Breaks | 87 | "level_of_producer and stale_by_reason once in each pool worker; settings_v3 case by case on the 24 part cases (brk_cases_h1_v2.py 84151b3cdec312ee) / every break fails / level_of_producer: FAIL (26): " |
| P1 | T3 Real days | 88 | "A2, A4, A5, A6, A7 on 17 Sep and 20 Jul from the built l0b rows (prove_HEALTH_v5.py --real --l0b, jobs 6067 and 6068): against the recompute written apart (oracle_HEALTH_v5), the step 1 measure of job" |
| P1 | States | 89 | "the same runs / | every pair OK on both days. Flagged NO_LEVELS (0 all day, the 14 days not known): A5 16 (17 Sep) and 21 (20 Jul), A6 2 and 3" |
| P1 | T4 Stamps | 90 | "every row through stamp_rows / 8 stamps, known_at never after as_of, 2 refusals / PASS, 0 faults: 17 Sep A2 108, A4 108, A5 3,960, A6 21,186, A7 4,158; 20 Jul A2 108, A4 108, A5 4,120, A6 22,050, A7 4" |
| P1 | T5 Same bytes | 91 | "day() twice / the same hash / 17 Sep: A2 63424cd40d4232fb, A4 55f316cbc8315672, A5 6e348067741bd572, A6 71d390ed302a4db6, A7 e2dc4cbafd23ac2c. 20 Jul: A2 20b1b1e917059481, A4 c28f7ae315468891, A5 6bbd" |
| P2 | T2 Two readings | 90 | "prove_HEALTH_v5.py --t2 on SETTINGS_HEALTH_P2.tsv and EDGES_HEALTH_P2.tsv, CARD_HEALTH_V5.md joined with this card, edges_check_v14 e19171305bb52189, the reading oracle_HEALTH_v5 82b6dd16c9b341a0 / AL" |
| P2 | T1 Edge cases | 91 | "the 119 cases through prod_HEALTH_v5 (job 6063, 6 workers, plants ${DATA_DRIVE}/judge_scratch/health5_plants_P2_r1); before it the 27 part cases in the workspace (PASS) / every case exact / PASS: 1" |
| P2 | Breaks | 92 | "level_of_producer and stale_by_reason once in each pool worker; settings_v3 case by case on the 27 part cases (brk_cases_h1_v2.py 84151b3cdec312ee) / every break fails / level_of_producer: FAIL (25): " |
| P2 | T3 Real days | 93 | "B1, B3, E2, E3, Z1, Z2, Z3 on 17 Sep and 20 Jul from the built l0b rows (prove_HEALTH_v5.py --real --l0b, jobs 6069 and 6070): against the recompute written apart (oracle_HEALTH_v5), the step 1 measur" |
| P2 | States | 94 | "the same runs / | every pair OK on both days but Z2 on 17 Sep: S01 to S04 STOPPED (NO_FILE 1,440 of 1,440 in Z2's own rows), S05 OK. Flagged NO_LEVELS: B1 0 and 2 (17 Sep, 20 Jul), E2 48 and 50, Z1 6 " |
| P2 | T4 Stamps | 95 | "every row through stamp_rows / 8 stamps, known_at never after as_of, 2 refusals / PASS, 0 faults: 17 Sep B1 8,398, B3 2,880, E2 4,913, E3 800, Z1 156, Z2 75, Z3 735; 20 Jul B1 8,740, B3 3,000, E2 5,11" |
| P2 | T5 Same bytes | 96 | "day() twice / the same hash / 17 Sep: B1 bbde258d5c254e71, B3 ed0201b5ca85a818, E2 546f7059f5857542, E3 d6255dddfe7d0b4a, Z1 a699504c367abe87, Z2 37b29aaf09fd3f49, Z3 f3e493e2be7d2d8a. 20 Jul: B1 3984" |
| P3 | T2 | 46 | "prove_HEALTH_v5.py --t2 --settings SETTINGS_HEALTH_P3.tsv (614bb6574337d413) --edges EDGES_HEALTH_P3.tsv (5dd0088d36b69ad0) --card CARD_HEALTH_V5.md,CARD_HEALTH_P3.md --selftest (from code/) / SELFTES" |
| P3 | T1 | 47 | "job 6147 on the Mac, 6 workers, plants health5_plants_P3_r3 / PASS: 118 cases (6.0 s planted, 11.3 s run)" |
| P3 | Breaks | 48 | "job 6147, each applied once in each pool worker / level_of_producer FAIL (11: E310 S06 and S07, E320 S07 and S08, and V3's 7); stale_by_reason FAIL (22: E302, E303, E306, E312 twice, E321, E331 twice," |
| P3 | T3 | 49 | "job 6147 on the built days 17 Sep and 20 Jul (the l0b files, never day()): every output against the recompute written apart (oracle_HEALTH_v5's rules on the real rows), the step 1 measure (m2 of jobs " |
| P3 | States | 50 | "the same jobs / 17 Sep: OK at every pair but C6.S11 and C6.S12 STOPPED (NO_HISTORY at 1,440 of 1,440: the 62 built days before D are not there) and C7.S08 STOPPED (NO_HISTORY at 1,440 of 1,440), and C" |
| P3 | T4 | 51 | "every row through stamp_rows / 0 faults, the stamper refused 2 of 2 on each day: C1 9,548 and 9,940 stamps, C2 3,675 and 3,825, C3 6,720 and 7,000, C5 150 and 150, C6 228 and 228, C7 120 and 120" |
| P3 | T5 | 52 | "day() twice / SAME on each day (17 Sep, 20 Jul): C1 9f3d026a0e280e16, 2b843103f347fc51; C2 53cf2f64f8d89d30, cca591b6a3e7d69e; C3 34abae4feda39f3c, 5ca4b184c22c7bf9; C5 a8364d13377655f7, d1359fa63f171" |
| P4 | T2 Two readings | 90 | "prove_HEALTH_v5.py --t2 on SETTINGS_HEALTH_P4.tsv and EDGES_HEALTH_P4.tsv, CARD_HEALTH_V5.md joined with this card, edges_check_v14 e19171305bb52189, the reading oracle_HEALTH_v5 82b6dd16c9b341a0 / AL" |
| P4 | T1 Edge cases | 91 | "the 113 cases through prod_HEALTH_v5 (job 6061, 6 workers, plants ${DATA_DRIVE}/judge_scratch/health5_plants_P4_r1); before it the 21 part cases in the workspace (PASS) / every case exact / PASS: 1" |
| P4 | Breaks | 92 | "level_of_producer and stale_by_reason once in each pool worker; settings_v3 case by case on the 21 part cases (brk_cases_h1_v2.py 84151b3cdec312ee: one process; under this break one() raises KeyError " |
| P4 | T3 Real days | 93 | "C8 to C11 on 17 Sep and 20 Jul from the built l0b rows (prove_HEALTH_v5.py --real --l0b, jobs 6064 to 6066): every output against the recompute written apart (oracle_HEALTH_v5 with rules 21 and 22; th" |
| P4 | States | 94 | "the same runs / | 17 Sep: C8 147 OK; C9 1,017 OK; C10 1,999 OK, 32 STOPPED, 17 flagged NO_LEVELS; C11 384 OK, 1 NO_LEVELS. 20 Jul: C8 153 OK; C9 1,059 OK; C10 2,090 OK, 25 STOPPED, 10 NO_LEVELS; C11 4" |
| P4 | T4 Stamps | 95 | "every row through stamp_rows / 8 stamps, known_at never after as_of, 2 refusals / PASS, 0 faults: 17 Sep C8 2,793, C9 18,306, C10 42,651, C11 6,528; 20 Jul 2,907, 19,062, 44,415, 6,800; refused 2 of 2" |
| P4 | T5 Same bytes | 96 | "day() twice / the same hash / 17 Sep: C8 4239a254ffdab956, C9 c60ecf7f5fcb655a, C10 633f4494b6dafd53, C11 d26970255094f314. 20 Jul: C8 c4dc1afa82538867, C9 89bdb1bb9e4c296b, C10 d8f66925724f688b, C11 " |
| P5 | T2 | 44 | "prove_HEALTH_v5.py --t2 --settings SETTINGS_HEALTH_P5.tsv (945105d8d2298707) --edges EDGES_HEALTH_P5.tsv (f7c9353c096ece71) --card CARD_HEALTH_V5.md,CARD_HEALTH_P5.md --selftest (from code/) / SELFTES" |
| P5 | T1 | 45 | "job 6134 on the Mac, 6 workers, plants health5_plants_P5_r2 / PASS: 113 cases (5.8 s planted, 11.1 s run)" |
| P5 | Breaks | 46 | "job 6134, each applied once in each pool worker / level_of_producer FAIL (7: V3's N3a, N3b, E30, E31, E41, E45, E54; no case of this part can catch it: every level of set 5 is 0, the level of each pro" |
| P5 | T3 | 47 | "job 6134 on the built days 17 Sep and 20 Jul (the l0b files, never day()): every output against the recompute written apart (oracle_HEALTH_v5's rules on the real rows), the step 1 measure (m2 of job 6" |
| P5 | States | 48 | "the same jobs / 17 Sep: OK at every pair but C4.S11 BTC STOPPED (NO_READER at 1,440 of 1,440: no reader of the implied vol, its own rows) and D5.S01 OK flagged NO_LEVELS (the latch 0 at 1,440 of 1,440" |
| P5 | T4 | 49 | "every row through stamp_rows / 0 faults, the stamper refused 2 of 2 on each day: C4 3,690 and 3,840 stamps, C12 1,248 and 1,300, D1 6,720 and 7,000, D2 2,482 and 2,584, D3 12,996 and 13,536, D4 8,464 " |
| P5 | T5 | 50 | "day() twice / SAME on each day (17 Sep, 20 Jul): C4 71c7953322d1102c, c62a11fe86715f05; C12 dff15401e30032d0, d155f08135a636bc; D1 96ad061e5c9dcbe5, b6d5c402635ba549; D2 ddeeed8f0529fd25, 43ccad709fcb" |

Files part 5 names, with their sha16 on disk today:

| file | sha16 | card lines |
|---|---|---|
| code/edges_check_v14.py | e19171305bb52189 | 435, 452 |
| code/l0b_shape_he3_v1.py | NOT IN code/ | 443 |
| code/levels_he2_v1.py | NOT IN code/ | 460 |
| code/mk_card_v3.py | NOT IN code/ | 443 |
| code/mk_oracle_v3.py | NOT IN code/ | 443 |
| code/mk_prove_v3.py | NOT IN code/ | 443 |
| code/mk_settings_v3.py | NOT IN code/ | 443 |
| code/oracle_HEALTH_v2.py | bd2abca08a8e89d3 | 452 |
| code/oracle_HEALTH_v3.py | 263aa9c503717dbb | 435 |
| code/percoin_he2_v1.py | NOT IN code/ | 460 |
| code/plant_A1_v1.py | fb6b84d03c5897af | 450 |
| code/prove_HEALTH_v2.py | b9e8d09d0f2f3c74 | 450, 451, 458 |
| code/prove_HEALTH_v3.py | d419de8110ecc667 | 433, 436 |
| code/run_he2_cache_v1.py | NOT IN code/ | 460 |
| work_HE2/tools | NOT FOUND under ${DATA_DRIVE}/judge_scratch | 460 |
| work_HE3/tools | NOT FOUND under ${DATA_DRIVE}/judge_scratch | 443 |

Runner jobs part 5 names, and their logs:

| job | log | card lines |
|---|---|---|
| 5003 | orch1_20260817/runner/Q_JUDGE/logs/5003_judge_health_cache2.log; orch1_20260817/runner/Q_JUDGE/logs/5003_judge_health_cache2.status | 458 |
| 5012 | orch1_20260817/runner/Q_JUDGE/logs/5012_judge_health_t3.log; orch1_20260817/runner/Q_JUDGE/logs/5012_judge_health_t3.status | 458 |
| 5075 | orch1_20260817/runner/Q_JUDGE/logs/5075_judge_HE2_cache.log; orch1_20260817/runner/Q_JUDGE/logs/5075_judge_HE2_cache.status | 436, 453, 459, 460 |
| 5078 | orch1_20260817/runner/Q_JUDGE/logs/5078_judge_HE2_t3_C13.log; orch1_20260817/runner/Q_JUDGE/logs/5078_judge_HE2_t3_C13.status | 453, 455 |
| 5084 | orch1_20260817/runner/Q_FAST/logs/5084_judge_HE2_t3_B2.log; orch1_20260817/runner/Q_FAST/logs/5084_judge_HE2_t3_B2.status | 453, 455 |
| 5086 | orch1_20260817/runner/Q_FAST/logs/5086_judge_HE2_t3_E1.log; orch1_20260817/runner/Q_FAST/logs/5086_judge_HE2_t3_E1.status | 453, 455 |
| 5117 | orch1_20260817/runner/Q_V3/logs/5117_judge_HE2_t3_final.log; orch1_20260817/runner/Q_V3/logs/5117_judge_HE2_t3_final.status | 453, 455, 459 |
| 5150 | orch1_20260817/runner/Q_JUDGE/logs/5150_judge_HE3_t1.log; orch1_20260817/runner/Q_JUDGE/logs/5150_judge_HE3_t1.status | 433, 441 |
| 5151 | orch1_20260817/runner/Q_FAST/logs/5151_judge_HE3_t3_C13.log; orch1_20260817/runner/Q_FAST/logs/5151_judge_HE3_t3_C13.status | 436, 441 |
| 5152 | orch1_20260817/runner/Q_HEAVY/logs/5152_judge_HE3_t3_B2.log; orch1_20260817/runner/Q_HEAVY/logs/5152_judge_HE3_t3_B2.status | 436, 441 |
| 5153 | orch1_20260817/runner/Q_V1/logs/5153_judge_HE3_t3_E1.log; orch1_20260817/runner/Q_V1/logs/5153_judge_HE3_t3_E1.status | 436, 441 |
| 5154 | orch1_20260817/runner/Q_JUDGE/logs/5154_judge_HE3_shape.log; orch1_20260817/runner/Q_JUDGE/logs/5154_judge_HE3_shape.status | 441 |


Runner jobs of edition 4's part 0 and of the part cards' tests, and their logs (found 15:5xZ in orch1_20260817/runner/Q_*/logs):

| job | log | named in |
|---|---|---|
| 5950 | orch1_20260817/runner/Q_HEAVY/logs/5950_judge_HE4_p0.log | card lines 79, 87 |
| 5955 | orch1_20260817/runner/Q_JUDGE/logs/5955_judge_HE4_p4_levels.log | CARD_HEALTH_P4.md line 93 |
| 6007 | orch1_20260817/runner/Q_HEAVY/logs/6007_judge_H1_s12_levels.log | CARD_HEALTH_P1.md line 88, CARD_HEALTH_P2.md line 93 |
| 6061 | orch1_20260817/runner/Q_V3/logs/6061_judge_H1_P4_e5_t1_breaks.log | CARD_HEALTH_P4.md line 91 |
| 6062 | orch1_20260817/runner/Q_BUILD/logs/6062_judge_H1_P1_e5_t1_breaks.log | CARD_HEALTH_P1.md line 86 |
| 6063 | orch1_20260817/runner/Q_V2/logs/6063_judge_H1_P2_e5_t1_breaks.log | CARD_HEALTH_P2.md line 91 |
| 6064 | orch1_20260817/runner/Q_V3/logs/6064_judge_H1_P4_e5_t3_C8_C11.log | CARD_HEALTH_P4.md line 93 |
| 6065 | orch1_20260817/runner/Q_BUILD/logs/6065_judge_H1_P4_e5_t3_C9.log | CARD_HEALTH_P4.md line 93 |
| 6066 | orch1_20260817/runner/Q_V3/logs/6066_judge_H1_P4_e5_t3_C10.log | CARD_HEALTH_P4.md line 93 |
| 6067 | orch1_20260817/runner/Q_BUILD/logs/6067_judge_H1_P1_e5_t3_A2_A4_A5_A7.log | CARD_HEALTH_P1.md line 88 |
| 6068 | orch1_20260817/runner/Q_FAST/logs/6068_judge_H1_P1_e5_t3_A6.log | CARD_HEALTH_P1.md line 88 |
| 6069 | orch1_20260817/runner/Q_BUILD/logs/6069_judge_H1_P2_e5_t3_B1_B3_E2.log | CARD_HEALTH_P2.md line 93 |
| 6070 | orch1_20260817/runner/Q_JUDGE/logs/6070_judge_H1_P2_e5_t3_E3_Z1_Z2_Z3.log | CARD_HEALTH_P2.md line 93 |
| 6084 | orch1_20260817/runner/Q_JUDGE/logs/6084_judge_H2_census_r3.log | CARD_HEALTH_P3.md line 49, CARD_HEALTH_P5.md line 47 |
| 6134 | orch1_20260817/runner/Q_BUILD/logs/6134_judge_H2_P5_r2_all.log | CARD_HEALTH_P5.md line 45, CARD_HEALTH_P5.md line 46, CARD_HEALTH_P5.md line 47 |
| 6140 | orch1_20260817/runner/Q_JUDGE/logs/6140_judge_H2_census_c5.log | CARD_HEALTH_P3.md line 49 |
| 6147 | orch1_20260817/runner/Q_FAST/logs/6147_judge_H2_P3_r3_all.log | CARD_HEALTH_P3.md line 47, CARD_HEALTH_P3.md line 48, CARD_HEALTH_P3.md line 49 |

## 8. Interfaces: who reads HEALTH, and how

| reader | what it reads | how | source |
|---|---|---|---|
| the UI | every name, per coin | u2_read.py 9e36daa49433e596 reads volat_l0b/<D> (by_coin/) | L0B_READERS_AUDIT_V1.md a2c7aea1c2de2448 line 32; UI_EVERY_METRIC_V1.md 10d26a8e60f7f1b8 (20 and 21 Jul: 44,245 of 44,245 producer and name pairs found) |

- registers/L0B_READERS_AUDIT_V1.md a2c7aea1c2de2448 lines naming HEALTH: 8.
- An import row says which edition's code the reader loads; ARCH_A1_V1.md and registers/A1_EDITION_USE_V1.md 8cb0638a01931ed5 show what such a row can mean for the values (A1).
- The card's own readers: part 1, "Who reads it today" (section 1).
- No producer edition in force, driver or needs column of L0B_EDITIONS_V24 (59 rows, NAUTILUS included; read 15:4xZ) reads HEALTH: no producer reads it today (STREAM_HEALTH is another producer, with its own row).
- The engine: no file ARC read records the engine reading HEALTH's built files (as ARCH_A1_V1.md section 8).

## 9. Build and days

- Every build and rebuild goes through code/day_build_v32.py f531637918e240c6 on the editions register (registers/DAY_BUILD_HOWTO_V4.md 7548cdd613ea1a71). HEALTH's driver: work_H1/tools/drive_l0b_HEALTH_v5c.py 2aaa1b86988b468e, arguments '{D} /dev/null', packs style script, MEM 2,000 MB (V23 row HEALTH).
- The editions of HEALTH in code/:

| file | sha16 | written UTC | status |
|---|---|---|---|
| code/prod_HEALTH_v1.py | 4f3bf3e9bd479bf1 | 2026-10-04T23:49:05Z | older |
| code/prod_HEALTH_v2.py | fc17c48dcdc13732 | 2026-10-05T06:07:58Z | older |
| code/prod_HEALTH_v3.py | 413638ab3d98afa5 | 2026-10-05T06:46:16Z | older |
| code/prod_HEALTH_v4.py | 64725442c204738f | 2026-10-05T07:32:46Z | older |
| code/prod_HEALTH_v5.py | 38603063fcac86d6 | 2026-10-05T09:48:01Z | in force (V24, as V23) |

- The days, from each day folder's parts/HEALTH.manifest.tsv (read 2026-10-06T10:35:55Z on the finals of then, 20260720_r3 and 20260721_r5; read again 15:4xZ on the finals of now, 20260720_r4 and 20260721_r6: parts/HEALTH.manifest.tsv, parts/HEALTH.inputs.tsv and the MANIFEST row byte-equal, HEALTH.tsv.gz re-hashed the same; the finals of 12 to 19 Jul moved to <D>_r4 at 14:36 to 14:52Z, registers/FINAL_DAYS_LOG.tsv, jobs 8371 and 8378: no HEALTH row in their MANIFEST nor in r3's; a final is the folder volat_l0b/<D> points to):

| day | folder | edition | rows | coins | HEALTH.tsv.gz sha16 | t5_hash | verdict | written UTC | sealed |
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
| 20260720 | 20260720_r4 | prod_HEALTH_v5.py | 199,566 | 51 | 7fb4a67c7c3a41b7 | A1:70ac2b507de93561|C13:e776538bcb711d28|B2:6ab83c7b806945d4|E1:74bfa26ef6d6d0db|A2:20b1b1e917059481|A4:c28f7ae315468891|A5:6bbd48a359b5a8d5|A6:14e118a665d1dbed|A7:a348aed76a68d0fe|B1:2ffbe7e9e2a0af76|B3:518a1825508e9117|E2:7d9ef5bc909a155c|E3:94302945abad01d0|Z1:41166042dd80d02d|Z2:2bdd88280faaa312|Z3:54ea231b067a8d97|C1:2b843103f347fc51|C2:cca591b6a3e7d69e|C3:5ca4b184c22c7bf9|C5:d1359fa63f171f41|C6:7106ca26cce499d2|C7:6e6471202b3329e8|C8:c4dc1afa82538867|C9:6ca8bf16ef838373|C10:b74ef9811b58ba3a|C11:af80432d2b51d7db|C4:c62a11fe86715f05|C12:d155f08135a636bc|D1:b6d5c402635ba549|D2:43ccad709fcb1bf0|D3:3250e5836a874bd1|D4:df4bc88422d605b6|D5:d6ad30f967d2d8c2 | NO_T5 | 2026-10-06T00:21:29Z | yes |
| 20260721 | 20260721_r6 | prod_HEALTH_v5.py | 199,566 | 51 | 8cbd5a6cdba30cb2 | A1:7f8dbcae6200546c|C13:d5a1bf326dc089a5|B2:6803b9e55f7ac43f|E1:296666d20c1d5119|A2:6b425b435d2e22d7|A4:7c2295f4baf716e7|A5:5f16829f728ecc3f|A6:e5a04f5b80f369c6|A7:a4e8182047dd9d69|B1:e921126874d5400c|B3:dec0ec234c459203|E2:2273dacaba6fe6e9|E3:a91bec018c91cf25|Z1:219c9eecd3e3b0a9|Z2:8af2ec30c03e434f|Z3:c3d5435ea17a89bd|C1:81825c43999cd15a|C2:6bea7eb2e56e5b0a|C3:a89ee7b738d19d67|C5:37abd98b0d1ae695|C6:8dd063af3d56a9aa|C7:97bd03900269f3ed|C8:920b091b24f6d8be|C9:141029d91ce90ed3|C10:3d7e15dc7426eb82|C11:71612a9c8e42031d|C4:188bd9e1915d3ba3|C12:211e07435ce9b996|D1:6ff62c111d897264|D2:f0604e496b3645cf|D3:913ac92003b9cc21|D4:a0f68b05c025bd8f|D5:512137a36fb428c9 | NO_T5 | 2026-10-06T00:38:12Z | yes |
| 20260722 | 20260722 | not built | - | - | - | - | - | - | no |
| 20260917 | 20260917 | prod_HEALTH_v5.py | 191,702 | 49 | 119e07388cfb7c4c | A1:343847b4e259750e|C13:37c61fd8539b6b66|B2:13115e319c373dd6|E1:075344464ca1a766|A2:63424cd40d4232fb|A4:55f316cbc8315672|A5:6e348067741bd572|A6:71d390ed302a4db6|A7:e2dc4cbafd23ac2c|B1:bbde258d5c254e71|B3:ed0201b5ca85a818|E2:546f7059f5857542|E3:d6255dddfe7d0b4a|Z1:a699504c367abe87|Z2:37b29aaf09fd3f49|Z3:f3e493e2be7d2d8a|C1:9f3d026a0e280e16|C2:53cf2f64f8d89d30|C3:34abae4feda39f3c|C5:a8364d13377655f7|C6:464a987f19074205|C7:e58a5e2f5c6ff9df|C8:4239a254ffdab956|C9:c60ecf7f5fcb655a|C10:633f4494b6dafd53|C11:d26970255094f314|C4:71c7953322d1102c|C12:dff15401e30032d0|D1:96ad061e5c9dcbe5|D2:ddeeed8f0529fd25|D3:861930238bc4e384|D4:b8c313a3f6a0b587|D5:62d1105b258d3e86 | EQUAL | 2026-10-05T10:46:35Z | no (no SEAL file) |

- NO_T5: no test hash is recorded for that day; EQUAL: the day's hash equals the recorded T5 (UI_DATA_INTERFACE_V2 line 106).
- The finals now (registers/FINAL_DAYS_LOG.tsv 12:02:02Z and 12:04:22Z, jobs 8340 and 8343, code/day_build_v32.py f531637918e240c6): 20260720 -> 20260720_r4 and 20260721 -> 20260721_r6, each the final of 10:25Z (20260720_r3, 20260721_r5) with NAUTILUS added; r3 and r5 moved, sealed, to ${DATA_DRIVE}/volat_l0b_old/. HEALTH.tsv.gz re-hashed 15:4xZ: 7fb4a67c7c3a41b7 (20 Jul), 8cbd5a6cdba30cb2 (21 Jul). Both finals are sealed on L0B_EDITIONS_V24 c197804d5f8537d0 (SEAL_<D>.tsv).

## 10. HEALTH's baseline rows (what the push check will read)

The rows HEALTH gets in the s2 table of the unit testbed/value_audit/ARCHITECTURE.md (ARCH_A1_V1.md section 12, form A, ruled). Sealed UTC = the file's modification time (stat, UTC). The first row is this file; its sha16 is written in the unit table, as a file cannot hold its own hash.

| piece | path (from this folder) | sha16 | sealed UTC | test that proves it | receipt | does | use when | reads | writes | calls |
|---|---|---|---|---|---|---|---|---|---|---|
| HEALTH architecture V1 | registers/ARCH_HEALTH_V1.md | (in the unit table) | (when written) | the owner's ruling of the form (ARCH_A1_V1.md section 13, ruled 6 Oct 10:1xZ) | hb/ARC.txt, ARC PACKAGE DONE | HEALTH's architecture: every name pattern to its card lines; inputs, outputs, edge cases, tests, readers, days | before reading or changing HEALTH | the registers it names | - | - |
| HEALTH card V5 | registers/CARD_HEALTH_V5.md | 1881fe975f642393 | 2026-10-05T09:53:16Z | T2 (edges_check_v14 --card) | card part 5 | HEALTH's definition | before reading or changing HEALTH | - | - | - |
| HEALTH settings V5 | registers/SETTINGS_HEALTH_V5.tsv | e93ff58861d9cac7 | 2026-10-05T10:45:02Z | T1, T2 | card part 5 | the settings as data | read by code/prod_HEALTH_v5.py | - | - | - |
| HEALTH edges V5 | registers/EDGES_HEALTH_V5.tsv | 603f589e8bf5dc0e | 2026-10-05T10:45:02Z | T2 | card part 5 | the 211 edge cases as data | T1 and T2 | - | - | - |
| HEALTH the E5 file V1 | registers/HEALTH_E5_V1.tsv | 216c40175cb83d65 | 2026-10-05T09:43:59Z | T1, T2 (E64 to E70) | card line 38 | the coin levels (rule 21) and the dead-stream witnesses (rule 22) as data | read by code/prod_HEALTH_v5.py (e5_file, card line 9) | - | - | - |
| HEALTH edges base V5 | registers/EDGES_HEALTH_V5_BASE.tsv | 012d25ded6c91794 | 2026-10-05T09:48:01Z | T2 (each part's) | the part cards' T2 rows | EDGES_HEALTH_V3.tsv whole and E64 to E70 (92 cases) | the base of every part's edges file (card line 5) | - | - | - |
| HEALTH part card P1 | registers/CARD_HEALTH_P1.md | ef99ff4e9b6cf23b | 2026-10-05T10:30:32Z | T2 (edges_check_v14 --card, joined with the card) | its test rows (section 7) | the settings, levels, cases and tests of A2, A4, A5, A6, A7 | before reading or changing those settings | - | - | - |
| HEALTH settings part P1 | registers/SETTINGS_HEALTH_P1.tsv | ac6769533af0438c | 2026-10-05T10:06:04Z | T1, T2 (part P1) | CARD_HEALTH_P1.md, its test rows | SETTINGS_HEALTH_V3.tsv whole and part P1's rows (110) | read by code/merge_health_v2.py | - | - | - |
| HEALTH edges part P1 | registers/EDGES_HEALTH_P1.tsv | 904bdf6ca573d11f | 2026-10-05T10:06:04Z | T1, T2 (part P1) | CARD_HEALTH_P1.md, its test rows | EDGES_HEALTH_V5_BASE.tsv whole and part P1's cases (116) | read by code/merge_health_v2.py | - | - | - |
| HEALTH part card P2 | registers/CARD_HEALTH_P2.md | 76b62431e0a7a071 | 2026-10-05T10:30:32Z | T2 (edges_check_v14 --card, joined with the card) | its test rows (section 7) | the settings, levels, cases and tests of B1, B3, E2, E3, Z1, Z2, Z3 | before reading or changing those settings | - | - | - |
| HEALTH settings part P2 | registers/SETTINGS_HEALTH_P2.tsv | 698c050f3db250cd | 2026-10-05T10:06:04Z | T1, T2 (part P2) | CARD_HEALTH_P2.md, its test rows | SETTINGS_HEALTH_V3.tsv whole and part P2's rows (82) | read by code/merge_health_v2.py | - | - | - |
| HEALTH edges part P2 | registers/EDGES_HEALTH_P2.tsv | bade0796aa056988 | 2026-10-05T10:06:04Z | T1, T2 (part P2) | CARD_HEALTH_P2.md, its test rows | EDGES_HEALTH_V5_BASE.tsv whole and part P2's cases (119) | read by code/merge_health_v2.py | - | - | - |
| HEALTH part card P3 | registers/CARD_HEALTH_P3.md | 7f8496b9da291246 | 2026-10-05T10:38:44Z | T2 (edges_check_v14 --card, joined with the card) | its test rows (section 7) | the settings, levels, cases and tests of C1, C2, C3, C5, C6, C7 | before reading or changing those settings | - | - | - |
| HEALTH settings part P3 | registers/SETTINGS_HEALTH_P3.tsv | 614bb6574337d413 | 2026-10-05T10:36:13Z | T1, T2 (part P3) | CARD_HEALTH_P3.md, its test rows | SETTINGS_HEALTH_V3.tsv whole and part P3's rows (103) | read by code/merge_health_v2.py | - | - | - |
| HEALTH edges part P3 | registers/EDGES_HEALTH_P3.tsv | 5dd0088d36b69ad0 | 2026-10-05T10:36:13Z | T1, T2 (part P3) | CARD_HEALTH_P3.md, its test rows | EDGES_HEALTH_V5_BASE.tsv whole and part P3's cases (118) | read by code/merge_health_v2.py | - | - | - |
| HEALTH part card P4 | registers/CARD_HEALTH_P4.md | cfa78a996f1c11bd | 2026-10-05T10:30:32Z | T2 (edges_check_v14 --card, joined with the card) | its test rows (section 7) | the settings, levels, cases and tests of C8, C9, C10, C11 | before reading or changing those settings | - | - | - |
| HEALTH settings part P4 | registers/SETTINGS_HEALTH_P4.tsv | a84927d2d77d03f6 | 2026-10-05T10:06:04Z | T1, T2 (part P4) | CARD_HEALTH_P4.md, its test rows | SETTINGS_HEALTH_V3.tsv whole and part P4's rows (130) | read by code/merge_health_v2.py | - | - | - |
| HEALTH edges part P4 | registers/EDGES_HEALTH_P4.tsv | 27b5151e56a3e8d4 | 2026-10-05T10:06:04Z | T1, T2 (part P4) | CARD_HEALTH_P4.md, its test rows | EDGES_HEALTH_V5_BASE.tsv whole and part P4's cases (113) | read by code/merge_health_v2.py | - | - | - |
| HEALTH part card P5 | registers/CARD_HEALTH_P5.md | 774519a05909d27b | 2026-10-05T10:37:27Z | T2 (edges_check_v14 --card, joined with the card) | its test rows (section 7) | the settings, levels, cases and tests of C4, C12, D1, D2, D3, D4, D5 | before reading or changing those settings | - | - | - |
| HEALTH settings part P5 | registers/SETTINGS_HEALTH_P5.tsv | 945105d8d2298707 | 2026-10-05T10:27:46Z | T1, T2 (part P5) | CARD_HEALTH_P5.md, its test rows | SETTINGS_HEALTH_V3.tsv whole and part P5's rows (87) | read by code/merge_health_v2.py | - | - | - |
| HEALTH edges part P5 | registers/EDGES_HEALTH_P5.tsv | f7c9353c096ece71 | 2026-10-05T10:27:46Z | T1, T2 (part P5) | CARD_HEALTH_P5.md, its test rows | EDGES_HEALTH_V5_BASE.tsv whole and part P5's cases (113) | read by code/merge_health_v2.py | - | - | - |
| HEALTH merge_health_v1.py | code/merge_health_v1.py | c7ab40b3e0c41462 | 2026-10-05T07:32:46Z | - | card line 46 (edition 4's files) | merge_health_v1.py (the JUDGE lane, HEALTH edition 4, 5 Oct 2026). PAPER F258. Writes registers/SETTINGS_HEALTH_V4.tsv a | history: edition 5 reads merge_health_v2 in its place (card line 40) | - | - | - |
| HEALTH merge_health_v2.py | code/merge_health_v2.py | e7f367743950d528 | 2026-10-05T09:48:01Z | - (a gap: the card holds no receipt of the T2 after edition 5's merge; the step: edition 4's line 73) | card line 5 | merge_health_v2.py (the JUDGE lane H2, HEALTH edition 5, 5 Oct 2026). PAPER F258. EDITION 2 = merge_health_v1.py (c7ab40 | when a part changes: writes registers/SETTINGS_HEALTH_V5.tsv and EDGES_HEALTH_V5.tsv (card line 5) | the part files | SETTINGS_HEALTH_V5.tsv, EDGES_HEALTH_V5.tsv | - |
| HEALTH oracle_HEALTH_v1.py | code/oracle_HEALTH_v1.py | 7e0788e828fbb488 | 2026-10-04T23:40:38Z | - | - | oracle_HEALTH_v1.py (the JUDGE, 4 Oct 2026). PAPER F258. STEP 3 (test), T2: THE INDEPENDENT READING OF THE HEALTH CARD | not named by the card in force or V23 | - | - | - |
| HEALTH oracle_HEALTH_v2.py | code/oracle_HEALTH_v2.py | bd2abca08a8e89d3 | 2026-10-05T06:07:58Z | named in card part 5 | card part 5, lines 452 | oracle_HEALTH_v2.py (the JUDGE, 5 Oct 2026). PAPER F258. STEP 3 (test), T2: THE INDEPENDENT READING OF THE HEALTH CARD,  | the tests of card part 5 | - | - | - |
| HEALTH oracle_HEALTH_v3.py | code/oracle_HEALTH_v3.py | 263aa9c503717dbb | 2026-10-05T06:46:16Z | named in card part 5 | card part 5, lines 435 | oracle_HEALTH_v3.py (the JUDGE, 5 Oct 2026). PAPER F258. EDITION 3 (registers/CARD_HEALTH_V3.md) = edition 2 (bd2abca08a | the tests of card part 5 | - | - | - |
| HEALTH oracle_HEALTH_v4.py | code/oracle_HEALTH_v4.py | f6c0a9e85ce452df | 2026-10-05T07:32:46Z | - | card line 46 (edition 4's files) | oracle_HEALTH_v4.py (the JUDGE lane, 5 Oct 2026). PAPER F258. EDITION 4 (registers/CARD_HEALTH_V4.md) = edition 3 (263aa | history: edition 5 reads oracle_HEALTH_v5 in its place (card line 40) | - | - | - |
| HEALTH oracle_HEALTH_v5.py | code/oracle_HEALTH_v5.py | 82b6dd16c9b341a0 | 2026-10-05T09:48:01Z | T2 (card line 38; the part cards' T2 rows) | card lines 5, 38; CARD_HEALTH_P1.md to P5.md, their test rows | oracle_HEALTH_v5.py (the JUDGE lane H2, 5 Oct 2026). PAPER F258. EDITION 5 (registers/CARD_HEALTH_V5.md) = edition 4 (f6 | the tests of edition 5 | - | - | - |
| HEALTH prod_HEALTH_v1.py | code/prod_HEALTH_v1.py | 4f3bf3e9bd479bf1 | 2026-10-04T23:49:05Z | - | - | prod_HEALTH_v1.py (the JUDGE, 4 Oct 2026). PAPER F258. STEP 2 (build): THE HEALTH PRODUCER, written from its card | history; never for a new build | - | - | - |
| HEALTH prod_HEALTH_v2.py | code/prod_HEALTH_v2.py | fc17c48dcdc13732 | 2026-10-05T06:07:58Z | - | - | prod_HEALTH_v2.py (the JUDGE, 5 Oct 2026). PAPER F258. STEP 2 (build): THE HEALTH PRODUCER, EDITION 2, written from its  | history; never for a new build | - | - | - |
| HEALTH prod_HEALTH_v3.py | code/prod_HEALTH_v3.py | 413638ab3d98afa5 | 2026-10-05T06:46:16Z | - | - | prod_HEALTH_v3.py (the JUDGE, 5 Oct 2026). PAPER F258. STEP 2 (build): THE HEALTH PRODUCER, EDITION 3, written from its  | history; never for a new build | - | - | - |
| HEALTH prod_HEALTH_v4.py | code/prod_HEALTH_v4.py | 64725442c204738f | 2026-10-05T07:32:46Z | - | card line 46 (edition 4's files) | prod_HEALTH_v4.py (the JUDGE lane, 5 Oct 2026). PAPER F258. STEP 2 (build): THE HEALTH PRODUCER, EDITION 4, written from | history; never for a new build | - | - | - |
| HEALTH prod_HEALTH_v5.py | code/prod_HEALTH_v5.py | 38603063fcac86d6 | 2026-10-05T09:48:01Z | T1 to T5 (card line 38, part 5; the part cards' results) | card lines 36 to 38, 429 to 445, 446 to 461; CARD_HEALTH_P1.md to P5.md | prod_HEALTH_v5.py (the JUDGE lane H2, 5 Oct 2026). PAPER F258. STEP 2 (build): THE HEALTH PRODUCER, EDITION 5, written f | the edition in force (L0B_EDITIONS_V24, the same row as V23) | - | - | paths_v1, prod_A1_v1, prod_LEVELS_v1, prod_stamper_v2 |
| HEALTH prove_HEALTH_v1.py | code/prove_HEALTH_v1.py | 3c5547bb9ceec16f | 2026-10-05T00:00:31Z | - | - | prove_HEALTH_v1.py (the JUDGE, 4 Oct 2026). PAPER F258. STEP 3 (test), T1 and the breaks: EVERY EDGE CASE OF HEALTH THRO | not named by the card in force or V23 | - | - | - |
| HEALTH prove_HEALTH_v2.py | code/prove_HEALTH_v2.py | b9e8d09d0f2f3c74 | 2026-10-05T06:07:58Z | named in card part 5 | card part 5, lines 450, 451, 458 | prove_HEALTH_v2.py (the JUDGE, 5 Oct 2026). PAPER F258. STEP 3 (test), T1, the breaks and the real days of HEALTH EDITIO | the tests of card part 5 | - | - | - |
| HEALTH prove_HEALTH_v3.py | code/prove_HEALTH_v3.py | d419de8110ecc667 | 2026-10-05T06:46:16Z | named in card part 5 | card part 5, lines 433, 436 | prove_HEALTH_v3.py (the JUDGE, 5 Oct 2026). PAPER F258. EDITION 3 (CARD_HEALTH_V3.md) = edition 2 (b9e8d09d0f2f3c74) wit | the tests of card part 5 | - | - | - |
| HEALTH prove_HEALTH_v4.py | code/prove_HEALTH_v4.py | 26471b9c6ce649c8 | 2026-10-05T07:32:46Z | - | card line 46 (edition 4's files) | prove_HEALTH_v4.py (the JUDGE lane, 5 Oct 2026). PAPER F258. EDITION 4 (CARD_HEALTH_V4.md) = edition 3 (d419de8110ecc667 | history: edition 5 reads prove_HEALTH_v5 in its place (card line 40) | - | - | - |
| HEALTH prove_HEALTH_v5.py | code/prove_HEALTH_v5.py | 4618dd66c8b23d2e | 2026-10-05T09:48:01Z | T1, the breaks, T3 (card line 38; the part cards' rows) | card lines 5, 38; CARD_HEALTH_P1.md to P5.md, their test rows; L0B_EDITIONS_V24 row HEALTH checks its sha16 | prove_HEALTH_v5.py (the JUDGE lane H2, 5 Oct 2026). PAPER F258. EDITION 5 (CARD_HEALTH_V5.md) = edition 4 (26471b9c6ce64 | the tests of edition 5 | - | - | - |

Not rows (outside the repo, on the WDBLACK drive; ARCH_A1_V1.md open choice 3 A): the driver work_H1/tools/drive_l0b_HEALTH_v5c.py 2aaa1b86988b468e.
The shared pieces it runs on get their rows in the unit's SHARED table: code/paths_v1.py, code/prod_stamper_v2.py; the checker code/edges_check_v14.py and the builder code/day_build_v32.py.

## 11. Every edition of HEALTH (the baseline of 7 Oct 2026)

Generated 2026-10-07T19:17Z by work_JUDGE/docs/arch_baseline_v3.py 28c116384d02e97a from registers/PRODUCER_EDITIONS.tsv b8cfa057f77ef30c (its 179 rows) and code/. The same rows are in REGISTER.tsv (editions.*).

**In force:** row 86 (2026-10-07T10:09:32Z, INSTALL): prod_HEALTH_v7.py a86cf42672b69f91; driver ${DATA_DRIVE}/judge_scratch/work_ARC/im_ed/drivers/drive_l0b_HEALTH_v8_day.py 1fcbdd77e78fca0a; card CARD_HEALTH_V8.md 728c99ebe03fb09a; status IN.

### 11a. Every installed row of HEALTH, oldest first

| row | installed (UTC) | kind | edition | sha16 | driver | driver sha16 | card | status | the installer's pass record | the newest part of the row's note |
|---|---|---|---|---|---|---|---|---|---|---|
| 55 | 2026-10-07T00:39:53Z | SEED | prod_HEALTH_v6.py | 6732dbb58058887d | drive_l0b_HEALTH_v6_day.py | 05c6f3ed4347d8aa | CARD_HEALTH_V6.md | IN | SEED L0B_EDITIONS_E1_DRAFT_V8.tsv 176debbdb7a95b5a READY (E1R: Wed Oct 7 00:31:39 UTC 2026 E) | V9: HEALTH edition 5 (H1) on the built rows of D of its producers and LEVELS, read from the day being built (patch); no recorded T5 |
| 86 | 2026-10-07T10:09:32Z | INSTALL | prod_HEALTH_v7.py | a86cf42672b69f91 | drive_l0b_HEALTH_v8_day.py | 1fcbdd77e78fca0a | CARD_HEALTH_V8.md | IN | INSTALL PASS HEALTH prod_HEALTH_v7.py a86cf42672b69f91 jobs 8768,8774,8807,8824; card CARD_HEALTH_V8.md 728c99ebe03fb09a | HEALTH edition 7 (ARC, FOR JUDGE (AC)): edition 6 + card rule 1b (an input row off the minute end is not read: A1 v3, A2 v5, B1 v3, C1 v4, C3 v3, C12 v3, D1 v2, D4 v2 write finer clocks on 20 Jul r6); byte-equal to edition 6 on the minute-clock days 20 Jul r4 and 21 Jul r6, builds 20 Jul r6 (job 877 ... |

### 11b. Every code file of its edition family in code/ (installed or not)

| file | sha16 | installed in rows | the file's own first line |
|---|---|---|---|
| prod_HEALTH_v1.py | 4f3bf3e9bd479bf1 | never | prod_HEALTH_v1.py (the JUDGE, 4 Oct 2026). PAPER F258. STEP 2 (build): THE HEALTH PRODUCER, written from its card |
| prod_HEALTH_v2.py | fc17c48dcdc13732 | never | prod_HEALTH_v2.py (the JUDGE, 5 Oct 2026). PAPER F258. STEP 2 (build): THE HEALTH PRODUCER, EDITION 2, written from its card |
| prod_HEALTH_v3.py | 413638ab3d98afa5 | never | prod_HEALTH_v3.py (the JUDGE, 5 Oct 2026). PAPER F258. STEP 2 (build): THE HEALTH PRODUCER, EDITION 3, written from its card |
| prod_HEALTH_v4.py | 64725442c204738f | never | prod_HEALTH_v4.py (the JUDGE lane, 5 Oct 2026). PAPER F258. STEP 2 (build): THE HEALTH PRODUCER, EDITION 4, written from its card |
| prod_HEALTH_v5.py | 38603063fcac86d6 | never | prod_HEALTH_v5.py (the JUDGE lane H2, 5 Oct 2026). PAPER F258. STEP 2 (build): THE HEALTH PRODUCER, EDITION 5, written from its card |
| prod_HEALTH_v6.py | 6732dbb58058887d | 55 | prod_HEALTH_v6.py (ARC for the JUDGE, 6 Oct 2026). PAPER F258. EDITION 6 = edition 5 (prod_HEALTH_v5.py 38603063fcac86d6) with ONLY its |
| prod_HEALTH_v7.py | a86cf42672b69f91 | 86 | prod_HEALTH_v7.py (ARC for the JUDGE, 7 Oct 2026, DRAFT; FOR JUDGE (AC) 08:3xZ). PAPER F258. EDITION 7 = edition 6 (prod_HEALTH_v6.py |

A new edition of HEALTH adds its row to PRODUCER_EDITIONS (the installer) and a new edition of this document whose section 0 names its sha16 (arch_check) and whose section 11 adds the row.

### 11c. Editions 8 and 9 (edition 5 of this document, the JUDGE3, 8 Oct 2026)

| file | sha16 | installed in rows | the file's own first line |
|---|---|---|---|
| prod_HEALTH_v8.py | 38facfaa862d88a3 | never (edition 9 carries its rule 5b) | prod_HEALTH_v8.py (the JUDGE, 8 Oct 2026). PAPER F258. EDITION 8 = edition 7 with ONE rule, card rule 5b |
| prod_HEALTH_v9.py | 94af2d34d5f98a86 | not yet: its row is written by work_JUDGE/health8/mk_row_health_v9.py 8068a11c4ed03af2 from row 86 (edition 7) with edition 9's edition, settings, driver and card | prod_HEALTH_v9.py (the JUDGE, 8 Oct 2026). PAPER F258. EDITION 9 = edition 8 with TWO rules, rule 10c with a slack and rule 11b, the warning |
