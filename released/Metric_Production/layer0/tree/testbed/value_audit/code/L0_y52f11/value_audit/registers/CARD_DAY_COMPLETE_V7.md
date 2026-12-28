# CARD_DAY_COMPLETE_V7: V6 plus the fifths daily checks (CARD_FIFTHS_V8 rule 23), the daily health of each active metric of the register (METRIC_REGISTRY_V1) and the midnight cards V4 (HCK2 for the JUDGE, 6 Oct 2026, PAPER F258; board item h1)

The tool: code/day_complete_v20.py cb6c7853d3476c69 = code/day_complete_v19.py 2120ff57a4989746 imported whole (its sha16 checked: another file stops the run) with (a) FIFTHS, (b) HEALTH and (c) the midnight cards V4. Every check of V6 (registers/CARD_DAY_COMPLETE_V6.md bdff69f9c22cca17) runs as v19 runs it and gives the same rows (part 4). Nothing is fixed by the tool: every fault is named with its rows. The full rules are the tool's docstring.

    python3 day_complete_v20.py <D-1> <D> --history <dirs> --workers 2 --fifths-types <types register> --registry <list of record> [--for <root>] [--board <heartbeat>]   (the check after a seal; a runner job)
    python3 day_complete_v20.py --fifths <day folder or FIFTHS.tsv.gz> --reg DIR --fifths-types <types register>   (FIFTHS alone on one part)
    python3 day_complete_v20.py --selftest                                                   (FIFTHS and HEALTH on synthetic cases)
    python3 day_complete_v20.py --fifths-proof <part> --work W --fifths-types <types register> (FIFTHS on a real part, its copy, its planted copy)
    python3 day_complete_v20.py --plant-health --work W <F1> <F2>; --prove-health --work W --real DIR   (HEALTH on planted copies of two days)
    python3 day_complete_v20.py --prove --work W --v19reg DIR --v19full FILE                 (v20 against v19 on the same folders)

## 0. In short (for the owner)

- FIFTHS, new: each built day's fifths are checked, by the rules you ruled at 16:41Z ('All 6 as recommended'): the cuts rise, an empty cut only where the type says so, each grade near 20 percent, the type as fixed in the register (a change is an alarm). A fault blocks the day's seal.
- HEALTH, new: each of the 1,119 metrics of the register, every day: its rows are there, stamped, with no look-ahead, its empty reasons are named by its card, its values sit inside its unit's range, its fifths are right. A fault blocks the seal.
- The midnight cards V4: NAUTILUS S09's daily restart is by its card, no longer a fault.
- Proven: FIFTHS: 26 of 26 planted breaks caught in the selftest, and 10 of 10 on each of FIF's edition 8 days (20 Jul 0 faults; 21 Jul 0 faults and its 21 type changes as alarms); HEALTH: 19 of 19 in the selftest and 4 of 4 on planted copies of the finals; every v19 verdict kept (v19 and v20 run side by side: the same rows).
- The finals 20 and 21 Jul today (old 50-coin build): FIFTHS FAIL (edition 6, ruled wrong; their rebuild brings edition 8), HEALTH FAIL (the same reason alone, on 404 fifths metrics; the other 704 OK, 11 not on the day), MIDNIGHT FAIL 1 (NAUTILUS S55, edition 2; edition 3 comes with the rebuild); COVERAGE, STAMPS, STREAMS, LOOKAHEAD, IDENTITY PASS.

## 1. What changed from V6, each with its source

| Change | Rule | Source |
|---|---|---|
| (a) FIFTHS, a new check per day | F0 the part is edition 8; C1 the cuts rise; C2 the empty cuts; C3 the grade shares; C4 the type against the types register (an ALARM, never a fault). Part 3 says each exactly. From the FIFTHS part alone: the rule code/fifths_rule_v1.py is not imported (the check is written apart from the producer). | the owner, 16:41Z: 'All 6 as recommended' (registers/CARD_FIFTHS_V8.md ad27f5287255e16b, its first line); its rule 23 (line 139); FOR HCK2 16:44:10Z (a) and 17:09:32Z (h1a) |
| (b) HEALTH, a new check per day | one row per active metric of the list of record registers/METRIC_REGISTRY_V1.tsv (1,119 metrics) every day: the day's checks on the metric's names, its empty reasons named by its card, its values inside its unit's range, its fifths; part 3 | FOR HCK2 16:44:10Z (b); 'MRG REGISTER V1 DONE' (hb/MRG.txt 17:27:32Z); 'FIF TYPES DONE' (hb/FIF.txt 17:36:54Z) |
| (c) the midnight cards V4 | registers/DAY_COMPLETE_MIDNIGHT_CARDS_V4.tsv ebc226c4f52c39c6 (NAU) is the newest, read as v17 reads it: NAUTILUS S09 (vwap) restarts at 00:00 by its card, a BY_CARD NOTE, no longer a MIDNIGHT FAULT | V6 open point O5 A; hb/NAU.txt 16:37:52Z; FOR HCK2 16:53:03Z |
| what blocks a seal | FIFTHS and HEALTH block at any FAULT, beside V6's six (8 checks; O7 and O8, applied as recommended); the ALARM rows (C4 TYPE_CHANGED) and DAY TO DAY go to the review | part 7 |
| the 37-coin roster | the days of the clean rebuild are built on the 37-coin roster root: the check runs with --for that root (and VOLAT_FOR set to it), else it expects the 13 coins left out | FOR HCK2 16:53:03Z; hb/BLD.txt 16:39:23Z (work_BLD/root_phase1 9c69877aa057e21d) |
| the board lines | 10 lines: V6's 8 and 'XDAY FINAL FIFTHS' (with the TYPE_CHANGED count) and 'XDAY FINAL HEALTH'; the SEAL line names the 8 blocking checks | part 6 |
| the proof's comparisons | a card's line number and a quote from a newer card edition are read as the same row when the verdict and the examples are the same (cards installed by other lanes between two runs move v17's quotes) | jobs 8487 and 8499 (part 4) |

## 2. What it reads (each checked by its sha16 in the job; v20 itself checks v19's, v19 checks v17's, lah_lookahead_v2's and d2d_rows_v1's)

- code/day_complete_v19.py 2120ff57a4989746, imported whole, and what it reads (V6 part 2): code/day_complete_v17.py a3477c2b73d96237, code/lah_lookahead_v2.py 4e9db102c2a5130c, work_D2D/d2d_rows_v1.py 5db00e455a9f7de7, code/prod_reader_fire_list_v1.py bd163d9fe632c1b3, registers/METRIC_CLOCK_FIFTHS_V2.tsv f0d591017d6df718, the reasons register (pinned by --reasons: DAY_COMPLETE_REASONS_V10.tsv 24b967149cd7ed83), the newest midnight cards (V4 ebc226c4f52c39c6), the newest card of each producer.
- (a) the day's FIFTHS.tsv.gz; the types register --fifths-types registers/FIFTHS_TYPES_V1.tsv (19732c78ee4aa4e2, FIF; its column 'type', fixed by the owner's choice 5; any file with the columns metric, owner and the named column: FILE:COLUMN).
- (b) the list of record --registry registers/METRIC_REGISTRY_V1.tsv (844d38b42a32857a; default the newest METRIC_REGISTRY_V<n>.tsv); the unit of each metric from registers/METRIC_CLOCK_FIFTHS_V2.tsv f0d591017d6df718 (its unit and fifths columns); the scans v17 cached for the day (<cache>/<F>/<P>_<file sha16>_a3477c2b73d96237.pkl: every empty reason, the stale minute ends, the numbers not finite, min and max per name and coin); the newest card of each producer (its text, for the empty reasons).
- It writes only into --cache, --reg, --md and --full (every file opened 'x'), and the board lines with --board.

## 3. The new checks, each rule exact

### (a) FIFTHS, per day, from the FIFTHS part alone (CARD_FIFTHS_V8 rule 23, line 139)

A pair is (metric M, owner: a coin or MARKET). Its rows: '<M>|<field>' (the 14-day window, the value) and beside it '<M>|w<k>_off|<field>' and '<M>|min_count_off|<field>' (card part 2, rule 13). Each window or variant of a pair is a cut set. Values are read exactly (decimal), never rounded.

| Rule | The requirement | A miss |
|---|---|---|
| F0 | the part is edition 8: every pair of the 14-day window holds none, c1 to c4, n, n_none, n_empty, min_count and the type rows n_neg, n_same, distinct, top, g1 to g5, type, signed (rules 13, 19 to 21); no row q1, q2 or q3 (editions 6 and 7, the 3 cuts the owner ruled wrong, card part 0) | FAULT; with q rows: one FAULT for the day and C1 to C4 NOT RUN; a pair lacking rows: a FAULT on that pair |
| C1 | in every cut set, each cut that is a number is above the cut before it that is a number, at least 0 (a cut is a size), and not the pair's none value (rule 9) | FAULT (tied, falling, at the none value, below 0) |
| C2 | an empty cut EMPTY_GRADE only where the type is FEW_DISTINCT (the card's words), and exactly where its grade holds no size (g<k> = 0, rule 12b); a cut set without cuts: all four empty with one reason; with n and min_count numbers: no cuts reads FEW_VALUES when n is under min_count and ONE_VALUE when not, and cuts need n at least min_count (rules 11, 12); ONE_VALUE only on NEVER_CHANGES, and NEVER_CHANGES or NO_VALUES has no cuts (rule 20); with grade counts, FEW_DISTINCT has a grade of 0 and CONTINUOUS or MOSTLY_ZERO none (rule 20c) | FAULT |
| C3 | on CONTINUOUS and MOSTLY_ZERO pairs with cuts, g1 to g5 are numbers and each is within n/5 plus or minus top (exact: abs(5 g - n) at most 5 top); on every pair with grade counts g1 + ... + g5 = n; no grade counts without cuts (rule 19) | FAULT ('a miss is a fault of the code') |
| C4 | the type of each pair (its type row, or its empty reason NOT_FILLED) equals the types register's (choice 5) | ALARM TYPE_CHANGED with both types; the grades are not changed; never blocks |

Verdict: FAIL with any FAULT of F0 to C3, else PASS. A day without a FIFTHS part: PASS with a NOTE (COVERAGE says whether it should hold one; 6 to 19 Jul hold none, choice 4). Without --fifths-types, C4 is NOT RUN (a NOTE). NOTE rows give the counts: cut sets checked, EMPTY_GRADE pairs, the C3 pairs and the largest abs(g - n/5) as a share of top, the day's types.

Why C2 has more than the card's one line: rules 11 and 12 empty all four cuts on any type (FEW_VALUES, ONE_VALUE, NOT_FILLED), so 'an empty cut only where the type is FEW_DISTINCT' is read as the cut empty because its grade holds no size (EMPTY_GRADE, the rule's own word in fifths_rule_v1 'empty(c)'); the other lines of C2 check that the empty cuts agree with the type, the counts and the floor (open point O10).

### (b) HEALTH, per day: each active metric of the register, by its definition

The list of record: registers/METRIC_REGISTRY_V1.tsv (1,119 metrics: name '<producer>.<setting>'). The metric's names in the day: its setting S and every variant that hangs under it (S.<variant>, as the register's count rule says; the longest setting of the register wins, so 'A1.S13.S01.with_newest_off' is SHAPE_BURST A1.S13.S01's). One HEALTH row a metric: the words (each part's FAULT count, then the measures), the definition (its names, its unit and bounds, its fifths, the register's purpose card line), and the verdict.

| Part | The definition (what must hold) | Applies to |
|---|---|---|
| COVERAGE | no COVERAGE FAULT on its names (A2 to A5: every minute end of each coin of its scope for a MINUTE name, one row a coin for a DAY name, one row a fire for an EVENT name); a part-level COVERAGE fault counts for every metric of the part; a setting with no row and no variant is a fault | every metric |
| STAMPS | no STAMPS FAULT on its names (B6, the fire id) nor on its part (B1 to B5: known_at, stale 0 or 1, value and reason, banner and manifest, sort and key) | every metric |
| STREAMS | no STREAMS FAULT on its names (E2) nor its part (E3) | the stream readers' metrics |
| LOOKAHEAD | no LOOKAHEAD FAULT on its names (L1 known after its moment, L2 no known_at, L3 WORDS known before its newest input) | every metric (L3: WORDS) |
| IDENTITY | no IDENTITY FAULT naming its setting (I1 to I6) | A1, A5, A6, COIN_C1B, COIN_C2, TRUTH_COPIES |
| FIFTHS | no FIFTHS FAULT on its pairs (C1 to C3, F0 of a pair) and the FIFTHS part edition 8; a C4 alarm makes the row an ALARM | the fifths-YES metrics (METRIC_CLOCK_FIFTHS_V2 'fifths' YES) |
| EMPTY | every empty reason of its rows is named in its producer's newest card (anywhere in it, a whole word) | every metric |
| RANGE | every number finite; its own values (the setting S) inside the bounds its unit word gives (table below), unless its card says the bound does not hold | every metric (bounds: the units below) |
| measures | rows, coins, empty rows by reason, stale minute ends, min and max (no fault: no record gives a level) | every metric |

A metric whose producer has no part on the day: a FAULT when COVERAGE A1 says the producer is absent, else a NOTE 'not on the day' (11 metrics on 20 and 21 Jul: OUTCOME and NEWLOW, built by no day file). The verdict per metric: FAULT with any part's fault, ALARM with only C4 alarms, else NOTE (OK). The check: FAIL with any metric FAULT. A NOTE row H0 gives the counts, the names of the producers under no metric of the register, and any scan not read (a FAULT).

The RANGE bounds (RANGE_UNITS in v20): the unit word of each metric in registers/METRIC_CLOCK_FIFTHS_V2.tsv (its 'unit' column) and the bounds the word itself gives; no other number is used.

| Unit word | Bounds |
|---|---|
| share; share of coins; efficiency ratio 0 to 1; place in the 6 h range 0 to 1; 0 or 1; latch 0 or 1 | 0 to 1 |
| signed share; signed share (imbalance); signed efficiency ratio; direction (+1 up leg, -1 down leg); structure (+1, -1, 0); side (+1, -1, 0) | -1 to 1 |
| percent of the base below the value; percentile | 0 to 100 |
| count of base points; coins; trades; rows; prints; touches; swings; legs; events; whole number (wave minutes); minutes; minutes the band has held; hours; ticks per second; gross order flow; squared z; open interest level | at least 0 |
| price | above 0 |
| any other word (dollars, percent, z, ratio, signed ratio, points, basis points, word ...) and the 429 metrics with no unit row | finite only |

A card that says the bound does not hold wins (RANGE_CARD in v20, its line quoted): C8 S02 body share, CARD_C8_V2.md 49c353e88382177f line 16, 'It can be above 1 or below -1: the previous close can lie outside this minute's range (a gap).'; C8 S05, the median of S02 (line 51). Measured: C8 S02 holds -4 to 3 on 20 Jul (job 8521). Whole numbers are not checked (the scan keeps min and max, not every value).

### (c) The midnight cards V4

registers/DAY_COMPLETE_MIDNIGHT_CARDS_V4.tsv ebc226c4f52c39c6 = V3 ebaa8a53debd6b3d plus one row: NAUTILUS S09 RESTART,JUMP, CARD_NAUTILUS_V2.md line 265 (rule 7, 'its two sums restart at the candle of 00:00 of D'), the same rule line 271 of CARD_NAUTILUS_V3.md. v17's rule_for matches it, so the 20 to 21 Jul jump of S09 on 48 of 50 coins is a BY_CARD NOTE. NAUTILUS S55 stays a FAULT on the finals: they hold edition 2; edition 3 (prod_NAUTILUS_v3.py 2d7fb2f22f1d1b64, chain from 00:00 of D-2) fixes it (NAU V3 DONE, 16:47:34Z) and enters 20 and 21 Jul with their rebuild.

## 4. The proof (every file in work_HCK2; the installed v20 is byte for byte the draft d9 the final job proved)

| Proof | Job, file | Result |
|---|---|---|
| FIFTHS selftest: the card's cases E58 to E58p and a NOT_FILLED pair (18 pairs, with and without a register), and 26 planted breaks (C1 6, C2 10, C3 5, C4 3, F0 2) | --selftest, in each job below | the clean cases quiet; 26 of 26 caught by exactly their rows |
| HEALTH selftest: a synthetic day (8 metrics) and 19 plants: coverage, stamps by name and by part, streams, look-ahead on a variant, identity, fifths, F0, a C4 alarm, empty on the setting and on a variant, range high, low, at an open bound, not finite, no rows, producer absent, a fault on another producer, a card's exception | --selftest | the day quiet; 19 of 19 as wanted |
| FIFTHS on FIF's edition 8 parts (work_FIF/v8/troot, prod_FIFTHS_v8.py 5d2596e918184bb9), against registers/FIFTHS_TYPES_V1.tsv | 8547: v20_final_r1/fifths/20260720/PROOF_FIFTHS_20260720_V1.txt 943221bf6b5f75b6 and 20260721/PROOF_FIFTHS_20260721_V1.txt f3034d1027cda9f8 | 20 Jul (58ee3e4c17b5e698): PASS, 0 FAULT, 0 ALARM: 21,191 pairs of 660 metrics, 148,141 cut sets; EMPTY_GRADE on 1,194 pairs, all FEW_DISTINCT; the largest abs(g - n/5) 0.94 of top (C12 S01 FET); types CONTINUOUS 15,681, MOSTLY_ZERO 1,261, FEW_DISTINCT 1,246, NEVER_CHANGES 20, NO_VALUES 50, NOT_FILLED 2,933. 21 Jul (b6f0847b035d3d17): PASS, 0 FAULT, 21 ALARM TYPE_CHANGED: exactly the 21 pairs FIF measured as changed from 20 to 21 Jul (E1 S05 MARKET NEVER_CHANGES to MOSTLY_ZERO, C9 S18 HBAR CONTINUOUS to FEW_DISTINCT ...); against the 21 Jul types (draft column type_21jul, job 8508): 0. Each day: the byte copy gives the same rows; 10 planted breaks on real pairs, 10 caught, 0 other new rows |
| v20 against v19, both run on the finals at the same time (the same cards and registers) | 8547: v20_final_r1/PROOF_V20.txt 73e135ed9ee10977 | PASS: per day every v19 row as written (349 and 564) and 1,123 rows new (FIFTHS 2, HEALTH 1,119 and H0, the 2 SUMMARY rows); the pair 1,316,038 of 1,316,038 rows as written; the day-to-day table EQUAL 4d43db26e7355654 |
| v20 against v19 of 13:07Z (the cards V3 then): what (c) changes | 8508: v20_r1/PROOF_V20_r3/PROOF_V20.txt 4b2d947d324d5ccd | PASS: NAUTILUS S09 M4 FAULT to a BY_CARD NOTE (the cards V4), no other verdict; 24 rows equal but for a card line number and 1 quoting a newer card edition (CARD_A5, B1, C1, NAUTILUS, SHAPE_SLOPE, SHAPE_BURST editions installed by other lanes between the runs) |
| HEALTH on planted copies of the finals (v19's plant grammar, PLANTS_H on 20 Jul) | 8547: v20_final_r1/hp/PROOF_HEALTH_V1.txt 958856f27de58904 (plants hp/PLANTS_V1.tsv cf06c56d59e046dc) | PASS: the clean copies' HEALTH rows equal the real run's (1,119 a day, 0 differ); 4 of 4 caught on their metric with their part: C8 S01 RANGE (BTC x 10: 0 to 10, a share), A1 S09 EMPTY (SOL, 1,440 rows emptied PLANTED_EMPTY, not named in CARD_A1_V5.md), Z1 S01 LOOKAHEAD (known 60 s after its moment), A1 S05 IDENTITY (+1 at 10:00); their effects named: A1 S08 IDENTITY (the same check I1), Z1 S02 to S13 STAMPS (the part's B1 fault); 21 Jul 0 |
| the 37-coin roster (FOR HCK2 16:53:03Z) | 8547 step 8: v20_final_r1/for37/reg (DAY_COMPLETE_20260720_V1.tsv ceeb064a0e54d423, _20260721_V1.tsv 3e932ac0a4ffca2e); 8487 (d3) | --for the root and VOLAT_FOR: ROSTER_20260720.csv 372bbe28c97e914b (37 coins) read; on the 50-coin finals every verdict as with the 50-coin roster, HEALTH the same; per day 10,699 more COVERAGE A3 NOTE rows, all on the 13 coins outside the 37 ('a coin outside the scope'), 0 removed, 0 FAULT (8487) |

Earlier drafts and why each was replaced (work_HCK2/src): d1 a84b98bf35f00e45 (FIFTHS; its proof step stopped on a format line, job 8475); d2 a9a15584d381aea2 (the FIFTHS proof mode; 20 Jul proof 7c707d54e8c0ec7b, job 8481); d3 50cccef2ba4220b6 (the format fixed; job 8487: 25 rows differed by a card line number only); d4b 255f4316ffec8b0e (line numbers as *; job 8499: 1 row quoted a newer card); d5 30a9b4409c52f8c1 (newer quotes paired, plants avoid flagged pairs; jobs 8508); d6b 9342825525c80232 (HEALTH; job 8521 measured it); d7 91350ad52c35d0d1 and d8 3e5c54bad32a81a8 (RANGE_CARD, the HEALTH proof modes, the docstring; selftests only); d9 cb6c7853d3476c69 (the proof takes HEALTH rows as new): installed. The check code of FIFTHS is d1's in every draft.

## 5. The finals 20 and 21 Jul with v20 (job 8547, the installed file's bytes; volat_l0b/20260720 -> 20260720_r4, 20260721 -> 20260721_r6, the old 50-coin build)

Registers: work_HCK2/v20_final_r1/real/reg/DAY_COMPLETE_20260720_V1.tsv 518d8cadd27e81e5, DAY_COMPLETE_20260721_V1.tsv 8aa55acc47260a6f, the pair DAY_COMPLETE_20260720_20260721_V1.tsv 4e9bbe8239333b09; the report real/md/DAY_COMPLETE_20260720_20260721_V1.md 0142713999bfac2c; the table real/full/DAY_TO_DAY_20260720_20260721_V1.tsv.gz 4d43db26e7355654. 127 s on the scans cached by v19's run of the same job; a fresh scan 232 s (job 8475).

| Check | 20 Jul (r4) | 21 Jul (r6) |
|---|---|---|
| COVERAGE, STAMPS, STREAMS, LOOKAHEAD, IDENTITY | PASS 0 | PASS 0 |
| FIFTHS | FAIL 1: F0, the part is edition 6 (prod_FIFTHS_v6.py; 444,423 rows q1 to q3) | FAIL 1: the same |
| HEALTH | FAIL 404 of 1,119 metrics: all 404 for F0 alone (their fifths are edition 6); OK 704; not on the day 11 | the same |
| MIDNIGHT (the pair) | FAIL 1: NAUTILUS S55 (edition 2; S09 is now a BY_CARD NOTE) | |
| DAY TO DAY (the pair, to the review) | 187,174: V6's 634 and 186,540 FIFTHS rows empty all day with NO_NONE_CLASS (G1) | |
| SEAL | FAIL: MIDNIGHT FIFTHS HEALTH | |

- HEALTH's other parts on these days: EMPTY 0 (every empty reason of the 704 healthy metrics and of the 404 is named in its producer's card), RANGE 0 (C8 S02 holds -4 to 3, a 'signed share' by the unit word, by its card unbounded: RANGE_CARD, ruled YES 18:58:49Z), COVERAGE, STAMPS, STREAMS, LOOKAHEAD, IDENTITY 0. The 11 not on the day: OUTCOME and NEWLOW (no part on any built day). Their producers write 187 names under no metric of the register (variants and names the count rule does not count; a NOTE, H0).
- With edition 8 (FIF's test parts of the same days, part 4) FIFTHS is PASS with 0 FAULT; the rebuild of 20 and 21 Jul with FIFTHS edition 8 and NAUTILUS edition 3 is the run that can seal them (choice 4; NAU V3 DONE): then FIFTHS, HEALTH's 404 and the 186,540 review rows are measured again (FOR HCK2 18:58:49Z).

## 6. The command after every seal (for BLD)

For a day D whose final folder volat_l0b/<D> is sealed, with D-1 final: one runner job in Q_JUDGE, '# CORES 2', '# MEM_MB 7930' (the largest peak measured on this pair, 7,204 MB (v19's same scans, job 8355, board/PEAKS_20261006.tsv), plus 10 percent; v20's own runs peaked 6,576 to 6,816 MB (jobs 8475, 8487, 8547)), declared minutes 8, every tool and register checked by its sha16 first:

    C=${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/testbed/value_audit/code
    G=${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/testbed/value_audit/registers
    F37=${DATA_DRIVE}/judge_scratch/work_BLD/root_phase1/volat-agent/forensics
    ck $C/day_complete_v20.py cb6c7853d3476c69; ck $C/day_complete_v19.py 2120ff57a4989746; ck $C/day_complete_v17.py a3477c2b73d96237
    ck $C/lah_lookahead_v2.py 4e9db102c2a5130c; ck $C/prod_reader_fire_list_v1.py bd163d9fe632c1b3; ck ${DATA_DRIVE}/judge_scratch/work_D2D/d2d_rows_v1.py 5db00e455a9f7de7
    ck $G/METRIC_CLOCK_FIFTHS_V2.tsv f0d591017d6df718; ck $G/DAY_COMPLETE_MIDNIGHT_CARDS_V4.tsv ebc226c4f52c39c6
    ck $G/FIFTHS_TYPES_V1.tsv 19732c78ee4aa4e2; ck $G/METRIC_REGISTRY_V1.tsv 844d38b42a32857a
    O=${DATA_DRIVE}/judge_scratch/work_BLD/xday20; mkdir -p $O/cache $O/reg $O/md $O/full
    export VOLAT_PACKS=${DATA_DRIVE}/judge_scratch/packs_l0b; export VOLAT_FOR=$F37; cd $C
    $PY day_complete_v20.py <D-1> <D> --workers 2 --for $F37 --history ${DATA_DRIVE}/judge_scratch/work_D2D,$O/full --cache $O/cache --reg $O/reg --md $O/md --full $O/full --fifths-types $G/FIFTHS_TYPES_V1.tsv --registry $G/METRIC_REGISTRY_V1.tsv --board ${DATA_DRIVE}/judge_scratch/hb/BLD.txt --label "after the seal of <D> (job $J)"

- --for and VOLAT_FOR: the days of the clean rebuild are built on the 37-coin roster root (BLD 16:39:23Z); without them the check reads the 50-coin roster and expects 13 coins the days do not hold. On days built on the 50-coin roster (the old finals) leave both out.
- It writes 10 lines into hb/BLD.txt: 'XDAY FINAL <check> PASS|FAIL|WAIT' for COVERAGE, STAMPS, MIDNIGHT, STREAMS, LOOKAHEAD, IDENTITY, FIFTHS (with 'TYPE_CHANGED <n> and <n> ALARM'), HEALTH; 'XDAY FINAL DAY TO DAY REVIEW: <n> FAULT' (never blocks, O2 A); 'XDAY FINAL SEAL PASS|FAIL|WAIT' (the 8 blocking checks on both days). The day is complete when the SEAL line reads PASS.
- The history: work_D2D holds the 14 pairs 6 to 20 Jul (the old finals); the first pair of the rebuild (20 to 21 Jul) writes its table into $O/full, where every later pair reads it. A series with no earlier pair keeps today's rule (V6).
- The registers when they change: a new FIFTHS_TYPES_V<n> (the owner's ruling of a type change) or METRIC_REGISTRY_V<n> (MRG's V2 with its 4 rows fixed) is named in the command with its sha16; v20 needs no change (--fifths-types FILE[:COLUMN], --registry FILE).

## 7. Limits, gaps and the open points (the recommended choice first; v20 applies A until ruled)

- O7, FIFTHS and a seal: A: a FIFTHS FAULT (F0 to C3) blocks the seal, as COVERAGE does: the owner, 'the fifths should always be correct'; the C4 alarms go to the review. B: FIFTHS goes to the review.
- O8, HEALTH and a seal: A: a metric FAULT blocks the seal. On the finals every HEALTH fault but one was the FIFTHS part's edition (F0, blocking already), and the one RANGE fault (C8 S02) is explained by its card and written in RANGE_CARD: 0 unexplained of 1,119 metrics on each day. B: HEALTH goes to the review until more days are measured.
- O9, the RANGE bounds: A: from the unit word of the purpose register, a card line that says otherwise wins (RANGE_CARD, quoted; the JUDGE's YES to RANGE_CARD, FOR HCK2 18:58:49Z); a new fault is explained before anything else, as C8 S02 was. B: bounds only where a card states them (today none: RANGE would read 'finite' only).
- O10, C2: A: as part 3 (EMPTY_GRADE only on FEW_DISTINCT and only where its grade is 0; the other empty cuts agree with the type, the counts and the floor). B: the card's line only (EMPTY_GRADE only on FEW_DISTINCT).
- O11, a FIFTHS part not of edition 8 (q1 to q3): A: a FAULT (the owner ruled edition 6's cuts wrong; a day built with the old edition must not seal). B: WAIT. Today it makes the finals 20 and 21 Jul FIFTHS FAIL until their rebuild with edition 8 (choice 4).
- G1, DAY TO DAY on the finals since 17:55Z: registers/CARD_FIFTHS_V8.md (installed by FIF) retires the reason NO_NONE_CLASS (its rule 6), so v17's R1 no longer explains the edition 6 rows empty all day with it: 93,270 FAULT rows a day to the review (186,540 on the pair; v18 to v20 alike: v17 reads the newest card). They leave with the rebuild; measured again on the rebuilt days (FOR HCK2 18:58:49Z).
- G2, not checked: whole numbers (the scan keeps min and max, not each value); stale minute ends are a measure only (no record gives a level); RANGE reads the setting's own name, not its variants (a variant such as S12.coverage has another unit).
- G3, MRG's register V1 has 4 rows with wrong fields (Y3.S20, Y3.S21, Y3.S23, BOOKLEAN.S01: setting, card or definition; hb/MRG.txt 17:27:32Z): HEALTH uses each row's producer and name only, so its checks are right; their purpose line is printed as the register writes it until MRG's V2.
- G4, HEALTH reads the scans v17 cached in --cache during the same run; a scan it cannot read is a FAULT row (H0), never a silent skip.
- G5, TYPE_CHANGED: the types register is fixed (choice 5), so the 21 pairs whose type moved from 20 to 21 Jul give 21 alarms on every day they keep the new type, until the owner rules a new register edition.
- The rules of each card on the rows (does each value mean what its card says) are each producer's T3, not this check; HEALTH checks what a day can show: rows, stamps, look-ahead, reasons, range, fifths.
