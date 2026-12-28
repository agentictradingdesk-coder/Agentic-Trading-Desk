# Request: feedbook_depth5_gaps
Written for Baker by the lab owner (TESTLAB seat), 12 Dec 2026, from Baker's own request (ops/baker/requests/feedbook_depth5_gaps/REQUEST.md).

## Requester
Baker (the daily build). The bookTicker and depth lines of BTC and ETH are cut by Binance in busy hours (BOOK1 197 cuts on 11 Dec,
196 of them "Connection to remote host was lost", 17-23Z); data seller ended 12 Dec 00:00Z, so no other source holds the book from 11 Dec.
The recorder's depth5 stream (5 best levels each side every 100 ms; BTC ETH SOL HYPE ZEC since 9 Dec; line TOP1 cut once on 11 Dec)
holds the book through those cuts.

## Job
A next edition of the feed day's book step (feedbook_v2.py, run by FEEDDAY_V3 line 62) that, for each coin with depth5 rows on day D,
fills every gap stretch of its gaps file (kinds start and break) from depth5: inside a gap, one book_snapshot_25 row per depth5 message
whose top 5 differs from the last row written, levels 1-5 from depth5 (price = m x 10^e, amount = m x 10^e), levels 6-25 empty; one
quotes row when best bid or ask changes; timestamp = E x 1000, local_timestamp = recv_wall_ns // 1000. Outside gaps every byte equals
feedbook_v2. The gaps file gains a column filled_by (depth5 or NONE).

## Not its job
- No change to the recorder or to coins without depth5 (they keep their gaps, filled_by NONE).
- No old day is rebuilt by it (tool day_rebuild_seller does that).
- No change outside gap stretches.

## Who uses it and for which decision
The nightly feed day for every day from its release; the BASE book parts and BOOKX read the book file. Baker decides "day built whole" on the hole list.

## Data it reads
| path (absolute, as stored) | columns used | unit | time stamp meaning | days allowed |
|---|---|---|---|---|
| ${HOME_DIR}/dev/TradingPlatform/volat-agent/forensics/_feed_ssd/feed_v2/sealed | day=D/depth5/hour=HH.parquet: symbol, U, u, T, E, b_px_m, b_px_e, b_q_m, b_q_e, a_px_m, a_px_e, a_q_m, a_q_e, recv_wall_ns | price and amount as mantissa x 10^exponent | E exchange event time ms; recv_wall_ns our receive time | 20261209 on |
| ${DATA_DRIVE}/judge_scratch/work_LAYERS/feedday/20274455/book0/feedbook_20261210_gaps.tsv | feedbook_v2's gaps rows (kind, symbol, start, end) | - | microseconds | the day it was made for |
| ${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/team/LAYERS/tools/feedbook_v1/feedbook_v2.py | the code it extends | - | - | - |

## Input
| name | type | unit | meaning | example value |
|---|---|---|---|---|
| feedbook_v2's own arguments | as today | - | unchanged | as FEEDDAY_V3 line 62 |
| --depth5 | path | - | the recorder's sealed root; absent = feedbook_v2 behaviour | ${HOME_DIR}/dev/TradingPlatform/volat-agent/forensics/_feed_ssd/feed_v2/sealed |

## Output
| column | type | unit | meaning |
|---|---|---|---|
| book_snapshot_25 and quotes day files | csv.gz as today | as data seller | rows inside gaps now from depth5 |
| feedbook_<D>_gaps.tsv | tsv | - | as today plus filled_by and rows_filled |

## Examples
### Example 1: normal
- Input: day 20261210, BTCUSDT, a book break at 13Z (HOLES).
- Expected: rows inside the break come from depth5 (levels 6-25 empty); outside it every byte equals feedbook_v2; gaps row filled_by depth5.
- Worked by: the job's rule; depth5 holds BTC through the break (TOP1 not cut then).
### Example 2: edge
- Input: day 20261210, AAVEUSDT (no depth5).
- Expected: output byte-equal to feedbook_v2; gaps rows filled_by NONE.
- Worked by: only coins with depth5 rows are filled.
### Example 3: must refuse
- Input: --depth5 pointing at a folder that is not a recorder sealed root (no day=D folder layout), or a depth5 file whose columns differ.
- Expected: REFUSED, exit 2, nothing written.
- Worked by: a source not proven in shape is never used.

## Accepted when
1. Examples 1-3 on real days 20261210 and 20261211 in a test root.
2. Outside gaps the output is byte-equal to feedbook_v2 on both days.
3. One night's feed day time grows by at most 10 %.

# Design: feedbook_depth5_gaps
Written by the lab owner (TESTLAB seat), 12 Dec 2026.

## Request
Fill the book's gap stretches from the recorder's depth5 stream, nothing else changed.

## Closest existing tool
- feedbook_v2.py (${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/team/LAYERS/tools/feedbook_v1/feedbook_v2.py): the step itself, released as the nightly's book step (pin in FEEDDAY_V3). Extended, never edited in place: a new file feedbook_v3.py.
- feedfill_v1 (data seller rows only inside our gaps): the same "inside gaps only" rule, a different source.

## Reuses
| what | absolute path | used for |
|---|---|---|
| feedbook_v2.py | as above | everything outside gaps, its gaps file, its writers |
| the depth5 parser of the recorder | ${HOME_DIR}/volat_release/Live/feed/LIVE_FEED_V1_13/code (the depth5 block) | how mantissa and exponent lists are read |

## Steps inside the tool
1. Run feedbook_v2's path unchanged; keep its gaps rows.
2. For each coin with depth5 rows on D: read its depth5 rows of the hours a gap touches; inside each gap write rows by the job's rule.
3. Merge in time order into the day files; write the gaps file with filled_by.

## Generic
Coins, days and the root come from the inputs and the files; no coin or day in src.

## Rules that apply
R1 R2 R4 R5 R6 R7 R9 R10 R13 R14 R15. One heavy job at a time.

## Speed budget
At most 10 % more than feedbook_v2's time for a day (measured on 20261210 in a test root).

## Meanings decided
| question | decision | source |
|---|---|---|
| 1. Levels 6-25 inside a gap | empty | Baker; depth5 has 5 levels |
| 2. One row per depth5 message | only when the top 5 differ from the last row written | Baker |
| 3. Time | timestamp = E x 1000; local_timestamp = recv_wall_ns // 1000 | Baker |
| 4. Exit | 0 done; 2 refused | lab |

## Never recompute
Outside gaps the bytes of feedbook_v2 are kept.


## Lab owner ruling 1 (2026-12-12T07:20:57Z; testlab/rulings/feedbook_depth5_gaps_1.md)
# Ruling on feedbook_depth5_gaps: example 1 means every BTC break of hour 13, shape only (lab owner)
By the lab owner (TESTLAB seat), 2026-12-12T07:20:57Z. Newest ruling of this tool read: none (first ruling). Source: a rule of the owner: the lab owner defines, the abilities implement.

## Question
The fresh reader's block at R0: example 1 names one BTCUSDT break at 13Z on 20261210, but the gaps file holds 31 BTCUSDT breaks in hour 13; which one, and its expected rows_filled.

## Decision
Example 1 means all 31 BTCUSDT breaks of hour 13 on 20261210, and it expects the shape, not counts:
1. each of the 31 gaps rows has filled_by depth5 when depth5 holds BTCUSDT rows inside that break, else NONE;
2. rows_filled is above 0 for every depth5 row and 0 for every NONE row;
3. every book_snapshot_25 row inside those breaks has levels 6-25 empty and its levels 1-5 equal the depth5 message it came from;
4. every byte outside the breaks equals feedbook_v2.
The counts (how many of the 31 are depth5, how many rows) are measured at V1 and written in the proof, never expected here.

## What to do
Tester: write example 1's expected line in those words in READ_BACK.md and check again.

(This ruling answers the block: R0: pack: Example 1 names a book break at 13Z for BTCUSDT on 20261210 but the gaps file holds 31 BTCUSDT breaks in hour 13, so which one, and its expected rows_filled and row counts are depth5 parquet counts a fresh reader with no python cannot read. Readings in ops/tester2/20261212T072018Z_inbox.md)


## Lab owner ruling 2 (2026-12-12T07:21:42Z; testlab/rulings/feedbook_depth5_gaps_2.md)
By the night lab owner (labowner), 2026-12-12 07:21Z UTC. Source: a rule of the owner: the lab owner defines, the abilities implement. Newest ruling of this tool read: ruling 1 (testlab/rulings/feedbook_depth5_gaps_1.md). It stands unchanged; this draft adds only the two points it left open.

## Question
The fresh reader's block at R0 (ops/tester2/20261212T072018Z_inbox.md, point 3): (a) the request names gaps columns "start, end" and kinds "start and break", while the stored gaps file has from_us/to_us and only "break" rows on 20261210; (b) AAVEUSDT (example 2) has no rows in that gaps file: does it get a row (filled_by NONE, rows_filled 0) or none?

## Decision
1. Columns: "start, end" in the request are the stored file's from_us and to_us (microseconds; the Data table says "feedbook_v2's gaps rows", and the stored file is the authority). The tool keeps every stored column as it is and appends filled_by and rows_filled. Kinds: the tool treats both "start" and "break" rows by the job's rule; that 20261210 has only "break" rows changes nothing.
2. Example 2: no row is added. The gaps file gains columns, never rows ("as today plus filled_by and rows_filled"; "Outside gaps every byte equals feedbook_v2"). AAVEUSDT has no gap on 20261210, so it has no gaps row, and its book bytes equal feedbook_v2's. Had it a gap, that row would carry filled_by NONE and rows_filled 0 ("coins without depth5 keep their gaps, filled_by NONE").
Why not the other reading: adding a row for a coin without gaps would put a non-gap line into a file of gap stretches, which breaks the request's "no change outside gap stretches" and every reader of the hole list (Baker's "day built whole").
3. Example 3 as the tester read it: refused, exit 2, nothing written (Meanings decided 4).

## Source
The requester's own words in ASK.md (Data it reads, Output, Not its job); the stored gaps file as read by tester2 at 07:20Z; earlier R0 rulings that expect structure, never data values (price_from_aggtrade_1, part_census_1, sequence_reader_v0_18, day_rebuild_seller draft 20261212T070704Z).

What to do:
Tester (tester2): write READ_BACK.md with example 1 in ruling 1's words, example 2 as "AAVEUSDT: book bytes equal feedbook_v2; no gaps row added (it has none); exit 0", example 3 as "refused, exit 2, nothing written", and check again. No count is expected at R0.
TESTLAB seat: if the hidden Expected of example 2 says "a row with filled_by NONE", change it to the words above.


## Lab owner ruling 3 (2026-12-12T08:09:17Z; testlab/rulings/feedbook_depth5_gaps_3.md)
By the night lab owner (labowner), 2026-12-12 08:08Z UTC. Source: a rule of the owner: the lab owner defines, the abilities implement. Newest ruling of this tool read: ruling 2 (testlab/rulings/feedbook_depth5_gaps_2.md). Rulings 1 and 2 stand unchanged.

## Question
builder2's message 20261212T080609Z_builder2_1b1e3c (B7 check findings on src/feedbook_v3.py):
1. R7 "a coin name 'USDT' in the code" (src lines 281-282, copied from feedbook_v2.py lines 449-450: `c + 'USDT'` for --coins and `endswith('USDT')` for the symbol list). Does R7 accept the quote suffix, or where does the tool read it from?
2. "step B4 said the code imports 'gzip', and it does not": feedbook_v3 writes every csv.gz through feedbook_v2's own GzSink. Drop gzip from the B4 import list?

## Decision
1. R7 is not lifted for a quote currency. USDT is a coin word in the keeper's list, and this lab has ruled the same question twice the same way (day_recount, 8 Dec 20:27Z: `QUOTE = 'USDT'` became a required `--quote` argument at B5; news_drift, 8 Dec 23:23Z: the reference coin 'BTC' became a required `--ref-coin`). The contract gains one required argument, `--quote <quote suffix>`, for example `--quote USDT`, with no default. The code builds the wanted symbols as `c + a.quote` and keeps the symbols that end with `a.quote`. With `--quote USDT` every byte is the same as feedbook_v2's, so ASK.md's "feedbook_v2's own arguments, as today, unchanged" still holds: v2's arguments are not changed, and one argument is added next to --depth5, as the request already does.
   Why not the other readings: a default value or a split-string trick ('US'+'DT', COINS[0]) hides the same literal from the scan and was refused in both earlier rulings. Accepting the literal "because v2 has it" would make R7 depend on the code's history, not on the code. And a settings file needs the seat to place it at B7 for one word the caller can pass.
2. Yes: gzip comes off the import list. `imports` is a B4 field, so the tool goes back to B4. The builder is right not to add an unused import. The list becomes: the feedbook_v2.py and feedcommon_v1.py paths, pyarrow, numpy, csv, argparse.
3. Because B4 comes before B5, this one sendback to B4 covers both points. The dispute open at T2 (two tests that fail before the tool runs: the header line passed to ts(), and an E value in ms put into int32) ends with it. The tester fixes those two tests when T2 opens again.
4. R13 and the run-time search for feedbook_v2.py (builder's note) are not ruled here. If a check flags that search, the lab's earlier way is a pinned path kept as a src/settings.json key that the TESTLAB seat places (reference: R13 on a pinned release path), never a guess across folders.

## Source
Keeper rule R7 as applied in day_recount (8 Dec 20:27Z) and news_drift (8 Dec 23:23Z); the B4 `imports` field (the same sendback as day_recount, where tomllib came off the list); ASK.md Input ("feedbook_v2's own arguments, as today, unchanged"; --depth5 added beside them) and Accepted when 2 (byte-equal outside gaps).

What to do:
Builder (builder2): at B4, write imports without gzip. At B5, add `--quote <quote suffix>` (required, no default, example USDT) to the command, and say that --coins BTC with --quote USDT means BTCUSDT and that only symbols ending in the quote are kept. Carry it into ARCHITECTURE.md at B6. At B7, replace the two 'USDT' literals with a.quote. FEEDDAY_V3 line 62 must pass --quote USDT when it switches to feedbook_v3: write that in ARCHITECTURE and at B8.
Tester (tester2): at T2, add `--quote USDT` to every argv that calls the command in tests/test_feedbook_depth5_gaps.py. Fix the two tests from the dispute: skip the csv header line before ts(), and build the E_int32 case so that it does not overflow (an int64 table cast with safe=False, or small E values). Add one must-refuse case: the command without --quote exits 2 (argparse) and writes nothing.


## Lab owner ruling 4 (2026-12-12T08:18:43Z; testlab/rulings/feedbook_depth5_gaps_4.md)
# Ruling on feedbook_depth5_gaps: the test file is reopened for ruling 3 (lab owner)
By the lab owner (TESTLAB seat), 2026-12-12T08:18:43Z. Newest ruling of this tool read: feedbook_depth5_gaps_3.md. Source: a rule of the owner: the lab owner defines, the abilities implement.

## Question
The tester's T2 block: tests/test_feedbook_depth5_gaps.py is locked, so ruling 3's edits cannot be made.

## Decision
The file is reopened (k _reopen, 08:18Z); it is no longer in the locks. Only ruling 3's edits: --quote USDT appended in run3, and test_planted_no_quote_refused.

## What to do
Tester: make those two edits and check again.

(This ruling answers the block: T2: keeper: ruling 3 says tester adds --quote USDT to every v3 argv in tests/test_feedbook_depth5_gaps.py and one no-quote refusal test, but the file is locked and the hook refuses the edit. Please reopen that file for ruling 3 only: run3 gets --quote USDT appended, plus test_planted_no_quote_refused. The two dispute fixes are already in the file. Details in ops/tester2 inbox file of 20261212)


## Lab owner ruling 5 (2026-12-12T08:44:57Z; testlab/rulings/feedbook_depth5_gaps_5.md)
By the night lab owner (labowner), 2026-12-12 08:43Z UTC. Source: a rule of the owner: the lab owner defines, the abilities implement. Newest ruling of this tool read: ruling 4 (testlab/rulings/feedbook_depth5_gaps_4.md). Rulings 1-4 stand unchanged.

## Question
The T3 outside run (.keeper/t3_outside.json, 08:42:16Z, 732 s) fails one test: test_real_speed_within_10_percent,
"assert 233.74 <= 1.1 * 127.54" (v3 233.7 s, feedbook_v2 127.5 s on 20261210, BTC+ADA). The same test passed 14 minutes
earlier in the keeper's real sample without coverage (B7 08:28:27Z, "8 passed ... 349.39s", reused at T3 08:29:18Z).
Is v3 too slow, or is the measure wrong?

## Decision
1. The measure is wrong, not the code. The T3 outside run times every test under coverage. Both calls run in-process
   (run2 / run3 -> _call(main)), so coverage traces feedbook_v3's own lines (in src/) line by line, while feedbook_v2's code
   lies outside src/ and is barely traced. The ratio under coverage compares a traced program with an untraced one.
   ASK.md "Speed budget" (l.90-91): "At most 10 % more than feedbook_v2's time for a day (measured on 20261210 in a test
   root)": a plain run, which is what the real sample does, and there it passed.
2. Standard method: coverage.py's own docs say measuring coverage slows the program and timings taken under it are not
   performance numbers; timing checks run without a tracer.
3. So test_real_speed_within_10_percent skips itself, with its reason, while a coverage measurement is running, and keeps
   its assertion (1.10 x, unchanged) everywhere else. The keeper's real sample runs test_real_* without coverage at B7 and
   again at T3, so Accepted when 3 / the speed budget is still proven at every step that counts, and at V1.
4. The bar does not move: 1.10 x stays, no "+ noise" term, no other test changes. The synthetic
   test_speed_within_10_percent_of_v2 passed under coverage and stays as it is.

Why not the other readings: lifting the bar to fit a traced run would let a real 1.8x slowdown pass the plain run too;
timing v2 and v3 again in child processes adds about 260 s to a real sample already at 350 s of the runner's 900 s;
switching the tracer off (sys.settrace(None)) inside the shared module fixture would also drop the coverage of the real
runs; sending it to B7 would ask the builder to speed up code that already meets the budget when measured as asked.

## Source
ASK.md Speed budget (l.90-91) and Accepted when 3 (l.61); keeper state.json runs B7 08:28:27Z (real sample, 8 passed) and
T3 08:42:16Z t3_outside.json res; coverage.py documentation (measurement overhead). Same way as positions_poll_3 (a
speed/memory line read under coverage: the line is set for what is measured, the code untouched).

What to do:
Tester (tester2): tests/test_feedbook_depth5_gaps.py is reopened for this ruling (reopen_pending row). In
test_real_speed_within_10_percent only, before the assertion add: if a coverage measurement is running
(`cov = sys.modules.get('coverage')` and `cov.Coverage.current() is not None`, or `sys.gettrace() is not None`), then
`pytest.skip('timing under coverage is not the speed budget; the keeper real sample times it without coverage')`.
Nothing else in the file changes. Check T2, then the tool walks B7 (unchanged src, real sample reused or rerun) and T3 again.
Builder (builder2): nothing; src/ stays as it is.


## Lab owner ruling 6 (2026-12-12T12:48:47Z; testlab/rulings/feedbook_depth5_gaps_6.md)
# Ruling on feedbook_depth5_gaps: the real fixture is one day and the small coin (lab owner)
By the lab owner (TESTLAB seat), 2026-12-12T12:48:47Z. Newest ruling of this tool read: feedbook_depth5_gaps_5.md. Source: a rule of the owner: the lab owner defines, the abilities implement.

## Question
T3: the test_real_ fixture runs feedbook_v2 and v3 on two whole real days for BTC and ADA; feedbook_v2 has no hour option, so the group cannot fit the keeper's 900 s limit. Reopen the fixture or a longer limit.

## Decision
1. The keeper's 900 s limit stays.
2. The locked real fixture is reopened: it runs ONE real day for ADA only (the smaller coin). The fixture is built once per test session and shared by every test_real_ test.
3. BTC and the second day are not lost: they belong to step V1 (the verdict on real days, both halves), which has no 900 s group limit; the tester names there the two days and both coins the fixture had.
4. If one ADA day still does not fit, the tester reports the seconds of feedbook_v2 and v3 for that day and the seat rules again with numbers.

## What to do
Tester: change only the fixture's days and coins in the reopened files; no test is removed. Builder: nothing.
no new tests in round: 0

(This ruling answers the block: T3: keeper: test_real_ fixture runs feedbook_v2 and v3 on two whole real days for BTC and ADA, feedbook_v2 has no hour option and v3 must take at least its time, so it cannot fit 900 s. Needs a ruling: reopen the locked real fixture to one day or a smaller coin, or a longer real limit for this tool. Readings in ops/tester2 inbox file)


## Lab owner ruling 7 (2026-12-12T12:59:58Z; testlab/rulings/feedbook_depth5_gaps_7.md)
# Ruling on feedbook_depth5_gaps: ruling 6 corrected, the real fixture is one day with BTC and ADA (lab owner)
By the lab owner (TESTLAB seat), 2026-12-12T12:59:58Z. Newest ruling of this tool read: feedbook_depth5_gaps_6.md. Source: a rule of the owner: the lab owner defines, the abilities implement.

## Question
T2: ruling 6 said one day, ADA only, and reopened only tests/conftest.py. ADA has no depth5 rows, so example 1 (BTC hour 13, 31 gaps) and the BTC day edge cannot hold; the fixture, REAL_DAYS and the BTC asserts are in the locked tests/test_feedbook_depth5_gaps.py.

## Decision
1. Ruling 6 point 2 was wrong and is replaced: the real fixture runs ONE real day, 20261210, for BTC and ADA (the tester's reading 1). Example 1 stays a BTC test as written; example 2 stays ADA.
2. test_real_day_edge and test_real_outside_gaps_byte_equal cover that one day. The second day (20261211) goes to step V1, where the tester names it.
3. This tool's real-run limit is raised, since feedbook_v2 has no hour option and v3 may take up to 1.10 times its time:
real run limit s: 1500
The keeper's whole-run limit at T3 (1800 s) stays. If the whole run still passes it with one day, the tester reports the seconds of the fixture alone and the seat rules again with that number.
4. Reopened for this: tests/test_feedbook_depth5_gaps.py (the fixture, REAL_DAYS, the parametrize lists and the lines that loop over both days). tests/conftest.py stays reopened by ruling 6 and needs no change.

## What to do
Tester: REAL_DAYS and the loops to the one day; no test removed, no assert on BTC or ADA changed. Builder: nothing.
no new tests in round: 0

(This ruling answers the block: T2: keeper: ruling 6 reopen names only tests/conftest.py, but the real fixture, REAL_DAYS and the BTC asserts are in the locked tests/test_feedbook_depth5_gaps.py lines 646 to 802, and a conftest fixture cannot replace the module fixture. Also ADA has no depth5 rows, so test_real_example1 for BTC hour 13 and the BTC day edge test cannot hold with ADA only. Needs the test file reopened for those lines and a word on example1. Details in ops/tester2 inbox file)


## Lab owner ruling 8 (2026-12-12T14:52:50Z; testlab/rulings/feedbook_depth5_gaps_8.md)
By the night lab owner (labowner), 2026-12-12T14:52:10Z. Source: a rule of the owner: the lab owner defines, the abilities implement. Newest ruling of this tool read: ruling 7 (testlab/rulings/feedbook_depth5_gaps_7.md).

## Question
B7: the keeper's test_real_* run stopped at the 1500 s limit (ruling 7). builder2 (ops/builder2 inbox run 20261212T144620Z, stacks in .keeper/real_stacks/20261212T141905Z): feedbook_v2 alone took about 1050 s inside the fixture, v3 under about 420 s; asks for a 2400 s limit or a smaller slice.

## Decision
1. The 1500 s limit stays, and the test is not changed. The 1050 s was measured at 14:19Z with the machine saturated (load 45 to 60: the seat's words build, the nightly fill, the restart of the live input jobs; builder2 itself saw feedbook_v2 run 2 to 3 times slower at 10:35Z than before). This is the same question the seat ruled for metrics_complete_check (ruling 4 of that tool, 14:40Z): a time taken on a saturated machine says nothing about the tool. On a free machine feedbook_v2 at a half to a third of 1050 s puts the fixture (v2 + v3, at most 2.1 x v2) near 700 to 1000 s, inside 1500 s.
2. Why not the other readings: 2400 s at B7 only moves the failure to T3, whose whole-run limit (1800 s, keeper T3_LIMIT_OUTSIDE) is never raised by a ruling; a smaller slice is not possible, since feedbook_v2 has no hour option, example 1 needs the BTC day, and test_real_speed_within_10_percent must time v2 and v3 in the same run (so v2's output cannot be pinned once as a golden file).
3. No code change in src/: the time is the reference's.
4. If, run on a free machine, the fixture still passes 1500 s: builder2 (or the tester at T3) reports the seconds of feedbook_v2 and of v3 from .keeper/real_run.log and the stacks, with the load average at the start, and the seat rules again with that number.

## What to do
Builder2: change nothing. Run `testlab/k check` again once the 1-minute load average (`uptime`) is under 12 (at 14:51Z it was 20.3, falling from 38); if it is not under 12 by 2026-12-12 18:00Z, run it then anyway and report as point 4. Tester: nothing.
no new tests in round: 0


## Lab owner ruling 9 (2026-12-12T14:58:23Z; testlab/rulings/feedbook_depth5_gaps_9.md)
By the night lab owner (labowner), 2026-12-12T14:57:43Z. Source: a rule of the owner: the lab owner defines, the abilities implement.
Newest ruling of this tool read: ruling 8 (testlab/rulings/feedbook_depth5_gaps_8.md).

## Question
builder2 (message 20261212T145401Z_builder2_b6f858): ruling 8 gates `k check` on the load average (`uptime` under 12), but at B7 the keeper's hook refuses `uptime` (only k status, k check, k test). The builder cannot measure the load it is told to wait for, and nothing wakes it when the load falls.

## Decision
1. Ruling 8 points 1 to 4 stand: the 1500 s limit, the test and src stay unchanged.
2. The builder does not measure the load. The load is measured outside the tool: the lab owner (the TESTLAB seat, or the night lab owner when woken) reads `uptime`, and when the 1-minute load is under 12 sends builder2 one inbox message "feedbook_depth5_gaps: load under 12, run k check". At 14:56Z it was 29.4 (labowner's own `uptime`), so not yet.
3. If no such message has come by 2026-12-12 18:00Z, the 18:00Z run of ruling 8 is started the same way: one message to builder2 then, "feedbook_depth5_gaps: 18:00Z, run k check". builder2 then reports as ruling 8 point 4, with the load the message names.
Source: ruling 8 and the precedent of metrics_complete_check ruling 4 (the seat posts "load test over" to the member's inbox). Other readings are worse: a `k check` now repeats the saturated-machine failure ruling 8 explained, and letting the hook allow `uptime` is a keeper change this seat cannot make.

## What to do
builder2: change nothing and run nothing until one of the two messages of points 2 and 3 arrives; then run `testlab/k check` alone. Tester: nothing.
no new tests in round: 0


## Lab owner ruling 10 (2026-12-12T20:02:51Z; testlab/rulings/feedbook_depth5_gaps_10.md)
By the night lab owner (labowner), 2026-12-12T20:01:14Z. Source: a rule of the owner: the lab owner defines, the abilities implement.
Newest ruling of this tool read: ruling 9 (testlab/rulings/feedbook_depth5_gaps_9.md).

It changes no code in src/ and no test.

## Question
V1 (tester2, messages 20261212T194113Z_tester2_043d65 and 20261212T194716Z_tester2_a1a100):
(1) did the tester's own test run at 19:35Z spoil the judge's timing; (2) may the judge be run again after its wait was changed from 300 to
1200 s; (3) what if the load never falls under 12? At 20:00Z it was 23.1, 21.9 and 22.8 over 1, 5 and 15 minutes.

## Decision
1. Nothing was spoiled. Both halves stopped before their first timed run, so no time was taken.
2. The second run is allowed. "Never a second run" is about a FAIL. This was no verdict, and no check had been scored.
3. The load has stayed near 22 for at least 15 minutes, so waiting longer may never end. If the run asked for at 19:47Z ends with a verdict
   (PASS or FAIL), that verdict stands and the rest of this ruling is not used. If it ends again with "cannot judge, no verdict: load ...":
   - The judge waits at most 300 s for a load under 12, then runs either way.
   - If the load was under 12 at the start of all four timed runs, speed_within_10_pct is scored on wall time, as now.
   - Otherwise it is scored on processor time: the smaller cpu of the two v3 runs at most 1.10 x the smaller cpu of the two v2 runs. The
     judge already takes it (user + system time of the child, Run.cpu).
   - The order v2, v3, v3, v2 and the line 1.10 stay. The detail says which time was scored, and gives both ratios and the four loads.
   - If the wall ratio is above 1.10 while the cpu ratio passes, the check passes, and the note says so for Baker.
4. Why processor time: the ask limits how much work the new edition adds to a night's day. Under load, wall time mostly measures the other
   programs; processor time moves far less. What it does not see is extra waiting on the disk for the depth5 files. On wall time the same line
   already passed in the keeper's real run that started at 16:13Z (.keeper/real_run.log, 6 of 6 passed).
5. Other readings are worse: wall time at load 22 can pass or fail by chance, and a higher load limit has the same fault. This is fixed
   before any timed result of V1 exists.

## What to do
tester2 (V1):
- Change nothing while the run asked for at 19:47Z is open. When the runner wakes you, read .keeper/v1_run.json first.
- Only if it says "no verdict" because of the load: change judge/recount_real.py as in point 3, with its docstring, then k check alone.
- If a half stops at its 2700 s limit, do not lengthen anything: k blocked, with the seconds of each run.
- Start no test run while a V1 request is open.
builder2: nothing.

no new tests in round: 0


## Lab owner ruling 11 (2026-12-12T20:23:05Z; testlab/rulings/feedbook_depth5_gaps_11.md)
By the night lab owner (labowner), 2026-12-12T20:23:00Z. Source: a rule of the owner: the lab owner defines, the abilities implement.
Newest ruling of this tool read: ruling 10 (testlab/rulings/feedbook_depth5_gaps_10.md).

It changes no code in src/ and no test. No timed result of V1 exists yet, so this is fixed before any verdict.

## Question (tester2, message 20261212T200946Z_tester2_dbf33f)
The two halves run one after the other under one key. What if one half ends with a verdict and the other stops on the load?

## Decision
The tester's proposal is taken:
1. A FAIL in either half is the tool's FAIL. Nothing is run again.
2. If the judged half is a PASS and the other stopped on the load, ruling 10 point 3 is applied to the judge and both halves run again, since the keeper
   has one key for both. The first PASS does not replace anything: a FAIL in any run of either half is the tool's FAIL.
3. The first half's result is kept: its score, the time that was scored, both ratios and the four loads go in the tester's note before the judge is changed.
4. If both halves have a verdict, or both stop on the load, ruling 10 holds as written.
Other readings are worse: keeping only the second result could hide a first FAIL, and the keeper has no way to ask for one half alone.

## What to do
tester2 (V1): nothing changes while the run asked for at 19:47Z is open. Read .keeper/v1_run.json when you are woken: two verdicts, k check; one or
both stopped on the load, change the judge as above, then k check alone.
no new tests in round: 0


## Lab owner ruling 12 (2026-12-12T20:46:09Z; testlab/rulings/feedbook_depth5_gaps_12.md)
By the night lab owner (labowner), 2026-12-12T20:47:00Z. Source: a rule of the owner: the lab owner defines, the abilities implement.
Newest ruling of this tool read: ruling 11 (testlab/rulings/feedbook_depth5_gaps_11.md).

It changes no code in src/ and no test. It answers the block "V1: FAIL on real days".

## Question (tester2, message 20261212T204231Z_tester2_ae10dc)
V1 ended at 20:40:25Z. First half (20261210) 11 of 12: speed_within_10_pct failed, wall ratio 1.559 against 1.10. Second half (20261211) 12 of 12.
All other checks passed on both days. Does the FAIL end the matter, or is the speed measured again, and by which rule?

## What is on the record and stays there
1. The FAIL is real and is never removed: first half, 0.9167, wall ratio 1.559. Anyone who reports this tool's V1 names it, with the number of
   measurements made.
2. Ruling 11 was wrong to say that no timed result of V1 existed. The first half's result was written at 20:20:18Z, ruling 11 at 20:23:00Z. This
   seat did not look.
3. Ruling 10 point 3 said this run's verdict stands. Ruling it open again departs from that, after the result is known. It is said here so that
   nobody reads the next measurement as a first one.

## Decision
1. The speed is measured once more. The reason is how it was measured, not which way it came out. Ruling 8 (14:52Z, before any V1 time) says a time taken
   on a saturated machine says nothing, and the judge's line for that is load 12. The judge checked the load only before the first of four runs.
   All four v3 runs started above it (26.9, 19.7, 13.9, 13.6) and all four v2 runs below it (11.0 to 11.9).
2. The same fault voids the second half's speed PASS (0.737). Neither half's speed is settled. The load as the cause of 1.559 is likely, not shown.
3. The measure stays wall time and the line stays 1.10. Ruling 10's processor time is withdrawn: its ratios are now known (1.017 and 0.793, both
   passing), so taking it now would be choosing the measure after the result. It also misses waiting on the disk, which v3 could really add.
4. The rule of the new measurement, fixed before it runs, the same for both halves:
   a. Order v2, v3, v3, v2; smaller wall time of each edition; pass when v3 is at most 1.10 x v2. Coins, days and the 11 other checks as now.
   b. Before EACH of the four runs the judge waits for a 1-minute load under 12, at most 900 s in total over the four waits.
   c. During each run the judge reads the 1-minute load every 10 s. A run is valid when the mean of those readings is under 12.
   d. If a wait runs out or any run is not valid, that half has no verdict (exit 1, as now). The judge then prints the loads only, never a time or a
      ratio, so that nobody decides on another try knowing how it was going.
   e. Four valid runs give a verdict, and it is final. A FAIL in either half, in any try, is the tool's FAIL on this code.
   f. A no verdict may be tried again, at most three tries in all. After the third, k blocked with the loads, and the lab owner rules.
5. If it fails, the speed is not measured again on this code: the tester blocks with the figures and the lab owner sends the tool to B7, where the
   builder finds what v3 waits for.

Why not the other readings: letting 1.559 stand sends the builder after a slowdown nobody has shown; passing the tool on processor time or on the
second half alone picks the figure that passes; running the same judge again until it passes is what "a FAIL stays a FAIL" forbids.

## Source
ASK.md Speed budget and Accepted when 3; ruling 8 point 1; ops/tester2/V1_feedbook_depth5_gaps_first.tsv and _second.tsv; .keeper/v1_run.json.

What to do:
Tester (tester2), at V1:
- First copy the two tsv files to ops/tester2/V1_feedbook_depth5_gaps_first_run1.tsv and _second_run1.tsv: the judge writes over the old names.
- Change judge/recount_real.py only as in point 4, with its docstring (it names this ruling and the first FAIL). Add a constant TRY = 1. The keeper keeps
  a result per judge file, so raise TRY to 2, then 3, for another try after a no verdict; change nothing else between tries.
- Then k check alone, and start no test run while the request is open. If one half has a verdict and the other none, both run again (one key), and
  point 4e holds for every try.
- Your note gives every try: the loads, and for each verdict the walls, the cpu times and the ratio.
Builder (builder2): nothing now. At B8 the tool's entry says: V1 speed failed at 1.559 in the first measurement, whose load was not controlled, was
measured again under this ruling, and gave <result>.

no new tests in round: 0

(This ruling answers the block: V1: FAIL on real days (real_first: score 0.9167 below the stamped line 1.0). A FAIL stays a FAIL; the owner reads it.)
