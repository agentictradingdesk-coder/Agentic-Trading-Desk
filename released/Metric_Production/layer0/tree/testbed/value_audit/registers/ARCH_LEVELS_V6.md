# LEVELS: the architecture document (edition 6)

Edition 6 of this document (the JUDGE, 7 Oct 2026, PAPER F258) = ARCH_LEVELS_V5.md c56a87ffc30882b3 with ONLY section 11 added (every edition of LEVELS, the owner 21:05 Berlin). Sections 0 to 10 are unchanged.

A1E for the JUDGE, 7 Oct 2026 17:5xZ, PAPER F258 (FOR ALL 17:06:39Z (d), 17:07:37Z: the A1 cache miss guard; FOR ALL 21:41:50Z: an edition change carries ARCH_<P>_V<n+1>.md naming its sha16 in section 0). = registers/ARCH_LEVELS_V4.md f6dadd0c1145ea14 with section 0 for code edition 15; sections 1 to 9 are V4's, unchanged.

## 0. In force (LEVELS code edition 15 = card edition 17: the A1 cache miss guard; installed through code/day_build --install)

| piece | file | sha16 |
|---|---|---|
| producer | code/prod_LEVELS_v15.py | 069354b921672422 |
| edition before (every row the same where the cache entries are there) | code/prod_LEVELS_v14.py | fa7aa8b455ebc645 |
| the fifths rule, read once | code/fifths_rule_v2.py | 1057542b1307362f |
| card (edition 17) | registers/CARD_LEVELS_V17.md | in its install row |
| settings (unchanged) | registers/SETTINGS_LEVELS_V6.tsv | 113b87accd3b83ab |
| day driver | work_A1E/speed/lv/drive_db2_LEVELS_anyday_v8.py | 7e94a9a6e1cdde7f |

Edition 15's one change: A1Source._need(name): a miss of an A1 cache entry of day d (A1day, A1sum3 through A1day, A1sec, A1pts) and every entry write (_keep, also the LEVELS entry PREP_SHAPE writes) first checks the store of the run holds a trades file of a roster coin for d-2, d-1 and d (A1_DAYS_BACK 2: the rate base of d-1 reads d-2); a day it lacks STOPS the member, nothing computed and no entry written. A hit reads the entry as before. The cache key (input_key: A1's files, the store by label, the forensics folder, the format) is unchanged: with the one stable store build/raw it is d8ea5279624ed04e for every day (seeded for 6 to 21 Jul from bdbd00df7dae7e9d, job 9347).

ARCH_LEVELS_V4.md's section 0, as it was:
>
> ## 0. In force (LEVELS code edition 14 = card edition 16: the fill key of the pool and the stop on a missing fill; installed through code/day_build --install)
>
> | piece | file | sha16 |
> |---|---|---|
> | producer | code/prod_LEVELS_v14.py | fa7aa8b455ebc645 |
> | edition before (every row the same where its fill was found) | code/prod_LEVELS_v13.py | fc4bd636bd8301ff |
> | the fifths rule, read once | code/fifths_rule_v2.py | 1057542b1307362f |
> | card (edition 16) | registers/CARD_LEVELS_V16.md | in its install row |
> | settings (unchanged) | registers/SETTINGS_LEVELS_V6.tsv | 113b87accd3b83ab |
> | day driver | work_A1E/speed/lv/drive_db2_LEVELS_anyday_v7.py | d707288ea09ed23f |
>
> Edition 14's two changes: (1) fill_key(P) = the producer files (name@sha16) plus, for a file that reads packs with a root of its own (prod_reader_trades_v1.py -> trades_v1), the line packs:<sub>@<root> when the root (the folder name of DB2_PACKS_ROOT, else VOLAT_PACKS) is not packs_l0b: the key the fill prep (fill_LV5 key_of) makes in the same pool, so B1 reads B1_689bcd8551b8db6a; (2) a fires-base setting whose fill folder is missing stops the member (SystemExit), never an empty block (20 Jul r11: FIRE_B1 0 rows, 246 names lost, day check COVERAGE FAIL 6).
>
> ARCH_LEVELS_V3.md's section 0, as it was:
> >
> > | piece | file | sha16 |
> > |---|---|---|
> > | producer | code/prod_LEVELS_v13.py | fc4bd636bd8301ff |
> > | the fifths rule, read once | code/fifths_rule_v2.py | 1057542b1307362f |
> > | card (edition 15) | registers/CARD_LEVELS_V15.md | in its install row |
> > | settings (unchanged) | registers/SETTINGS_LEVELS_V6.tsv | 113b87accd3b83ab |
> > | edition before (every row the same) | code/prod_LEVELS_v12.py | 430f21f1d0a3e408 |
> > | day driver | work_CLK/drivers/drive_db2_LEVELS_anyday_v6.py | e17d1780018a3a75 |
> > | the pass (rows = edition 12, 14 calls of 20 Jul) | job 8750; work_CLK/fif9/lv13_t3_v2.py | 237b4d5e15a99cd4 |
> >
> > ARCH_LEVELS_V2.md's section 0, as it was:
> > >
> > > | piece | file | sha16 |
> > > |---|---|---|
> > > | producer | code/prod_LEVELS_v12.py | 430f21f1d0a3e408 |
> > > | its editions before, in its chain | code/prod_LEVELS_v11.py (the imports), code/prod_LEVELS_v10.py (the clock), code/prod_LEVELS_v9.py (in force before) | de771fc09ac228da, 157a9ddffd791869, 500c61fcdb79aae6 |
> > > | card (edition 14) | registers/CARD_LEVELS_V14.md | in its install row |
> > > | settings (step_s added) | registers/SETTINGS_LEVELS_V6.tsv | 113b87accd3b83ab |
> > > | A1, A2 and the fill families, read through | code/edition_loader_v1.py | 175ef84d1e97c41a |
> > > | the shared fifths rule | code/fifths_rule_v1.py | 95536b8324441efc |
> > > | day driver | work_CLK/drivers/drive_db2_LEVELS_anyday_v4.py | 05a1cee8c2d10096 |
> > > | the pass (THE CLOCK FAST PATH) | jobs 8658 (20 Jul), 8659 (21 Jul) on work_CLK/fastpath/clock_recompute_v5.py; the fid rule: job 8660 (20 Jul, Y3 edition 4's fill) | f1649be89f3c7e15 |
> > >
> > > THE CLOCK (card rule 29): the fifth of A1.S01 and A1.S02 every 5 s, of A1.S03, A1.S04 and A1.S07 every 30 s, each with its variants; the input at a step is A1's own row there (A1 edition 5 writes them); cuts, counts, scales, windows and grades unchanged. THE IMPORTS: A1, A2 and every fill family's producer through the one loader, so the fill folders are found under the newest editions' keys. THE FID RULE (rule 30): a fire row whose input already carries the fire's own fid keeps its flags; another fid stops; none: joined (rule 25). 20 Jul on root_phase1: 6,396,930 rows (edition 9: 1,068,930), 110 names.
> > >
> > > ARCH_LEVELS_V1.md's section 0, as it was:
> > > > ## 0. In force on 6 Oct 2026 (registers/L0B_EDITIONS_V24.tsv c197804d5f8537d0, row LEVELS; the same row in V23 1ebab7f340067d30)
> > > >
> > > > | piece | file | sha16 |
> > > > |---|---|---|
> > > > | card (edition 12, 183 lines) | registers/CARD_LEVELS_V12.md | 9ec4013a8373a6c0 |
> > > > | settings | registers/SETTINGS_LEVELS_V5.tsv | ab5f3b5b1da52cfa |
> > > > | edge cases (75 rows) | registers/EDGES_LEVELS_V6.tsv | 822e2d3e6ec9594b |
> > > > | producer | code/prod_LEVELS_v8.py | 77af5d261ecd6322 |
> > > > | the list of its names (1687) | registers/METRIC_CLOCK_FIFTHS_V2.tsv, lines 8137 to 9823 | f0d591017d6df718 |
> > > > | day driver | work_DB2/drivers_v3/drive_db2_LEVELS_anyday_v2.py | 52b0580e36c79a7c |
> > > >
> > > > Kind above, needs PREP_LVF_C4C6,PREP_LVF_C5,PREP_LVF_D2,PREP_LVF_D3,PREP_LVF_D4,PREP_LVF_A2,PREP_LVF_A4,PREP_LVF_B1,PREP_LVF_E1,PREP_LVF_E3,PREP_LVF_Y3, status IN, MEM 6,000 MB, 60 s on 20 Jul (V23 row LEVELS: kind, needs, status, mem_mb, seconds_20jul).
> > > >
> > > > Edition history: card lines 1 (edition 12), 3, 5, 7, 9, 13, 33, 41, 49, 59.
> > > >
> > > > Card edition 12 (LV11, 6 Oct 2026 15:19Z) = edition 10 (registers/CARD_LEVELS_V10.md 9adb657db322a2a8) with line 1 (its title) and line 55 (the part 4 heading: 75 cases, EDGES_LEVELS_V6.tsv) changed and the part 4 rows N16 and N17 added (lines 136 and 137); every other line n of V10 is line n of V12 up to 135 and line n+2 from 136 (checked line by line 16:0xZ). The code is the same, code/prod_LEVELS_v8.py 77af5d261ecd6322: V12 is the newest card of the edition in force (the JUDGE, FOR ARC 08:31:16Z), so this file cites V12's lines; the built days of section 9 were made under V10's text, whose rules V12 keeps. Not cited: INV2's unruled draft 6a2df08a964cc5c6 (once registers/CARD_LEVELS_V11.md), moved at 15:50:25Z to registers/_quarantine/CARD_LEVELS_V11_INV2_unruled_draft.md (hb/INV2.txt 15:58:45Z; the JUDGE, FOR INV2 15:25:44Z and 15:55:15Z).
> >

## 1. What it is (card part 1, lines 29 to 36)

Card edition 12, as edition 10, states only its changes: part 1 (lines 29 to 36) begins "As edition 5"; CARD_LEVELS_V5.md 5a97fbadc79c62a3 line 19: "As edition 4 (and edition 3's part 1)". The full part 1 is CARD_LEVELS_V3.md 2af73db3bdda5dfb lines 13 to 118:

| question | CARD_LEVELS_V3.md lines |
|---|---|
| What it is | 15 to 16 |
| What it is used for | 17 to 18 |
| How to read it | 19 to 27 |
| Who reads it today, and by what rule | 28 to 40 |
| The five decisions | 41 to 42 |
| The settings | 43 to 54 |
| The scale and the limits | 55 to 99 |
| min_count for the coins: measured, put to the owner | 100 to 118 |

## 2. The metrics: 1,687 names built on 21 Jul, in 61 name patterns over 47 settings (all 1,687 in the register)

A LEVELS name is '<setting>' (the fifth of the setting's value against its own scale), or '<setting>.<part>' (a cut, a count, or a variant beside, switched off). Card edition 12, as edition 10, keeps edition 5's names and adds '.positions_off'; the names are defined in the card chain: V3 = CARD_LEVELS_V3.md 2af73db3bdda5dfb (lines 135 to 140, Outputs), V5 = CARD_LEVELS_V5.md 5a97fbadc79c62a3 (line 23), V10 = CARD_LEVELS_V10.md 9adb657db322a2a8 (line 39). Name list: volat_l0b/20260721 (20260721_r5), parts/LEVELS.manifest.tsv.

One row per name pattern (ruling 4 A):

| name pattern | names built 21 Jul | defined at |
|---|---|---|
| <setting> | 47 | V3 line 137 (the fifth) |
| <setting>.engine_exh_base_off | 34 | V5 line 23 |
| <setting>.few_off | 47 | V3 line 138; V5 line 23 |
| <setting>.min_count_off | 11 | V3 line 138; V5 line 23 |
| <setting>.n | 47 | V3 line 136 |
| <setting>.n_empty | 47 | V3 line 136 |
| <setting>.n_zero | 47 | V3 line 136 |
| <setting>.positions_off | 34 | V3 lines 136, 138; V12 line 39 |
| <setting>.q1 | 47 | V3 line 136 |
| <setting>.q2 | 47 | V3 line 136 |
| <setting>.q3 | 47 | V3 line 136 |
| <setting>.w200_off | 8 | V3 line 138; V5 line 23 |
| <setting>.w30_off | 42 | V3 line 138; V5 line 23 |
| <setting>.w60_off | 8 | V3 line 138; V5 line 23 |
| <setting>.w7_off | 47 | V3 line 138; V5 line 23 |
| <setting>.w90_off | 8 | V3 line 138; V5 line 23 |
| <setting>.engine_exh_base_off.n | 34 | V5 line 23 |
| <setting>.engine_exh_base_off.n_empty | 34 | V5 line 23 |
| <setting>.engine_exh_base_off.n_zero | 34 | V5 line 23 |
| <setting>.engine_exh_base_off.q1 | 34 | V5 line 23 |
| <setting>.engine_exh_base_off.q2 | 34 | V5 line 23 |
| <setting>.engine_exh_base_off.q3 | 34 | V5 line 23 |
| <setting>.min_count_off.q1 | 11 | V3 line 136; V5 line 23 |
| <setting>.min_count_off.q2 | 11 | V3 line 136; V5 line 23 |
| <setting>.min_count_off.q3 | 11 | V3 line 136; V5 line 23 |
| <setting>.positions_off.n | 34 | V3 lines 136, 138; V12 line 39 |
| <setting>.positions_off.n_empty | 34 | V3 lines 136, 138; V12 line 39 |
| <setting>.positions_off.n_zero | 34 | V3 lines 136, 138; V12 line 39 |
| <setting>.positions_off.q1 | 34 | V3 lines 136, 138; V12 line 39 |
| <setting>.positions_off.q2 | 34 | V3 lines 136, 138; V12 line 39 |
| <setting>.positions_off.q3 | 34 | V3 lines 136, 138; V12 line 39 |
| <setting>.w200_off.n | 8 | V3 line 136 |
| <setting>.w200_off.n_empty | 8 | V3 line 136 |
| <setting>.w200_off.n_zero | 8 | V3 line 136 |
| <setting>.w200_off.q1 | 8 | V3 line 136 |
| <setting>.w200_off.q2 | 8 | V3 line 136 |
| <setting>.w200_off.q3 | 8 | V3 line 136 |
| <setting>.w30_off.n | 42 | V3 line 136 |
| <setting>.w30_off.n_empty | 42 | V3 line 136 |
| <setting>.w30_off.n_zero | 42 | V3 line 136 |
| <setting>.w30_off.q1 | 42 | V3 line 136 |
| <setting>.w30_off.q2 | 42 | V3 line 136 |
| <setting>.w30_off.q3 | 42 | V3 line 136 |
| <setting>.w60_off.n | 8 | V3 line 136 |
| <setting>.w60_off.n_empty | 8 | V3 line 136 |
| <setting>.w60_off.n_zero | 8 | V3 line 136 |
| <setting>.w60_off.q1 | 8 | V3 line 136 |
| <setting>.w60_off.q2 | 8 | V3 line 136 |
| <setting>.w60_off.q3 | 8 | V3 line 136 |
| <setting>.w7_off.n | 47 | V3 line 136 |
| <setting>.w7_off.n_empty | 47 | V3 line 136 |
| <setting>.w7_off.n_zero | 47 | V3 line 136 |
| <setting>.w7_off.q1 | 47 | V3 line 136 |
| <setting>.w7_off.q2 | 47 | V3 line 136 |
| <setting>.w7_off.q3 | 47 | V3 line 136 |
| <setting>.w90_off.n | 8 | V3 line 136 |
| <setting>.w90_off.n_empty | 8 | V3 line 136 |
| <setting>.w90_off.n_zero | 8 | V3 line 136 |
| <setting>.w90_off.q1 | 8 | V3 line 136 |
| <setting>.w90_off.q2 | 8 | V3 line 136 |
| <setting>.w90_off.q3 | 8 | V3 line 136 |

One row per setting (registers/SETTINGS_LEVELS_V5.tsv ab5f3b5b1da52cfa, 57 rows; the input's definition is a line of the input producer's newest card):

| setting | input | scope | names built 21 Jul | register lines | the input's definition |
|---|---|---|---|---|---|
| A1.S01 | A1 S01 | coin | 19 | 8137 to 8155 | CARD_A1_V4.md line 68 |
| A1.S02 | A1 S02 | coin | 19 | 8156 to 8174 | CARD_A1_V4.md line 69 |
| A1.S03 | A1 S03 | coin | 19 | 8175 to 8193 | CARD_A1_V4.md line 70 |
| A1.S04 | A1 S04 | coin | 19 | 8194 to 8212 | CARD_A1_V4.md line 71 |
| A1.S05 | A1 S05 | coin | 47 | 8213 to 8259 | CARD_A1_V4.md line 72 |
| A1.S06 | A1 S06 | coin | 47 | 8260 to 8306 | CARD_A1_V4.md line 73 |
| A1.S07 | A1 S07 | coin | 19 | 8307 to 8325 | CARD_A1_V4.md line 74 |
| A1.S08 | A1 S08 | coin | 47 | 8326 to 8372 | CARD_A1_V4.md line 75 |
| A1.S09 | A1 S09 | coin | 47 | 8373 to 8419 | CARD_A1_V4.md line 76 |
| A1.S10 | A1 S10 | coin | 47 | 8420 to 8466 | CARD_A1_V4.md line 77 |
| A1.S11 | A1 S11 | coin | 47 | 8467 to 8513 | CARD_A1_V4.md line 78 |
| A1.S12 | A1 S12 | market | 43 | 8514 to 8556 | CARD_A1_V4.md line 79 |
| A1.S13 | A1 S13 | market | 43 | 8557 to 8599 | CARD_A1_V4.md line 80 |
| E1.er_30m | C4 S06 | market | 36 | 9068 to 9103 | CARD_C4_V2.md line 57 |
| E1.er_2h | C4 S07 | market | 36 | 9032 to 9067 | CARD_C4_V2.md line 58 |
| E1.vel | C6 S01 | market | 36 | 9608 to 9643 | CARD_C6_V4.md line 59 |
| E1.accel | C6 S02 | market | 36 | 8600 to 8635 | CARD_C6_V4.md line 60 |
| E1.accel_z | C6 S03 | market | 36 | 8636 to 8671 | CARD_C6_V4.md line 61 |
| E1.pos_6h | C6 S05 | market | 36 | 9212 to 9247 | CARD_C6_V4.md line 63 |
| E1.stretch_z | C6 S04 | market | 36 | 9428 to 9463 | CARD_C6_V4.md line 62 |
| E1.run_min | C6 S06 | market | 36 | 9284 to 9319 | CARD_C6_V4.md line 64 |
| E1.volx | C4 S10 | market | 36 | 9644 to 9679 | CARD_C4_V2.md line 61 |
| E1.dvol | C4 S11 | market | 36 | 8996 to 9031 | CARD_C4_V2.md line 62 |
| E1.tide_60s | C5 S09 | market | 36 | 9572 to 9607 | CARD_C5_V6.md line 57 |
| E1.breadth_5m | C5 S01 | market | 36 | 8780 to 8815 | CARD_C5_V6.md line 49 |
| E1.breadth_5m_bar | none yet breadth_5m_bar | market | 0 | none | none: no producer yet, so no row (rule 26, V12 line 53) |
| E1.up_share_15m | none yet up_share_15m | market | 0 | none | none: no producer yet, so no row (rule 26, V12 line 53) |
| E1.up_share_15m_b | none yet up_share_15m_b | market | 0 | none | none: no producer yet, so no row (rule 26, V12 line 53) |
| E1.d_up_share_30m | C5 S08 | market | 36 | 8852 to 8887 | CARD_C5_V6.md line 56 |
| E1.one_sided_15m | C5 S04 | market | 36 | 9176 to 9211 | CARD_C5_V6.md line 52 |
| E1.disp_15m | C5 S02 | market | 36 | 8960 to 8995 | CARD_C5_V6.md line 50 |
| E1.rotation | C5 S07 | market | 36 | 9248 to 9283 | CARD_C5_V6.md line 55 |
| E1.long_liq_coins_30s | A2 S01 | market | 36 | 9140 to 9175 | CARD_A2_V4.md line 49 |
| E1.short_liq_coins_30s | A2 S02 | market | 36 | 9320 to 9355 | CARD_A2_V4.md line 50 |
| E1.long_liq_z | A2 S03 | market | 0 | none | CARD_A2_V4.md line 51 |
| E1.short_liq_z | A2 S04 | market | 0 | none | CARD_A2_V4.md line 52 |
| E1.wave_now | A4 S06 | market | 36 | 9680 to 9715 | CARD_A4_V4.md line 57 |
| E1.min_since_wave_cached | none yet min_since_wave_cached | market | 0 | none | none: no producer yet, so no row (rule 26, V12 line 53) |
| E1.whale_net | B1 S15 | market | 36 | 9752 to 9787 | CARD_B1_V6.md line 66 |
| E1.whale_net_1000t | B1 S16 | market | 36 | 9788 to 9823 | CARD_B1_V6.md line 67 |
| E1.whale_flow | B1 S17 | market | 36 | 9716 to 9751 | CARD_B1_V6.md line 68 |
| E1.taker | B1 S12 | market | 36 | 9464 to 9499 | CARD_B1_V6.md line 63 |
| E1.taker_shift | B1 S14 | market | 36 | 9536 to 9571 | CARD_B1_V6.md line 65 |
| E1.taker_drift | B1 S13 | market | 36 | 9500 to 9535 | CARD_B1_V6.md line 64 |
| E1.book_imbalance | D4 S12 | market | 36 | 8744 to 8779 | CARD_D4_V3.md line 57 |
| E1.funding_z | E1 S07 | market | 36 | 9104 to 9139 | CARD_E1_V5.md line 66 |
| E1.basis_vel_60s | E3 S02 | market | 36 | 8708 to 8743 | CARD_E3_V1.md line 44 |
| E1.basis_vel_300s | E3 S03 | market | 36 | 8672 to 8707 | CARD_E3_V1.md line 45 |
| E1.depth | D3 S16 | market | 36 | 8888 to 8923 | CARD_D3_V4.md line 64 |
| E1.spread | D2 S04 | market | 36 | 9356 to 9391 | CARD_D2_V1.md line 45 |
| E1.depth_thin_z | D3 S17 | market | 36 | 8924 to 8959 | CARD_D3_V4.md line 65 |
| E1.spread_z | D2 S05 | market | 36 | 9392 to 9427 | CARD_D2_V1.md line 46 |
| E1.cluster_30m | none yet cluster_30m | market | 0 | none | none: no producer yet, so no row (rule 26, V12 line 53) |
| E1.cluster_60m | none yet cluster_60m | market | 0 | none | none: no producer yet, so no row (rule 26, V12 line 53) |
| E1.cluster_excess_30m | none yet cluster_excess_30m | market | 0 | none | none: no producer yet, so no row (rule 26, V12 line 53) |
| E1.cluster_excess_60m | none yet cluster_excess_60m | market | 0 | none | none: no producer yet, so no row (rule 26, V12 line 53) |
| E1.cofire_5m | Y3 S05 | market | 36 | 8816 to 8851 | CARD_Y3_V9.md line 61 |

Notes, each with its source:
- Every name follows the card's processing rules: V3 part 3 (lines 157 to 190) with the rules each later edition adds (V12 part 3, lines 45 to 54: rules 25 and 26).
- The fires-base settings (34 with a producer) carry '.positions_off' and '.engine_exh_base_off'; on 20 and 21 Jul every '.positions_off' scale is NOT_FILLED (V12 line 43, registers/LEVELS_JULY_POSITIONS_V1.md).
- Fifths: LEVELS's own names are fifths NO in the register (every row of METRIC_CLOCK_FIFTHS_V2 lines 8137 to 9823).
- Ruling 5 (DEFINITIONS_OWED_20261005.md bf5c67a0c8af4b52): no row of that file is this producer's.
- A gap ARC found: registers/SETTINGS_LEVELS_V5.tsv names A2 S03 and S04 as the inputs of E1.long_liq_z and E1.short_liq_z, yet the 21 Jul final holds no LEVELS name for either and METRIC_CLOCK_FIFTHS_V2 no line (A2 builds both settings: CARD_A2_V4.md lines 51 and 52; section 2 of registers/ARCH_A2_V1.md).

## 3. Inputs (card part 2, lines 37 to 44)

- Part 2's headings: none in bold.
- Producers it needs in a day build (V23 column needs, read from their built parts): PREP_LVF_C4C6,PREP_LVF_C5,PREP_LVF_D2,PREP_LVF_D3,PREP_LVF_D4,PREP_LVF_A2,PREP_LVF_A4,PREP_LVF_B1,PREP_LVF_E1,PREP_LVF_E3,PREP_LVF_Y3.
- Producer code its edition names (grep of code/prod_LEVELS_v8.py): prod_A1_v1 (NOT the edition in force: prod_A1_v2.py); prod_A2_v1 (the edition in force); prod_A4_v1 (the edition in force); prod_B1_v2 (the edition in force); prod_C4_v1 (the edition in force); prod_C5_v2 (the edition in force); prod_C6_v3 (the edition in force); prod_D2_v1 (the edition in force); prod_D3_v3 (the edition in force); prod_D4_v1 (the edition in force); prod_E1_v1 (NOT the edition in force: prod_E1_v2.py); prod_E3_v1 (the edition in force); prod_LEVELS_v1 (NOT the edition in force: prod_LEVELS_v8.py); prod_LEVELS_v2 (NOT the edition in force: prod_LEVELS_v8.py); prod_LEVELS_v3 (NOT the edition in force: prod_LEVELS_v8.py); prod_LEVELS_v4 (NOT the edition in force: prod_LEVELS_v8.py); prod_LEVELS_v5 (NOT the edition in force: prod_LEVELS_v8.py); prod_LEVELS_v6 (NOT the edition in force: prod_LEVELS_v8.py); prod_LEVELS_v7 (NOT the edition in force: prod_LEVELS_v8.py); prod_Y3_v3 (NOT the edition in force: prod_Y3_v4.py); prod_stamper_v2.
- Its driver work_DB2/drivers_v3/drive_db2_LEVELS_anyday_v2.py (sha16 on disk 52b0580e36c79a7c) names: prod_LEVELS_v7 (NOT the edition in force: prod_LEVELS_v8.py); prod_LEVELS_v8 (the edition in force).
- Code of code/ it imports: l0b_fire_form_v1.py ddabd763d8519738, paths_v1.py e76599a8904cc60c, prod_A1_v1.py a3a48073381fae4a, prod_A2_v1.py fd2c3a23d1d8cdb2, prod_reader_fire_list_v1.py bd163d9fe632c1b3, prod_stamper_v2.py 3dbca3dc161f813a.
- Settings files its code names: SETTINGS_LEVELS_V2.tsv, SETTINGS_LEVELS_V3.tsv, SETTINGS_LEVELS_V4.tsv, SETTINGS_LEVELS_V5.tsv.
- The inputs of the 21 Jul final (volat_l0b/20260721 = 20260721_r6, parts/LEVELS.inputs.tsv, byte-equal to 20260721_r5's), 6 rows; by kind: driver 2, edition 1, job 1, settings 1, writer 1. The first 40:

| kind | name | sha16 |
|---|---|---|
| job | 7030 | - |
| driver | drive_db2_LEVELS_anyday_v2.py | 52b0580e36c79a7c |
| driver | day_build_v30.py | 8ffa5df3558da5a6 |
| edition | prod_LEVELS_v8.py | 77af5d261ecd6322 |
| settings | SETTINGS_LEVELS_V5.tsv | ab5f3b5b1da52cfa |
| writer | l0b_write_v2.py | 42623d6e674bd988 |

## 4. Outputs (card part 2, lines 37 to 44)

- Part 2's output lines: none in bold.
- Files of a built day, in volat_l0b/<D> (the form: registers/UI_DATA_INTERFACE_V2.md d11555ed2dc665d1, section 2): LEVELS.tsv.gz; parts/LEVELS.manifest.tsv (the name list); parts/LEVELS.inputs.tsv; by_coin/<COIN>.tsv.gz; MANIFEST_<D>.tsv and SEAL_<D>.tsv.
- Size, from parts/LEVELS.manifest.tsv of each day folder: 4,956,162 rows, 1,687 names, 51 coins on 20260720; 4,953,102 rows, 1,687 names, 52 coins on 20260721; 4,779,696 rows, 1,687 names, 54 coins on 20260917.
- registers/UI_DATA_INTERFACE_V2.md lines naming LEVELS: 195, 207, 210, 214, 219, 282, 290, 304, 332, 362, 405, 408, 444, 449, 461, 468, 477, 490, 656, 657, 658, 659, 660, 661, 662, 663, 664, 665, 666, 667, 668, 669, 670, 712.

## 5. How it is computed (card part 3, lines 45 to 54)

- Part 3's headings: none in bold.
- In the code: 68 lines marked '# M:' (64 different names) in code/prod_LEVELS_v8.py (grep).
- Lines of the card holding the word OPEN: 5, 7, 13, 17, 31, 53, 160, 161, 162, 164.
- Card edition 12, as edition 10, states only its changes; the base rules are CARD_LEVELS_V3.md 2af73db3bdda5dfb part 3 (lines 157 to 190), with each later edition's rules (V5 part 3 and V12 part 3).

## 6. Edge cases (card part 4, lines 55 to 138; registers/EDGES_LEVELS_V6.tsv 822e2d3e6ec9594b)

- 75 rows in EDGES_LEVELS_V6.tsv: 17 shared input cases (N ids), 58 own cases (E ids); edition 12 adds N16 (input empty NO_READER) and N17 (input empty ZERO_SPREAD), card lines 136 and 137 (EDGES_LEVELS_V5.tsv 61383d6d42ac1094, edition 9's, held 73).
- Part 4's headings: none in bold.
- Per name pattern or family: section 2.
- The check: code/edges_check_v14.py e19171305bb52189 with --card (case ids E<n> or N<n>).

## 7. Tests (card part 5, lines 139 to 183)

Every row of part 5's test tables (the tests of editions 5 and 9; editions 10 and 12 changed no test; the first cell, its line, and the card's words, quoted, cut at 200 characters):

| test | card line | the card says |
|---|---|---|
| The fill by at_many, proven on the build days | 143 | "fill_LV5_v1.py a05ce4b1e6c3fd00, jobs 6344 (A2 A4 B1 E1 E3 Y3), 6345 (C4 C6), 6346 (C5), 6347 (D2), 6348 (D3), 6349 (D4): each family's own plain at(e) on 3 (light) or 2 (heavy) fires of 17 Sep and of" |
| The fill of the 14 days | 144 | "jobs 6362 (A2 A4 B1 E1 E3 Y3, 6 to 19 Jul), 6363 (the same, 3 to 16 Sep; A4 3 Sep again by 6428), 6364 (C4), 6365 (C6), 6366 (C5), 6367 (D2), 6368 (D3), 6369 (D4), 6 to 19 Jul / 84 + 84 + 6 x 14 famil" |
| T2 hand answers against the reading | 145 | "edges_check_v14.py --producer LEVELS --tag LEVELS --card (this card's case table, draft 67dfc6581cbea216, the same 71 ids and code lines) --selftest, job 6418; oracle_LEVELS_v4.py 6fd219932c518694, ED" |
| T1 every case through the producer | 146 | "prove_LEVELS_v7.py 4eb0518e7536cbc7 --root work_LV5/plants_r4 --workers 12, job 6444 / T1 LEVELS: 71 cases planted (13.0 s) and run through prod_LEVELS_v7: PASS (66.3 s). Before it: job 6419 (prove v4" |
| Breaks | 147 | "prove_LEVELS_v7.py --break, job 6445: each rule changed inside every pool task (one() calls breaks(); a changed function is its source with one line replaced, compiled in the module's namespace), on t" |
| T3 real day 20 Jul, the FIRE calls | 148 | "t3_LV5_v3.py 43a7568f40f572c6 t3fire, job 6446: the 12 FIRE calls against the recompute apart (the engine and positions packs with numpy, the fill files with gzip and pickle, numpy.percentile linear, " |
| T3 real day 17 Sep, the FIRE calls | 149 | "the same, job 6447 / EQUAL: 1,020 cut rows and 43,452 fifths, 213 fires; C4, C5, C6, D2, D3, D4 NOT_FILLED in producer and recompute (their Sep windows are not filled: the Sep book_ticker, quotes and " |
| T3 MIN8 and SEC5 | 150 | "t3_LV5_v3 t45 (jobs 6446, 6447): their hashes against edition 4's recorded T5 / EQUAL on both days (17 Sep MIN8:712b066cb100d253, SEC5:0623f0af396a672f; 20 Jul MIN8:c9d01c3bd8a248c2, SEC5:f930d6efb384" |
| T4 stamps | 151 | "t45, jobs 6446, 6447: stamp_rows on every row of the 14 calls / 20 Jul 4,956,162 stamps, 17 Sep 4,779,696: known_at never after as_of; no empty without a reason; the stamper refuses both planted fault" |
| T5 same bytes | 152 | "t45: each call twice, the hash of the names sorted and the manifest / SAME BYTES, every call on both days (20 Jul 'MIN8:c9d01c3bd8a248c2' to 'FIRE_Y3:716799fc26eede79', 17 Sep 'MIN8:712b066cb100d253' " |
| Built 20 Jul (a rebuild) | 153 | "job 6436_judge_l0b_LEVELS_20260720, drive_l0b_LEVELS_v7.py 409c9b929783b39c; the edition 4 file moved before into 20260720/_superseded (LEVELS.tsv.gz.prod_LEVELS_v4_aa09bd0ff412ac6e, LEVELS.manifest.t" |
| Built 17 Sep (a rebuild) | 154 | "job 6437_judge_l0b_LEVELS; the edition 4 file moved before into 20260917/_superseded (LEVELS.tsv.gz.prod_LEVELS_v4_da4a21a4c2768f44, LEVELS.manifest.tsv.prod_LEVELS_v4) / EQUAL to the T5: 4,779,696 ro" |
| Memory (MEM_MB declared against the peaks measured, board/PEAKS_20261005.tsv) | 155 | "the fills, the tests and the builds / no job over its declaration: fillD light 4,288 of 14,000; C4C6 10,071 of 20,000; C5 14,954 of 20,000; D2 10,696 of 14,000; D3 4,421 of 10,000; D4 7,513 of 15,000;" |
| T2 hand answers against the reading | 172 | "edges_check_v14.py --producer LEVELS --tag LEVELS --edges (work_LV8/EDGES_LEVELS_V5_d1.tsv, the same bytes as registers/EDGES_LEVELS_V5.tsv 61383d6d42ac1094) --card (this card's draft d1 9b3a317950f77" |
| T1 every case through the producer | 173 | "prove_LEVELS_v8.py f886f6c0fe37bb7d --root work_LV8/plants_r1 --workers 12, job 6957 / T1 LEVELS: 73 cases planted (10.8 s) and run through prod_LEVELS_v8: PASS (51.5 s); E50, E71, E72, E73 through fi" |
| Breaks | 174 | "prove_LEVELS_v8.py --break, job 6958: each rule changed inside every pool task, on the cases it touches; a crash is not counted / 21 of 21 caught, 0 crashed: the 18 of edition 7 with edition 7's count" |
| T3 real day 20 Jul | 175 | "job 6970: work_LV8/drive_l0b_LEVELS_v8.py c645283891e0f43f into the scratch root work_LV8/l0b_scratch_r1, then work_LV8/t3_fid_v7.py 9fdd8f83e56d4262 --fire-re '^E1\.[a-z0-9_]+(\.(w7_off, w30_off, eng" |
| T3 real day 17 Sep | 176 | "the same, job 6970, against edition 7's built day (3126aabcfe63a065) / PASS: F1 4,779,696 rows, 0 differ but the fid (43,452 fire rows; 4,736,244 rows of no fire equal in all 8 fields); F2 0 (213 fire" |
| T3 MIN8 and SEC5 | 177 | "job 6970: the driver's hashes against edition 7's recorded T5 / EQUAL on both days (20 Jul MIN8:c9d01c3bd8a248c2, SEC5:f930d6efb384c765; 17 Sep MIN8:712b066cb100d253, SEC5:0623f0af396a672f)" |
| T4 stamps | 178 | "the JUDGE's ruling 21:21:16Z: T3's F1 (every stamp field of every row equal to edition 7's, whose T4 passed in jobs 6446 and 6447: 4,956,162 and 4,779,696 stamps) and day_complete_v11 B1 to B6 on the " |
| T5 same bytes | 179 | "the driver twice (ruling 21:21:16Z): run 1 into the scratch root (job 6970), run 2 the build, given run 1's hash string as recorded (the writer's verdict EQUAL = the same bytes) / run 1: 20 Jul FIRE_A" |

Edition 12's own test (not in the card): T2 on registers/CARD_LEVELS_V12.md with registers/EDGES_LEVELS_V6.tsv: PASS, job 8388 (lane Q_HEAVY, rc 0, 63 s), work_LV11/JOB8388.log af2531e8d5647f7f lines 12 and 13: 'SELFTEST: ALL EXPECTATIONS HOLD', 'EDGES LEVELS: 75 cases, 57 settings: PASS (63.0 s)' (hb/LV11.txt 15:24:05Z). T1 of N16 and N17 is not recorded: the card's T1 (job 6957) ran edition 9's 73 cases; the JUDGE's ruling (FOR LV11 11:23:32Z) asked for the T2 only.

Files part 5 names, with their sha16 on disk today:

| file | sha16 | card lines |
|---|---|---|
| code/drive_l0b_LEVELS_v7.py | NOT IN code/ | 153, 166 |
| code/drive_l0b_LEVELS_v8.py | NOT IN code/ | 175, 183 |
| code/edges_check_v14.py | e19171305bb52189 | 145, 172 |
| code/fill_LV5_v1.py | a05ce4b1e6c3fd00 | 143, 166, 183 |
| code/l0b_fire_form_v1.py | ddabd763d8519738 | 183 |
| code/oracle_LEVELS_v4.py | 6fd219932c518694 | 145, 166, 172, 183 |
| code/prod_LEVELS_v5.py | fa7a46ed0299a119 | 166 |
| code/prod_LEVELS_v6.py | 4bd7f003498fa699 | 166 |
| code/prod_LEVELS_v7.py | 7d22b7f57a7f6d89 | 166 |
| code/prod_LEVELS_v8.py | 77af5d261ecd6322 | 183 |
| code/prove_LEVELS_v4.py | 42ebb7a13274fb7a | 166 |
| code/prove_LEVELS_v5.py | 3b8683a57a1f45e4 | 166 |
| code/prove_LEVELS_v6.py | d15709d1bad59fc5 | 166 |
| code/prove_LEVELS_v7.py | 4eb0518e7536cbc7 | 146, 147, 166 |
| code/prove_LEVELS_v8.py | f886f6c0fe37bb7d | 173, 174, 183 |
| code/t3_LV5_v3.py | NOT IN code/ | 148, 166 |
| code/t3_fid_v7.py | NOT IN code/ | 175, 183 |
| work_LV5/FIRES_LEVELS_20260720.tsv | d08f4526c0d93115 | 166 |
| work_LV5/JOB | a name pattern in the card, not one file | 139 |
| work_LV5/drive_l0b_LEVELS_v7.py | 409c9b929783b39c | 166 |
| work_LV5/fill | a folder | 183 |
| work_LV5/plants_r4 | a folder | 146 |
| work_LV5/t3_LV5_v3.py | 43a7568f40f572c6 | 166 |
| work_LV8/EDGES_LEVELS_V5_d1.tsv | 61383d6d42ac1094 | 172 |
| work_LV8/JOB | a name pattern in the card, not one file | 168 |
| work_LV8/JOB6970.log | 418636a246879146 | 179 |
| work_LV8/REPORT_LV8_V1.md | ac648b29eb17d524 | 178, 179, 181 |
| work_LV8/STEP1_LV8_V2.md | 753f5ced326d4cf2 | 183 |
| work_LV8/drive_l0b_LEVELS_v8.py | c645283891e0f43f | 175, 183 |
| work_LV8/l0b_scratch_r1 | a folder | 175 |
| work_LV8/plants_r1 | a folder | 173 |
| work_LV8/t3_fid_v7.py | 9fdd8f83e56d4262 | 175, 183 |

Runner jobs part 5 names, and their logs:

| job | log | card lines |
|---|---|---|
| 6009 | orch1_20260817/runner/Q_V1/logs/6009_judge_LV4_T3min_0917.log; orch1_20260817/runner/Q_V1/logs/6009_judge_LV4_T3min_0917.status | 150 |
| 6037 | orch1_20260817/runner/Q_JUDGE/logs/6037_judge_LV4_T3_20260720.log; orch1_20260817/runner/Q_JUDGE/logs/6037_judge_LV4_T3_20260720.status | 150 |
| 6344 | orch1_20260817/runner/Q_JUDGE/logs/6344_judge_LV5_fillD_light.log; orch1_20260817/runner/Q_JUDGE/logs/6344_judge_LV5_fillD_light.status | 143 |
| 6362 | orch1_20260817/runner/Q_HEAVY/logs/6362_judge_LV5_fillW_light_jul.log; orch1_20260817/runner/Q_HEAVY/logs/6362_judge_LV5_fillW_light_jul.status | 144 |
| 6418 | orch1_20260817/runner/Q_JUDGE/logs/6418_judge_LV5_T2.log; orch1_20260817/runner/Q_JUDGE/logs/6418_judge_LV5_T2.status | 145 |
| 6419 | orch1_20260817/runner/Q_FAST/logs/6419_judge_LV5_T1.log; orch1_20260817/runner/Q_FAST/logs/6419_judge_LV5_T1.status | 146 |
| 6432 | orch1_20260817/runner/Q_JUDGE/logs/6432_judge_LV5_T1b.log; orch1_20260817/runner/Q_JUDGE/logs/6432_judge_LV5_T1b.status | 146 |
| 6434 | orch1_20260817/runner/Q_JUDGE/logs/6434_judge_LV5_T3T45_20260720.log; orch1_20260817/runner/Q_JUDGE/logs/6434_judge_LV5_T3T45_20260720.status | 148 |
| 6436 | orch1_20260817/runner/Q_JUDGE/logs/6436_judge_l0b_LEVELS_20260720.log; orch1_20260817/runner/Q_JUDGE/logs/6436_judge_l0b_LEVELS_20260720.status | 153 |
| 6437 | orch1_20260817/runner/Q_BUILD/logs/6437_judge_l0b_LEVELS.log; orch1_20260817/runner/Q_BUILD/logs/6437_judge_l0b_LEVELS.status | 154 |
| 6444 | orch1_20260817/runner/Q_FAST/logs/6444_judge_LV5_T1d.log; orch1_20260817/runner/Q_FAST/logs/6444_judge_LV5_T1d.status | 146 |
| 6445 | orch1_20260817/runner/Q_HEAVY/logs/6445_judge_LV5_breaks_d.log; orch1_20260817/runner/Q_HEAVY/logs/6445_judge_LV5_breaks_d.status | 147 |
| 6446 | orch1_20260817/runner/Q_V1/logs/6446_judge_LV5_T3T45v7_20260720.log; orch1_20260817/runner/Q_V1/logs/6446_judge_LV5_T3T45v7_20260720.status | 148, 150, 151, 152, 157, 178 |
| 6447 | orch1_20260817/runner/Q_V2/logs/6447_judge_LV5_T3T45v7_20260917.log; orch1_20260817/runner/Q_V2/logs/6447_judge_LV5_T3T45v7_20260917.status | 149, 150, 151, 152, 157, 178 |
| 6955 | orch1_20260817/runner/Q_JUDGE/logs/6955_judge_LV8_T2.log; orch1_20260817/runner/Q_JUDGE/logs/6955_judge_LV8_T2.status | 172 |
| 6957 | orch1_20260817/runner/Q_JUDGE/logs/6957_judge_LV8_T1.log; orch1_20260817/runner/Q_JUDGE/logs/6957_judge_LV8_T1.status | 173 |
| 6958 | orch1_20260817/runner/Q_BUILD/logs/6958_judge_LV8_breaks.log; orch1_20260817/runner/Q_BUILD/logs/6958_judge_LV8_breaks.status | 174 |
| 6970 | orch1_20260817/runner/Q_HEAVY/logs/6970_judge_LV8_T3T5.log; orch1_20260817/runner/Q_HEAVY/logs/6970_judge_LV8_T3T5.status | 175, 176, 177, 179 |


## 8. Interfaces: who reads LEVELS, and how

| reader | what it reads | how | source |
|---|---|---|---|
| COIN_C2 (prod_COIN_C2_v2.py) | the code of prod_LEVELS_v4 (an import) | prod_COIN_C2_v2.py imports prod_LEVELS_v4: NOT the edition in force (prod_LEVELS_v8.py); which of its functions it calls is not checked here | grep of prod_COIN_C2_v2.py |
| FIFTHS (prod_FIFTHS_v6.py) | the code of prod_LEVELS_v4 (an import) | prod_FIFTHS_v6.py imports prod_LEVELS_v4: NOT the edition in force (prod_LEVELS_v8.py); which of its functions it calls is not checked here | grep of prod_FIFTHS_v6.py |
| HEALTH (prod_HEALTH_v5.py) | the code of prod_LEVELS_v1 (an import) | prod_HEALTH_v5.py imports prod_LEVELS_v1: NOT the edition in force (prod_LEVELS_v8.py); which of its functions it calls is not checked here | grep of prod_HEALTH_v5.py |
| WORDS (prod_WORDS_v7.py) | the code of prod_LEVELS_v2 (an import) | prod_WORDS_v7.py imports prod_LEVELS_v2: NOT the edition in force (prod_LEVELS_v8.py); which of its functions it calls is not checked here | grep of prod_WORDS_v7.py |
| WORDS (prod_WORDS_v7.py) | LEVELS's built part | handed in by the day build | V23 row WORDS, column needs: LEVELS |
| HEALTH (prod_HEALTH_v5.py) | LEVELS's built part | handed in by the day build | V23 row HEALTH, column needs: LEVELS |
| the UI | every name, per coin | u2_read.py 9e36daa49433e596 reads volat_l0b/<D> (by_coin/) | L0B_READERS_AUDIT_V1.md a2c7aea1c2de2448 line 32; UI_EVERY_METRIC_V1.md 10d26a8e60f7f1b8 (20 and 21 Jul: 44,245 of 44,245 producer and name pairs found) |

- Name only, no import line (a docstring, a comment or a string; nothing read through it): the edition or driver of COIN_C2, PREP_LVF_A2, PREP_LVF_A4, PREP_LVF_B1, PREP_LVF_C4C6, PREP_LVF_C5, PREP_LVF_D2, PREP_LVF_D3, PREP_LVF_D4, PREP_LVF_E1, PREP_LVF_E3, PREP_LVF_Y3 names prod_LEVELS_v1, prod_LEVELS_v5.
- registers/L0B_READERS_AUDIT_V1.md a2c7aea1c2de2448 lines naming LEVELS: -.
- An import row says which edition's code the reader loads; ARCH_A1_V1.md and registers/A1_EDITION_USE_V1.md 8cb0638a01931ed5 show what such a row can mean for the values (A1).
- The card's own readers: part 1, "Who reads it today" (section 1).
- Checked again on the 59 rows of L0B_EDITIONS_V24 (NAUTILUS included, 16:0xZ), every column: the rows naming LEVELS are COIN_C2, FIFTHS, WORDS and HEALTH (the table above), the PREP_LVF rows LEVELS needs, and three more by column sha16_checks_20jul (the code their jobs load): PREP_TCC1C3 and PREP_TCC1B prod_LEVELS_v1.py c75831b5989c5694, TRUTH_COPIES prod_LEVELS_v4.py a0ffb5c1a6cfcc45, older editions, not prod_LEVELS_v8 (which of their functions run is not checked here); HEALTH's driver work_H1/tools/drive_l0b_HEALTH_v5c.py also names LEVELS.tsv.gz (the built part it hands in).
- The engine: no file ARC read records the engine reading LEVELS's built files (as ARCH_A1_V1.md section 8).

## 9. Build and days

- Every build and rebuild goes through code/day_build_v32.py f531637918e240c6 on the editions register (registers/DAY_BUILD_HOWTO_V4.md 7548cdd613ea1a71). LEVELS's driver: work_DB2/drivers_v3/drive_db2_LEVELS_anyday_v2.py 52b0580e36c79a7c, arguments '{D} - {PKL}/lvfill - {PKL}/levels_out', packs style script, MEM 6,000 MB (V23 row LEVELS).
- The editions of LEVELS in code/:

| file | sha16 | written UTC | status |
|---|---|---|---|
| code/prod_LEVELS_v1.py | c75831b5989c5694 | 2026-10-04T21:03:07Z | older |
| code/prod_LEVELS_v2.py | f881596d6423fce3 | 2026-10-05T00:35:14Z | older |
| code/prod_LEVELS_v3.py | c7024e0cf9da13c5 | 2026-10-05T05:59:40Z | older |
| code/prod_LEVELS_v4.py | a0ffb5c1a6cfcc45 | 2026-10-05T09:09:45Z | older |
| code/prod_LEVELS_v5.py | fa7a46ed0299a119 | 2026-10-05T12:19:55Z | older |
| code/prod_LEVELS_v6.py | 4bd7f003498fa699 | 2026-10-05T12:38:56Z | older |
| code/prod_LEVELS_v7.py | 7d22b7f57a7f6d89 | 2026-10-05T12:52:21Z | older |
| code/prod_LEVELS_v8.py | 77af5d261ecd6322 | 2026-10-05T21:11:12Z | in force (V24, as V23) |

- The days, from each day folder's parts/LEVELS.manifest.tsv (read 2026-10-06T10:35:56Z on the finals of then, 20260720_r3 and 20260721_r5; read again 15:4xZ on the finals of now, 20260720_r4 and 20260721_r6: parts/LEVELS.manifest.tsv, parts/LEVELS.inputs.tsv and the MANIFEST row byte-equal, LEVELS.tsv.gz re-hashed the same; the finals of 12 to 19 Jul moved to <D>_r4 at 14:36 to 14:52Z, registers/FINAL_DAYS_LOG.tsv, jobs 8371 and 8378: no LEVELS row in their MANIFEST nor in r3's; a final is the folder volat_l0b/<D> points to):

| day | folder | edition | rows | coins | LEVELS.tsv.gz sha16 | t5_hash | verdict | written UTC | sealed |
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
| 20260720 | 20260720_r4 | prod_LEVELS_v8.py | 4,956,162 | 51 | 3f3b9d3cb82a2293 | MIN8:c9d01c3bd8a248c2|SEC5:f930d6efb384c765|FIRE_A2:a0985f1fe8bda5ed|FIRE_A4:544ccf8036e3ab78|FIRE_B1:a343c4068238df14|FIRE_C4:02645653fd94209f|FIRE_C5:d8ae2e9eda7a07bc|FIRE_C6:bca7d3a46e42d23a|FIRE_D2:5af69c90423c587c|FIRE_D3:cad27b9670de5a95|FIRE_D4:e412fdf67a1918f0|FIRE_E1:afbacfcb3902b26d|FIRE_E3:a20eb5629bd07e06|FIRE_Y3:8b34d64b5709d93b | NO_T5 | 2026-10-06T00:21:00Z | yes |
| 20260721 | 20260721_r6 | prod_LEVELS_v8.py | 4,953,102 | 52 | 4f2678701bfe18f2 | MIN8:709b114d2b96775d|SEC5:7c420eb7d5fc28e9|FIRE_A2:5a24ff1a8b87298d|FIRE_A4:85be823306a808b1|FIRE_B1:debb72a70af323ae|FIRE_C4:3dcdf4248139facf|FIRE_C5:faac3f46173cb20b|FIRE_C6:c31d09215404d6ce|FIRE_D2:0f42616a501261cd|FIRE_D3:10119469c9a88f56|FIRE_D4:eeec10e7f083d0b9|FIRE_E1:6f3aaa6941b61ad0|FIRE_E3:44f1676dccd91a7a|FIRE_Y3:ffe70869879a5114 | NO_T5 | 2026-10-06T00:37:50Z | yes |
| 20260722 | 20260722 | not built | - | - | - | - | - | - | no |
| 20260917 | 20260917 | prod_LEVELS_v8.py | 4,779,696 | 54 | 94eacf8b7632b331 | MIN8:712b066cb100d253|SEC5:0623f0af396a672f|FIRE_A2:86dd1e50f492c0ac|FIRE_A4:5292c7bf71d0019a|FIRE_B1:4799c5f6b2734387|FIRE_C4:43f078777c045e30|FIRE_C5:3bee6bad79d10d5d|FIRE_C6:18fca9310241224e|FIRE_D2:0c9983de6ea623d0|FIRE_D3:e352af2dd0f04aad|FIRE_D4:3061fabdcb70d06a|FIRE_E1:8199b6a78abc62e8|FIRE_E3:71312e2036c63ab6|FIRE_Y3:3d85e7153a19f81e | EQUAL | 2026-10-05T21:43:59Z | no (no SEAL file) |

- NO_T5: no test hash is recorded for that day; EQUAL: the day's hash equals the recorded T5 (UI_DATA_INTERFACE_V2 line 106).
- The finals now (registers/FINAL_DAYS_LOG.tsv 12:02:02Z and 12:04:22Z, jobs 8340 and 8343, code/day_build_v32.py f531637918e240c6): 20260720 -> 20260720_r4 and 20260721 -> 20260721_r6, each the final of 10:25Z (20260720_r3, 20260721_r5) with NAUTILUS added; r3 and r5 moved, sealed, to ${DATA_DRIVE}/volat_l0b_old/. LEVELS.tsv.gz re-hashed 15:4xZ: 3f3b9d3cb82a2293 (20 Jul), 4f2678701bfe18f2 (21 Jul). Both finals are sealed on L0B_EDITIONS_V24 c197804d5f8537d0 (SEAL_<D>.tsv).

## 10. LEVELS's baseline rows (what the push check will read)

The rows LEVELS gets in the s2 table of the unit testbed/value_audit/ARCHITECTURE.md (ARCH_A1_V1.md section 12, form A, ruled). Sealed UTC = the file's modification time (stat, UTC). The first row is this file; its sha16 is written in the unit table, as a file cannot hold its own hash.

| piece | path (from this folder) | sha16 | sealed UTC | test that proves it | receipt | does | use when | reads | writes | calls |
|---|---|---|---|---|---|---|---|---|---|---|
| LEVELS architecture V1 | registers/ARCH_LEVELS_V1.md | (in the unit table) | (when written) | the owner's ruling of the form (ARCH_A1_V1.md section 13, ruled 6 Oct 10:1xZ) | hb/ARC.txt, ARC PACKAGE DONE | LEVELS's architecture: every name pattern to its card lines; inputs, outputs, edge cases, tests, readers, days | before reading or changing LEVELS | the registers it names | - | - |
| LEVELS card V12 | registers/CARD_LEVELS_V12.md | 9ec4013a8373a6c0 | 2026-10-06T15:16:53Z | T2 (edges_check_v14 --card), job 8388 | work_LV11/JOB8388.log af2531e8d5647f7f; card part 5 | LEVELS's definition | before reading or changing LEVELS | - | - | - |
| LEVELS card V10 (in the chain) | registers/CARD_LEVELS_V10.md | 9adb657db322a2a8 | 2026-10-06T07:06:14Z | the tests of its edition | its part 5 | the text the built days were made under (V12 = V10 with N16, N17 and the part 4 heading) | with card V12 | - | - | - |
| LEVELS card V3 (in the chain) | registers/CARD_LEVELS_V3.md | 2af73db3bdda5dfb | 2026-10-05T01:03:53Z | the tests of its edition | its part 5 | the base text editions 10 and 12 keep (section 2) | with card V12 | - | - | - |
| LEVELS card V5 (in the chain) | registers/CARD_LEVELS_V5.md | 5a97fbadc79c62a3 | 2026-10-05T10:19:05Z | the tests of its edition | its part 5 | the base text editions 10 and 12 keep (section 2) | with card V12 | - | - | - |
| LEVELS settings V5 | registers/SETTINGS_LEVELS_V5.tsv | ab5f3b5b1da52cfa | 2026-10-05T12:19:55Z | T1, T2 | card part 5 | the settings as data | read by code/prod_LEVELS_v8.py | - | - | - |
| LEVELS edges V6 | registers/EDGES_LEVELS_V6.tsv | 822e2d3e6ec9594b | 2026-10-06T10:42:53Z | T2, job 8388 | work_LV11/JOB8388.log af2531e8d5647f7f | the 75 edge cases as data | T2 (card V12) | - | - | - |
| LEVELS edges V5 | registers/EDGES_LEVELS_V5.tsv | 61383d6d42ac1094 | 2026-10-05T21:21:29Z | T1, T2 of edition 9 | card part 5 | the 73 edge cases of edition 9 as data | edition 9's T1 (job 6957); V6 adds N16 and N17 | - | - | - |
| LEVELS oracle_LEVELS_v1.py | code/oracle_LEVELS_v1.py | 759766ac05115c8a | 2026-10-04T20:30:26Z | - | - | oracle_LEVELS_v1.py (the JUDGE, 4 Oct 2026). PAPER F258. STEP 3 (test), T2: THE INDEPENDENT READING OF THE LEVELS CARD | not named by the card in force or V23 | - | - | - |
| LEVELS oracle_LEVELS_v2.py | code/oracle_LEVELS_v2.py | 4358073d06c8a650 | 2026-10-04T23:44:27Z | - | - | oracle_LEVELS_v2.py (the JUDGE lane, 4 Oct 2026). PAPER F258. STEP 3 (test), T2: THE INDEPENDENT READING OF THE LEVELS C | not named by the card in force or V23 | - | - | - |
| LEVELS oracle_LEVELS_v3.py | code/oracle_LEVELS_v3.py | cc31ab73e54ceb06 | 2026-10-05T09:31:02Z | - | - | oracle_LEVELS_v3.py (the JUDGE lane LV4, 5 Oct 2026 09:2xZ). PAPER F258. STEP 3 (test), T2: THE INDEPENDENT READING OF T | not named by the card in force or V23 | - | - | - |
| LEVELS oracle_LEVELS_v4.py | code/oracle_LEVELS_v4.py | 6fd219932c518694 | 2026-10-05T12:19:55Z | named in card part 5 | card part 5, lines 145, 166, 172, 183 | oracle_LEVELS_v4.py (the JUDGE lane LV5, 5 Oct 2026 12:2xZ). PAPER F258. STEP 3 (test), T2: THE INDEPENDENT READING OF T | the tests of card part 5 | - | - | - |
| LEVELS prod_LEVELS_v1.py | code/prod_LEVELS_v1.py | c75831b5989c5694 | 2026-10-04T21:03:07Z | - | - | prod_LEVELS_v1.py (the JUDGE, 4 Oct 2026). PAPER F258. STEP 2 (build): THE LEVELS PRODUCER (SHARED-LEVELS), written from | history; never for a new build | - | - | - |
| LEVELS prod_LEVELS_v2.py | code/prod_LEVELS_v2.py | f881596d6423fce3 | 2026-10-05T00:35:14Z | - | - | prod_LEVELS_v2.py (the JUDGE lane, 4 Oct 2026). PAPER F258. STEP 2 (build): THE LEVELS PRODUCER (SHARED-LEVELS), edition | history; never for a new build | - | - | - |
| LEVELS prod_LEVELS_v3.py | code/prod_LEVELS_v3.py | c7024e0cf9da13c5 | 2026-10-05T05:59:40Z | - | - | prod_LEVELS_v3.py (the JUDGE lane, 5 Oct 2026 05:5xZ). PAPER F258. EDITION 3 of the producer, from registers/CARD_LEVELS | history; never for a new build | - | - | - |
| LEVELS prod_LEVELS_v4.py | code/prod_LEVELS_v4.py | a0ffb5c1a6cfcc45 | 2026-10-05T09:09:45Z | - | - | prod_LEVELS_v4.py (the JUDGE lane LV4, 5 Oct 2026 09:3xZ). PAPER F258. EDITION 4 of the producer = edition 3 (prod_LEVEL | history; never for a new build | - | - | - |
| LEVELS prod_LEVELS_v5.py | code/prod_LEVELS_v5.py | fa7a46ed0299a119 | 2026-10-05T12:19:55Z | - | - | prod_LEVELS_v5.py (the JUDGE lane LV5, 5 Oct 2026 12:0xZ). PAPER F258. EDITION 5 of the producer = edition 4 (prod_LEVEL | history; never for a new build | - | - | - |
| LEVELS prod_LEVELS_v6.py | code/prod_LEVELS_v6.py | 4bd7f003498fa699 | 2026-10-05T12:38:56Z | - | - | prod_LEVELS_v6.py (the JUDGE lane LV5, 5 Oct 2026 12:4xZ). PAPER F258. EDITION 6 of the producer = edition 5 made again  | history; never for a new build | - | - | - |
| LEVELS prod_LEVELS_v7.py | code/prod_LEVELS_v7.py | 7d22b7f57a7f6d89 | 2026-10-05T12:52:21Z | - | - | prod_LEVELS_v7.py (the JUDGE lane LV5, 5 Oct 2026 12:5xZ). PAPER F258. EDITION 7 = edition 6 (prod_LEVELS_v6.py 4bd7f003 | history; never for a new build | - | - | - |
| LEVELS prod_LEVELS_v8.py | code/prod_LEVELS_v8.py | 77af5d261ecd6322 | 2026-10-05T21:11:12Z | T1 to T5 (card part 5) | card part 5, lines 139 to 183 | prod_LEVELS_v8.py (the JUDGE lane LV8, 5 Oct 2026 21:1xZ). PAPER F258. EDITION 8 = edition 7 (prod_LEVELS_v7.py 7d22b7f5 | the edition in force (L0B_EDITIONS_V24, the same row as V23) | - | - | l0b_fire_form_v1, paths_v1, prod_A1_v1, prod_A2_v1, prod_reader_fire_list_v1, prod_stamper_v2 |
| LEVELS prove_LEVELS_t3_v1.py | code/prove_LEVELS_t3_v1.py | 6af8c225594604aa | 2026-10-04T21:29:57Z | - | - | prove_LEVELS_t3_v1.py (the JUDGE, 4 Oct 2026). PAPER F258. STEP 3 (test), T3, T4, T5 and the timing of LEVELS on a real  | not named by the card in force or V23 | - | - | - |
| LEVELS prove_LEVELS_v1.py | code/prove_LEVELS_v1.py | aac77ab7fd7d66f2 | 2026-10-04T21:03:07Z | - | - | prove_LEVELS_v1.py (the JUDGE, 4 Oct 2026). PAPER F258. STEP 3 (test), T1 and the breaks: EVERY EDGE CASE OF LEVELS THRO | not named by the card in force or V23 | - | - | - |
| LEVELS prove_LEVELS_v2.py | code/prove_LEVELS_v2.py | dcfcd40ddc76295c | 2026-10-05T00:35:14Z | - | - | prove_LEVELS_v2.py (the JUDGE lane, 4 Oct 2026). PAPER F258. STEP 3 (test), T1 and the breaks: EVERY EDGE CASE OF LEVELS | not named by the card in force or V23 | - | - | - |
| LEVELS prove_LEVELS_v3.py | code/prove_LEVELS_v3.py | c8a6a17c806d0956 | 2026-10-05T09:31:02Z | - | - | prove_LEVELS_v3.py (the JUDGE lane LV4, 5 Oct 2026 09:4xZ). PAPER F258. STEP 3 (test), T1 and the breaks: EVERY EDGE CAS | not named by the card in force or V23 | - | - | - |
| LEVELS prove_LEVELS_v4.py | code/prove_LEVELS_v4.py | 42ebb7a13274fb7a | 2026-10-05T12:19:55Z | named in card part 5 | card part 5, lines 166 | prove_LEVELS_v4.py (the JUDGE lane LV5, 5 Oct 2026 12:3xZ). PAPER F258. STEP 3 (test), T1 and the breaks: EVERY EDGE CAS | the tests of card part 5 | - | - | - |
| LEVELS prove_LEVELS_v5.py | code/prove_LEVELS_v5.py | 3b8683a57a1f45e4 | 2026-10-05T12:38:56Z | named in card part 5 | card part 5, lines 166 | prove_LEVELS_v5.py (the JUDGE lane LV5, 5 Oct 2026 12:4xZ). PAPER F258. Edition 5 = prove_LEVELS_v4.py (42ebb7a13274fb7a | the tests of card part 5 | - | - | - |
| LEVELS prove_LEVELS_v6.py | code/prove_LEVELS_v6.py | d15709d1bad59fc5 | 2026-10-05T12:47:46Z | named in card part 5 | card part 5, lines 166 | prove_LEVELS_v6.py (the JUDGE lane LV5, 5 Oct 2026 12:5xZ). PAPER F258. Edition 6 = prove_LEVELS_v5.py (3b8683a57a1f45e4 | the tests of card part 5 | - | - | - |
| LEVELS prove_LEVELS_v7.py | code/prove_LEVELS_v7.py | 4eb0518e7536cbc7 | 2026-10-05T12:52:21Z | named in card part 5 | card part 5, lines 146, 147, 166 | prove_LEVELS_v7.py (the JUDGE lane LV5, 5 Oct 2026 12:5xZ). PAPER F258. Edition 7 = prove_LEVELS_v6.py on prod_LEVELS_v7 | the tests of card part 5 | - | - | - |
| LEVELS prove_LEVELS_v8.py | code/prove_LEVELS_v8.py | f886f6c0fe37bb7d | 2026-10-05T21:21:05Z | named in card part 5 | card part 5, lines 173, 174, 183 | prove_LEVELS_v8.py (the JUDGE lane LV8, 5 Oct 2026 21:2xZ). PAPER F258. Edition 8 = prove_LEVELS_v7.py (4eb0518e7536cbc7 | the tests of card part 5 | - | - | - |

Not rows (outside the repo, on the WDBLACK drive; ARCH_A1_V1.md open choice 3 A): the driver work_DB2/drivers_v3/drive_db2_LEVELS_anyday_v2.py 52b0580e36c79a7c; work_LV5/FIRES_LEVELS_20260720.tsv d08f4526c0d93115; work_LV5/drive_l0b_LEVELS_v7.py 409c9b929783b39c; work_LV5/t3_LV5_v3.py 43a7568f40f572c6; work_LV8/EDGES_LEVELS_V5_d1.tsv 61383d6d42ac1094; work_LV8/JOB6970.log 418636a246879146; work_LV8/REPORT_LV8_V1.md ac648b29eb17d524; work_LV8/STEP1_LV8_V2.md 753f5ced326d4cf2; work_LV8/drive_l0b_LEVELS_v8.py c645283891e0f43f; work_LV8/t3_fid_v7.py 9fdd8f83e56d4262.
The shared pieces it runs on get their rows in the unit's SHARED table: code/l0b_fire_form_v1.py, code/paths_v1.py, code/prod_reader_fire_list_v1.py, code/prod_stamper_v2.py; the checker code/edges_check_v14.py and the builder code/day_build_v32.py.

## 11. Every edition of LEVELS (the baseline of 7 Oct 2026)

Generated 2026-10-07T19:17Z by work_JUDGE/docs/arch_baseline_v3.py 28c116384d02e97a from registers/PRODUCER_EDITIONS.tsv b8cfa057f77ef30c (its 179 rows) and code/. The same rows are in REGISTER.tsv (editions.*).

**In force:** row 169 (2026-10-07T18:15:30Z, INSTALL): prod_LEVELS_v15.py 069354b921672422; driver ${DATA_DRIVE}/judge_scratch/work_A1E/speed/lv/drive_db2_LEVELS_anyday_v8.py 7e94a9a6e1cdde7f; card CARD_LEVELS_V17.md 1aeab06c7c153995; status IN.

### 11a. Every installed row of LEVELS, oldest first

| row | installed (UTC) | kind | edition | sha16 | driver | driver sha16 | card | status | the installer's pass record | the newest part of the row's note |
|---|---|---|---|---|---|---|---|---|---|---|
| 80 | 2026-10-07T01:02:23Z | INSTALL | prod_LEVELS_v12.py | 430f21f1d0a3e408 | drive_db2_LEVELS_anyday_v4.py | 05a1cee8c2d10096 | CARD_LEVELS_V14.md | IN | INSTALL PASS LEVELS prod_LEVELS_v12.py 430f21f1d0a3e408 jobs 8658,8659,8660; card CARD_LEVELS_V14.md 9b3413aa6a4a3292 | LEVELS edition 12 (CLK, board p4b; CARD_LEVELS_V14 9b3413aa6a4a3292 = V13 + rules 29 and 30; ARCH_LEVELS_V2): edition 9 + the one 5 s clock (rule 29, step_rows, SETTINGS_LEVELS_V6 step_s), A1, A2 and the fill families through code/edition_loader_v1.py (the import guard), the fire flags rule 30 (same ... |
| 81 | 2026-10-07T05:36:14Z | INSTALL | prod_LEVELS_v12.py | 430f21f1d0a3e408 | drive_db2_LEVELS_anyday_v5.py | 8f43a31240b774a6 | CARD_LEVELS_V14.md | IN | INSTALL PASS LEVELS prod_LEVELS_v12.py 430f21f1d0a3e408 jobs 8658,8659,8660; card CARD_LEVELS_V14.md 9b3413aa6a4a3292 | JUDGE3 7 Oct: the same edition prod_LEVELS_v12.py 430f21f1d0a3e408 with driver v5 (first day 20260706, the owner 07:31 Berlin); LEVELS edition 12 (CLK, board p4b; CARD_LEVELS_V14 9b3413aa6a4a3292 = V13 + rules 29 and 30; ARCH_LEVELS_V2): edition 9 + the one 5 s clock (rule 29, step_rows, SETTINGS_LE ... |
| 84 | 2026-10-07T09:59:08Z | INSTALL | prod_LEVELS_v13.py | fc4bd636bd8301ff | drive_db2_LEVELS_anyday_v6.py | e17d1780018a3a75 | CARD_LEVELS_V15.md | IN | INSTALL PASS LEVELS prod_LEVELS_v13.py fc4bd636bd8301ff jobs 8750; card CARD_LEVELS_V15.md a327f63e624fa97d | LEVELS edition 13 (CLK; CARD_LEVELS_V15; ARCH_LEVELS_V3): edition 12 with only the fifths rule import v1 -> v2 (code/fifths_rule_v2.py 1057542b1307362f, v1 unchanged inside); every row = edition 12 (14 calls of 20 Jul, job 8750); JUDGE3 7 Oct: the same edition prod_LEVELS_v12.py 430f21f1d0a3e408 wit ... |
| 133 | 2026-10-07T13:43:01Z | INSTALL | prod_LEVELS_v13.py | fc4bd636bd8301ff | drive_db2_LEVELS_anyday_v6.py | e17d1780018a3a75 | CARD_LEVELS_V15.md | IN | INSTALL PASS LEVELS prod_LEVELS_v13.py fc4bd636bd8301ff jobs 8750; card CARD_LEVELS_V15.md a327f63e624fa97d | A1E: needs + PREP_SHAPE (A1's day of D from PREP_SHAPE edition 2, job 9092 T5 EQUAL 20 and 21 Jul r7); LEVELS edition 13 (CLK; CARD_LEVELS_V15; ARCH_LEVELS_V3): edition 12 with only the fifths rule import v1 -> v2 (code/fifths_rule_v2.py 1057542b1307362f, v1 unchanged inside); every row = edition 12 ... |
| 163 | 2026-10-07T17:29:11Z | INSTALL | prod_LEVELS_v14.py | fa7aa8b455ebc645 | drive_db2_LEVELS_anyday_v7.py | d707288ea09ed23f | CARD_LEVELS_V16.md | IN | INSTALL PASS LEVELS prod_LEVELS_v14.py fa7aa8b455ebc645 jobs 9302,9306; card CARD_LEVELS_V16.md 3176c974784edabc | A1E LEVELS edition 15 (CARD_LEVELS_V16; ARCH_LEVELS_V4): prod_LEVELS_v14.py = v13 + fill_key(P) = fill_LV5 key_of(P, farm) with the packs: lines (B1 reads B1_689bcd8551b8db6a with packs_l0b_fill) + a missing fill folder STOPS (job 9306); A1E: needs + PREP_SHAPE (A1's day of D from PREP_SHAPE edition ... |
| 169 | 2026-10-07T18:15:30Z | INSTALL | prod_LEVELS_v15.py | 069354b921672422 | drive_db2_LEVELS_anyday_v8.py | 7e94a9a6e1cdde7f | CARD_LEVELS_V17.md | IN | INSTALL PASS LEVELS prod_LEVELS_v15.py 069354b921672422 jobs 9385,9335; card CARD_LEVELS_V17.md 1aeab06c7c153995 | A1E LEVELS edition 17 (CARD_LEVELS_V17; ARCH_LEVELS_V5): prod_LEVELS_v15.py = v14 + A1Source._need(): a miss or a write of an A1 cache entry of a day the store lacks (d-2..d) STOPS (jobs 9385, 9335); A1E LEVELS edition 15 (CARD_LEVELS_V16; ARCH_LEVELS_V4): prod_LEVELS_v14.py = v13 + fill_key(P) = fi ... |

### 11b. Every code file of its edition family in code/ (installed or not)

| file | sha16 | installed in rows | the file's own first line |
|---|---|---|---|
| prod_LEVELS_v1.py | c75831b5989c5694 | never | prod_LEVELS_v1.py (the JUDGE, 4 Oct 2026). PAPER F258. STEP 2 (build): THE LEVELS PRODUCER (SHARED-LEVELS), written from its card |
| prod_LEVELS_v2.py | f881596d6423fce3 | never | prod_LEVELS_v2.py (the JUDGE lane, 4 Oct 2026). PAPER F258. STEP 2 (build): THE LEVELS PRODUCER (SHARED-LEVELS), edition 2, written |
| prod_LEVELS_v3.py | c7024e0cf9da13c5 | never | prod_LEVELS_v3.py (the JUDGE lane, 5 Oct 2026 05:5xZ). PAPER F258. EDITION 3 of the producer, from registers/CARD_LEVELS_V4.md and |
| prod_LEVELS_v4.py | a0ffb5c1a6cfcc45 | never | prod_LEVELS_v4.py (the JUDGE lane LV4, 5 Oct 2026 09:3xZ). PAPER F258. EDITION 4 of the producer = edition 3 (prod_LEVELS_v3.py |
| prod_LEVELS_v5.py | fa7a46ed0299a119 | never | prod_LEVELS_v5.py (the JUDGE lane LV5, 5 Oct 2026 12:0xZ). PAPER F258. EDITION 5 of the producer = edition 4 (prod_LEVELS_v4.py |
| prod_LEVELS_v6.py | 4bd7f003498fa699 | never | prod_LEVELS_v6.py (the JUDGE lane LV5, 5 Oct 2026 12:4xZ). PAPER F258. EDITION 6 of the producer = edition 5 made again on edition 4 |
| prod_LEVELS_v7.py | 7d22b7f57a7f6d89 | never | prod_LEVELS_v7.py (the JUDGE lane LV5, 5 Oct 2026 12:5xZ). PAPER F258. EDITION 7 = edition 6 (prod_LEVELS_v6.py 4bd7f003498fa699) with |
| prod_LEVELS_v8.py | 77af5d261ecd6322 | never | prod_LEVELS_v8.py (the JUDGE lane LV8, 5 Oct 2026 21:1xZ). PAPER F258. EDITION 8 = edition 7 (prod_LEVELS_v7.py 7d22b7f57a7f6d89, every |
| prod_LEVELS_v9.py | 500c61fcdb79aae6 | never | prod_LEVELS_v9.py (the JUDGE lane LV11, 6 Oct 2026 17:1xZ). PAPER F258. EDITION 9 = edition 8 (prod_LEVELS_v8.py 77af5d261ecd6322, every |
| prod_LEVELS_v10.py | 157a9ddffd791869 | never | prod_LEVELS_v10.py (CLK for the JUDGE, 6 Oct 2026 22:0xZ, board p4b). PAPER F258. EDITION 10 = edition 9 (prod_LEVELS_v9.py |
| prod_LEVELS_v11.py | de771fc09ac228da | never | prod_LEVELS_v11.py (CLK for the JUDGE, 6 Oct 2026 22:3xZ, board p4b). PAPER F258. LEVELS EDITION 10 WITH ITS IMPORTS = prod_LEVELS_v10.py |
| prod_LEVELS_v12.py | 430f21f1d0a3e408 | 80, 81 | prod_LEVELS_v12.py (CLK for the JUDGE, 6 Oct 2026 22:3xZ, board p4b). PAPER F258. = prod_LEVELS_v11.py de771fc09ac228da with ONLY RULE 30 |
| prod_LEVELS_v13.py | fc4bd636bd8301ff | 84, 133 | prod_LEVELS_v13.py (CLK for the JUDGE, 7 Oct 2026 07:2xZ, DRAFT; FOR CLK 06:46:57Z (6)). PAPER F258. EDITION 13 = edition 12 |
| prod_LEVELS_v14.py | fa7aa8b455ebc645 | 163 | prod_LEVELS_v14.py (A1E for the JUDGE, 7 Oct 2026 17:2xZ; FOR A1E 17:02:21Z). PAPER F258. EDITION 14 = edition 13 (prod_LEVELS_v13.py fc4bd636bd8301ff) with ONLY two changes, in fill_key() and Source.fill_dir(): (1) THE FILL KEY IS THE ONE THE FILL PREP MAKES IN THE SAME POOL: fill_LV5 key_of(P, far ... |
| prod_LEVELS_v15.py | 069354b921672422 | 169 | prod_LEVELS_v15.py (A1E for the JUDGE, 7 Oct 2026 17:3xZ, DRAFT; FOR ALL 17:06:39Z (d) and 17:07:37Z: THE A1 CACHE MISS GUARD). PAPER F258. EDITION 15 = edition 14 (prod_LEVELS_v14.py fa7aa8b455ebc645) with ONLY A1Source._need(): a miss of an A1 cache entry of day d (A1day, A1sum3 through A1day, A1s ... |

A new edition of LEVELS adds its row to PRODUCER_EDITIONS (the installer) and a new edition of this document whose section 0 names its sha16 (arch_check) and whose section 11 adds the row.
