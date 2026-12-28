# A2 liq_breadth: the card (edition 4)

**Edition 6 (CLK for the JUDGE, 6 Oct 2026 22:2xZ, board p4b)** = CARD_A2_V5.md (024d29127973c132) with one rule, 22, the clock, and A1 through the one loader (FOR CLK 21:41:50Z (2)); code/prod_A2_v5.py, SETTINGS_A2_V3.tsv. Nothing else changed.

**Edition 5 (A1E for the JUDGE, 6 Oct 2026, board PLAN_v54 item 2f)** = CARD_A2_V4.md (e7fdbc74e9f13918) with this one line: A1 is computed through A1's edition in force, code/prod_A1_v2.py c9f813ba60f4ac20 (CARD_A1_V4.md rule 16: every A1 value at a moment when the whole market's liquidation stream has been silent over T = 960 s is stale), so the A1 rows A2 computes inside itself carry A1's own file's stale stamp (registers/A1_EDITION_USE_V1.md 8cb0638a01931ed5); producer code/prod_A2_v2.py e68b9416c8037df7; every rule, setting, case and answer unchanged.

Producer A2: 6 metrics in 6 settings. Built on A1 liq_dollars (A1's coin settings S03, S04, S08, S09, and S05, S06 for two variants); A2 reads no stream file itself, A1 reads the liquidations and trades files for it. Status: defined; built in code/prod_A2_v1.py; tested in part 5. A bare S01 to S06 is an A2 setting; an A1 setting is always written "A1 S03".

Edition 2 = edition 1 with the JUDGE's rulings of its ten open choices (4 Oct 2026): A, B, D, E, F, G, H, I and J as edition 1 recommended; C ruled differently: the z baseline is the 30 s count at the 360 minute ends in [e - 6 h, e), e left out, not every second (the every-second baseline costs 21,600 counts per value; the minute ends are A1's own rows). With C: n = 360 (rule 10), the baseline is A1's day rows (rules 11, 15), the far and near edges are minute ends (cases N6, E23 to E26), the old V4 is now the value and V5 is restated (part 2). Every case is now planted as raw liquidation and trades rows run through A1 (part 4), and the case ids are E and N. No measured number is written in this card: the scale and the limits are filled by the test run (T6).

Edition 3 = edition 2 with the results of steps 2 and 3 in part 5; no rule, case or answer changed.
Edition 4 = edition 3 with the end time of the run in part 5 corrected to 19:11 UTC (edition 3 said 19:25, written before the time was taken).

## 1. Purpose and meaning

**What it is.** The breadth of the forced closes: how many coins of the week's roster are being liquidated on one side at a moment e, that is the coins whose A1 dollars of that side, in the window ending at e, are above 0; and that count against its own last 6 h as a z (how unusual the breadth is): the count at e against the same count at the 360 minute ends of the 6 h before e. Long = coins with longs forced out (forced selling). Short = coins with shorts forced out (forced buying). One number for the whole market.

**What it is used for.** Is the force broad (many coins at once) or narrow (one coin), and is it more than usual: a broad long flush or a broad short squeeze. Built on it: nothing.

**How to read it.**
- 0 = coins were seen and none had a liquidation of that side in the window. Empty = no roster coin was seen (the reason says why), or, for the z, a count of its 6 h is empty (SHORT_HISTORY) or every count of its 6 h is equal (FLAT_BASE). Never read empty as 0.
- A count is a whole number from 0 to the roster size, with its coverage (the roster coins seen). A coin not seen is not counted: with coins out, the count is a floor.
- High count: many coins at once (long: a broad long flush; short: a broad short squeeze). Low: few or none.
- z: 0 = as usual for the last 6 h; high = far more coins than usual; below 0 = fewer than usual. The 6 h is read at its 360 minute ends only: a burst that starts and ends between two minute ends is in no baseline count.
- Where it is thin: the 30 s window is thin (A1: too thin for a scale at minute ends, O11); the counts are small whole numbers, so many values tie; the z grows large when the 6 h before was quiet (a small spread); a 6 h with no liquidation at any minute end gives FLAT_BASE.
- At a fire, S01 to S04 read the window ending at the fire second (S03 and S04 against the 360 minute ends before it); S05 and S06 read the last full minute (up to 59 s old).

**Who reads it.** Left out of this copy: which of our strategies and labels read these settings, and how. (The empty lines keep the line numbers that other documents name.)










**The five decisions.** Left out of this copy: which setting helps with the entry, the side, fade or ride, the exit and the why. Every card has to say it for all five. (The empty lines keep the line numbers.)









**The settings.** Blanks of the registry: side and window. All six are market scope: the week's roster, both contracts (USDT+USDC, as the A1 settings they read).

| Setting | Side | Window | Read at | Form | Reads | Metrics |
|---|---|---|---|---|---|---|
| S01 | long | 30 s | fire second | count of coins | A1 S03 | long_liq_coins_30s |
| S02 | short | 30 s | fire second | count of coins | A1 S04 | short_liq_coins_30s |
| S03 | long | 30 s (ruled B) | fire second | z of the S01 count against the S01 counts at the 360 minute ends of the 6 h before e | A1 S03 | long_liq_z |
| S04 | short | 30 s (ruled B) | fire second | z of the S02 count against the S02 counts at the 360 minute ends of the 6 h before e | A1 S04 | short_liq_z |
| S05 | long | 60 s | minute end | count of coins | A1 S08 | m9_mkt_long_liq_coins |
| S06 | short | 60 s | minute end | count of coins | A1 S09 | m9_mkt_short_liq_coins |

Every metric of the brief is in exactly one setting. No two metrics share a setting, and none was dropped as a duplicate. Every setting also gives a value at each minute end of D (part 2).

**The scale and the limits.** Filled by the test run (T6). T6 writes here, per setting: the minute ends and the fires at 0; the middle and the top non-zero count; the coverage; for the z, its middle and its range, and how many values are empty SHORT_HISTORY or FLAT_BASE (28 Jul: A1's trades outage and the 6 h after it); each variant of part 2 against its value.

## 2. Inputs and outputs

**Inputs**, for a day D. A2 reads A1's outputs, never a stream file.

| Input | From | Days read |
|---|---|---|
| A1 S03, S04: each roster coin's long and short dollars in the 30 s window ending at e, and at each of the 360 minute ends of the 6 h before e | A1, each value with its stamps, flags and empty reason: A1's day call (its rows of the minute ends of D and of D-1) and A1's call at a moment (the fire second) | D; D-1 from 18:00 on |
| A1 S08, S09: each roster coin's long and short dollars of the 60 s ending at each minute end | A1's day call; at a fire, A1's call at a moment (the last full minute) | D |
| beside only: A1 S05, S06, the 60 s window ending at e and at each of the 360 minute ends before e (variants V2 and V3) | A1, the same | D; D-1 from 18:00 on |
| roster | knowledge/roster/ROSTER_<monday>.csv, read through A1 | the week of e; on a Monday, also the week before (V7) |
| the moment e | the 1,440 minute ends of D, or a fire second given by the caller | |

A1 reads, for those values, its own inputs (A1's part 2: the liquidations and trades files of the days it needs, from the Expansion disk store). A2's day call of D asks A1's day call of D and of D-1, each once.

**Outputs**, per setting, for the market (no coin values):
- A value at each of the 1,440 minute ends of D (00:00 to 23:59, as A1), and at any fire second the caller names.
- S01, S02, S05, S06: a whole number of coins, from 0 to the roster size, with the coverage (the number of roster coins seen); or empty with its reason.
- S03, S04: a z (rule 13), with the coverage of its count at e; or empty with its reason.
- With every value, the 8 stamps and the flags:

| Stamp | Content |
|---|---|
| producer | A2, A1, A1's reader and the stamper, each with sha16, and SETTINGS_A2_V2.tsv |
| source | A1's source stamps of every value read (each file with sha16), and the roster file with sha16 |
| as_of | e; for S05 and S06 at a fire, the minute end read |
| known_at | a count: the latest known_at of the coin values counted (A1: the latest arrival of their rows), else e; the z: the latest over the coin values counted in its count at e and in its 360 baseline counts, else e; an empty value: e |
| age_at_entry | at a fire: the fire second less as_of (0 for S01 to S04; 0 to 59 s for S05 and S06) |
| max_staleness | 60 s (A1's, R6) |
| stale | true when the value is empty because the feed went quiet or thin: every roster coin out for TRADES_HOLE or THIN_FEED; the z carries the stale of its count at e |
| empty_reason | none, or the reason |

**Beside, switched off** (written in their own columns, read by no reader; each a second option of part 3, carried so the owner can rule on numbers). The column name is the setting and the suffix; the coverage of every value is written beside it (S01.coverage).

| Variant | Settings | Column | What it gives |
|---|---|---|---|
| V1 strict | S01, S02, S05, S06 | .strict_off | empty unless every roster coin is seen: the reason of the coins out when they share one, else ALL_COINS_EMPTY, not stale (A1's strict market, A1 E44); with no coin seen, the value |
| V2 fire second | S05, S06 | .fire_second_off | at a fire, the count over A1 S05, S06 (the 60 s ending at the fire second); written by the call at a moment only (at a minute end it is the value) |
| V3 60 s z | S03, S04 | .w60_off | the z of the 60 s count over A1 S05, S06 at e, against the 60 s counts at the same 360 minute ends (ruling B, option 2) |
| V5 e inside | S03, S04 | .e_inside_off | the baseline is the 360 minute ends in (e - 21,600 s, e]: at a minute end e, e - 21,540 s to e, the count at e itself the last; at a fire second between minute ends, the same 360 as the value (ruling D, option 2) |
| V6 n - 1 | S03, S04 | .n1_off | the spread divides by n - 1: the value x the square root of (n - 1) / n, in Python z * math.sqrt(359 / 360); empty when the value is empty (ruling E, option 2) |
| V7 own roster | S03, S04 | .own_roster_off | each baseline count counts the roster of the week of its own minute end (ruling F, option 2); it differs only on a Monday before 06:00 |
| V8 flat is 0 | S03, S04 | .flat0_off | with no spread: 0.0 when the count equals the baseline's one value (n x c = S1), else empty FLAT_BASE; otherwise the value (ruling H, option 2) |

Not carried: ruling A option 2 needs a row count that A1 does not give; ruling C option 2 (every second) costs 21,600 A1 counts per value, the reason of the ruling (the old V4, the minute ends, is now the value); ruling G option 2 and ruling I option 2 need a number the owner names.

**Empty reasons.** A1's, passed through: NO_ROSTER, NO_FILE, TRADES_HOLE, THIN_FEED, BAD_INPUT, ALL_COINS_EMPTY. New, for the z only, for cases A1 has no name for: SHORT_HISTORY (a baseline count is empty, rule 12) and FLAT_BASE (every baseline count is equal: no spread, rule 12).

**Flags.** A1's, passed through, each naming its coin (USDC_MISSING:BTC): USDC_MISSING, DUPLICATE_ROW, NO_RATE_BASE, BAD_INPUT (rule 9). None new.

## 3. Where the information comes from, and how it is processed

**Source.**
- Every input is A1's output: A1 S03 and S04 (coin, 30 s, fire second), S08 and S09 (coin, 60 s, minute end), and for the variants S05 and S06 (coin, 60 s, fire second); all USDT+USDC. Each coin value comes with its stamps, flags and empty reason. A1's rules 1 to 15 decide every coin value: the window (e - W, e] in exchange time and received by e (R1), the dollars, the side, the bad rows, the coin seen or not, the contracts.
- A1's day call gives every coin setting at the 1,440 minute ends of a day (a fire-second setting with its window ending at the minute end); A1's call at a moment gives the coin settings at a fire second. A2 reads A1 only through these two calls, and through A1's coin job in the one case of rule 11.
- The roster file of the week, read by Binance symbols, through A1.
- A1 S01, S02, S07 and S10 to S13 are not read.
- The old M9 minute ran [m, m + 60 s) in exchange time; this card follows A1's window (R1). Named only so that a later comparison with the old record expects a row stamped exactly at a minute end to sit one minute apart; old values are not a source.

**Processing.** Each line is a requirement; its ruling is in brackets.
1. The coins are those of the roster file of the week of e, by their Binance symbols (1000PEPE stays 1000PEPE); a coin off the roster is ignored, even when A1 gives a value for it. [A1 rule 14]
2. e is a whole UTC second: one of the 1,440 minute ends of D (00:00 to 23:59), or a fire second the caller names. [A1 part 2: the moment e is a fire second]
3. A coin is seen at e when its A1 value at e is not empty. A coin not seen is neither counted nor in the coverage. [A1 rules 5, 7, 8]
4. A seen coin counts when its A1 value at e is above 0: 1 dollar or more after A1's rounding. A coin at 0 does not count. [A1 rules 2 and 7; ruling A]
5. S01 and S02: the count at e is the number of roster coins that count in A1 S03 (long) or A1 S04 (short) at e; the coverage is the number of roster coins seen at e. [brief: how many roster coins had long liquidations in the last 30 s; A1 rule 8, O1]
6. S05 and S06: the same count from A1 S08 (long) or A1 S09 (short) at the minute end e. At a fire, the latest minute end at or before the fire second, and as_of is that minute end. [brief, M9: the count of roster coins with a long liquidation in the minute, read as of the last full minute; A1 rule 12]
7. A count is 0 when at least one roster coin is seen and none counts. [A1 rule 7]
8. A count is empty when no roster coin is seen: with the coins' reason when they all share one, else ALL_COINS_EMPTY; its coverage is 0. Without a roster file, every value of every setting is empty NO_ROSTER, and so is its coverage. [A1 rule 8]
9. Flags: a count carries the flags of the A1 values of the coins seen (USDC_MISSING, DUPLICATE_ROW, NO_RATE_BASE), each naming its coin, whether the coin counts or not, and BAD_INPUT naming each coin out for BAD_INPUT while another coin is seen. A coin out for another reason gives no flag. An empty value carries no flag. [A1 rule 10, O8]
10. S03 and S04, the z: z = (n x c - S1) / sqrt(n x S2 - S1 x S1), with n = 360. c is the count of S01 (for S03) or S02 (for S04) at e. The 360 baseline counts are the counts of that same setting at the 360 minute ends t with e - 21,600 s <= t < e (the 6 h before e, e left out): at a minute end e, e - 21,600 s to e - 60 s; at a fire second between minute ends, the first minute end at or after e - 21,600 s to the last minute end before e. S1 is their sum and S2 the sum of their squares. S1, S2, n x c - S1 and n x S2 - S1 x S1 are whole numbers, computed exactly, then each turned into a double exactly (they stay under 2 to the 53 while the roster is under 263,000 coins: 360 x 360 x 263,000 x 263,000 is under 2 to the 53); then one square root and one division in double precision, in Python float(n * c - S1) / math.sqrt(float(n * S2 - S1 * S1)). This is (c - mean) / spread, the spread dividing by n. [brief: the count of coins as a z-score against the last 6 h; rulings B, C, D, E]
11. A baseline count at the minute end t is the count of rule 5 at t: A1 S03 (or S04) at t, as known by t (A1 rule 1), for the coins of the roster of e's week. These are A1's own rows of the minute ends: A1's day call of D, and of D-1 for t before 00:00 of D. A coin of e's roster that is not on the roster of t's week (t before the Monday 00:00 that brought it in) is read at t by A1's coin job for that coin (prod_A1_v1.coin_job, the function A1's day call runs for each coin), since A1's day call reads the coins of its own week only. [rulings C and F]
12. The z is empty: with the reason and the stale of its count at e when that count is empty; else SHORT_HISTORY when any of the 360 baseline counts is empty; else FLAT_BASE when n x S2 - S1 x S1 = 0 (every baseline count equal). The reasons are taken in that order. [rule 8; rulings G and H]
13. The z is written unrounded, as the shortest decimal that reads back to the same double, in the form of Python's repr (2.0, -1.0, 0.3333333333333333). A count is a whole number and is never rounded. [ruling I]
14. The z carries the flags and the coverage of its count at e; the flags of the baseline counts are not carried. [rule 9; ruling J]
15. A window before 00:00 of D reads A1's values of D-1 (A1 reads D-1's files: A1 rule 13). The count at the minute end 00:00 of D reads D-1's files: its 30 s window starts at 23:59:30 of D-1. The z at e before 06:00:00 of D reads the minute ends of D-1 from 18:00 on; at 00:00 of D its baseline is 18:00 to 23:59 of D-1. [A1 rule 13]
16. Nothing at e reads a row received after e: every A1 value read is the one known by its own moment (a baseline count at t as known by t), and a row that arrives later leaves every value at e unchanged. [R1; A1 rules 1 and 11]
17. known_at: a count's is the latest known_at of the coin values that count, else e; the z's is the latest known_at of the coin values that count in its count at e and in its 360 baseline counts, else e. A coin at 0 never sets it, even when A1 counted a row of under 0.50 dollars for it. An empty value's known_at is e. [A1 stamp known_at]
18. stale: true when a count is empty and every roster coin is out for TRADES_HOLE or THIN_FEED; else false. The z's stale is its count's at e: SHORT_HISTORY and FLAT_BASE are never stale. [A1 stamp stale; R6, R8]
19. Every input is checked against its expected sha16: A1 checks every file it reads (A1 rule 15); a changed file stops the run (A1's checksum error passes through A2), and nothing is written. [A1 rule 15]
20. The variants of part 2 are computed with every value, each in its own column, switched off: no reader reads them. [step 1 skill: the variants written beside, switched off]
21. The call at a moment and the day call are one function: at a minute end e, the call at a moment gives the day call's row of e. [step 2 skill]
22. THE CLOCK (edition 6) [the one 5 s clock, FOR CLK 14:10:50Z; THE CLOCK FAST PATH, FOR CLK 20:04:13Z and 20:22:31Z; METRIC_CLOCK_FIFTHS_V2.tsv: S01 to S04 STEP_30S]: day(D) gives S01 to S04 and their variants (.coverage, .strict_off, .w60_off, .e_inside_off, .n1_off, .own_roster_off, .flat0_off) at every 30 s mark of D (2,880, SETTINGS_A2_V3.tsv step_s 30), S05 and S06 and theirs at the 1,440 minute ends (step_s 60); at a 30 s mark e between two minute ends a value is what at(e) reads there: each A1 setting whose window ends at the fire second (A1 S03, S04, S05, S06) at e, with A1's silence at e (A1 rule 16), A1 S08, S09 at the last full minute, the z against the minute-end series of the 6 h before e as at every minute end; every minute-end row is edition 5's; at(e) unchanged. A1 is read through code/edition_loader_v1.py (its newest passed edition; prod_A1_v3.py, A1 edition 5, at the pass), whose S03 and S04 are every 30 s: the series take only A1's minute-end rows.

**Rulings** (the JUDGE, 4 Oct 2026, of the ten open choices of edition 1; the other option is carried beside where it can be, part 2).

| Open | Rule | Ruled | The other option | Why |
|---|---|---|---|---|
| A | 4 | a coin counts when its A1 value is above 0 (1 dollar or more after A1's rounding) | a coin counts when A1 counted at least one row of the side, even one under 0.50 dollars: not carried (A1 gives no row count) | A2 reads A1's outputs only; A1 says 0 = nobody of that side was forced out |
| B | 10 | the z of the 30 s count (S01, S02) | the z of the 60 s count (A1 S05, S06): V3 | the readers read the z beside the 30 s count, at the fire second |
| C | 10, 11 | the baseline is the 30 s count at the 360 minute ends in [e - 6 h, e), e left out | every second of the 6 h (21,600 counts, edition 1's recommendation): not carried | the every-second baseline costs 21,600 counts per value; the minute ends are A1's own rows |
| D | 10 | e is not in its baseline | e is in it: V5 | the reading is set against its past only |
| E | 10 | the spread divides by n | by n - 1: V6 | the 6 h is the whole set the reading is set against, not a sample; the z is then exact from whole numbers |
| F | 11 | every baseline count counts the roster of e's week | the roster of its own minute end's week: V7 | the same coins in the count and in its baseline (differs only on Mondays before 06:00) |
| G | 12 | the full 6 h: one empty baseline count makes the z empty SHORT_HISTORY | a share of the 6 h that the owner names: not carried | 6 h is the only number the definition gives; no share is invented |
| H | 12 | no spread: empty FLAT_BASE | 0 when the count equals the baseline's one value, else empty FLAT_BASE: V8 | with no spread there is no z |
| I | 13 | the z unrounded (shortest decimal that reads back) | rounded once, half up, to a number of decimals the owner names: not carried | no number of decimals is invented; rule 10 makes the z exact |
| J | 14 | the z carries the flags of its count at e only | also the flags of its 360 baseline counts: not carried | one reading, one set of flags; a baseline flag names a past minute, not the reading |

## 4. Edge cases

Each case is a small planted input and its exact answer; registers/EDGES_A2_V1.tsv holds them as data, each plant in the grammar of oracle_A1_v1.py, and plant_A2_v1.py writes them as real Tardis files that A1 reads (A2 reads no file). Conventions:
- Roster BTC and ETH unless said otherwise. m is a minute end, 12:00 of D (Friday 21 Aug 2026) unless said; f a fire second; e either; times are seconds before or after m. c is the count at e of the setting the z reads.
- A long row of 1,000 dollars is price 100 x amount 10, side sell; a short row of 1,000 dollars is price 200 x amount 5, side buy; each received at its stamp unless said. A coin with no row is seen and at 0. A coin out: TRADES_HOLE = its trades stop 61 s before e; THIN_FEED = its trades thin; NO_FILE = its USDT file missing; BAD_INPUT = a row of unknown side.
- B = the baseline of mean 1 and spread 1: BTC and ETH each a row at every second minute end from m - 21,600 s to m - 120 s (spread:<COIN>:T:-21600:-120:120). The 30 s count is 2 at those 180 minute ends and 0 at the other 180: S1 = 360, S2 = 720, n x S2 - S1 x S1 = 129,600 = 360 x 360, so z = c - 1 exactly. A row exactly at a minute end t is in t's 30 s and 60 s windows and in no other minute end's.
- One count of 1 among 359 of 0 and c = 1 gives n x c - S1 = 359 and n x S2 - S1 x S1 = 359: z = 359 / sqrt(359) = 18.94729532149642 (rule 10's double; the square root of 359 alone is 18.947295321496416). c = 0 with that baseline gives -1 / sqrt(359) = -0.05277798139692595.
- A z is shown as its written form (rule 13). The coverage is given where it is part of the edge.

**Shared: the input cases of a producer built on another producer (A1):**

| Case | Edge | Planted | Expected |
|---|---|---|---|
| N1a | input empty: NO_FILE | BTC and ETH out NO_FILE | S01 to S06 empty NO_FILE, not stale, no flag |
| N1b | input empty: TRADES_HOLE | both out TRADES_HOLE | S01 to S06 empty TRADES_HOLE, stale |
| N1c | input empty: THIN_FEED | both out THIN_FEED | S01 to S06 empty THIN_FEED, stale |
| N1d | input empty: BAD_INPUT | both out BAD_INPUT | S01 to S06 empty BAD_INPUT, not stale, no flag |
| N1e | input empty: ALL_COINS_EMPTY | BTC out NO_FILE, ETH out TRADES_HOLE | S01 to S06 empty ALL_COINS_EMPTY, not stale |
| N2 | input 0 | no row at e; B on both sides | S01, S02, S05, S06: 0, coverage 2; S03, S04: -1.0, known_at m - 120 s (the latest baseline count that counts) |
| N3a | the count's floor, just under and at | BTC a long row of 0.49 dollars at m - 4 s, received m - 2 s; ETH one of 0.50 dollars at m - 4 s | A1: BTC 0, ETH 1; S01 1 and S05 1 (ETH), known_at m - 4 s: BTC at 0 does not set it |
| N3b | A1's 60 s staleness floor | BTC's last trade exactly 60 s before m, ETH's 61 s before; each a long row at m - 10 s | S01 and S05 at m 1 (BTC), coverage 1 |
| N4a | a 30 s window over 00:00 | f = 00:00:10 of D; a BTC long row at 23:59:50 of D-1 | S01 at f 1, as_of f; S05 at f 1 (the minute ending 00:00 holds it), as_of 00:00, age 10 s |
| N4b | the 6 h baseline over 00:00 | e = 00:00 of D; B on 18:00 to 23:58 of D-1; BTC and ETH long rows at 00:00:00 of D (c = 2) | S01 2; S03 1.0 |
| N5 | the read at a fire | f = m + 30 s; a BTC long row at m + 20 s, an ETH long row at m - 20 s | S01 at f 1 (BTC), as_of f, age 0 s; S05 at f 1 (ETH: the minute ending m), as_of m, age 30 s; V2 beside 2 |
| N6a | too little history | BTC's and ETH's USDT files of D-1 missing (the store starts at D); e = 05:59 of D; B for e; BTC and ETH long rows at e (c = 2) | S03 empty SHORT_HISTORY, not stale: its baseline holds 23:59 of D-1 |
| N6b | the same, e = 06:00 | the same, for e | S03 empty SHORT_HISTORY: its first baseline count, at 00:00 of D, reads D-1's file (rule 15) |
| N6c | the same, e = 06:01 | the same, for e | S03 1.0: the first z of the day |
| N7 | a market input with some coins unseen | roster BTC, ETH, SOL; SOL out TRADES_HOLE; BTC long 1,000, ETH 0 | S01 and S05 1, coverage 2, not stale, no flag; V1 beside empty TRADES_HOLE |
| N8a | an input that arrives after e | f = m + 30 s; a BTC long row stamped m + 20 s, received m + 32 s | S01 at f 0, known_at f |
| N8b | the same row, read when it has arrived | the same; f = m + 32 s | S01 1, known_at m + 32 s |
| N8c | the same at a minute end | a BTC long row stamped m - 10 s, received m + 5 s | S01 and S05 at m 0 |

**A2's own cases: the counts (rules 1 to 9, 15 to 19, 21):**

| Case | Edge | Planted | Expected |
|---|---|---|---|
| E1 | breadth | roster BTC, ETH, SOL; BTC long 1,000, ETH long 1,000, SOL short 500 | S01 2, S02 1, S05 2, S06 1, coverage 3 |
| E2 | one coin, both sides | BTC long 1,000 and short 1,000; ETH 0 | S01 1, S02 1 |
| E3 | many rows, one coin | five BTC long rows | A1 5,000; S01 1 |
| E4 | every coin | roster BTC, ETH, SOL; each long 1,000 | S01 3, the roster size |
| E5 | roster symbols | roster BTC, ETH, 1000PEPE; one 1000PEPE long row at 0.01 x 100,000; SOL, off the roster, a long row | S01 1, coverage 3; SOL ignored |
| E6 | 30 s against 60 s | a BTC long row at m - 45 s | S01 0, S05 1 |
| E7a | the minute's edge | a BTC long row stamped exactly m - 60 s | S05 at m 0; S01 0 |
| E7b | the same row at its own minute end | the same row, read at m - 60 s (11:59) | S05 1; S01 1 |
| E8 | the last full minute | f = m + 59 s; a BTC long row at m + 30 s | S05 at f 0, as_of m, age 59 s; V2 beside 1; S01 at f 1 |
| E9 | a fire at a minute end | f = m; a BTC long row at m - 10 s | S01 and S05 at f 1, as their values at m; as_of m, age 0 |
| E10 | BAD_INPUT | BTC out BAD_INPUT; ETH long 1,000 | S01 1, S02 0, S05 1, S06 0, coverage 1, each flagged BAD_INPUT:BTC |
| E11 | flags of seen coins | BTC long 1,000 from a row of 500 repeated; ETH 0 with its USDC file missing and no trades file of D-1 | S01 and S05 1, flagged DUPLICATE_ROW:BTC, NO_RATE_BASE:ETH, USDC_MISSING:ETH |
| E12a | flags of a coin out | BTC out TRADES_HOLE (every trade received 70 s late, so no rate base), its USDC file missing, a row repeated; ETH long 1,000 | S01 1, coverage 1, no flag |
| E12b | flags beside an empty value | roster BTC; BTC as in E12a | S01 empty TRADES_HOLE, stale, no flag |
| E13 | quiet and thin | BTC out TRADES_HOLE, ETH out THIN_FEED | S01 to S06 empty ALL_COINS_EMPTY, stale |
| E14 | no roster | no roster file | every setting empty NO_ROSTER, not stale |
| E15 | known_at | BTC long 1,000 stamped m - 25 s, received m - 20 s; ETH long 1,000 stamped m - 12 s, received m - 9.5 s | S01 2, known_at m - 9.5 s |
| E16 | a coin at 0 | BTC long 1,000 received m - 20 s; ETH a long row of 0.40 dollars received m - 5 s (A1: ETH 0) | S01 1, known_at m - 20 s |
| E17 | nothing counted | no row | S01 0, known_at m; S03 empty FLAT_BASE, not stale (every baseline count 0) |
| E18 | a changed input | BTC's USDT file of D changed after its sha16 was taken | every setting refused, nothing written |
| E19 | a full day | a whole day | 1,440 minute-end rows per setting |
| E20 | coins seen, none counted | BTC out TRADES_HOLE, ETH 0 | S01 0, coverage 1, not stale, no flag |

**A2's own cases: the z (rules 10 to 18) and the variants.** Roster BTC, ETH, SOL unless said; S03 shown, S04 the same on the short side (E21a, E39); every baseline count is planted as the A1 rows that give it.

| Case | Edge | Planted | Expected |
|---|---|---|---|
| E21a | the z, both sides | B on both sides; each coin a long and a short row at m - 4 s (c = 3) | S01 3, S02 3; S03 2.0 and S04 2.0, coverage 3, known_at m - 4 s |
| E21b | the z at the mean | B; BTC a long row at m - 4 s (c = 1) | S03 0.0 |
| E21c | the z below the mean | B; no row at e (c = 0) | S03 -1.0 |
| E22 | e not in its baseline | BTC a long row at every minute end from m - 21,600 s to m - 60 s (every baseline count 1); BTC and ETH long rows at m (c = 2) | S03 empty FLAT_BASE; V5 beside 18.94729532149642 (its baseline m - 21,540 s to m: 359 counts of 1 and c = 2; n x c - S1 = 359, n x S2 - S1 x S1 = 359) |
| E23a | the far edge, in | BTC long rows at m - 21,600 s and at m (c = 1) | S03 18.94729532149642 |
| E24a | the far edge, out | BTC long rows at m - 21,660 s and at m | S03 empty FLAT_BASE |
| E23b | the far edge at a fire, in | f = m + 30 s; BTC long rows at m - 21,540 s (the first minute end at or after f - 21,600 s) and at m + 10 s (c = 1) | S03 at f 18.94729532149642 |
| E24b | the far edge at a fire, out | f = m + 30 s; BTC long rows at m - 21,600 s (before f - 21,600 s) and at m + 10 s | S03 at f empty FLAT_BASE |
| E23c | the near edge at a fire | f = m + 30 s; BTC long rows at m (the last minute end before f: in the baseline, not in c) and at m + 10 s (c = 1) | S03 at f 18.94729532149642 |
| E25 | an empty count at the far edge | B; each coin a row of unknown side at m - 21,600 s (that count empty BAD_INPUT); each coin a long row at m - 4 s (c = 3) | S03 empty SHORT_HISTORY, not stale |
| E26 | the empty count just outside | the same, the unknown rows at m - 21,660 s | S03 2.0 |
| E27 | the count at e empty | B; every coin's trades stop 61 s before m | S03 empty TRADES_HOLE, stale |
| E28a | no spread, c equal | every baseline count 0; c = 0 | S03 empty FLAT_BASE, not stale; V8 beside 0.0 |
| E28b | no spread, c apart | every baseline count 0; BTC and ETH long rows at m - 4 s (c = 2) | S03 empty FLAT_BASE; V8 beside empty FLAT_BASE |
| E29 | a coin out all along | SOL out TRADES_HOLE at e and at every baseline minute end (every trade received 70 s late); B; BTC and ETH long rows at m - 4 s (c = 2) | S03 1.0, coverage 2, no flag |
| E30 | unrounded | roster BTC, ETH, SOL, XRP, DOGE, ADA; each a long row at every second minute end from m - 21,600 s to m - 120 s (180 counts of 6, 180 of 0); BTC, ETH, SOL, XRP long rows at m - 4 s (c = 4) | S03 0.3333333333333333 (n x c - S1 = 360, n x S2 - S1 x S1 = 1,166,400 = 1,080 x 1,080) |
| E31 | the spread by n - 1 | B; each coin a long row at m - 4 s (c = 3) | S03 2.0; V6 beside 1.9972202905260323 (2.0 x sqrt(359 / 360)) |
| E32 | the 60 s count | B (the 30 s and the 60 s counts are both B); BTC and ETH long rows at m - 45 s (in A1 S05, not in A1 S03) | S03 -1.0; V3 beside 1.0 |
| E33a | the baseline's 30 s window, out | every baseline count 0 but a BTC long row at m - 3,630 s (30 s before the minute end m - 3,600 s); BTC a long row at m - 4 s (c = 1) | S03 empty FLAT_BASE: the row is in no baseline count |
| E33b | the baseline's 30 s window, in | the same, the row at m - 3,629 s | S03 18.94729532149642 |
| E34 | the Monday roster | D = Monday 24 Aug 2026, e = 00:00; D's roster BTC, ETH, SOL; the roster of the week before BTC, ETH; B on BTC and ETH (18:00 to 23:58 of D-1); SOL a long row at every baseline minute end; the three coins long rows at 00:00 (c = 3) | S03 1.0 (baseline counts 3 and 1: mean 2, spread 1); V7 beside 2.0 (BTC and ETH only: B) |
| E35 | the z's flags | B; at e BTC a row of 500 repeated, ETH and SOL a long row each (c = 3, flagged DUPLICATE_ROW:BTC); ETH's row at m - 120 s repeated (that baseline count flagged DUPLICATE_ROW:ETH) | S01 3 and S03 2.0, each flagged DUPLICATE_ROW:BTC only |
| E36a | the z's known_at, from e | every baseline count 0 but BTC at m - 60 s (a row stamped m - 70 s, received m - 62 s); ETH a long row stamped m - 28 s, received m - 25 s (c = 1) | S01 1, known_at m - 25 s; S03 18.94729532149642, known_at m - 25 s |
| E36b | the z's known_at, from its baseline | the same baseline; no row at e (c = 0) | S01 0, known_at m; S03 -0.05277798139692595, known_at m - 62 s |
| E37 | a baseline row received after its minute end | B; a SOL long row stamped m - 60 s (a minute end at 0), received m - 55 s; each coin a long row at m - 4 s (c = 3) | S03 2.0: the late row is in no count |
| E38 | the order of the z's reasons | roster BTC, ETH; every baseline count 0, and the count at m - 3,600 s empty (each coin a row of unknown side there); BTC a long row at m - 4 s (c = 1) | S03 empty SHORT_HISTORY, not FLAT_BASE |
| E39 | the short z at a fire | f = m + 30 s; BTC and ETH short rows at every second minute end from m - 21,540 s to m - 60 s (B for f); each coin a short row at m + 10 s (c = 3) | S02 at f 3; S04 at f 2.0 |

Every variant differs from its value in a case: V1 in N7, V2 in N5 and E8, V3 in E32, V5 in E22, V6 in E31, V7 in E34, V8 in E28a. Every flag is seen counted (E11), left out (E12a) and beside an empty value (E12b).

## 5. Test cases (run in the test step)

| Test | What runs | Passes when |
|---|---|---|
| T1 Edge cases | each case of part 4 planted as raw files (plant_A2_v1.py over plant_A1_v1.py), run through A1 and the producer (prove_A2_v1.py): the day call at m, the call at a moment at a fire | every setting the case is about gives its exact answer, coverage, flags and stamps, and every variant named gives its own |
| T2 Two readings | each case through the independent reading (oracle_A2_v1.py: plain loops over A1's coin values from oracle_A1_v1.a1(); the z from its whole-number sums by rule 10), checked by edges_check_v10.py | it equals the hand answer; a z equals it to the last bit |
| T3 Real days | 17 Sep (then 28 Jul, 19 Aug): every setting at every minute end | every value equals the step 1 levels code (levels_A2_v1.py) or the difference is explained to the row |
| T4 Stamps and empties | every value of T3 | the 8 stamps filled; empty never 0; known_at never after as_of; a count never above its coverage; the coverage never above the roster size; SHORT_HISTORY and FLAT_BASE only on S03 and S04 |
| T5 Same bytes | the day built twice | identical rows (one hash) |
| T6 Levels | from T3 | the scale and the limits written into part 1 |

**Results** (the JUDGE lane, 4 Oct 2026, steps 1 to 3 run from 18:23 to 19:11 UTC, the times of $HOME/work_A2b/progress.txt):

| Test | Result |
|---|---|
| T2 | edges_check_v10.py --producer A2 --tag A2 --card CARD_A2_V3.md --selftest: SELFTEST ALL EXPECTATIONS HOLD (8 planted faults, each caught); EDGES A2: 67 cases, 6 settings: PASS; every flag seen counted (E11), left out (E12a) and beside an empty value (E12b) |
| T1 | prove_A2_v1.py: 67 cases planted (13.9 s) and run through prod_A2_v1 (and prod_A1_v1 under it): PASS (58.6 s, 3 workers) |
| Breaks | in memory, each run on the 67 cases: e inside its baseline (ruling D) FAIL, 23 in 19 cases; a seen coin at 0 counts (rule 4) FAIL, 83 in 44 cases; the z rounded to 2 places (rule 13) FAIL, 9 in 9 cases; the window one minute early (rule 10) stopped the run with a math domain error (at 00:00 the shifted window reads before 18:00 of D-1) |
| T3 | 17 Sep: S01, S02, S05, S06 equal to levels_A2_v1.py at 1,440 of 1,440 minute ends (value and coverage); S03, S04 equal at 1,440 of 1,440 once rounded half up to 2 places as the levels code rounds (largest difference 0.004997 and 0.004998). 28 Jul (the outage day): the counts equal at 1,302 and both empty at the 138 minute ends of 06:30 to 08:49, named by rule 8 (TRADES_HOLE 78, ALL_COINS_EMPTY 47, THIN_FEED 13) where the levels code writes NO_COIN_VISIBLE; S03, S04 equal to 2 places at 940, both empty at 138, and SHORT_HISTORY at 362 (06:31 to 14:49, each baseline holding 1 to 138 empty counts) where the levels code keeps a z while 180 or more of its 360 counts are valued (ruling G) |
| T4 | 17 Sep: 37,440 values stamped, 0 problems (stamps filled; empty never 0; known_at never after as_of; every count within its coverage, every coverage within the 48 roster coins; SHORT_HISTORY and FLAT_BASE on S03 and S04 only); the stamper refused a value beside a reason and a known_at after as_of |
| T5 | day('20260917') in two processes: the same hash 253caf9d0c9cd29e and the same manifest |
| Time | day('20260917', workers=4): 37,440 rows (26 columns x 1,440 minute ends) in 12.4 s and 12.5 s; at(12:00 of 17 Sep): 13.7 s, equal to the day row of 12:00 in 26 of 26 columns (rule 21) |
| T6 | not run (19 Aug not built). 17 Sep only: S01 at 0 at 960 of 1,440 minute ends, top 21; S02 830, top 28; S05 700, top 33; S06 560, top 36; coverage 48 at every minute end; S03 from -0.548 to 15.085, middle -0.376; S04 from -0.615 to 12.855, middle -0.449 |

### A1E, 6 Oct 2026: the tests of edition 5 (code/prod_A2_v2.py e68b9416c8037df7; logs in ${DATA_DRIVE}/judge_scratch/work_A1E)

| test | how | result |
|---|---|---|
| T2 | edges_check_v14.py --producer A2 --tag A2 --card (this card) --selftest, job 8297 | SELFTEST: ALL EXPECTATIONS HOLD; EDGES A2: 67 cases, 6 settings: PASS (5.0 s) |
| T1 | code/prove_A2_v2.py e0cd9b34e7fac670 (prove_A2_v1 with the producer name changed), job 8297, 2 workers | T1 A2: 67 cases planted (18.0 s) and run through prod_A2_v2 (prod_A1_v2 under it) from EDGES_A2_V1.tsv: PASS (97.0 s) |
| Breaks | prove_A2_v2.py --break, job 8333, all 67 cases, each break applied inside every worker (the prover's one()) | e_in_baseline FAIL, 23 in 19 cases; zero_counts FAIL, 83 in 44; z_rounded_2 FAIL, 9 in 9; start_one_minute_early stopped the run with a math domain error (a crash: caught, not counted case by case): the same 4 results as edition 4 |
| T3 | the driver copy work_A1E/drive_l0b_A2v2_day.py 1b0571a595b9174f into the test root work_A1E/test_A_8298 (job 8298, packs_l0b), each day against its final volat_l0b/<D>/A2.tsv.gz, made by edition 4 (proven) | 14 Jul, 20 Jul, 21 Jul, 17 Sep: 37,440 rows each; rows after the banner EQUAL (14 Jul 54790b5a5168697d) and t5 EQUAL (14 Jul 3861fa43689faab1, 20 Jul b5d241cf73ed6364, 21 Jul b6357e8adaa2ba19, 17 Sep 253caf9d0c9cd29e): 0 differences. At the 10 minute ends 12:47 to 12:56 of 14 Jul (A1 rule 16 minutes): 220 values stale 0 and 40 empties stale 0, as in the final: rule 18 stamps a count stale only when it is empty with every roster coin out for TRADES_HOLE or THIN_FEED, so A1's rule 16 moves no A2 row |
| T4 | awk over every row of the 5 test files (job 8356) | 187,200 rows: 8 fields, as_of and known_at filled, known_at never after as_of, stale 0 or 1, never a value beside a reason, never an empty without one: 0 faults |
| T5 | day('20260714') in job 8298 and again in job 8333 | 3861fa43689faab1 both times: SAME |

### CLK, 6 Oct 2026: the tests of edition 6 (code/prod_A2_v5.py 754a40ba11fd6248, SETTINGS_A2_V3.tsv 7e98f965a56c7deb; THE CLOCK FAST PATH)

Passed by THE CLOCK FAST PATH (hb/JUDGE.txt FOR CLK 20:04:13Z) through the one shared recompute work_CLK/fastpath/clock_recompute_v3.py 02dcd9176e6bd09a (the recompute: edition 5's own at(e), prod_A2_v2.py e68b9416c8037df7 with its A1 prod_A1_v2.py c9f813ba60f4ac20, at every 30 s mark), on root_phase1 (37 coins), A1 through the loader on the TEST list work_CLK/fastpath/TEST_PE_A1.tsv 058ce2075a96da3b (A1: prod_A1_v3.py 98349a4fa1c99f12), jobs 8652 (20 Jul) and 8653 (21 Jul), each rc 0:

| Check | 20 Jul (8652) | 21 Jul (8653) |
|---|---|---|
| F1 alignment (26 names: on the 5 s grid, on its own step, none missing, extra or twice) | 0 | 0 |
| F2 every minute-end row of edition 5 equal to edition 6's | 37,440 of 37,440 | 37,440 of 37,440 |
| F3 the 20 fast names at every 30 s mark equal to the recompute; the recompute's minute ends equal to edition 5's day | 57,600 equal, 0 not; 0 | 57,600 equal, 0 not; 0 |
| F4 known_at missing or after as_of | 0 of 66,240 | 0 of 66,240 |
| F5 T5 day() twice | ce84eccce7c0dd4c twice | 19f35f8bc52c24bc twice |
| F6 the clock break (each fast value one step late) | CAUGHT, 77,800 rows | CAUGHT, 80,582 rows |

The same clock with A1 imported by name (code/prod_A2_v4.py bebdf6433b7d08af) passed the same checks with the same digests (jobs 8601, 8602); its first draft prod_A2_v3.py b5414f4e7f997db1 failed F3 on S03.w60_off and S04.w60_off (jobs 8594, 8595: A1 S05, S06 read at the last full minute instead of at e) and is never used. A1 edition 5 at the 30 s marks equals A1 edition 4 there (F3: no difference).

INSTALL PASS A2 prod_A2_v5.py 754a40ba11fd6248 CLOCK FAST PATH PASS jobs 8652,8653
