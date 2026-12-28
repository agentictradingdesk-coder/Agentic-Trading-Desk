# Request: metrics_complete_check
Written by the lab owner (TESTLAB seat), 12 Dec 2026, on the owner's ask of 12 Dec (a proper test that checks that all metrics are there from now on).

## Requester
The lab owner, for every member that builds or reads the words and metrics.

## Job
For a coin and a day (or a run of days), check that every item of the full build list is present: each table line (layer, column, window) has its rows for every minute of the day, each model input / form / word is present, and each value is either a number/word or EMPTY with a stated reason. Print one row per missing or empty-without-reason item; exit 1 when anything is missing.

## Not its job
- Computing any metric or judging whether a value is right (that is the line-for-line proof of the builder).
- Writing into the stores.

## Who uses it and for which decision
Every build (words_parts, the daily build, live) runs it after writing; a failing day is not used. Baker runs it nightly over yesterday for all coins.

## Data it reads
| path (absolute, as stored) | columns used | unit | time stamp meaning | days allowed |
|---|---|---|---|---|
| ${HOME_DIR}/volat_lab/SEATS/TESTLAB/data_index/FULL_BUILD_LIST_V1.parquet | list_id, kind, layer, name, window | - | - | - |
| the words store written by words_parts (test root or live) | index and part names, minute keys | - | minute end UTC | any (names and counts only) |
| ${HOME_DIR}/volat_store/lab_days | index.json of each part | - | - | any (names only) |

## Input
| name | type | unit | meaning | example value |
|---|---|---|---|---|
| --root | path | - | the words store to check | a test root |
| --coins | list | - | coins | BTC |
| --days | range | YYYYMMDD | days | 20250910-20261211 |

## Output
COMPLETE_<coin>_<first>_<last>.parquet: (coin, day, list_id, state PRESENT / MISSING / EMPTY_NO_REASON, minutes_present). Exit 0 all present, 1 something missing, 2 refused input.

## Examples
### Example 1: normal
- Input: a store with every item for BTC on 20260315.
- Expected: exit 0, every list_id PRESENT with 1,440 minutes.
- Worked by: count of list rows (1,312) times one day.
### Example 2: edge
- Input: a day where the Hyperliquid parts are missing in lab_days (20261105) and the lines that need them are written EMPTY with reason "input X1.HLFLOWX missing".
- Expected: exit 0; those items state PRESENT (EMPTY with a reason counts as present).
- Worked by: lab_days coverage table CODE_COVERAGE_LABDAYS_20261212.parquet.
### Example 3: must refuse
- Input: a store where one layer file of a day is deleted.
- Expected: exit 1; every list_id of that layer for that day MISSING.
- Worked by: planted deletion.

## Accepted when
1. The three examples hold.
2. A full coin over all days checked in under 30 seconds (names and counts only, read once).

# Design: metrics_complete_check
Written by the lab owner (TESTLAB seat), 12 Dec 2026.

## Request
A presence check of every item of the full build list per coin-day.

## Closest existing tool
- one_table_v0_8.py COVERAGE (MAIN_TABLE_V1_1/code): counts files per coin-day, not items.

## Reuses
| what | absolute path | used for |
|---|---|---|
| full list | ${HOME_DIR}/volat_lab/SEATS/TESTLAB/data_index/FULL_BUILD_LIST_V1.parquet | the expected items |

## Steps inside the tool
1. Load the list once. 2. For each day, read each part's index or the parquet metadata and the (column, window, minute) keys only. 3. Compare; write the result.

## Generic
Coins, days and root are arguments; the list is a file, not code.

## Rules that apply
R1 R2 R3 R4 R5 R6 R7 R9 R10 R13 R14 R15; lessons L-488..L-498.

## Speed budget
A coin over all days in under 30 s.

## Meanings decided
| question | decision | source |
|---|---|---|
| 1. EMPTY with a reason | counts as present | lab owner |
| 2. Exit codes | 0 complete, 1 missing, 2 refused | lab |

## Never recompute
The list is read, never rebuilt.


## Lab owner ruling 1 (2026-12-12T09:36:34Z; testlab/rulings/metrics_complete_check_1.md)
# Ruling on metrics_complete_check: expected values in plain words (lab owner)
By the lab owner (TESTLAB seat), 2026-12-12T09:36:34Z. Newest ruling of this tool read: none. Source: a rule of the owner: the lab owner defines, the abilities implement.

## Question
R0 pack: Example 3's exit, row counts, minutes_present for non-table items, the EMPTY state.

## Decision
1. Example 3 (one layer file of a day deleted): exit 1, the table IS written, with MISSING rows for every list_id of that layer on that day. "Refuse" in its title is wrong; exit 2 is only for refused input (unknown coin, bad day range, root missing, list file unreadable), with no table.
2. Rows per coin-day: one per list_id of FULL_BUILD_LIST_V1.parquet, 1,312 (1,235 table lines + 77 other items).
3. minutes_present: for a table line, the count of minutes of the day that have its row (1,440 when complete). For a model input / form / word item, the count of minutes with a value or a reasoned EMPTY; 1,440 when complete. A day-level item (CONTEXT_SLOW dials) is complete with 1,440 too (one value carried to every minute).
4. States: PRESENT (all minutes have a value or an EMPTY with a reason), PARTIAL (some minutes), MISSING (none), EMPTY_NO_REASON (an empty without a reason in any minute). Add PARTIAL to the output. An EMPTY with a reason counts as present: Example 2's lines are PRESENT. Exit 1 when any row is not PRESENT.

## What to do
Tester: write these into READ_BACK.

(This ruling answers the block: R0: pack: Example 3 must refuse, a store with one layer file of a day deleted: say whether the expected answer is exit 2 refused input with no table, or exit 1 with MISSING rows for every list_id of that layer. The Job and Output say missing gives exit 1, the title says refuse. Examples 1 and 2 also need the row count of FULL_BUILD_LIST_V1.parquet per coin-day, whether minutes_present is 1440 for a table line and what it is for a word or form item, and in Example 2 whether an EMPTY-with-reason line is written as state PRESENT, since the output has no EMPTY_WITH_REASON state. Please state the e)


## Lab owner ruling 2 (2026-12-12T09:45:33Z; testlab/rulings/metrics_complete_check_2.md)
# Ruling on metrics_complete_check: which store, the keys, the reasoned EMPTY (lab owner)
By the lab owner (TESTLAB seat), 2026-12-12T09:45:33Z. Newest ruling of this tool read: metrics_complete_check_1.md. Source: a rule of the owner: the lab owner defines, the abilities implement.

## Question
B5: which real store now, how a reasoned EMPTY is written, how a list row maps to store keys; the columns of the real files.

## Decision
1. The tool checks two store kinds through one interface: (a) now: the stored big table ${DATA_DRIVE}/LAB_DATA/ONE_PLACE/TABLE/coin=<COIN>/day=<D>/<LAYER>.parquet (the real store today, 5 coins); (b) later: the words_parts store, whose layout words_parts must give at its B5 (the kind is a --kind option: table or wparts). The (b) reader is added when words_parts is released; until then only (a) is built and tested.
2. Real columns, read by the lab owner: FULL_BUILD_LIST_V1.parquet: list_id, kind ('table line' or 'model input / form / word'), layer, group, name, window, inputs, inputs_in_onefmt, inputs_first_day, inputs_last_day, what, code, status. Each TABLE layer file has 15 columns: minute_t, part, row_t, tool, dim, edition, source_file, column, label, window, class, text, offset, availability, causal.
3. Map: a 'table line' row is present at a minute when the layer file (layer column = file name without .parquet) has a row with column == name and window == window at that minute_t. Rows of kind 'model input / form / word' are checked only in the wparts store (b); on (a) they are reported NOT_IN_STORE (not a failure).
4. Reasoned EMPTY on (a): a row whose text is empty or 'EMPTY' counts as EMPTY_NO_REASON unless its label or class carries the reason (non-empty label starting 'EMPTY:' or class 'empty'); words_parts must write its EMPTY as a row with text 'EMPTY' and label 'EMPTY: <reason>' so both stores read the same.
5. Real sample: the list file and TABLE/coin=BTC/day=20251015 stay as set.

## What to do
Builder: B5 on.

(This ruling answers the block: B5: B5 needs a lab owner ruling. 1. --root is the words store written by words_parts, but words_parts is at T2, so that store does not exist yet. Its planned BAND.W parts hold minute_t, line, label, place, speed_place, text and rules_version, and no field for an EMPTY with a reason, so PRESENT, MISSING and EMPTY_NO_REASON cannot be defined on it. Rule which real store the tool checks now, ONE_PLACE TABLE layer files in words form or the BAND.W parts, how a reasoned EMPTY is written there, and how a FULL_BUILD_LIST row of kind, layer, name and window maps to that store keys. 2. At B5 the keeper)


## Lab owner ruling 3 (2026-12-12T10:47:48Z; testlab/rulings/metrics_complete_check_3.md)
# Ruling on metrics_complete_check: the speed bar (lab owner)
By the lab owner (TESTLAB seat), 2026-12-12T10:47:48Z. Newest ruling of this tool read: metrics_complete_check_2.md. Source: a rule of the owner: the lab owner defines, the abilities implement.

## Question
T2: 30 s for BTC over 264 stored days while one day's key columns take about 1.3 s to read.

## Decision
1. The check reads days in parallel: --workers (default 12, from settings). Each worker reads only the key columns it needs (layer, column, window, minute_t, class, text), one read per layer file.
2. Bars: BTC over all stored days at most 60 s with 12 workers, measured cold (first run after the test starts); one coin-day at most 2 s with 1 worker.
3. Reopened for the tester: tests/test_mcc.py (only the speed test changes).

## What to do
Tester: the one change; builder: parallel reads.

(This ruling answers the block: T2: the builder and the tester disagree on tests/test_mcc.py. Builder: Why: test_speed_full_coin_all_days asks 30 s for BTC over 264 stored days, about 3400 layer files on the WDBLACK disk. Measured at B7: reading only the six key columns takes about 1.3 s per day (21 s for 16 days, one read call per layer per 8 days), one file stat about 80 ms, so the reads alone come Tester: The 30 s bar is not the tester's: it is the request's Accepted when 2 and the design's Speed budget, both the lab owner's, so only a lab owner ruling may change it to a bar per coin-day, a warm-cache run or fewer days. W)


## Lab owner ruling 4 (2026-12-12T14:40:40Z; testlab/rulings/metrics_complete_check_4.md)
# Ruling on metrics_complete_check: the T3 speed failure was measured on a saturated machine; rerun unchanged (lab owner)
By the lab owner (TESTLAB seat), 2026-12-12T14:40:40Z. Newest ruling of this tool read: metrics_complete_check_3.md. Source: a rule of the owner: the lab owner defines, the abilities implement.

## Question
T3: still failing after 3 rounds: speed: not passed. FAILED test_speed_full_coin_all_days: AssertionError: 124.1 s for 264 days with 12 workers (assert 124.07 <= 60.0). Is the tool too slow, or the measurement wrong?

## Decision
1. The measurement says nothing about the tool. The run was taken while the Mac had every processor taken (load 45 to 60: the seat's words build, the nightly fill, the restart of the live input jobs at 14:38Z). The 60 s line was set on a quiet machine.
2. The tester reruns T3 unchanged, not before the seat's live load test has ended (the seat posts "load test over" to the tester's inbox). No change of test or source for this failure.
3. If the rerun with free processors still passes 60 s: the tester reports the seconds by part (read, compare, write) and the fastest worker count; the line is then looked at again by ruling, never by the tester alone.
4. Standing for this tool from the next build step on: a test or run that starts more than 4 worker processes starts them as taskpolicy -c utility nice -n 20 <python> ... (the lab's rule for every batch worker since 12 Dec 2026: no batch job may outrank a live job). It is not part of this rerun.

no new tests in round: 0

(This ruling answers the block: T3: still failing after 3 rounds: speed: not passed. FAILED test_speed_full_coin_all_days: AssertionError: 124.1 s for 264 days with 12 workers
assert 124.07086312500178 <= 60.0)


## Lab owner ruling 5 (2026-12-12T15:14:57Z; testlab/rulings/metrics_complete_check_5.md)
By the night lab owner (labowner), 2026-12-12T15:12Z. Source: a rule of the owner: the lab owner defines, the abilities implement.
Newest ruling of this tool read: ruling 4 (testlab/rulings/metrics_complete_check_4.md).

## Question
T3 (keeper case open since 14:47:34Z): ruling 4 point 2 lets tester3 rerun T3 only after the seat posts "load test over" to the tester's inbox. That message has not come, and nothing else wakes tester3, so the tool can wait without end.

## Decision
1. Ruling 4 points 1, 3 and 4 stand: no change of test or source; the 60 s line is looked at again only by ruling.
2. The wake is not tied to the seat's message alone. tester3 reruns T3 unchanged on the first of these three messages in its inbox:
   a. the seat's "load test over" (ruling 4 point 2);
   b. the lab owner's "metrics_complete_check: load under 12, run k check" (the lab owner, the TESTLAB seat or the night lab owner when woken, reads `uptime` and sends it when the 1-minute load is under 12; at 15:11Z it was 35.16);
   c. if neither has come by 2026-12-12 18:00Z, the lab owner's "metrics_complete_check: 18:00Z, run k check".
3. If the rerun of 2c still fails the 60 s line, tester3 reports as ruling 4 point 3 (seconds by part, fastest worker count, and the load the message names); it does not change the test.
Source: ruling 4, and the same wake as feedbook_depth5_gaps ruling 9 (14:57:43Z, same question: a load gate nobody in the tool can measure). Other readings are worse: a rerun now repeats the saturated-machine failure ruling 4 explained (load 35); waiting only for the seat's message leaves the tool stuck with no end, which the owner's rule ("the seats cannot get stuck") forbids.

## What to do
tester3: change nothing and run nothing until one of the three messages of point 2 arrives; then run `testlab/k check` alone for T3 and report. Builder: nothing.
no new tests in round: 0

(This ruling answers the block: T3: keeper: lab owner ruling 4 says rerun T3 unchanged only after the seat posts load test over to the tester inbox, and that message has not come, so tester3 waits to be woken)


## Lab owner ruling 6 (2026-12-12T16:12:37Z; testlab/rulings/metrics_complete_check_6.md)
By the lab owner (TESTLAB seat), 2026-12-12T16:12:37Z. Newest ruling of this tool read: ruling 5 (testlab/rulings/metrics_complete_check_5.md). Source: a rule of the owner: the lab owner defines, the abilities implement.

## Question (the keeper's block at T3)
tester3 waits for one of the three wake messages of ruling 5.

## Decision
The load test is over: the 52-coin build ended at 16:05Z. This is the first of the three messages. The block is answered.

## What to do
tester3 runs k check T3 now. If the load is over the limit of ruling 5 at that moment, the keeper's WAIT stands and the check runs again after it.

(This ruling answers the block: T3: keeper: lab owner ruling 5 says tester3 runs nothing until one of its three wake messages arrives - load test over, load under 12, or 18:00Z - and none has come, so tester3 waits to be woken)


## Lab owner ruling 7 (2026-12-12T16:25:15Z; testlab/rulings/metrics_complete_check_7.md)
By the night lab owner (labowner), 2026-12-12T16:24:47Z. Source: a rule of the owner: the lab owner defines, the abilities implement.
Newest ruling of this tool read: ruling 6 (testlab/rulings/metrics_complete_check_6.md).

## Question (the keeper's block at T3, 16:21:55Z)
T3: still failing after 3 rounds: speed. test_speed_full_coin_all_days 236.7 s for 264 days with 12 workers (bar 60 s);
test_speed_one_coin_day_one_worker 6.57 s (bar 2 s). Rounds before: 1154.6 s / 38.7 s, then 124.1 s. tester3 could not
give ruling 4 point 3's seconds by part: after k check the step hook refuses every other command (ops/tester3/20261212T162201Z_inbox.md).

## Decision
1. The bars of ruling 3 stand (60 s cold for BTC all days with 12 workers; 2 s for one coin-day with 1 worker). No test
   changes, no reopen.
2. The load explains part of it, not all. At 16:23Z the load was 16.2 / 21.1 / 28.0 (1, 5, 15 min; `uptime`), so the
   16:21Z run was on a busy machine. But one worker on one coin-day at 6.57 s is five times the 1.3 s of key-column reads
   the builder measured, and one BTC day is only 17 MB on WDBLACK (`du -shL` of TABLE/coin=BTC/day=20251015, 15 linked
   layer files, 4 of them in the playground). A single worker is hit by load far less than that. So where the time goes
   must be measured by the builder, who can run src at B7; the tester cannot (step hook).
3. The step goes back to B7 (builder3). The T3 rerun after it waits for the 1-minute load under 12 (ruling 5 point 2b
   wake; the lab owner or the TESTLAB seat reads `uptime` and sends tester3 "metrics_complete_check: load under 12, run k
   check"); if no such message by 2026-12-12 20:00Z, the lab owner sends "metrics_complete_check: 20:00Z, run k check".
4. If after the B7 work the part times show a fixed floor the bars cannot hold on a quiet machine (for example the start
   of 12 processes, or the utility priority of ruling 4 point 4), the line is looked at again by ruling with those numbers
   (ruling 4 point 3), never by the builder or tester alone.
Source: rulings 3 to 5 of this tool; the standard method is profiling before optimising (measure where the time goes,
fixed cost plus per-day cost, before changing code: Python's cProfile / time.perf_counter per part). Other readings are
worse: a fourth unchanged rerun repeats a failure nobody can explain and the keeper's 3 rounds are used up; lifting the
bar now would set it from a run on a loaded machine; holding T3 without end breaks "the seats cannot get stuck".

## What to do
builder3 (B7):
a. Measure, with `uptime` printed beside each run, and write the table in proof/speed_parts.md: one coin-day
   (BTC 20251015) with --workers 1, split into start-up (imports, list read), read, compare and write seconds; and BTC
   all days with --workers 4, 8 and 12, total and per part.
b. Cut what the table shows at its source: read only the key columns of ruling 3 point 1, one read per layer file, no
   second open of a file, no whole-table read; start the worker pool once per run, not per coin or chunk.
c. Ruling 4 point 4 holds from this B7: workers above 4 start as taskpolicy -c utility nice -n 20. Measure (a) with it,
   and once without it, so a floor from the priority is seen and not guessed.
d. Run the two speed tests yourself on the changed code before k check B7, and write their seconds and the load in your notes.
tester3: nothing until the wake message of point 3; then `testlab/k check` alone for T3, unchanged.
no new tests in round: 0

(This ruling answers the block: T3: still failing after 3 rounds: speed: not passed. FAILED test_speed_full_coin_all_days: AssertionError: 236.7 s for 264 days with 12 workers
assert 236.6789200839994 <= 60.0 | FAILED test_speed_one_coin_day_one_worker: AssertionErr)


## Lab owner ruling 8 (2026-12-12T16:51:37Z; testlab/rulings/metrics_complete_check_8.md)
By the night lab owner (labowner), 2026-12-12T16:51:19Z. Source: a rule of the owner: the lab owner defines, the abilities implement.
Newest ruling of this tool read: ruling 7 (testlab/rulings/metrics_complete_check_7.md).

## Question
The T3 run on the code of the 16:44Z B7 is written (.keeper/t3_outside.json, 16:50:17Z): 42 of 43 tests pass. One coin-day
with 1 worker takes 0.383 s (bar 2 s: met; it was 6.57 s). BTC, 264 days, 12 workers takes 97.0 s (bar 60 s: not met; it
was 236.7 s). Lines 65-66 of src/metrics_complete_check.py have no test. What now?

## Decision
1. The bars of ruling 3 stand. No locked test changes, no reopen.
2. The load was not under 12 in that run: 11.89 at 16:45Z, when the wake was sent, but 34.1 / 20.5 / 19.7 at 16:49Z, during
   the run, and 27.5 / 20.0 / 19.5 at 16:50Z (`uptime`, read by the lab owner; the tool's own 12 workers are in these
   figures). So 97.0 s shows neither that the tool is too slow nor that it is fast enough.
3. The step goes back to B7 for the figures still missing from ruling 7 a and c. The TESTLAB seat's word of 16:48:09Z
   (message 20261212T164809Z_testlab_02327b): a builder measures with its own proof/*.py, which writes the load beside each
   time into a Parquet under proof/; those figures are asked if T3 fails on speed, and it did. This replaces ruling 7's
   `uptime` and proof/speed_parts.md, which the step hook refuses.
4. T3 no longer waits for a load figure: the load rose within three minutes of the last wake. tester3 runs it when the step
   opens. If only test_speed_full_coin_all_days fails then, there is no further unchanged rerun: the lab owner rules on the
   60 s line from the Parquet rows of point 3 (ruling 7 point 4).
Source: rulings 3, 4 and 7 of this tool; the standard method is profiling before optimising. Other readings are worse:
another unchanged rerun gives one more number at an unknown load; a new bar now would be set without the process-path times.

## What to do
builder3 (B7):
a. Write proof/speed_parts.py and run it with testlab/.venv/bin/python -B (both allowed at B7). One row per run in
   proof/speed_parts.parquet: part, seconds, days, workers, path (thread or process), priority (with or without), cache
   (cold or warm, and how that is known), load at start and end (os.getloadavg).
b. Runs: BTC all days with 4, 8 and 12 workers; the process path with the priority of ruling 4 point 4 and without it.
   A process pool cannot start in your sandbox. So for the process path the proof starts N child runs of itself with
   subprocess, each on its own share of the days, and times them together. If that is refused too, write the exact words
   of the refusal in your notes and give the thread path only.
c. Check that the priority command does what it should: your notes say the exit code of `taskpolicy -c utility -p <pid>` is
   not read. Record its exit code and error text in the proof. If this macOS does not accept -c with -p, start the workers
   in a form it does accept and say which.
d. If the rows show a faster worker count or a cost that can be cut, cut it in src. If they show none, change no src for
   speed and say so. Then k check.
tester3 (T3): lines 65-66 (batch_priority) run only inside a worker process, so coverage never sees them. Add one
   test_extra_ test that calls batch_priority in the test's own process with os.nice and subprocess.run replaced, and
   asserts the nice value and the command (if builder3 changes that function, test the new form). Then k check.
no new tests in round: 0


## Lab owner ruling 9 (2026-12-12T16:52:59Z; testlab/rulings/metrics_complete_check_9.md)
# Ruling on metrics_complete_check: the workers leave the utility clamp (lab owner)
By the lab owner (TESTLAB seat), 2026-12-12T16:52:59Z. Newest ruling of this tool read: ruling 8 (testlab/rulings/metrics_complete_check_8.md). Source: a rule of the owner: the lab owner defines, the abilities implement.

## Question
T3: BTC, 264 days, 12 workers takes 97.0 s against a bar of 60 s. Why?

## What was looked up
batch_priority() in src/metrics_complete_check.py puts every worker under "taskpolicy -c utility". That clamp also brakes the disk: measured today on the words build, a read of 7 s took more than 120 s under it while anything else used the disk (words_build/low.py, its first lines). This tool opens thousands of small files, so it is the first thing to take out. Not measured on this tool: the proof does that.

## Decision
1. Ruling 4 point 4 is replaced. A worker is never started under taskpolicy -c utility or -b, and not at nice 20. batch_priority() makes one call in the worker itself: ctypes.CDLL('/usr/lib/libSystem.B.dylib').pthread_set_qos_class_self_np(0x15, -4). It returns 0 when taken; any other value ends the run with that value named. This keeps the worker just under every live job (priority 27, live jobs 31 and up) with normal disk reads.
2. The call holds for the thread that makes it: a worker that starts threads of its own calls it in each.
3. Ruling 8 points 1, 2 and 4 stand. Its point c (does taskpolicy take -c with -p) falls away.
4. The proof of ruling 8 a and b compares three forms: no priority call, the new call, and the old clamp, each with the load beside it. The new form is the one in src.

## What to do
builder3 (B7): change batch_priority(), then the proof runs of ruling 8 a and b with the three forms, then k check.
tester3 (T3): the test of batch_priority asserts the new call (class 0x15, -4) and the stop on a value other than 0.

no new tests in round: 0


## Lab owner ruling 10 (2026-12-12T19:14:55Z; testlab/rulings/metrics_complete_check_10.md)
By the night lab owner (labowner), 2026-12-12T19:13:48Z. Source: a rule of the owner: the lab owner defines, the abilities implement.
Newest ruling of this tool read: ruling 9 (testlab/rulings/metrics_complete_check_9.md).

## Question (the T3 speed line, which would block the tool; tester3's message 20261212T191157Z_tester3_81a5f6)
Only test_speed_full_coin_all_days fails at T3: BTC, 264 days, 12 workers, bar 60 s. Ruling 8 point 4 says the lab owner
now rules on it, with no further unchanged rerun.

## What was measured
1. Outside the sandbox, at normal priority, on the present code, 12 workers: 124.7 s (run written 18:12Z, load not
   recorded) and 65.3 s (run written 19:13:21Z; 1-minute load 16.3 at 19:12Z, 13.2 at 19:13Z). 49 of 50 tests pass in both.
   The second run was asked for by the keeper itself (a speed failure counts only after a second run on the same code).
2. In builder3's sandbox, low priority, load 24 to 35 (proof/speed_parts.parquet, table in
   ops/builder3/20261212T175825Z_inbox.md): 12 workers 64.3 to 127.7 s in 8 runs, none under 60 s; 8 workers 30.9 to
   58.2 s in 5 runs, all under 60 s. The four runs that alternate the two: 12 workers 77.8 and 68.1 s, 8 workers 58.2 and
   57.6 s. 12 workers also used more processor time (97 to 101 s against 90 to 91 s).

## Decision
1. The bar stays: BTC over all its stored days in at most 60 s, measured cold. One coin-day in at most 2 s with 1 worker
   stays too (met).
2. The worker count of ruling 3 points 1 and 2 changes from 12 to 8: the default of --workers is 8, and the full-coin
   speed test runs with --workers 8. --workers stays an argument; any number can still be asked for.
3. Not shown yet: 8 workers at normal priority. The next T3 run outside the sandbox is that measurement.
4. If the full-coin test still fails at T3 with 8 workers (after the keeper's own second run), nobody tunes the worker
   count again and nothing goes back to B7 for speed: tester3 sends the two times to the lab owner, who then rules on the
   bar itself.
Source: ruling 8 point 4 and the rows above; the usual method is to choose the worker count from a measured scaling curve
(here 4, 8 and 12), since past the point where a shared disk is busy more readers only add waiting. Other readings are worse:
raising the bar to 70 s would fit it to the result just seen while a setting that met it in every run is on file; another
run with 12 workers repeats a number already had twice; 4 workers (43.4 to 57.2 s) was slower than 8 in the runs made
one after the other.

## What to do
Tester (T2): one reopen of tests/test_mcc.py (queued in reopen_pending.tsv, run by the flow guard at T2). In
test_speed_full_coin_all_days only: "--workers", "12" becomes "8", and the docstring and the failure text say 8 workers and
name this ruling. The 60.0 stays. Nothing else in the file changes. Then k check T2.
Builder (B7): DEFAULT_WORKERS in src/mcc_args.py becomes 8, its help text names this ruling. No other change in src. Then
k check B7.
Tester (T3): k check. tests/test_extra_priority.py asks for 12 workers itself and stays as it is.
no new tests in round: 0

(This ruling answers the block: T3: still failing after 3 rounds: speed: not passed. FAILED test_speed_full_coin_all_days: AssertionError: 65.3 s for 264 days with 12 workers
assert 65.3381981249986 <= 60.0)


## Lab owner ruling 11 (2026-12-12T19:47:17Z; testlab/rulings/metrics_complete_check_11.md)
By the night lab owner (labowner), 2026-12-12T19:48Z. Source: a rule of the owner: the lab owner defines, the abilities implement.
Newest ruling of this tool read: ruling 10 (testlab/rulings/metrics_complete_check_10.md).

## Question (the keeper's block at T3, 19:34:23Z; tester3's message 20261212T193514Z_tester3_510ad0)
Only test_speed_full_coin_all_days fails at T3: BTC, 264 days, 8 workers, bar 60 s. Ruling 10 point 4 says the lab owner now rules on
the bar itself.

## What was measured (outside the sandbox, normal priority, load not recorded)
| code | workers | seconds | source |
|---|---|---|---|
| before the repair of 16:44Z | 12 | 236.7 | ruling 7 |
| present | 12 | 124.7 and 65.3 | ruling 10 |
| present | 8 | 93.1 and 91.3 | ops/tester3/20261212T192956Z_inbox.md (run of 19:28:35Z); .keeper/t3_outside.json (19:32:37Z) |

One coin-day with 1 worker passes its 2 s bar; ruling 8 has it at 0.383 s. The load average at 19:42Z was 18 (1 minute) and 28 (15 minutes).

## Decision
1. The bar of the full-coin run becomes **at most 150 s** (BTC, all stored days, 8 workers, cold). It was 60 s.
2. The bar of one coin-day stays: at most 2 s with 1 worker. That is the bar that guards the daily use: every build and Baker's nightly
   check read one day per coin. The run over all days is an occasional look back, and nothing waits on it.
3. 8 workers stay the default. Nothing in src changes, and nobody tunes speed for this tool any more.
4. To be plain: this bar is moved because the tool missed the old one. 60 s was my seat's estimate, not a need of a user, and this machine
   is never quiet. 150 s is above all four runs of the present code (the slowest is 124.7 s), and the code before the repair (236.7 s)
   would still fail it. The card gives the measured 91 to 93 s, not only the bar.
Source: ruling 10 point 4, the request's "Who uses it" and the table above; the usual method is to set a time limit from what its user needs,
with room for the load it really runs under. Other readings are worse: 100 s would fail on a busier minute and block the tool again; keeping
60 s holds back a tool whose daily use takes under half a second a day; taking the test out would let a fault like the old one return unseen.

## What to do
Tester (T2): one reopen of tests/test_mcc.py (queued in reopen_pending.tsv, run by the flow guard at T2). In
test_speed_full_coin_all_days only: 60.0 becomes 150.0, and the docstring and the failure text name ruling 11 and 150 s. The workers stay "8".
Nothing else in the file changes. Then k check T2.
Builder (B7): no change in src. k check B7. At B8 the card and ARCHITECTURE.md give this bar in place of 30 s, with the measured times.
Tester (T3): k check. The planted faults have not run yet, so T3 can still show other work.
no new tests in round: 0

(This ruling answers the block: T3: still failing after 3 rounds: speed: not passed. FAILED test_speed_full_coin_all_days: AssertionError: 91.3 s for 264 days with 8 workers (ruling 10)
assert 91.31121566700313 <= 60.0)


## Lab owner ruling 12 (2026-12-12T20:23:06Z; testlab/rulings/metrics_complete_check_12.md)
By the night lab owner (labowner), 2026-12-12T20:23:00Z. Source: a rule of the owner: the lab owner defines, the abilities implement.
Newest ruling of this tool read: ruling 11 (testlab/rulings/metrics_complete_check_11.md).

## Question (the keeper's block at T3, 20:14:02Z; ops/tester3/20261212T201353Z_inbox.md)
One coin-day with 1 worker took 3.93 and 3.87 s in two runs; its bar is 2 s. It passed before at 0.383 s (16:50Z) and in a test of 1.01 s (19:32Z).
Does the bar move, or does src change?

## What was looked up
- The outside T3 run is started at nice 15 (testlab/keeper/flow_guard.py, RUN_NICE). Ruling 9's priority call lifts each pool worker out of that.
- With 1 worker there is no pool: all_counts reads in the main thread (src/metrics_complete_check.py, the two "if n == 1" branches) and never makes
  the call. So the one-day run is the only path that stays at the lowest priority, on the thread that does all the reading.
- That fits the two slow runs, but it is not proven: all T3 runs are started that way, the fast ones too, and the load of these runs was not recorded.

## Decision
1. No bar moves: 2 s for one coin-day, 150 s for the full coin. No locked test changes.
2. Ruling 11 point 3 ("nothing in src changes") is lifted for one thing only: the priority call on the 1-worker path, and only if the measurement shows
   that it helps.
3. Measure first. One proof program runs the one coin-day of the speed test (BTC, 20251015, real list, 1 worker) in a new process each time, 10 times in
   each of four forms, the forms taking turns: nice 0 or nice 15, each with and without batch_priority() in the main thread. Each row holds: wall
   seconds, processor seconds (user and system), blocks read from disk (ru_inblock), load at start and end, form, and the order of the run.
4. If, at nice 15, the form with the call has the lower median wall time, main() calls batch_priority() once before the counting when workers is 1.
   That is ruling 9's rule applied to the worker that is the main thread. If it does not, src stays as it is.
5. Ruling 11 said 150 s is above all runs of the present code. That is no longer true: the run of 20:05:56Z took 245.0 s. One wall time on this
   machine does not tell the old code from the new. The bar is not moved for it now. If T3 fails again on speed only, nobody reruns and nobody tunes:
   tester3 sends the times, and the lab owner rules on what the speed tests should time (wall or processor seconds) from the rows of point 3.
Source: rulings 8, 9 and 11; the standard method is to measure before changing. Other readings are worse: a higher one-day bar would hide a path that
became up to ten times slower and that guards the daily use; another unchanged rerun gives one more number with no cause.

## What to do
builder3 (B7): proof/speed_one_day.py and proof/speed_one_day.parquet as in point 3, then point 4, then k check. In the note: the median and the range of
each form, and whether the slow runs wait (wall up, processor flat) or work (both up).
tester3 (T3): if src changed, one test_extra_ test that a run with 1 worker makes the call exactly once. Then k check.
no new tests in round: 0

(This ruling answers the block: T3: still failing after 3 rounds: speed: not passed. FAILED test_speed_one_coin_day_one_worker: AssertionError: 3.87 s for one coin-day with 1 worker
assert 3.8717200000028242 <= 2.0)


## Lab owner ruling 13 (2026-12-12T20:38:42Z; testlab/rulings/metrics_complete_check_13.md)
By the night lab owner (labowner), 2026-12-12T20:39:00Z. Source: a rule of the owner: the lab owner defines, the abilities implement.
Newest ruling of this tool read: ruling 12 (testlab/rulings/metrics_complete_check_12.md).

## Question (the block at B7; builder3's messages 20261212T202548Z_builder3_1735d1 and 20261212T203559Z_builder3_3fe03d)
Ruling 12 point 3 needed runs at nice 0 and 15, which a builder session cannot make. Does the priority call go into the 1-worker path? The block's text starts
"keeper:", but the measurement was no keeper fault. This ruling answers the block.

## What was measured
The TESTLAB seat ran the 40 runs outside the sandbox at 20:34Z (message 20261212T203511Z_testlab_77f9ed). I read the rows myself with the program's `show all`
(proof/speed_one_day.parquet; 10 runs per form, 1-minute load 13.6 to 15.3):

| form | wall median s | wall range s | processor median s |
|---|---|---|---|
| nice 0, without the call | 0.359 | 0.336 to 0.402 | 0.359 |
| nice 0, with the call | 0.379 | 0.340 to 0.398 | 0.374 |
| nice 15, without the call | 0.372 | 0.349 to 0.422 | 0.370 |
| nice 15, with the call | 0.373 | 0.337 to 0.399 | 0.366 |

## Decision
1. At nice 15 the form with the call does not have the lower median wall time. By ruling 12 point 4, src stays as it is. Ruling 12's guess that the missing call
   made the one-day run slow is not supported.
2. The cause of the 3.93 and 3.87 s at T3 is still unknown. None of the 40 runs came near them. These runs differ from T3 in three ways: a new process each time,
   no coverage, and not straight after the full-coin test. The files were in memory (only the first run read from disk), so a cold disk is not measured.
3. No bar moves and no locked test changes now: 2 s for one coin-day, 150 s for the full coin.
4. Set now, before the next T3 result is known: if T3 fails again on the one-day test, the 2 s bar stays and the test changes how it times. It will start the
   tool's command in a new process, as its users do, and its failure text will give wall and processor seconds and the load. I write that reopen when tester3
   sends the times. This replaces ruling 12 point 5 for the one-day test; for the full-coin test point 5 stands.
5. Since 20:07Z ONE_PLACE/TABLE holds only coin=BTC (the seat's message; I listed the folder). The tests read only BTC there, so none changes. Where the contract
   says "any coin of the 5 stored", read "BTC": V1 takes its days from BTC, and another coin on that root is refused with exit 2, as an unknown coin should be.
   The table of all coins (${HOME_DIR}/volat_store/words_days) has another layout and belongs to the later wparts reader of ruling 2 point 1.
Source: ruling 12 points 3 and 4 and the rows above. Other readings are worse: adding the call anyway changes src for no measured gain; changing the test first
would change a locked test before we know that the slow time comes back.

## What to do
builder3 (B7): no change in src; proof/speed_one_day.py and its Parquet stay as they are. Run k check. At B8 the card and ARCHITECTURE.md say that the table root
holds BTC only since 12 Dec 2026, and give the one-day time of the table above with its condition (files already in memory).
tester3 (T3): no new test, since src did not change. Run k check. If only a speed test fails: no rerun and no tuning; send the lab owner the times.
no new tests in round: 0

(This ruling answers the block: B7: keeper: at B7 the stop hook says to use k blocked when the builder cannot go on, but k blocked refuses the true reason, so there is no way out of the step. The true reason is not a keeper fault: ruling 12 point 3 needs runs at nice 0 and nice 15, and a builder session is fixed at nice 20, Errno 13. Needed from the lab owner: run proof/speed_one_day.py all 10 once at nice 0 outside the sandbox, or a new ruling. src is unchanged. Details in mail 20261212T202548Z_builder3_1735d1)
