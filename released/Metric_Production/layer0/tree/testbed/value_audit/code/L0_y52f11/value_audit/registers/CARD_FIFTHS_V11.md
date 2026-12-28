# FIFTHS: the card (edition 11)

**Register edition 11** (BED for the JUDGE, 8 Oct 2026, PAPER F258; BED 18:31:51Z). This is CARD_FIFTHS_V10.md 4fe45022de1ae18c with ONLY the code's name: FIFTHS code edition 11 is code/prod_FIFTHS_v11.py 53438c3460bcd34a, the code CARD_FIFTHS_V10 calls edition 10. BED first wrote it as prod_FIFTHS_v10.py 5fc1ff86b96290be, a name CLK's draft holds (work_CLK/speed/fif/prod_FIFTHS_v10.py 86f7527b95fe0787, never installed). Only the docstring's head differs: work_BED/bed_rename_check_v1.py f7fcc41ae43fc3cc (work_BED/rename_v1/RENAME_CHECK_V1.tsv 80d5ba9b48572c52) (ast without the docstring identical; the 2 lines that differ are docstring lines; the code prints its docstring only as its usage). Its driver: work_BED/fif11/drivers/drive_l0b_FIFTHS_v11.py d57ce8349050416e (= work_CLK/drivers/drive_l0b_FIFTHS_v9.py 728c1d80ac01d307 with only the edition: EDITION and the import; its cache work_BED/fif11/cache). CARD_FIFTHS_V10's text follows unchanged: its line L is this file's line L + 10. Read "code edition 10" there as this code, and its INSTALL PASS line (prod_FIFTHS_v10.py) as void: the line in force is the one below.

The tests are CARD_FIFTHS_V10's (jobs 10130 and 10131). Job 10131 ran edition 9's code with FIFTHS_NONEVAL naming FIFTHS_NONE_VALUE_V2.tsv, so neither name is in it; job 10130's T-CODE compared the first name's text with edition 9's, and the rename check carries it to this file.

INSTALL PASS FIFTHS prod_FIFTHS_v11.py 53438c3460bcd34a T1 PASS T2 PASS T3 PASS T4 PASS T5 PASS jobs 10130,10131

---

# FIFTHS: the card (edition 10)

**Register edition 10** (BED for the JUDGE, 8 Oct 2026, PAPER F258; the JUDGE 17:12:16Z (2) item 4). This is CARD_FIFTHS_V9.md f981b50dd1494954 with **code edition 10**: the none value of E1 S06 for E1's edition 3. Nothing else changed. CARD_FIFTHS_V9's text follows unchanged.

## 0. In short (for the owner)

E1's market funding rate, the median over the coins (E1 S06), is now Binance's rate per 8 hours (E1 edition 3), whose usual value is 0.0001. FIFTHS now reads 0.0001 as 'nothing unusual' (grade 0) for it, as it already does for each coin's own Binance rate (E1 S01 and S09). Before, it read 0.0000125, Hyperliquid's hourly default: right for the old Hyperliquid median, wrong for the Binance one.

## 3. The rule of edition 10 (amended)

6e (edition 10). The file of rule 6e is registers/FIFTHS_NONE_VALUE_V2.tsv (= V1 e70a207fe0cdad2a with one row added: E1 S06, owner *, 0.0001, setting F07). code/prod_FIFTHS_v10.py names it in its code (NONEVAL); FIFTHS_NONEVAL still names another file in a test. Every other rule of edition 9 is unchanged.

## 5. Tests of edition 10 (work_BED; jobs 10130 and 10131; nothing written into volat_l0b)

| test | file | result |
|---|---|---|
| T1 the classes | job 10130, work_BED/bed_fifths_v10_t_v1.py 4041b295307844e1 | T-CODE: edition 10's text differs from edition 9's in the docstring's head and the NONEVAL line only. T-CLASS: the 10,452 pairs of the list and the catalogue classed with V1 and with V2: one differs, (E1, S06): F03 0.0000125 by 6b with V1, F07 0.0001 by 6e with V2. |
| T2 the check bites | job 10130 | T-BITE: V1 on both sides, and the expectation fails. |
| T3 a real day | job 10131, work_BED/bed_fifths_v10_t3_v1.py 885fdfd07c70569c | 4 Aug, FIFTHS on E1, the only producer the change can reach: 700 names, 34 differ, every one of them E1.S06's, against the built volat_l0b/20260804_r5/FIFTHS.tsv.gz 7df1c3fe31d971a1. |
| T4 every row stamped | job 10131 | 15,100 rows, 0 faults. |
| T5 day() twice | job 10131 | 725f3a915064ea2e twice. |

INSTALL PASS FIFTHS prod_FIFTHS_v10.py 5fc1ff86b96290be T1 PASS T2 PASS T3 PASS T4 PASS T5 PASS jobs 10130,10131

EDITION 9, AS WRITTEN, FOLLOWS.

# FIFTHS: the card (edition 9)

Status: ADOPTED by the owner, 7 Oct 2026 09:07 Berlin ('Let's adopt the fifth changes'; hb/JUDGE.txt 07:07:54Z 'FOR CLK: THE OWNER ADOPTED the fifths changes'), with (7) fifths NO for 6 names and the C5 floor of 50 values; and 7 Oct 2026 09:49 Berlin ('I agree with your recommendations'; hb/JUDGE.txt 07:49:48Z, CHECKLIST_INDEX_20260720.md items (2) and (6)) fifths NO for 15 more names; and 7 Oct 2026 10:42 Berlin ('yes to all'; hb/JUDGE.txt 08:42:46Z, item (11)) E1 S01 and S09's none value, Binance's default funding rate; written by CLK for the JUDGE (FOR CLK 06:46:57Z, 06:56:06Z, 07:07:54Z, 07:15:28Z, 07:49:48Z, 08:42:46Z). Source: work_JUDGE/review/FIFTHS_SENSE_REPORT_20260720_V2.md (job 8733, every fifth of 20 Jul tested: 657 metrics, 15,709 (metric, owner) pairs) and CHECKLIST_TEMPLATE_V2.md. Edition 9 = edition 8 (registers/CARD_FIFTHS_V8.md, every rule kept unless named here); producer code/prod_FIFTHS_v9.py, the rule code/fifths_rule_v2.py, settings registers/SETTINGS_FIFTHS_V9.tsv, the none values by owner registers/FIFTHS_NONE_VALUE_V1.tsv, the lists registers/FIFTHS_NONE_V1.tsv (no none value) and registers/FIFTHS_NO_V1.tsv (fifths NO); LEVELS edition 13 (prod_LEVELS_v13.py, card CARD_LEVELS_V15) imports the same rule.

## 0. In short (for the owner)

1. Each sign its own fifths (the A2 ruling; report part 1). For a metric whose 14 days hold values below and above 0, a negative value is graded among the negative values, a positive one among the positive ones. A side with fewer values than the floor (min_count) or one value only uses the one scale of |v| (the fallback). FIFTHS writes '|c1-' to '|c4-' and '|c1+' to '|c4+' beside the pooled '|c1' to '|c4'.
2. The base on each metric's own clock (report part 2). A 5 s metric's scale is cut on every 5 s step of its 14 days, a 30 s metric's on every 30 s step, the others on the minute ends.
3. No none value where 0 is a real reading (report part 3; the JUDGE 06:56:06Z to 07:39:29Z, from the checklists): clocks, ages, positions, ranks, A7's open interest change, C2's count of coins moving the coin's way, positions in a range or window (C3, C9, C11), pullback and leg shares (C10), heats (COIN_C1), open interest changes (COIN_C2), wick shares (C8), and the metrics whose 'nothing happened' is an empty row. 0 is graded as the smallest size, not 'none'. 74 names (FIFTHS_NONE_V1 ac919f485af5ca18, from each producer's checklist; the list may grow before the install, each sha16 posted).
4. SLOW (report part 4): each (metric, owner) gets '|lag1' (how much each minute's value repeats the minute before, over the 14 days) and '|slow' (yes at 0.9 or more). A slow metric's fifth is a regime reading.
5. The daily check C5 (out of sample, fast metrics only): a grade at twice its share (40 percent or more) on 5 of the last 14 days, a day counting with 50 graded values or more, is a FAULT; one grade at 80 percent or more of a day (of 50 values or more) is an ALARM; SLOW metrics are not checked this way.
7. Fifths NO (F04) for 21 names (FIFTHS_NO_V1 9ca84509810e0f79): 6 that can never be graded (report part 5): A5 S05, A5 S06, C9 S26, E1 S05, Y3 S18, Y3 S19; the counters that climb through the day (owner 09:49 Berlin, item 2): C10 S06, S07, S08, S20, S21, S22, S34, S35, S36; retired or moved to a settings register (item 6): C9 S27, C4 S11, C6 S09, S10, S11, S12.
8. E1 S01 and S09 (a coin's Binance funding rate) take Binance's default rate as the none value (grade 0), as E1 S06 takes 1.25e-05 (the owner 10:42 Berlin, item 11; this answers the note for MRG in edition 8's text below): S01 (the rate per 8 h) 0.0001 on every coin; S09 (the rate of the coin's own interval) 0.0001 on the 8 h coins, 0.00005 on the 9 coins of 4 h (ENA, HYPE, LIT, ONDO, PENGU, PUMP, TAO, TRUMP, WLFI): the most frequent exact value of 6 to 20 Jul on each (S01 0.0001 on 36 of 37 coins; BNB's most frequent is 0, it takes 0.0001 as an 8 h coin). Settings F07 (0.0001) and F08 (0.00005); registers/FIFTHS_NONE_VALUE_V1.tsv names them by owner (rule 6e).
6. LEVELS edition 13 = edition 12 with only the rule's import v1 to v2 (one rule for both; v2 holds v1 unchanged, so LEVELS's rows do not change).

## 3. The rules of edition 9 (added or amended; part 3 of edition 8 otherwise)

5b. Fifths NO by list (edition 9). A name of registers/FIFTHS_NO_V1.tsv (with its variants) takes setting F04 (fifths NO, never read) whatever the list of record says.
6e. A none value by owner (edition 9, the owner 10:42 Berlin item 11). A name of registers/FIFTHS_NONE_VALUE_V1.tsv (with its variants) takes, for each owner, the none value of the owner's row there, else of the row of owner '*', and the setting of SETTINGS_FIFTHS_V9 with that none value (F07 0.0001, F08 0.00005); before rules 6a to 6c, after 6d. code/prod_FIFTHS_v9.py Rules.classify_for(P, name, owner) in summarize and in the day's rows.
6d. No none value (edition 9). A name of registers/FIFTHS_NONE_V1.tsv (with its variants: the part of the name before the first dot) takes setting F06 of SETTINGS_FIFTHS_V9: fifths YES, no none value; 0 is a size (rule 10), graded by rule 16 like any size. Rules 6a to 6c do not apply to it.
7b. The metric's own clock (edition 9, replaces edition 8's 'minute ends only'). A row of a past day enters a window when its as_of is a mark of the name's clock: clock_needed of registers/METRIC_CLOCK_FIFTHS_V2.tsv, STEP_5S every 5 s, STEP_30S every 30 s, any other the whole UTC minutes. D's own rows are graded at any as_of.
12c. Each sign its own fifths (edition 9). A (metric, owner) is signed when its window holds sizes of values below 0 and above 0. Its minus cuts are the cuts of rule 12b on the sizes of the values below 0 alone, its plus cuts on those above 0 alone; a side with fewer sizes than the floor of rule 11, or one size only, takes the pooled cuts of rule 12b (all sizes, the zeros of rule 10 among them), flag POOLED_FALLBACK. Rule 16 for a signed pair: a value below 0 against the minus cuts, above 0 against the plus cuts, 0 (when a size) against the pooled cuts; the minus kept. code/fifths_rule_v2.py cuts_signed() and grade_signed().
13b. The rows (edition 9). The 14-day window adds '|c1-' to '|c4-' and '|c1+' to '|c4+' (empty NOT_SIGNED for an unsigned pair; EMPTY_GRADE for an empty grade; flag POOLED_FALLBACK on a side that falls back), '|lag1' and '|slow' (empty NO_PAIRS when fewer than 2 pairs of consecutive minutes). The windows beside are unchanged.
19b. SLOW (edition 9). lag1 is the correlation of each minute-end value with the value of the minute before, over the window's consecutive minutes (an empty minute breaks the pair; pairs within one day). slow = yes when lag1 is 0.9 or more.
22. The rule once (edition 9): code/fifths_rule_v2.py = v1 with every function unchanged, plus cuts_signed and grade_signed; FIFTHS edition 9 and LEVELS edition 13 import it.
C5. The daily check of the fifths (edition 9, in the day check, not in FIFTHS): fifths_c5_v3 judge(): out of sample (a day's values on the cuts of the 14 days before); fast metrics only (slow no); a day counts with 50 graded values or more; FAULT when one grade holds 40 percent or more on 5 or more of the last 14 days; ALARM when one grade holds 80 percent or more of a day.

## 5. Tests of edition 9 (work_CLK/fif9; jobs 8744, 8748, 8754, 8757, 8790; nothing written into volat_l0b)

| test | file | result |
|---|---|---|
| T1 rule 12c (12 cases) | fifths_rule_v2.py | 12 of 12 PASS |
| T1 FIFTHS v9 (16 cases: own clock, sides, F06 on the real list, F04 on the real list, lag1, side rows, a signed value on its side, the none value by owner (6e) in the classes and in summarize) | fif9_t5_v5.py 7666c79c4e76a080, job 8790 (14 cases: fif9_t5_v4.py, jobs 8748, 8754, 8757) | 16 of 16 PASS |
| T2 planted breaks (12c off, 7b off, the none list empty, the no list empty, the none value table empty, lag1 sign flipped) | job 8790 | 6 of 6 caught |
| T3 20 Jul, edition 9 against the edition 8 record (volat_l0b/20260720_r6/FIFTHS.tsv.gz), the none list of 74 names (ac919f485af5ca18), the no list of 21 names (9ca84509810e0f79), the none values by owner (FIFTHS_NONE_VALUE_V1 e70a207fe0cdad2a) | job 8790, T3_FIF9_20260720_8790.tsv | 14-day cut rows c1 to c4 (78,720 in the record): 6d 6,313 of 10,932 changed; 6e (E1 S01, S09 and variants) 659 of 740 changed; 7b 7,968 of 8,356 changed; same clock 41,588 of 41,588 unchanged; 1,360 rows gone = every cut row of the F04 names, none other (C10's 9 names 148 each, 8 names 4 each; C4 S11 and C6 S09 to S12 had none). Sides: 5,855 signed (metric, owner) pairs, 9,415 unsigned, 134 without cuts; fallbacks 10 minus, 36 plus. SLOW yes 8,219, no 7,112, 73 without pairs. Grades of 20 Jul's own values at their own steps: 2,679,356 of 40.1 M changed (6d base or none 186,113 of 2.48 M; 6e base or none 134,197 of 266,400; 7b base 1,997,214 of 22.5 M; 12c side against pooled 538,209 of 17.0 M signed). Earlier runs: job 8748 (38-name none list), job 8754 (43 names, 6 no names), job 8757 (74 and 21 names, no 6e) |
| T4 every row stamped | job 8790 | 1,231,375 rows, 0 refused |
| T5 day() twice | job 8790 | 4d89ddc40879f67d twice |
| T1 C5 (6 cases, the 50-value floor among them) | fifths_c5_v3.py t1 | 6 of 6 PASS |

Open choices kept for the owner's eye: (a) the floor of a side is min_count (100 a coin); (b) 0 as a size of a signed metric is graded on the pooled cuts; (c) SLOW at lag1 0.9 over the minute ends; (d) the 50-value floor applied to the ALARM too (CLK's reading).

INSTALL PASS FIFTHS prod_FIFTHS_v9.py b4c61906c4fe1017 T1 PASS T2 PASS T3 PASS T4 PASS T5 PASS jobs 8790

EDITION 8, AS WRITTEN, FOLLOWS.

# FIFTHS: the card (edition 8, the combined edition): ruled by the owner, all 6 as recommended

Status: RULED by the owner, 6 Oct 2026 between 16:41:21Z and 16:41:51Z: 'All 6 as recommended' (hb/JUDGE.txt 16:44:10Z, 'FOR FIF: THE OWNER RULED'). The text he ruled is draft 1 (work_FIF/v8/card/CARD_FIFTHS_V8.draft1.md 1c62edbcd31b91d0, posted 16:08:22Z); this card is that text with part 4 whole (the 164 cases by id, for the checker: the new ones numbered E58 to E90; draft 1 named the first of them E58 to E58p), the lines Empty reasons and Flags in part 2, part 5's breaks named, and part 5's results. One edition, one rerun (the JUDGE 13:07:39Z): the build into the final 20 and 21 Jul comes inside their clean rebuild (choice 4), on the JUDGE's line.

Edition 8 = edition 7 (work_FIF/v7/card/CARD_FIFTHS_V7.draft1.md e50b478eadaefe59, the JUDGE's YES 12:08:28Z as the first piece; every rule kept unless this card names it) with:
- the JUDGE's scope, 13:07:39Z (hb/JUDGE.txt 'FOR FIF:'): true fifths; 0 apart; a rule per type measured from every minute of 14 days; the rule once, shared with LEVELS; tests and daily checks;
- the JUDGE, 12:08:28Z (from CLK 11:05:42Z): the window reads minute ends only.
Edition 7's piece (OPEN L, A5's forced shares) is inside it: every YES number has the none value 0 now, unless a record gives another.

## 0. In short (for the owner)

**What was wrong** (edition 6, built in 20 and 21 Jul; CARD_FIFTHS_V6.md 56d915c9cbf19b6f rules 9, 12, 16):
- 3 cuts (25, 50, 75 percent) and 0 put in grade 1: four buckets of 25 percent plus zero. Not fifths.
- 496 numbers had no none class: their zeros were sizes, so cuts sat at 0. The JUDGE's probe of 20 Jul (work_JUDGE/FIFTHS_HEALTH_PROBE_V1.txt 5948a9da3a6b84d2): 39 metrics with all three cuts 0 on some coins, 52 with q1 at 0, 46 with tied cuts.

**What changes**:
- Five grades, 20 percent each: 4 cuts at the 20, 40, 60, 80 percent points of the sizes.
- 0 is 'none' (written as grade 0): its own label, never a bucket. Every YES number has a none value: the record's, else 0.
- The sign is kept: -1 to -5 below 0.
- Equal values are never split: a value's grade is where the middle of its share falls (choice 1).
- A grade that holds no value has no cut (empty, EMPTY_GRADE). Never a cut at 0 that means nothing.
- A type per metric and coin, measured from every minute of the 14 days: CONTINUOUS, MOSTLY_ZERO, FEW_DISTINCT (the owner's 'few values'), NEVER_CHANGES, NO_VALUES; SIGNED beside.
- One shared function, code/fifths_rule_v1.py: FIFTHS and LEVELS both call it, no copy.
- The window reads minute-end rows only.

**Measured** (job 8361, the edition 8 draft, read only: every minute of the 14 days before 20 Jul and before 21 Jul, the 660 YES metrics, 51 owners; work_FIF/v8/types_detail_20260720.tsv fe3b112255d5612f, types_detail_20260721.tsv e2edeff47c5304e1, per metric types_20260720.tsv 0ee252fb90c6a15a, types_20260721.tsv a7426d0a28ccbf9a):

| per (metric, owner), 21,191 a day | 20 Jul | 21 Jul |
|---|---|---|
| CONTINUOUS | 15,681 | 15,679 |
| MOSTLY_ZERO | 1,261 | 1,267 |
| FEW_DISTINCT | 1,246 | 1,243 |
| NEVER_CHANGES | 20 | 19 |
| NO_VALUES (no number in the 14 days) | 50 | 50 |
| NOT_FILLED (the 7 new coins, rule 4c) | 2,933 | 2,933 |
| cut (the base reaches the floor) | 17,944 | 17,939 |
| equal cuts or cuts at 0 that mean nothing | 0 | 0 |
| a grade with no value (all are FEW_DISTINCT) | 1,213 | 1,209 |

- Per metric (660, its commonest type): 20 Jul CONTINUOUS 573, MOSTLY_ZERO 42, FEW_DISTINCT 40, NEVER_CHANGES 2, NO_VALUES 3; 21 Jul 573, 43, 40, 1, 3.
- SIGNED (a negative value on some owner): 246 metrics (20 Jul), 247 (21 Jul).
- 79 metrics have owners of another type than the metric's (choice 2).
- 20 to 21 Jul: 21 of 18,258 (metric, owner) changed type; 1 metric (E1 S05, NEVER_CHANGES to MOSTLY_ZERO) (choice 5).

**What it costs**: the floor of 100 (the owner's ruling 9) now counts sizes only (a zero is none): 77 more (metric, owner) without cuts than edition 6 on 20 Jul (314 against 237; edition 6 by job 7037). They are rare events per coin: 193 of the 1,261 MOSTLY_ZERO pairs (A1 S01: 37 of 43 coins have under 100 liquidation minutes in 14 days). The floor is the owner's number: not changed here.

**The choices, for the owner's ruling** (each RECOMMENDED one is what the edition 8 draft does; T1 to T5 run on it):
1. **Equal values (ties).** RECOMMENDED: a value's grade is where the middle of its share falls; equal values are never split. On continuous data it is exactly the plain fifths (20 percent each, plus or minus one value). Example: 0.5, 1 and 1.5, a third each: grades 1, 3, 5. The other way: the plain 20, 40, 60, 80 percent points with 'a value at a cut goes lower': grades 1, 2, 4; grades 3 and 5 stay empty and the biggest value can never be 5.
2. **Type per metric AND coin.** RECOMMENDED: measured and kept per (metric, coin) and per (metric, MARKET); the metric's type is its commonest; the owners of another type are listed. Why: 79 metrics mix types (A1 S02 on 20 Jul: 37 coins MOSTLY_ZERO, 6 FEW_DISTINCT: APT, ASTER, FET, HBAR, INJ, WLFI). The other way: one type per metric.
3. **MOSTLY_ZERO from half the minutes.** RECOMMENDED: none in at least half of the valued minutes of the 14 days. The grade rule is the same for every type: only the label and its daily check change. Spread on 20 Jul (18,188 pairs with a base): none under 10 percent 15,284; 10 to 50 percent 1,149; 50 to 80 percent 347; 80 percent and more 1,408. The other way: from 80 percent (288 MOSTLY_ZERO pairs of 20 Jul become CONTINUOUS).
4. **The rerun.** RECOMMENDED: 20 and 21 Jul get edition 8 only inside their clean rebuild (the owner's priority 5), not by a separate rerun before it: one new seal per day, not two. 6 to 19 Jul hold no FIFTHS part and get none (their 14 days start before 6 Jul, not built). The other way: rerun FIFTHS into the current finals now.
5. **The type in the register.** RECOMMENDED: fixed per (metric, coin) by your ruling of the draft register (work_FIF/FIFTHS_TYPES_DRAFT_V1.tsv, from job 8361; then the metric registry, lane MRG); each day the measured type is compared with it; a change raises an alarm in the day's check (TYPE_CHANGED), and the grade rule never switches by itself. Why: types are stable (21 changes of 18,258 from 20 to 21 Jul). The other way: re-measured and used as found each day.
6. **The 3 metrics with no base** (E1 S07, S07.partial_base_off, S08: every minute empty ZERO_SPREAD; volat_l0b/20260719 -> 20260719_r4 E1.tsv.gz: 1,440 of 1,440 rows, each of the three). RECOMMENDED: type NO_VALUES, 'no fifth: no base', measured again when they hold numbers. The other way: take them off the fifths list (a change of the list of record, MRG's lane).

Still open from edition 7, unchanged: OPEN M (the market floor of A5 S05 and S06, the owner's number: applied A, 2,016).

A note for MRG (not changed here): E1 S09, a coin's funding rate, has the none value 0 by rule 6c (no record gives its own), while E1 S06, the market's funding rate, has 1.25e-05 by rule 6b (E1_MEASURES_V2). The registry should rule S09's none value.

## 1. Purpose and meaning (edition 8; what is not named here is edition 7's)

**What it is.** For each fifths-YES metric of the day D and each owner (a coin or MARKET): the scale of its 14 past days (D-14 to D-1): the none value, 4 cuts and the counts. With it any value of D gets a grade: 'none', or 1 to 5 by its size, with its sign. (Edition 7: 3 cuts, and the none value as fifth 1.)

**How to read a grade.**
- 0 = none: the value is the none value (nothing happened: no liquidation, no trade, a share of 0). It is not a bucket and is not counted in the five.
- 1 to 5 = the size |v| against the 14 days' sizes: 1 the smallest fifth, 5 the biggest. A value between two past sizes takes the grade of the next past size above it; a value above every past size is 5.
- -1 to -5 = the same for a value below 0 (its size graded, the minus kept).
- empty = its reason: the value's own, or the scale's (NOT_FILLED, FEW_VALUES, ONE_VALUE).
- Each grade holds about a fifth of the 14 days' sizes. Equal sizes stay together, so a FEW_DISTINCT pair can have a grade with no size: that cut is empty (EMPTY_GRADE).

**Who reads it.** LEVELS (grades a fire's measures against its past fires, and its positions against past trades: its bases are its settings; it calls the same function, rule 22; its next edition, board l2). The UI (UI_DATA_INTERFACE_V2.md d11555ed2dc665d1 section 5 rule 16 reads q1 to q3 and class 1 as none: its next edition reads c1 to c4 and grade 0 as none; a reader of q1 to q3 finds no such row and stops, it never misreads). Layer 1 (reads the grades by name: rebuilt after this edition, LYD 14:05Z).

**The types** (rule 20; per (metric, owner); the first that holds; the grade rule is the same for every type, the type names the daily check, rule 23):

| type | test, on the 14 days' valued minutes | grades | daily check |
|---|---|---|---|
| NO_VALUES | no number at all (every row empty) | no fifth: no base | the type unchanged |
| NEVER_CHANGES | only the none value; or no none value and one size of one sign | none: FEW_VALUES (no size) or ONE_VALUE | the type unchanged |
| FEW_DISTINCT | a grade of the base holds no size (a few sizes hold the base) | one grade per size, by the middle of its share; empty grades allowed | the cuts increase; the type unchanged |
| MOSTLY_ZERO | the none value in at least half of the valued minutes | 0 apart; 1 to 5 how big when not none | each grade holds n/5 plus or minus top sizes; the type unchanged |
| CONTINUOUS | any other | the plain fifths | as MOSTLY_ZERO |
| SIGNED (beside) | a value below 0 in the base | the minus kept, -1 to -5 | none |

The owner's word 'few values' is labelled FEW_DISTINCT so it is never mistaken for the empty reason FEW_VALUES (fewer sizes than the floor).

**The settings** (registers/SETTINGS_FIFTHS_V7.tsv; draft work_FIF/v8/sb/value_audit/registers/SETTINGS_FIFTHS_V7.tsv 48aea18d7f352853): F01 none 0: every YES number unless a record gives another (659 of the 660); F03 none 1.25e-05: the market funding rate E1 S06 (rule 6b; its 0 is a size); F04 fifths NO; F05 not listed. F02 (no none class) is retired. The columns sums and shares are retired (every number has none 0 now: the 78 O15 sums and the 30 OPEN K and OPEN L shares among them); the column fires (Y3 S18, S19: O16) moves to F01. The floors are unchanged (the owner's ruling 9 and O16): 100 sizes for a coin, 2,016 for a MARKET row and beside, 100 for the MARKET rows of Y3 S18 and S19.

**The scale and the limits.** Filled by the test run (T6). The types of part 0 are the measure the owner asked for.

## 2. Inputs and outputs (edition 8)

**Inputs.** As edition 7 (rule 1: the producers with a YES name in the list of record METRIC_CLOCK_FIFTHS_V2.tsv f0d591017d6df718; D's own file and the files of D-k to D-1 in the final days; the catalogue, SETTINGS_LEVELS_V5, E1_MEASURES_V2). New: only the minute-end rows of a past day enter a window (rule 7b).

**Outputs**, per metric M and owner, as_of D 00:00, for each window (14 days the value; 7, 30, 60, 90, 200 beside, switched off, '|w<k>_off'):
- '|none' (the none value), '|c1' to '|c4' (the cuts; a cut is empty EMPTY_GRADE when its grade holds no size), '|n' (the sizes), '|n_none' (the none values; edition 7's '|n_zero'), '|n_empty', '|min_count';
- for a coin, beside: '|min_count_off|c1' to '|c4' and '|min_count_off|min_count' (2,016, the 14 days);
- on the 14-day window, the type rows (rules 19 to 21): '|n_neg', '|n_same', '|distinct', '|top', '|g1' to '|g5', '|type', '|signed'.
- Retired: '|q1' to '|q3', '|n_zero', the empty reason NO_NONE_CLASS.
- '<M>' (day(classes=True), and at(e)): the grade of each value: 0, 1 to 5, -1 to -5, or empty with its reason.
- Stamps as edition 7 (rule 13). EMPTY_GRADE is new: a cut whose grade holds no size; NO_NONE_CLASS is retired.
- Empty reasons: NOT_FILLED, FEW_VALUES, ONE_VALUE, EMPTY_GRADE, NOT_LISTED, NOT_A_NUMBER
- Flags: EDITIONS_MIXED

## 3. Source and processing (edition 8)

**Source.** As edition 7: the built days of layer 0B only, through their manifests; the list of record, the catalogue and the rule files for the classes. The grade rule is code/fifths_rule_v1.py (rule 22); LEVELS's own cuts() and fifth() (prod_LEVELS_v4.py a0ffb5c1a6cfcc45 lines 110 to 131, and their copy in prod_LEVELS_v8.py 77af5d261ecd6322 lines 148 to 169) are no longer run.

**Kept from edition 7, word for word:** rules 1 (the scope), 2 (the days), 3 (the folder of a day), 4a to 4c (built and filled; the roster), 7 (the values), 8 (known by D 00:00), 11b (the fires floor), 14 (a changed file stops the run), 15 (the cuts once), 17 (a variant changes one thing), 18 (the value at a moment e). Rule 5 keeps its text with F02 gone: a YES name is F01 or F03 by its none value.

**Changed and new** (each one requirement; its ruling in brackets):

6. The none value of a YES name, read from its row as edition 7 says: (a) SETTINGS_LEVELS_V5's none_value; else (b) E1_MEASURES_V2's; else (c) 0, for every YES number. There is no YES number without a none value. [the owner 13:2xZ to 13:3xZ: 0 its own label, never a bucket; the JUDGE 13:07:39Z (2); replaces edition 7's 6c lists (O15 sums, OPEN K and OPEN L shares) and 6d (no none class)]

7b. Minute ends only: a row of a past day enters a window only when its as_of is a whole UTC minute (as_of_us divisible by 60,000,000). Any other row is not read into any window: not in n, n_none, n_empty nor the counts of rule 19. D's own rows are graded at any as_of (rules 16 and 18). [the JUDGE ]

9. The none class: a value equal to the none value is counted in n_none, is never a size, and its grade is 0 ('none'), with or without cuts. [the owner 13:2xZ to 13:3xZ]

10. The sizes: |v| of every other number of the window; n is their count. A 0 that is not the none value (the market funding rate's) is a size. Each value is the number its text reads as, in its shortest decimal form (as edition 7). [LEVELS rule 7]

11. Too few: n under min_count gives c1 to c4 empty FEW_VALUES (the counts still given). Floors as edition 7. [the owner's ruling 9; LEVELS rule 8]

12. One value: when the window holds no none value and every value is one number (one size, one sign), c1 to c4 are empty ONE_VALUE.

12b. The cuts. Sort the n sizes. A run is the sizes equal to one number; it starts after b smaller sizes and holds e of them. The run's grade is ceil(5 x (b + e/2) / n), from 1 to 5: where the middle of its share falls. Every size of a run has the run's grade: equal sizes are never split. Cut k (k = 1 to 4) is the biggest size whose grade is k; when no size has grade k, cut k is empty EMPTY_GRADE. Exact, never rounded: a cut is one of the sizes. With n distinct sizes each grade holds n/5 sizes, plus or minus one. [the owner: true fifths; choice 1, RECOMMENDED]

13. The rows of each window: '|none', '|c1' to '|c4', '|n', '|n_none', '|n_empty', '|min_count' (part 2); stamps, known_at and the flag EDITIONS_MIXED as edition 7.

16. The grade of a value v of D: empty with v's reason when v is empty or not a number; 0 when v is the none value (with or without cuts); empty with the cuts' reason when the window gives none (NOT_FILLED, FEW_VALUES, ONE_VALUE); else, with s = |v|, k for the first cut k (1 to 4) that is a number and that s is at most; 5 when s is above every cut; the minus kept when v is below 0. The same in words: the grade of the smallest size of the base at or above s, and 5 above every size. known_at, stale and flags as edition 7. [the owner; LEVELS rules 10, 12, 13]

19. The counts of the 14-day window (each (metric, owner); the rows rule 7b reads; known by D 00:00): n_neg (values below 0), n_same (a value equal to the valued row just before it of the same name and owner, in the file's order; an empty row breaks the chain), distinct (distinct sizes), top (the count of the commonest size), g1 to g5 (the base's sizes in each grade by rule 12b; empty with the cuts' reason when there are no cuts).

20. The type of (metric, owner) on the 14-day window, the first that holds (rows = n + n_none): (a) NO_VALUES: rows is 0; (b) NEVER_CHANGES: n is 0, or no none value with one size of one sign; (c) FEW_DISTINCT: a grade of rule 12b over all the sizes holds none (also when n is under the floor); (d) MOSTLY_ZERO: n_none is at least half of rows [choice 3]; (e) CONTINUOUS. A window not filled: the type rows empty NOT_FILLED. The metric's type in the register: its commonest type over its owners (a tie: the first in the order a to e); the owners of another type listed [choice 2].

21. Signed: yes when n_neg is above 0, else no. Every type keeps the minus in the grade (rule 16).

22. The rule once: rules 9, 10, 11, 12, 12b, 16, 19 to 21 are the functions of code/fifths_rule_v1.py (is_none, cuts, grade, counts, runs, type_of). FIFTHS calls them and holds no copy. LEVELS's next edition calls the same functions with its own bases (its past fires; its positions against past trades). No clock, no randomness, no file: the same base gives the same cuts and grades. [the JUDGE 13:07:39Z (4)]

23. The daily checks, on each built day, from the FIFTHS part alone (the day's check job): C1 the cuts of each pair increase (each cut that is a number is above the one before); C2 an empty cut only where the type is FEW_DISTINCT; C3 for CONTINUOUS and MOSTLY_ZERO, each of g1 to g5 within n/5 plus or minus top (rule 12b gives it; a miss is a fault of the code); C4 the type of each pair equals the register's (choice 5): a difference is an alarm line TYPE_CHANGED, the grades are not changed. [the JUDGE 13:07:39Z (6): no collapsed cuts, no tied cuts unless the type says so, grade shares near 20 percent]

**Open choices**: the six of part 0, each applied as RECOMMENDED until the owner rules; OPEN M as edition 7. Edition 7's OPEN A (none class), OPEN B (3 cuts) and OPEN K are closed by rule 6 and rule 12b.

## 4. Edge cases (edition 8: 164, every one in registers/EDGES_FIFTHS_V10.tsv with its exact answers, flags, stamps and variants)

**New cases**, E58 to E90 (answers by hand: rule 12b counted size by size; the reading oracle_FIFTHS_v8 gives the same). A coin is BTC (floor 100) unless named; the planted values sit on D-3 (and D-2 or D-1 where named), one a minute from 00:00, on minute ends unless named; every day of the 14 holds the name and the coin; the grade is of D's value v at m (12:00 of D) unless named.

| case | edge | planted | exact answer |
|---|---|---|---|
| E58 | true fifths, a value at cut 1 | sizes 1 to 100; v 20 | grade 1; c1 to c4 20, 40, 60, 80; g1 to g5 20 each; n 100, n_none 0, n_empty 0; CONTINUOUS; signed no; n_neg 0, n_same 0, distinct 100, top 1; the 7 days as the 14 |
| E59 | just above cut 1 | as E58; v 20.5 | 2 |
| E60 | below every size | as E58; v 0.3 | 1 |
| E61 | at cut 4 | as E58; v 80 | 4 |
| E62 | just above cut 4 | as E58; v 80.5 | 5 |
| E63 | above every size | as E58; v 101 | 5 |
| E64 | the none value apart | as E58, and 50 rows of 0 on D-2; v 0 | 0 (never 1); cuts as E58; n_none 50; n_same 49; CONTINUOUS |
| E65 | MOSTLY_ZERO exactly at half | as E58, and 100 rows of 0; v 50 | 3; n_none 100; MOSTLY_ZERO |
| E66 | one under half | as E58, and 99 rows of 0; v 50 | 3; n_none 99; CONTINUOUS |
| E67 | n not divisible by 5 | sizes 1 to 101; v 61 | 3; c1 to c4 20, 40, 61, 81 |
| E68 | ties, the owner's example | 0.5, 1, 1.5, 40 rows each; v 0.7 | 3; c1 0.5, c2 empty EMPTY_GRADE, c3 1, c4 empty EMPTY_GRADE; g 40, 0, 40, 0, 40; FEW_DISTINCT; distinct 3, top 40 |
| E69 | ties, below every size | as E68; v 0.2 | 1 |
| E70 | the cut row of an empty grade | as E68; the row c2 | empty EMPTY_GRADE |
| E71 | grade 1 empty where 0 is a size | E1-like funding rate, MARKET (F03, none 1.25e-05, floor 2,016): 0, 0, 0, 0.0001, 0.0002 over 2,100 rows; v 0 | 2 (never 1); c1 empty EMPTY_GRADE, c2 0, c3 empty EMPTY_GRADE, c4 0.0001; g 0, 1,260, 0, 420, 420; n_same 840; FEW_DISTINCT |
| E72 | the none value 1.25e-05 | as E71; v 0.0000125 | 0 |
| E73 | below 0 | as E71; v -0.0001 | -4 |
| E74 | one value | 100 rows of 7, no none value; v 7 | empty ONE_VALUE; c1 to c4 empty ONE_VALUE; NEVER_CHANGES; n_same 99 |
| E75 | one size and one none value | 100 rows of 7, 1 row of 0; v 3 | 3; c3 7; c1, c2, c4 empty EMPTY_GRADE; g 0, 0, 100, 0, 0; FEW_DISTINCT |
| E76 | one size, both signs | 7, -7 over 100 rows; v -7 | -3; c3 7; n_neg 50; signed yes; FEW_DISTINCT |
| E77 | only the none value | 100 rows of 0; v 0 | 0; n 0, n_none 100; c1 to c4 empty FEW_VALUES; NEVER_CHANGES |
| E78 | no number | 100 rows empty THIN_FEED; v 5 | empty FEW_VALUES; n_empty 100; NO_VALUES |
| E79 | the floor, one under | sizes 1 to 99; v 50 | empty FEW_VALUES; g1 to g5 empty FEW_VALUES; CONTINUOUS |
| E80 | minute ends only | as E58, and on D-3 a row at 12:00:30 of 1,000; D's row at 12:00:30 of 1,000; e = m+30 | 5; n 100, distinct 100 (the D-3 row at 12:00:30 not read) |
| E81 | signed, continuous | sizes 1 to 100, the odd ones below 0; v -21 | -2; cuts as E58; n_neg 50; signed yes; CONTINUOUS |
| E82 | unchanged rows, the empty break | as E58, and on D-1 at 00:00 to 00:04: 5, 5, 5, empty, 5; v 17 | 1; n 104, n_empty 1, n_same 2; distinct 100, top 5; c 17, 38, 58, 79; g 21, 21, 20, 21, 21 |
| E83 | MOSTLY_ZERO under the floor | 10,000 rows of 0 from D-10, sizes 1 to 99 on D-3; v 0 | 0; n 99, n_none 10,000, n_same 9,993; c1 to c4 empty FEW_VALUES; MOSTLY_ZERO |
| E84 | the same, a size | as E83; v 50 | empty FEW_VALUES |
| E85 | the shortest decimal at a cut | sizes 0.2 to 10.1 by 0.1; v 2.1 | 1; c1 to c4 2.1, 4.1, 6.1, 8.1 |
| E86 | the type order | as E68, and 200 rows of 0; v 1 | 3; n_none 200; FEW_DISTINCT (MOSTLY_ZERO holds too; FEW_DISTINCT is tested first) |
| E87 | a LEVELS none value other than 0 (rule 6a) | a LEVELS row gives 1.25e-05; 1.25e-05, 100, 200, 300 over 2,016 rows; v 1.25e-05 | 0 (class F03); n_none 504; c1 100, c2 empty EMPTY_GRADE, c3 200, c4 empty EMPTY_GRADE; FEW_DISTINCT |
| E88 | a variant takes its base's LEVELS none value (rules 6, 6a) | S04.cov_off listed, its base S04's LEVELS row gives 1.25e-05; the same values; v 1.25e-05 | 0 (class F03); n_none 504 |
| E89 | an E1 word measure gives no none value (rule 6b) | its E1 row a word with 1.25e-05; 0, 100, 200, 300; v 0 | 0 (class F01: none 0); n_none 504 |
| E90 | an E1 measure whose none value is empty gives none (rule 6b takes a given value only) | its E1 row with an empty none value; 0, 100, 200, 300; v 0 | 0 (class F01 by rule 6c); n_none 504 |

The boundary checklist: the window edges, the floors (N - 1, N), the folders, the roster and the stamps are edition 7's cases, kept; the cut edges are E58 to E63, E67 (a value at a cut and just above, below and above every size); the type edges E65, E66, E86; the rule in two places (the cut rows and the grade, rule 12b and rule 16) E70 and E71, where a cut at 0 for an empty grade would grade 0 as 1.

**Edition 7's 131 cases, re-answered** (plants unchanged; the answers by the reading, checked against edition 7's one by one: every none value's fifth 1 is grade 0, every zero of a retired F02 number (a size before) is grade 0, every empty, refused and structure answer the same in kind, every sign kept; the targets F02 are F01; the full answers, flags, stamps and variants are in the file, edition 7's answers in each note). Their titles speak of edition 7's quarters where they name a cut: a value at q1 to q3 there is graded by rules 12b and 16 here.

| case | edge (edition 7 title) | at | edition 8 answer | edition 7 answer |
|---|---|---|---|---|
| N1 | input empty NO_FILE at m (shared N1) | m | F01=EMPTY:NO_FILE | F01=EMPTY:NO_FILE |
| N1a | input empty THIN_FEED at m (shared N1) | m | F01=EMPTY:THIN_FEED | F01=EMPTY:THIN_FEED |
| N2 | the input 0 (shared N2): fifth 1 with a none class, by its size without | m | F01=0 | F01=1; F02=2 |
| N3 | the coin floor just under, 99 (ruling 9; shared N3) | m | F01=EMPTY:FEW_VALUES | F01=EMPTY:FEW_VALUES |
| N3a | the coin floor exactly 100, 2,016 beside | m | F01=4 | F01=4 |
| N3b | the market floor just under, 2,015 (LEVELS rule 8) | m | F01=EMPTY:FEW_VALUES | F01=EMPTY:FEW_VALUES |
| N3c | the market floor exactly 2,016 | m | F01=4 | F01=4 |
| N4 | the 14 days at 00:00: D-14 00:00 in, D-15 23:59 out, D 00:00 out (shared N4) | m | F01=4 | F01=4 |
| N5 | the read at a fire, a non-whole second, its fire id (shared N5) | m+30.25 | F01=5 | F01=5 |
| N6 | too little history: the record starts at D-13 (shared N6) | m | F01=EMPTY:NOT_FILLED | F01=EMPTY:NOT_FILLED |
| N6a | just enough history: the record starts at D-14 | m | F01=4 | F01=4 |
| N7 | a coin of D with no value in the window (shared N7) | m | F01=EMPTY:FEW_VALUES | F01=EMPTY:FEW_VALUES |
| N8 | a value known after D 00:00 is out (shared N8; LEVELS rule 19b) | m | F01=4 | F01=4 |
| N8a | a value known exactly at D 00:00 is in | m | F01=4 | F01=3 |
| E1 | a changed file stops the run (rule 14) | m | F01=REFUSED | F01=REFUSED |
| E2 | at cut 1 and just above | m | F01=2 | F01=2; F02=3 |
| E3 | at the middle and just above | m | F01=4 | F01=3; F02=4 |
| E4 | at cut 3 and just above | m | F01=5 | F01=4; F02=5 |
| E5 | cuts on order values (n 2,017) | m | F01=2 | F01=3 |
| E6 | a cut between two values, every digit | m | F01=4 | F02=4 |
| E7 | no size, every value the none value: fifth 1 without a scale | m | F01=0 | F01=1 |
| E7a | no size: a value that is not the none value has no fifth | m | F01=EMPTY:FEW_VALUES | F01=EMPTY:FEW_VALUES |
| E8 | empty points left out and counted | m | F01=4 | F01=4 |
| E9 | D's own values are not in D's scale | m | F01=4 | F01=4 |
| E10 | each coin its own scale | m | F01=1 | F01=2 |
| E11 | the market its own scale and floor | m | F01=2 | F01=2 |
| E12 | a signed value: the sign kept | m | F01=-4 | F02=-4 |
| E13 | signed, at a cut | m | F01=-2 | F02=-2 |
| E14 | decimal values | m | F01=4 | F02=3 |
| E15 | the first day of each window is in | m | F01=4 | F01=3 |
| E16 | the day before each window is out | m | F01=4 | F01=3 |
| E17 | the record starts at D-7 (CARD_LEVELS_V5 E25) | m | F01=EMPTY:NOT_FILLED | F01=EMPTY:NOT_FILLED |
| E18 | the record starts at D-6 (E26) | m | F01=EMPTY:NOT_FILLED | F01=EMPTY:NOT_FILLED |
| E19 | the record starts at D-30 (E27) | m | F01=4 | F01=4 |
| E20 | the record starts at D-29 (E28) | m | F01=4 | F01=4 |
| E21 | the record starts at D-60 (E29) | m | F01=4 | F01=4 |
| E22 | the record starts at D-59 (E30) | m | F01=4 | F01=4 |
| E23 | the record starts at D-90 (E31) | m | F01=4 | F01=4 |
| E24 | the record starts at D-89 (E32) | m | F01=4 | F01=4 |
| E25 | the record starts at D-200 (E33) | m | F01=4 | F01=4 |
| E26 | the record starts at D-199 (E34) | m | F01=4 | F01=4 |
| E27 | a day not built inside the window (a hole at D-10) | m | F01=EMPTY:NOT_FILLED | F01=EMPTY:NOT_FILLED |
| E28 | the folder with the highest r is read (rule 3) | m | F01=4 | F01=4 |
| E29 | the days built by two editions: EDITIONS_MIXED | m | F01=4 | F01=4 |
| E30 | no none class: 0 is a size; with a none class it is n_zero | m | F01=0 | F01=1; F02=2 |
| E31 | the funding none value 1.25e-05 (F03) | m | F03=0 | F03=1 |
| E31a | the funding rate 0 is a size (F03) | m | F03=1 | F03=2 |
| E32 | the none value from SETTINGS_LEVELS (rule 6a) | m | F01=0 | F01=1 |
| E32a | the same number without the LEVELS row: no none class (rule 6d) | m | F01=0 | F02=2 |
| E33 | the none value from E1_MEASURES by old_names (rule 6b) | m | F01=0 | F01=1 |
| E33a | an E1 measure that is a word gives no none value | m | F01=0 | F02=2 |
| E34 | a coverage count of a number with no none class: none 0 (rule 6c) | m | F01=0 | F01=1 |
| E35 | a variant of the same quantity takes its base's ruled none value | m | F01=0 | F01=1 |
| E36 | the list says NO (a word): no row at all, never cut | m | F04=rows=0 | F04=rows=0 |
| E37 | the list says NO for a number the catalogue would cut, YES for its neighbour: the list decides per name | m | F04=rows=0; F01=4 | F04=rows=0; F02=4 |
| E38 | a YES name the catalogue does not hold (a producer above): the list kind number, no none class | m | F01=0 | F02=2 |
| E39 | a YES name the catalogue does not hold, the list kind count: none 0 (rule 6c) | m | F01=0 | F01=1 |
| E40 | a YES variant the catalogue does not hold takes its listed base and the base none value LEVELS rules (rule 6a) | m | F01=0 | F01=1 |
| E40a | the same variant with its base not in the list: its own base, no none class | m | F01=0 | F02=2 |
| E41 | a producer with no YES name is never read: its changed file stops nothing (rule 1) | m | F01=4 | F01=4 |
| E41a | the same producer with a YES name is read: its changed file stops the run | m | F01=REFUSED | F01=REFUSED |
| E42 | a name of D the list does not hold: NOT_LISTED, never cut | m | F05=EMPTY:NOT_LISTED | F05=EMPTY:NOT_LISTED |
| E42a | a name of D the list does not hold: its cut rows empty NOT_LISTED | c1 | F05=EMPTY:NOT_LISTED | F05=EMPTY:NOT_LISTED |
| E43 | a word and a nan in a number: left out and counted; a word at m has no fifth | m | F01=EMPTY:NOT_A_NUMBER | F02=EMPTY:NOT_A_NUMBER |
| E44 | the cut rows of a coin: 6 windows of 8 rows and 4 of min_count_off | m | F01=rows=70 | F01=rows=52 |
| E44a | the cut rows of MARKET: 6 windows of 8 rows | m | F01=rows=65 | F01=rows=48 |
| E45 | the fifth carries its value flags and stale | m | F01=4 | F01=4 |
| E46 | the cut rows' known_at: the latest value counted | m | F01=4 | F01=4 |
| E47 | no none class and cut 1 at 0 | m | F01=0 | F02=2 |
| E48 | the none rows of F01, F02, F03 | none | F01=0; F03=0.0000125 | F01=0; F02=EMPTY:NO_NONE_CLASS; F03=0.0000125 |
| E49 | the q1 rows | c1 | F01=100 | F01=175; F02=175 |
| E49a | the n_empty row | n_empty | F01=5 | F01=5 |
| E49b | the floor row of a coin | min_count | F01=100 | F01=100 |
| E49c | the floor row of MARKET | min_count | F01=2016 | F01=2016 |
| E49d | a window beside: w7_off.q2 | w7_off.c2 | F01=200 | F01=250 |
| E49e | min_count_off of a coin, the 14 days: q2 | min_count_off.c2 | F01=200 | F01=250 |
| E49f | a window beside not filled: w30_off.q1 | w30_off.c1 | F01=EMPTY:NOT_FILLED | F01=EMPTY:NOT_FILLED |
| E49g | the n_zero row | n_none | F01=504 | F01=504 |
| E49h | the n row | n | F01=2016 | F01=2016 |
| E50 | the read between minute ends: the row at or before e (rule 18) | m+30 | F01=4 | F01=4 |
| E50a | the next minute end is read once it is at e | m+60 | F01=5 | F01=5 |
| E51 | a metric's 60 days beside, with a metric of its own named S02.w60_off (A2's S03.w60_off): its own rows | w60_off.c1 | F01=100 | F02=175 |
| E51a | the metric S02.w60_off has its own 14 days, never the 60 days of S02 | c1 | F01=1000 | F02=1750 |
| E52 | the name missing from one day inside the 14 days (D-10, an edition without it): NOT_FILLED; the 7 days ... | m | F01=EMPTY:NOT_FILLED | F01=EMPTY:NOT_FILLED |
| E52a | the name missing only from D-15, the day before the 14 days: filled | m | F01=4 | F01=4 |
| E52b | the name on every day with empty values only (Y3 before the engine fires): FEW_VALUES, n 0 | m | F01=EMPTY:FEW_VALUES | F02=EMPTY:FEW_VALUES |
| E53 | a listed sum that is 0 when nothing happened (O15, rule 6c): none 0, its 0 is fifth 1, the cuts of the ... | m | F01=0 | F01=1 |
| E53a | the same number not listed: no none class (rule 6d), its 0 is a size | m | F01=0 | F02=2 |
| E53b | a listed sum whose none value a record rules (a SETTINGS_LEVELS row with none empty): the record first ... | m | F01=0 | F02=2 |
| E53c | a listed sum the catalogue does not hold (a producer above, the list kind number, as COIN_C1B S01): none 0 | m | F01=0 | F01=1 |
| E53d | a listed sum at cut 1 of the non-zero values: fifth 2 (the lower fifth) | m | F01=1 | F01=2 |
| E53e | a listed sum between cut 2 and cut 3 of the non-zero values: fifth 4 | m | F01=5 | F01=4 |
| E53f | a listed sum the list says NO: no row at all (rule 5a before 6c) | m | F04=rows=0 | F04=rows=0 |
| E53g | a listed sum with 99 non-zero values among 2,000 zeros: FEW_VALUES (the zeros are not sizes) | m | F01=EMPTY:FEW_VALUES | F01=EMPTY:FEW_VALUES |
| E53h | the same, its 0 at m: fifth 1 without a scale | m | F01=0 | F01=1 |
| E53i | a listed sum with exactly 100 non-zero values among 2,000 zeros: filled | m | F01=4 | F01=4 |
| E53j | a variant of a listed sum, not listed itself: its own class (each name listed by itself), no none class | m | F01=0 | F02=2 |
| E54 | a MARKET name listed as valued only at fire minutes (O16, rule 11b): floor 100, exactly 100 values: cut; ... | m | F01=4 | F02=4 |
| E54a | the same with 99 values: FEW_VALUES (just under the fires floor) | m | F01=EMPTY:FEW_VALUES | F02=EMPTY:FEW_VALUES |
| E54b | the same MARKET name not listed: the market floor 2,016 (rule 11), 100 values are too few | m | F01=EMPTY:FEW_VALUES | F02=EMPTY:FEW_VALUES |
| E54c | a listed name's coin row: the coin floor 100 and min_count_off 2,016 beside, unchanged | m | F01=4 | F02=4 |
| E54d | the cut rows of a listed MARKET name: 6 windows of 8 rows, no min_count_off (as LEVELS's fires base) | m | F01=rows=65 | F02=rows=48 |
| E54e | the floor row of a listed MARKET name: 100 | min_count | F01=100 | F02=100 |
| E55 | a listed share that is 0 when its dollars are 0 (OPEN K, rule 6c): none 0, its 0 is fifth 1, the cuts of ... | m | F01=0 | F01=1 |
| E55a | the same share not listed: no none class (rule 6d), its 0 is a size | m | F01=0 | F02=2 |
| E55b | a listed share whose none value a record rules (a SETTINGS_LEVELS row with none empty): the record first ... | m | F01=0 | F02=2 |
| E55c | a listed share the catalogue does not hold (a producer above, the list kind number, as COIN_C1B S05): none 0 | m | F01=0 | F01=1 |
| E55d | a listed share at cut 1 of the non-zero values: fifth 2 (the lower fifth) | m | F01=1 | F01=2 |
| E55e | a listed share between cut 2 and cut 3 of the non-zero values: fifth 4 | m | F01=5 | F01=4 |
| E55f | a listed share the list says NO: no row at all (rule 5a before 6c) | m | F04=rows=0 | F04=rows=0 |
| E55g | a listed share with 99 non-zero values among 2,000 zeros: FEW_VALUES (the zeros are not sizes) | m | F01=EMPTY:FEW_VALUES | F01=EMPTY:FEW_VALUES |
| E55h | the same, its 0 at m: fifth 1 without a scale | m | F01=0 | F01=1 |
| E55i | a listed share with exactly 100 non-zero values among 2,000 zeros: filled | m | F01=4 | F01=4 |
| E55j | a variant of a listed share, not listed itself: its own class (each name listed by itself), no none class | m | F01=0 | F02=2 |
| E55k | a listed share's MARKET row (as A6's MARKET medians) with 2,015 non-zero values among 1,000 zeros: ... | m | F01=EMPTY:FEW_VALUES | F01=EMPTY:FEW_VALUES |
| E55l | the same MARKET row with exactly 2,016 non-zero values: filled, a value at cut 2 is fifth 3 | m | F01=4 | F01=3 |
| E56 | the roster rule (rule 4c): the coin not recorded on D-10 while the name is in that day (other owners): no ... | m | F01=EMPTY:NOT_FILLED | F01=EMPTY:NOT_FILLED |
| E56a | the coin not recorded only on D-15, the day before the 14 days: filled | m | F01=4 | F01=4 |
| E56b | a coin recorded only from D-1 (as AERO, CRV, DASH, ETC, first recorded on 20 Jul, in 21 Jul's window): ... | m | F01=EMPTY:NOT_FILLED | F01=EMPTY:NOT_FILLED |
| E56c | a coin of D with no row on any day of the window (not recorded before D, as AERO on 20 Jul's window): ... | m | F01=EMPTY:NOT_FILLED | F01=EMPTY:NOT_FILLED |
| E56d | a coin with a row on every day of the window, every value empty: present, FEW_VALUES with n 0 | m | F01=EMPTY:FEW_VALUES | F01=EMPTY:FEW_VALUES |
| E56e | rule 4b alone: the name missing from D-10 for every owner, read for MARKET (rule 4c reads coins only): ... | m | F01=EMPTY:NOT_FILLED | F01=EMPTY:NOT_FILLED |
| E56f | MARKET not recorded on D-10 while the name is in that day: rule 4c reads coins only (the JUDGE: MARKET is ... | m | F01=4 | F01=4 |
| E56g | the coin not recorded on D-14, the first day of the 14: NOT_FILLED; the 7 days filled | m | F01=EMPTY:NOT_FILLED | F01=EMPTY:NOT_FILLED |
| E56h | the coin not recorded on D-1, the last day of every window: NOT_FILLED for the 14 and the 7 days | m | F01=EMPTY:NOT_FILLED | F01=EMPTY:NOT_FILLED |
| E57 | a forced share listed (OPEN L, rule 6c; as A5 S01, a coin's long liquidation dollars over its taker sell ... | m | F01=0 | F01=1 |
| E57a | the smallest forced share above 0 (A5 rule 7: 6 significant digits, never written 0 while its dollars are ... | m | F01=1 | F01=2 |
| E57b | a forced share with no taker dollars (A5 rule 8: empty NO_TAKER_SELL, never 0): its own reason at m; in ... | m | F01=EMPTY:NO_TAKER_SELL | F01=EMPTY:NO_TAKER_SELL |
| E57c | a forced share's MARKET row (as A5 S05, the median of the coins: 144 non-zero minutes of the 20,160 of 20 ... | m | F01=0 | F01=1 |
| E57d | a forced shares' neighbour not listed (as A5 S10, the shorts over both: 0 when only longs are forced, ... | m | F01=0 | F02=2 |
| E57e | a forced share above 1 and above cut 3 (A5 rule 8: never clipped): fifth 5 | m | F01=5 | F01=5 |

## 5. Test cases (edition 8: the plan, run after this card is posted; in a test root under work_FIF, never volat_l0b)

- **T1** every case of registers/EDGES_FIFTHS_V10.tsv (164: edition 7's 131 re-answered and E58 to E90) through the producer code/prod_FIFTHS_v8.py by its prover code/prove_FIFTHS_v10.py (day() with the grades, at(e) for the same row: they must agree): each answer, flag, stamp and variant exact. The planted breaks, each must fail (33): edition 7's breaks that still have their rule (26: at_cut_upper, sign_dropped, shortest_off, window_start, empty_as_zero, none_as_size, late_kept, coin_floor_2016, market_floor_100, lowest_r, filled_any, presence_off, list_no_read, not_listed_cut, scope_all, list_base_off, editions_ignored, none_0_off, levels_none_off, e1_words_used, variant_same_off, changed_ignored, at_after, fires_floor_off, fires_unread, owner_presence_off; list_kind_off, sum_none_off, sums_unread, share_none_off and shares_unread are retired with rule 6's lists; levels_none_off, list_base_off, variant_same_off and e1_words_used are caught by E87 to E89, a record none value other than 0) and 7 new: none_in_grade1 (edition 6's none as fifth 1: E64), mid_share_off (the plain 20 to 80 percent points: E68), empty_grade_as_zero (an empty grade's cut written as the cut below or 0: E70, E71), minute_ends_off (every row read: E80), type_order_off (MOSTLY_ZERO before FEW_DISTINCT: E86), mostly_zero_strict (more than half, not at least half: E65), same_unbroken (an empty row does not break n_same: E82).
- **T2** the independent reading code/oracle_FIFTHS_v8.py equals every hand answer: code/edges_check_v14.py --producer FIFTHS --tag FIFTHS --card registers/CARD_FIFTHS_V8.md --selftest prints ALL EXPECTATIONS HOLD and EDGES FIFTHS: PASS. The reading does not import code/fifths_rule_v1.py: it grades each size by counting the sizes below it and equal to it, in fractions (rule 12b in its own words).
- **T3** 17 Sep, 20 Jul and 21 Jul in the test root: every cut row and type row of 6 owners (BTC, ETH, MARKET and 3 drawn by a fixed seed) of every YES metric against an independent recompute from the l0b rows (work_FIF/v8/t3_FIF_v11.py: reads the files itself; its cut and grade rule is the reading's, not fifths_rule_v1): 0 differences, each explained before anything else.
- **T4** every row stamped (the 8 stamps), 0 faults; the stamper refuses the planted faults.
- **T5** day() three times (cold, warm, no cache) on 20 Jul in the test root: the same bytes; the hash written here.
- **T6** the scale and the limits, written here: rows and names a day; the types per (metric, owner) from the producer's own type rows (part 0's table again); the empty cuts; the daily checks C1 to C3 on every pair (0 misses expected: rule 12b gives them); the rows left out by rule 7b, per producer; D's own grade shares for the CONTINUOUS pairs (a measure only: no alarm level is set here, that would be a new number).

**The daily checks** (rule 23) run on each built day by the day's check job, from the FIFTHS part alone; C4 (TYPE_CHANGED) starts when the owner rules choice 5 and the register is installed.

**What is not in this edition**: LEVELS calling the shared rule (its own edition, after this card: board l2); the UI's reading of c1 to c4 and grade 0 (its next interface edition); the build into the final 20 and 21 Jul (choice 4: inside their clean rebuild, on the JUDGE's line).

## 5b. Results of edition 8 (6 Oct 2026; every log in work_FIF/v8; the test parts in the test root work_FIF/v8/troot, never volat_l0b)

| test | result | source |
|---|---|---|
| T2 | PASS: SELFTEST ALL EXPECTATIONS HOLD; EDGES FIFTHS: 164 cases, 4 settings: PASS | job 8485 (card draft 5 d30b38a2d2814de0 = this card without part 5b; code/oracle_FIFTHS_v8.py 9bef2d010d37f0f4, registers/EDGES_FIFTHS_V10.tsv 0bcb74142a4e7a05) |
| T1 | PASS: 164 cases; the breaks: 33 of 33 caught | job 8485 (code/prove_FIFTHS_v10.py 129d6aea78b2eae0 through code/prod_FIFTHS_v8.py 5d2596e918184bb9 and code/fifths_rule_v1.py 95536b8324441efc) |
| T3 | EQUAL on 20 Jul, 21 Jul and 17 Sep: each day 162,540 cut and type rows and 93,440 grades of 33 producers compared (6 owners), 0 differ; 293, 335 and 314 names of fifths NO with no row | job 8486 (work_FIF/v8/t3_FIF_v11.py 379bd587c463e8e4) |
| T4 | PASS on 20 and 21 Jul: 1,482,390 stamps each, 0 faults; both planted faults refused | jobs 8443, 8444 |
| T5 | SAME BYTES: 20 Jul 7ceca5ba873cab1c, 21 Jul 75cad00b93271a51 (cold, warm, no cache) | jobs 8443, 8444 |
| T6 | below | jobs 8443, 8444, 8486 |

**T6, the scale and the limits.**
- A day of FIFTHS: 1,482,390 rows, 45,220 names, 51 owners (edition 6: 1,101,148 rows, 33,536 names: the fourth cut and the 11 type rows). The test parts: troot/20260720/FIFTHS.tsv.gz 58ee3e4c17b5e698, troot/20260721/FIFTHS.tsv.gz b6f0847b035d3d17.
- The types from the producer's own rows: as part 0, both days (20 Jul equal pair for pair to job 8361: 21,191 pairs, 0 differ).
- The daily checks: C1 (the cuts increase), C2 (an empty cut only where FEW_DISTINCT), C3 (each grade of a CONTINUOUS or MOSTLY_ZERO base within n/5 plus or minus top): 0 misses on 20 Jul and on 21 Jul. A FEW_DISTINCT pair with cuts holds an empty cut in 1,194 of 1,213 pairs (20 Jul); the other 19 have an empty grade 5 (no cut row: g5 is 0).
- Rule 7b: 0 rows of a YES name are off the minute ends on the built days. The rows off the minute ends of the 14 days (60,333 before 20 Jul, 60,564 before 21 Jul, of 458,156,013 and 458,156,244 read) are all Y3's fire-scope names (registers/METRIC_CLOCK_FIFTHS_V2.tsv: 567 fire names, all fifths NO; every YES name has the 60 s step). The rule acts when the clean rebuild writes A1's 5 s rows.
- D's own grades of the CONTINUOUS pairs of the T3 owners (a measure, no alarm level): 20 Jul (2,217,353 minute-end values): by size 1 to 5: 15.9, 17.7, 19.7, 21.8, 23.3 percent, none 1.7 percent (the day of the fires sits higher than its 14 days); 21 Jul: 17.9, 19.7, 19.8, 19.6, 20.9 percent, none 2.3 percent.
- The cost: day() at 2 workers, 20 Jul: 229.8 s cold, 18.7 s warm, 213.3 s without the cache; 21 Jul: 35.9 s (warm), 250.0 s without the cache. The peak memory of a day job (the part, T5 three times, T4, T3 at 2 workers): 4,590 MB (20 Jul) and 5,634 MB (21 Jul) (board/PEAKS_20261006.tsv). At 6 workers it is not measured for edition 8.

**Found and fixed during the tests** (each fix a new file; the superseded ones kept):
- Draft 1's rule (13:4xZ) wrote an empty grade's cut as 0 or as the cut below: a size of 0 (the market funding rate) was graded 1, not its own grade. Fixed before the card was posted: EMPTY_GRADE (case E71).
- EDGES_FIFTHS_V8 (c22514301dedab64): 4 breaks of rules 6a and 6b were not caught (job 8441), since every record none value of the cases was 0, as rule 6c's. EDGES_FIFTHS_V9 (222a61e2cbad5f75) added E87 to E89.
- The reading oracle_FIFTHS_v7 (52cdce61b17d5eca) kept an empty E1 none value as a value: 129 YES names of the real list had no setting and T3 stopped (jobs 8443, 8444, 8451). oracle_FIFTHS_v8 drops it, as the producer and rule 6b do; it classes all 10,426 names of the list as the producer does (F01 659, F03 1, F04 9,766). EDGES_FIFTHS_V10 added E90; prove_FIFTHS_v10 and t3_FIF_v11 read oracle_FIFTHS_v8.
- t3_FIF_v11 prints its banner as 't3_FIF_v10' (a text only; the jobs check its sha16).

**The files of edition 8** (installed under new names; nothing written over): code/fifths_rule_v1.py 95536b8324441efc, code/prod_FIFTHS_v8.py 5d2596e918184bb9, code/oracle_FIFTHS_v8.py 9bef2d010d37f0f4, code/prove_FIFTHS_v10.py 129d6aea78b2eae0, registers/SETTINGS_FIFTHS_V7.tsv 48aea18d7f352853, registers/EDGES_FIFTHS_V10.tsv 0bcb74142a4e7a05, registers/FIFTHS_METRICS_V7.tsv c5824695d5cb34c1 (10,426 names: against V6 exactly the 496 F02 names move to F01), registers/FIFTHS_TYPES_V1.tsv 19732c78ee4aa4e2 (choice 5's fixed types); work_FIF/v8: drive_l0b_FIFTHS_v8.py e19762c2ce246a45 (the driver; FIF_WORKERS sets its pool), plant_FIFTHS_v7.py 992b93dfb654eaea, t3_FIF_v11.py 379bd587c463e8e4. Superseded, kept: code/oracle_FIFTHS_v7.py 52cdce61b17d5eca, code/prove_FIFTHS_v9.py 7acb815d0f909b39, registers/EDGES_FIFTHS_V8.tsv c22514301dedab64 and V9 222a61e2cbad5f75.
