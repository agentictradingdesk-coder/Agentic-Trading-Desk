# A2 liq_breadth: the card (edition 1)

Producer A2: 6 metrics in 6 settings. Built on A1 liq_dollars (A1's coin settings S03, S04, S08, S09); A2 reads no stream file itself, A1 reads the liquidations and trades files for it. Status: defined; build and test next. No measured number is written in this card: the scale and the limits are filled by the test run (T6). A bare S01 to S06 is an A2 setting; an A1 setting is always written "A1 S03".

## 1. Purpose and meaning

**What it is.** The breadth of the forced closes: how many coins of the week's roster are being liquidated on one side at a moment e, that is the coins whose A1 dollars of that side, in the window ending at e, are above 0; and that count against its own last 6 h, as a z (how unusual the breadth is). Long = coins with longs forced out (forced selling). Short = coins with shorts forced out (forced buying). One number for the whole market.

**What it is used for.** Is the force broad (many coins at once) or narrow (one coin), and is it more than usual: a broad long flush or a broad short squeeze. Built on it: nothing.

**How to read it.**
- 0 = coins were seen and none had a liquidation of that side in the window. Empty = no roster coin was seen (the reason says why), or, for the z, the 6 h behind it is short or flat. Never read empty as 0.
- A count is a whole number from 0 to the roster size, with its coverage (the roster coins seen). A coin not seen is not counted: with coins out, the count is a floor.
- High count: many coins at once (long: a broad long flush; short: a broad short squeeze). Low: few or none.
- z: 0 = as usual for the last 6 h; high = far more coins than usual; below 0 = fewer than usual.
- Where it is thin: the 30 s window is thin (A1: too thin for a scale at minute ends, O11); the counts are small whole numbers, so many values tie; the z grows large when the 6 h before was quiet (a small spread).
- At a fire, S01 to S04 read the window ending at the fire second; S05 and S06 read the last full minute (up to 59 s old).

**Who reads it.** Left out of this copy: which of our strategies and labels read these settings, and how. (The empty lines keep the line numbers that other documents name.)










**The five decisions.** Left out of this copy: which setting helps with the entry, the side, fade or ride, the exit and the why. Every card has to say it for all five. (The empty lines keep the line numbers.)









**The settings.** Blanks of the registry: side and window. All six are market scope: the week's roster, both contracts (USDT+USDC, as the A1 settings they read).

| Setting | Side | Window | Read at | Form | Reads | Metrics |
|---|---|---|---|---|---|---|
| S01 | long | 30 s | fire second | count of coins | A1 S03 | long_liq_coins_30s |
| S02 | short | 30 s | fire second | count of coins | A1 S04 | short_liq_coins_30s |
| S03 | long | 30 s (OPEN B) | fire second | z of the S01 count against the last 6 h | A1 S03 | long_liq_z |
| S04 | short | 30 s (OPEN B) | fire second | z of the S02 count against the last 6 h | A1 S04 | short_liq_z |
| S05 | long | 60 s | minute end | count of coins | A1 S08 | m9_mkt_long_liq_coins |
| S06 | short | 60 s | minute end | count of coins | A1 S09 | m9_mkt_short_liq_coins |

Every metric of the brief is in exactly one setting. No two metrics share a setting, and none was dropped as a duplicate. Every setting also gives a value at each minute end of D (part 2).

**The scale and the limits.** Filled by the test run (T6). T6 writes here, per setting: the minute ends and the fires at 0; the middle and the top non-zero count; the coverage; for the z, its middle and its range, and how many values are empty SHORT_HISTORY or FLAT_BASE (28 Jul: A1's trades outage and the 6 h after it); each variant of part 2 against its value.

## 2. Inputs and outputs

**Inputs**, for a day D. A2 reads A1's outputs, never a stream file.

| Input | From | Days read |
|---|---|---|
| A1 S03, S04: each roster coin's long and short dollars in the 30 s window ending at e, and at every second of the 6 h before e | A1, each value with its 8 stamps, flags and empty reason | D; D-1 from 18:00:00 on |
| A1 S08, S09: each roster coin's long and short dollars of the 60 s ending at each minute end | A1, the same | D |
| beside only: A1 S05, S06, the 60 s window ending at e and at every second of the 6 h before e (variants V2 and V3) | A1, the same | D; D-1 from 18:00:00 on |
| roster | knowledge/roster/ROSTER_<monday>.csv | the week of e |
| the moment e | the 1,440 minute ends of D, or a fire second given by the caller | |

A1 reads, for those values, its own inputs (A1's part 2: the liquidations and trades files of the days it needs, from the Expansion disk store).

**Outputs**, per setting, for the market (no coin values):
- A value at each of the 1,440 minute ends of D (00:00 to 23:59, as A1), and at any fire second the caller names.
- S01, S02, S05, S06: a whole number of coins, from 0 to the roster size, with the coverage (the number of roster coins seen); or empty with its reason.
- S03, S04: a z (rule 13), with the coverage of its count at e; or empty with its reason.
- With every value, the 8 stamps and the flags:

| Stamp | Content |
|---|---|
| producer | A2, its reader and stamper, each with sha16; A1's producer stamp |
| source | A1's source stamps of every value read (each file with sha16), and the roster file with sha16 |
| as_of | e; for S05 and S06 at a fire, the minute end read |
| known_at | a count: the latest known_at of the coin values counted (A1: the latest arrival of their rows), else e; the z: the latest over the coin values counted in its count at e and in its 21,600 baseline counts, else e |
| age_at_entry | at a fire: the fire second less as_of (0 for S01 to S04; 0 to 59 s for S05 and S06) |
| max_staleness | 60 s (A1's, R6) |
| stale | true when the value is empty because the feed went quiet or thin: every roster coin out for TRADES_HOLE or THIN_FEED; the z carries the stale of its count at e |
| empty_reason | none, or the reason |

**Beside, switched off** (written in their own columns, read by no reader; each a second option of part 3, carried so the owner can rule on numbers):

| Variant | Settings | What it gives |
|---|---|---|
| V1 strict | S01, S02, S05, S06 | empty unless every roster coin is seen: the reason of the coins out when they share one, else ALL_COINS_EMPTY (A1's strict market, A1 E44) |
| V2 fire second | S05, S06 | at a fire, the count over A1 S05, S06 (the 60 s ending at the fire second) |
| V3 60 s z | S03, S04 | the z of the 60 s count over A1 S05, S06 (OPEN B, option 2) |
| V4 minute ends | S03, S04 | the baseline is the 360 minute ends in [e - 21,600 s, e) (OPEN C, option 2) |
| V5 e inside | S03, S04 | the baseline is e back to e - 21,599 s (OPEN D, option 2) |
| V6 n - 1 | S03, S04 | the spread divides by n - 1: the value x the square root of (n - 1) / n (OPEN E, option 2) |
| V7 own roster | S03, S04 | each baseline second counts the roster of its own week (OPEN F, option 2) |
| V8 flat is 0 | S03, S04 | with no spread: 0 when the count equals the baseline's one value, else empty FLAT_BASE (OPEN H, option 2) |

Not carried: OPEN A option 2 needs a row count that A1 does not give; OPEN G option 2 and OPEN I option 2 need a number the owner names.

**Empty reasons.** A1's, passed through: NO_ROSTER, NO_FILE, TRADES_HOLE, THIN_FEED, BAD_INPUT, ALL_COINS_EMPTY. New, for the z only, for cases A1 has no name for: SHORT_HISTORY (a baseline count is empty, rule 12) and FLAT_BASE (every baseline count is equal: no spread, rule 12).

**Flags.** A1's, passed through, each naming its coin (USDC_MISSING:BTC): USDC_MISSING, DUPLICATE_ROW, NO_RATE_BASE, BAD_INPUT (rule 9). None new.

## 3. Where the information comes from, and how it is processed

**Source.**
- Every input is A1's output: A1 S03 and S04 (coin, 30 s, fire second), S08 and S09 (coin, 60 s, minute end), and for the variants S05 and S06 (coin, 60 s, fire second); all USDT+USDC. Each coin value comes with its stamps, flags and empty reason. A1's rules 1 to 15 decide every coin value: the window (e - W, e] in exchange time and received by e (R1), the dollars, the side, the bad rows, the coin seen or not, the contracts.
- The roster file of the week, read by Binance symbols.
- A1 S01, S02, S07 and S10 to S13 are not read.
- The old M9 minute ran [m, m + 60 s) in exchange time; this card follows A1's window (R1). Named only so that a later comparison with the old record expects a row stamped exactly at a minute end to sit one minute apart; old values are not a source.

**Processing.** Each line is a requirement; its ruling is in brackets.
1. The coins are those of the roster file of the week of e, by their Binance symbols (1000PEPE stays 1000PEPE); a coin off the roster is ignored, even when A1 gives a value for it. [A1 rule 14]
2. e is a whole UTC second: one of the 1,440 minute ends of D (00:00 to 23:59), or a fire second the caller names. [A1 part 2: the moment e is a fire second]
3. A coin is seen at e when its A1 value at e is not empty. A coin not seen is neither counted nor in the coverage. [A1 rules 5, 7, 8]
4. A seen coin counts when its A1 value at e is above 0: 1 dollar or more after A1's rounding. A coin at 0 does not count. [A1 rules 2 and 7; OPEN A]
5. S01 and S02: the count at e is the number of roster coins that count in A1 S03 (long) or A1 S04 (short) at e; the coverage is the number of roster coins seen at e. [brief: how many roster coins had long liquidations in the last 30 s; A1 rule 8, O1]
6. S05 and S06: the same count from A1 S08 (long) or A1 S09 (short) at the minute end e. At a fire, the latest minute end at or before the fire second. [brief, M9: the count of roster coins with a long liquidation in the minute, read as of the last full minute; A1 rule 12]
7. A count is 0 when at least one roster coin is seen and none counts. [A1 rule 7]
8. A count is empty when no roster coin is seen: with the coins' reason when they all share one, else ALL_COINS_EMPTY. Without a roster file, every value of every setting is empty NO_ROSTER. [A1 rule 8]
9. Flags: a count carries the flags of the A1 values of the coins seen (USDC_MISSING, DUPLICATE_ROW, NO_RATE_BASE), each naming its coin, and BAD_INPUT naming each coin out for BAD_INPUT while another coin is seen. A coin out for another reason gives no flag. An empty value carries no flag. [A1 rule 10, O8]
10. S03 and S04, the z: z = (n x c - S1) / sqrt(n x S2 - S1 x S1). Here c is the count of S01 (for S03) or S02 (for S04) at e; the n = 21,600 baseline counts are the counts of that same setting at the seconds e - 1 s, e - 2 s, back to e - 21,600 s (the 6 h before e); S1 is their sum and S2 the sum of their squares. S1, S2, n x c - S1 and n x S2 - S1 x S1 are whole numbers, computed exactly, then each turned into a double exactly (both stay under 2 to the 53 while the roster is under 4,393 coins: 21,600 x 21,600 x 4,393 x 4,393 is under 2 to the 53); then one square root and one division in double precision. This is (c - mean) / spread, the spread dividing by n. [brief: the count of coins as a z-score against the last 6 h; OPEN B, C, D, E]
11. A baseline count at the second t is the count of rule 5 at t: it reads A1's values at t (as known by t: A1 rule 1) for the coins of the roster of e's week, so A1's coin values at t are asked for those coins. [A1 rules 1 and 11; OPEN F]
12. The z is empty: with the reason of its count at e when that count is empty; else SHORT_HISTORY when any of the 21,600 baseline counts is empty; else FLAT_BASE when n x S2 - S1 x S1 = 0 (every baseline count equal). The reasons are taken in that order. [rule 8; OPEN G, OPEN H]
13. The z is written unrounded, as the shortest decimal that reads back to the same double, in the form of Python's repr (2.0, -1.0, 0.3333333333333333). A count is a whole number and is never rounded. [OPEN I]
14. The z carries the flags and the coverage of its count at e; the flags of the baseline counts are not carried. [rule 9; OPEN J]
15. A second or a window before 00:00 of D reads A1's values of D-1 (A1 reads D-1's files: A1 rule 13). The z at e before 06:00:00 of D needs D-1 from 18:00:00 on. [A1 rule 13]
16. Nothing at e reads a row received after e: every A1 value read is the one known by its own moment, and a row that arrives later leaves every value at e unchanged. [R1; A1 rules 1 and 11]
17. known_at: a count's is the latest known_at of the coin values that count, else e; the z's is the latest known_at of the coin values that count in its count at e and in its 21,600 baseline counts, else e. A coin at 0 never sets it. [A1 stamp known_at]
18. stale: true when a count is empty and every roster coin is out for TRADES_HOLE or THIN_FEED; else false. The z's stale is its count's at e: SHORT_HISTORY and FLAT_BASE are never stale. [A1 stamp stale; R6, R8]
19. Every input is checked against its expected sha16 (A1's producer and source stamps, the roster file); a changed input stops the run, and nothing is written. [A1 rule 15]
20. The variants of part 2 are computed with every value, each in its own column, switched off: no reader reads them. [step 1 skill: the variants written beside, switched off]

**Open choices** (no record decides them; the recommended option first; the second is carried beside where it can be, part 2).

| Open | Rule | Option 1 (recommended) | Option 2 | Why option 1 |
|---|---|---|---|---|
| A | 4 | a coin counts when its A1 value is above 0 (1 dollar or more after A1's rounding) | a coin counts when A1 counted at least one row of the side, even one under 0.50 dollars | A2 reads A1's outputs only; A1 says 0 = nobody of that side was forced out; option 2 needs a new A1 output (a row count) |
| B | 10 | the z of the 30 s count (S01, S02) | the z of the 60 s count (A1 S05, S06), V3 | the readers read the z beside the 30 s count, at the fire second |
| C | 10 | the baseline is every second of the 6 h: 21,600 counts | the 360 minute ends in [e - 21,600 s, e), V4 | the 30 s window is thin at minute ends; O11 reads A1's windows under 60 s at every second |
| D | 10 | e is not in its baseline: e - 1 s back to e - 21,600 s | e is in it: e back to e - 21,599 s, V5 | the reading is set against its past only |
| E | 10 | the spread divides by n | by n - 1, V6 | the 6 h is the whole set the reading is set against, not a sample; the z is then exact from whole numbers |
| F | 11 | every baseline second counts the roster of e's week | the roster of the second's own week, V7 | the same coins in the count and in its baseline (differs only on Mondays before 06:00) |
| G | 12 | the full 6 h: one empty baseline count makes the z empty SHORT_HISTORY | a share of the 6 h that the owner names | 6 h is the only number the definition gives; no share is invented |
| H | 12 | no spread: empty FLAT_BASE | 0 when the count equals the baseline's one value, else empty FLAT_BASE, V8 | with no spread there is no z |
| I | 13 | the z unrounded (shortest decimal that reads back) | rounded once, half up, to a number of decimals the owner names | no number of decimals is invented; rule 10 makes the z exact |
| J | 14 | the z carries the flags of its count at e only | also the flags of its 21,600 baseline counts | one reading, one set of flags; a baseline flag names a past second, not the reading |

## 4. Edge cases

Each case is a small planted input and its exact answer. Roster BTC and ETH unless said otherwise.
- A case plants A1's outputs, A2's input: "BTC 1,000" = BTC seen with 1,000 dollars of the side in A1's window; "BTC 0" = seen, none; "BTC out R" = A1 empty with reason R. Planted A1 values need not come from real rows.
- A case marked "rows" plants files and runs them through A1 first: long rows of 1,000 dollars, each received at its stamp, unless said.
- m is a minute end, f a fire second, e either; times are seconds before or after them. c is the count at e of the setting that the z reads. A z is shown as its value; its written form is rule 13.
- B = a baseline in which 10,800 of the 21,600 baseline counts are 0 and 10,800 are 2 (mean 1, spread 1), so that z = c - 1.

**Shared: the input cases of a producer built on another producer (A1):**

| Case | Edge | Planted | Expected |
|---|---|---|---|
| N1a | input empty: NO_FILE | BTC out NO_FILE, ETH out NO_FILE | S01 to S06 empty NO_FILE, not stale, no flag |
| N1b | input empty: TRADES_HOLE | both out TRADES_HOLE | S01 to S06 empty TRADES_HOLE, stale |
| N1c | input empty: THIN_FEED | both out THIN_FEED | S01 to S06 empty THIN_FEED, stale |
| N1d | input empty: BAD_INPUT | both out BAD_INPUT | S01 to S06 empty BAD_INPUT, not stale, no flag |
| N1e | input empty: ALL_COINS_EMPTY | BTC out NO_FILE, ETH out TRADES_HOLE | S01 to S06 empty ALL_COINS_EMPTY, not stale |
| N2 | input 0 | at e BTC 0 and ETH 0 on both sides; baseline B on both sides | S01, S02, S05, S06: 0, coverage 2; S03, S04: -1 |
| N3a | the count's floor, just under and at | rows: in the 30 s window, BTC one long row of 0.49 dollars, ETH one of 0.50 dollars | A1: BTC 0, ETH 1; S01 1 (ETH); OPEN A option 2 would give 2 |
| N3b | A1's 60 s staleness floor | rows: BTC's last trade exactly 60 s before m, ETH's 61 s before; each a long row at m - 10 s | S01 at m 1 (BTC), coverage 1 |
| N4a | a 30 s window over 00:00 | rows: f = 00:00:10 of D; a BTC long row at 23:59:50 of D-1 | S01 at f 1 |
| N4b | the 6 h baseline over 00:00 | e = 00:00:00 of D; baseline B on 18:00:00 to 23:59:59 of D-1; c = 2 | S03 1 |
| N5 | the read at a fire | rows: f = m + 30 s; a BTC long row at m + 20 s, an ETH long row at m - 20 s | S01 at f 1 (BTC), age 0 s; S05 at f 1 (ETH: the minute ending m), as_of m, age 30 s; V2 beside 2 |
| N6 | too little history | every coin out NO_FILE at every second of D-1 (the store starts at D); baseline B on D from 00:00:00; c = 2 | S03 at 05:59:59 empty SHORT_HISTORY, not stale (its baseline holds 23:59:59 of D-1); S03 at 06:00:00: 1 |
| N7 | a market input with some coins unseen | roster BTC, ETH, SOL; SOL out TRADES_HOLE; BTC 1,000, ETH 0 | S01 1, coverage 2, not stale, no flag; V1 beside empty TRADES_HOLE |
| N8 | an input that arrives after e | rows: a BTC long row stamped f - 10 s, received f + 2 s; ETH 0 | S01 at f 0, also when rebuilt after the row arrived; at f + 2 s: 1 |

**A2's own cases: the counts (rules 1 to 9, 15 to 19):**

| Case | Edge | Planted | Expected |
|---|---|---|---|
| C1 | breadth | roster BTC, ETH, SOL; BTC long 1,000, ETH long 1,000, SOL short 500, all else 0 | S01 2, S02 1, coverage 3 |
| C2 | one coin, both sides | BTC long 1,000 and short 1,000; ETH 0 | S01 1, S02 1 |
| C3 | many rows, one coin | rows: five BTC long rows | A1 5,000; S01 1 |
| C4 | every coin | roster BTC, ETH, SOL; each long 1,000 | S01 3, the roster size |
| C5 | roster symbols | roster BTC, ETH, 1000PEPE; rows: one 1000PEPE long row at 0.01 x 100,000; BTC 0, ETH 0; SOL, off the roster, long 1,000 in A1's output | S01 1, coverage 3; SOL ignored |
| C6 | 30 s against 60 s | rows: a BTC long row at m - 45 s | at m: S01 0, S05 1 |
| C7 | the minute's edge | rows: a BTC long row stamped exactly m - 60 s | S05 at m 0; S05 at m - 60 s 1 |
| C8 | the last full minute | rows: f = m + 59 s; a BTC long row at m + 30 s | S05 at f 0, as_of m, age 59 s; V2 beside 1; S01 at f 1 |
| C9 | a fire at a minute end | rows: f = m; a BTC long row at m - 10 s | S01 and S05 at f equal their values at m: 1; age 0 |
| C10 | BAD_INPUT | BTC out BAD_INPUT; ETH long 1,000, short 0 | S01 1, S02 0, coverage 1, both flagged BAD_INPUT:BTC |
| C11 | flags of seen coins | BTC long 1,000 flagged DUPLICATE_ROW; ETH 0 flagged USDC_MISSING and NO_RATE_BASE | S01 1, flagged DUPLICATE_ROW:BTC, USDC_MISSING:ETH, NO_RATE_BASE:ETH |
| C12 | flags of a coin out | BTC out TRADES_HOLE; ETH 1,000 | S01 1, coverage 1, no flag |
| C13 | quiet and thin | BTC out TRADES_HOLE, ETH out THIN_FEED | S01 to S06 empty ALL_COINS_EMPTY, stale |
| C14 | no roster | no roster file | every setting empty NO_ROSTER, not stale |
| C15 | known_at | BTC long 1,000, known_at m - 20 s; ETH long 1,000, known_at m - 9.5 s | S01 2, known_at m - 9.5 s |
| C16 | a coin at 0 | BTC long 1,000, known_at m - 20 s; ETH 0 | S01 1, known_at m - 20 s |
| C17 | nothing counted | BTC 0, ETH 0 | S01 0, known_at m |
| C18 | a changed input | an A1 output whose sha16 differs from its stamp | every setting refused, nothing written |
| C19 | a full day | a whole day | 1,440 minute-end rows per setting, and one row per fire named |
| C20 | coins seen, none counted | BTC out TRADES_HOLE, ETH 0 | S01 0, coverage 1, not stale, no flag |

**A2's own cases: the z (rules 10 to 14, 17, 18) and the variants.** Roster BTC, ETH, SOL; S03 shown, S04 the same on the short side; the baseline counts are planted as the A1 values that give them.

| Case | Edge | Planted | Expected |
|---|---|---|---|
| Z1 | the z | baseline B; c = 3, then 1, then 0 | S03 2, then 0, then -1 |
| Z2 | e not in its baseline | every baseline count 1; c = 2 | S03 empty FLAT_BASE; V5 beside the square root of 21,599 (146.966 to 3 places) |
| Z3 | the far edge, in | f = m + 30 s; every baseline count 0 but a 1 at f - 21,600 s; c = 1 | S03 at f the square root of 21,599 (146.966 to 3 places) |
| Z4 | the far edge, out | the same, the 1 at f - 21,601 s | S03 at f empty FLAT_BASE |
| Z5 | a gap at the edge | baseline B; every coin out TRADES_HOLE at e - 21,600 s; c = 3 | S03 empty SHORT_HISTORY, not stale |
| Z6 | the gap just outside | baseline B; the same gap at e - 21,601 s; c = 3 | S03 2 |
| Z7 | the count at e empty | baseline B; every coin out TRADES_HOLE at e | S03 empty TRADES_HOLE, stale |
| Z8 | no spread | every baseline count 0; c = 0, then c = 2 | S03 empty FLAT_BASE both times, not stale; V8 beside 0, then empty FLAT_BASE |
| Z9 | a coin out all along | SOL out TRADES_HOLE at e and at every baseline second; BTC and ETH give baseline B; c = 2 | S03 1, coverage 2, no flag |
| Z10 | unrounded | roster of 6 coins; 10,800 baseline counts at 0 and 10,800 at 6; c = 4 | S03 1/3, written 0.3333333333333333 |
| Z11 | the spread by n - 1 | baseline B; c = 3 | S03 2; V6 beside 2 x the square root of 21,599 / 21,600 (1.99995 to 5 places) |
| Z12 | the 60 s count | baseline B on the 30 s and on the 60 s counts; at e, BTC and ETH 0 in A1 S03 and 1,000 in A1 S05 | S03 -1; V3 beside 1 |
| Z13 | minute ends | e = m; the 360 minute-end seconds of the baseline alternate 0 and 2, its other 21,240 seconds are 1; c = 3 | S03 the square root of 240 (15.492 to 3 places); V4 beside 2 |
| Z14 | the Monday roster | e = Monday 00:00:00; D's roster BTC, ETH, SOL; D-1's roster BTC, ETH; at every baseline second BTC and ETH give B and SOL counts; c = 3 | S03 1 (baseline mean 2, spread 1); V7 beside 2 |
| Z15 | the z's flags | baseline B; the count at e flagged DUPLICATE_ROW:BTC; one baseline second flagged USDC_MISSING:ETH | S03 flagged DUPLICATE_ROW:BTC only |
| Z16 | the z's known_at | at e: ETH counts with known_at e - 25 s, BTC 0; at e - 1 s: BTC counts with known_at e - 2 s, ETH 0; every other baseline count 0 | S01 1, known_at e - 25 s; S03 the square root of 21,599, known_at e - 2 s |

Every variant differs from its value in a case: V1 in N7, V2 in N5 and C8, V3 in Z12, V4 in Z13, V5 in Z2, V6 in Z11, V7 in Z14, V8 in Z8.

## 5. Test cases (run in the test step)

| Test | What runs | Passes when |
|---|---|---|
| T1 Edge cases | each case of part 4 planted (A1 outputs as files; the "rows" cases as raw files through A1), run through the producer | every setting the case is about gives its exact answer, coverage, flags and stamps, and every variant named gives its own |
| T2 Two readings | each case through the independent reading (oracle_A2_v1.py: plain loops over A1's coin values; the z from its whole-number sums by rule 10), before building | it equals the hand answer; a z equals it to the last bit |
| T3 Real days | 17 Sep, 28 Jul, 19 Aug: every setting and every variant, at every minute end and at every fire | every value equals an independent recompute from the raw files (oracle_A2_v1.py over oracle_A1_v1.py's coin values); every z bit for bit |
| T4 Stamps and empties | every value of T3 | the 8 stamps filled; empty never 0; known_at never after as_of; a count never above its coverage; the coverage never above the roster size; SHORT_HISTORY and FLAT_BASE only on S03 and S04 |
| T5 Same bytes | each day built twice | identical files |
| T6 Levels | from T3 | the scale and the limits written into part 1: per setting the minute ends and fires at 0, the middle and top non-zero count, the coverage; the z's middle and range; the values empty SHORT_HISTORY or FLAT_BASE (28 Jul: the outage and the 6 h after it); each variant against its value |
