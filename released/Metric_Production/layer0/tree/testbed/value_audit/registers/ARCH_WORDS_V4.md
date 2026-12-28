# WORDS: the architecture document (edition 4)

Edition 4 of this document (BED for the JUDGE, 8 Oct 2026, PAPER F258; the JUDGE 20:53:14Z (1): the N10 row's card CARD_WORDS_V12 and this edition are BED's to write) = ARCH_WORDS_V3.md 318b4c8e532c975e with ONLY section 0 for edition 12 of the card (rule 62, N10: the market words of L05's module at every minute end of D; producer edition 18, driver edition 24): its pieces, the member's row, its resources and its pass; edition 3's section 0 is kept unchanged below it as 0b, under a heading of its own. Sections 1 to 11 are edition 3's text unchanged; their card line numbers point to CARD_WORDS_V8 and V10 as before (a gap, written). CARD_WORDS_V12.md holds CARD_WORDS_V11's text unchanged from its line 25: CARD_WORDS_V11's line L is CARD_WORDS_V12's line L + 22. Edition 3's words follow.

Edition 3 of this document (the JUDGE, 7 Oct 2026, PAPER F258) = ARCH_WORDS_V2.md 400b916dcf4df9ef with ONLY section 11 added (every edition of WORDS, the owner 21:05 Berlin). Sections 0 to 10 are unchanged.

ARC for the JUDGE, 6 Oct 2026, PAPER F258. Board PLAN_v58 item 4b. The form: registers/ARCH_A1_V1.md 9539daf3e0259a9b (the template; its section 13 ruled 6 Oct 10:1xZ, choices 1 to 5 A; choice 4 A as corrected 08:20:13Z: one row per setting or name pattern for FIFTHS, HEALTH, LEVELS and WORDS).

**As implemented on 6 Oct 2026.** This file documents WORDS as it is implemented and built on 6 Oct 2026: the editions and sha16 in force are in section 0 (registers/L0B_EDITIONS_V24.tsv c197804d5f8537d0, row WORDS, the same row as in V23 1ebab7f340067d30: V24 adds only NAUTILUS); the built days are in section 9 (the finals 20260720_r4 and 20260721_r6). The changes coming are not in it: the metric registry (lane MRG); it lands later as a new edition of this file (ARCH_WORDS_V2.md).

How to read this file: it points, it never defines; every definition is a line of a card, given by its line number; every fact names its source (a file with its sha16, a line, a job, a folder). A gap is written as a gap. Paths as in ARCH_A1_V1.md: code/ and registers/ of testbed/value_audit; work_<lane>/ is ${DATA_DRIVE}/judge_scratch/work_<lane>/; volat_l0b/<D> is the day's final folder. Written by one-off shell commands from the files named; no generator file is saved.


**Edition 2 of this document (ARC, 6 Oct 2026, board im and ad).** It names the import-only edition code/prod_WORDS_v13.py e02da6fd9de8fdad in section 0 (edition 1 of this document, registers/ARCH_WORDS_V1.md 425ad33f1971a566, named code/prod_WORDS_v7.py 93ed817a926c1e12; the rebuild's register then named prod_WORDS_v9, CLK's 5 s grid on edition 7). That edition changes only how WORDS loads other producers: A1, A4, C1, C4, C7 through the loader, LEVELS pinned to edition 2 as ruled; every rule, value and name is edition 9's, proven byte-equal (job 8688). Sections 1 to 10 below are edition 1's text unchanged; their card line numbers point to CARD_WORDS_V8 (a gap, written). As implemented on 6 Oct 2026.

## 0. In force once installed: edition 12 of the card, THE MARKET WORDS OF L05's MODULE (rule 62, N10; producer edition 18, driver edition 24; the wave of E1 edition 3, one version a day, installed in the same install job after layer 0's last SEAL)

| piece | file | sha16 |
|---|---|---|
| card (edition 12, 1247 lines) | registers/CARD_WORDS_V12.md | 6091c3292f3f8965 |
| settings (unchanged) | registers/SETTINGS_WORDS_V6.tsv | f11d9c6b6adc4fa8 |
| edge cases (unchanged) | registers/EDGES_WORDS_V9.tsv | 7eea197a45025282 |
| producer (edition 18: edition 17 with L05's module pinned in its code) | code/prod_WORDS_v18.py | c8a8d0851f748bb3 |
| its lower editions: 17 and 16 (text whole), 13 (imported whole by its sha16), 12 (13's core) | work_BED/n10v6/prod_WORDS_v17.py; code/prod_WORDS_v16.py; code/prod_WORDS_v13.py; code/prod_WORDS_v12.py | 4f308081e5545895; 14c08fe69340c0ed; e02da6fd9de8fdad; bded1eb02fa432ee |
| inputs of rule 62, edition 6 (D through the version's links root, each part by its own manifest) | code/inputs_n10_v6.py | 785a753aaf1377e0 |
| its lower editions (5 imported whole by its sha16; 2; 1) | code/inputs_n10_v5.py; code/inputs_n10_v2.py; code/inputs_n10_v1.py | bcd2244acd0859a8; c89d6ecf7b46c84a; ed2ba3d3f75a67ca |
| L05's module (pinned in the producer's code by its constant path and sha16; the import guard names it and scans it) | work_L05/code/words_rules_l05_v3.py | d84b37e5ae81e800 |
| the ruled pin and the one loader (unchanged) | code/prod_LEVELS_v2.py; code/edition_loader_v1.py | f881596d6423fce3; 175ef84d1e97c41a |
| day driver, edition 24 (four processes: edition 13's three and n10_day; = edition 23 f84478e7294aafdf naming edition 18) | work_BED/n10v7/drive_l0b_WORDS_v24.py (where the JUDGE places it) | 6c39c229541441e5 |
| inputs of edition 13's families (unchanged) | work_LAYERS/words_pop/inputs_WORDS_v12.py; work_WRD7/guard/inputs_WORDS_v10.py; work_ARC/im_ed/drivers/inputs_WORDS_v8.py | 71575c05ab0b4627; a69719ed28249898; 3ebca2116fb819ae |
| the makers and the diffs of editions 17 and 23 (work_BED/n10v6), 18 and 24 (work_BED/n10v7) | mk_n10v6_v2.py; DIFF_prod_WORDS_v16_v17.txt; DIFF_drive_l0b_WORDS_v22_v23.txt; mk_n10v7_v1.py; DIFF_prod_WORDS_v17_v18.txt; DIFF_drive_l0b_WORDS_v23_v24.txt | af57f2110d90b6b6; b72ef1a249ae81f6; b1268c5dc25baf29; 25067248c192c5bb; 584341a663d40279; faa4fcf287820c7c |
| the units and tests | work_BED/n10v6/bed_n10_v6_unit_v1.py (job 10206); work_BED/bed_n10_t245_v2.py (jobs 10207 and 10220); the whole driver's test (job 10263), each driver run under the wall guard work_BED/bed_wall_guard_v1.py, 13 Sep compared by work_BED/bed_words_part_cmp_v1.py | 1cf96d6339e8576c; 6429a2a4049726ad; bfb5a0ab9eb2fa02; 190c58e1b7a6b0ec; 3fd0023db3715dea |
| day driver, edition 17 of WRD7 (the row in force before, row 322; kept) | work_WRD7/guard/drive_l0b_WORDS_v17.py | 136b68fb3ed05ea4 |

The member's row (work_BED/INSTALL_ROWS_E1V3_PASS_DRAFT5.tsv, WORDS's line): = row 322 with only the cells edition, edition_sha16, driver, driver_sha16, driver_change, mem_mb, mem_source, sha16_checks_20jul, note, needs, cores_source, card and card_sha16 changed: kind above; packs_style script; argv '{D} build'; no packs (job_links -); env WRD_L0B (work_E1R/wrd_l0b_{D}), WRD_SD (work_E1R/wrd_sd_{D}) and VOLAT_FOR (the switch's root) as row 322; needs edition 13's (LEVELS, TRUTH_NET, Y2, Z1, C13, C2, C5, D5, Z2, C7, PREP_WORDS_KEEPS) plus FIFTHS, C6, D3, B1, E1 and C1, the parts of D rule 62 reads, so the pool starts WORDS after them and inputs edition 6 reads them in the version being built.

Resources (DAY_BUILD_PROCESS_V17 1.9; measured): edition 13's three processes 1,948 MB together and 46 s on 20 Jul, CPU over wall 2.29 (job 9063, the row in force); n10_day one process, 8 to 11 s and 174 to 189 MB a day, CPU over wall 0.96 (job 10207, 21 Jul, 4 Aug, 13 Sep), running beside the three; the whole driver edition 21 on 13 Sep (a large day: 298,868 rows): 95.6 s wall, 158.0 s CPU, its largest process 677 MB (job 10125). The row: mem_mb 2,400 (1,948 + 189, plus 10 percent), cores 3.0 (the fourth process is short and light), seconds 46; the wave's first day measures WORDS in the pool (job 10209, its pool log's END line) and the row follows that measure at the next edition of the row. On the longest chain WORDS now starts after FIFTHS (E1, then FIFTHS, then WORDS), no longer beside them.

Its pass: CARD_WORDS_V12's last line 'INSTALL PASS WORDS prod_WORDS_v18.py c8a8d0851f748bb3 T1 PASS T2 PASS T3 PASS T4 PASS T5 PASS jobs 9953,10120,10125,10128,10206,10207,10220,10263' (each job's status exit=0). The import guard on a copy of the list with this row: 0 stops (BED's dry run; edition 17 stopped at its line 65, 'a dynamic load it cannot name').

### 0b. Edition 3's section 0, kept unchanged: in force once installed: the import-only edition with the ruled LEVELS pin (board im, THE FAST PATH; job 8688 PASS)

| piece | file | sha16 |
|---|---|---|
| card (edition 10, 1211 lines) | registers/CARD_WORDS_V10.md | 446eee8ee250e75c |
| settings | registers/SETTINGS_WORDS_V6.tsv | f11d9c6b6adc4fa8 |
| edge cases | registers/EDGES_WORDS_V9.tsv | 7eea197a45025282 |
| producer | code/prod_WORDS_v13.py | e02da6fd9de8fdad |
| its core (own lower edition, imported whole) | code/prod_WORDS_v12.py | bded1eb02fa432ee |
| the ruled pin | code/prod_LEVELS_v2.py (registers/GUARD_PINS_RULED_V1.tsv da19d97825450f33) | f881596d6423fce3 |
| the one loader | code/edition_loader_v1.py | 175ef84d1e97c41a |
| the list of its names (47) | registers/METRIC_CLOCK_FIFTHS_V2.tsv, lines 10249 to 10295 | f0d591017d6df718 |
| day driver | work_ARC/im_ed/drivers/drive_l0b_WORDS_v13.py | 83829f18a902f1a6 |
| inputs builder | work_ARC/im_ed/drivers/inputs_WORDS_v8.py | 3ebca2116fb819ae |

Its pass: the card's line 'INSTALL PASS WORDS prod_WORDS_v13.py e02da6fd9de8fdad IMPORT FAST PATH PASS jobs 8688'.

## 1. What it is (card part 1, lines 9 to 30, 125 to 129, 203 to 378, 642 to 727)

| question | card lines |
|---|---|
| What BOOK is | 13 to 14 |
| What edition 8 changes | 15 to 16 |
| Why each BOOK word must use only what is known at the fire | 17 to 28 |
| The populations | 29 to 30 |
| (part 1 of lines 125 to 129: no bold heading) | 125 to 129 |
| What it is | 205 to 206 |
| What it is used for | 207 to 208 |
| How to read it | 209 to 210 |
| Who reads it today, and by what rule | 211 to 221 |
| The five decisions | 222 to 231 |
| The settings | 232 to 286 |
| The floors | 287 to 378 |
| What it is | 644 to 645 |
| What it is used for | 646 to 647 |
| How to read it | 648 to 657 |
| Who reads it today, and by what rule | 658 to 666 |
| The five decisions | 667 to 676 |
| The settings | 677 to 710 |
| The families not added, and what each waits for | 711 to 725 |
| The scale and the limits | 726 to 727 |

## 2. The metrics: 350 names built on 21 Jul, in 49 families (47 names in the register)

A WORDS name is a family (the word: the label of the first rule of its table that holds), a rule of it ('<FAMILY>/<WORD>'), its numbers ('<FAMILY>.nums') or a variant beside, switched off ('<FAMILY>.<word>_off'). The families of the edition in force: edition 6's 48 (card lines 203 to 286, its settings table at line 234; registers/SETTINGS_WORDS_V6.tsv) and the codes (CODES); edition 8 changes BOOK only (lines 1 to 30). Name list: volat_l0b/20260721 (20260721_r6), parts/WORDS.manifest.tsv. One row per family (ruling 4 A):

| family | names built 21 Jul | register lines | defined at: card table rows | named in parts 2 and 3: card lines | edge cases (count) |
|---|---|---|---|---|---|
| ALARM-KIND | 7 | none | 255, 720 | 431, 432 | E187 E188 E189 E190 E191 (5) |
| BESTPLAN | 5 | none | 282 | - | E303 E304 E305 E320 (4) |
| BTC | 8 | 10249, 10250, 10251, 10252, 10253, 10254, 10255, 10256 | 238, 683, 684, 685, 686, 687, 688 | 398, 423, 736, 737, 739, 744, 752, 770, 782, 806, 809, 824, 829, 843, 844 and 1 more | N1h E76 E77 E78 E79 E80 E81 E82 E83 E84 E85 E86 ... (19) |
| CODES | 1 | 10257 | 706 | 750, 831, 834, 835, 855, 857 | E154 E161 (2) |
| CONTEXT-DAYS | 6 | none | 216, 248 | 424 | E252 E253 E254 (3) |
| CONTEXT-HOURS | 6 | 10258, 10259, 10260, 10261, 10262, 10263 | 242, 702, 703, 704, 705 | 851, 852 | E124 E125 E126 E127 E128 E129 E130 E131 (8) |
| CROWD | 7 | none | 258 | 388, 427 | E197 E198 E199 E200 E201 E202 (6) |
| DAY | 8 | none | 260 | 150, 389, 453 | E206 E207 E208 E209 E326 (5) |
| EXIT | 8 | none | 279, 723 | - | E291 E292 E293 E294 E295 E296 E322 (7) |
| EXTREME | 6 | 10264, 10265, 10266, 10267, 10268, 10269 | 239, 689, 690, 691, 692 | 736, 806, 843, 844 | E92 E93 E94 E95 E96 E97 E109 (7) |
| FUEL | 7 | 10270, 10271, 10272, 10273, 10274, 10275, 10276 | 236, 681 | 806, 809, 824, 840, 843, 844 | N1a N1b N1c N1d N1e N1f N1g N2 N3a N3b N3c N3d ... (40) |
| HOW-BIG | 7 | 10277, 10278, 10279, 10280, 10281, 10282, 10283 | 241, 697, 698, 699, 700, 701 | 835, 851, 852 | E114 E115 E116 E117 E118 E119 E120 E121 E122 E123 (10) |
| HOW-FRESH | 8 | none | 218, 277, 719 | 151 | E282 E283 E284 E285 E286 E327 (6) |
| HOW-FRESH-W | 8 | none | 278 | 151 | E287 E288 E289 E290 E318 (5) |
| HYGIENE | 6 | none | 219, 254 | 430, 855 | E185 E186 E311 E312 (4) |
| LONGBOOK | 7 | none | 27, 272 | 417 | E242 E243 E244 E317 E319 E328 E329 E330 E331 E332 E335 E336 ... (17) |
| LONGRESULT-1D | 8 | none | 264 | - | E230 E231 E315 E333 E334 (5) |
| LONGRESULT-4H | 8 | none | 23, 263 | - | E226 E227 E228 E229 (4) |
| LONGRESULT-7D | 8 | none | 265 | - | E232 E233 (2) |
| MKT-14D | 7 | none | 246 | 424 | E255 (1) |
| MKT-1D | 7 | none | 244 | 424 | E246 E247 E248 E249 E250 E251 (6) |
| MKT-7D | 7 | none | 245 | 424 | E252 E254 (2) |
| MKTTURN | 8 | none | 247 | 424 | E252 E253 E256 (3) |
| MOVING | 8 | none | 249 | 425, 457 | E257 E258 E259 E260 E261 E262 E263 E314 (8) |
| NEWS | 7 | none | 243 | 411, 412 | E264 E265 E266 E267 E268 E269 (6) |
| OURBOOK | 8 | none | 21, 261, 721 | 416 | E210 E211 E212 E213 E214 E215 E216 E217 E218 E316 E321 E329 ... (13) |
| PACE | 8 | none | 259 | 388, 427 | E203 E204 E205 (3) |
| PATH-BTC | 7 | none | 283 | 423 | E306 E307 E308 E309 E310 (5) |
| PATH-BTCTURN | 6 | 10284, 10285, 10286, 10287, 10288, 10289 | 240, 664, 693, 694, 695, 696 | 736, 806, 824, 843, 844 | E98 E99 E100 E101 E102 E103 E104 E105 E106 E107 E108 E109 (12) |
| PATH-FUEL | 6 | 10290, 10291, 10292, 10293, 10294, 10295 | 237, 663, 682 | 806, 807, 824, 840, 841, 843, 844 | N1f N4 N5 E34 E35 E36 E37 E38 E39 E40 E41 E42 ... (26) |
| PERIOD | 5 | none | 251 | 422, 430 | E177 E178 E179 E180 (4) |
| REFIRE | 6 | none | 256 | 388, 427 | E192 E193 E196 (3) |
| REFIRE-W | 6 | none | 257 | 388, 427 | E194 E195 (2) |
| SEQUENCE | 8 | none | 281 | - | E299 E300 E301 E302 (4) |
| SESSION | 6 | none | 250 | 429 | E170 E171 E172 E173 E174 E175 E176 (7) |
| SHAPE | 8 | none | 280 | - | E297 E298 E313 (3) |
| SHORTBOOK | 7 | none | 273 | 417 | E245 E341 (2) |
| SHORTRESULT-1D | 8 | none | 267 | - | E235 (1) |
| SHORTRESULT-4H | 8 | none | 24, 266 | - | E234 (1) |
| SHORTRESULT-7D | 8 | none | 268 | - | E236 (1) |
| SIDEPAY-1D | 8 | none | 25, 269 | - | E237 E238 E239 (3) |
| SIDEPAY-7D | 8 | none | 270 | - | E240 (1) |
| SIDETURN | 7 | none | 26, 271 | 157, 418 | E241 (1) |
| STREAK | 6 | none | 22, 262, 722 | 64, 426, 457 | E219 E220 E221 E222 E223 E224 E225 E340 (8) |
| TREND | 7 | none | 253 | 431, 457 | E183 E184 (2) |
| TRIGGER | 5 | none | 252 | 431, 457 | E181 E182 (2) |
| WHY-DRIVER-W | 16 | none | 217, 274 | - | E270 E271 E272 E273 E274 E323 E324 E325 (8) |
| WHY-SCOPE | 8 | none | 275 | - | E275 E276 E277 E278 (4) |
| WHY-SCOPE-W | 7 | none | 276 | - | E279 E280 E281 (3) |

The kinds of names, counted on 21 Jul: '.nostate_off' 48; '.nums' 48; '.closed_off' 9; '.learn_off' 7; '.pct_off' 6; '.present_off' 4; '.engine_off' 1; '.firenorm_off' 1; '.fifth_off' 1; '.sum_off' 1; '.utc_off' 1; '.touch_off' 1; '.flow_off' 1; '.l15_off' 1; rules ('/') 171; families 49.

Notes, each with its source:
- Every name follows the card's processing rules: part 3 of edition 6 (lines 407 to 458) and of the base edition (lines 772 to 859), with edition 8's BOOK lines (part 3, lines 49 to 73).
- Gap: 303 of the 350 names have no row in registers/METRIC_CLOCK_FIFTHS_V2.tsv (it holds 8 families, 47 names); they go into its next edition, written by ARC after WORDS edition 7 lands (the JUDGE, FOR ARC 08:31:16Z).
- A family with "none" edge cases has no case of EDGES_WORDS_V8.tsv whose targets column names it; the 56 PLANTED cases target the machine itself.
- Ruling 5 (DEFINITIONS_OWED_20261005.md bf5c67a0c8af4b52), section 1: #2 "WORDS best_plan()" kept and #3 "WORDS codes()" kept (the BESTPLAN and CODES families).

## 3. Inputs (card part 2, lines 31 to 48, 130 to 159, 379 to 406, 728 to 771)

- Part 2's headings: **Inputs** line 33; **Outputs** line 42; **Inputs** line 132; **Outputs** line 134; **Inputs** line 381; **Outputs.** line 400; **Inputs** line 730; **Outputs** line 746.
- Producers it needs in a day build (V23 column needs, read from their built parts): LEVELS,TRUTH_NET,Y2,Z1,C13,C2,C5,D5,Z2,C7.
- Producer code its edition names (grep of code/prod_WORDS_v7.py): prod_A1_v1 (NOT the edition in force: prod_A1_v2.py); prod_A4_v1 (the edition in force); prod_C1_v1 (NOT the edition in force: prod_C1_v3.py); prod_C4_v1 (the edition in force); prod_C7_v1 (the edition in force); prod_LEVELS_v2 (NOT the edition in force: prod_LEVELS_v8.py); prod_SIDE_v1; prod_TRUTH_PATH_v1 (NOT the edition in force: prod_TRUTH_PATH_v2.py); prod_WORDS_v4 (NOT the edition in force: prod_WORDS_v7.py); prod_WORDS_v5 (NOT the edition in force: prod_WORDS_v7.py); prod_WORDS_v6 (NOT the edition in force: prod_WORDS_v7.py).
- Its driver work_WRD7/drive_l0b_WORDS_v7.py (sha16 on disk 345e0d3bb485a53b) names: prod_WORDS_v6 (NOT the edition in force: prod_WORDS_v7.py); prod_WORDS_v7 (the edition in force).
- Code of code/ it imports: paths_v1.py e76599a8904cc60c, prod_A1_v1.py a3a48073381fae4a, prod_A4_v1.py b48b0173966666a4, prod_LEVELS_v2.py f881596d6423fce3.
- Settings files its code names: SETTINGS_TRUTH_NET_V1.tsv, SETTINGS_WORDS_V6.tsv.
- The inputs of the 21 Jul final (volat_l0b/20260721 = 20260721_r6, parts/WORDS.inputs.tsv), 6 rows; by kind: driver 2, edition 1, job 1, settings 1, writer 1. The first 40:

| kind | name | sha16 |
|---|---|---|
| job | 8293 | - |
| driver | drive_l0b_WORDS_v7.py | 345e0d3bb485a53b |
| driver | day_build_v32.py | f531637918e240c6 |
| edition | prod_WORDS_v7.py | 93ed817a926c1e12 |
| settings | SETTINGS_WORDS_V6.tsv | f11d9c6b6adc4fa8 |
| writer | l0b_write_v2.py | 42623d6e674bd988 |

## 4. Outputs (card part 2, lines 31 to 48, 130 to 159, 379 to 406, 728 to 771)

- Part 2's output lines: **Outputs** line 42; **Outputs** line 134; **Outputs.** line 400; **Outputs** line 746.
- Files of a built day, in volat_l0b/<D> (the form: registers/UI_DATA_INTERFACE_V2.md d11555ed2dc665d1, section 2): WORDS.tsv.gz; parts/WORDS.manifest.tsv (the name list); parts/WORDS.inputs.tsv; by_coin/<COIN>.tsv.gz; MANIFEST_<D>.tsv and SEAL_<D>.tsv.
- Size, from parts/WORDS.manifest.tsv of each day folder: 168,775 rows, 350 names, 22 coins on 20260720; 164,980 rows, 350 names, 24 coins on 20260721; 193,569 rows, 350 names, 32 coins on 20260917.
- registers/UI_DATA_INTERFACE_V2.md lines naming WORDS: 103, 107, 194, 204, 281, 304, 310, 315, 322, 405, 408, 409, 413, 437, 461, 476, 480, 490, 647, 648, 649, 650, 651, 652, 653, 654, 655, 712.

## 5. How it is computed (card part 3, lines 49 to 73, 160 to 174, 407 to 458, 772 to 859)

- Part 3's headings: **Open choices of edition 8** line 68; **Rules added after T3** line 444; **Open choices of edition 6** line 451; **Source.** line 774; **Processing.** line 776; **Open choices** line 838.
- In the code: 314 lines marked '# M:' (313 different names) in code/prod_WORDS_v7.py (grep).
- Lines of the card holding the word OPEN: 3, 13, 27, 53, 69, 70, 71, 72, 82, 86, 87, 88, 89, 95, 96, 98, 99, 100, 186, 272, 273, 419, 420, 452, 453, 454, 455, 457, 537, 538, 539, 540, 612, 614, 628, 638, 651, 719, 782, 786, 787, 793, 795, 796, 800, 807, 813, 823, 829, 831, 839, 840, 841, 842, 843, 844, 847, 848, 849, 850, 851, 852, 855, 856, 857, 858, 884, 924, 1086, 1091.

## 6. Edge cases (card part 4, lines 74 to 102, 175 to 187, 459 to 618, 860 to 1098; registers/EDGES_WORDS_V8.tsv 52cfd62cda36fa51)

- 344 rows in EDGES_WORDS_V8.tsv: 22 shared input cases (N ids), 322 own cases (E ids).
- Part 4's headings: **The machine's own cases (rows):** line 894; **PATH-FUEL's own cases (rows):** line 932; **Through the files (A1, A4 and LEVELS underneath):** line 954; **Edition 2's rows plant** line 967; **BTC's own cases (rows):** line 992; **EXTREME's own cases (rows):** line 1013; **PATH-BTCTURN's own cases (rows):** line 1024; **HOW-BIG's own cases (rows):** line 1050; **CONTEXT-HOURS's own cases (rows):** line 1065; **Edition 5: codes() and best_plan()'s own cases (rows):** line 1078.
- Per name pattern or family: section 2.
- The check: code/edges_check_v14.py e19171305bb52189 with --card (case ids E<n> or N<n>).

## 7. Tests (card part 5, lines 103 to 115, 188 to 196, 619 to 630, 1099 to 1139)

The tests of part 5, edition by edition, the edition in force (card edition 8 = code edition 7) first: each result line (the label, its line, and the card's words, quoted, cut at 200 characters):

| test | card line | the card says |
|---|---|---|
| edition 8: the producer tested | 105 | "The producer tested is prod_WORDS_v7.py 93ed817a926c1e12 (installed in code/ byte for byte), in the test tree work_WRD7/jt (links to the repo code, the drafts linked under their names)." |
| edition 8: T2, the hand answers against the reading (job 7289) | 106 | "edges_check_v14 --selftest on this card (draft1 4663058b12acb87a: the same case rows and code lines) and EDGES_WORDS_V8.tsv (52cfd62cda36fa51, 344 cases) with oracle_WORDS_v7.py (d507628073814c2f): SE" |
| edition 8: T1, every case through the producer (job 7290) | 107 | "prove_WORDS_v9.py (645ac2a2dd0b6280), 8 workers: T1 WORDS: 344 cases: PASS (286.6 s); every fire row holds one fid=, its own." |
| edition 8: The breaks (jobs 7291 to 7297, the cases of the new families, 6 workers, each patched in every worker by load()) | 108 | "28 of 28 CAUGHT. Edition 7's 20 still in the code (failures: own_book 5, before_le 1, left_out_stops 2, streak_order 5, swings_neither_splits 2, qc_anyside 5, pct_top_bottom 2, mkt_95 4, news_status 1" |
| edition 8: T3, the real days | 109 | "T3, the real days (jobs 7306 to 7313: work_WRD7/t3_WORDS_v7.py 1a92507b7946a9f8, the reading oracle_WORDS_v7 run on the real rows, part A: all 34 fire families at every fire): 20 Jul 29,095 values (13" |
| edition 8: T4, the stamps (jobs 7275 and 7276) | 110 | "every row through stamp_rows: 20 Jul 168,775, 21 Jul 164,980, 0 refused; the fire id form 0 rows wrong." |
| edition 8: T5, the same bytes (jobs 7275 and 7276) | 111 | "day() twice: 20 Jul 8d890b23e1218b17, 21 Jul c98ed948a9f12838 (prove_WORDS_v2.digest), each twice the same, manifests equal." |
| edition 8: T6, the scale (edition 6's sealed rows against edition 7's, every row; registers/LOOKAHEAD_WORDS_V7_PROOF_V1.md part 3) | 112 | "BOOK rows that differ 2,679 of 11,385 (20 Jul) and 2,102 of 9,900 (21 Jul); family words changed 32 and 29 (OURBOOK 9 and 6, LONGRESULT-4H 4 and 5, SHORTRESULT-4H 8 and 4, SIDEPAY-1D 0 and 2, LONGBOOK" |
| edition 8: THE LOOK-AHEAD PROOF (registers/LOOKAHEAD_WORDS_V7_PROOF_V1.md) | 113 | "code/lah_lookahead_v2.py (4e9db102c2a5130c) on edition 7's parts of 20 and 21 Jul in work_WRD7/troot (job 7300): 0 LOOK-AHEAD rows on both days; on the sealed finals (edition 6, job 7299) it finds LAH" |
| edition 7: T4, the stamps | 190 | "T4, the stamps, and the fire id form (jobs 7046 and 7047, prod_WORDS_v6 as its draft 8f13667fee772831, installed byte for byte, by drive_l0b_WORDS_v6.py t45, LEVELS edition 8 in place: 17 Sep LEVELS.t" |
| edition 7: T5, the same bytes (jobs 7046 and 7047) | 191 | "day() twice: 17 Sep 5ce8db8d6b4ce840, 20 Jul 90412d48ec6fb0fd: the same digests prod_WORDS_v5 (card edition 6) recorded on LEVELS edition 7 (prove_WORDS_v2.digest: every row's 7 fields of every name)." |
| edition 7: prod_WORDS_v6 against prod_WORDS_v5, every row (read only, 6 Oct 01:36Z) | 192 | "17 Sep, the rows of job 7046 (runs/WORDS5_20260917_8f13667fee772831_t45.pkl.gz 4f667e152ea3b00e) written as l0b_write_v1 writes them, against the built part ${DATA_DRIVE}/volat_l0b/20260917/WORDS.t" |
| edition 7: The reading on the new cases (6 Oct 01:3xZ and 01:4xZ, in the shell) | 193 | "oracle_WORDS_v6.py gives the hand answers of E323 to E328 (6 of 6)." |
| edition 7: T2, T1 and the breaks | 194 | "jobs 7056 (T2: edges_check_v14 --selftest on this card's part 4 and lines, EDGES_WORDS_V7 328 cases, oracle_WORDS_v6), 7057 (T1: the 328 cases through prod_WORDS_v6 by prove_WORDS_v8), 7058 to 7064 (t" |
| edition 6: T2, the hand answers against the reading (job 6877, 20:58Z) | 621 | "edges_check_v14.py (e19171305bb52189) --producer WORDS --tag WORDS --card (this card's part 4) --edges EDGES_WORDS_V6.tsv (e0788bc788c128be) --selftest: SELFTEST: ALL EXPECTATIONS HOLD; EDGES WORDS: 3" |
| edition 6: T1, every case through the producer (job 6878) | 622 | "prove_WORDS_v7.py (febc617bc73b2c59): 322 of 322 cases through prod_WORDS_v5.py (477bee53293feee9): PASS (165.1 s). Job 6845: 321 of 321 PASS; the draft d4 (f9c55c67fa505a62) on E316 to E321: E321 fai" |
| edition 6: Breaks (jobs 6846 to 6848; each patched into the producer in every worker; run on the 152 cases of the new families) | 623 | "19 of 19 caught: own_book (rule 36) 24 failures, before_le (34) 1, left_out_stops (33b) 2, streak_order (44) 3, swings_neither_splits (37) 2, qc_anyside (39) 5, pct_top_bottom (57) 2, mkt_95 (42) 4, n" |
| edition 6: T3, the first run (jobs 6832 and 6833: draft d4, oracle draft d9, t3_WORDS_v5d 986a5c50cab0743f) | 624 | "20 Jul 4,145 of 29,095 fire values differed, 17 Sep 8,657 of 53,889; the market families 0 of 23,040 on each day; part C crashed (the T3 script's fault: a level handed as a fraction to edition 4's han" |
| edition 6: T3 | 625 | "T3 (the producer d5; the reading d11, and d10 for the families that do not read SWINGS, where d10 and d11 are the same; t3_WORDS_v5e 0547210001b8b898; the rows of jobs 6849 and 6850): 20 Jul PASS (job" |
| edition 6: T4, the stamps (jobs 6849 and 6850) | 626 | "every row through stamp_rows: 20 Jul 168,775, 17 Sep 193,569; 0 refused; the fire id form 0 wrong." |
| edition 6: T5, the same bytes | 627 | "day() twice: 20 Jul 90412d48ec6fb0fd (equal to d4's: no value of 20 Jul sits at a cut that is no finite decimal), 17 Sep 5ce8db8d6b4ce840." |
| edition 6: 1p (board 1p) | 628 | "the population columns of 6 to 19 Jul (rule 60), counted in work_WRD/1p/WORDS_POP_20260706_20260719_V1.tsv (ebb47f99ddc95872); Y2 S10 and C1 S25 hold no value on those days (OPEN Q)." |
| the plan (base edition): T1 Edge cases | 1103 | "each case through the producer (prove_WORDS_v3.py): a rows case with its rows as the inputs' arguments (every mapped name in its producer's rows), a files case planted as real files and read through A" |
| the plan (base edition): T2 Two readings | 1104 | "each case through the independent reading code/oracle_WORDS_v2.py (written from this card; Python's own evaluator in a closed namespace), checked by edges_check_v14.py --card / it equals the hand answ" |
| the plan (base edition): Breaks | 1105 | "one rule changed in memory (prove_WORDS_v3.py --break) on the 123 rows cases: floor_gt, last_true, empty_missing, clock_early (edition 1's); clock_only (the clock check alone: edition 1's gap, now sep" |
| the plan (base edition): T3 The real day | 1106 | "20260917: every family at the 1,440 minute ends, the truth labels at the 109 fires through truth(), BTC and EXTREME and their fire second at 12 sample fires through at(); FUEL and PATH-FUEL against ed" |
| the plan (base edition): T4 Stamps and empties | 1107 | "every row of T3 through stamp_rows / the 8 stamps filled; empty never a word; known_at never after as_of; the stamper refuses a value beside a reason and a known_at after as_of" |
| the plan (base edition): T5 Same bytes | 1108 | "day() run twice / identical hash" |
| the plan (base edition): T6 The scale | 1109 | "from T3 / the cuts and the counts of each word on 20260917, written into part 1" |
| edition 2's results, lines 1111 to 1120 | 1111 | "Results (5 Oct 2026, the JUDGE lane W2; the inputs by job 5040, the tests by job 5053 on the runner, 77 s):" |
| edition 3's results, lines 1122 to 1128 | 1122 | "Results of edition 3 (5 Oct 2026, the JUDGE lane W2; the inputs by job 5064, the tests by jobs 5066, 5069 and 5070 on the runner; the files under ${DATA_DRIVE}/judge_scratch/words2_e3/va/):" |
| edition 5's results, lines 1130 to 1139 | 1130 | "Results of edition 5 (5 Oct 2026, WD1 for the JUDGE lane; jobs 6038, 6039, 6040, 6075, 6079 and 6080 on the runner; code/prod_WORDS_v4.py ad759d8b1df353ec, oracle_WORDS_v4.py fd092cf7c7269694, prove_W" |

Files part 5 names, with their sha16 on disk today:

| file | sha16 | card lines |
|---|---|---|
| code/c1btc_days_v1.py | NOT IN code/ | 1115 |
| code/drive_l0b_WORDS_v5.py | NOT IN code/ | 120, 199 |
| code/drive_l0b_WORDS_v6.py | NOT IN code/ | 120, 190 |
| code/edges_check_v14.py | e19171305bb52189 | 621, 1104, 1112, 1123, 1131 |
| code/inputs_WORDS_v5.py | NOT IN code/ | 118, 120, 199 |
| code/labels_v4.py | NOT IN code/ | 640 |
| code/lah_lookahead_v2.py | 4e9db102c2a5130c | 113 |
| code/oracle_WORDS_v2.py | a75d566e1c9b9719 | 1104, 1112 |
| code/oracle_WORDS_v3.py | 7fbe62052575c728 | 638, 1123 |
| code/oracle_WORDS_v4.py | fd092cf7c7269694 | 634, 1130 |
| code/oracle_WORDS_v5.py | 8795a9ec04a48c02 | 120, 199, 621 |
| code/oracle_WORDS_v6.py | 496da4d4828de326 | 120, 193 |
| code/oracle_WORDS_v7.py | d507628073814c2f | 106 |
| code/prod_LEVELS_v8.py | 77af5d261ecd6322 | 118 |
| code/prod_WORDS_v3.py | 5209c0d2689ed17a | 638 |
| code/prod_WORDS_v4.py | ad759d8b1df353ec | 634, 1130 |
| code/prod_WORDS_v5.py | 477bee53293feee9 | 120, 199, 622 |
| code/prod_WORDS_v6.py | 8f13667fee772831 | 120 |
| code/prod_WORDS_v7.py | 93ed817a926c1e12 | 105 |
| code/prove_WORDS_v2.py | 07809af1f35f1ccd | 1106 |
| code/prove_WORDS_v3.py | 672def110dc38536 | 1103, 1105, 1106, 1115 |
| code/prove_WORDS_v4.py | NOT IN code/ | 638, 1125 |
| code/prove_WORDS_v5.py | 0d0ab31b5ed61b33 | 1124, 1125 |
| code/prove_WORDS_v6.py | a33f3c5ef9e51af8 | 634, 1130, 1134 |
| code/prove_WORDS_v7.py | febc617bc73b2c59 | 120, 199, 622 |
| code/prove_WORDS_v8.py | 280ae94d75470e53 | 120 |
| code/prove_WORDS_v9.py | 645ac2a2dd0b6280 | 107 |
| code/t3_WORDS_v7.py | NOT IN code/ | 109 |
| work_WRD/1p/WORDS_POP_20260706_20260719_V1.tsv | ebb47f99ddc95872 | 628 |
| work_WRD/JOB | a name pattern in the card, not one file | 188, 619 |
| work_WRD/h5 | a folder | 199 |
| work_WRD/h6/drive_l0b_WORDS_v6.py | 2f76828311ae0968 | 120 |
| work_WRD7/JOB | a name pattern in the card, not one file | 103 |
| work_WRD7/jt | a folder | 105 |
| work_WRD7/notes/FEEDHOLE_FADES_20260714.tsv | 3a56bcb155f72213 | 113 |
| work_WRD7/t3_WORDS_v7.py | 1a92507b7946a9f8 | 109 |
| work_WRD7/troot | a folder | 113 |

Runner jobs part 5 names, and their logs:

| job | log | card lines |
|---|---|---|
| 5016 | orch1_20260817/runner/Q_JUDGE/logs/5016_judge_WORDS_tests.log; orch1_20260817/runner/Q_JUDGE/logs/5016_judge_WORDS_tests.status | 1115 |
| 5040 | orch1_20260817/runner/Q_JUDGE/logs/5040_judge_W2_c1btc.log; orch1_20260817/runner/Q_JUDGE/logs/5040_judge_W2_c1btc.status | 1111, 1115 |
| 5053 | orch1_20260817/runner/Q_JUDGE/logs/5053_judge_W2_tests.log; orch1_20260817/runner/Q_JUDGE/logs/5053_judge_W2_tests.status | 1111 |
| 5061 | orch1_20260817/runner/Q_JUDGE/logs/5061_judge_W2_t3_two_days.log; orch1_20260817/runner/Q_JUDGE/logs/5061_judge_W2_t3_two_days.status | 1128 |
| 5064 | orch1_20260817/runner/Q_JUDGE/logs/5064_judge_W2_c4c7.log; orch1_20260817/runner/Q_JUDGE/logs/5064_judge_W2_c4c7.status | 1122 |
| 5066 | orch1_20260817/runner/Q_JUDGE/logs/5066_judge_W2_e3_tests.log; orch1_20260817/runner/Q_JUDGE/logs/5066_judge_W2_e3_tests.status | 1122, 1125 |
| 5069 | orch1_20260817/runner/Q_JUDGE/logs/5069_judge_W2_e3_tests2.log; orch1_20260817/runner/Q_JUDGE/logs/5069_judge_W2_e3_tests2.status | 1122, 1124 |
| 5070 | orch1_20260817/runner/Q_JUDGE/logs/5070_judge_W2_e3_reg_gate.log; orch1_20260817/runner/Q_JUDGE/logs/5070_judge_W2_e3_reg_gate.status | 1122, 1125 |
| 6038 | orch1_20260817/runner/Q_HEAVY/logs/6038_judge_WD1_words_T2.log; orch1_20260817/runner/Q_HEAVY/logs/6038_judge_WD1_words_T2.status | 634, 1130, 1131 |
| 6039 | orch1_20260817/runner/Q_HEAVY/logs/6039_judge_WD1_words_T1_breaks.log; orch1_20260817/runner/Q_HEAVY/logs/6039_judge_WD1_words_T1_breaks.status | 1130, 1132, 1133 |
| 6040 | orch1_20260817/runner/Q_BUILD/logs/6040_judge_WD1_words_T3.log; orch1_20260817/runner/Q_BUILD/logs/6040_judge_WD1_words_T3.status | 1130, 1134 |
| 6075 | orch1_20260817/runner/Q_JUDGE/logs/6075_judge_WD1_words_T2_T1_v5.log; orch1_20260817/runner/Q_JUDGE/logs/6075_judge_WD1_words_T2_T1_v5.status | 1130, 1131, 1132 |
| 6076 | orch1_20260817/runner/Q_JUDGE/logs/6076_judge_WD1_words_a1mkt_0705_0711.log; orch1_20260817/runner/Q_JUDGE/logs/6076_judge_WD1_words_a1mkt_0705_0711.status | 1138 |
| 6077 | orch1_20260817/runner/Q_HEAVY/logs/6077_judge_WD1_words_c1btc_0706_0713.log; orch1_20260817/runner/Q_HEAVY/logs/6077_judge_WD1_words_c1btc_0706_0713.status | 1138 |
| 6078 | orch1_20260817/runner/Q_V1/logs/6078_judge_WD1_words_c4btc_0706_0720.log; orch1_20260817/runner/Q_V1/logs/6078_judge_WD1_words_c4btc_0706_0720.status | 1138 |
| 6079 | orch1_20260817/runner/Q_JUDGE/logs/6079_judge_l0b_WORDS.log; orch1_20260817/runner/Q_JUDGE/logs/6079_judge_l0b_WORDS.status | 1130, 1138 |
| 6080 | orch1_20260817/runner/Q_JUDGE/logs/6080_judge_l0b_WORDS_20260720.log; orch1_20260817/runner/Q_JUDGE/logs/6080_judge_l0b_WORDS_20260720.status | 1130, 1138 |
| 6832 | orch1_20260817/runner/Q_BUILD/logs/6832_judge_WRD_t3d_words5_20260720.log; orch1_20260817/runner/Q_BUILD/logs/6832_judge_WRD_t3d_words5_20260720.status | 624 |
| 6833 | orch1_20260817/runner/Q_FAST/logs/6833_judge_WRD_t3d_words5_20260917.log; orch1_20260817/runner/Q_FAST/logs/6833_judge_WRD_t3d_words5_20260917.status | 624 |
| 6844 | orch1_20260817/runner/Q_FAST/logs/6844_judge_WRD_T2_words5.log; orch1_20260817/runner/Q_FAST/logs/6844_judge_WRD_T2_words5.status | 621 |
| 6846 | orch1_20260817/runner/Q_V1/logs/6846_judge_WRD_breaks_words5_d5.log; orch1_20260817/runner/Q_V1/logs/6846_judge_WRD_breaks_words5_d5.status | 623 |
| 6847 | orch1_20260817/runner/Q_V2/logs/6847_judge_WRD_breaks_words5_d5.log; orch1_20260817/runner/Q_V2/logs/6847_judge_WRD_breaks_words5_d5.status | 623 |
| 6848 | orch1_20260817/runner/Q_V3/logs/6848_judge_WRD_breaks_words5_d5.log; orch1_20260817/runner/Q_V3/logs/6848_judge_WRD_breaks_words5_d5.status | 623 |
| 6849 | orch1_20260817/runner/Q_JUDGE/logs/6849_judge_WRD_t45_words5_d5_20260720.log; orch1_20260817/runner/Q_JUDGE/logs/6849_judge_WRD_t45_words5_d5_20260720.status | 625, 626 |
| 6850 | orch1_20260817/runner/Q_FAST/logs/6850_judge_WRD_t45_words5_d5_20260917.log; orch1_20260817/runner/Q_FAST/logs/6850_judge_WRD_t45_words5_d5_20260917.status | 625, 626 |
| 6851 | orch1_20260817/runner/Q_JUDGE/logs/6851_judge_WRD_t3e_words5_20260720.log; orch1_20260817/runner/Q_JUDGE/logs/6851_judge_WRD_t3e_words5_20260720.status | 625 |
| 6852 | orch1_20260817/runner/Q_FAST/logs/6852_judge_WRD_t3e_words5_20260720.log; orch1_20260817/runner/Q_FAST/logs/6852_judge_WRD_t3e_words5_20260720.status | 625 |
| 6853 | orch1_20260817/runner/Q_JUDGE/logs/6853_judge_WRD_t3e_words5_20260917.log; orch1_20260817/runner/Q_JUDGE/logs/6853_judge_WRD_t3e_words5_20260917.status | 625 |
| 6854 | orch1_20260817/runner/Q_BUILD/logs/6854_judge_WRD_t3e_words5_20260917.log; orch1_20260817/runner/Q_BUILD/logs/6854_judge_WRD_t3e_words5_20260917.status | 625 |
| 6855 | orch1_20260817/runner/Q_JUDGE/logs/6855_judge_WRD_t3e_words5_20260917.log; orch1_20260817/runner/Q_JUDGE/logs/6855_judge_WRD_t3e_words5_20260917.status | 625 |
| 6856 | orch1_20260817/runner/Q_BUILD/logs/6856_judge_WRD_t3e_words5_20260917.log; orch1_20260817/runner/Q_BUILD/logs/6856_judge_WRD_t3e_words5_20260917.status | 624, 625 |
| 6877 | orch1_20260817/runner/Q_V1/logs/6877_judge_WRD_T2_words5_d11.log; orch1_20260817/runner/Q_V1/logs/6877_judge_WRD_T2_words5_d11.status | 621 |
| 6878 | orch1_20260817/runner/Q_V2/logs/6878_judge_WRD_T1_words5_d7.log; orch1_20260817/runner/Q_V2/logs/6878_judge_WRD_T1_words5_d7.status | 622 |
| 6879 | orch1_20260817/runner/Q_V3/logs/6879_judge_WRD_t3e_swings_20260720.log; orch1_20260817/runner/Q_V3/logs/6879_judge_WRD_t3e_swings_20260720.status | 625 |
| 7046 | orch1_20260817/runner/Q_JUDGE/logs/7046_judge_WRD_t45_words6_20260917.log; orch1_20260817/runner/Q_JUDGE/logs/7046_judge_WRD_t45_words6_20260917.status | 190, 191, 192 |
| 7047 | orch1_20260817/runner/Q_FAST/logs/7047_judge_WRD_t45_words6_20260720.log; orch1_20260817/runner/Q_FAST/logs/7047_judge_WRD_t45_words6_20260720.status | 190, 191, 192 |
| 7056 | orch1_20260817/runner/Q_JUDGE/logs/7056_judge_WRD_T2_words6.log; orch1_20260817/runner/Q_JUDGE/logs/7056_judge_WRD_T2_words6.status | 194 |
| 7275 | orch1_20260817/runner/Q_HEAVY/logs/7275_judge_WRD7_test_20260720.log; orch1_20260817/runner/Q_HEAVY/logs/7275_judge_WRD7_test_20260720.status | 110, 111 |
| 7276 | orch1_20260817/runner/Q_V1/logs/7276_judge_WRD7_test_20260721.log; orch1_20260817/runner/Q_V1/logs/7276_judge_WRD7_test_20260721.status | 110, 111 |
| 7289 | orch1_20260817/runner/Q_JUDGE/logs/7289_judge_WRD7_T2_words7.log; orch1_20260817/runner/Q_JUDGE/logs/7289_judge_WRD7_T2_words7.status | 106 |
| 7290 | orch1_20260817/runner/Q_BUILD/logs/7290_judge_WRD7_T1_words7.log; orch1_20260817/runner/Q_BUILD/logs/7290_judge_WRD7_T1_words7.status | 107 |
| 7291 | orch1_20260817/runner/Q_FAST/logs/7291_judge_WRD7_breaks_words7_1.log; orch1_20260817/runner/Q_FAST/logs/7291_judge_WRD7_breaks_words7_1.status | 108 |
| 7292 | orch1_20260817/runner/Q_V1/logs/7292_judge_WRD7_breaks_words7_2.log; orch1_20260817/runner/Q_V1/logs/7292_judge_WRD7_breaks_words7_2.status | 108 |
| 7293 | orch1_20260817/runner/Q_V3/logs/7293_judge_WRD7_breaks_words7_3.log; orch1_20260817/runner/Q_V3/logs/7293_judge_WRD7_breaks_words7_3.status | 108 |
| 7294 | orch1_20260817/runner/Q_JUDGE/logs/7294_judge_WRD7_breaks_words7_4.log; orch1_20260817/runner/Q_JUDGE/logs/7294_judge_WRD7_breaks_words7_4.status | 108 |
| 7295 | orch1_20260817/runner/Q_BUILD/logs/7295_judge_WRD7_breaks_words7_5.log; orch1_20260817/runner/Q_BUILD/logs/7295_judge_WRD7_breaks_words7_5.status | 108 |
| 7296 | orch1_20260817/runner/Q_HEAVY/logs/7296_judge_WRD7_breaks_words7_6.log; orch1_20260817/runner/Q_HEAVY/logs/7296_judge_WRD7_breaks_words7_6.status | 108 |
| 7297 | orch1_20260817/runner/Q_V3/logs/7297_judge_WRD7_breaks_words7_7.log; orch1_20260817/runner/Q_V3/logs/7297_judge_WRD7_breaks_words7_7.status | 108 |
| 7299 | orch1_20260817/runner/Q_FAST/logs/7299_judge_WRD7_lah2_finals.log; orch1_20260817/runner/Q_FAST/logs/7299_judge_WRD7_lah2_finals.status | 113 |
| 7300 | orch1_20260817/runner/Q_V1/logs/7300_judge_WRD7_lah2_v7test.log; orch1_20260817/runner/Q_V1/logs/7300_judge_WRD7_lah2_v7test.status | 113 |
| 7306 | orch1_20260817/runner/Q_HEAVY/logs/7306_judge_WRD7_t3_20260720_g1.log; orch1_20260817/runner/Q_HEAVY/logs/7306_judge_WRD7_t3_20260720_g1.status | 109 |
| 7307 | orch1_20260817/runner/Q_JUDGE/logs/7307_judge_WRD7_t3_20260720_g2.log; orch1_20260817/runner/Q_JUDGE/logs/7307_judge_WRD7_t3_20260720_g2.status | 109 |
| 7308 | orch1_20260817/runner/Q_HEAVY/logs/7308_judge_WRD7_t3_20260720_g3.log; orch1_20260817/runner/Q_HEAVY/logs/7308_judge_WRD7_t3_20260720_g3.status | 109 |
| 7309 | orch1_20260817/runner/Q_FAST/logs/7309_judge_WRD7_t3_20260720_g4.log; orch1_20260817/runner/Q_FAST/logs/7309_judge_WRD7_t3_20260720_g4.status | 109 |
| 7310 | orch1_20260817/runner/Q_V1/logs/7310_judge_WRD7_t3_20260721_g1.log; orch1_20260817/runner/Q_V1/logs/7310_judge_WRD7_t3_20260721_g1.status | 109 |
| 7311 | orch1_20260817/runner/Q_BUILD/logs/7311_judge_WRD7_t3_20260721_g2.log; orch1_20260817/runner/Q_BUILD/logs/7311_judge_WRD7_t3_20260721_g2.status | 109 |
| 7312 | orch1_20260817/runner/Q_FAST/logs/7312_judge_WRD7_t3_20260721_g3.log; orch1_20260817/runner/Q_FAST/logs/7312_judge_WRD7_t3_20260721_g3.status | 109 |
| 7313 | orch1_20260817/runner/Q_V1/logs/7313_judge_WRD7_t3_20260721_g4.log; orch1_20260817/runner/Q_V1/logs/7313_judge_WRD7_t3_20260721_g4.status | 109 |
| 7791 | orch1_20260817/runner/Q_V1/logs/7791_judge_WRD7_t45_20260917.log; orch1_20260817/runner/Q_V1/logs/7791_judge_WRD7_t45_20260917.status | 109 |


## 8. Interfaces: who reads WORDS, and how

| reader | what it reads | how | source |
|---|---|---|---|
| the UI | every name, per coin | u2_read.py 9e36daa49433e596 reads volat_l0b/<D> (by_coin/) | L0B_READERS_AUDIT_V1.md a2c7aea1c2de2448 line 32; UI_EVERY_METRIC_V1.md 10d26a8e60f7f1b8 (20 and 21 Jul: 44,245 of 44,245 producer and name pairs found) |

- registers/L0B_READERS_AUDIT_V1.md a2c7aea1c2de2448 lines naming WORDS: 63, 64, 74, 83, 98.
- An import row says which edition's code the reader loads; ARCH_A1_V1.md and registers/A1_EDITION_USE_V1.md 8cb0638a01931ed5 show what such a row can mean for the values (A1).
- The card's own readers: part 1, "Who reads it today" (section 1).
- No producer edition in force, driver or needs column reads WORDS (grep of the 59 rows of L0B_EDITIONS_V24, NAUTILUS included, 13:3xZ): no producer reads it today.
- The engine: no file ARC read records the engine reading WORDS's built files (as ARCH_A1_V1.md section 8).

## 9. Build and days

- Every build and rebuild goes through code/day_build_v32.py f531637918e240c6 on the editions register (registers/DAY_BUILD_HOWTO_V4.md 7548cdd613ea1a71). WORDS's driver: work_WRD7/drive_l0b_WORDS_v7.py 345e0d3bb485a53b, arguments '{D} build', packs style script, MEM 922 MB (V23 row WORDS).
- The editions of WORDS in code/:

| file | sha16 | written UTC | status |
|---|---|---|---|
| code/prod_WORDS_v1.py | 50a7d147b5affa77 | 2026-10-05T00:23:13Z | older |
| code/prod_WORDS_v2.py | 66e9236bb6f3df3b | 2026-10-05T03:09:06Z | older |
| code/prod_WORDS_v3.py | 5209c0d2689ed17a | 2026-10-05T04:24:40Z | older |
| code/prod_WORDS_v4.py | ad759d8b1df353ec | 2026-10-05T09:52:25Z | older |
| code/prod_WORDS_v5.py | 477bee53293feee9 | 2026-10-05T21:07:43Z | older |
| code/prod_WORDS_v6.py | 8f13667fee772831 | 2026-10-06T02:34:30Z | older |
| code/prod_WORDS_v7.py | 93ed817a926c1e12 | 2026-10-06T09:26:37Z | in force (V23) |

- The days, from each day folder's parts/WORDS.manifest.tsv (read 2026-10-06T10:35:55Z on the finals of then, 20260720_r3 and 20260721_r5; read again 13:32Z on the finals of now, 20260720_r4 and 20260721_r6: the same; the finals of 12 to 19 Jul moved to <D>_r4 at 14:36 to 14:52Z, registers/FINAL_DAYS_LOG.tsv, jobs 8371 and 8378: no WORDS row in their MANIFEST nor in r3's, checked 15:4xZ; a final is the folder volat_l0b/<D> points to):

| day | folder | edition | rows | coins | WORDS.tsv.gz sha16 | t5_hash | verdict | written UTC | sealed |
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
| 20260720 | 20260720_r4 | prod_WORDS_v7.py | 168,775 | 22 | cdb79197a8d26008 | 8d890b23e1218b17 | EQUAL | 2026-10-06T10:23:30Z | yes |
| 20260721 | 20260721_r6 | prod_WORDS_v7.py | 164,980 | 24 | 9fdb4730e6a3a70e | c98ed948a9f12838 | EQUAL | 2026-10-06T10:23:30Z | yes |
| 20260722 | 20260722 | not built | - | - | - | - | - | - | no |
| 20260917 | 20260917 | prod_WORDS_v5.py | 193,569 | 32 | 4f809e1b078d8aca | 5ce8db8d6b4ce840 | EQUAL | 2026-10-05T21:11:13Z | no (no SEAL file) |

- NO_T5: no test hash is recorded for that day; EQUAL: the day's hash equals the recorded T5 (UI_DATA_INTERFACE_V2 line 106).
- The finals now (registers/FINAL_DAYS_LOG.tsv 12:02:02Z and 12:04:22Z, jobs 8340 and 8343, code/day_build_v32.py f531637918e240c6): 20260720 -> 20260720_r4 and 20260721 -> 20260721_r6, each the final of 10:25Z (20260720_r3, 20260721_r5) with NAUTILUS added; r3 and r5 moved, sealed, to ${DATA_DRIVE}/volat_l0b_old/. Checked 13:32Z: the MANIFEST files differ only in the NAUTILUS row and the producer count; parts/WORDS.manifest.tsv and parts/WORDS.inputs.tsv are byte-equal to r3's and r5's; WORDS.tsv.gz re-hashed: cdb79197a8d26008 (20 Jul), 9fdb4730e6a3a70e (21 Jul). Both finals are sealed on L0B_EDITIONS_V24 c197804d5f8537d0 (SEAL_<D>.tsv).

## 10. WORDS's baseline rows (what the push check will read)

The rows WORDS gets in the s2 table of the unit testbed/value_audit/ARCHITECTURE.md (ARCH_A1_V1.md section 12, form A, ruled). Sealed UTC = the file's modification time (stat, UTC). The first row is this file; its sha16 is written in the unit table, as a file cannot hold its own hash.

| piece | path (from this folder) | sha16 | sealed UTC | test that proves it | receipt | does | use when | reads | writes | calls |
|---|---|---|---|---|---|---|---|---|---|---|
| WORDS architecture V1 | registers/ARCH_WORDS_V1.md | (in the unit table) | (when written) | the owner's ruling of the form (ARCH_A1_V1.md section 13, ruled 6 Oct 10:1xZ) | hb/ARC.txt, ARC PACKAGE DONE | WORDS's architecture: every name pattern to its card lines; inputs, outputs, edge cases, tests, readers, days | before reading or changing WORDS | the registers it names | - | - |
| WORDS card V8 | registers/CARD_WORDS_V8.md | b6de4d16376ca5eb | 2026-10-06T09:26:37Z | T2 (edges_check_v14 --card) | card part 5 | WORDS's definition | before reading or changing WORDS | - | - | - |
| WORDS settings V6 | registers/SETTINGS_WORDS_V6.tsv | f11d9c6b6adc4fa8 | 2026-10-05T14:12:51Z | T1, T2 | card part 5 | the settings as data | read by code/prod_WORDS_v7.py | - | - | - |
| WORDS edges V8 | registers/EDGES_WORDS_V8.tsv | 52cfd62cda36fa51 | 2026-10-06T09:26:37Z | T2 | card part 5 | the 344 edge cases as data | T1 and T2 | - | - | - |
| WORDS oracle_WORDS_v1.py | code/oracle_WORDS_v1.py | 1a3946332000feef | 2026-10-04T23:37:25Z | - | - | oracle_WORDS_v1.py (the JUDGE lane, 4 Oct 2026). PAPER F258. STEP 3 (test), T2: THE INDEPENDENT READING OF THE WORD MACH | not named by the card in force or V23 | - | - | - |
| WORDS oracle_WORDS_v2.py | code/oracle_WORDS_v2.py | a75d566e1c9b9719 | 2026-10-05T03:09:06Z | named in card part 5 | card part 5, lines 1104, 1112 | oracle_WORDS_v2.py (the JUDGE lane W2, 5 Oct 2026). PAPER F258. STEP 3 (test), T2: THE INDEPENDENT READING OF THE WORD M | the tests of card part 5 | - | - | - |
| WORDS oracle_WORDS_v3.py | code/oracle_WORDS_v3.py | 7fbe62052575c728 | 2026-10-05T04:24:40Z | named in card part 5 | card part 5, lines 638, 1123 | oracle_WORDS_v3.py (the JUDGE lane W2, 5 Oct 2026). PAPER F258. Edition 3 = oracle_WORDS_v2.py (a75d566e1c9b9719) with t | the tests of card part 5 | - | - | - |
| WORDS oracle_WORDS_v4.py | code/oracle_WORDS_v4.py | fd092cf7c7269694 | 2026-10-05T09:52:25Z | named in card part 5 | card part 5, lines 634, 1130 | oracle_WORDS_v4.py (WD1 for the JUDGE lane, 5 Oct 2026). PAPER F258. Edition 4 = oracle_WORDS_v3.py (7fbe62052575c728) w | the tests of card part 5 | - | - | - |
| WORDS oracle_WORDS_v5.py | code/oracle_WORDS_v5.py | 8795a9ec04a48c02 | 2026-10-05T21:07:43Z | named in card part 5 | card part 5, lines 120, 199, 621 | oracle_WORDS_v5.py (WRD for the JUDGE lane, 5 Oct 2026). PAPER F258. STEP 3 (test), T2: THE INDEPENDENT READING OF THE W | the tests of card part 5 | - | - | - |
| WORDS oracle_WORDS_v6.py | code/oracle_WORDS_v6.py | 496da4d4828de326 | 2026-10-06T02:34:30Z | named in card part 5 | card part 5, lines 120, 193 | oracle_WORDS_v6.py (WRD for the JUDGE lane, 6 Oct 2026). PAPER F258. STEP 3 (test), T2: THE INDEPENDENT READING OF THE W | the tests of card part 5 | - | - | - |
| WORDS oracle_WORDS_v7.py | code/oracle_WORDS_v7.py | d507628073814c2f | 2026-10-06T09:26:37Z | named in card part 5 | card part 5, lines 106 | oracle_WORDS_v7.py (WRD7 for the JUDGE lane, 6 Oct 2026, board 15r). PAPER F258. STEP 3 (test), T2: THE INDEPENDENT READ | the tests of card part 5 | - | - | - |
| WORDS prod_WORDS_v1.py | code/prod_WORDS_v1.py | 50a7d147b5affa77 | 2026-10-05T00:23:13Z | - | - | prod_WORDS_v1.py (the JUDGE lane, 4 Oct 2026). PAPER F258. STEP 2 (build): THE WORD MACHINE, written from its card | history; never for a new build | - | - | - |
| WORDS prod_WORDS_v2.py | code/prod_WORDS_v2.py | 66e9236bb6f3df3b | 2026-10-05T03:09:06Z | - | - | prod_WORDS_v2.py (the JUDGE lane W2, 5 Oct 2026). PAPER F258. STEP 2 (build): THE WORD MACHINE, EDITION 2, written from  | history; never for a new build | - | - | - |
| WORDS prod_WORDS_v3.py | code/prod_WORDS_v3.py | 5209c0d2689ed17a | 2026-10-05T04:24:40Z | - | - | prod_WORDS_v3.py (the JUDGE lane W2, 5 Oct 2026). PAPER F258. STEP 2 (build): THE WORD MACHINE, EDITION 3, written from  | history; never for a new build | - | - | - |
| WORDS prod_WORDS_v4.py | code/prod_WORDS_v4.py | ad759d8b1df353ec | 2026-10-05T09:52:25Z | - | - | prod_WORDS_v4.py (WD1 for the JUDGE lane, 5 Oct 2026). PAPER F258. STEP 2 (build): THE WORD MACHINE, EDITION 4, written  | history; never for a new build | - | - | - |
| WORDS prod_WORDS_v5.py | code/prod_WORDS_v5.py | 477bee53293feee9 | 2026-10-05T21:07:43Z | - | - | prod_WORDS_v5.py (WRD for the JUDGE lane, 5 Oct 2026). PAPER F258. STEP 2 (build): THE WORD MACHINE, EDITION 5, written  | history; never for a new build | - | - | - |
| WORDS prod_WORDS_v6.py | code/prod_WORDS_v6.py | 8f13667fee772831 | 2026-10-06T02:34:30Z | - | - | prod_WORDS_v6.py (WRD for the JUDGE lane, 6 Oct 2026). PAPER F258. STEP 2 (build): THE WORD MACHINE, EDITION 6, written  | history; never for a new build | - | - | - |
| WORDS prod_WORDS_v7.py | code/prod_WORDS_v7.py | 93ed817a926c1e12 | 2026-10-06T09:26:37Z | T1 to T5 (card part 5) | card part 5, lines 103 to 115, 188 to 196, 619 to 630, 1099 to 1139 | prod_WORDS_v7.py (WRD7 for the JUDGE lane, 6 Oct 2026, board 15r). PAPER F258. STEP 2 (build): THE WORD MACHINE, EDITION | the edition in force (L0B_EDITIONS_V23) | - | - | paths_v1, prod_A1_v1, prod_A4_v1, prod_LEVELS_v2 |
| WORDS prove_WORDS_v1.py | code/prove_WORDS_v1.py | bd008a740be4506c | 2026-10-05T00:23:13Z | - | - | prove_WORDS_v1.py (the JUDGE lane, 4 Oct 2026). PAPER F258. STEP 3 (test): T1, THE BREAKS AND T3 TO T5 OF THE WORD MACHI | not named by the card in force or V23 | - | - | - |
| WORDS prove_WORDS_v2.py | code/prove_WORDS_v2.py | 07809af1f35f1ccd | 2026-10-05T00:35:04Z | named in card part 5 | card part 5, lines 1106 | prove_WORDS_v2.py (the JUDGE lane, 5 Oct 2026). PAPER F258. EDITION 2 = edition 1 (bd008a740be4506c) with the files case | the tests of card part 5 | - | - | - |
| WORDS prove_WORDS_v3.py | code/prove_WORDS_v3.py | 672def110dc38536 | 2026-10-05T03:09:06Z | named in card part 5 | card part 5, lines 1103, 1105, 1106, 1115 | prove_WORDS_v3.py (the JUDGE lane W2, 5 Oct 2026). PAPER F258. STEP 3 (test) OF WORDS EDITION 2: T1, THE BREAKS AND T3 T | the tests of card part 5 | - | - | - |
| WORDS prove_WORDS_v5.py | code/prove_WORDS_v5.py | 0d0ab31b5ed61b33 | 2026-10-05T04:24:40Z | named in card part 5 | card part 5, lines 1124, 1125 | prove_WORDS_v5.py (the JUDGE lane W2, 5 Oct 2026). PAPER F258. EDITION 5 = edition 4 with the break reg_gate taking s()' | the tests of card part 5 | - | - | - |
| WORDS prove_WORDS_v6.py | code/prove_WORDS_v6.py | a33f3c5ef9e51af8 | 2026-10-05T09:52:25Z | named in card part 5 | card part 5, lines 634, 1130, 1134 | prove_WORDS_v6.py (WD1 for the JUDGE lane, 5 Oct 2026). PAPER F258. EDITION 6 = prove_WORDS_v5.py (0d0ab31b5ed61b33) for | the tests of card part 5 | - | - | - |
| WORDS prove_WORDS_v7.py | code/prove_WORDS_v7.py | febc617bc73b2c59 | 2026-10-05T21:07:43Z | named in card part 5 | card part 5, lines 120, 199, 622 | prove_WORDS_v7.py (WRD for the JUDGE lane, 5 Oct 2026). PAPER F258. STEP 3 (test) OF WORDS EDITION 5 (prod_WORDS_v5.py,  | the tests of card part 5 | - | - | - |
| WORDS prove_WORDS_v8.py | code/prove_WORDS_v8.py | 280ae94d75470e53 | 2026-10-06T02:34:30Z | named in card part 5 | card part 5, lines 120 | prove_WORDS_v8.py (WRD for the JUDGE lane, 6 Oct 2026). PAPER F258. STEP 3 (test) OF WORDS EDITION 6 (prod_WORDS_v6.py,  | the tests of card part 5 | - | - | - |
| WORDS prove_WORDS_v9.py | code/prove_WORDS_v9.py | 645ac2a2dd0b6280 | 2026-10-06T09:26:37Z | named in card part 5 | card part 5, lines 107 | prove_WORDS_v9.py (WRD7 for the JUDGE lane, 6 Oct 2026, board 15r). PAPER F258. STEP 3 (test) OF WORDS EDITION 7 (prod_W | the tests of card part 5 | - | - | - |

Not rows (outside the repo, on the WDBLACK drive; ARCH_A1_V1.md open choice 3 A): the driver work_WRD7/drive_l0b_WORDS_v7.py 345e0d3bb485a53b; work_WRD/1p/WORDS_POP_20260706_20260719_V1.tsv ebb47f99ddc95872; work_WRD/h6/drive_l0b_WORDS_v6.py 2f76828311ae0968; work_WRD7/notes/FEEDHOLE_FADES_20260714.tsv 3a56bcb155f72213; work_WRD7/t3_WORDS_v7.py 1a92507b7946a9f8.
The shared pieces it runs on get their rows in the unit's SHARED table: code/paths_v1.py; the checker code/edges_check_v14.py and the builder code/day_build_v32.py.

## 11. Every edition of WORDS (the baseline of 7 Oct 2026)

Generated 2026-10-07T19:17Z by work_JUDGE/docs/arch_baseline_v3.py 28c116384d02e97a from registers/PRODUCER_EDITIONS.tsv b8cfa057f77ef30c (its 179 rows) and code/. The same rows are in REGISTER.tsv (editions.*).

**In force:** row 167 (2026-10-07T17:59:03Z, INSTALL): prod_WORDS_v13.py e02da6fd9de8fdad; driver ${DATA_DRIVE}/judge_scratch/work_WRD7/guard/drive_l0b_WORDS_v17.py 136b68fb3ed05ea4; card CARD_WORDS_V10.md 446eee8ee250e75c; status IN.

### 11a. Every installed row of WORDS, oldest first

| row | installed (UTC) | kind | edition | sha16 | driver | driver sha16 | card | status | the installer's pass record | the newest part of the row's note |
|---|---|---|---|---|---|---|---|---|---|---|
| 54 | 2026-10-07T00:39:53Z | SEED | prod_WORDS_v13.py | e02da6fd9de8fdad | drive_l0b_WORDS_v13.py | 83829f18a902f1a6 | CARD_WORDS_V10.md | IN | SEED L0B_EDITIONS_E1_DRAFT_V8.tsv 176debbdb7a95b5a READY (E1R: Wed Oct 7 00:31:39 UTC 2026 E) | V23: WORDS edition 7 (WRD7, board 15r: code/prod_WORDS_v7.py 93ed817a926c1e12, registers/CARD_WORDS_V8.md b6de4d16376ca5eb: BOOK values an open fade from the top of book at the fire, never from its later path; T2 PASS 7289, T1 344 of 344 7290, breaks 28 of 28 7291 to 7297, T3 0 differences on 20 and ... |
| 130 | 2026-10-07T13:30:00Z | INSTALL | prod_WORDS_v13.py | e02da6fd9de8fdad | drive_l0b_WORDS_v14.py | c8c44421ef633bf1 | CARD_WORDS_V10.md | IN | INSTALL PASS WORDS prod_WORDS_v13.py e02da6fd9de8fdad jobs 8688; card CARD_WORDS_V10.md 446eee8ee250e75c | WRD7 speed edition of the driver (154 s -> 46 s on 20 Jul, 45 s on 21 Jul); the producer prod_WORDS_v13 and its card V10 unchanged. V23: WORDS edition 7 (WRD7, board 15r: code/prod_WORDS_v7.py 93ed817a926c1e12, registers/CARD_WORDS_V8.md b6de4d16376ca5eb: BOOK values an open fade from the top of boo ... |
| 131 | 2026-10-07T13:35:05Z | INSTALL | prod_WORDS_v13.py | e02da6fd9de8fdad | drive_l0b_WORDS_v15.py | 579cff12589fd33c | CARD_WORDS_V10.md | IN | INSTALL PASS WORDS prod_WORDS_v13.py e02da6fd9de8fdad jobs 8688; card CARD_WORDS_V10.md 446eee8ee250e75c | WRD7 speed edition of the driver (154 s -> 46 s on 20 Jul, 45 s on 21 Jul); the producer prod_WORDS_v13 and its card V10 unchanged. V23: WORDS edition 7 (WRD7, board 15r: code/prod_WORDS_v7.py 93ed817a926c1e12, registers/CARD_WORDS_V8.md b6de4d16376ca5eb: BOOK values an open fade from the top of boo ... |
| 167 | 2026-10-07T17:59:03Z | INSTALL | prod_WORDS_v13.py | e02da6fd9de8fdad | drive_l0b_WORDS_v17.py | 136b68fb3ed05ea4 | CARD_WORDS_V10.md | IN | INSTALL PASS WORDS prod_WORDS_v13.py e02da6fd9de8fdad jobs 8688; card CARD_WORDS_V10.md 446eee8ee250e75c | WRD7 speed edition of the driver (154 s -> 46 s on 20 Jul, 45 s on 21 Jul); the producer prod_WORDS_v13 and its card V10 unchanged. V23: WORDS edition 7 (WRD7, board 15r: code/prod_WORDS_v7.py 93ed817a926c1e12, registers/CARD_WORDS_V8.md b6de4d16376ca5eb: BOOK values an open fade from the top of boo ... |

### 11b. Every code file of its edition family in code/ (installed or not)

| file | sha16 | installed in rows | the file's own first line |
|---|---|---|---|
| prod_WORDS_v1.py | 50a7d147b5affa77 | never | prod_WORDS_v1.py (the JUDGE lane, 4 Oct 2026). PAPER F258. STEP 2 (build): THE WORD MACHINE, written from its card |
| prod_WORDS_v2.py | 66e9236bb6f3df3b | never | prod_WORDS_v2.py (the JUDGE lane W2, 5 Oct 2026). PAPER F258. STEP 2 (build): THE WORD MACHINE, EDITION 2, written from its card |
| prod_WORDS_v3.py | 5209c0d2689ed17a | never | prod_WORDS_v3.py (the JUDGE lane W2, 5 Oct 2026). PAPER F258. STEP 2 (build): THE WORD MACHINE, EDITION 3, written from its card |
| prod_WORDS_v4.py | ad759d8b1df353ec | never | prod_WORDS_v4.py (WD1 for the JUDGE lane, 5 Oct 2026). PAPER F258. STEP 2 (build): THE WORD MACHINE, EDITION 4, written from its card |
| prod_WORDS_v5.py | 477bee53293feee9 | never | prod_WORDS_v5.py (WRD for the JUDGE lane, 5 Oct 2026). PAPER F258. STEP 2 (build): THE WORD MACHINE, EDITION 5, written from its card |
| prod_WORDS_v6.py | 8f13667fee772831 | never | prod_WORDS_v6.py (WRD for the JUDGE lane, 6 Oct 2026). PAPER F258. STEP 2 (build): THE WORD MACHINE, EDITION 6, written from its card |
| prod_WORDS_v7.py | 93ed817a926c1e12 | never | prod_WORDS_v7.py (WRD7 for the JUDGE lane, 6 Oct 2026, board 15r). PAPER F258. STEP 2 (build): THE WORD MACHINE, EDITION 7, written from its |
| prod_WORDS_v8.py | fe02f4ac9de2bdd3 | never | prod_WORDS_v8.py (CLK for the JUDGE lane, 6 Oct 2026, board p4; the JUDGE's line FOR CLK 15:55:15Z:
| prod_WORDS_v9.py | 340c2e48617a0bc9 | never | prod_WORDS_v9.py (CLK for the JUDGE lane, 6 Oct 2026, board p4) = WORDS EDITION 8. prod_WORDS_v8.py (fe02f4ac9de2bdd3, never used) with |
| prod_WORDS_v10.py | aad345975b6df62a | never | prod_WORDS_v10.py (ARC for the JUDGE, 6 Oct 2026). PAPER F258. EDITION 10, THE CORE = edition 7 (prod_WORDS_v7.py 93ed817a926c1e12) with |
| prod_WORDS_v11.py | 0eb009e68e344599 | never | prod_WORDS_v11.py (ARC for the JUDGE, 6 Oct 2026). PAPER F258. EDITION 11 = edition 9 (prod_WORDS_v9.py 340c2e48617a0bc9) with ONLY the |
| prod_WORDS_v12.py | bded1eb02fa432ee | never | prod_WORDS_v12.py (ARC for the JUDGE, 6 Oct 2026). PAPER F258. EDITION 12, THE CORE = edition 10 (prod_WORDS_v10.py aad345975b6df62a) with |
| prod_WORDS_v13.py | e02da6fd9de8fdad | 54, 130, 131, 167 | prod_WORDS_v13.py (ARC for the JUDGE, 6 Oct 2026). PAPER F258. EDITION 13 = edition 11 (prod_WORDS_v11.py 0eb009e68e344599) with ONLY the |

A new edition of WORDS adds its row to PRODUCER_EDITIONS (the installer) and a new edition of this document whose section 0 names its sha16 (arch_check) and whose section 11 adds the row.
