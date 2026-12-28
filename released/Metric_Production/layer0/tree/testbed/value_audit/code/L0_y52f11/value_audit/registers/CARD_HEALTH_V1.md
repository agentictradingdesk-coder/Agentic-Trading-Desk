# HEALTH: the card (edition 1)

Producer HEALTH (P = HEALTH): the health check of every number, per coin. One function over any producer's setting: its input is a setting. Built on that producer's day rows (as arguments) and on LEVELS (the coin's own 14 days, prod_LEVELS_v1.py). Tested on A1 (its 13 settings, SETTINGS_A1_V2.tsv). Status: defined, built and tested (the JUDGE, 4 Oct 2026, PAPER F258). Sources: the JUDGE lane's brief of 4 Oct 2026 (quoted below), CARD_A1_V3.md, CARD_LEVELS_V2.md, and A1's own rows of the 6 standard days (part 1, the levels). Old values and old code are never a source.

The brief, word for word where it rules: "For each setting, each coin and the market, each day D it gives: coverage (minute ends with a value, of 1,440), empty minute ends by reason, stale minute ends, zero share, the longest run without a value, the time of the last value; and a state: OK, STALE or STOPPED". "STOPPED: no value all day, or 0 all day where the coin's own 14 days are mostly non-zero; STALE: stale or empty minute ends above a level." "Every level is measured, never invented." The test: "on 20260917 every A1 setting and coin is OK (or each exception explained by A1's own rows); on 20260728 the outage (06:30 to 08:49) is caught for the coins and the market."

## 1. Purpose and meaning

**What it is.** For one setting of a producer, for each coin and for the market, for one UTC day D: how many of D's 1,440 minute ends had a value, why the others were empty, how many were stale, how many values were 0, the longest stretch without a value, the time of the last value, and one state word: OK, STALE or STOPPED.

**What it is used for.** Before a reader trusts a number for a coin on a day, the state says whether that number was working: OK (as on a normal day), STALE (more minute ends without a fresh value than any normal day measured), STOPPED (no value all day, or 0 all day where the coin's own 14 days are mostly non-zero). It answers one question: is this metric working on this coin today.

**How to read it.**
- coverage 1,440 = a value at every minute end. 0 is a value: a coin seen with no liquidation counts in coverage.
- empty minute ends are counted by the input's reason (A1: NO_FILE, TRADES_HOLE, THIN_FEED, BAD_INPUT, ALL_COINS_EMPTY, NO_ROSTER); stale minute ends are those the input stamps stale (A1: TRADES_HOLE and THIN_FEED, the feed quiet or thin).
- stale_or_empty is the count the STALE rule reads (each minute end once).
- zero_share = the minute ends at 0 among those with a value, 4 decimals.
- longest_gap = the longest run of minute ends in a row without a value, inside D.
- last_value = the minute of D (0 = 00:00, 1,439 = 23:59) of the last minute end with a value.
- During the day, at(e) gives the day so far: only STALE can be said before 23:59 (STOPPED speaks of a whole day).
- Empty = no value: zero_share and last_value when no minute end had a value (NO_VALUE). The state is never empty.

**Who reads it.** Left out of this copy: which of our strategies and labels read these settings, and how. (The empty lines keep the line numbers that other documents name.)






**The five decisions.** Left out of this copy: which setting helps with the entry, the side, fade or ride, the exit and the why. Every card has to say it for all five.

**The settings** (registers/SETTINGS_HEALTH_V1.tsv): one per A1 setting. The seen rule is the rule of A1 that empties a value: the 60 s rule (A1 rule 5 at e: files, a trade in the last 60 s, not thin, no bad row), the 630 s rule of S07 (A1 rule 9, the owner's B) and the market rule (A1 rule 8: no coin seen).

| Setting | Input | Scope | Seen rule | Level L (rule 10c) | 14 days from |
|---|---|---|---|---|---|
| A1.S01 to A1.S06 | A1 S01 to S06 | coin | 60 s | 26 | LEVELS A1.S01 to A1.S06 |
| A1.S07 | A1 S07 | coin | 630 s | 92 | LEVELS A1.S07 |
| A1.S08 to A1.S11 | A1 S08 to S11 | coin | 60 s | 26 | LEVELS A1.S08 to A1.S11 |
| A1.S12, A1.S13 | A1 S12, S13 | market | market | 0 | LEVELS A1.S12, A1.S13 |

**The levels, measured** (4 Oct 2026, A1's own rows of the 6 standard days, prod_A1_v1.day(); measured by measure_he_v1.py, a count of each row, nothing else; kept with its outputs m_<D>.tsv in ${DATA_DRIVE}/judge_scratch/health_t/tools and /m). stale_or_empty of each (setting, coin) pair, the most on each day; a pair with no value all day (rule 10a) is left out. A day "without an outage" is a day on which the market had a value at every minute end: 16 Sep, 17 Sep, 27 Jul, 18 Aug and 19 Aug (1,440 of 1,440 for S12 and S13 on each); 28 Jul had no market value at 138 minute ends (A1's card: "no coin was seen for 138 minutes").

| Seen rule | 16 Sep | 17 Sep | 27 Jul | 18 Aug | 19 Aug | 28 Jul (the outage) |
|---|---|---|---|---|---|---|
| 60 s: S01 to S06, S08 to S11 | 10: WLFI, thin 09:40 to 09:49 | 0 | 26: ETC, thin 20:43 to 20:53 (11) and 21:29 to 21:43 (15) | 13: FARTCOIN, thin 11, trades hole 2 | 0 | 138 to 146: every coin (S08: 39 coins 138, 3 at 139, 4 at 140, ENA 144, VVV 146) |
| 630 s: S07 | 21: WLFI | 10: ATOM | 59: ETC; GRAM 11 | 92: FARTCOIN (7 stretches of 10 to 15); CRV 31, VIRTUAL 11, WLFI 11, ICP 10, CHIP 5 | 10: FARTCOIN; CHIP 5 | 151 to 162: every coin (45 at 151) |
| market: S12, S13 | 0 | 0 | 0 | 0 | 0 | 138: 06:30 to 06:59 and 07:02 to 08:49 |
| pairs above 0, 60 s rule | 10 of 440 | 0 of 440 | 8 of 438 | 8 of 408 | 0 of 408 | 438 of 438 |

- The level L of a setting is the most stale_or_empty of any coin, on the 5 days without an outage, over the settings that share its seen rule (OPEN L: A; OPEN G: A): 26 for the 60 s rule (ETC, 27 Jul), 92 for S07 (FARTCOIN, 18 Aug), 0 for the market. The outage gave 138 or more on the 60 s rule (112 above its level), 151 or more on S07 (59 above), 138 on the market.
- Measured without 17 Sep (held out as the test day): the same 26, 92 and 0 (17 Sep's most were 0, 10 and 0).
- S10 and S11 alone (OPEN G, B) would give 10 (WLFI, 16 Sep): ETC and FARTCOIN, the coins of 26 and 13, have no USDC contract.
- No value all day (rule 10a): S10 and S11 for the coins with no USDC contract: 20 coins on 16 and 17 Sep, 21 on 27 and 28 Jul, 16 on 18 and 19 Aug (A1 rule 6, O10: empty NO_FILE at 1,440 of 1,440).
- "Mostly non-zero" (rule 9), measured by LEVELS for 17 Sep (the 14 days 3 to 16 Sep, all 13 settings, job 5003 on the Mac): 5 of 530 pairs: A1.S12 market (11,079 non-zero of 20,160, 55.0%), A1.S13 market (10,818, 53.7%), A1.S07 BTC (652,264 of 1,209,600 seconds, 53.9%), ETH (55.2%), ZEC (66.0%). For every other pair a day of 0 is not STOPPED; A1.S08 BTC, for example, has 2,448 non-zero minutes of 20,160 (12.1%).
- 0 all day (every value 0) happens on every day for the thin windows: on 17 Sep S01 for 10 coins, S02 for 7, S10 for 7, S11 for 4; none of them is mostly non-zero.

**Put to the owner** (the JUDGE, 4 Oct 2026). Two points, each kept as ruled, a variant beside where a state would change:
- "Mostly non-zero" (more than half) leaves A1.S08 BTC OK on a day of 0 (12.1% non-zero in its 14 days; were the minutes independent, a day of 0 by luck would have the chance (17,712 / 20,160) to the power 1,440, under 1 in 10 to the 80): a dead liquidation stream with live trades would read OK. The owner's rule stays; changing it is the owner's call.
- No value all day is STOPPED (the owner's rule) also for a coin that never had one: S10 and S11 of the 20 coins with no USDC contract are STOPPED every day. Beside, switched off: '.never_off', NEVER when the coin's own 14 days had no value either (LEVELS n + n_zero = 0; A1.S10 AERO on 17 Sep: n 0, n_zero 0, n_empty 4,320).

- On 28 Jul (the 14 days 14 to 27 Jul, job 5003) one pair is mostly non-zero: A1.S07 ETH (632,686 non-zero seconds of 1,209,600, 52.3%); the market is not (S12 8,528 of 20,160, 42.3%).

**The scale and the limits** (T6, measured 5 Oct 2026 from A1's rows of the 6 standard days, job 5012 on the Mac; LEVELS's rows given for 17 Sep and 28 Jul, not for the 4 others, where rule 10b cannot be read and a pair at 0 all day is OK flagged NO_LEVELS):

| Day | Pairs | OK | STALE | STOPPED | The pairs not OK, from A1's own rows | NO_LEVELS |
|---|---|---|---|---|---|---|
| 16 Sep | 530 | 490 | 0 | 40 | S10 and S11 of the 20 coins with no USDC contract: NO_FILE at 1,440 of 1,440 (A1 rule 6, O10) | 28 |
| 17 Sep | 530 | 490 | 0 | 40 | the same 20 coins; beside, NEVER for all 40 (their 14 days had no value either) | 0 |
| 27 Jul | 530 | 488 | 0 | 42 | S10 and S11 of 21 coins with no USDC contract (ETC 26 on the 60 s rule: at the level, OK) | 15 |
| 18 Aug | 486 | 454 | 0 | 32 | S10 and S11 of 16 coins with no USDC contract (FARTCOIN 92 on S07: at the level, OK) | 47 |
| 19 Aug | 486 | 454 | 0 | 32 | S10 and S11 of 16 coins with no USDC contract | 7 |
| 28 Jul | 530 | 0 | 488 | 42 | STALE: every pair with a value, 138 to 140 of its empty minute ends inside 06:30 to 08:49, at most 22 outside, none above its level from outside the window alone; the market 138 above 0; STOPPED: S10 and S11 of 21 coins with no USDC contract | 0 |

- Live, through at(e) on 28 Jul: the market is first above its level at 06:30 (at(06:30:30) STALE, at(06:29:30) OK); BTC's and ETC's S08 at 06:56 (the 27th empty minute end); BTC's S07 at 08:02 (the 93rd).
- 0 all day on 17 Sep: S01 10 coins, S02 7, S10 7, S11 4 (none mostly non-zero, all OK); on 28 Jul S01 7, S02 24, S04 6, S10 3, S11 10.
- A day of 0 is STOPPED only where the 14 days are mostly non-zero: on 17 Sep that can happen to 5 of 530 pairs, on 28 Jul to 1 (rule 10b); for the other pairs a stopped liquidation stream with live trades reads OK (put to the owner, above).

## 2. Inputs and outputs

**Inputs**, for a day D and one setting:

| Input | From | Days read |
|---|---|---|
| the setting's rows at the 1,440 minute ends of D, per coin (coin scope) or MARKET (market scope) | the input producer's day(): A1 prod_A1_v1.day(D), given as the argument inputs['A1'][D] | D |
| the coin's own 14 days: the counts n (non-zero values), n_zero and n_empty of the setting | LEVELS's day rows of D: '<setting>.n', '.n_zero', '.n_empty' (prod_LEVELS_v1.day(D)), the argument inputs['LEVELS'][D] | D-14 to D-1, through LEVELS |
| the input's empty reasons | the input's card: A1's "Empty reasons" (NO_ROSTER, NO_FILE, TRADES_HOLE, THIN_FEED, BAD_INPUT, ALL_COINS_EMPTY) | |
| the level L | registers/SETTINGS_HEALTH_V1.tsv (measured, part 1) | |
| the moment e | given by the caller (at) | the day of e |

When inputs is None, HEALTH calls A1's day(D) and LEVELS's day(D) itself (heavy: LEVELS of 17 Sep took 651 s on the Mac with 12 workers). The A1 files are read only by A1, through its reader.

**Outputs**, per setting, for each coin or MARKET that has rows in the input of D (A1: the roster coins for S01 to S11, MARKET for S12 and S13), one row per output, as_of D 23:59 (the last minute end of D), and at a moment the caller names (at(e, coin): the same over the minute ends up to the last full minute end at or before e, as_of that minute end, for the coin named and the market). day() gives the whole day once, not a row at each of the 1,440 minute ends: the day so far at any minute end is at(e), by the same function (rule 16).

| Output | Content |
|---|---|
| '<setting>' | the state: OK, STALE or STOPPED (rule 10) |
| '.coverage' | minute ends with a value, of those counted (1,440 for a whole day) |
| '.empty.<R>' | minute ends empty with the reason R, one output per reason of the input's card (A1: six) |
| '.stale' | minute ends whose stale stamp is true |
| '.stale_or_empty' | minute ends empty or stale, each once: what rule 10c reads |
| '.zero' | minute ends with the value 0 |
| '.zero_share' | zero / coverage, rounded once to 4 decimals, half up, written with 4 decimals (1.0000, 0.0007); empty NO_VALUE when coverage is 0 |
| '.longest_gap' | the longest run of minute ends in a row without a value, inside D |
| '.last_value' | the minute of D of the last minute end with a value (0 to 1,439); empty NO_VALUE when none |
| '.never_off' | beside, switched off: the state with NEVER where rule 10a gives STOPPED and the coin's 14 days had no value either (rule 12) |

A row is (coin or MARKET, as_of_us, value or None, known_at_us, stale, empty_reason, flags), as A1; the state's value is its word.

| Stamp | Content |
|---|---|
| producer | HEALTH, its settings file, A1 and LEVELS with their readers and stamper, each with sha16 |
| source | the manifests of A1's day D and of LEVELS's day D (every file read, each with sha16) |
| as_of | D 23:59 (a whole day), or the last full minute before e (at) |
| known_at | the latest known_at of the input rows counted and of the LEVELS rows read (A1: a value's latest row arrival, else its minute end); never after as_of |
| age_at_entry | at a fire: the fire second less as_of |
| max_staleness | 60 s (A1's: the day so far is as fresh as its last minute end) |
| stale | false: a HEALTH number is a count of rows already in; the state says how stale the input was |
| empty_reason | none, or NO_VALUE |

- Empty reasons: NO_VALUE
- NO_VALUE is new: zero_share and last_value when no minute end counted had a value; A1 has no name for it. A1's reasons are counted (the '.empty.<R>' outputs), never passed on.
- Flags: NO_LEVELS
- NO_LEVELS is new: on the state, when every value counted is 0 and the coin's 14 days are unknown (LEVELS's rows missing or empty NOT_FILLED), so rule 10b could not be checked. A1's flags stay on A1's rows; HEALTH passes none on.

## 3. Where the information comes from, and how it is processed

**Source.** The input producer, never the old record: A1's day() rows (its 13 settings, no variants), and LEVELS's day() rows of the same day (its counts of the 14 days). HEALTH reads no Tardis file itself.

**Processing.** Each line is a requirement; its ruling is in brackets.
1. The minute ends counted: day(D) counts the input's rows of the coin (or MARKET) at D's 1,440 minute ends, 00:00 to 23:59 (A1's day call). at(e) counts those with as_of up to m_r, the last full minute end at or before e (A1 rule 12), and gives its rows as_of m_r. A row after m_r never counts (A1 rule 11). One row per minute end counted: a minute end without its row, or with two, stops the run (REFUSED). A coin with no row at any minute end of D has no HEALTH row (A1 without a roster: no coin row) [brief: "of 1,440"].
2. coverage = the minute ends counted with a value (a 0 is a value; A1 rule 7) [brief: "minute ends with a value, of 1,440"].
3. empty.<R> = the minute ends counted that are empty with the reason R, for every reason R of the input's card (the settings' reasons column); a reason the card does not name stops the run (REFUSED) [brief: "empty minute ends by reason"].
4. stale = the minute ends counted whose stale stamp is true [brief: "stale minute ends"].
5. stale_or_empty = the minute ends counted that are empty or stale, each once [brief: "stale or empty minute ends"].
6. zero = the minute ends counted with the value 0; zero_share = zero / coverage, exact, rounded once to 4 decimals, half up, written with 4 decimals (each count of 1,440 keeps its own share: 1 / 1,440 = 0.000694 is 0.0007); empty NO_VALUE when coverage is 0 [brief: "zero share"].
7. longest_gap = the most minute ends in a row, among those counted, without a value; a run starts at 00:00 of D at the earliest [brief: "the longest run without a value"].
8. last_value = (as_of - D 00:00) / 60 s of the last minute end counted with a value; empty NO_VALUE when none [brief: "the time of the last value"].
9. The coin's own 14 days: LEVELS's rows of D for the same setting and coin (or MARKET): n, n_zero, n_empty of D-14 to D-1. Known when all three are numbers. Mostly non-zero = n > n_zero (OPEN M: A) [brief: "the coin's own 14 days are mostly non-zero"].
10. The state, the first that holds:
   - a. STOPPED: the day is whole (m_r = 23:59 of D) and coverage is 0 [brief: "no value all day"].
   - b. STOPPED: the day is whole, coverage is 1 or more, zero = coverage, and the 14 days are known and mostly non-zero (OPEN Z: A) [brief: "0 all day where the coin's own 14 days are mostly non-zero"].
   - c. STALE: stale_or_empty > L, L the setting's level (SETTINGS_HEALTH_V1.tsv: 26, 92 or 0; OPEN L: A, OPEN G: A) [brief: "stale or empty minute ends above a level"].
   - d. OK.
   On a part day (at(e) before 23:59) a and b are not read (OPEN W: A).
11. NO_LEVELS: the state carries the flag 'NO_LEVELS:<coin or MARKET>' when coverage is 1 or more, zero = coverage, and the 14 days are not known: rule b could not be checked (OPEN N: A). On a part day no flag (b is not read).
12. '.never_off', beside, switched off: NEVER where rule a gives STOPPED and the 14 days are known with n + n_zero = 0; else the state (OPEN S: A).
13. Stamps: as_of D 23:59 for day(), m_r for at(); known_at the latest known_at of the rows counted and of the three LEVELS rows read (each at or before its as_of), else as_of; stale false; max_staleness 60 s; empty_reason NO_VALUE where rules 6 and 8 say; the 8 stamps through A1's stamper, which refuses a value beside a reason and a known_at after as_of.
14. A changed file stops the run and nothing is written (A1 rule 15): without inputs, HEALTH calls A1's day(D) first, which checks every file.
15. Inputs as arguments: day(D, inputs={'A1': {D: rows}, 'LEVELS': {D: rows}}) and at(e, coin, inputs=...); each rows may be (rows, manifest). Without inputs, HEALTH calls A1's day(D) and LEVELS's day(D). LEVELS's rows may be absent (inputs['LEVELS'] without D): the 14 days are then not known (rule 9).
16. One function: day(D) and at(e) both count through the same function, so at(e) at 23:59:00 to 23:59:59 equals day(D).

**Open choices**, the recommended first, ruled by the JUDGE (4 Oct 2026, the owner's delegation of the JUDGE seat):
- OPEN L, the level: A. the most stale_or_empty of any coin on the 5 standard days without an outage (part 1: 26, 92, 0); B. one under the fewest of the outage of 28 Jul (137, 150, 137). Ruled A: STALE says "worse than every normal day measured"; the outage is 112, 59 and 138 above A.
- OPEN G, settings that share a seen rule: A. one level per seen rule, measured over every setting that uses it; B. each setting its own most (S10 and S11: 10). Ruled A: the same thin stretch empties S08 and S10 of a coin together, so it gives them the same state.
- OPEN M, mostly non-zero: A. n > n_zero, the empty points left out (LEVELS rule 5); B. n > n_zero + n_empty. Ruled A. On 17 Sep the two agree for all 530 pairs (n_empty is 0 for each of the 5 mostly non-zero pairs).
- OPEN Z, 0 all day: A. every value counted is 0, coverage 1 or more; B. all 1,440 minute ends at 0. Ruled A: a day of 0 and gaps never showed a non-zero value; its gaps are also read by rule c.
- OPEN W, a part day: A. before 23:59 only rule c (STALE or OK); B. every rule on the part day. Ruled A: under B the market at 00:00 with its first value 0 is STOPPED (its 14 days are mostly non-zero), 700 of 1,440 market minutes of 17 Sep are 0.
- OPEN N, the 14 days not known on a day of 0: A. rule b not read, the state flagged NO_LEVELS; B. the state empty. Ruled A: rules a, c and d need no history.
- OPEN S, a coin that never had a value (a USDC-only setting and no USDC contract): A. STOPPED as the owner's rule says, NEVER beside switched off; B. NEVER as the state. Ruled A, put to the owner (part 1).

## 4. Edge cases

Each case is a planted input and its exact answer: the state of the setting for the coin (or the market) for the whole day D (at day) or for the day so far at a fire (at fire+<s>), with the outputs beside where they are the point; at day.<output> the answer is that output. Day D = 21 Aug 2026, m = 12:00 unless said; minute end k of D is 00:00 + k minutes (k = 0 to 1,439; 720 = 12:00). A case planted as files (roster, liquidation rows, trades, files) is read by A1 on those files; a case planted as input rows hands HEALTH A1's rows directly (a planted input producer: A1's planter thins a feed only around m, so THIN_FEED, a stale value and a broken input are planted as rows). LEVELS's rows of D are given as the argument: by default n 0, n_zero 20,160, n_empty 0 for every setting, coin and the market (never mostly non-zero). Stamps: known_at in seconds from as_of; as_of as the minute of D. The plant grammar is in code/oracle_HEALTH_v1.py.

**Shared by every producer built on another producer (the input cases N1 to N8 of the skill):**

| Case | Edge | Planted | Expected |
|---|---|---|---|
| N1a | the input empty, NO_FILE | BTC's USDT liquidation file of D missing; roster BTC, ETH | S08 and S07 BTC: STOPPED, NO_FILE 1,440, coverage 0, longest_gap 1,440, zero_share and last_value empty NO_VALUE; S12: OK, coverage 1,440 (ETH) |
| N1b | the input empty, TRADES_HOLE | BTC's trades stop at 22:00:30 | S08 and S07: STALE, TRADES_HOLE 118 (22:02 to 23:59), stale 118, last_value 1,321 (22:01); S12: OK (ETH) |
| N1c | the input empty, THIN_FEED | input rows: BTC S08 empty THIN_FEED at 10:00 to 10:29, 0 elsewhere | STALE: THIN_FEED 30, stale 30, coverage 1,410, longest_gap 30 |
| N1d | the input empty, BAD_INPUT | a BTC row with no price at 11:59:56 | S08 and S01: OK, BAD_INPUT 1; S07: OK, BAD_INPUT 11 (12:00 to 12:10); S12: OK, coverage 1,440 (ETH counts) |
| N1e | the input empty, ALL_COINS_EMPTY | BTC's trades stop at 22:00:30; ETH's USDT file of D missing | S12 and S13: STALE, ALL_COINS_EMPTY 118, stale 0; S08 BTC: STALE |
| N1f | the input empty, NO_ROSTER | no roster file | S12 and S13: STOPPED, NO_ROSTER 1,440; no coin row (E27) |
| N2 | the input 0 | no liquidation all day | OK: coverage 1,440, zero 1,440, zero_share 1.0000 |
| N3a | the floors: stale_or_empty exactly at each level | input rows: BTC S08 26, S07 92, S10 26 empty minute ends from 01:40; the market none | every setting OK |
| N3b | the floors: one above each level | input rows: BTC S08 27, S07 93, S10 27 empty minute ends; the market one, at 11:40 | every setting STALE |
| N3c | the floor of rule 10b: n equal to n_zero | input 0 all day; 14 days n 10,080, n_zero 10,080, n_empty 0 | OK |
| N3d | the floor of rule 10b: n one above n_zero | input 0 all day; 14 days n 10,081, n_zero 10,079, n_empty 0 | STOPPED |
| N4 | a window crossing 00:00 | BTC's USDT liquidation file of D-1 missing | S08 and S01: NO_FILE 1 (00:00); S07: NO_FILE 11, longest_gap 11; all OK |
| N5 | the read at a fire | BTC's trades stop at 11:30:30; a fire at 12:00:30 | S08: STALE (29 of 721 so far); S12: OK, coverage 721 |
| N6a | too little history: the 14 days not filled | no liquidation; LEVELS NOT_FILLED for BTC | S08: OK flagged NO_LEVELS:BTC; S12: OK, no flag |
| N6b | too little history: LEVELS's rows of D not given | no liquidation; no LEVELS rows of D | S08 and S12: OK, flagged NO_LEVELS |
| N7 | a market input with some coins unseen | SOL's USDT liquidation file of D missing; BTC's trades stop at 22:00:30 | S08 SOL: STOPPED; S12: OK, coverage 1,440 |
| N8 | an input that arrives after e | BTC's trades stop at 12:00:30; a row of 11:59:50 received at 12:00:05; a fire at 12:00:30 | OK: coverage 721, nothing empty so far, value 0 at 12:00 |

**HEALTH's own cases:**

| Case | Edge | Planted | Expected |
|---|---|---|---|
| E1 | a changed file | BTC's USDT file of D changed after the expected list | every setting REFUSED |
| E2a | at(e) in the last minute is the whole day | BTC's USDT file of D missing; a fire at 23:59:30 | STOPPED, as_of 23:59, NO_FILE 1,440 |
| E2b | at(e) one minute before is a part day | BTC's USDT file of D missing; a fire at 23:58:59 | STALE, as_of 23:58, NO_FILE 1,439 |
| E3a | a fire exactly at a minute end counts it | BTC's trades stop at 11:32:30; a fire at 12:00:00 | STALE: 27 empty of 721 |
| E3b | a fire one second before the minute end | BTC's trades stop at 11:32:30; a fire at 11:59:59 | OK: 26 empty of 720 |
| E4 | a reason the input card does not name | input rows: BTC S08 empty with the reason WEIRD at 01:40 | REFUSED |
| E5a | stale and empty counted once | input rows: BTC S08 empty TRADES_HOLE 01:40 to 01:59, the value 7 stamped stale 02:00 to 02:05 | OK: stale_or_empty 26 |
| E5b | a stale value counts | input rows: BTC S08 the value 7 stamped stale 01:40 to 02:06 | STALE: stale_or_empty 27; zero_share 0.9813 |
| E6 | zero_share of one zero | input rows: BTC S08 the value 5 at 00:00 to 23:58, 0 at 23:59 | zero_share 0.0007 |
| E7a | zero_share with no value | BTC's USDT file of D missing | zero_share empty NO_VALUE |
| E7b | last_value with no value | BTC's USDT file of D missing | last_value empty NO_VALUE |
| E8 | the longest of two runs, one ending at 23:59 | input rows: BTC S08 empty 00:00 to 00:09 (TRADES_HOLE) and 23:40 to 23:59 (NO_FILE) | STALE: longest_gap 20, last_value 1,419 |
| E9 | one run of two reasons | input rows: BTC S08 empty TRADES_HOLE 08:20 to 08:29, BAD_INPUT 08:30 to 08:39 | OK: longest_gap 20 |
| E10 | one value, at 00:00 | input rows: BTC S08 0 at 00:00, empty NO_FILE after | STALE: coverage 1, last_value 0 |
| E11 | the 14 days partly unknown | input 0 all day; 14 days n 10,081, n_zero 10,079, n_empty empty | OK flagged NO_LEVELS:BTC (n and n_zero alone would give STOPPED) |
| E12 | mostly non-zero leaves the empty points out | input 0 all day; 14 days n 10,000, n_zero 9,000, n_empty 5,000 | STOPPED |
| E13 | 0 all day with gaps, the 14 days mostly non-zero | input rows: BTC S08 empty 00:00 to 01:39, 0 after; 14 days n 20,000, n_zero 160 | STOPPED |
| E14 | one non-zero value breaks 0 all day | input rows: BTC S08 1 at 11:40, 0 elsewhere; 14 days mostly non-zero | OK |
| E15 | a part day does not read rule 10b | input 0 all day; 14 days mostly non-zero; a fire at 12:00:30 | OK so far |
| E16 | a part day carries no NO_LEVELS | no liquidation; LEVELS NOT_FILLED; a fire at 12:00:30 | OK, no flag |
| E17 | no NO_LEVELS when a value is not 0 | a 1,000-dollar long at 11:59:30; LEVELS NOT_FILLED | OK, no flag |
| E18 | no value all day, the 14 days unknown | BTC's USDT file of D missing; LEVELS NOT_FILLED | STOPPED, no flag, NEVER beside not given |
| E19 | a coin that never had a value: NEVER beside | BTC with no USDC contract; 14 days n 0, n_zero 0, n_empty 20,160 | S10 and S11 STOPPED, NEVER beside; S08 OK |
| E20 | NEVER beside, one value in 14 days | BTC with no USDC contract; 14 days n 0, n_zero 1 | STOPPED, beside STOPPED |
| E21 | known_at from the last minute end | a 1,000-dollar long at 23:58:30 | OK, known_at 30 s before as_of 23:59 |
| E22a | every setting, a coin with no USDC contract | a long of 1,000 and a short of 500 at 11:59:30; BTC with no USDC contract | S10, S11 STOPPED; every other setting OK |
| E22b | every setting, a coin with a USDC contract | a long of 1,000 at 11:59:30; BTC with a USDC contract | every setting OK |
| E23 | an input row missing | input rows: BTC S08 no row at 01:40 | REFUSED |
| E24 | the coverage as the answer | BTC's USDT file of D-1 missing | coverage 1,439, 1,429, 1,439 and 1,440 |
| E25 | the first minute end of D | BTC's USDT file of D-1 missing; a fire at 00:00:30 | OK so far; zero_share and last_value empty NO_VALUE |
| E26 | a coin missing from LEVELS's rows | no liquidation; LEVELS's day without BTC's S08 rows | S08: OK flagged NO_LEVELS:BTC; S12: OK |
| E27 | a coin with no input row has no HEALTH row | no roster file | no S08 or S10 row for BTC |

## 5. Test cases (run 4 and 5 Oct 2026)

| Test | What runs | Passes when | Result |
|---|---|---|---|
| T1 Edge cases | each case through prod_HEALTH_v1 (code/prove_HEALTH_v1.py): a case planted as files is written as real Tardis files by plant_A1_v1.py and read by A1 inside HEALTH, with the expected list; a case planted as input rows hands HEALTH the rows; LEVELS's rows as planted; day() for day, at() at a fire | every setting the case is about gives its exact state or output, flags, stamps and the outputs it states; a changed file, a reason the card does not name and a missing row are REFUSED | PASS: 49 cases planted (6.2 s) and run in 15.8 s (3 workers, the workspace) |
| Breaks | one rule of the producer changed in memory (prove_HEALTH_v1.py --break) | every break fails | level_at (rule 10c: at the level is STALE): 21 failures; soe_twice (rule 5: a stale empty counted twice): 23; zero_all_1440 (OPEN Z, B): 2; part_day_stops (OPEN W, B): 6; mostly_with_empty (OPEN M, B): 1; half_even (rule 6): 1 |
| T2 Two readings | each case through the independent reading code/oracle_HEALTH_v1.py (written from this card; A1's values from oracle_A1_v1.py at each minute end), checked by edges_check_v14.py --card | it equals the hand answer | SELFTEST: ALL EXPECTATIONS HOLD; EDGES HEALTH: 49 cases, 13 settings: PASS |
| T3 Real days | the 6 standard days (job 5012 on the Mac: prove_HEALTH_v1.py --real, A1's and LEVELS's cached day rows of job 5003): every output of every pair against a recompute written apart (the reading's rules, oracle_HEALTH_v1.health, on A1's real rows, the 14 days read apart from LEVELS's rows) and against the step 1 measure (measure_he_v1.py, m_<D>.tsv: coverage, empties by reason, stale, zero, the longest run, the last value) | every value equal, every difference explained; 17 Sep OK but for exceptions A1's rows explain; 28 Jul the outage caught for the coins and the market | EQUAL on all 6 days: 9,010 values of 530 pairs a day (8,262 of 486 in Aug) and 5,830 counts (5,346); no difference to explain. 17 Sep: 490 OK, 40 STOPPED, each S10 or S11 of a coin with no USDC contract, NO_FILE at 1,440 of 1,440 in A1's rows. 28 Jul: 488 STALE and 42 STOPPED, all 530 caught (part 1) |
| T4 Stamps and empties | every row of the timed day() through stamp_rows | the 8 stamps filled; known_at never after as_of; the stamper refuses a value beside a reason and a known_at after as_of | PASS on all 6 days: 7,950 stamps a day (7,290 in Aug), 0 faults; refused 2 of 2 |
| T5 Same bytes | day() run twice | the same hash | 17 Sep f069d9592ace776c twice; 28 Jul 09f7d85b2c99ab50 twice; 16 Sep f425960725c79b9f, 27 Jul 35df646c20beef35, 18 Aug b104f0d3ed201fa4, 19 Aug 8e7c30ad0a92166b, each twice |
| T6 Levels | part 1 | the levels measured and the states of the 6 days written | written (part 1) |

Timing: day(20260917) from the input rows: 0.29 s on the Mac, 195 names, 7,950 rows (A1's and LEVELS's day rows loaded from the cache in 0.3 s); 0.23 to 0.29 s on each of the 6 days. Without inputs, day() calls A1's day (6 to 7 s with 4 workers) and LEVELS's day (651 s for 17 Sep with 12 workers).
