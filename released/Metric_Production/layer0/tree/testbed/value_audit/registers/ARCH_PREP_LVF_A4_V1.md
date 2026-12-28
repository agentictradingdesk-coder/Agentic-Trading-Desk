# PREP_LVF_A4: the architecture document (edition 1: section 0 and every edition)

Edition 1 (the JUDGE, 7 Oct 2026, PAPER F258; the owner 21:03 and 21:05 Berlin). PREP_LVF_A4 had no architecture document. This one holds its section 0 (the edition in force, as the installer's arch_check reads it) and its section 11 (every edition). Sections 1 to 10 are not written yet: its owner lane writes them in its next edition. Until then its architecture is written in its card (registers/CARD_FILL_LV5_V6.md 6efe49aa82eec250) and in the document of LEVELS, the producer whose window fills it makes (registers/ARCH_LEVELS_V5.md).

## 0. In force (registers/PRODUCER_EDITIONS.tsv b8cfa057f77ef30c, row 134)

- edition: fill_LV5_v13.py 804028019215511f
- driver: ${DATA_DRIVE}/judge_scratch/work_LYD/speed/v13/prep_db2_lvfill_v13.py 3c46b49c9a47169b
- card: CARD_FILL_LV5_V6.md 6efe49aa82eec250
- status: IN; kind: prep; packs style: script
- argv: A4 1 {D} {PKL}/lvfill {W}_flp {PK} 3

## 1 to 10. Not written yet (see section 0 for where the architecture is written today).

## 11. Every edition of PREP_LVF_A4 (the baseline of 7 Oct 2026)

Generated 2026-10-07T19:17Z by work_JUDGE/docs/arch_baseline_v3.py 28c116384d02e97a from registers/PRODUCER_EDITIONS.tsv b8cfa057f77ef30c (its 179 rows) and code/. The same rows are in REGISTER.tsv (editions.*).

**In force:** row 134 (2026-10-07T13:43:52Z, INSTALL): fill_LV5_v13.py 804028019215511f; driver ${DATA_DRIVE}/judge_scratch/work_LYD/speed/v13/prep_db2_lvfill_v13.py 3c46b49c9a47169b; card CARD_FILL_LV5_V6.md 6efe49aa82eec250; status IN.

### 11a. Every installed row of PREP_LVF_A4, oldest first

| row | installed (UTC) | kind | edition | sha16 | driver | driver sha16 | card | status | the installer's pass record | the newest part of the row's note |
|---|---|---|---|---|---|---|---|---|---|---|
| 65 | 2026-10-07T00:39:53Z | SEED | fill_LV5_v3.py | eafc582b4eef93a4 | prep_db2_lvfill_v4.py | f75512f0dd7ae0d1 | - | IN | SEED L0B_EDITIONS_E1_DRAFT_V8.tsv 176debbdb7a95b5a READY (E1R: Wed Oct 7 00:31:39 UTC 2026 E) | E1R V12: fill_LV5_v2 through the loader (its producers = the newest rows of PRODUCER_EDITIONS); the window 6 to 19 Jul must hold the new keys (wq refill: LYD, FOR ALL 22:22:56Z) or the prep stops (driver: a family key folder not in work_LV5/fill). V18: the fill of A4 alone (from PREP_LVF_LIGHT); V15 ... |
| 122 | 2026-10-07T13:25:04Z | INSTALL | fill_LV5_v10.py | 6e55a7d0d75b9ea3 | prep_db2_lvfill_v10.py | 020b30fe4fc92a7e | CARD_FILL_LV5_V5.md | IN | INSTALL PASS PREP_LVF_A4 fill_LV5_v10.py 6e55a7d0d75b9ea3 jobs 8936,9027; card CARD_FILL_LV5_V5.md f2920d9f13b2aaca | LYD SPEED (spL): fill_LV5_v10, 20 Jul 102.9 s. E1R V12: fill_LV5_v2 through the loader (its producers = the newest rows of PRODUCER_EDITIONS); the window 6 to 19 Jul must hold the new keys (wq refill: LYD, FOR ALL 22:22:56Z) or the prep stops (driver: a family key folder not in work_LV5/fill). V18:  ... |
| 134 | 2026-10-07T13:43:52Z | INSTALL | fill_LV5_v13.py | 804028019215511f | prep_db2_lvfill_v13.py | 3c46b49c9a47169b | CARD_FILL_LV5_V6.md | IN | INSTALL PASS PREP_LVF_A4 fill_LV5_v13.py 804028019215511f jobs 8936,9087; card CARD_FILL_LV5_V6.md 6efe49aa82eec250 | LYD SPEED (spL): fill_LV5_v13, A1 days cached in work_LV5/a1day; 20 Jul 53.9 s with D-1 cached. LYD SPEED (spL): fill_LV5_v10, 20 Jul 102.9 s. E1R V12: fill_LV5_v2 through the loader (its producers = the newest rows of PRODUCER_EDITIONS); the window 6 to 19 Jul must hold the new keys (wq refill: LYD ... |

### 11b. Every code file of its edition family in code/ (installed or not)

| file | sha16 | installed in rows | the file's own first line |
|---|---|---|---|
| fill_LV5_v1.py | a05ce4b1e6c3fd00 | never | fill_LV5_v1.py (the JUDGE lane LV5, LEVELS edition 5, 5 Oct 2026 11:5xZ). PAPER F258. THE FILL BY at_many FOR EVERY FIRES-BASE FAMILY |
| fill_LV5_v2.py | 871c200513f536f0 | never | fill_LV5_v2.py (INV2, board wq, 6 Oct 2026; the JUDGE 21:01:05Z (1) YES). PAPER F258. EDITION 2 = edition 1 (fill_LV5_v1.py |
| fill_LV5_v3.py | eafc582b4eef93a4 | 65 | fill_LV5_v3.py (LYD for the JUDGE, 6 Oct 2026, board wq): EDITION 3 = fill_LV5_v2.py 871c200513f536f0 with ONE change: at_many_D4 passes mode='at' to D4's _run when its _run takes it (prod_D4_v2, the clock edition: its default mode 'day' keeps only the clock steps and dropped the fire seconds, job 8 ... |
| fill_LV5_v7.py | 6790b8252bc7fe8b | never | fill_LV5_v7.py (LYD, 7 Oct 2026, PAPER F258; FOR LYD 12:09:17Z (2)): EDITION 7 = fill_LV5_v6.py 6e48e89cd71ef90d with ONLY: the packs root of the KEY line is the folder the farm's link points to (one link followed, not the last real file): packs_l0b_fill/trades_v1 holds links to packs_l0b for the da ... |
| fill_LV5_v10.py | 6e55a7d0d75b9ea3 | 122 | fill_LV5_v10.py (LYD, 7 Oct 2026, board spL, PAPER F258; FOR LYD 12:32:37Z (2)): EDITION 10 = fill_LV5_v9.py 959f6ac1a8db7aa4 with ONLY: (a) C5's check gives at(e) the fill's own C1 rows through C5.at()'s own c1 argument (as A4's a1); (b) D4's check reads the fill's own _run states (as D2 and D3 in  ... |
| fill_LV5_v13.py | 804028019215511f | 134 | fill_LV5_v13.py (LYD, 7 Oct 2026, board spL, PAPER F258): EDITION 13 = fill_LV5_v12.py 3fffc7ed593962fb with ONLY: the kept _run takes the producer's further positional arguments (A1.day calls A1._run with d0 as an 8th positional: edition 11 and 12 raised TypeError there when A1's day was not in the ... |
| fill_LV5_v15.py | 6614f8a6198e5f0d | never | fill_LV5_v15.py (LYD, 7 Oct 2026, board spL, PAPER F258): EDITION 15 = fill_LV5_v14.py 525bfe76d8a3d852 with ONLY: plain_at restores every |

A new edition of PREP_LVF_A4 adds its row to PRODUCER_EDITIONS (the installer) and a new edition of this document whose section 0 names its sha16 (arch_check) and whose section 11 adds the row.
