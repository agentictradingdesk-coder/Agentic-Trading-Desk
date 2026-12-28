# CARD_DAY_COMPLETE_V5: the checks that say a built day is complete (HCK for the JUDGE, 6 Oct 2026, PAPER F258; board item 2c of PLAN_v51 b9c8e485a66a1316)

The tool: code/day_complete_v18.py e68a6b03e133aedb = code/day_complete_v17.py a3477c2b73d96237 imported whole (checked by its sha16) with three checks added: (f) LOOKAHEAD, (g) IDENTITY, (h) DAY TO DAY by the ruled rules. Every check of CARD_DAY_COMPLETE_V4.md 532d2f9ef27d0f8c ((a) COVERAGE, (b) STAMPS, (c) MIDNIGHT, (d) DAY TO DAY, (e) STREAMS) and v11 to v17's changes stay as written; (h) only judges again the rule-D faults of (d). Nothing is fixed by the tool: every fault is named with its rows. The full rules are the tool's docstring.

    python3 day_complete_v18.py <D-1> <D> --history <dirs> --workers 8 [--board <heartbeat>]    (the check after a seal; a runner job: about 3 min, peak 8,655 MB)
    python3 day_complete_v18.py --plant --work W <F1> <F2>                                    (the proof's test root)
    python3 day_complete_v18.py --prove --work W --v17reg DIR --v17full FILE                   (the proof)

## 1. The checks, each with its source

| Check | Rule | A FAULT when | Source |
|---|---|---|---|
| (a) to (e) | as V4 | as V4 | CARD_DAY_COMPLETE_V4.md part 1; v11 to v17 in the tool's docstring |
| (f) LOOKAHEAD | L1 | a row known after its own moment (known_at after as_of). A TRUTH_PATH path point (S02 to S05) known at exactly e + W is the ruled exception: a NOTE | OWNER_RULINGS_20261006_MORNING_V1.md eba975b8541b1a16 ruling 4; CARD_TRUTH_PATH_V3.md rule 14 (line 110), ruling 16; LOOKAHEAD_CENSUS_20260720_21_V1.md 50413aefa5dee1ce line 117 (F2) |
| (f) | L2 | a row without known_at | ruling 4: its inputs cannot be compared with it |
| (f) | L3 | a WORDS row known before its newest input (LAH's PART W joins each row to the rows its numbers or rule text name); a census error. Undecided rows: a NOTE with their count | ruling 4; census part 1 (steps 2 and 3) and part 3.3 |
| (f) | L4 | a WORDS part of prod_WORDS_v6.py 8f13667fee772831: its BOOK families' known look-ahead (until edition 7) | census part 3.2 and fix F1 (line 116) |
| (f) | L5 | never: fire rows known before their own as_of are counted on the part's NOTE | census line 121 (O1 A: a reader uses a value at T only when both as_of and known_at are at or before T) |
| (g) IDENTITY | I1 | A1: S01 <= S03 <= S05, S02 <= S04 <= S06, S10 <= S08, S11 <= S09, S05 = S08, S06 = S09 broken | SETTINGS_A1_V3; DAY_TO_DAY_REVIEW_20260721_V1.md 0e8ea0ab577e7fd0 section 1 |
| (g) | I2 | A6: the windows of 1, 2, 3, 5 percent do not nest | CARD_A6_V3.md rule 10 (line 134) |
| (g) | I3 | COIN_C1B: the dials 0.5, 1, 2, 3 do not nest | CARD_COIN_C1B_V3.md rules 1 to 4 (settings lines 45 to 48) |
| (g) | I4 | A5 S01, S02, S08, S10 differ from their recompute from A1 and B1 (beyond the rounding of whole dollars) | SETTINGS_A5_V2; CARD_A5_V3 rules 3, 7 |
| (g) | I5 | COIN_C2 S01 differs from A1 S08 | SETTINGS_COIN_C2_V1 ('A1's S08 of the coin, passed through') |
| (g) | I6 | a TRUTH_COPIES copy (S20 to S33 of COIN_C2 S01 to S14, S34 to S55 of COIN_C3 S01 to S22) differs from its source at the fire coin's minute end | CARD_TRUTH_COPIES_V7.md line 48, rules 7, 8 |
| (h) DAY TO DAY | W | A1 S01 to S07 (a window sum): its base on the coin (S08 or S09) holds a DAY TO DAY fault; else a NOTE | DAY_TO_DAY_REVIEW section 7 choice 3 (ruled YES); DAY_COMPLETE_BASES_V2.tsv rows 1, 2 |
| (h) | T | a TRUTH_NET plan (two-valued outcome): its share of fires at the take +X or at the stop -Y moved more than 10 times; never its median. A plan v17 did not flag is checked too | choice 4 (ruled YES); CARD_TRUTH_NET_V2.md settings lines 34 to 113, rules 4 to 6 (lines 145 to 147) |
| (h) | Z | a rate near 0 (unit rate or funding rate: E1 S01, S05, S06, S09 and their variants): judged by its change in points, never its ratio. A NOTE when EXTCHECK found the setting equal on the coin at every settle on both days; else a FAULT only when the change in points is larger than every earlier one of the series | the JUDGE's worked example with the owner (E1 S09); METRIC_CLOCK_FIFTHS_V2.tsv f0d591017d6df718, unit column; the newest EXTERNAL_CHECK_<D>_V<n>.tsv |
| (h) | L | an A6 window (a ladder around the price): a NOTE when the coin's price (C13 S01) moved by its window's width or more (the change between the two days' medians, or either day's range, over its low); else the history rule | the JUDGE's worked example with the owner (A6); CARD_A6_V3.md lines 46 to 61 and 70 to 93 (the windows), rule 1 (line 125: p the minute's last trade), rule 10 (line 134) |
| (h) | H | every other move: larger than every earlier move of the same series, and the series never crossed 0 (a zero switch or a sign change); a series without history keeps today's rule | choice 2 (ruled YES); the earlier moves from the checker's own tables (--history), the same moves as DAY_TO_DAY_NORMS_20260706_20260721_V1.tsv 0e976f6cbf8744a4 |

The rule names in the registers: L0 to L4 (L0 the census of a part, a NOTE), I0 to I6 (I0 a part not built), W_BASE, T2, Z_OUT, Z_NORM, Z_MAX, Z_NONE, L_PRICE, H_ZERO, H_NORM, H_MAX, H_NONE. A rule (h) row keeps v17's words after ' || v17: '. The rows v17 explained (NOTE) and its EMPTY ALL DAY and CONSTANT ALL DAY faults (W aside) are kept as v17 wrote them.

## 2. What it reads (the tools and the purpose register checked by their sha16, another file stops the run; the rest named in the registers' header)

- code/day_complete_v17.py a3477c2b73d96237 (every check of V4), and what v17 reads: the final folders volat_l0b/<D>, the catalogue, the roster, the fire lists (code/prod_reader_fire_list_v1.py bd163d9fe632c1b3), the cards, the reasons register (the newest; the proof and the final pair pin DAY_COMPLETE_REASONS_V10.tsv 24b967149cd7ed83), the midnight cards, the bases (DAY_COMPLETE_BASES_V2.tsv), EXTCHECK's summaries and holes, the trades fill register.
- (f) ${DATA_DRIVE}/judge_scratch/work_LAH/lah_lookahead_v1.py 8b261e787f00ce06, as a module (the root and the days set on it, nothing edited): PART C on every part of each day, PART W on the pair (it reads SETTINGS_WORDS_V6, the E1 label tables and the WORDS keeps of work_WRD); LAH's BOOK rows of 20 and 21 Jul: work_LAH/out_WORDS_BOOK/BOOK2_LOOKAHEAD_ROWS_20260720.tsv 005accefd04a95ee and _20260721.tsv 5d4f9add7e469761.
- (g) ${DATA_DRIVE}/judge_scratch/work_D2D/d2d_rows_v1.py 5db00e455a9f7de7, as a module: its scan, a1_check, nest_check, a5_check, c2_check and copy_check.
- (h) registers/METRIC_CLOCK_FIFTHS_V2.tsv f0d591017d6df718 (the purpose register: its unit column gives the rates); the newest card of TRUTH_NET (CARD_TRUTH_NET_V2.md 6a81c6e1e55f89f5: the plans' +X and -Y) and of A6 (CARD_A6_V3.md 360c937339458727: the windows); the newest EXTERNAL_CHECK_<D>_V<n>.tsv of each day (20 Jul V3, 21 Jul V6: EXTCHECK per coin); the day-to-day tables of the earlier pairs given by --history (one per pair; for 20 and 21 Jul the 14 tables of work_D2D/P_*/, sha16 in work_D2D/HISTORY_TABLES.txt, each named with its sha16 in the registers' header).
- It writes only into --cache, --reg, --md and --full (every file opened 'x', the next free _r<n>), and the board lines with --board.

## 3. What each metric is, for (h)

- A window sum (W): A1 S01 to S07, the 5, 30 and 60 s sums at the minute end and the largest 30 s sum of the last 600 s: read at minute ends they see only the last seconds of each minute, so their own day range swings with where a liquidation falls; their base S08 (long) or S09 (short), the 60 s sum at the minute end, is checked against the raw files by EXTCHECK.
- A two-valued outcome (T): a TRUTH_NET plan's net is +X (the take came first), -Y (the stop came first) or the close at W: its day median jumps between the two with a few fires; the shares at +X and -Y say what the plan did.
- A rate near 0 (Z): a funding rate is a few millionths to ten thousandths; a ratio of two such values says nothing; the change in points (and the outside check of the applied rate at every settle) does.
- A ladder around the price (L): A6's windows hold the levels within x percent below (long) or above (short) the minute's price; when the price moves by more than x percent the window holds other levels, so its dollars may move by any amount.
- Every other metric (H): judged against its own history: the largest move of the same producer, name and coin on the earlier pairs.

## 4. The proof: job 7797 (rc 0, 698 s, peak 8,655 MB), the draft work_HCK/src/day_complete_v18_d1.py e68a6b03e133aedb, installed byte for byte

The test root work_HCK/proof_r1/p (PLANTS_V1.tsv 52437edc55a62e73): root_c, copies of the final folders 20260720 (20260720_r2) and 20260721 (20260721_r4), every part and parts/ file (by_coin left out: no check reads it); root_b, the same with one break per new check. Three runs (the real final folders, root_c, root_b), then --prove: work_HCK/proof_r1/PROOF_V1.txt 145b755190ba22f5, last line HCK PROOF PASS.

| Plant | Day, part, row | Break | Caught by (FAULT row) | Result |
|---|---|---|---|---|
| LA1 | 20 Jul Z1 S01 MARKET 10:00 | known_at + 60 s | LOOKAHEAD L1 Z1 S01 (and v17's STAMPS B1) | CAUGHT |
| LA2 | 20 Jul Z1 S02 MARKET 10:00 | known_at emptied | LOOKAHEAD L2 Z1 S02 (and B1) | CAUGHT |
| LA3 | 20 Jul TRUTH_PATH S04, AAVE's first path point | known_at e + W + 1 s | LOOKAHEAD L1 TRUTH_PATH S04 (1 point not at e + W) (and B1) | CAUGHT |
| LA4 | 20 Jul WORDS FUEL MARKET 10:00 | known_at - 3,600 s | LOOKAHEAD L3 WORDS FUEL: known before its newest input (A1 S12 at 10:00) by 3,600 s | CAUGHT |
| ID1 | 20 Jul A1 S05 BTC 10:00 | + 1 | IDENTITY I1 A1_S05_EQ_S08 BTC, 1 of 1,440 | CAUGHT |
| ID2 | 20 Jul A6 S01 ETH, first non-zero from 10:00 | x 1,000 | IDENTITY I2 A6 S01<=S03<=S05<=S07 ETH | CAUGHT |
| ID3 | 20 Jul COIN_C1B S01 SOL, the same | x 1,000 | IDENTITY I3 COIN_C1B S01<=S02<=S03<=S04 SOL | CAUGHT |
| ID4 | 20 Jul A5 S01 XRP, the same | x 2 | IDENTITY I4 A5 S01 XRP | CAUGHT |
| ID5 | 20 Jul COIN_C2 S01 DOGE 10:00 | + 1 | IDENTITY I5 COIN_C2 S01 DOGE | CAUGHT |
| ID6 | 20 Jul TRUTH_COPIES S20, first value | + 1 | IDENTITY I6 TRUTH_COPIES S20, 1 of 59 | CAUGHT |
| DW1, DW2 | 21 Jul A1 SOL: S09 emptied all day (PLANTED_EMPTY), S04 x 1,000 | the base at fault, the window sum moved | DAY TO DAY D A1 S09 SOL (EMPTY ALL DAY) and W_BASE A1 S04 SOL FAULT | CAUGHT |
| DT | 21 Jul TRUTH_NET S34, every +1 but the first set to -0.75 | the take share 0.4522 on 20 Jul, 0.0104 on 21 Jul (0.3958 real) | DAY TO DAY T2 TRUTH_NET S34 SHARE_TAKE_DOWN | CAUGHT |
| DZ | 21 Jul E1 S09.in_force_at_settle_off ETH | x 100 | DAY TO DAY Z_MAX (the change in points 0.00352924 of the median, the largest before 0.00004063) | CAUGHT |
| DL | 21 Jul A6 S07 BTC (the 5 percent window) | x 100 | DAY TO DAY H_MAX: the price moved 3.20 percent, under the window | CAUGHT |
| DH | 21 Jul C4 S08 BTC | x 1,000 | DAY TO DAY H_MAX: 974.7 times against 1.60 before | CAUGHT |

- Every caught row is absent from the real days. The broken run's other new FAULT rows are the plants' own effects, each named in PROOF_V1.txt: v17's STAMPS B1 on LA1, LA2, LA3; IDENTITY I1 A1_SHORT_NEST SOL on 21 Jul (40 values: DW2's S04 above S06).
- The clean copy equals the real days row for row: 347, 562 and 1,315,766 rows, 0 differ.
- v18 equals v17 on every verdict v17 gives (job 7236, LV10's run of v17 on the same final pair with the same reasons register): per day every v17 row as written (277 and 492), v18 adds only its LOOKAHEAD, IDENTITY and their 2 SUMMARY rows; the pair: 1,313,888 of v17's 1,315,766 rows as written, the other 1,878 are v17's 1,877 rule-D FAULTs, each judged again by (h) with v17's words kept, and the DAY TO DAY SUMMARY row (1,877 to 1,305 FAULT); 0 v17 rows not found; the day-to-day table equal (1baedc6e30209cee).

## 5. The final pair 20 and 21 Jul: code/day_complete_v18.py e68a6b03e133aedb

Job 7868 (rc 0, 113 s, 7.9 cores, peak 9,432 MB, 8 workers) and job 8275 (rc 0, 180 s, 2.0 cores, peak 6,613 MB, 2 workers): the same rows. The folders: volat_l0b/20260720 (20260720_r2) and volat_l0b/20260721 (20260721_r4), every part read. The registers: work_HCK/final_r1/reg/DAY_COMPLETE_20260720_V1.tsv fa4ffaf1dbf60f2f, DAY_COMPLETE_20260721_V1.tsv 857c60adb9f88fcf, DAY_COMPLETE_20260720_20260721_V1.tsv 3e064878a0da0eba (every fault with its row); the report md/DAY_COMPLETE_20260720_20260721_V1.md f68135193eb09295; the table full/DAY_TO_DAY_20260720_20260721_V1.tsv.gz 1baedc6e30209cee (the history of the pairs after it). They equal the proof's real run, but for 26 R1 NOTE rows that name CARD_WORDS_V8.md (WRD7's card, installed between the two runs) in place of V7.

| Check | 20 Jul | 21 Jul |
|---|---|---|
| COVERAGE, STAMPS, STREAMS | PASS 0 | PASS 0 |
| LOOKAHEAD | FAIL 1 (L4) | FAIL 1 (L4) |
| IDENTITY | PASS 0 | PASS 0 |
| MIDNIGHT (the pair) | PASS 0 | |
| DAY TO DAY (the pair) | FAIL 1,305 (v17: 1,877) | |

- LOOKAHEAD: every row of the 58 producers (55,941,566 and 55,862,289): 0 known after its moment outside the ruled TRUTH_PATH points (304,464 and 241,750 points, at exactly e + W in 920 and 800 path groups), 0 without known_at. WORDS PART W (prod_WORDS_v6): 168,775 and 164,980 rows, 0 known before their newest input, 1,200 and 1,228 undecided (LAH decided them by hand), 0 errors: LAH's census numbers exactly. The one FAULT a day is L4: edition 6's BOOK look-ahead, 6,543 and 5,645 rows measured by LAH. The fix, WORDS edition 7 (WRD7, board item 1a), is not in these final folders yet.
- IDENTITY: 0 values break one: I1 742,976 values, I2 576,000, I3 575,056, I4 297,322, I5 144,000 (D2D's counts exactly), I6 4,500 (every copy name; D2D checked 1,750 of the flagged ones).
- DAY TO DAY: v17's 1,877 FAULT judged again: 572 NOTE (H_ZERO 377, H_NORM 106, W_BASE 41, L_PRICE 35, Z_OUT 5, Z_NORM 4, T2 4) and 1,305 FAULT:
  - H_NONE 1,161, series with no earlier pair in the tables: the producers built only on 20 and 21 Jul (HEALTH 722, SHAPE_BURST 302, SHAPE_TURN 79, SHAPE_SLOPE 22, TRUTH_COPIES 14, Y1 1, Y2 1) and coins on the roster only from 20 Jul (AERO, CRV, DASH, ETC) with 2 GRAM variants (20 rows of COIN_C2, C2, D1 to D4).
  - H_MAX 137, larger than every earlier move of its series, which never crossed 0: COIN_C2 47, COIN_C1B 40, D3 10, D4 10, A6 8 (S22 to S24, not windows), B1 7, E2 6, A5 3, A7 2, A1 1, B3 1, C3 1, D2 1.
  - Z_MAX 7, E1 rates no outside check covers, whose change in points is the largest of their series: S01 and its 2 variants on XLM (0.0145 percentage points), S09.in_force_at_settle_off on BNB, DOGE, DOT, WLD (0.0091 to 0.0477 percentage points).

## 6. The command after every seal (for BLD)

For a day D whose final folder volat_l0b/<D> is sealed, with the day before it, D-1, final: one runner job in Q_JUDGE, '# CORES 2', '# MEM_MB 7300' (job 8275's peak 6,613 MB plus 10 percent), declared minutes 6, every tool checked by its sha16 first:

    C=${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/testbed/value_audit/code
    G=${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/testbed/value_audit/registers
    ck $C/day_complete_v18.py e68a6b03e133aedb; ck $C/day_complete_v17.py a3477c2b73d96237; ck $C/prod_reader_fire_list_v1.py bd163d9fe632c1b3
    ck ${DATA_DRIVE}/judge_scratch/work_LAH/lah_lookahead_v1.py 8b261e787f00ce06; ck ${DATA_DRIVE}/judge_scratch/work_D2D/d2d_rows_v1.py 5db00e455a9f7de7
    ck $G/METRIC_CLOCK_FIFTHS_V2.tsv f0d591017d6df718
    O=${DATA_DRIVE}/judge_scratch/work_BLD/xday; mkdir -p $O/cache $O/reg $O/md $O/full
    export VOLAT_PACKS=${DATA_DRIVE}/judge_scratch/packs_l0b; cd $C
    $PY day_complete_v18.py <D-1> <D> --workers 2 --history ${DATA_DRIVE}/judge_scratch/work_D2D,${DATA_DRIVE}/judge_scratch/work_HCK/final_r1/full,$O/full --cache $O/cache --reg $O/reg --md $O/md --full $O/full --board ${DATA_DRIVE}/judge_scratch/hb/BLD.txt --label "after the seal of <D> (job $J)"

- It reads the two final folders and the newest reasons register (as v17); it writes into $O only (each pair's registers and report; its day-to-day table into $O/full, where the next pair reads it as history) and 7 lines into hb/BLD.txt: 'XDAY FINAL <check> PASS|FAIL|WAIT', for COVERAGE, STAMPS, MIDNIGHT, DAY TO DAY, STREAMS, LOOKAHEAD, IDENTITY.
- The pair is complete when the 7 lines read PASS. Today, on a new day: LOOKAHEAD reads WAIT, since PART W and the BOOK check of WORDS edition 7 need lah_lookahead_v2 (part 7, O1); DAY TO DAY judges each series against the pairs before it in the tables, so a series with no earlier pair (a new coin) keeps today's rule, and a series with one earlier pair (the producers built only from 20 Jul) is judged against that one move.

## 7. Limits, and the open points (the recommended choice first)

- O1, the look-ahead base: code/lah_lookahead_v2.py 4e9db102c2a5130c (WRD7: --root, --days, the BOOK check) landed at 09:26:57Z, after v18 was built on v1 (FOR HCK 07:26:43Z). A: day_complete_v19 = v18 with v2 as its look-ahead module (the BOOK rows measured on every day, PART W on any pair whose keeps exist; L4's rule by edition dropped), proven as job 7797 was. B: keep v18; LOOKAHEAD then stays WAIT on every new day.
- O2, what blocks a seal: A: COVERAGE, STAMPS, STREAMS, LOOKAHEAD, IDENTITY and MIDNIGHT block at any FAULT; DAY TO DAY faults go to the review and do not block (on 20 and 21 Jul, 1,161 of its 1,305 are series with no history at all). B: DAY TO DAY blocks too.
- O3, copies and counts: A: judge a copy (TRUTH_COPIES) and HEALTH's counts through their source, as the window sums through their base, when the identity holds (D2D measured both equal: the copies at every fire, HEALTH on 1,444 of 1,444 day values): 14 and 722 of the 1,305 would be judged by their sources; a next edition. B: keep the history rule for them.
- O4, rates no outside check covers (Z_MAX, 7 rows at 0.0091 to 0.0477 percentage points): A: keep the history rule and ask EXTCHECK to check E1 S01 at every settle as it checks S09. B: a floor in points (the owner's number).
- Limits: every rule of every card on the rows comes with board goal 4, not here; outside WORDS the newest input of a value is not re-read from its streams (each producer's T3 and T4); (h) judges again only v17's rule-D faults, v17's NOTEs stand as written; the BOOK counts of edition 6 are LAH's measured rows, not measured again by v18.
