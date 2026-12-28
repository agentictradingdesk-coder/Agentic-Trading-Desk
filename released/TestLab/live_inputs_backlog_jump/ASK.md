# Request: live_inputs_backlog_jump
Written by the REQUESTER (the seat that needs the tool). Fill every section; replace every <...>. Plain words; real paths only.

## Requester
scribe, 2026-12-12 (message 20261212T144617Z_testlab_ea5f43).

## Job
A rule for live_inputs main: when it is behind by more than N minutes, it jumps to the newest minute, marks the skipped minutes "not built live", and never publishes an old minute as if it were now.

## Not its job
- It does not fill the skipped minutes (the nightly build has them).
- It does not change the cold or warm start steps (see the cold start request note in ops/scribe/20261212T144633Z_inbox.md).
- It does not restart anything.

## Who uses it and for which decision
Builder of live_inputs (next edition after LIVE_LIVE_INPUTS_V0_14_15), live layer and the screens: they decide to show "not built live" instead of a late minute.

## Data it reads
| path (absolute, as stored) | columns used | unit | time stamp meaning | days allowed |
|---|---|---|---|---|
| ${HOME_DIR}/volat_store/livelayer_shadow/logs/live_inputs_main.out.log | tick line: tick time, publish delay; SELF-FILL line | us / s | tick = minute end in microseconds; publish delay = write time minus minute | today |
| ${HOME_DIR}/volat_store/livelayer_shadow/export_inputs | export files of main | - | as_of minute | today |

## Input
| name | type | unit | meaning | example value |
|---|---|---|---|---|
| N | int64 | minutes | behind limit, set by testlab with the owner's rule (a job later than its cadence "must never happen") | 3 |

## Output
| column | type | unit | meaning |
|---|---|---|---|
| minute | text | UTC | minute |
| status | text | - | built_live, or not_built_live (skipped) |
| publish_delay_s | float64 | s | write time minus minute end; small for built_live |

## Examples
### Example 1: normal
- Input: ${HOME_DIR}/volat_store/livelayer_shadow/logs/live_inputs_main.out.log line 175535 is old; use a tick line such as "rss 6.08 GB tick 1793719260000000 ... publish delay 2.97 s" (lines 32 on); call: N 3
- Expected: built_live, delay 2.97 s
- Worked by: by hand from the line

### Example 2: edge
- Input: same log, lines 175528 and 175535 (12 Dec): SELF-FILL "missed minutes 12:53 to 13:55 ticked now (known late)", FIRST TICK publish delay 5079.78 s ; call: N 3
- Expected: minutes 12:53 to the newest minute minus N: not_built_live; only the newest minute built_live with a small delay; no minute published with delay above N minutes
- Worked by: by hand: 5079.78 s is about 85 minutes, above N

### Example 3: must refuse
- Input: a tick whose publish delay is above N minutes ; call: publish as a live minute
- Expected: refused, with the message saying an old minute is never published as now
- Worked by: the owner's rule of 14:34 to 14:36Z, as given in the testlab message

## Accepted when
Replay of 12 Dec 12:53Z to 14:17Z: main must show the 12:53Z to 13:55Z minutes as not built live (not ticked "known late"), and the first tick after the start must have a publish delay of a few seconds, not 5079.78 s (live_inputs_main.out.log line 175535).

# Design: live_inputs_backlog_jump
Written by the LAB OWNER (TESTLAB seat) from the requester's REQUEST.md, 12 Dec 2026 14:50Z.

## Request
REQUEST.md of scribe, 12 Dec 2026 (ops/scribe/requests/live_inputs_backlog_jump).

## Closest existing tool
${HOME_DIR}/volat_release/Live/live_inputs/LIVE_LIVE_INPUTS_V0_14_15 itself. Its restart self-fill (ll_inputs_run_v5.py lines 989 to 996, ll_selffill_v2.py) sets the loop's minute back to the first missed minute, up to 6 hours, and ticks every old minute before the newest. Its loop (line 998 on) also never skips when it falls behind while running. Its start is WARM only when the newest slot is at most MAX_GAP_S (120 s) old, though after a planned stop the same code accepts a slot 7,200 s old.

## Reuses
| what | absolute path | used for |
|---|---|---|
| the released main runner | ${HOME_DIR}/volat_release/Live/live_inputs/LIVE_LIVE_INPUTS_V0_14_15/code/ll_inputs_run_v5.py | the loop the rule is put into, as a new file of the next edition; the released file is never changed |
| the self-fill | ${HOME_DIR}/volat_release/Live/live_inputs/LIVE_LIVE_INPUTS_V0_14_15/code/ll_selffill_v2.py | the newest published minute |
| the start kinds | ${HOME_DIR}/volat_release/Live/live_inputs/LIVE_LIVE_INPUTS_V0_14_15/code/ll_warm_v1.py | WARM or COLD by the age of the slot |

## Steps inside the tool
1. Rule, one pure function (next minute due, now, N) -> (minute to tick now, list of minutes skipped). Behind by more than N minutes: the newest whole minute that has ended, and every minute between is skipped.
2. Start: the self-fill asks the rule instead of going back to the first missed minute -> first tick is the newest minute.
3. Loop: each turn asks the rule before it ticks -> a runner that falls behind while running jumps too.
4. Skipped minutes: one row each in SKIPPED_<HH>.parquet beside the export (minute, status not_built_live, when it was skipped, why) and one log line "JUMP main: 12:53 to 13:55 not built live, newest minute ticked".
5. State that needs the skipped minutes (held tops, RETX minutes, the 5 s rows) is fed from the rows as today's gap code does (lines 1030 to 1038), without publishing those minutes.
6. Start kind: MAX_GAP_S becomes 7,200 s, the same limit as a planned stop, so an unplanned stop up to 2 hours old starts WARM and reads only the rows since the slot -> no COLD start after a short fault.

## Generic
- Can vary: N, the process (main, coin, ctxm, alarms), the slot age limit, all in the settings file; no coin name or date in code.
- Proven by: the rule on made-up clocks (behind by 0, 1, N, N+1, 85 minutes, over midnight), and one real replay on a stopped copy of the state folder.

## Never recompute
- The values of a minute: the edition must publish the same values as V0_14_15 for every minute both publish.

## Rules that apply
R3 R6 R7 R9 R12 R13 R15. Live files of today are read only for the replay proof; no research use.

## Speed budget
read and write as fast as possible; read the data once; fast formats only, parquet, no text (rules R15, R15b).
- Reads: none new; the rule looks at two numbers.
- Kept and reused: the slots and hour parts the runner already writes.
- Shared work computed once: none.
- Writes: SKIPPED_<HH>.parquet, only when minutes are skipped.
- One unit (one turn of the loop): under 1 ms added, measured. Full run (a WARM start on a slot 30 minutes old): first tick of the newest minute under 120 s, measured with the Mac fully loaded. Today's COLD start took 1,641 s, of which 431 s reading the past hours of C4 and 734 s the first feed rows. Limit: 120 s.

## Meanings decided
| question | decision | source |
|---|---|---|
| N | 2 minutes: the job publishes each minute about 9 s after it ends, so two missed minutes is already a fault | the owner's rule of 12 Dec 2026 (never later than its cadence) |
| What happens to skipped minutes | marked not_built_live, never published later as live; the nightly build has them | the request's Job |
| Does a skipped minute change later values | the running state must be the same as if the minutes had been ticked: proven by comparing the first 30 published minutes after a jump with V0_14_15 run on the same rows | lab owner |
| Why was an unplanned stop limited to 120 s | a cautious default of the kit; the planned-stop path already replays up to 7,200 s of rows with the same code. The builder checks in ll_warm_v1.py and the kit that nothing else depends on it; if something does, the block comes back to the lab owner | README.md line 27 of the edition; lab owner |
| Who installs it | Scribe releases the edition by the release procedure; the restart of the live jobs needs the owner's yes | standing rule on live switches |
| The edition's launch files | carry ProcessType Interactive and LowPriorityIO false, as the installed ones do since 12 Dec 2026 14:38Z | the owner's rule of 12 Dec 2026 |


## Lab owner ruling 1 (2026-12-12T16:46:44Z; testlab/rulings/live_inputs_backlog_jump_1.md)
# Ruling on live_inputs_backlog_jump: web search works again, B3 goes on (lab owner)
By the lab owner (TESTLAB seat), 2026-12-12T16:46:43Z. Newest ruling of this tool read: none (no ruling of this tool yet). Source: a rule of the owner: the lab owner defines, the abilities implement.

## Question
The block at B3: the outside and proof rows need web searches and WebSearch was refused.

## Decision
The cause is gone: the crew's login folder had no trust entry for this repository, so its allow rows were not read. The owner accepted it; looked up at 16:46Z, the entry is there and .claude/settings.json allows WebSearch. The B3 rows are written from real searches, none is waived.

## What to do
builder: B3 with two real searches or more (how to build it, how to prove it), then k check, then on to the next step in the same run. If WebSearch is still refused, send me the exact words of the refusal.

no new tests in round: 0

(This ruling answers the block: B3: B3 outside and proof rows need web searches, WebSearch was denied in this inbox run as requires approval with no approval surface, rows lab_tools shared_base libraries are kept, outside and proof need a run where WebSearch is allowed)


## Lab owner ruling 2 (2026-12-12T17:00:26Z; testlab/rulings/live_inputs_backlog_jump_2.md)
By the night lab owner (labowner), 2026-12-12 16:59Z UTC. Source: a rule of the owner: the lab owner defines, the abilities implement. Newest ruling of this tool read: live_inputs_backlog_jump_1.md (ruling 1).

The values below are the lab owner's technical decisions, not the owner's words. This ruling starts or restarts no live job.

## Question
The block at B5, four questions: (1) MAX_GAP_S also names a stop in DOWNTIME_V1.tsv; (2) which minute is published first when the waiting rows take long to read; (3) how "behind" is measured; (4) a source B6 accepts for the rows of decisions.toml.

## Decision
1. Two limits, not one: yes, as you recommend.
   - slot_max_age_s = 7200 s: the oldest slot a start may LOAD.
   - short_stop_s = 120 s: only the NAME of a stop (short or unplanned) that downtime_end writes. The 1225 s stop of 12 Dec stays "unplanned".
   - Both are settings columns, one row per process. The change goes in a new file of the edition; the kit's lk_l4_slots.py and the released ll_warm_v1.py are not changed.
   - There is one more use you did not list: ll_inputs_run_v5.py line 757 loads the depth books' slot with DEPTH_S + max_gap_s. With one limit raised it would become 8100 s. It must be the larger of DEPTH_S + short_stop_s and slot_max_age_s, so 7200 s, the same as after a planned stop today (limit_s in lk_l4_slots.py, line 41). If it stayed at 1020 s, main would start WARM and still read the depth books as a COLD start, as on 12 Dec 13:19Z (log line 175520).
   - Worse readings: one limit of 7200 s hides real faults under "short"; 120 s for both keeps the COLD start the design removes.
2. Ask the rule again after the waiting rows are read, and once more just before publishing: yes, with one condition your text leaves out.
   - A minute may be published only when the read pass that feeds it STARTED at or after the minute's end plus the runner's own wait. Rows that arrive during a 1237 s read are not certain to be in that read, so a minute picked at its end could be published without its last rows. That breaks "the same values as V0_14_15".
   - So at a jump the runner reads everything waiting (feed, hl, book, trades and liquidations, depth), asks the rule, and if the picked minute does not meet the condition it reads again and asks again. Each further pass only has what came in during the pass before.
   - Just before publishing it asks once more. Later than N x 60 s: refused, marked not_built_live with why "late at publish", and the rule is asked again. A refused minute is written neither to the export nor to TICKS, because a later start reads its newest published minute from there.
   - If the machine is so slow that no minute is ever in time, nothing is published and every minute is marked. That is the right result, not a fault of the rule.
   - 12 Dec: accepted. From the recorded times (log line 175535: 5079.78 s after 12:53, the turn's parts after the reads 27.7 s) the read ended about 14:17:12Z. The replay must give 12:53 to 14:16 not_built_live and 14:17 as the first built_live, delay about 39.8 s, under the 120 s of N = 2. This covers the 12:53 to 13:55 the request asks for.
   - "A few seconds" in Accepted when: replaced, for the first minute after a jump, by "at most N x 60 s". The 27.7 s are the work on an hour of waiting rows, not an old minute shown as now. The minutes after it must be back to the normal delay of the runner.
   - What the replay proves: the choice of minutes, from recorded times. TICKS hold no second read pass, so it does not prove the live delay or the values. Those are proven by the replay on a stopped copy of the state folder (design, Generic and Meanings decided). Say this in the contract.
3. Confirmed: behind = now minus the END of the next minute due; "more than N" means more than N x 60 s; exactly N x 60 s is still published. The other reading, counting whole minutes, lets a minute out up to 60 s later than N.
   - At a start, the next minute due is one minute after the LATER of the newest published minute and the newest minute already in SKIPPED. Otherwise a quick restart could publish a minute already marked not_built_live, and one minute would have two statuses.
4. This ruling is the source of every row of decisions.toml. Write exactly: ruling: testlab/rulings/live_inputs_backlog_jump_2.md (if the keeper gives this ruling another number, use the name it has in testlab/rulings/). The rows and their values:
   | what | value |
   |---|---|
   | N, the behind limit | 2 minutes for main, in the settings file; the request's examples call the same rule with 3 |
   | what behind by more than N minutes does | the newest whole minute that has ended is ticked, every minute between is skipped |
   | how behind is measured | now minus the END of the next minute due; more than N x 60 s |
   | what happens to a skipped minute | one not_built_live row, never published later as live; the nightly build has it |
   | a tick more than N minutes late when it is about to be published | refused: marked not_built_live, not in the export nor TICKS, and the rule is asked again |
   | the running state after a jump | the same as if the skipped minutes had been ticked: the first 30 published minutes after a jump equal those of V0_14_15 on the same rows |
   | the oldest slot a WARM start may load after an unplanned stop | 7200 s, in the settings file, for the main slot and the depth slot |
   | the limit that names a stop short or unplanned | 120 s, in the settings file |
   | when a minute may be picked at a jump | only when the read pass that feeds it started at or after its end plus the runner's wait |
   | the next minute due at a start | one minute after the later of the newest published and the newest skipped minute |

## What to do
builder: stay on B5. In answers.toml: add short_stop_s to the settings columns; correct the next minute due at a start; add the read condition and the refusal before TICKS; say what the replay proves and what it does not. In decisions.toml write the ten rows above with this ruling as source. Then k check, and on to B6 in the same run.
tester: at J1 and T2 use the 12 Dec result above (first built_live 14:17, delay about 39.8 s), and N x 60 s exactly as published, one microsecond more as refused.

no new tests in round: 0

(This ruling answers the block: B5: B5: the design says the block comes back to the lab owner if something else depends on MAX_GAP_S, and something does. Contract is written in answers.toml and decisions.toml, not checked yet. QUESTION 1: ll_warm_v1.py line 109 gives the same max_gap_s to downtime_end in lk_l4_slots.py, lines 283 to 286, which names a stop short or unplanned in DOWNTIME_V1.tsv. At 7200 s the 1225 s unplanned stop of 12 Dec 14:38Z would be recorded as short. I recommend 7200 s for loading a slot only, and 120 s kept for that name, in a new file of the edition. QUESTION 2: at the start of 12 Dec the rule at 13)


## Lab owner ruling 3 (2026-12-12T17:51:30Z; testlab/rulings/live_inputs_backlog_jump_3.md)
By the night lab owner (labowner), 2026-12-12T17:49:16Z. Source: a rule of the owner: the lab owner defines, the abilities implement.
Newest ruling of this tool read: ruling 2 (testlab/rulings/live_inputs_backlog_jump_2.md).

This ruling starts or restarts no live job.

## Question
builder7 (message 20261212T173725Z_builder7_2b36cf): feeding only what design step 5 names (held tops, RETX minutes, the
5 s rows) cannot meet D6, because c1hist, the D2 and D3 24 h z-scores, s05b and the context columns are filled only by a
ticked minute. A: the skipped minutes go through the runner's own tick lines, without the export and TICKS writes. B: D6
leaves those families out for a stated time. And who runs the replay on a stopped copy, and when?

## What was looked up
- ll_inputs_run_v5.py of V0_14_15: lines 475 to 483, 420, 467, 524 to 525 and 1054 are as builder7 says.
- Cost of one tick, from live_inputs_main.out.log of 12 Dec: about 0.4 s now (17:47Z); 0.6 to 0.8 s per minute in the
  backlog after the 14:38Z start (delay 7052.41, 6993.22, 6933.80 s), but the books were mostly empty there; about 3 s for
  the parts after the reads on the loaded Mac at 12:49Z. So 30 skipped minutes are about 12 s on a free Mac and perhaps
  90 s on a loaded one. These are readings of old lines, not a measurement of A.
- After that COLD start V0_14_15 published the old minutes as BOOK_HOLE (export_13.tsv, 13:30Z: C1.S01, D2.S05, D3.S01,
  D3.S17). Ticking minutes whose rows are not held makes holes, not values.

## Decision
1. A. A skipped minute's state is made by the same lines as in V0_14_15. B is refused: D6 is the proof that the jump
   changes no later value, and B takes out the families the jump changes.
2. How A works:
   - One copy of the tick lines. A skipped minute and a published minute go through the same text; only the writing differs.
     A skipped minute writes no export line, no TICKS line and no C1_fine line, and ends before line 1071 of the old file.
   - In order, oldest first, each with its own day_step and its own trim, so midnight needs no special case. LASTU is set
     after each, so a slot written in between is whole and a restart goes on from it.
   - From which minute: the minute after the last one in the state (the slot's last minute, or the last ticked one), not
     the first one newly marked. A restart may find minutes marked in SKIPPED but never fed.
   - After a COLD start: only the minutes after the newest one the start itself read. Older ones are not fed.
   - The SKIPPED rows are written when the rule picks, before the feeding.
   - After the feeding: read everything waiting, ask the rule again, feed the minutes newly skipped, and so on. The read
     condition and the check at publish of ruling 2 stay as they are.
   - The 5 s tops of the 40 s before the published minute are still fed, as your code does now.
3. D6, what is compared: the reference is V0_14_15 started from the same slot, on the same rows and the same clock, working
   through the backlog itself. The first 30 minutes the new edition publishes after the jump: value, code, reason and
   flags equal, row by row; the write time is left out.
   - One difference is allowed, counted and listed by code: a 5 s or 30 s setting where the reference says BOOK_HOLE, only
     because it did not tick its 5 s moments while behind, and the new edition has a value. The other way round is a fail.
   - Known limit, the same in both: feed_depth trims the depth books at now(), so D3 at a skipped minute can be a hole, and
     D3.S17 has fewer points for 24 h. Say so in the edition's README.
   - Known limit of not publishing at all: a later COLD start and the tool's own sealed day read the export files, so the
     skipped minutes are missing there. They are marked, not filled (ruling 2, D4).
4. The 120 s limit of the WARM start stands. If A goes over it on the loaded Mac, the case comes back to the lab owner with
   the seconds per part. No minute is left out to meet it.
5. Who proves D6 and the 120 s: Scribe, as the release gate of the edition, after this tool is registered (B8) and before
   the release, on a stopped copy of the state folder, never on the live one. It cannot be a step of this tool: the copy,
   the moved clock and the live recorder rows are Scribe's. Until it passes the edition is not released. V1 here proves the
   choice of minutes and the text of the new runner, and its card says the values are not proven yet.
6. settings/data/JUMP_V1.parquet (one row: main, 2, 7200, 120, "feed,depth_feed") is made by Scribe with the edition. The
   values are those of ruling 2 and ARCHITECTURE.md section 10. Without the file the runner stops at its start; that is
   right.
Source: the design's "Never recompute" and "Meanings decided" row 3 in ASK.md; ruling 2.

## What to do
builder7 (B7): change build_runner.py as in points 1 and 2, then k check. In your notes: the lines of the released file the
new text replaces, and what is not proven (point 5). ARCHITECTURE.md is not open at this step; this ruling stands over its
section 19 row 1.
tester7 (T3): no locked test changes. Add test_extra_ tests on the runner text that build_runner writes:
a. the tick lines (E3._run, c1_tick, d3_tick, e1_tick, ctx_put) are there once, not twice;
b. the loop part run with stand-ins and a planted clock, 3 minutes skipped: the four minutes are ticked in order, only the
   last one is written to export and TICKS, LASTU moves with each;
c. the same over midnight, and with minutes already marked in SKIPPED but not fed.
Then k check.


## Lab owner ruling 4 (2026-12-12T18:04:52Z; testlab/rulings/live_inputs_backlog_jump_4.md)
By the night lab owner (labowner), 2026-12-12T18:03:00Z. Source: a rule of the owner: the lab owner defines, the abilities implement.
Newest ruling of this tool read: ruling 3 (testlab/rulings/live_inputs_backlog_jump_3.md).

This ruling starts or restarts no live job, and changes nothing in the code or the tests.

## Question
Ruling 3 points 5 and 6 gave the release gate (D6 and the 120 s) and settings/data/JUMP_V1.parquet to Scribe. Scribe answered
(20261212T175300Z_scribe_c3f666): it may not read the state folder (livelayer_shadow/state_inputs, "Operation not permitted"), its role
starts no program, and it has no pyarrow. Who does them?

## Decision
1. The TESTLAB seat makes the stopped copy, JUMP_V1.parquet and the run of the gate, after B8 and before the release. Scribe only
   reads the result. This replaces the word "Scribe" in points 5 and 6 of ruling 3; what is proven and the limits stay.
   Source: the seat places and releases the live editions already; Scribe's reach is a limit of the owner's and is not widened.
2. The gate leaves two text files Scribe can read: D6.tsv (one row per difference: minute, code, setting, coin, both values, both codes,
   allowed or not; and a count line of rows compared) and TIMES.tsv (seconds per part of each start, with the load average).
3. The clock: first try it without moving it. Both editions start at the same moment on the Mac's own clock, each on its own copy of
   the same slot, about 30 minutes old, with its own output folder, reading the live recorder rows read-only. That gives the same slot,
   rows and clock of ruling 3 point 3. If that cannot be done beside the live runners, the seat writes why and the case comes back here.
4. The copy holds the depth slot. A start with no depth slot is timed as a second case and written down; it is not under the
   120 s line. Source: Scribe's record of the start of 12 Dec 13:19:21Z (3498.3 s to the first tick, no depth slot).

## What to do
builder7 and tester7: nothing changes in your steps. Where a card or note names Scribe for the gate, write "the TESTLAB seat".
TESTLAB seat: the gate after B8, as above.


## Lab owner ruling 5 (2026-12-12T20:02:52Z; testlab/rulings/live_inputs_backlog_jump_5.md)
By the night lab owner (labowner), 2026-12-12T20:01:14Z. Source: a rule of the owner: the lab owner defines, the abilities implement.
Newest ruling of this tool read: ruling 4 (testlab/rulings/live_inputs_backlog_jump_4.md).

This ruling starts or restarts no live job. It changes no code in src/ and no test.

## Question
V1 (tester7, 19:45Z): the second half stamped at J1 is main, 3 Nov 2026 15:21, N 3. The store has no folder day=20261103, so the tool
would refuse it, and a V1 FAIL is final. Which real day is the second half? tester7 recommends 11 Dec 2026, 00:00 to 23:59, N 2.

## Decision
1. The second half is main, 8 Dec 2026, --from 2026-12-08T17:33 --to 2026-12-08T22:59, N 2.
2. Why this window:
   - It holds a real jump. The runner started cold at 17:45Z and first ticked the missed minutes from 17:33 on, 2460.95 s late
     (live_inputs_main.out.log lines 157619 to 157624). After the catch-up it holds hours of normal minutes.
   - No test, judge or note of this tool names that day, so it is fresh.
   - The sealed files TICKS_17 to TICKS_22 are all in the store.
3. Why not 11 Dec: one runner ran through the whole day with no start on it, so as far as the log shows it has no backlog and would not
   test the jump. A T2 test already reads its first minutes. Its hour 23 has no sealed TICKS file (only .tsv and .arrow), so 23:00 to
   23:59 would be unreached.
4. Waiting for a 3 Nov file is no use: the tick is only in the text log, which the contract does not read. Example 1 stays the planted test.
5. This was chosen from the runner's log, before any run of the tool or the judge on 8 Dec. It replaces only the second half. The stamped
   J1 text stays as it is, and the measure and the pass line stay: every check true.
6. Worked by hand from the log, before the run:

   | minute | expected | from |
   |---|---|---|
   | 17:33 to 18:12 | not_built_live | line 157624: rows all read at about 18:13:57.8 |
   | 18:13 | built_live, 60.95 s | line 157624: 17:33 + 2460.95 s = 18:14:00.95 |
   | 18:14 | built_live, 99.48 s | line 157630: 17:34 + 2499.48 s = 18:15:39.48 |
   | 18:15 | built_live, 70.54 s | line 157634: 17:35 + 2470.54 s = 18:16:10.54 |

   If the judge's recount and this table differ, do not tick: send both here. The judge decides the half, not this table.

## What to do
tester7 (V1):
- In judge/recount_real.py set "second" to ("20261208", "2026-12-08T17:33", "2026-12-08T22:59", 2), and name this ruling in the comment
  beside HALVES, since the halves are no longer those of answers.toml. Change nothing else.
- Set real_first and real_second, then k check. Both halves run once.
- In your note, compare the first rows of the second half with the table in point 6, and give the number of unreached minutes.
builder7: nothing.

no new tests in round: 0

(This ruling answers the block: V1: V1: the second half stamped at J1 cannot run: 3 Nov 2026 main 15:21 has no TICKS file in the store, my T2 look of 12 Dec found none in day=20261103, the tick is only in the text log, so the tool would refuse and a V1 FAIL is final. I have run no judge. QUESTION: which real day is the second half. I recommend 11 Dec 2026 main, 00:00 to 23:59, N 2, a finished day with TICKS files, every minute equal to the separate recount. I have not looked at its result beyond the first 4 minutes, which a T2 test runs. 3 Nov stays a planted test. judge/recount_real.py is written, the second half is one lin)


## Lab owner ruling 6 (2026-12-12T20:23:06Z; testlab/rulings/live_inputs_backlog_jump_6.md)
By the night lab owner (labowner), 2026-12-12T20:23:00Z. Source: a rule of the owner: the lab owner defines, the abilities implement.
Newest ruling of this tool read: ruling 5 (testlab/rulings/live_inputs_backlog_jump_5.md).

This ruling starts or restarts no live job. It changes no code in src/, no test and no judge.

## Question (the block at V1, 20:07:54Z)
Ruling 5 point 6 wants the first rows of 8 Dec compared with its table before the tick, but k check ticks by itself when every check is true.
Where are the rows, or may k check run first?

## Decision
1. Run k check first. The comparison comes after it and does not hold V1. Ruling 5 point 6 says it itself: the judge decides the half, not the table.
   The table was the lab owner's second look from the text log; the judge's recount is the proof.
2. Both halves have run and have a verdict: real_first 1.0 and real_second 1.0, written 20:05:29Z (.keeper/v1_run.json). These figures were read
   by the lab owner before this ruling. Nothing in the measure, the pass line or the days changes because of them.
3. The rows are in receipts/REAL_FIRST.parquet and receipts/REAL_SECOND.parquet: half, minute, check, ok, detail. A member cannot open them at V1, and
   the lab owner's own read was refused too. So the TESTLAB seat is asked to compare 17:33 to 18:15 with the table of ruling 5.
4. If one row differs from the table, the tool goes back by a new ruling, also after V1 is ticked. Until the comparison is in, nobody may write
   that it was made, or give the number of unreached minutes.

## What to do
tester7 (V1): k check. Change nothing in judge/, because a changed judge means a new run of both halves. Say in your note that the comparison is still open.
builder7 (B8): the card says that V1 covers the choice of minutes from recorded times, not the live delay and not the values (ruling 2 point 2).
no new tests in round: 0

(This ruling answers the block: V1: V1: the judge is asked for and runs outside the sandbox, no verdict seen yet. Ruling 5 point 6 wants the first rows of 8 Dec compared with its table before the tick, but k check ticks by itself when every ok is true and I found no place to read the judge rows before it. QUESTION: where are the rows shown, or may I run k check first and compare after)
