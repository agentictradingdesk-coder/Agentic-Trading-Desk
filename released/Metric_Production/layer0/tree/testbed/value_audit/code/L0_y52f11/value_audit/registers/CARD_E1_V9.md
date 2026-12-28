# E1 funding: the card (edition 3)

**Register edition 9** (BED for the JUDGE, 8 Oct 2026, PAPER F258; BED 18:31:51Z). This is CARD_E1_V8.md ade8a4179ac881c0 with ONLY this head: LEVELS' fill of E1 (member PREP_LVF_E1) is code/fill_LV5_v16.py 7136fe6ecf5938f7 with the driver work_BED/prep_db2_lvfill_v16.py 4bfb89b8fc45dcd8 (its card: CARD_FILL_LV5_V8). CARD_E1_V7's text inside names it code/fill_LV5_v4.py (this file's line 64), the name BED first gave it, which LYD's edition 4 holds; the program is the same (work_BED/bed_rename_check_v1.py f7fcc41ae43fc3cc (work_BED/rename_v1/RENAME_CHECK_V1.tsv 80d5ba9b48572c52)). Producer edition 3 itself and its INSTALL PASS line (this file's line 34) are unchanged. CARD_E1_V8's text follows unchanged: its line L is this file's line L + 6.

---

# E1 funding: the card (edition 3)

**Register edition 8** (BED for the JUDGE, 8 Oct 2026, PAPER F258; the JUDGE 18:10:51Z (1)). This is CARD_E1_V7.md bd9392f9635f0bae with T2's result and the INSTALL PASS line written in. Nothing else changed. CARD_E1_V7's text follows unchanged: its line L is this file's line L + 33. Its sentence "This register edition carries no INSTALL PASS line: T2 is open." no longer holds: T2 is closed below.

**T2 of producer edition 3** (code/prod_E1_v3.py 853f31ca8f4257ef): two readings apart from the producer, by another author than the card's (LAYERS), as the JUDGE ruled at 17:41:48Z (3).

| half | what it reads | files (work_LAYERS/e1t2/) | result |
|---|---|---|---|
| first | rules 23 to 27 on planted reads (the function level) | oracle_E1_r23_27_v1.py 329b5abb307e799f, t2_E1_v3_r23_27_v1.py 35047a78484ef569 (run in LAYERS' shell, no job id) | PASS: 905 comparisons, 0 DIFF; a fault planted in the oracle caught |
| second | rule 23's reads at the file level: open interest and index price through the readers, the level 61.0 s | oracle_E1_files_v1.py 65b90b7929bb35a1 (reads the planted files apart from the readers), t2files_E1_v3_v2.py 621b60be7549a9af; job 10138 (exit 0, 187 s); output T2FILES_10138.txt 662ff909abd9d55f | PASS: the 23 cases E110 to E132 of registers/EDGES_E1_V4.tsv (8d1a6e511eb9ae08) planted as real files by plant_E_v5.py (697c5bd0400edc7b), 89 rows: producer and file oracle 0 DIFF, every hand answer EQUAL; the oracle's mutant (the level 62 s) caught |

**The cases' hand answers** are BED's (registers/EDGES_E1_V4.tsv, placed by the JUDGE from work_BED/EDGES_E1_V4_r2.tsv). The first draft (work_BED/EDGES_E1_V4.tsv 5864df790625cc44, VOID, kept) had two hand answers wrong, corrected from the rules before T2 ran: E124 (a missing day costs 25 hours, not 24: the next day's 00:00 has no interval, rule 7, flag NO_INTERVAL) and E126 (D-1 00:00 reads D-2's last base row, 60 s old, rule 5: 158 hours at 0.00001, not 157; z 2.5452, not 2.5614). T2's second half, another author's reading of the files, gives the corrected answers.

**T1 at the file level:** job 10138 ran the 23 cases through the producer and compared every hand answer: EQUAL. BED ran the same cases in the shell's scratch with 5 rules broken on purpose (work_BED/prove_E1_v3.py 89cc31f044b808ad: valued_504, floor_off, weight_off, level62, default_hl): each caught. Job 10136 holds that run for the record if the JUDGE files it; the line below does not need it.

**The record of producer edition 3:**

| test | jobs |
|---|---|
| T1 | 10108 (20 planted checks, rules 23 to 28; rules 1 to 22 are edition 2's, whose job 6772 stands); 10138 (the 23 cases at the file level) |
| T2 | LAYERS' function level (above); 10138 |
| T3 | 10123 (4 Aug and 19 Sep against the built days: 489,600 rows a day EQUAL); 10108 (20 Jul, 4 Aug, 19 Sep) |
| T4 | 10123 (499,680 rows a day, 0 faults) |
| T5 | 10123 (day() twice, the same digest, both days) |

Every job named has exit 0 in the runner's status (10108, 10123 and 10138, all in Q_V4).

INSTALL PASS E1 prod_E1_v3.py 853f31ca8f4257ef T1 PASS T2 PASS T3 PASS T4 PASS T5 PASS jobs 10108,10123,10138

The install stays the JUDGE's, at step 4, after layer 0's last SEAL of 6 Oct (the JUDGE 18:10:51Z (1)).

---

# E1 funding: the card (edition 3)

**Register edition 7** (BED for the JUDGE, 8 Oct 2026, PAPER F258). This is CARD_E1_V6.md 7b03867eb1f0c290 with part 5's results of producer edition 3 written in, and two corrections. Nothing else changed. CARD_E1_V6's text follows unchanged.

**Two corrections to CARD_E1_V6:**

- Part 5 names "job 10086" for the real-day runs. The job is 10108 (10086 was another lane's id).
- Part 5 explains the small differences from job 10029 by the weight alone. Job 10108 also ran on the default forensics root (the 50-coin weekly roster), while 10029 read layer 0's E1 (the day build's 37-coin phase-1 roster). The roster and the weight both explain them.

**Part 5's results of producer edition 3** (code/prod_E1_v3.py 853f31ca8f4257ef):

| test | job | result |
|---|---|---|
| T1 planted | 10108 (code/test_E1_v3.py 1e1248296fd4814a) | 20 of 20 PASS, rules 23 to 28. Rules 1 to 22 are edition 2's code, imported whole and pinned by its sha16 (c308421889b31bb7): edition 2's T1 (72 cases, job 6772) stands. |
| T2 two readings | - | OPEN: the oracle of rules 23 to 27, written by another author than BED (the JUDGE's word). |
| T3 the built days | 10123 (work_BED/bed_e1v3_t3t4t5_v1.py 7000efc53c498e3a; VOLAT_FOR the day build's root, 37 coins) | 4 Aug and 19 Sep: every row of edition 2's names (the coin names, and the Hyperliquid market under the .hl_off names) EQUAL to the built volat_l0b/<D>/E1.tsv.gz of edition 2 (611530046407b9b7, 299509663c932476): 489,600 rows a day, 0 only here, 0 only there. The Binance market is valued at all 10,080 rows a day. |
| T3 in one process | 10108 (work_BED/bed_e1v3_real_v1.py 02d79af294fd663d; the default root) | 20 Jul, 4 Aug, 19 Sep: the 9 coin names equal edition 2's row for row; edition 2's 7 market names equal edition 3's .hl_off names row for row. S05 and S07 valued at 1,440 of 1,440 minute ends a day (edition 2's S07: 0, ZERO_SPREAD). |
| T3 the measure | 10108 | S05 equals 10029's x at 98.8, 91.8 and 100 percent of the minutes. z against 10029's C on 19 Sep, the one day its C is valued: all 1,440 minutes within 0.1, median 0.0143, largest 0.0195. |
| T4 stamps and empties | 10123 | 499,680 rows of 23 names a day stamped through stamp_rows, 0 faults (4 Aug, 19 Sep). |
| T5 same bytes | 10123 | day() twice: dc8ee8f87630b720 twice (4 Aug), 3f422623dbeb2737 twice (19 Sep). |
| Speed | 10123 | a day in 62 to 107 s with 2 workers on 37 coins; peak 971 MB. |

**The pass** (the JUDGE 17:12:16Z (2)):

- E1 and its LEVELS fill by edition 3 on 6 Jul to 6 Oct. The fill is code/fill_LV5_v4.py (key E1_546f0639d0bcc39b).
- LEVELS, FIFTHS and HEALTH on 20 Jul to 6 Oct. FIFTHS edition 10 reads S06's none value 0.0001 from registers/FIFTHS_NONE_VALUE_V2.tsv; HEALTH reads SETTINGS_HEALTH_V7.
- The install is the JUDGE's, after layer 0's last SEAL.

This register edition carries no INSTALL PASS line: T2 is open.

---

# E1 funding: the card (edition 3)

**Register edition 6** (BED for the JUDGE, 8 Oct 2026, PAPER F258). This is CARD_E1_V5.md c53fb1e79bdb1e67 with **producer edition 3**: THE MARKET ON BINANCE, by rule C. It was written by BED because E1R was not available (the owner, 16:3xZ: 'E1R is not available right now', 'so it is either you or the judge'; the JUDGE, 16:32:56Z: BED takes it).

**What it rests on:**

- **The owner** (16:1xZ, verbatim): 'I take C for the funding'.
- **The JUDGE, 16:12:53Z (a):** the base is valued with 479 of its 504 clock hours, and the missing hours are named.
- **The JUDGE, 16:32:56Z:** rule C exactly as taken, with no sign check, and Hyperliquid's forms beside, switched off.
- **The measure,** job 10029:
  - work_BED/funding_v1/FUNDING_MEASURE_V1.tsv 1910aae52d1f31e0 and FUNDING_MINUTES_V1.tsv ac858da6035c2ecd;
  - Hyperliquid's market rate sits at its default most minutes, so its 504-hour spread is 0. Edition 2's S07 was empty, ZERO_SPREAD, at every minute of every day read, and so was S08, and POSITIONING never had a value.
  - On Binance, A and C have a value at every minute of 19 Sep, and at every minute of 20 Jul and 4 Aug on the valued hours.
  - The derivative ticker went stale for every coin at 14 Jul 13:00 and 14:00 and at 28 Jul 08:00. Under 504 of 504 hours, that left 21 days empty after each hole; 479 of 504 does not.

**The code** is code/prod_E1_v3.py. It imports prod_E1_v2.py c308421889b31bb7 whole and checks it by its sha16, so every rule 1 to 22 is edition 2's code, unchanged. Its settings are SETTINGS_E1_V3.tsv.

## What edition 3 changes (everything else is CARD_E1_V5 below, unchanged)

**Part 1, the settings.**

- **S05 to S08 are now Binance's.** S07 is still funding_z, and POSITIONING and the chains read it by the same name and rule.
- **Edition 2's Hyperliquid market is kept beside, switched off,** byte for byte as edition 2 writes it: S05.hl_off, S05.coverage.hl_off, S06.hl_off, S06.coverage.hl_off, S07.hl_off, S07.partial_base_off.hl_off and S08.hl_off.
- **How to read S07 now** (BED's finding 3, said plainly to the owner):
  - S07 is the market's funding against its own last 3 weeks: 'higher than usual for the last 3 weeks'. It is not 'above the default rate'.
  - On 19 Sep the rate came back to the default after three weeks below it, and S07 read +1.33 for most of the day.
  - The weighted median is in practice Bitcoin's and Ether's funding. On 4 Aug 12:00 they held 47 and 30 percent of the weight.

| Setting | Venue | Quantity | Window | Scope | Read at | Aggregate | Metrics |
|---|---|---|---|---|---|---|---|
| S05 | Binance | deviation | at e | market | minute end | the OI-weighted lower median over the roster coins of S01 (the rate per 8 h, exact) less 0.0001, the weight open_interest x index_price | MV_FUNDING_BASE.agg |
| S06 | Binance | rate | at e | market | minute end | the median over the roster coins of S01 | funding |
| S07 | Binance | z of S05 | 504 clock hours | market | fire second | rule C: the robust z of S05 at e against S05 at its 504 clock hours, valued with 479 or more, the spread max(1.4826 MAD, 1.2533 MeanAD) | funding_z |
| S08 | Binance | run of S07 | 24 clock hours | market | minute end | the signed count of clock hours in a row with S07 at 2 or more in size | funding_persist_h |

**Part 2, inputs and outputs.**

- **Inputs:** Binance's derivative ticker now gives, per coin, open_interest and index_price besides funding_rate and funding_timestamp. They are read through prod_reader_derivative_ticker_v2.py (its fields 'oi' and 'index') on the files of D-22 to D, for the 504 clock hours, and at the points.
- **The stream's one silence level** is Binance's, 61.0 s, for every Binance read.
- **New flags on S07:**
  - MISSING_HOURS=<n>: the base's clock hours without a value, at most 25 when valued;
  - MISSING=<YYYYMMDDHH>|...: those hours, named.

**Part 3, the rules.** Rules 11 to 14 now apply to the .hl_off variants only. Rules 23 to 28 apply to S05 to S08.

23. **S05 (Binance) at tau.**
    - For each coin of tau's roster, take its S01 at tau by rules 1 to 8: the rate in force x 8 / the interval, exact, unrounded, with Binance's level of 61.0 s on the rate and on funding_timestamp. Take also its open_interest and index_price at tau by rules 1 to 6, level 61.0 s.
    - A coin counts when all of them have a value. Otherwise it carries the first reason, in rule 6's order, with NO_INTERVAL last.
    - Its deviation is d = S01 - 0.0001, Binance's default rate per 8 h (the interest rate alone). Its weight is w = open_interest x index_price.
    - The value is rule 11's lower weighted median, exact. A total weight of 0 gives ZERO_WEIGHT. No coin counted gives the coins' common reason, else ALL_COINS_EMPTY.
    - Coverage is the coins counted. known_at is the latest arrival over the counted coins' reads.
24. **S06 (Binance) at tau:** the median, by rule 12's median, over the roster coins whose S01 has a value at tau. Coverage and known_at as rule 23.
25. **S07 (Binance), rule C, at e.**
    - x = S05 at e. The base is S05 at the 504 clock hours h with e - 504 h < h <= e, each hour with its own week's roster.
    - The base is VALUED when at least 479 of the 504 hours hold a value (95 percent; the JUDGE 16:12:53Z (a)). Otherwise S07 is empty with NO_BASELINE.
    - med is the median of the valued hours. MAD is the median of |b - med|, and MeanAD is the mean of |b - med|.
    - The spread is max(1.4826 MAD, 1.2533 MeanAD). 1.2533 = sqrt(pi/2) to 4 decimals: the mean absolute deviation read as a standard deviation, as 1.4826 reads the MAD, so no level is written in. A spread of 0 (a base that never moved) gives ZERO_SPREAD.
    - z = (x - med) / spread, exact, then rounded once, half away from zero, to 4 decimals.
    - x empty gives x's reason and its stale. A valued base with missing hours flags MISSING_HOURS=<n> and MISSING=<the hours>.
26. **S07.partial_base_off:** the same on the valued hours whatever their count. It is NO_BASELINE only when none is valued.
27. **S08 (Binance):** rule 14 on rule 25's z, at the last clock hour.
28. **Edition 2's market (rules 11 to 14 on Hyperliquid)** is written beside, switched off, under the .hl_off names, byte for byte edition 2's rows.

**Part 4, edges.** The planted tests are code/test_E1_v3.py (20 checks):

- S05's weighted median, and the weight moving it;
- a coin without open interest, which is not counted;
- every coin empty for one reason, and for several;
- ZERO_WEIGHT;
- S06's median of two;
- known_at;
- the base at 504, at 479 (valued, its 25 missing hours named) and at 478 (NO_BASELINE);
- partial_base_off at 478;
- the floor: MAD 0 and the spread 1.2533 MeanAD, z 1.9713, job 10029's own check;
- ZERO_SPREAD;
- x empty;
- the rounding;
- S08 at 3 hours and at 0;
- the .hl_off names.

OPEN for the JUDGE: an oracle written apart for rules 23 to 27 (T2: the producer's author never writes its own oracle), with EDGES_E1_V4 in edition 2's plant grammar (bn: rows with oi and index).

**Part 5, tests.**

- **T-SAME:** on real days, every name edition 2 writes but the market equals edition 3's, row for row. Edition 2's market equals edition 3's .hl_off names, row for row.
- **T-10029:** edition 3's S05 and S07 at the 1,440 minute ends against job 10029's x and C.
  - The measure weighted by E2 S02 x C13's mid, where E1 weights by the ticker's own open_interest x index_price, so small differences are expected and reported.
  - Both are BED's job 10086 (bed_e1_v3_real_v1.py) on 20 Jul, 4 Aug and 19 Sep.
- **Then the one-producer pass in step 4** (the JUDGE 15:29:50Z (2)): 'one E1' over 20 Jul to 6 Oct, then LEVELS and FIFTHS for the parts that read E1 S07 or S08. Every other part is copied byte for byte.

---

# E1 funding: the card (edition 2, register edition 5)

**Register edition 5** (E1F, 5 Oct 2026 18:2xZ): CARD_E1_V4.md with one more result in part 5 and in O8: Binance's fundingRate history of 28 Jul and 17 Sep (job 6799) against S09 at every settle. Nothing else changed.

**Register edition 4** (E1F, 5 Oct 2026 18:0xZ): CARD_E1_V3.md with the test results written into part 5 (T1 to T5, the 16 breaks, T3 on 20 Jul, 21 Jul, 17 Sep and 28 Jul, the T5 hashes the builds record). Nothing else changed.

**Register edition 3** (E1F, 5 Oct 2026 17:5xZ): CARD_E1_V2.md with case E109, a step back received after its settle. The break step_back_ok (rule 19 without its T1 later than T0 check) was caught by no case of V2: in E67 and E103 the step row also comes at or before T0, the other check of rule 19 (the boundary checklist: a rule that lives in two places needs a case where only one holds). The producer edition stays 2 (code/prod_E1_v2.py); the data: registers/EDGES_E1_V3.tsv.

**Edition 2** (E1F, the JUDGE lane, 5 Oct 2026, board item 1k): edition 1 (registers/CARD_E1_V1.md) with the rate Binance applied at a settle. FAULT E1, found by the outside check of 20 and 21 Jul (judge1_20260906/work/_judge_scratch/EXTERNAL_CHECK_20260720_V1.md 667506e1681819d7; its fault rows ${DATA_DRIVE}/judge_scratch/extcheck/20260720/G1_V1/FAULTS.tsv e1b2b1e78216cd2b, rows E1 S01): edition 1's source line "the final value just before funding_timestamp ... is the one applied" (Q-D1, part 3) is false on 106 of 201 settles of 20 Jul and 93 of 201 of 21 Jul; Binance's fundingRate history equals the first rate the feed gives after the settle on 201 of 201 each day. THE JUDGE RULED (5 Oct 2026 14:25Z): the applied rate at a settle = the first rate the feed gives after the settle; the old rule beside, switched off. Edition 2 adds S09 (the rate applied at the last settle) and S10 (that settle), rules 19 to 22, edition 1's premise beside S09 (S09.in_force_at_settle_off), one empty reason (LATE_RATE), the open choices O8 and O9 and the cases E95 to E109; 14 cases of edition 1 also answer S09 and S10. S01 to S08, rules 1 to 18 and every other answer of edition 1 are unchanged: S01 is the rate in force, Binance's forecast for the next settle, and at a settle's minute end it is the last forecast, not the rate applied (that is S09). The producer: code/prod_E1_v2.py (edition 1's code for S01 to S08, imported whole).

Producer E1: 6 metrics in 10 settings (S03, S04, S09 and S10 carry no metric of the brief: Z3 funding_clock is built on S03 and S04; S09 and S10 are the rate applied at a settle, edition 2). Streams: the derivative tickers of Binance (USDT perpetuals) and Hyperliquid, through Tardis. Status: edition 1 defined, built and tested in one pass (steps 1 to 3, the JUDGE lane, 5 Oct 2026); edition 2 by E1F (steps 1 to 3, 5 Oct 2026). Written from registers/BRIEF_E1_V1.md (its section 6 ignored), registers/SOURCE_SPEC_derivative_ticker_V2.md (F and Q ids below are its facts and quotes; "HL F" and "HL Q" those of registers/SOURCE_SPEC_hl_derivative_ticker_V2.md) and the example of A1 (registers/CARD_A1_V3.md); its reading rules are E2's (registers/CARD_E2_V1.md rules 1 to 6) for the funding fields. No measured level is written here: the scale and the limits come from the test run (T6).

## 1. Purpose and meaning

**What it is.** Funding is the payment between the longs and the shorts of a perpetual at each settle: a rate above 0 means the longs pay the shorts (longs crowded), below 0 the shorts pay. E1 gives, for one coin on Binance, the rate in force for its next settle put on an 8 h interval, which side pays, the next settle and the coin's interval; and for the market on Hyperliquid (an hourly rate, HL Q-H2), the median rate, the OI-weighted lower median of every coin's rate above the default 0.0000125 (the interest rate alone, HL Q-H2), the robust z of that deviation against its own 504 clock hours (21 days) and the signed run of clock hours that z has been extreme. Edition 2: for each coin on Binance, the rate Binance applied at the coin's last settle (S09, the first rate the feed gives after the settle) and that settle (S10).

**What it is used for.** Is one side crowded: longs paying (funding high) or shorts paying (funding low), on one coin or across the market, and for how long. Built on it: Z3 funding_clock (S03 and S04).

**How to read it.**
- A rate is a fraction of the position per interval (0.0001 = 0.01 percent). Binance gives each coin's rate for its own interval, 8 h for most coins and 4 h for 15 or 16 roster coins (F10); S01 puts every coin on 8 h: a 4 h coin's rate counts twice (two settles in 8 h). Hyperliquid's rate is per hour (HL Q-H2): 0.0000125 an hour is 0.0001 per 8 h, the same default.
- Empty = not known; the reason says why. Never read empty as 0. A rate of 0 is a value: nobody pays (S02 NONE).
- Every row is the whole state of the contract (Q-D1, Q-M2): the rate on a row is the last one known, so its age is the age of the row that carries it. Binance changes the rate about every 60 s (F3), Hyperliquid every 5.08 s at the middle coin-day, and a quiet coin holds it for hours (HL F5).
- The rate in force (S01, S02) is Binance's forecast for the next settle, moving until the settle. The rate Binance applies at a settle is the first rate the feed gives after it (the JUDGE's ruling on FAULT E1): S09, with the settle in S10. S09 changes once a settle, about 1.05 s after it (the first row after the settle); at the settle's own minute end S09 and S10 still name the settle before. S09 is the rate for the coin's own interval (a 4 h coin's 4 h rate, OPEN O9).
- S05 is 0 when the middle of the market's open interest pays the default; positive = above the default (longs pay more), negative = below.
- S07 is a z: 0 = the deviation at its 21-day middle; 2 = two robust spreads above. S08 counts the hours in a row with S07 at 2 or more (positive) or at -2 or less (negative); 0 = not extreme now; 24 means 24 or more (OPEN O6).
- At a fire, a minute-end setting shows the last full minute end (up to 60 s old); a fire-second setting shows the value at the fire.

**Who reads it.** Left out of this copy: which of our strategies and labels read these settings, and how. (The empty lines keep the line numbers that other documents name.)















**The five decisions.** Left out of this copy: which setting helps with the entry, the side, fade or ride, the exit and the why. Every card has to say it for all five. (The empty lines keep the line numbers.)











**The settings.**

| Setting | Venue | Quantity | Window | Scope | Read at | Aggregate | Metrics |
|---|---|---|---|---|---|---|---|
| S01 | Binance | rate per 8 h | at e | coin | fire second | the rate in force x 8 h / the coin's interval | EF.ef_funding_bn_8h |
| S02 | Binance | side paid | at e | coin | fire second | LONGS_PAY (rate above 0), SHORTS_PAY (below 0), NONE (0) | L.funding_against_side |
| S03 | Binance | next settle | at e | coin | minute end | the funding_timestamp in force, microseconds | none (Z3 reads it) |
| S04 | Binance | interval | at e | coin | minute end | the last step of funding_timestamp, hours | none (S01 and Z3 read it) |
| S05 | Hyperliquid | deviation | at e | market | minute end | OI-weighted lower median over the coins of the rate less 0.0000125 | MV_FUNDING_BASE.agg |
| S06 | Hyperliquid | rate | at e | market | minute end | median over the coins of the rate | funding |
| S07 | Hyperliquid | z of S05 | 504 clock hours | market | fire second | robust z of S05 at e against S05 at its 504 clock hours | funding_z |
| S08 | Hyperliquid | run of S07 | 24 clock hours | market | minute end | signed count of clock hours in a row with S07 at 2 or more in size | funding_persist_h |
| S09 | Binance | rate applied | at e | coin | minute end | the funding rate on the first row after the last settle, as given, for the coin's own interval | none (edition 2: the rate paid at the settle) |
| S10 | Binance | last settle | at e | coin | minute end | the settle S09 belongs to, microseconds | none (edition 2) |

How a 4 h coin enters the numbers named 8h or set beside the other venue: S01 counts a 4 h coin's rate twice (8 h / 4 h; its own rate beside, switched off: OPEN O1); S02, S03, S09 and S10 take each coin's own rate and settle (Z3 says how its 8h clock reads a 4 h coin; S09 is the rate as applied, OPEN O9); S05 to S08 are Hyperliquid only and never set beside a Binance rate (the record's funding_z is "every coin's hourly funding": the Hyperliquid rate, OPEN O3).

**The scale and the limits:** filled by the test run (T6).

## 2. Inputs and outputs

**Inputs**, for a day D:

| Input | File | Days read |
|---|---|---|
| Binance derivative ticker: funding_rate, funding_timestamp, local_timestamp | derivative_ticker_<SYM>_<day>.csv.gz (store binance-futures) | D and D-1 (rules 1, 2, 7 and 19 to 21) |
| Hyperliquid derivative ticker: funding_rate, open_interest, index_price (the oracle price), local_timestamp | derivative_ticker_<NAME>_<day>.csv.gz (store hyperliquid; NAME the coin, k<coin> for a 1000x symbol) | D-22 to D (S07's 504 clock hours and S08's 24) |
| roster | knowledge/roster/ROSTER_<monday>.csv | the week of each moment read (rule 17) |
| the moment e | given by the caller (a fire second) | |

Store: Expansion disk, volat_archive/pulled_20260910_eramap/tardis/binance-futures and tardis/hyperliquid. Read only through code/prod_reader_derivative_ticker_v2.py and code/prod_reader_hl_derivative_ticker_v1.py.

**Outputs**, per setting:
- For each coin (S01 to S04) or the market (S05 to S08): a value at each of the 1,440 minute ends of D (00:00 to 23:59), and at any moment the caller names. A value is a rate, exact, rounded only where a rule says (S01, S07); a word (S02); a moment in microseconds since 1970 (S03, S10); hours (S04); a signed whole count (S08); the rate applied, as the file gives it (S09); or empty with its reason.
- With every value, the 8 stamps and the flags:

| Stamp | Content |
|---|---|
| producer | E1, its two readers and the stamper, each with sha16 |
| source | every file read, each with sha16 |
| as_of | e |
| known_at | the arrival of the row the value is read from (S01: the later of the rate's and the funding_timestamp's rows; S05 and S06: the latest over the coins counted; S07: that of S05 at e; S08: that of S05 at the last clock hour; S09 and S10: the later of the funding_timestamp row at e and the row of the first rate after the settle; S09.in_force_at_settle_off: the row in force at the settle); e when empty |
| age_at_entry | at a fire: the fire second less as_of |
| max_staleness | the stream's one silence level: 61.0 s (Binance settings) or 261.3 s (Hyperliquid settings) |
| stale | true when the value is empty because its row is older than max_staleness (STALE_VALUE), for the market when every coin's reason is |
| empty_reason | none, or the reason |

- Beside, switched off: the value at the fire second for a minute-end setting read at a fire (.fire_second_off); S01 at any age, never STALE_VALUE (.any_age_off); S01 as the rate of the coin's own interval (.own_interval_off); the coins counted (S05.coverage, S06.coverage); S07 on the valued clock hours whatever their count (.partial_base_off); S09 by edition 1's premise, the rate in force at the settle (.in_force_at_settle_off: the old rule beside, the JUDGE's ruling).
- Empty reasons: NO_ROSTER, NO_FILE, BAD_INPUT, NO_VALUE, STALE_VALUE, ALL_COINS_EMPTY, NO_INTERVAL, ZERO_WEIGHT, NO_BASELINE, ZERO_SPREAD, LATE_RATE.
- Flags: DUPLICATE_ROW, BAD_INPUT.

NO_ROSTER, NO_FILE, BAD_INPUT and ALL_COINS_EMPTY are A1's; NO_VALUE and STALE_VALUE are E2's. New, for cases neither has a name for: NO_INTERVAL (no earlier funding_timestamp in the files read: the coin's interval unknown), ZERO_WEIGHT (the coins counted hold no open interest: no weighted median), NO_BASELINE (fewer than the 504 clock hours of S07's baseline have a value), ZERO_SPREAD (the baseline's median absolute deviation is 0: no z). Edition 2: LATE_RATE (the first rate after the settle came more than 60.0 s after it, or was lost: it cannot be told from Binance's next forecast, OPEN O8). A1's TRADES_HOLE, THIN_FEED, USDC_MISSING and NO_RATE_BASE do not pass through: E1 reads no trades and the tickers are USDT perpetuals only.

## 3. Where the information comes from, and how it is processed

**Source.** Tardis CSV files of the derivative ticker (quoted word for word in the two source specs):
- a row is the whole state of the contract when one of its values changed (Q-D1, Q-M2); local_timestamp is the arrival at Tardis;
- Binance: funding_rate is r "Funding rate" for the next settle, for the coin's own interval, moving until the settle (a forecast). Edition 1 quoted Q-D1 here, "the final value just before funding_timestamp ... is the one applied": FALSE (FAULT E1, 106 of 201 settles of 20 Jul and 93 of 201 of 21 Jul); the rate Binance applies at a settle is the first rate the feed gives after the settle, on the row where funding_timestamp steps to the next settle (the JUDGE's ruling, 5 Oct 2026: Binance's fundingRate history equals it on 201 of 201 settles each day); funding_timestamp is T "Next funding time" (Q-B1), which moves to the next settle 1 s after each settle (F10); both come from the markPrice message, pushed every second (Q-B1, F3);
- Hyperliquid: funding_rate is ctx.funding, the rate per hour (HL Q-M4, Q-H2: "funding is paid every hour at one eighth of the computed rate"); open_interest is ctx.openInterest in coins; index_price is ctx.oraclePx, the price Hyperliquid uses "to convert the position size to notional value" (HL Q-H2); all four values are on every row (HL F3);
- empty = not known in this state, never 0 (F7, F9).

**Processing.** Each line is a requirement; its ruling is in brackets. "The readers' rulings" are those of the two specs as applied in the readers.
1. The value of a field at a moment tau: the field on the last good row received by tau (local_timestamp at or before tau) that carries it, in the file of the day of tau, else in the file of the day before (the readers' rulings; E2 rule 1). Its known_at is that row's arrival; its age is tau less known_at. A row the readers mark bad never carries a value.
2. The files a read at tau touches: the file of the day of tau; and the file of the day before when the first has no good row carrying the field received by tau. A touched file missing, or only a .part file: NO_FILE. A touched file that cannot be read whole: BAD_INPUT. A file with only its header, or a 20-byte empty gzip, is a file with no rows (E2 rule 2).
3. A bad row of a touched file that comes later in the file than the row the value is read from, and is received by tau, makes the read BAD_INPUT; a bad row with no arrival of its own is received when the row before it in the file was (E2 rule 3).
4. No good row carrying the field received by tau in the touched files: NO_VALUE (E2 rule 4).
5. The value's age over the stream's one silence level, 61.0 s on Binance (F6), 261.3 s on Hyperliquid (HL F6): STALE_VALUE, stale; an age of exactly the level is not over it (the readers' rulings; E2 rule 5). Beside, switched off: S01 at any age (.any_age_off).
6. A read carries the first reason that applies, in this order: NO_FILE, BAD_INPUT, NO_VALUE, STALE_VALUE (E2 rule 6).
7. Interval (S04) at tau: T1 = funding_timestamp at tau by rules 1 to 6, read from row R1; T0 = the funding_timestamp of the latest good row before R1 in arrival order whose funding_timestamp differs from T1, searched in R1's file, then, when R1's file is the file of the day of tau, in the file of the day before (a missing or broken file there: NO_FILE or BAD_INPUT, rule 2). The interval = T1 less T0, in hours, exact. Empty: the reason of the T1 read; no such row: NO_INTERVAL; T1 less T0 not above 0 (a step back): BAD_INPUT. known_at = R1's arrival (F10: the step is 8 h or 4 h).
8. Rate per 8 h (S01) at e: the funding_rate at e (rules 1 to 6) x 8 / the interval at e (rule 7), exact, then rounded once, half away from zero, to 10 decimals (exact for intervals of 1, 2, 4 and 8 h at the file's 8 decimals, F11) (OPEN O1). Empty with the reason of the rate first, then that of the interval. known_at = the later of the two reads' rows. Beside, switched off (.own_interval_off): the rate as given, for the coin's own interval (no interval needed).
9. Side paid (S02) at e: the funding_rate at e (rules 1 to 6): above 0 LONGS_PAY, below 0 SHORTS_PAY, exactly 0 NONE (the longs pay the shorts when the rate is above 0, Q-H2's formula and Binance's alike) (OPEN O2).
10. Next settle (S03) at tau: the funding_timestamp at tau (rules 1 to 6), in microseconds since 1970, as the file gives it (the task's ruling: Z3's next settle is each coin's own funding_timestamp from the Binance reader).
11. Deviation (S05) at tau: for each coin of tau's roster, its Hyperliquid funding_rate, open_interest and index_price at tau (rules 1 to 6, level 261.3 s); the coin is counted when all three have a value, else it carries the first reason of the three in rule 6's order. A counted coin's deviation d = the rate less 0.0000125 (the interest rate alone, HL Q-H2, F9) and its weight w = open interest x index price (HL Q-H2: the oracle price values a position) (OPEN O3). The value: the coins in increasing order of d; the first d at which the running sum of w reaches half the total weight or more (the lower weighted median), exact. Total weight 0: empty ZERO_WEIGHT. No coin counted: empty with their common reason, else ALL_COINS_EMPTY (A1 rule 8); stale when every coin's reason is STALE_VALUE. Coverage beside: the coins counted (A1 O1). known_at = the latest arrival over the counted coins' three rows.
12. Rate (S06) at tau: over the coins of tau's roster whose Hyperliquid funding_rate has a value at tau (rules 1 to 6), the median of their rates: the middle one, and for an even count the mean of the two middle ones, exact. No coin counted, stale, coverage and known_at as rule 11.
13. z (S07) at e: x = S05 at e; the baseline = S05 at the 504 clock hours h (hh:00:00 UTC) with e - 504 h < h <= e (21 days; each hour with its own week's roster); med = the median of the baseline (rule 12's median), MAD = the median of the 504 values |b - med|; z = (x - med) / (1.4826 x MAD) (the robust z: 1.4826 is 1 over the normal's quartile, so that the MAD reads as a standard deviation) (OPEN O4), exact, then rounded once, half away from zero, to 4 decimals. Empty: x empty, its reason (and its stale); fewer than 504 baseline hours valued: NO_BASELINE (OPEN O5); MAD = 0: ZERO_SPREAD. known_at = that of x. Beside, switched off (.partial_base_off): the same z on the valued baseline hours whatever their count (empty NO_BASELINE only when none is valued).
14. Run (S08) at tau: h0 = the last clock hour at or before tau; z(h) = S07 at h. z(h0) empty: empty with its reason; |z(h0)| under 2: 0; else, with s the sign of z(h0), s times the number of hours h0, h0 - 1 h, ... down to h0 - 23 h, in a row from h0, whose z has a value and s x z(h) of 2 or more (the record: "|market funding z| of 2 or more") (OPEN O6: at most 24). known_at = that of z(h0).
15. Flags: DUPLICATE_ROW:<coin> when a row a value is read from is a repeated line (A1 R3); on S05 and S06, the flags of the coins counted and BAD_INPUT:<coin> for a coin left out by BAD_INPUT while others count; S07 carries the flags of x; S08 none. An empty value carries no flag (A1 rule 10, O8).
16. At a fire: a minute-end setting (S03 to S06, S08) gives the last full minute end, with the value at the fire second beside (.fire_second_off); a fire-second setting (S01, S02, S07) gives the value at the fire second (A1 rule 12). S07's baseline at a fire is that of the last full minute (no clock hour lies between them); S08's fire-second value is always its minute-end value.
17. The coins are those of the roster file of the week of the moment read (S05 and S06 at a baseline hour of an earlier week read that week's roster), by their Binance symbols (1000PEPE stays 1000PEPE; its Hyperliquid file is kPEPE); a coin off the roster is ignored. Without a roster file every value at that moment is empty NO_ROSTER (A1 rules 8 and 14).
18. Every file is checked against its expected sha16; a changed file stops the run (REFUSED), and nothing is written (A1 rule 15).
19. The last settle (S10) at tau: T1 = the funding_timestamp at tau by rules 1 to 6, read from row R1 (rule 7's T1 and R1); T0 and its row are rule 7's (the funding_timestamp of the latest good row before R1 in arrival order whose funding_timestamp differs from T1, searched in R1's file, then, when R1's file is the file of the day of tau, in the file of the day before: a missing or broken file there is NO_FILE or BAD_INPUT); the step row R0 = the first good row carrying a funding_timestamp after that row in arrival order (in its file, else the first such row of the next day's file). T0 is a settle when T1 is later than T0 and R0 is received after T0 (Binance moves funding_timestamp 1 s after a settle, F10). Empty: the reason of the T1 read, with its stale; no such row: NO_INTERVAL; T1 not later than T0, or R0 received at or before T0: BAD_INPUT (not a settle). S10 = T0 in microseconds since 1970, as the file gives it (the JUDGE's ruling on FAULT E1, 5 Oct 2026).
20. The rate applied (S09) at tau: the funding_rate on the first good row carrying one at or after R0 in arrival order, in R0's file, received by tau and at most 60.0 s after T0: the first rate the feed gives after the settle (the JUDGE's ruling, 5 Oct 2026), for the coin's own interval, exact, as the file gives it (OPEN O9). None received by tau: NO_VALUE when tau is at most 60.0 s after T0, else LATE_RATE (the first rate after the settle came more than 60.0 s after it, or was lost: it cannot be told from Binance's next forecast, OPEN O8). S09 and S10 are one reading: an empty S10 empties S09 with its reason and stale, an empty S09 empties S10 with S09's reason. known_at (both) = the later of R1's arrival and the arrival of the row the rate is read from; stale only with the T1 read's STALE_VALUE.
21. Beside S09, switched off (.in_force_at_settle_off): edition 1's premise, the rate in force at the settle: the funding_rate at the moment T0 by rules 1 to 6 (the last good row received by T0 that carries one, back into the file of the day before), for the coin's own interval, exact; empty with S09's reason when S09 is empty, else with the reason of that read (and its stale). known_at = that row's arrival.
22. Flags and fires: S09 and S10 carry DUPLICATE_ROW:<coin> when R1 or the row the rate is read from is a repeated line (rule 15). S09 and S10 are minute-end settings: at a fire they give the last full minute end, with the value at the fire second beside (.fire_second_off), and .in_force_at_settle_off of the last full minute end (rule 16).

**Open choices (OPEN: the recommended one first, applied).**
- O1 How a 4 h coin enters the number named 8h (EF.ef_funding_bn_8h). (a) APPLIED: the rate x 8 h / the coin's interval: every coin on one 8 h interval, as the name says, a 4 h coin's rate counted twice (two settles in 8 h). (b) beside, switched off (.own_interval_off): the rate as Binance gives it for the coin's own interval, which mixes 4 h and 8 h rates across coins.
- O2 The side paid (L.funding_against_side). (a) APPLIED: the side that pays at the next settle from the sign of the coin's Binance rate (the venue of the coin settings); a reader with a fire's side reads "against" when that side pays. (b) the Hyperliquid rate's sign.
- O3 The market funding (funding, funding_z, MV_FUNDING_BASE.agg) and its weight. (a) APPLIED: the Hyperliquid hourly rate (the record: "every coin's hourly funding", "the Hyperliquid hourly funding"), weighted by open interest x the oracle price (HL Q-H2's notional). (b) weighted by open interest x the mark price.
- O4 The robust z's scale. (a) APPLIED: 1.4826 x MAD (the MAD read as a standard deviation). (b) the MAD alone (z in MAD units, 1.4826 times larger).
- O5 A baseline with hours missing. (a) APPLIED: the z needs all 504 clock hours of its 21 days (empty NO_BASELINE), the partial z beside. (b) the partial z as the value.
- O6 How far back S08 counts. (a) APPLIED: at most 24 clock hours (a day), so that a value reads only the files of D-22 to D; 24 means 24 or more. (b) without limit, each day's run handed to the next by the day builder.
- O7 The interval at the start of a coin's files (no earlier funding_timestamp in D and D-1). (a) APPLIED: empty NO_INTERVAL, and so S01. (b) the interval taken from the settle's hour (8 h when T1 falls at 00, 08 or 16 UTC), which cannot tell a 4 h coin at those hours.
- O8 How long after the settle its first rate is taken as the rate applied. (a) APPLIED: the row it is read from received at most 60.0 s after the settle (exactly 60.0 s is not over it), else empty LATE_RATE: Binance's rate changes once a minute (F3: 60.0 s between changes at the middle, never below over the 280 coin-days) and its first change after a settle can come 60 s after it (measured by E1F's scan, job 6742, on 6,783 settles of 21 Jun to 21 Jul and 16 to 17 Sep: the first change at 60.0 s at the earliest, received 60.07 s after; every step row 1.04 to 1.36 s after its settle); on 28 Jul the steps came 42 to 167 s late (F10), and there the limit left 19 settles empty LATE_RATE whose first rate after the settle, taken with no limit, differs from Binance's applied rate on 18 of 19 (job 6799). (b) the stream's silence level, 61.0 s (F6): it lets a forecast received between 60.07 and 61.0 s after the settle through. (c) no limit: the first rate of the new period whenever it comes (on a late step, a later forecast).
- O9 The interval of the rate applied (S09). (a) APPLIED: the rate as Binance applied it, for the coin's own interval (Binance's fundingRate history gives it so: a 4 h coin's S09 is its 4 h rate). (b) put on 8 h like S01 (x 8 / the interval).

## 4. Edge cases

Each case is a small planted input and its exact answer (the plant grammar: code/plant_E_v2.py's docstring; the data: registers/EDGES_E1_V3.tsv). Roster BTC and ETH unless said otherwise; times are seconds before (-) or after the minute end m (12:00 of 21 Aug 2026 unless said); a coin-scope answer is BTC's. The background (plant_E_v1, kept in v2): every roster coin's Binance file has a row stamped at every whole second of D-1 and D, received 0.05 s later (the last by m at -0.95), funding rate 0.0001 and funding_timestamp the next settle of an 8 h coin (16:00 of D at m: 1787328000000000); its Hyperliquid file a row every 3 s (the last by m at -2), rate 0.0000125, open interest 1000, oracle and mark 100. With hlbase (plant_E_v2) every roster coin also has a Hyperliquid file on each of D-22 to D-2, a row every 60 s, its rate 0.0000125 plus the listed deviations hour by hour. So a quiet minute gives S01 0.0001, S02 LONGS_PAY, S04 8, S05 0, S06 0.0000125, and S07 and S08 empty NO_BASELINE (no Hyperliquid file before D-1: 36 of the 504 hours valued), S09 0.0001 and S10 1787299200000000 (the 08:00 settle, its first row after at 08:00:01.05).

**Shared with every producer that reads a stream (A1's stream cases, by A1's ids, planted on the derivative ticker):**

| Case | Edge | Planted | Expected |
|---|---|---|---|
| E1 | a changed file | BTC's Binance file of D changed after its sha16 was taken | every setting refused (S09 and S10 too), nothing written |
| E2 | arrival | rate 0.0002 stamped at -1 s, received 5 s after m | S01 0.0001 (known_at -0.95); S02 LONGS_PAY |
| E3 | arrival | the same row received exactly at m | S01 0.0002, known_at 0 |
| E7 | midnight | at 00:00: Binance rate 0.0002 at -30 s, Hyperliquid 0.00002 at -30 s | S01 0.0002, known_at -0.95 (the row of D-1); S03 1787270400000000 (00:00 of D); S04 8 (from 16:00 of D-1); S06 0.00001625, known_at -2; S05 0 |
| E8 | end of day | at 23:59: rate 0.0002 at -30 s | S01 0.0002; S03 1787356800000000 (00:00 of D+1) |
| E9 | stamps | rate 0.0002 at -29.5 s, then no Binance row to m | S01 0.0002, known_at -29.5, not stale; S03 known_at -29.5; S06 known_at -2 |
| E16 | bad row, one coin | roster BTC; a Binance row with open interest -1 at -0.5 s | S01 to S04 empty BAD_INPUT, no flag, not stale; S06 0.0000125 |
| E17 | bad row, two coins | the same on BTC's Hyperliquid file | S05 0 and S06 0.0000125, flagged BAD_INPUT:BTC, coverage 1 |
| E21 | roster | roster 1000PEPE and ETH; 1000PEPE rate 0.0003 (Hyperliquid kPEPE 0.00003); SOL, off the roster, 0.0005 | S01 0.0003; S06 0.00002125; SOL ignored |
| E26 | files | BTC's Binance file of D missing; ETH's Hyperliquid file of D a 20-byte empty gzip | S01 empty NO_FILE, not stale; S06 0.0000125 (ETH reads D-1's last row, 12 h old: STALE_VALUE), coverage 1 |
| E28 | quiet | no planted row | S01 0.0001; S02 LONGS_PAY; S03 1787328000000000; S04 8; S05 0, coverage 2; S06 0.0000125; S07 and S08 empty NO_BASELINE; partial beside: ZERO_SPREAD (36 hours, all 0); S09 0.0001; S10 1787299200000000 |
| E30 | no roster | no roster file | every setting empty NO_ROSTER (S09 and S10 too) |
| E31 | partial | roster BTC, ETH, SOL; SOL's Hyperliquid file of D missing; BTC 0.00002 at -10 s | S06 0.00001625, coverage 2; S05 0, coverage 2 |
| E32 | repeated row | BTC's last Binance row by m written twice | S01 0.0001, S02 LONGS_PAY, S03, S04 8, S09 0.0001, S10 1787299200000000, each flagged DUPLICATE_ROW:BTC |
| E36 | midnight file | at 00:00, BTC's Binance file of D-1 missing | S01, S03, S04, S09, S10 empty NO_FILE |
| E38 | order of reasons | BTC's Binance rows stop from -80 s; a bad row at -5 s | S01 and S02 empty BAD_INPUT (before STALE_VALUE), not stale |
| E39 | flags of a left-out coin | BTC's Hyperliquid rows stop from -300 s and its last row repeated | S05 0 and S06 0.0000125 (ETH), no flag, coverage 1 |
| E40 | flags of an empty value | the same, roster BTC | S05 and S06 empty STALE_VALUE, stale, no flag |
| E47 | known_at | no Binance row from -21 s; 0.0002 at -20 s, 0.0003 at -9.5 s | S01 0.0003, known_at -9.5 |
| E48 | stale | roster BTC; no Binance row after -62 s | S01 to S04, S09 and S10 empty STALE_VALUE, stale; any age beside: 0.0001 |
| E49 | late rows | 0.0002 stamped and received at +10 s | S01 0.0001 at m |
| E50 | a full day | a whole day | 1,440 rows per coin (S01, S09) and for the market (S05, S08) |

A1's other stream cases do not apply here: E4, E5, E6, E22 to E25, E37 and E51 are about the trades feed, E13, E14, E15 and E29 about a liquidation's dollars and side, E18 to E20 about the USDC contract, E12 and E27 are replaced by E1's own boundaries (E63, E64, E77, E78) and roundings (E83, E84).

**E1's own cases:**

| Case | Edge | Planted | Expected |
|---|---|---|---|
| E60 | a 4 h coin | BTC settles every 4 h | S01 0.0002 (own interval beside: 0.0001); S03 1787313600000000 (12:00 of D: the settle now); S04 4; S09 0.0001 and S10 1787299200000000 (the 08:00 settle) |
| E61 | a rate below 0 | rate -0.0003 at -10 s | S01 -0.0003; S02 SHORTS_PAY |
| E62 | a rate of 0 | rate 0 at -10 s | S01 0; S02 NONE |
| E63 | the Binance level, exactly | no background row after -61.05 s; 0.0002 received at -61 s | S01 0.0002, known_at -61, not stale (61.0 s is not over the level); S02 LONGS_PAY |
| E64 | just over it | the same row at -61.000001 s | S01 and S02 empty STALE_VALUE, stale; any age beside: 0.0002 |
| E65 | a settle inside the minute, read at a fire | m 16:00; a fire at +30 s | S03 1787328000000000 (16:00), fire second beside 1787356800000000 (the next, set 1 s after the settle); S04 8, beside 8; S01 0.0001, known_at +29.05 |
| E66 | no earlier settle | funding_timestamp 16:00 of D set at 00:00:00 of D-1, before every row | S04 and S01 empty NO_INTERVAL, not stale; own interval beside 0.0001; S03 1787328000000000; S09 and S10 empty NO_INTERVAL |
| E67 | a step back | funding_timestamp 11:00 of D from -30 s | S04 and S01 empty BAD_INPUT; own interval beside 0.0001; S03 1787310000000000; S09 and S10 empty BAD_INPUT |
| E68 | a restart, the rate stands | rate and funding_timestamp empty on every row from -30 s | S01 0.0001, known_at -30.95, not stale; S02 LONGS_PAY; S09 0.0001, known_at -30.95; S10 1787299200000000 |
| E69 | a restart past the level | the same from -70 s | S01 empty STALE_VALUE, stale, any age beside 0.0001; S03 empty STALE_VALUE |
| E70 | the median of two | Hyperliquid BTC 0.00002 at -10 s | S06 0.00001625, coverage 2; S05 0 (equal weights: ETH's running weight is exactly half) |
| E71 | the median of three | roster BTC, ETH, SOL; BTC 0.00002, ETH 0.00003 at -10 s | S06 0.00002; S05 0.0000075 (SOL 0 holds a third of the weight) |
| E72 | the weight | BTC 0.00002 and open interest 3000 at -10 s | S05 0.0000075 (BTC 300,000 of 400,000); S06 0.00001625 |
| E73 | the oracle price weighs | BTC 0.00002 and oracle 300 at -10 s | S05 0.0000075 |
| E74 | the mark does not | BTC 0.00002 and mark 300 at -10 s | S05 0 |
| E75 | just under half | BTC 0.00002, ETH open interest 999.99 at -10 s | S05 0.0000075 (ETH's 99,999 under half of 199,999) |
| E76 | no weight | every coin's open interest 0 | S05 empty ZERO_WEIGHT, not stale; S06 0.0000125 |
| E77 | the Hyperliquid level, exactly | no BTC Hyperliquid background after -262 s; 0.00002 at -261.3 s | S06 0.00001625, coverage 2, known_at -2 |
| E78 | just over it | the same row at -261.300001 s | S06 0.0000125 and S05 0, coverage 1 |
| E79 | a repeated Hyperliquid row | BTC's last Hyperliquid row by m written twice | S05 0 and S06 0.0000125, flagged DUPLICATE_ROW:BTC |
| E80 | a bad Hyperliquid row, one coin | roster BTC; open interest -1 at -0.5 s | S05 and S06 empty BAD_INPUT, no flag, not stale |
| E81 | every coin out, one reason | no Hyperliquid row of BTC or ETH after -300 s | S05 and S06 empty STALE_VALUE, stale |
| E82 | every coin out, two reasons | BTC no Hyperliquid row after -300 s; ETH's Hyperliquid file of D missing | S06 empty ALL_COINS_EMPTY, not stale |
| E83 | z exactly 2 | hlbase +0.000001 and -0.000001 by turns; both coins 0.0000154652 at -10 s | S05 0.0000029652; S07 2 (median 0, MAD 0.000001), known_at -2; S08 1 |
| E84 | z just under 2 | the same, 0.0000154651 | S07 1.9999 (exactly 1.99993...); S08 0 |
| E85 | z below 0 | the same, 0.0000095348 | S07 -2; S08 -1 |
| E86 | no spread | hlbase 0 | S07 and S08 empty ZERO_SPREAD; partial beside: ZERO_SPREAD |
| E87 | a baseline day missing | the hlbase of E83, no Hyperliquid file of D-10 | S07 and S08 empty NO_BASELINE; partial beside: 0 (480 hours) |
| E88 | a run of three hours | the hlbase of E83; both coins 0.0000154652 from -9,000 s (09:30) | S07 2; S08 3 (10:00, 11:00 and 12:00) |
| E89 | the run at its limit | the hlbase of E83; both coins 0.0001125 from -95,400 s (09:30 of D-1) | S07 33.3873 (99 / 2.9652: median 0.000001, MAD 0.000002); S08 24 (the run is 27 hours) |
| E90 | z at a fire second | the hlbase of E83; both coins 0.0000154652 at +20 s; a fire at +30 s | S07 2; S05 0, fire second beside 0.0000029652; S06 0.0000125, beside 0.0000154652; S08 0, beside 0 |
| E91 | a fire exactly at a minute end | Binance 0.0002 at -30 s; a fire at +0 s | S01 0.0002; S03 1787328000000000, fire second beside the same |
| E92 | the day before not touched | m 01:00; BTC's Binance file of D-1 missing | S04 8 (the step found in D at 00:00:00.05); S01 0.0001; S03 1787299200000000 (08:00); S09 0.0001; S10 1787270400000000 (00:00) |
| E93 | the day before needed and missing | m 01:00; BTC's Binance file of D-1 missing; funding_timestamp 08:00 of D set at 00:00:00 of D | S04 and S01 empty NO_FILE; S03 1787299200000000; own interval beside 0.0001; S09 and S10 empty NO_FILE |
| E94 | no value yet | at 00:00, BTC's Binance file of D-1 has only its header | S01, S03, S09 and S10 empty NO_VALUE, not stale |
| E95 | the rate applied is the first after the settle | m 16:01; rate 0.0003 at -90 s; 0.0002 on a row stamped and received at -59 s (16:00:01.000, the first row of the next period) | S09 0.0002, known_at -0.95, not stale; S10 1787328000000000 (16:00); in force at the settle beside: 0.0003 |
| E96 | a fire after the settle | m 16:00; 0.0003 at -30 s; 0.0002 at +1 s; a fire at +30 s | S09 0.0001 and S10 1787299200000000 (the 08:00 settle: at 16:00:00 the next period is not yet received); fire second beside: S09 0.0002, S10 1787328000000000 |
| E97 | a fire at the arrival of the first row after the settle | m 16:00; 0.0002 stamped +1 s, received +1.02 s; a fire at +1.02 s | S09 0.0001, S10 1787299200000000; fire second beside: S09 0.0002, S10 1787328000000000 |
| E98 | a fire just before it | the same; a fire at +1.019999 s | S09 0.0001, S10 1787299200000000; fire second beside the same |
| E99 | the limit, exactly | m 16:02; no background row received between -121 s and -59 s; 0.0002 at -60 s (60.0 s after the 16:00 settle) | S09 0.0002, known_at -0.95; S10 1787328000000000; in force at the settle beside: 0.0001 |
| E100 | just over it | the same row at -59.999999 s (60.000001 s after the settle) | S09 and S10 empty LATE_RATE, not stale; beside: empty LATE_RATE |
| E101 | the first row after the settle carries no rate | m 16:01; Tardis's state re-created at -59.5 s, the rate empty; 0.0002 at -30 s | S09 0.0002 (the first rate after the settle, 30 s after it); S10 1787328000000000; in force beside: 0.0001 |
| E102 | read before that rate arrives | m 16:00; the rate empty from +0.5 s; 0.0002 at +30 s; a fire at +10 s | S09 0.0001, S10 1787299200000000; fire second beside: S09 and S10 empty NO_VALUE |
| E103 | the next settle moves before its settle | funding_timestamp 20:00 of D from -30 s | S03 1787342400000000; S04 4 (rule 7); S09 and S10 empty BAD_INPUT (not a settle), not stale |
| E104 | a 4 h coin's rate applied | m 12:01; BTC settles every 4 h; 0.0004 at -59 s | S09 0.0004 (its own 4 h rate, OPEN O9); S10 1787313600000000 (12:00); S01 0.0008, own interval beside 0.0004 |
| E105 | at 00:00 the settle is in the day before | m 00:00; 0.0003 at -28,799 s (16:00:01 of D-1) | S09 0.0003, known_at -0.95; S10 1787241600000000 (16:00 of D-1); in force beside: 0.0001 |
| E106 | the first row of D opens the period | m 00:01; no background row received between -61 s and -59 s | S09 0.0001; S10 1787270400000000 (00:00 of D, the step from the last row of D-1) |
| E107 | the same, the day before missing | the same; BTC's Binance file of D-1 missing | S04, S09 and S10 empty NO_FILE |
| E108 | a forecast after the settle | m 16:03; 0.0002 at -179 s (16:00:01); 0.0005 at -119 s (16:01:01) | S01 0.0005; S09 0.0002; S10 1787328000000000; in force beside: 0.0001 |
| E109 | a step back received after its settle | m 16:01; Tardis's state re-created at -60.5 s, the funding_timestamp empty; funding_timestamp 15:00 of D from -30 s (16:00:30) | S03 1787324400000000 (15:00); S04, S09 and S10 empty BAD_INPUT (T1 not later than T0 = 16:00, the step row received after T0), not stale |

## 5. Test cases (run in the test step)

| Test | What runs | Passes when |
|---|---|---|
| T1 Edge cases | each case planted as real files (code/plant_E_v2.py), run through code/prod_E1_v2.py: day() at m, at() at a fire (code/prove_E1_v2.py) | every setting the case is about gives its exact answer, flags, stated stamps and variants; a changed file stops the run (REFUSED) |
| T2 Two readings | each case through the independent reading (code/oracle_E1_v4.py), before building: code/edges_check_v14.py --card | it equals the hand answer; the checker's self-test holds |
| T3 Real days | 17 Sep 2026, 20 and 21 Jul 2026: S09, S10 and S09.in_force_at_settle_off of every roster coin at every minute end against the independent reading of rules 19 to 21 on the raw files (oracle_E1_v4.real_settle); S09 and S10 against Binance's fundingRate history on 20 and 21 Jul (the extcheck files): at every minute end S09 is the history's rate of the settle S10 names, and every settle of the history is named; S01 to S08 equal to edition 1's built rows | 0 differences; every difference explained to the row |
| T4 Stamps and empties | every value of the real day | the 8 stamps filled through stamp_rows; empty never 0; known_at never after as_of |
| T5 Same bytes | day() of 17 Sep run twice | the same hash |
| T6 Levels | from T3 | the per-coin and market scale written into part 1 (not in this pass) |

Breaks (step 3): one rule of the producer changed in memory in every worker, the cases it touches run; every break must fail.

**Results (E1F, 5 Oct 2026; edition 2 = code/prod_E1_v2.py c308421889b31bb7, wrapping prod_E1_v1.py b9d01d805c0a25f0):**

| Test | Result |
|---|---|
| T2 | job 6772: code/edges_check_v14.py (e19171305bb52189) --producer E1 --tag E1 --card ../registers/CARD_E1_V3.md --selftest, reading code/oracle_E1_v4.py (fa83d8db03262d34), EDGES_E1_V3.tsv (49daca9686b46bbd), SETTINGS_E1_V2.tsv (4a6ca80589c0b7e1): SELFTEST ALL EXPECTATIONS HOLD; EDGES E1: 72 cases, 10 settings: PASS (245.9 s) |
| T1 | job 6772: code/prove_E1_v2.py (bdfbd0a1412cda78): 72 cases planted by code/plant_E_v2.py (511b40627f83843a) and run through prod_E1_v2: PASS (141.1 s; plants ${DATA_DRIVE}/judge_scratch/work_E1F/plants_T1_r1) |
| Breaks | job 6772: 16 of 16 caught, each applied in every worker (a Pool initializer; edition 2's rules by one line of prod_E1_v2.py replaced and recompiled in each process): edition 1's level62 (3 differences), stale_ge (6), robust_off (7), upper_median (1), interval_8h (3), run23 (1), lookahead5 (3); edition 2's old_rule (5), rate_at_e (1), late61 (3), late_ge (4), no_limit (3), no_settle_check (2), step_back_ok (2, caught by E109 only), no_day_before (4), variant_at_e (2) |
| T3 20 Jul | job 6774: S01 to S08 (the 13 names of edition 1) equal row for row to edition 1's built file volat_l0b/20260720/E1.tsv.gz (442,080 rows, 0 differ); S09, S10 and S09.in_force_at_settle_off of the 50 roster coins at 1,440 minute ends against oracle_E1_v4.real_settle on the raw Tardis files: 216,000 values, 0 differ; against Binance's fundingRate history (extcheck/20260720 and 20260721/funding): 201 settles of 20 Jul, 201 named by S10, S09 equal at 201 of 201; 72,000 minute ends equal, 0 different, 0 empty; edition 1's premise (the variant) differs at 106 of 201 (EXT's count) |
| T3 21 Jul | job 6774: S01 to S08 equal to volat_l0b/20260721/E1.tsv.gz (442,080 rows, 0 differ); 216,000 values of S09, S10 and the variant, 0 differ; history: 201 settles, 201 named, S09 equal at 201 of 201, 72,000 minute ends equal, 0 different; edition 1's premise differs at 93 of 201 (EXT's count) |
| T3 17 Sep | job 6774: S01 to S08 equal to volat_l0b/20260917/E1.tsv.gz (424,800 rows, 0 differ); 207,360 values of S09, S10 and the variant on 48 coins, 0 differ (no Binance history held for Sep) |
| T3 28 Jul | job 6774 (F10's late 08:00 settle, S09 and S10 only, code/t3_settle_only: work_E1F/t3_settle_only_v1.py 0fc260f98807ffb8): 207,360 values on 48 coins, 0 differ; S09 at the minute ends: 57,580 valued, 4,765 STALE_VALUE, 6,775 LATE_RATE (19 coins whose 08:00 step came more than 60.0 s after the settle, until their next settle) |
| T4 | job 6774: every row stamped through stamp_rows, 0 faults: 658,080 rows on 20 Jul, 658,080 on 21 Jul, 632,160 on 17 Sep |
| T5 | job 6774: day() twice the same hash (prove_E1_v2.digest): 20 Jul fb2fee885fb5a7af, 21 Jul b5bd1e80533948d9, 17 Sep 9946db39b5ed1f7f |
| O8's measure | job 6742 (work_E1F/scan_settles_v2.py 657cac67142ae616): 6,783 steps of funding_timestamp on every symbol-day of 21 Jun to 21 Jul and 16 to 17 Sep held in packs: every one a settle, 1.04 to 1.36 s after it (stamped 1.000 to 1.085 s after), every step row with a rate; the first rate after the settle equal to Binance's history at 975 of 975 settles of 17 to 21 Jul (edition 1's premise at 519 of 975); the first change of the rate after a settle at 60.0 s at the earliest (received 60.07 s after) |
| History beyond T3 | job 6799 (work_E1F/fetch_hist_v1.py 8c009a81ed5b5b46, hist_check_v2.py c8d7f6bb1bbb2099; Binance fundingRate history fetched: work_E1F/hist/FETCH_20260728.tsv and FETCH_20260917.tsv, 48 symbols each, HTTP 200): 17 Sep: 189 settles, 189 named by S10, S09 equal at 189 of 189; 28 Jul: 192 settles, 173 named, S09 equal at 173 of 173, 19 empty LATE_RATE (their 08:00 step more than 60.0 s after the settle); for those 19 the first rate after the settle with no limit differs from the applied rate on 18 of 19 (equal only on ASTER, at the 0.00005 cap) |
| T6 | not in this pass |
