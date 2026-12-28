# C7 market_dial: the card (edition 2)

Producer C7: 8 metrics in 8 settings. Status: defined, built and tested (the JUDGE lane, 5 Oct 2026; part 5). Edition 2 = edition 1 (9c74d06a37c91f4d) with the scale measured on 17 Sep (part 1) and the test results (part 5); no rule changed. Written from registers/BRIEF_C7_V1.md (its section 6 ignored; registry PRODUCER_REGISTRY_V4.tsv@a89929017940c642), registers/SOURCE_SPEC_book_ticker_V2.md and C4's card (registers/CARD_C4_V2.md, its rules cited as "C4 rule n").

**What the record says.** The brief names the producer "MARKET DIAL over a window (name only: to check)", its reads "to check" and no stream. Its metrics carry the record's meanings (e1 definitions): dial_1m, dial_5m, dial_10m, dial_15m, dial_30m, dial_1h: "The median across roster coins of each coin's <window> high-low range, in percent"; dial_2h: "The engine's band dial: the median across roster coins of each coin's 2-hour high-low range, in percent (rb0 under 0.7, rb1 0.7 to 1.1, rb2 1.1 and up)"; dial_pct30d: "the 2-h dial as a 30-day percentile" (status NO-READING, no reader). So the record defines the dial: C7 is built. What it leaves open (the price whose range is taken, the percent's base, the median of an even count, the 30-day history) is OPEN in part 3, ruled by the JUDGE. Stream (O1, the JUDGE's ruling): book_ticker, the mid of each coin's top, read through code/prod_reader_book_ticker_v2.py; quotes beside, switched off, through code/prod_reader_quotes_v2.py. Built on it: C6's heat (dial_15m over dial_2h).

## 1. Purpose and meaning

**What it is.** How wide the market is moving over a window: for each roster coin, the high-low range of its price over the last 1, 5, 10, 15 or 30 minutes, 1 or 2 hours, in percent of its low; the dial is the median of those ranges across the roster. dial_pct30d would place the 2-hour dial among its own last 30 days.

**What it is used for.** Is the whole market quiet or wild now, at several horizons.

**How to read it.**
- A dial is a percent: 0.3 = the middle coin moved 0.3 percent from its low to its high in the window. 0 = the middle coin's top did not move: a value, not empty.
- It is the middle coin, not the sum: one coin's spike moves the dial only if it moves the middle.
- Empty: NO_ROSTER without a roster file; when no coin has a range (each coin's top not known through the window, or its file missing), the coins' common reason, else ALL_COINS_EMPTY; dial_pct30d is empty NO_HISTORY (rule 9). Never read empty as 0.
- At a fire, every dial shows the last full minute (they are minute readings), the window ending at the fire beside.
- Values are rounded once to 6 decimals and written without trailing zeros.

**Who reads it.** Left out of this copy: which of our strategies and labels read these settings, and how. (The empty lines keep the line numbers that other documents name.)



















**The five decisions.** Left out of this copy: which setting helps with the entry, the side, fade or ride, the exit and the why. Every card has to say it for all five. (The empty lines keep the line numbers.)









**The settings.** Every metric of the brief is in exactly one setting.

| Setting | Kind | Window | Scope | Read at | Metrics |
|---|---|---|---|---|---|
| S01 | dial | 60 s | market (roster) | minute end | dial_1m |
| S02 | dial | 300 s | market | minute end | dial_5m |
| S03 | dial | 600 s | market | minute end | dial_10m |
| S04 | dial | 900 s | market | minute end | dial_15m |
| S05 | dial | 1,800 s | market | minute end | dial_30m |
| S06 | dial | 3,600 s | market | minute end | dial_1h |
| S07 | dial | 7,200 s | market | minute end | dial_2h |
| S08 | percentile of S07 | 30 days | market | minute end | dial_pct30d |

**The scale and the limits** (T6, measured on 17 Sep 2026 by prod_C7_v1 over the 48 roster coins at every minute end, job 5037), in percent.

| Setting | 5th / 50th / 95th percentile | Lowest to highest |
|---|---|---|
| S01 dial_1m | 0.052 / 0.097 / 0.208 | 0.028 to 0.361 |
| S02 dial_5m | 0.171 / 0.260 / 0.477 | 0.114 to 0.950 |
| S03 dial_10m | 0.261 / 0.387 / 0.691 | 0.193 to 1.207 |
| S04 dial_15m | 0.340 / 0.490 / 0.894 | 0.232 to 1.332 |
| S05 dial_30m | 0.480 / 0.731 / 1.301 | 0.423 to 1.746 |
| S06 dial_1h | 0.693 / 1.073 / 1.918 | 0.610 to 2.405 |
| S07 dial_2h | 1.111 / 1.512 / 2.623 | 1.028 to 2.951 |
| S08 dial_pct30d | empty NO_HISTORY at all 1,440 | |

- No value of 17 Sep is empty (every coin's top known through every window).
- The readers' floors sit low against this scale (for the owner, not changed here): dial_15m's 5th percentile is 0.340, above chop_range_pct and big_normal (0.3), so WHY-DRIVER/CHOP and HOW-BIG/NORMAL or above would hold at nearly every minute of 17 Sep; dial_2h never went under 1.028, so the engine's bands (rb0 under 0.7, rb2 from 1.1) would read rb1 or rb2 all day. The floors came with the old dial (the brief: "SMALL fires' median 0.28"); old values are never a source, so they are put to the owner with this scale.

## 2. Inputs and outputs

**Inputs**, for a day D:

| Input | File | Days read |
|---|---|---|
| each roster coin's top of the book | book_ticker_<SYMBOL>_<YYYY-MM-DD>.csv.gz | D, and D-1 for a window that starts in D-1 (C4 rule 5) |
| beside: the top Tardis rebuilds from the depth stream | quotes_<SYMBOL>_<YYYY-MM-DD>.csv.gz | the same |
| roster | knowledge/roster/ROSTER_<monday>.csv | the week of D |
| the moment e | given by the caller (a fire second) | |

Store: Expansion disk, volat_archive/pulled_20260910_eramap/tardis/binance-futures (paths_v1.STORE). No trades, liquidation or book_snapshot_25 file is read.

**Outputs**, per setting:
- For the market: a value at each of the 1,440 minute ends of D (00:00 to 23:59) and at any moment the caller names: a decimal (percent) rounded once to 6 places and written without trailing zeros, or empty with its reason.
- With every value, the 8 stamps and the flags:

| Stamp | Content |
|---|---|
| producer | C7, its two readers, the stamper and the settings file, each with sha16 |
| source | every file read, each with sha16 (the day's manifest) |
| as_of | e |
| known_at | the latest arrival among the rows in force at the samples of the coins counted (rule 7); for an empty value, e |
| age_at_entry | at a fire: the fire second less as_of |
| max_staleness | 30 s: the oldest top a known sample allows (C4 rule 3) |
| stale | true when the value is empty because every coin's top went silent (TOP_HOLE) |
| empty_reason | none, or the reason |

- Beside, switched off: the window ending at the fire for every dial read at a fire (.fire_second_off, V-FIRE); the same rules on the quotes stream for S01 to S07 (.quotes_off, V-QUOTES).
- Empty reasons: NO_ROSTER, NO_FILE, TOP_HOLE, ALL_COINS_EMPTY, NO_HISTORY.
- Flags: BAD_ROW.
- NO_ROSTER, NO_FILE and ALL_COINS_EMPTY are A1's; TOP_HOLE and BAD_ROW are C4's. New: NO_HISTORY (the value needs days of the producer's own values that have not been built).

## 3. Where the information comes from, and how it is processed

**Source.** The book_ticker stream as C4's card part 3 says it (SOURCE_SPEC_book_ticker_V2.md: a row is one bookTicker message, timestamp = E, local_timestamp = the arrival; a day's file reads as cut by arrival, F4; a silence over 30 s is a feed hole, F7). Read only through prod_reader_book_ticker_v2.py (prod_reader_quotes_v2.py beside). Moments are whole microseconds.

**Processing.** Each line is a requirement; its ruling is in brackets.
1. For each roster coin, its top at the whole-second samples e, e - 1 s, ..., e - W of the window: C4 rules 1 to 5 word for word (the top in force, the mid, the 30 s known rule, the files). A coin whose top is not known at every sample is out, its reason TOP_HOLE; a coin with a needed file missing is out, its reason NO_FILE (checked first).
2. A coin's range: high and low = the largest and smallest mid at those W + 1 samples; range = (high - low) / low x 100, in percent, exact (O2, O5).
3. The dial (S01 to S07): the median of the ranges of the coins not out: the middle one when their number is odd, the mean of the two middle ones when it is even; exact, rounded once to 6 decimals, half up (O3, O6). W: 60, 300, 600, 900, 1,800, 3,600 and 7,200 s.
4. No coin in: empty with the coins' common reason when they share one, else ALL_COINS_EMPTY; stale when every coin is out for TOP_HOLE (A1 rule 8). No roster file: every value empty NO_ROSTER.
5. The coins are those of the week's roster file, read by their Binance symbols (1000PEPE stays 1000PEPEUSDT); a coin off the roster is ignored (A1 rule 14).
6. Every dial is read at the minute end (the brief: baseline minutes): at a moment e, the last full minute (the minute end at or before e), with the window ending at e beside, switched off (C4 rule 14). The day call gives every setting at the 1,440 minute ends.
7. known_at: the latest arrival among the rows in force at the samples of the coins counted; for an empty value, e.
8. Bad rows are skipped (C4 rule 1); a value is flagged BAD_ROW:<coin> for each coin counted that has a bad row stamped from e - W to e and received by e (C4 rule 12); a coin out and an empty value carry no flag (A1 rule 10).
9. dial_pct30d (S08): the place of S07 among its own values of the 30 days before. Until C7 has been run over those 30 days, every S08 value is empty NO_HISTORY, not stale (O4).
10. Every file is checked against its expected sha16; a changed file stops the run, and nothing is written (A1 rule 15).
11. Beside, switched off: the quotes stream by the same rules for S01 to S07 (.quotes_off). Rules 1, 7 and 8 hold for it.
12. The day D runs 00:00 to 24:00 UTC; its minute ends are 00:00 to 23:59 (C4 rule 17).

**OPEN choices** (the recommended one first, applied; the JUDGE ruled each as recommended, 5 Oct 2026, for the owner to confirm).
- O1 The price whose range is taken (the record names none, its stream "to check"). A (applied): the mid of book_ticker, the top the JUDGE ruled for the market-motion producers (C4, C6, C12): continuous, and the same range as C6's pos_6h. B: the traded prices (a bar's high and low) through prod_reader_trades_v1.py: not carried (plant_Q3_v1 plants no trade price, so no case could hold it).
- O2 The percent. A (applied): (high - low) / low x 100, the move from the low to the high. B: ln(high / low) x 100. C: over the mid at e.
- O3 The median of an even number of coins. A (applied): the mean of the two middle ranges. B: the lower of the two.
- O4 dial_pct30d. A (applied): empty NO_HISTORY until C7 runs over the 30 days before D (the record names no reader; its status is NO-READING). B: the percentile among the days available.
- O5 The samples. A (applied): whole seconds (C4 rule 4). B: every row (the tick high and low).
- O6 A coin out. A (applied): left out, the median of the coins counted (A1's market of the coins seen, O1). B: the dial empty unless every roster coin is in.

## 4. Edge cases

Each case is a small planted input and its exact answer, written as data in EDGES_C7_V1.tsv (the plant grammar: code/plant_Q3_v1.py's docstring, read by code/oracle_C7_v1.py). The background is C4's (CARD_C4_V2 part 4): every roster coin has in both streams a row at second 5 of every 10 s of D-1 and D (and the end of D-2), received at its stamp, its mid 100 until a planted change. Day D = 2026-08-21, m = 12:00 unless said; roster BTC and ETH unless said (two coins: the dial is the mean of their two ranges); times are seconds from m. One coin moved from 100 to 101 has a range of 1 percent.

**Shared: A1's stream cases, by A1's ids, planted on the book_ticker stream:**

| Case | Edge | Planted | Expected |
|---|---|---|---|
| E1 | a changed file | BTC's book_ticker file of D changes after its sha16 is taken | every setting refused |
| E2 | arrival | BTC to 101 at -0.5 s, received 5 s after m | S01 0 (known_at -5) |
| E3 | arrival | the same move received exactly at m | S01 0.5 (known_at 0) |
| E4 | a coin silent | no BTC row between -105 and -55 s; ETH to 101 at -30.5 s | BTC out (TOP_HOLE): S01 and S02 1, ETH alone |
| E7 | midnight | at 00:00, BTC to 101 at -30.5 s (in D-1) | S01 0.5; S07 0.5 |
| E8 | end of day | at 23:59, BTC to 101 at -30.5 s | S01 0.5 |
| E9 | stamps | no move | S01 0, known_at -5; S08 empty NO_HISTORY, known_at 0, not stale |
| E16 | a bad row | a crossed BTC row at -30 s | S01 0 flagged BAD_ROW:BTC |
| E21 | roster | roster 1000PEPE and ETH; 1000PEPE (read as 1000PEPEUSDT) to 101 at -30.5 s | S01 0.5 |
| E21a | a coin off the roster | SOL to 101 at -30.5 s; SOL is not on the roster | S01 0 |
| E26 | files | BTC's book_ticker file of D missing | BTC out (NO_FILE): S01 0, ETH alone |
| E26a | files, every coin | BTC's and ETH's files of D missing | S01 empty NO_FILE, not stale |
| E28 | quiet | no planted row | S01 to S07 0; S08 empty NO_HISTORY |
| E30 | no roster | no roster file | S01 empty NO_ROSTER |
| E38 | order of reasons | both files of D missing and the silence of E4 on BTC | S01 empty NO_FILE (BTC's NO_FILE before its TOP_HOLE) |
| E40 | flags of an empty value | a crossed BTC row at -30 s; no BTC or ETH row between -105 and -55 s | S01 empty TOP_HOLE, no flag |
| E47 | known_at | BTC to 101 at -4 s (received -3 s), ETH to 101 at -2.5 s (received -2 s) | S01 1, known_at -2 |
| E48 | stale | no BTC or ETH row between -105 and -55 s | S01 empty TOP_HOLE, stale |
| E49 | late rows | BTC to 101 at +0.5 s | S01 0 |
| E50 | a full day | a whole day | 1,440 rows each for S01, S07 and S08 |

**C7's own cases:**

| Case | Edge | Planted | Expected |
|---|---|---|---|
| E60 | one coin moves | BTC to 101 at -30.5 s | S01 to S07 0.5 (the mean of 1 and 0) |
| E61 | the middle of three | roster BTC, ETH, SOL; BTC to 101, ETH to 102 at -30.5 s | S01 1 (the middle of 0, 1, 2) |
| E62 | the window start | BTC to 101 exactly at -60 s | S01 0 (seen at the first sample: no range); S02 0.5 |
| E63 | just inside | BTC to 101 at -59.5 s | S01 0.5 |
| E66 | mixed reasons | the silence of E4 on BTC; ETH's file of D missing | S01 empty ALL_COINS_EMPTY, not stale |
| E67 | the percent's base | BTC to 99 at -30.5 s | S01 0.505051 (BTC 100 / 99 percent, the mean with 0: 50 / 99) |
| E68 | at a floor | BTC and ETH to 100.3 at -30.5 s | S01 0.3 (HOW-BIG/NORMAL and WHY-DRIVER/CHOP start here) |
| E68a | at a floor | BTC and ETH to 101.2 at -30.5 s | S01 1.2 (HOW-BIG/EXTREME starts here) |
| E73 | a fire | BTC to 101 at +20.5 s; a fire 30 s after m | S01 0 (the last full minute); the fire second beside 0.5 |
| E74 | quotes beside | BTC to 101 at -30.5 s in quotes only | S01 0; beside 0.5 |
| E77 | the 2 h window | BTC to 101 at -7,000.5 s | S06 0; S07 0.5 |

## 5. Test cases (run in the test step)

| Test | What runs | Passes when |
|---|---|---|
| T1 Edge cases | each case planted as real files (plant_Q3_v1.py), run through the producer (prove_C7_v1.py): day() at m, at() at a fire | every exact answer, flag, stated stamp and variant; the changed file refused |
| T2 Two readings | each case through oracle_C7_v1.py: edges_check_v14.py --card --selftest | ALL EXPECTATIONS HOLD; EDGES PASS |
| Breaks | one rule changed in memory (the window start, the percent's base, the median of an even count, a coin out) | every break fails a case |
| T3 Real day | 17 Sep: S01 to S07 and the quotes beside at every minute end over the 48 coins, against oracle_C7_v2.real_day on the runner | equal; every difference explained |
| T4 Stamps and empties | every value through stamp_rows | the 8 stamps filled; empty never 0; known_at never after as_of |
| T5 Same bytes | day() run twice on 17 Sep | the same hash |
| T6 Levels | from T3 | the scale written into part 1 (a later edition) |

**Results (the JUDGE lane, 5 Oct 2026).**
- T2: edges_check_v14.py --producer C7 --tag C7 --card ../registers/CARD_C7_V1.md --selftest: SELFTEST: ALL EXPECTATIONS HOLD; EDGES C7: 31 cases, 8 settings: PASS (5.8 s).
- T1: prove_C7_v1.py: T1 C7: 31 cases planted (9.9 s) and run through prod_C7_v1 from EDGES_C7_V1.tsv: PASS (14.5 s, workspace, 4 workers).
- Breaks (prove_C7_v1.py --break): B1 the window without its first sample: FAIL (1, E63); B2 the percent of the high: FAIL (24); B3 the lower middle of an even count: FAIL (42); B4 a coin out counted as 0: FAIL (8). Every break caught.
- Planted check of the real-day reading: oracle_C7_v2.real_day on the planted E61 and E4 against day(): 21,600 of 21,600 equal each.
- T3 (job 5037 on the runner): every dial and its quotes beside at every minute end of 17 Sep, over the 48 roster coins, against oracle_C7_v2.real_day (the reading on the raw rows, written apart): 21,600 values compared, 0 differ: PASS.
- T4: 21,600 values stamped, 0 faults: PASS.
- T5: day(20260917) twice: 78d4f7fe5c80eb91 both, manifests equal: PASS.
- day() timed on the runner (12 workers): 21,600 rows in 15 names in 11.5 s (6.2 s the second time).

## Edition 1, card V3: the FRESH POOL driver (A1E for the JUDGE, 7 Oct 2026 14:0xZ, PAPER F258; FOR A1E 13:23:53Z (2): C7 14.4 GB to 6 GB at most, byte-identical)

CARD_C7_V3 = CARD_C7_V2 (39cd63ef724c3106, above, unchanged) with this section only. The edition is unchanged (code/prod_C7_v1.py f30d00345f21806a, its rules, settings and tests T1 to T4 above). Only the driver changes: work_A1E/speed/clk/drive_l0b_C7_v1f1_day.py f4853d300837db8d = work_DB2/drivers_v1/drive_l0b_C7_day.py 4f271ebced3635af (through drive_l0b_C7_v1w1_day.py 73dabd64175a1be8, workers 8 -> 1) with the edition's own pool path (workers 2) taking a FRESH POOL: one process at a time, each child serving ONE coin (maxtasksperchild=1) and then replaced, so a coin's packs and arrays leave memory with its process. The edition's jobs, its map (chunksize 1, results in order) and every value are unchanged.

Why: with workers 8 the pool held up to 8 coins' packs at once (pool peak 14,428 MB on 21 Jul); with one process for all coins the resident size climbs coin after coin (job 9095: about 2.5 to 3 GB kept after the BTC pack is gone; 7,634 MB on 20 Jul).

T5 (job 9100, the bodies, header and rows, against the built days): 20 Jul r7 EQUAL e4446be301804cf0 (93.8 s wall, cpu 35.7 s; largest process 5,002 MB: the BTC child 4,770 MB, the parent 273 MB); 19 Jul r6 EQUAL 4131c239a0f74686 (46.2 s wall; largest process 2,567 MB: child 2,448 MB, parent 298 MB). Workers 1 without the fresh pool (job 9075): 20 Jul 83.6 s, 7,634 MB; 19 Jul 61.1 s, 3,274 MB, both EQUAL.

Cost: one coin at a time, so the wall is longer than with 8 workers (pool 21 Jul: 26.9 s wall, cpu 32 s); most of the wall is the readers' checksum reads of the raw files (cpu 35.7 s of 93.8 s on 20 Jul, run alone).

INSTALL PASS C7 prod_C7_v1.py f30d00345f21806a T1 PASS T2 PASS T3 PASS T4 PASS T5 PASS jobs 9100
(T1 to T4: the edition's own, above, unchanged; T5: job 9100 on 20 Jul r7 and 19 Jul r6.)

## Card V4: two lean fresh processes (A1E for the JUDGE, 7 Oct 2026 14:3xZ, PAPER F258; FOR A1E 13:23:53Z (2): 6 GB at most, and a shorter wall than V3's one process)

CARD_C7_V4 = CARD_C7_V3 (98a7ce91d835909c, above, unchanged) with this section only. The edition is unchanged (code/prod_C7_v1.py f30d00345f21806a). The driver: work_A1E/speed/clk/drive_l0b_C7_v1r2_day.py e72c4c9b4228da98 = drive_l0b_C7_v1f1_day.py f4853d300837db8d (V3's) with TWO fresh processes at a time (each still one coin, then replaced) and each process (the parent too) running work_A1E/speed/clk/lean_clock_v2.py be22a9882bdc13d9 (its pool initializer):
- prod_C4_v1._apply (rule 1, the top in force) computed in chunks of 4,194,304 rows: the same answer (for each sample, the largest file index among the good rows with max(stamp, arrival) at or before it; none: no top), without the whole-file temporaries (good indices, keys, their stable argsort, sorted keys, running maximum: about 40 bytes a row). Checked against the rule's own code on 300 random files and BTC's 1,755,221 quote rows of 20 Jul: 0 differ.
- before a stream reader (prod_reader_book_ticker_v2, prod_reader_quotes_v2) loads a day pack, the freed memory the allocator still holds is given back to the system (macOS malloc_zone_pressure_relief: a hint to the allocator; no value changes). A child reads 2 or 3 days of packs one after another, and macOS counted the packs already let go in its resident size.

T5 (job 9151, the bodies, header and rows, against the built days): 20 Jul r7 EQUAL e4446be301804cf0 (62.1 s wall, cpu 72 s; process group peak 4,118 MB summed as day_build does, largest child 2,355 MB, parent 282 MB); 19 Jul r6 EQUAL 4131c239a0f74686 (40.2 s, group 2,351 MB, largest child 1,213 MB). The bound: 2 children of at most about 2.4 GB and the parent 0.3 GB: about 5.0 GB. Three at a time (job 9145: 60.6 s and 36.2 s, group 5,048 and 2,681 MB, bodies EQUAL) is faster but could pass 6 GB when the big coins meet.

INSTALL PASS C7 prod_C7_v1.py f30d00345f21806a T1 PASS T2 PASS T3 PASS T4 PASS T5 PASS jobs 9151
(T1 to T4: the edition's own, above, unchanged; T5: job 9151 on 20 Jul r7 and 19 Jul r6.)
