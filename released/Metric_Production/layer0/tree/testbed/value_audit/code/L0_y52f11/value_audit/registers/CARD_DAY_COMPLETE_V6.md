# CARD_DAY_COMPLETE_V6: the checks that say a built day is complete (HCK2 for the JUDGE, 6 Oct 2026, PAPER F258; board item 2c2 of PLAN_v58)

The tool: code/day_complete_v19.py 2120ff57a4989746 = code/day_complete_v18.py e68a6b03e133aedb with the JUDGE's rulings of V5's open points (10:2xZ: O1 A, O2 A, O3 A, O4 A; registers/CARD_DAY_COMPLETE_V5.md c164b185a5f2b703 part 7). Every check of V5 ((a) to (h)) stays as written; part 1 says what changed. Nothing is fixed by the tool: every fault is named with its rows. The full rules are the tool's docstring (v19's paragraph first, then v18's as written).

    python3 day_complete_v19.py <D-1> <D> --history <dirs> --workers 2 [--board <heartbeat>]   (the check after a seal; a runner job: about 4 min, job 8355 222 s)
    python3 day_complete_v19.py --plant --work W <F1> <F2>                                     (the proof's test root)
    python3 day_complete_v19.py --prove --work W --v18reg DIR --v18full FILE                    (the proof)

## 1. What changed from V5, each with its source

| Change | Rule | Source |
|---|---|---|
| O1 A: the look-ahead module | code/lah_lookahead_v2.py 4e9db102c2a5130c (WRD7) replaces work_LAH/lah_lookahead_v1.py, used the same way (root and days set on it, nothing edited, its sha16 checked). PART C on every part is unchanged. | the JUDGE 10:2xZ (O1 A); FOR HCK 10:15:10Z (hb/JUDGE.txt); v2 docstring lines 2 to 20 |
| O1 A: THE BOOK CHECK | set on each day of PART W as v2's main sets it: cx.bk = book_keeps(D), cx.model = book_model(folder): the reads of the WORDS edition that wrote the part ('path' to prod_WORDS_v6, 'top' from prod_WORDS_v7, CARD_WORDS_V8 rule 33) | v2 lines 234 and 255 (book_keeps, book_model), line 822 (its main) |
| O1 A: PART W | runs on any pair whose WORDS keeps exist (work_WRD/keeps: FS_<d> of D-8 to D and c1f/C1F_<D> of each day), whatever the WORDS edition; else NOT RUN and the day's LOOKAHEAD is WAIT | v2 lines 195 to 205 (fire_keeps), 242 (book_keeps) |
| O1 A: L3 and L4 | v18's L4 (a FAULT by edition: prod_WORDS_v6's BOOK families) is dropped. The BOOK rows are measured: a BOOK row known before its newest input is an L3 FAULT like every other WORDS row; an undecided one is on the L3 NOTE. L4 is now the BOOK check's NOTE: its reads, its rows on the 13 BOOK families and their counts | v2 BOOK_FAMS (line 54); ruling 4 (OWNER_RULINGS_20261006_MORNING_V1.md eba975b8541b1a16) |
| O2 A: what blocks a seal | COVERAGE, STAMPS, STREAMS, LOOKAHEAD, IDENTITY and MIDNIGHT block at any FAULT; DAY TO DAY faults go to the review and never block. The registers keep every check's own verdict as v18; the board lines read 'XDAY FINAL DAY TO DAY REVIEW' in place of FAIL and an eighth line 'XDAY FINAL SEAL PASS, FAIL or WAIT' gives the six blocking checks on both days (FAIL at any FAIL, else WAIT at any WAIT, else PASS). The lines are printed too. | the JUDGE 10:2xZ (O2 A) |
| O3 A: S_COPY | a TRUTH_COPIES copy S20 to S55 (COIN_C2 S01 to S14, COIN_C3 S01 to S22; a variant only when its day figures, values, low, median and high, equal its base's on both days, else v18's rules): when IDENTITY I6 found it equal to its source on both days, a NOTE when the source holds no DAY TO DAY FAULT on any coin the copy read, a FAULT when it does (the coins named); a FAULT when I6 broke or did not check it | the JUDGE 10:2xZ (O3 A); CARD_TRUTH_COPIES_V7 line 48, rules 7, 8; DAY_TO_DAY_REVIEW_20260721_V1.md 0e8ea0ab577e7fd0 line 16 |
| O3 A: S_COUNT | a HEALTH count <P>.<S>.<count> or <P>.<S>.empty.<reason> (coverage, zero, zero_share, stale, stale_or_empty, longest_gap, empty by reason) is counted again on its input P S of the coin on both days (d2d_rows_v1.scan, as D2D's HEALTH_INPUTS; d2d_classify_v5's split_health and health_value): equal on both days, a NOTE when the input on the coin holds no DAY TO DAY FAULT, a FAULT when it does; a FAULT when they differ or the input is not built for the coin | the JUDGE 10:2xZ (O3 A); CARD_HEALTH_V5 rules 2, 5, 6, 7; work_D2D/d2d_rows_v1.py docstring (H); review line 16 (1,444 of 1,444 equal) |
| O4 A | nothing changes: the rates no outside check covers keep the history rule (Z); the outside check of E1 S01 at every settle goes to the next EXT lane | the JUDGE 10:2xZ (O4 A) |

The rule names in the registers: as V5, with S_COPY and S_COUNT (DAY TO DAY) added; L4 is now a NOTE.

## 2. What it reads (the tools and the purpose register checked by their sha16; another file stops the run)

- code/day_complete_v17.py a3477c2b73d96237 (every check of V4) and what v17 reads, as V5 part 2: the final folders volat_l0b/<D>, the catalogue, the roster, the fire lists (code/prod_reader_fire_list_v1.py bd163d9fe632c1b3), the cards (the newest of each producer), the reasons register (pinned by --reasons: DAY_COMPLETE_REASONS_V10.tsv 24b967149cd7ed83), the midnight cards, the bases (DAY_COMPLETE_BASES_V2.tsv), EXTCHECK's summaries and holes, the trades fill register.
- (f) code/lah_lookahead_v2.py 4e9db102c2a5130c as a module: PART C on every part of each day; PART W on the pair, with THE BOOK CHECK. PART W reads registers/SETTINGS_WORDS_V6.tsv, the E1 label tables, and the WORDS keeps of ${DATA_DRIVE}/judge_scratch/work_WRD/keeps: FS_<d> (fires and sides) of D-8 to D, TP_<d> (TRUTH_PATH S01 and S03, read where they exist), c1f/C1F_<D>, y3/Y3_<D> (where it exists), the A1, C1 and C4 keeps of D+1 (where they exist).
- (g) ${DATA_DRIVE}/judge_scratch/work_D2D/d2d_rows_v1.py 5db00e455a9f7de7 as a module: scan, a1_check, nest_check, a5_check, c2_check, copy_check, and (v19, O3 A) scan's HEALTH counts and COPY_SRC.
- (h) registers/METRIC_CLOCK_FIFTHS_V2.tsv f0d591017d6df718; the newest cards of TRUTH_NET and A6; the newest EXTERNAL_CHECK_<D>_V<n>.tsv of each day; the day-to-day tables of the earlier pairs given by --history; (v19) the input parts of the flagged HEALTH counts, from the same final folders.
- It writes only into --cache, --reg, --md and --full (every file opened 'x'), and the board lines with --board.

## 3. What each metric is, for (h)

As V5 part 3, and two more (O3 A):
- A copy (S_COPY): TRUTH_COPIES S20 to S55 are COIN_C2 S01 to S14 and COIN_C3 S01 to S22 read at the fire coin's minute end; IDENTITY I6 checks every copy against its source at every fire. A copy that equals its source carries no value of its own: its day figures move when the fires move from coin to coin, so it is judged by its source on the coins it read.
- A HEALTH count (S_COUNT): HEALTH counts, per input setting and coin, the minute ends with a value, zero, stale, empty by reason, and the longest gap; a count that equals the count of its input's rows is right by construction, and moves when its input moves.

## 4. The proof: job 8334 (rc 0, 963 s, CORES 2, Q_V6), the draft work_HCK2/src/day_complete_v19_d3.py 2120ff57a4989746, installed byte for byte

The test root work_HCK2/proof_r2/p (PLANTS_V1.tsv 25e91e2e40c366fa): root_c, copies of the final folders 20260720 (20260720_r4) and 20260721 (20260721_r6), every part and parts/ file; root_b, the same with 20 breaks: v18's 16 (V5 part 4, the same rows, each CAUGHT again by the same FAULT row) and 4 new. Four runs (the real final folders, root_c, root_b, and 'old': HCK's clean copies of the folders v18 judged, work_HCK/proof_r1/p/root_c, the finals 20260720_r2 and 20260721_r4), then --prove: work_HCK2/proof_r2/PROOF_V1.txt b3ba7f54f876a975, last line HCK2 PROOF PASS.

| Plant | Day, part, row | Break | Caught by (FAULT row) | Result |
|---|---|---|---|---|
| LA1 to LA4, ID1 to ID6, DW1, DW2, DT, DZ, DL, DH | as V5 part 4 | as V5 | as V5 | CAUGHT (16 of 16) |
| BK1 | 20 Jul WORDS LONGBOOK AAVE, the fire row of AAVE_1784506231 | known_at - 3,600 s | LOOKAHEAD L3 WORDS LONGBOOK AAVE: known before its newest input (WB.S18 of the fire, a count at t) by 3,600 s | CAUGHT |
| BK2 | 21 Jul WORDS STREAK AAVE, its first fire row | known_at - 691,200 s (8 days) | LOOKAHEAD L3 WORDS STREAK AAVE: known before its newest input (TRUTH_PATH S03 of ADA_1784583254, closed) | CAUGHT |
| CP1 | 21 Jul TRUTH_COPIES S46, its 66 values | x 1,000 | DAY TO DAY S_COPY TRUTH_COPIES S46 (and IDENTITY I6 S46: 66 of 66 values break it) | CAUGHT |
| HC1 | 21 Jul HEALTH C3.S01.zero BTC, the 23:59 row | + 500 | DAY TO DAY S_COUNT HEALTH C3.S01.zero BTC: HEALTH wrote 10 and 515, its input counts 10 and 15 | CAUGHT |

- Every caught row is absent from the real days. The broken run's other new FAULT rows are the plants' own effects, each named in PROOF_V1.txt: v17's STAMPS B1 on LA1, LA2, LA3; IDENTITY I1 A1_SHORT_NEST SOL on 21 Jul (DW2); IDENTITY I6 TRUTH_COPIES S46 on 21 Jul (CP1).
- The clean copy equals the real days row for row: 349, 564 and 1,316,038 rows, 0 differ.
- v19 keeps every verdict of v18 but the BOOK rows (O1 A) and the copies and HEALTH counts (O3 A). 'old' against v18's registers of the same folders (work_HCK/final_r2/reg): per day 343 of 347 and 558 of 562 v18 rows as written; the 4 others a day are v18's L4 (the BOOK look-ahead of WORDS 6, a FAULT by edition) and its LOOKAHEAD SUMMARY, now measured: 744 and 798 L3 FAULT rows, all on the 13 BOOK families (the BOOK check: 3,807 and 3,297 look-ahead rows); 0 v18 L3 FAULT rows lost; 0 other differences. The pair: 1,315,029 of v18's 1,315,766 rows as written (7,131 of them equal but for the card edition v17 names: CARD_LEVELS_V10 to V11, CARD_TRUTH_PATH_V3 to V4, installed after v18's run); 736 judged through their source: S_COUNT 720 NOTE, 2 FAULT; S_COPY 6 NOTE, 8 FAULT; and the DAY TO DAY SUMMARY (1,305 to 579 FAULT); 0 v18 rows not found; 0 v19 rows unmatched; the day-to-day table equal (1baedc6e30209cee).
- The first proof (job 8317, draft d2 ff48482cbe993300, 882 s) failed on 2 rows only: v17's R1 NOTE rows of TRUTH_PATH S06 named CARD_TRUTH_PATH_V4.md where v18's run named V3 (the same verdict and words). d3 changes the proof's comparison only (card editions compared as V*); job 8334 proved d3.

## 5. The final pair 20 and 21 Jul with NAUTILUS: code/day_complete_v19.py 2120ff57a4989746

The folders: volat_l0b/20260720 (20260720_r4) and volat_l0b/20260721 (20260721_r6), r3 and r5 plus the NAUTILUS part (NAU's jobs 8340 and 8343; registers/FINAL_DAYS_LOG.tsv 12:02:03Z and 12:04:22Z, SEAL OK), 59 parts a day, 61,989,566 and 61,910,289 rows, every part read. v19's run: job 8334's real run (2 workers) and job 8355 (the installed file, 2 workers; part 6). The registers: work_HCK2/proof_r2/real/reg/DAY_COMPLETE_20260720_V1.tsv cc78e5f482749a6a, DAY_COMPLETE_20260721_V1.tsv 50ba80992f1fe736, DAY_COMPLETE_20260720_20260721_V1.tsv 8408cd06a3f51ebd (every fault with its row); the report md/DAY_COMPLETE_20260720_20260721_V1.md bdaf489379a47dc0; the table full/DAY_TO_DAY_20260720_20260721_V1.tsv.gz 4d43db26e7355654. v18 on the same folders (job 8342, rc 0, 232 s, the owner's sign-off check: work_HCK2/signoff_v18_r2/reg, DAY_COMPLETE_20260720_V1.tsv ef3305caa23a5187, _20260721_V1.tsv db301047167ce0a5, the pair c95ffe5d1971e62a) gives the same verdicts but LOOKAHEAD WAIT (it reads WORDS 6 only) and DAY TO DAY 1,360; its table is the same file (4d43db26e7355654).

| Check | 20 Jul (r4) | 21 Jul (r6) |
|---|---|---|
| COVERAGE, STAMPS, STREAMS | PASS 0 | PASS 0 |
| LOOKAHEAD | PASS 0 | PASS 0 |
| IDENTITY | PASS 0 | PASS 0 |
| MIDNIGHT (the pair) | FAIL 2 (NAUTILUS S09, S55) | |
| DAY TO DAY (the pair) | 634 to the review, never blocking (v18: 1,360) | |
| SEAL (the six blocking checks) | FAIL: MIDNIGHT | |

- LOOKAHEAD: PART W on WORDS edition 7 (prod_WORDS_v7.py 93ed817a926c1e12): 168,775 and 164,980 rows, 0 known before their newest input; undecided 1,244 and 1,228 (the L3 NOTE); no input 24,185 and 23,660; inputs unresolved 0 and 24; errors 0. THE BOOK CHECK: 11,385 and 9,900 rows on 99 names, 0 look-ahead, 44 and 0 undecided. Outside WORDS: 0 known after its moment outside the ruled TRUTH_PATH points (304,464 and 241,750 points at exactly e + W, in 920 and 800 path groups, as V5), 0 without known_at; NAUTILUS (new): 6,048,000 rows a day, 0 known after as_of, 0 without known_at.
- MIDNIGHT, 2 FAULT, both NAUTILUS (M4, rows 4231 and 4254 of v18's pair register). S09 (vwap) JUMP on 48 of 50 coins: its two sums restart at 00:00 by its card (CARD_NAUTILUS_V2.md 8b2f744bd2acc510 line 52, rule 7, line 265): not a data fault; registers/DAY_COMPLETE_MIDNIGHT_CARDS_V3.tsv ebaa8a53debd6b3d has no row for it (NAUTILUS is new), so the check counts it. S55 JUMP on 28 of 50 coins: a producer fault. S55 is the sum of S54 over the last 1,440 candles (line 98); the chain starts at 00:00 of D-1 (rule 13) and S54 needs 20 candles (line 97), so at 00:00 of D the window's first 18 minute ends (00:01 to 00:18 of D-1) hold S54 empty WARMUP and add nothing. Measured on AAVE: 21 Jul 00:00 written -16.8266, the value continued from 20 Jul's S54 and S55 (r4) -0.3269; the gap -16.4997 is minus 20 Jul's S54 sum over 00:01 to 00:18 (16.4919), the rest 0.008 from S54's EMA start. Every coin and every day carries it on its first 18 minute ends (20 Jul too, its window reaching 19 Jul's first minutes); the check flags the 28 coins whose gap beats every step beside it. No other NAUTILUS name jumps on more than 7 of 50 coins.
- DAY TO DAY, 634 to the review: v18's 1,360 less 726 judged through their source as NOTE (S_COUNT 720, S_COPY 6). Left: H_NONE 480, series with no earlier pair (SHAPE_BURST 302, SHAPE_TURN 79, NAUTILUS 55, SHAPE_SLOPE 22, Y1 1, Y2 1, and 20 rows of the coins on the roster only from 20 Jul: COIN_C2 11, D1 3, C2 2, D4 2, D2 1, D3 1); H_MAX 137 and Z_MAX 7 (as V5); S_COPY 8 FAULT (TRUTH_COPIES S20, S26, S32, S33 and their any_coin_off variants: equal to their source on both days by I6, the source holding a DAY TO DAY fault on a coin they read: COIN_C2 S01 ARB, DOT; S07 INJ; S13 and S14 ONDO); S_COUNT 2 FAULT (HEALTH E2.S06.zero and zero_share PENGU: equal to their input's count, 1 and 23, the input E2 S06 PENGU holding a DAY TO DAY fault).

## 6. The command after every seal (for BLD)

For a day D whose final folder volat_l0b/<D> is sealed, with the day before it, D-1, final: one runner job in Q_JUDGE, '# CORES 2', '# MEM_MB 7930' (job 8355's peak 7,204 MB, board/PEAKS_20261006.tsv, plus 10 percent), declared minutes 8 (job 8355: 222 s, 2.1 cores), every tool checked by its sha16 first:

    C=${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/testbed/value_audit/code
    G=${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/testbed/value_audit/registers
    ck $C/day_complete_v19.py 2120ff57a4989746; ck $C/day_complete_v17.py a3477c2b73d96237; ck $C/lah_lookahead_v2.py 4e9db102c2a5130c
    ck $C/prod_reader_fire_list_v1.py bd163d9fe632c1b3; ck ${DATA_DRIVE}/judge_scratch/work_D2D/d2d_rows_v1.py 5db00e455a9f7de7
    ck $G/METRIC_CLOCK_FIFTHS_V2.tsv f0d591017d6df718
    O=${DATA_DRIVE}/judge_scratch/work_BLD/xday19; mkdir -p $O/cache $O/reg $O/md $O/full
    export VOLAT_PACKS=${DATA_DRIVE}/judge_scratch/packs_l0b; cd $C
    $PY day_complete_v19.py <D-1> <D> --workers 2 --history ${DATA_DRIVE}/judge_scratch/work_D2D,${DATA_DRIVE}/judge_scratch/work_HCK2/final19_r1/full,$O/full --cache $O/cache --reg $O/reg --md $O/md --full $O/full --board ${DATA_DRIVE}/judge_scratch/hb/BLD.txt --label "after the seal of <D> (job $J)"

- It reads the two final folders, the newest reasons and midnight cards registers (as v17; their names and sha16s in each register's header) and, for PART W, the WORDS keeps of the days (work_WRD/keeps). It writes into $O only: each pair's registers (about 190 MB) and report, its day-to-day table into $O/full (where the next pair reads it as history), the scans into $O/cache (about 0.65 GB a day, keyed by each part file's sha16, so a day is scanned once for its two pairs and a rebuilt day is scanned again); and 8 lines into hb/BLD.txt: 'XDAY FINAL <check> PASS|FAIL|WAIT' for COVERAGE, STAMPS, MIDNIGHT, STREAMS, LOOKAHEAD, IDENTITY, 'XDAY FINAL DAY TO DAY REVIEW: <n> FAULT' (never blocks, O2 A), and 'XDAY FINAL SEAL PASS|FAIL|WAIT' (the six blocking checks on both days).
- The day is complete when the SEAL line reads PASS. On a new day: LOOKAHEAD reads WAIT until the day's build has written its WORDS keeps FS, TP and C1F (ruled 12:08:28Z); the history: work_D2D holds the 14 pairs 6 to 20 Jul, work_HCK2/final19_r1/full the pair 20 to 21 Jul on the finals with NAUTILUS (4d43db26e7355654; DSK keeps it), $O/full each later pair; a series with no earlier pair (a new coin, or NAUTILUS before 21 to 22 Jul) keeps today's rule. If NAUTILUS is rebuilt on 20 and 21 Jul (O6 A), the pair 20 to 21 Jul is run again and its new table replaces final19_r1/full in --history.

## 7. Limits, gaps and the open points (the recommended choice first)

- O5, NAUTILUS S09 at midnight (not a data fault): A: a new registers/DAY_COMPLETE_MIDNIGHT_CARDS_V4.tsv = V3 ebaa8a53debd6b3d plus one row (NAUTILUS, S09, RESTART,JUMP, CARD_NAUTILUS_V2.md, line 265, rule 7 quoted word for word); v17's rule then marks it BY_CARD NOTE and MIDNIGHT holds S55 only. B: leave it, MIDNIGHT FAILs every pair on it.
- O6, NAUTILUS S55 (a producer fault, part 5): A: NAU's next edition starts the chain at 00:00 of D-2 (S54 warm over all of S55's window; the cost one more day of candles), card V3, NAUTILUS rebuilt on 20 and 21 Jul, then v19 again on the new finals; the 20 to 21 Jul table then comes from that run. B: S55 empty WARMUP on the first 18 minute ends of each day (a hole, no wrong value; the small EMA bias after it stays). C: sign off with the fault named. A is the only one that makes every value right.
- G1, the WORDS keeps on the new days (ruled, FOR HCK2 12:08:28Z): FS, TP and C1F of each new day are written by that day's build before its after-seal check; until a day has them, PART W is NOT RUN and its LOOKAHEAD reads WAIT, not a FAULT (lah_lookahead_v2.py lines 197, 205, 242, 247).
- G2, 'inputs unresolved' rows: PART W counts rows whose every input is unresolved (24 on 21 Jul: clocks after 24:00 read from the keeps of 22 Jul) on its NOTE; they are neither clean nor look-ahead.
- G3, undecided rows: PART W leaves 1,244 and 1,228 WORDS rows undecided on 20 and 21 Jul (the L3 NOTE), 44 of 20 Jul's in the BOOK families; LAH decided 1,200 and 1,228 such rows by hand on the old finals; the 44 BOOK rows have no hand decision yet.
- G4, the peaks: the sampler of board/PEAKS_2026100*.tsv has no rows for lanes Q_V4 to Q_V7; a job's peak is measured only in the other lanes (job 8355 ran in Q_JUDGE for that).
- G5, the fifths: the owner's spot check (11:3xZ, work_JUDGE/FIFTHS_HEALTH_PROBE_V1.txt 5948a9da3a6b84d2) found the fifths broken on some metrics; a daily fifths health part comes after the metric registry lane MRG; nothing is built for it here until the JUDGE's line.
- The rules of each card on the rows come with board goal 4, not here; outside WORDS the newest input of a value is not re-read from its streams (each producer's T3 and T4); (h) judges again only v17's rule-D faults, v17's NOTEs stand as written.
- S_COPY reads the source on every coin the copy read on either day: one source coin at fault makes the copy a FAULT (named), as W does with a window sum's base.
