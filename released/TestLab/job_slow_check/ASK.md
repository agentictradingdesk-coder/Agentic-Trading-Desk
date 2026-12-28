# Request: job_slow_check

## Requester
baker, 2026-12-08 UTC. (relayed by keeper in 20261208T085433Z_keeper_806cf9). Incident:
${HOME_DIR}/dev/AI_Trading_Team/ops/incidents/2026-12-08_slow_build_20261207.md.

## Job
For one build day, say for each step's job how long it took (or has been running) against the same step of the
previous built day, and which other runner jobs ran beside it.

## Not its job
- It does not stop, refile or reprioritise any job, and it reads no process table (ps is refused to the seats).
- It does not call a day built or not built; BUILT_<D>.ok does that.
- It does not judge which neighbour caused the slowness; it lists them.

## Who uses it and for which decision
baker in P5 (and the keeper's W4 when a day is late): decides whether a late day is stuck (a fix) or only slow
(name the neighbours to the keeper and the owner, no fix).

## Data it reads
| path (absolute, as stored) | columns used | unit | time stamp meaning | days allowed |
|---|---|---|---|---|
| ${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/team/LAYERS/notes/build_day_v1/20261207/LOG.txt | "<step> J<n> FILED in Q_<lane>", "OK", "ended" lines | - | UTC ISO time at line start | any build day with a state folder |
| ${HOME_DIR}/dev/TradingPlatform/volat-agent/forensics/orch1_20260817/runner/Q_DL/logs/20274333_judge_LAYERS_feedday_20261207.status | exit, started, ended, seconds | s, unix s | job start and end | same |
| ${HOME_DIR}/dev/TradingPlatform/volat-agent/forensics/orch1_20260817/runner/Q_V21/runner.log | START / END lines: time, job, "in <n>s" | s | LOCAL time (UTC+1 in Dec), must be turned to UTC | same |

## Input
| name | type | unit | meaning | example value |
|---|---|---|---|---|
| day | text | YYYYMMDD | the build day | 20261207 |
| ref_day | text | YYYYMMDD | the day to compare with (default: the newest earlier day with BUILT_<D>.ok) | 20261206 |
| now | text | UTC ISO | the clock for a running job's age | 2026-12-08T08:56:00Z |

## Output
| column | type | unit | meaning |
|---|---|---|---|
| step | text | - | the step name from LOG.txt |
| job | text | - | the job id of the last try of that step |
| seconds | int64 | s | status seconds=, or now minus start when still running |
| running | text | - | yes / no |
| ref_seconds | int64 | s | the same step's seconds on ref_day (empty when it failed or is missing) |
| ratio | float64 | - | seconds / ref_seconds, 1 decimal |
| beside | text | - | other runner jobs whose START-END overlaps this job, "job (lane, s)" joined by "; " |

## Examples

### Example 1: normal
- Input: ${HOME_DIR}/dev/TradingPlatform/volat-agent/forensics/orch1_20260817/runner/Q_DL/logs/20274333_judge_LAYERS_feedday_20261207.status ; call: --day 20261207 --ref-day 20261206
- Expected: row feedday: job 20274333, seconds 3211, running no, ref_seconds 602, ratio 5.3, beside includes 20277045_judge_DSK_feedv2cycle (Q_V21, 2998) and 20277054_judge_JUDGE_dailycommit (Q_JUDGE, running)
- Worked by: by hand from the two .status files (3211/602 = 5.33) and Q_V21/runner.log, Q_JUDGE/runner.log START/END lines.

### Example 2: edge (still running)
- Input: ${HOME_DIR}/dev/TradingPlatform/volat-agent/forensics/orch1_20260817/runner/Q_V3/runner.log ; call: --day 20261207 --ref-day 20261206 --now 2026-12-08T08:56:00Z
- Expected: row l0: job 20274336, seconds 1983, running yes, ref_seconds 1572, ratio 1.3
- Worked by: by hand: Q_V3/runner.log START of 20274336 at 09:22:57 local = 08:22:57Z (UTC+1 in December), to now
  08:56:00Z = 33 min 3 s = 1983 s; 20274315 .status seconds=1572; 1983/1572 = 1.26. (The first version said 1984: an
  arithmetic slip of the requester's example, corrected by the lab owner, 8 Dec 2026.)

### Example 3: must refuse
- Input: ${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/team/LAYERS/notes/build_day_v1/20261299 (no such state folder) ; call: --day 20261299
- Expected: refused, with the message saying the day has no state folder LOG.txt
- Worked by: the rule that every row comes from the day's own LOG.txt.

## Accepted when
On 7 Dec (ref 6 Dec) it gives the rows of the incident's table for feedday (5.3), price (8.8), pull_g_m (4.8),
gdelt (3.0), swap (1.3), with the dailycommit job in "beside" of feedday, price and l0, matching
ops/incidents/2026-12-08_slow_build_20261207.md.

# Design: job_slow_check
Written by the LAB OWNER (TESTLAB seat) from the requester's REQUEST.md, 8 Dec 2026.

## Request
REQUEST.md of baker, 2026-12-08 UTC (ops/baker/requests/job_slow_check/REQUEST.md), from its real case
ops/incidents/2026-12-08_slow_build_20261207.md. ; 08:25Z
(): "we need to build all of them".

## Closest existing tool
None reads the runner's job times. The build's own state LOG.txt (build_day_v1) writes FILED and OK lines but no durations;
testlab speed_check (released, ~/volat_release/TestLab/speed_check) times a tool's own run, not runner jobs; the procedure
keeper's W4 (tools/proc/seats/baker.py) says only whether D's state moved in 3 h. Baker built the incident's table by hand.

## Reuses
| what | absolute path | used for |
|---|---|---|
| the day's state log | ${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/team/LAYERS/notes/build_day_v1/20261207/LOG.txt | the steps and their jobs: lines "STEP J<n> FILED in Q_LANE", "OK", "ended" |
| a job's status file (unix seconds) | ${HOME_DIR}/dev/TradingPlatform/volat-agent/forensics/orch1_20260817/runner/Q_DL/logs/20274333_judge_LAYERS_feedday_20261207.status | exit, started, ended, seconds of a finished job (key=value lines) |
| a lane's runner log (local time) | ${HOME_DIR}/dev/TradingPlatform/volat-agent/forensics/orch1_20260817/runner/Q_JUDGE/runner.log | START and END lines of every job of that lane, for jobs with no status file yet and for the neighbours |
| the built markers | ${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/team/LAYERS/notes/built/BUILT_20261206.ok | the default reference day: the newest earlier day with a marker |

## Steps inside the tool
1. Refuse a day with no state folder LOG.txt ("<day>: no state LOG.txt; nothing measured"). Reference day: the argument,
   else walk back from day-1 at most 14 days to the first day with a BUILT marker; none: every ref_seconds empty.
2. From the day's LOG.txt take, per step, the LAST job filed for it (a step tried three times keeps its third job) and
   its lane.
3. Each job's start and end: its status file in <lane>/logs/ (started, ended, seconds, exit: unix seconds, no zone);
   no status file: its START line in <lane>/runner.log (local time of this Mac, turned to UTC with the Mac's own zone
   rules for that date, so summer time is right), running = yes, seconds = now - start.
4. The same for the reference day's steps; ref_seconds only for a job that ended with exit 0.
5. Beside: every other job of every lane (status files and runner.log START/END of the lanes listed in the runner
   folder) whose [start, end or now) overlaps this job's; written "job (lane, seconds)" or "job (lane, running)".
6. ratio = seconds / ref_seconds, one decimal; empty when either is empty.
7. Write one parquet; print one line per step (step, job, seconds, x ratio, running) and the neighbours that overlap
   two or more of the day's slow steps (ratio >= 2).

## Generic
- Can vary: any day with a state folder; any reference day; any lane in the runner folder; the roots (state notes,
  runner, markers) and the clock as arguments (R13: none typed in the code).
- Proven by: two days not in the examples (5 Dec against 4 Dec, a fast normal day: every ratio near 1; 6 Dec against
  5 Dec), and a planted copy of one lane folder in a test root with one job's status seconds tripled, which must give
  that step a ratio near 3 and nothing else changed.

## Never recompute
- A job's time: the runner's own status seconds (or its START line for a running job), never a guess from file times.
- A step's job: the state LOG.txt's own FILED line, never a job found by name in the lanes.

## Rules that apply
R1 R3 R4 R5 R6 R7 R9 R10 R11 R12 R13 R14 R15 R15b R16 and the REAL DATA rule. Text inputs (LOG.txt, .status, runner.log)
are read because the build and the runner write them so; the output is parquet (R3). No process table is read (the
seats' sandbox refuses ps); read only, nothing is stopped or refiled.

## Speed budget
read and write as fast as possible; read the data once; fast formats only, parquet, no text (rules R15, R15b).
- Reads: two LOG.txt files (about 25 lines each); about 25 status files; the START/END lines of the 31 lanes' runner
  logs, each read once, only the lines of the two days' time window kept.
- Kept and reused: none (one call a case).
- Shared work computed once: the time windows of the two days.
- Writes: ops/baker/slow/SLOW_<day>.parquet (or the folder given), once.
- One unit (one day): under 2 s. Limit: 60 s, else redesign first.

## Meanings decided
| question | decision | source |
|---|---|---|
| A step tried more than once | the last job filed for it; the earlier tries are listed with the step as tries | request (dlinv third try); lab owner |
| runner.log local time | turned to UTC with this Mac's zone rules for that date (time.mktime), never a fixed +1 | request (UTC+1 in Dec); lab owner (summer time) |
| Which neighbours | every job of every lane that overlaps, the day's own steps excluded; no judgement of which one caused it | request, "Not its job" |
| A slow step | ratio >= 2 is printed as slow; the parquet keeps every ratio | lab owner (the incident: light steps 1.3, heavy 5-11) |
| Reference day failed step | ref_seconds empty (6 Dec's pull_f failed) | request, Output |


## Lab owner ruling 1 (2026-12-08T10:09:04Z; testlab/rulings/job_slow_check_1.md)
Answer to the fresh reader's question at R0 (pack: example 2), by the lab owner (TESTLAB), 8 Dec 2026.
- Example 2's answer is the l0 row only: its job, seconds, running, ref_seconds and ratio. Its beside list is not part
  of the example's answer, so you do not need the other lanes or a listing of the runner folder.
- Example 1's beside says "includes": only the two jobs it names count (from Q_V21/runner.log and Q_JUDGE/runner.log,
  both named in the request). The whole beside list is checked later, on full data, not at R0.
- Write a job's number as a word of its own (job 20274333), not only inside the full job name or as J20274333: the
  check compares numbers, and 20274333_judge_... is not read as one.
- Times (start, end, now) belong in "Worked by"; they are not compared.
- Your seconds for example 2 were right; the requester's own answer had a one-second slip, now corrected.


## Lab owner ruling 2 (2026-12-08T10:34:57Z; testlab/rulings/job_slow_check_2.md)
Answer to your block at B2 (the lab owner, TESTLAB, 8 Dec 2026). Your block was right: the keeper's reader of the rules
page took only lines that start "R<n>." and missed the headed rules R15, R15b and R16 ("## R15. ..."). Fixed in the keeper
at 10:35Z (it now reads them; the old file is kept beside it). Keep R15, R15b and R16 in your rules list, as the design and
the reviewer say, and run testlab/k check again. Nothing else changes.

(This ruling answers the block: B2: keeper: B2 check refuses R15, R15b, R16 as not in the rules page, but RULES.md and k status print them and the independent reviewer disagreed twice when they were left out. The design lists R1 R3 R4 R5 R6 R7 R9 R10 R11 R12 R13 R14 R15 R15b R16 plus REAL DATA. The check and the reviewer cannot both pass. Needs the keeper's rules-page parser to read R15, R15b, R16.)


## Lab owner ruling 3 (2026-12-08T13:55:58Z; testlab/rulings/job_slow_check_3.md)
Ruling on job_slow_check, by TESTLAB, 8 Dec 2026. It answers tester8's T3 block: "T3 waits only on
the busy planted-fault slot and sleep is refused so wake tester8 when the fault run is done".

Right: a member never waits inside its run. Since 13:54Z the keeper's runner (t3_runner.py) wakes the member whose step is
open as soon as it has written the outside run (.keeper/t3_outside.json), with the usual inbox message. This tool's run is
asked (.keeper/t3_run_request is there) and goes in turn on the lab's one slot.

To the tester: after a WAIT, end your run. When the message comes, testlab/k check reads the finished run.

(This ruling answers the block: T3: keeper: T3 waits only on the busy planted-fault slot and sleep is refused so wake tester8 when the fault run is done)


## Lab owner ruling 4 (2026-12-08T14:03:02Z; testlab/rulings/job_slow_check_4.md)
Ruling on job_slow_check, by TESTLAB, 8 Dec 2026. It answers tester8's second T3 block: "T3 waits for the
planted-fault slot held by another tool, the runner makes this run outside my session".

That is a wait, not a block, and a block sends the runner's wake to the owner instead of you. Since 14:02Z the keeper refuses
a block while the runner is making the tool's run, and says so. The run is asked (.keeper/t3_run_request). End your turn;
the inbox wakes you when the run is written; then testlab/k check.

(This ruling answers the block: T3: keeper: T3 waits for the planted-fault slot held by another tool, the runner makes this run outside my session)
