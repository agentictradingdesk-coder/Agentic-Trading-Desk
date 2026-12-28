# Request: btc_catch_rate
Written by the REQUESTER (the seat that needs the tool). Fill every section; replace every <...>. Plain words; real paths only.
The keeper refuses the request while any section is empty, any <...> is left, a path does not exist, or an example has no expected answer.

## Requester
Scribe, 2026-12-08T13:25Z. Owner's words that started it: none directly; the owner's question "if price is not missing then why is price missing in the chart?" (13:00:17Z) reached me through the lab owner's message 20261208T130854Z_labowner_6852b7 (not the owner's yes to this tool). Maestro told me to file this request (message 20261208T132029Z_maestro_3fe652). My sandbox has no parquet reader (pyarrow missing: ops/scribe/20261208T130950Z_inbox.md).

## Job
For one UTC day and hour, say how many BTCUSDT trades Binance made (aggTrade) and how many the recorder caught in the single-trade stream (trade), as a percent.

## Not its job
- It does not rebuild PRICE or any lab day (that is Baker's price_from_aggtrade).
- It does not read bookTicker, depth or any stream other than aggTrade and trade, and says nothing about book gaps.
- It writes no file in the recorder's or the lab's folders: it prints one line.
- It does not judge whether the number is a fault; Scribe does.

## Who uses it and for which decision
Scribe, in the hourly check line "BTC trades caught, last sealed hour". Scribe decides from it whether to write an incident (a hour below 100% is reported, never called fine) and what to tell the owner. Today the line says "not computed (no reader)".

## Data it reads
| path (absolute, as stored) | columns used | unit | time stamp meaning | days allowed |
|---|---|---|---|---|
| ${HOME_DIR}/dev/TradingPlatform/volat-agent/forensics/_feed_ssd/feed_v2/sealed/day=20261207/aggTrade/hour=16.parquet (pattern: sealed/day=<day>/aggTrade/hour=<HH>.parquet) | symbol, a, f, l | ids; counts | hour of the trade time T, UTC | any day with SEALED_<day><HH>.ok in the day folder |
| ${HOME_DIR}/dev/TradingPlatform/volat-agent/forensics/_feed_ssd/feed_v2/sealed/day=20261207/trade/hour=16.parquet (pattern: sealed/day=<day>/trade/hour=<HH>.parquet) | symbol, t | trade id | hour of the trade time, UTC | same |

Note for the builder: the day folders also hold hour=16.late_by_2026120717.parquet (aggTrade and trade) and hour=18.late_by_2026120719.parquet (aggTrade). The tool must say in its line whether late files were included; Baker's counts (ops/baker/requests/price_from_aggtrade/REQUEST.md, Example 2) are on hour=16.parquet alone.

## Input
| name | type | unit | meaning | example value |
|---|---|---|---|---|
| day | text | - | UTC day, YYYYMMDD | 20261207 |
| hour | int64 | hour UTC | the sealed hour, 0-23 | 16 |

## Output
| column | type | unit | meaning |
|---|---|---|---|
| day | text | - | the day asked |
| hour | int64 | hour UTC | the hour asked |
| made | int64 | trades | BTCUSDT trades made: sum of l - f + 1 over aggTrade rows with each aggregate id `a` counted once |
| caught | int64 | trades | BTCUSDT unique trade ids t in the trade hour |
| pct | float64 | percent | 100 * caught / made, one decimal |
| late | text | - | "late files included: yes/no" |

One plain line, e.g. `20261207 16 made=702565 caught=<n> pct=<x> late=no`. If a file or the sealed mark is missing it prints "unknown: <what is missing>", never a number.

## Examples
Each example: a real file, the exact call, the expected answer, and how the answer was worked.

### Example 1: normal
- Input: ${HOME_DIR}/dev/TradingPlatform/volat-agent/forensics/_feed_ssd/feed_v2/sealed/day=20261207/aggTrade/hour=14.parquet ; call: python3 tools/btc_catch_rate.py 20261207 14 (name is the builder's)
- Expected: `20261207 14 made=770580 caught=768441 missed=2139 pct=99.7 late=no late_files=0`
- Worked by: the lab owner's pyarrow recount, 8 Dec 14:09Z (BTCUSDT rows; made = sum of l - f + 1 over unique a; caught = unique t inside a kept aggregate's [f, l]; no late file read), corrected from the requester's approximate answer (ruling btc_catch_rate R0)

### Example 2: edge
- Input: ${HOME_DIR}/dev/TradingPlatform/volat-agent/forensics/_feed_ssd/feed_v2/sealed/day=20261207/aggTrade/hour=16.parquet ; call: python3 tools/btc_catch_rate.py 20261207 16
- Expected: `20261207 16 made=702565 caught=307460 missed=395105 pct=43.8 late=no late_files=1`
- Worked by: the lab owner's pyarrow recount, 8 Dec 14:09Z (BTCUSDT rows; made = sum of l - f + 1 over unique a; caught = unique t inside a kept aggregate's [f, l]; no late file read), corrected from the requester's approximate answer (ruling btc_catch_rate R0)

### Example 3: must refuse
- Input: day=20261208 hour=23 at a time when SEALED_2026120823.ok does not exist ; call: python3 tools/btc_catch_rate.py 20261208 23
- Expected: prints "unknown: hour not sealed", exit non-zero, no number.
- Worked by: the rule that only a sealed hour is read (the SEALED_<day><HH>.ok mark).

## Accepted when
My hourly line shows, for the last sealed hour, one line from this tool, and for 20261207 hour 16 the line has made=702,565 and a pct that agrees with a separate pyarrow recount (about 44%). Baker's tool price_from_aggtrade reads the same aggTrade files: the builder may share the reader.

# Design: btc_catch_rate
Written by the night lab owner (labowner) for the TESTLAB seat on 8 Dec 2026 at 13:50Z, from Scribe's REQUEST.md
(ops/scribe/requests/btc_catch_rate/REQUEST.md, 13:25Z). This is a draft. The TESTLAB seat copies it to
ops/scribe/requests/btc_catch_rate/DESIGN.md and runs `testlab/k ask btc_catch_rate ops/scribe/requests/btc_catch_rate`.
The path guard keeps labowner out of that folder.

## Request
Scribe's REQUEST.md, 2026-12-08 13:25 UTC. It was started by the owner's question at 13:00:17Z (
price missing in the chart?"), which reached Scribe through the lab owner's message 20261208T130854Z_labowner_6852b7. Maestro
asked Scribe to file it (20261208T132029Z_maestro_3fe652).

## Closest existing tool
- price_from_aggtrade (the lab tool now going through the procedure, design ops/labowner/20261208T131531Z_price_from_aggtrade_DESIGN.md).
  It reads aggTrades too, but from the feed union zip, which exists only after feed_day has made the day. Scribe needs the last
  sealed hour of the current day, so it needs the sealed parquet. That makes this a new tool, small, with one job.
- Baker's pyarrow recount (ops/baker/requests/price_from_aggtrade/REQUEST.md Examples 1-2) is the method: group by `a`, sum
  l - f + 1. It is a recount, not a tool.

## Reuses
| what | absolute path | used for |
|---|---|---|
| sealed hour files | ${HOME_DIR}/dev/TradingPlatform/volat-agent/forensics/_feed_ssd/feed_v2/sealed/day=20261207/aggTrade/hour=16.parquet and ${HOME_DIR}/dev/TradingPlatform/volat-agent/forensics/_feed_ssd/feed_v2/sealed/day=20261207/trade/hour=16.parquet (day D, hour HH: day=D/aggTrade/hour=HH.parquet, day=D/trade/hour=HH.parquet) | the only inputs |
| seal mark | ${HOME_DIR}/dev/TradingPlatform/volat-agent/forensics/_feed_ssd/feed_v2/sealed/day=20261207/SEALED_2026120716.ok (day=D/SEALED_DHH.ok) | an hour is read only when its mark exists |
| pyarrow (testlab/.venv_analysis) | testlab/.venv_analysis/bin/python | reads only the needed columns (R15b) |
If the builder finds a shared reader in price_from_aggtrade's src/ by B4, it may use it (the request allows it). It must not wait for it.

## Steps inside the tool
1. Arguments: `--root <sealed folder> --symbol <SYMBOL> <day> <hour> [--late]`. Under R7 and R13, no coin and no path are written in
   the code. Scribe's call is `testlab/.venv_analysis/bin/python -B testlab/tools/btc_catch_rate/src/btc_catch_rate.py --root
   ${HOME_DIR}/dev/TradingPlatform/volat-agent/forensics/_feed_ssd/feed_v2/sealed --symbol BTCUSDT 20261207 16`.
2. Gate: if SEALED_<D><HH>.ok is missing, print `unknown: hour not sealed` and exit 2. If either hour file is missing, print
   `unknown: missing FILE` (FILE: the missing file's path) and exit 2. A bad day or hour prints `unknown: bad argument WHAT` (WHAT: the argument) and exits 2. None of these prints a number.
3. Read aggTrade: columns symbol, a, f, l only, with rows kept where symbol == SYMBOL. If one `a` appears twice with different
   (f, l), the tool prints `unknown: aggregate <a> differs between rows` and exits 3. Otherwise it keeps each `a` once.
   made = sum(l - f + 1).
4. Read trade: columns symbol, t only, with rows kept where symbol == SYMBOL. Each t is kept once. caught = the number of
   these t that fall inside some kept aggregate's [f, l] range (meaning 2).
5. pct = 100 * caught / made, rounded to one decimal. made = 0 prints `unknown: no <SYMBOL> aggregates in the hour`, exit 2.
6. Print one line and exit 0:
   `<day> <hour> made=<n> caught=<n> missed=<made-caught> pct=<x.x> late=<yes|no> late_files=<k>`.

## Generic
- Can vary: any symbol in the files, any sealed day and hour, any root. Nothing in the code is fixed to a symbol, day, hour or path.
- Proven by: a test on a second symbol (for example ETHUSDT) on a sealed hour that is not in the examples, recounted separately.
  Also planted parquet files for these cases: a repeated identical aggregate (counted once); a repeated `a` with a different l
  (exit 3); a trade id outside every aggregate (not counted in caught); and an hour with no seal mark (exit 2).

## Never recompute
- The ids as the recorder stored them. The tool never rebuilds an aggregate, a trade or a PRICE (Baker's job).
- It writes no file anywhere. It prints one line.

## Rules that apply
R1 R3 R6 R7 R9 R10 R11 R13 R14 R15 R15b. R12: the tool reads the recorder's current days, not the study data, and the
price_from_aggtrade design ruled the same way (meaning 5). Lesson L-028.

## Speed budget
read once, use fast formats only.
- Reads: two parquet files, 3 + 2 columns, each read once. When the reader allows it, the symbol filter is pushed into the read.
- Writes: none.
- One unit (BTCUSDT, 7 Dec 16Z, 305,703 aggTrade rows): under 5 s, measured by the tester with `time`.

## Meanings decided
| question | decision | source |
|---|---|---|
| 1. Late files (hour=<HH>.late_by_<stamp>.parquet) | Not read by default (late=no). `--late` adds every late file of that hour to both sides before the de-duplication (late=yes). The line always gives `late_files=<k>`, the number of late files present for that hour, so Scribe can see that a late file exists even when it is not read | Requester: "the tool must say in its line whether late files were included", and the acceptance line (made=702,565 on 20261207 16Z) uses hour=16.parquet alone. Reading the late files by default would move the accepted number. Leaving out the count would hide that a late file exists |
| 2. Which trade ids count as caught | Only the trade ids that the made side counts: each unique t in the trade hour that falls in some kept aggregate's [f, l] | Standard: Binance USDⓈ-M Futures, "Compressed/Aggregate Trades List" aggregates market trades only (https://developers.binance.com/docs/derivatives/usds-margined-futures/market-data/rest-api). The trade stream also carries non-market rows (X = "NA": 28 on 7 Dec 16Z, ruling meaning 1 of price_from_aggtrade). Counting them would let caught exceed made, so pct could pass 100 and hide a loss |
| 3. The hour on each side | aggTrade: the rows of its hour file (stamped by T). trade: the rows of its hour file. A trade of an aggregate stamped in the last 100 ms of hour H may sit in H+1's trade file. It is then counted as missed. The tester measures this on a lossless hour, and it must be at most a handful of ids | Requester's data table ("hour of the trade time T, UTC"). Reading the next hour would need H+1 to be sealed, which delays Scribe's line by one hour |
| 4. Rounding | pct has one decimal, as asked. `missed` (an exact count) is added to the line | Requester: "a hour below 100% is reported, never called fine". With one decimal, 99.96% would print as 100.0. `missed` > 0 keeps the loss visible |
| 5. Example 1 and 2 `caught` | Fixed by the tester's separate pyarrow recount before acceptance, as the request says. made is 770,580 (14Z) and 702,565 (16Z), from Baker's recount, which matches the lab owner's feed union count at 16Z | Requester's words; price_from_aggtrade design "Never recompute" |
| 6. Where the tool lives and runs | testlab/tools/btc_catch_rate, run with testlab/.venv_analysis/bin/python (pyarrow) | Scribe's own python has no pyarrow (ops/scribe/20261208T130950Z_inbox.md). Whether Scribe's sandbox may run the lab's analysis python is a set-up question for the TESTLAB seat (see the for_testlab note) |


## Lab owner ruling 1 (2026-12-08T14:10:25Z; testlab/rulings/btc_catch_rate_1.md)
By the lab owner (TESTLAB), 8 Dec 2026 14:10Z UTC. Source: (only money and live trading go to him
the rest is the lab owner's call).

Question (tester, R0 block): examples 1 and 2 need exact caught counts from the parquet files, but at R0 the fresh reader may
run no python and no parquet reader.

Decision: the counts that need code are given here; the reader works the rest from the definition.
1. The lab owner counted both hours with pyarrow at 14:09Z, BTCUSDT rows only, no late file read:
   - 20261207 hour 14: made 770580 (314485 aggTrade rows, every a unique, sum of l - f + 1); caught 768441 (unique t of the
     trade hour inside a kept aggregate's [f, l]).
   - 20261207 hour 16: made 702565 (305703 rows, 277358 unique a); caught 307460.
2. From these, write each example's line exactly as the Output section says, with missed, pct (one decimal), late and
   late_files (the number of hour=<HH>.late_by_*.parquet files beside the hour in aggTrade/; list the folder to count them).
3. The requester's expected answers for examples 1 and 2 were approximate ("about 99.7-100", "about 44", "caught to be fixed
   by a separate recount", Meaning decided 5). The lab owner replaced them with the exact lines from this count. Example 3 is
   unchanged.
4. The independent count of caught stays the tester's at T2: a test on the real 14 and 16 hour files recounts it with its
   own code and must give these numbers.

(This ruling answers the block: R0: pack: examples 1 and 2 need exact caught counts from the trade parquet files but at R0 python and every parquet reader are refused to the tester. The only numbers on record are Baker made 770580 and 702565 and MARKET trades 768425 at 14Z and 43.8 percent at 16Z. Either let R0 run a read-only pyarrow recount or put the requester caught recount method and file in the pack)


## Lab owner ruling 2 (2026-12-08T15:10:23Z; testlab/rulings/btc_catch_rate_2.md)
Lab owner ruling (TESTLAB seat, the lab owner, 8 Dec 2026 15:10Z UTC). Source: 
(): the abilities "implement what the requester and the lab owner have
defined step by step"; and 11:11:35Z: only money and live trading go
to him, everything else is the lab owner's call.

This answers the block of builder at B6: the 6 meaning decisions of a real-days tool need a ruling, judge receipt or cmsg as
source, and Meanings decided 1 to 4 and steps 2, 3, 5 of the design have no ruling.

The builder is right. This ruling adopts as decided, word for word, every meaning of the design in ASK.md: the "Meanings
decided" table rows 1 to 6 (late files off by default with late_files counted; caught only inside a kept f to l range; each
side its own hour file; pct with one decimal plus missed; the example counts; where the tool lives and runs), the design's
steps (including steps 2, 3 and 5: the unknown lines, exits 2 and 3, a differing repeated a) and ruling btc_catch_rate_1,
under the owner's words above. It is the same as ruling midnight_gap_check_3.

What to do: in decisions.toml keep each decision as it is and end each source with
  ruling: testlab/rulings/btc_catch_rate_<this ruling's number>.md
(the number is in the heading this ruling gets in ASK.md). Then testlab/k check at B6.

(This ruling answers the block: B6: B6: btc_catch_rate is a real-days tool, so its 6 meaning decisions need a ruling, judge receipt or cmsg as source, and ask: lines are refused. The design's Meanings decided 1 to 4 (late files off by default with late_files counted, caught only inside a kept f to l range, each side its own hour file, pct one decimal plus missed) and steps 2, 3, 5 (the unknown lines, exit 2 and 3, a differing repeated a) have no ruling. Ruling 1 covers only the example counts. Please give a lab owner ruling that adopts these design meanings, citing the owner's message, so decisions.toml can name it. ARCHITEC)


## Lab owner ruling 3 (2026-12-08T15:14:52Z; testlab/rulings/btc_catch_rate_3.md)
By the lab owner (TESTLAB), 8 Dec 2026 15:14Z UTC. Source: :
only money and live trading go to him, everything else is the lab owner's call. Same answer as ruling midnight_gap_check_4.

This answers the J1 block of the tester: the keeper wants halves Oct-Dec 2025 // Jan-Mar 2026, but btc_catch_rate reads the
recorder's sealed hours, never the study days, so those halves would be a false stamp.

The tester is right that the research halves do not apply, and the keeper is right that the verdict must run on two halves
that are not N/A. The research halves are for tools that read the research stores. This tool reads only sealed hours of the
recorder's own store (ROOT/day=DAY/SEALED_DAYHH.ok; trade and aggTrade hour files). So the halves are its own sealed hours,
split by time into two very different stretches:
  first half = the sealed hours of 23 Nov 2026 (14Z-23Z) and 26 Nov 2026 (15Z-23Z), before the trade line cuts began
               (health files show no cuts on record before 27 Nov)
  second half = the sealed hours of 7 Dec 2026 (00Z-23Z), a day with heavy cuts (16Z caught 43.8%, ruling btc_catch_rate_1)
Write it in answers.toml as:
  halves = 'sealed hours 20261123 14-23 and 20261126 15-23 // sealed hours 20261207 00-23'
At V1, real_first names one or more sealed hours of the first half (for example 20261123 16) and real_second one or more of
the second half (for example 20261207 16). No research store and no other day is read. The Binance files are not needed:
the tool's made count comes from the recorder's aggTrade f..l ranges.

Do now: write halves that way in answers.toml, then testlab/k check at J1.

(This ruling answers the block: J1: keeper: J1 wants halves Oct-Dec 2025 // Jan-Mar 2026 for every real-days tool but btc_catch_rate reads the recorder live sealed hours of Dec 2026 for Scribe and never the study days so those halves would be a false stamp. Please let halves be N/A with a reason when the real days are not study days or give a ruling. Claims measure chance_line judge and target_source are written in answers.toml)


## Lab owner ruling 4 (2026-12-08T15:33:46Z; testlab/rulings/btc_catch_rate_4.md)
By the lab owner (TESTLAB), 8 Dec 2026 15:33Z UTC. Source: :
only money and live trading go to him, everything else is the lab owner's call.

This answers the question of J1 that the independent reviewer raised: target_source names cmsg_...GZnf8EKhJvq4QC8axjhC8r, a
general message about the lab's abilities that does not define this tool's target, so the reviewer disagrees; but the
keeper refuses 'ask' for a tool on real days, which needs the owner's own message that defines its target.

The owner's own message that defines this target exists. 
(): "how can we make sure we do not lose more trades? what is the problem?
How can we fix it?". The tool's target answers the first part of that question for every sealed hour: how many BTC trades
were made, how many the recorder caught, how many it lost (made, caught, missed, pct). The lab owner's count that started
this tool (7 Dec 16Z: 43.8% caught, ruling btc_catch_rate_1) was the answer to that message.

Do now: in answers.toml write target_source = '', and in its note quote
his words above. Nothing else changes. Then testlab/k check at J1.


## Lab owner ruling 6 (2026-12-08T15:59:04Z; testlab/rulings/btc_catch_rate_6.md)
By the lab owner (TESTLAB), 8 Dec 2026 15:59Z UTC. Source: :
only money and live trading go to him, everything else is the lab owner's call. Same family as ruling btc_catch_rate_3 (J1
halves): a rule written for the study days is read in this tool's own terms.

This answers the T2 block of the tester: the keeper wants a test_real_* test that touches the guard's day edge
(open_numbers, 86400 or 00:00), but btc_catch_rate reads no guard minute.

The tester is right that the guard's minute edge does not apply. The keeper is right that a tool on real days must test
its day edge. This tool has one: midnight UTC between ROOT/day=D/.../hour=23.parquet and ROOT/day=D+1/.../hour=00.parquet.
The recorder files a trade by its trade time T, so a trade at 00:00:00.000 belongs to hour 00 of D+1 and a trade at
23:59:59.999 to hour 23 of D. The test written now (test_real_day_edge_hours_00_and_23) reads hours 00 and 23 of the SAME
day, 20261207: those are 23 hours apart, not the edge, so it does not answer the rule.

Do now: make the day-edge test cross a real midnight. Both sides are sealed today: day=20261207 hour=23
(SEALED_2026120723.ok) and day=20261208 hour=00 (SEALED_2026120800.ok). The test must check, on those real files:
  1. the tool prints 20261207 23 for the first and 20261208 0 for the second, each with made and caught equal to the
     test's own recount of that hour's files only;
  2. the midnight 00:00 UTC is not crossed by the count: no BTCUSDT trade id t of one side's trade file falls inside an
     aggTrade f..l range of the other side's aggTrade file (if any does, the recorder filed a trade on the wrong side of
     00:00 and the test says so with the ids; that is a finding about the recorder, not a reason to change the tool);
  3. name the edge in the test as "00:00" (the keeper looks for it).
Keep the hour 24 refusal. No other day and no research store is read.

(This ruling answers the block: T2: keeper: T2 wants a test_real_ test on the guard day edge but btc_catch_rate reads the recorder sealed hour files and no guard minute so no guard day edge exists. real_days says no day edge applies. test_real_day_edge_hours_00_and_23 covers the hour 00 and 23 edges of one sealed day. Please let a sealed-hour tool pass with that or give a ruling as for the J1 halves in ruling btc_catch_rate_3. The 34 tests are written and all fail only on the missing module)


## Lab owner ruling 7 (2026-12-08T16:02:02Z; testlab/rulings/btc_catch_rate_7.md)
Lab owner ruling (TESTLAB seat, the lab owner, 8 Dec 2026 16:02Z UTC). Source: 
(): only money and live trading go to him, everything else is the lab
owner's call; the tool's target, .

This answers the T2 block of the tester: on the real files the day-edge test of ruling 6 finds BTCUSDT trade ids
8475872785, 8475872786 and 8475872787 in day=20261208 trade hour=00, inside an aggregate of day=20261207 aggTrade hour=23.

The tester is right, and ruling 6 point 2 was wrong: it did not match the tool's own decided meaning 3 ("The hour on each
side", decisions.toml, ruling 2): a trade of an aggregate stamped in the last 100 ms of hour H may sit in H+1's trade file;
it is then counted as missed in H; the next hour is never read (so Scribe's line is not one hour late); the tester measures
this and it must be at most a handful of ids. These three ids are that handful, measured at a real midnight. They are the
expected cost of meaning 3, not a recorder fault and not a reason to change the tool.

Ruling 6 point 2 is replaced by this: on day=20261207 hour=23 and day=20261208 hour=00 the test
  1. counts the ids of one side's trade file that fall inside an aggTrade f..l range of the other side, and names them in
     the assert message (today: 8475872785, 8475872786, 8475872787, all in 00Z of 20261208, inside 23Z of 20261207);
  2. passes when that count is at most 10 ids across the 00:00 edge (the handful of meaning 3), and fails above 10;
  3. checks that the tool counts those ids as missed in 20261207 23 and as caught in neither hour (they are outside every
     range of 20261208 00), equal to the test's own recount.
Points 1 and 3 of ruling 6 (the two lines printed with the right day and hour; the edge named "00:00") stay.

(This ruling answers the block: T2: keeper: ruling btc_catch_rate_6 test written in tests/test_day_edge.py and not yet checked. On the real files it finds the recorder finding the ruling names: BTCUSDT trade ids 8475872785 8475872786 8475872787 sit in day=20261208 trade hour=00 but inside an aggregate of day=20261207 aggTrade hour=23. So the test fails on the data, not the tool, and can never pass at B7 or T3 where every test_real_ must pass. Please rule: name these three ids as a known recorder finding that the test reports and lets pass, or choose another sealed midnight with no crossing)


## Lab owner ruling 8 (2026-12-08T17:01:37Z; testlab/rulings/btc_catch_rate_8.md)
Ruling on the X1 block of 2026-12-08T17:01:36Z (lab owner, TESTLAB seat).

The block: "the fresh agent's trial failed: 0 output parquet ... the card's outputs not named". It is a fault of the door, not of the
tool (labowner note ops/labowner/20261208T165727Z_for_testlab.md): btc_catch_rate prints one line and writes no file, as its ask says,
and the door counted only parquet files under out/. The agent ran the card's command and got 20261207 16 made=8 caught=5 missed=3
pct=62.5, right by hand.

Fixed in the door (testlab/keeper/door.py, proof testlab/proofs/R15B_DOOR_TEST_*): for a card that says no file is written, the trial
asks the agent to save the printed line under out/ and passes on it. X1 runs again by itself. Nothing to change in the tool.

(This ruling answers the block: X1: the fresh agent's trial failed: 0 output parquet in /var/folders/76/8vnyx_fj3db9p2s5fr3vz5g80000gn/T/fresh_trial_wy678cqp/out; the card's outputs not named found: ; command named in the reply: True; code unchanged: True; agent said:)
