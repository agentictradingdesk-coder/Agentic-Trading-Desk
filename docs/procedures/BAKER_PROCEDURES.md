# Baker's procedures (V1.1, 8 Dec 2026)

Why (8 Dec 2026): Baker first. It gets enough freedom to find new failures, fix them, learn from them and improve its own
procedures; every protocol it follows and every job it does is listed first. Baker's keeper may restart a day itself, through
the build's own command.

**Baker owns the daily build.** Every finished UTC day is built, built right, and fixed when it is not, at any hour,
whoever is awake.

**Who does what:**
- The build itself stays a program: the hourly tick `daily_chain_tick_v2.sh` (launchd `com.volat.layers_daily`, minute
  12) and the job runner lanes.
- The procedure keeper (`tools/proc/proc_keeper.py`, a program with no AI, run every minute from the crew's tick) runs
  the procedures below on their clocks. It applies the known fixes and hands Baker (an AI seat, Opus) only what no
  check or fix knows.

## Paths

| Name | Path |
|---|---|
| LAY | `${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/team/LAYERS` |
| RUN | `${HOME_DIR}/dev/TradingPlatform/volat-agent/forensics/orch1_20260817/runner` |
| WL | `${DATA_DRIVE}/judge_scratch/work_LAYERS` |
| FEED | `${HOME_DIR}/dev/TradingPlatform/volat-agent/forensics/_feed_ssd/feed_v2/sealed` |

**Day D** is the UTC day before today. Its build starts after 00:00Z of D+1.

## Rules every procedure keeps (already written, not new)

- **the owner's build rules:**
  - One big build at night; no part-day steps.
  - A layer is built only by the build's own commands, never by hand.
  - The held-back months are never listed or named.
  - Raw data is never deleted.
  - The recorder's day D stays until `BUILT_<D+1>.ok` is there.
- **The 55 build lessons**, `docs/NIGHTLY_LESSONS.md` NB01-NB55:
  - A day is built when its marker shows its parts, never on an exit code (NB02).
  - A restart sets aside BOTH the state folder and the go marker (NB20).
  - A known gap is not an incident (NB08).
- **The team's rules:**
  - Full paths, no `cd`.
  - A twin before any replace.
  - One heavy job at a time.
  - Nothing deleted outside the procedure's own scratch.

## P1 Hourly watch (every hour at minute 25, after the tick)

| Check | Pass when | Failure name |
|---|---|---|
| W1 tick alive | the newest `LAY/notes/daily_chain/tick_<today>.log` line is under 75 min old | TICK_SILENT; TICK_HELD when a tick process has run over 75 min (it holds the lock, so starting it again does nothing) |
| W2 runners alive | every lane in `ops/runner_keeper/LANES.txt` has a `runner.heartbeat` under 300 s old, or a stop file | RUNNERS_DOWN |
| W3 week rosters (after 02:00Z) | the tick's last `roster:` line for today says DONE | ROSTER_MISSING |
| W4 day D moving (after 01:00Z, until D is built) | a go marker or a supervisor job for D exists, and D's state `LOG.txt` changed in the last 3 h, or D is built | DAY_STALLED |
| W5 no half restart | no `GO_<D>.txt` is left beside a set-aside D state with no new state (NB20) | GO_LEFT_AFTER_ASIDE |
| W6 recorder's day sealed (after 00:40Z) | `FEED/day=<D>` has the `SEALED_` .ok of hour 23 | RECORDER_HOUR_23; CANNOT_READ when the keeper may not look there (never called missing) |

## P2 Day built (every hour from 06:00Z until D is built; late after 10:00Z)

| Check | Pass when | Failure name |
|---|---|---|
| B1 marker | `LAY/notes/built/BUILT_<D>.ok`, first line "<n> parts, every one with its index.json"; before 10:00Z a day not built yet is "not yet" (W4 watches it moving) | DAY_LATE (after 10:00Z): a case for Baker **every hour** until D is built, with what the build waits on (the state's last line, the supervisor in a lane, the jobs STATE.json still waits for) |
| B2 swap | D's swap job log says READERS SAME AS PLANNED, FIRE LISTS SAME AS PLANNED and "== END rc=0" | SWAP_NOT_CLEAN |
| B3 failed state | no `build_day_v1/<D>/STATE.json` with a failed final, and no aside without a rebuilt state | DAY_FAILED |
| B4 holes | `LAY/notes/holes/FILED_<D>.txt` | HOLES_MISSING |
| B5 HL and news days | the tick's newest `hl <D>` and `intel <D>` lines (last 3 tick logs) say DONE; before 08:00Z, or while an HL job for the day is in a queue's IN or RUN, or the hl line is older than the build, or intel `waits until` a time not yet passed, it is WAIT (logged ok, "WAIT, not a case") | HL_OR_INTEL_MISSING (only when no job, no wait, no DONE) |

**A late day is Baker's to finish, every hour.** On 8 Dec the 7 Dec day was late. Baker got one DAY_LATE case at 10:30Z, answered
"late, not failed, nothing to do", and was not asked again for 6 hours. Meanwhile the supervisor stopped at its time budget
at 11:19Z ("RESUME LATER") with every part made by 11:24Z, and waited for the 12:12Z tick. The lab owner ran the tick at
11:54Z: the marker came at 11:54:27Z. So now:
- DAY_LATE comes every hour while D is not built. "Late, not failed, nothing to do" is not an answer: Baker names what the
  build waits on and starts it with the build's own commands, or writes `ops/baker/proposals/DAY_LATE_<UTC>.toml` so the
  keeper does it. When a step takes more than twice its usual time, Baker sends the lab owner one message.
- P9 resumes a supervisor that stopped at its budget, without waiting for the hourly tick.

## P9 Resume a build waiting for the tick (every minute; its log line once an hour unless the result changes)

| Check | Pass when | Failure name |
|---|---|---|
| W7 resume | D is built; or D's supervisor is in a lane; or the last line of D's `LOG.txt` is not "RESUME LATER"; or that line is under 5 min old | RESUME_WAITING |

Fix: RESUME_WAITING -> run_tick_once (6 a day): the tick files the supervisor again and writes the marker when every
part is made. Drill cases C25-C27 in `tools/proc/proc_drill.py` (proof `testlab/proofs/PROC_DRILL_20261208T122142Z.txt`,
77 of 77; planted faults 20 of 20 caught, `testlab/proofs/PROC_DRILL_MUTANTS_20261208T121900Z.txt`).

## P3 Day built right (daily at 09:30Z, once D is built)

- Q1: the midnight-gap list for D is run (`known_midnight_gaps_v1.py`; nothing has run it since 26 Nov). Each gap is
  either on the known-gaps list or an incident.
- Q2: D's part sizes and row counts against the 7 days before. A part off by more than its usual spread is named. D is
  read only through its own reader, never by listing the lab days.
- Q3: a Tally recount of a sample of D's numbers against the raw data.
- Needs a new tool (Q2 and Q3): filed under G2.

## P4 Known fixes (run by the keeper; each at most `max_per_day` times per failure and day D, then a case: P5)

The playbook is the `[[fix]]` rows of `tools/proc/procedures/baker.toml`; the fixes are in `tools/proc/seats/baker.py`.

| Failure | Fix | What it does |
|---|---|---|
| DAY_FAILED | restart_day (2 a day) | **restart D** (the owner's yes 07:46Z): sets aside `build_day_v1/<D>` and `daily_go_v3/GO_<D>.txt` as `*.aside_BAKER_<failure>_<UTC>` (NB20); the next tick files a new go. Refused while D's job is in any lane, or when D is built |
| DAY_STALLED | unstick_day (2) | no go marker and no job: runs the tick once (it files the go); a state quiet for 3 h with no job: restart_day |
| GO_LEFT_AFTER_ASIDE | set_go_aside (2) | sets the go marker aside too |
| TICK_SILENT, ROSTER_MISSING | run_tick_once (2) | starts the build's own tick once, detached (log in `ops/proc/fix_logs/`); a tick already running is left to finish |
| RUNNERS_DOWN | check_runner_keeper (2) | done when Maestro's runner keeper (launchd `com.volat.runner_keeper`, every 120 s) is loaded: it restarts the lanes; not loaded: a case |
| HOLES_MISSING | file_holes (2) | the tick's own late filer, `file_holes_v1.py --day <D>`, detached |
| RESUME_WAITING | run_tick_once (6) | P9: the supervisor stopped at its budget ("RESUME LATER") over 5 min ago and is in no lane: the tick files it again now |
| LEFTOVERS | ask_tidy (1) | G1: one ask to Tidy with the list |

No fix, so a case to Baker at once: TICK_HELD (with the pid, its age, the last tick line and what it waits on), SWAP_NOT_CLEAN, RECORDER_HOUR_23, DAY_LATE, HL_OR_INTEL_MISSING, CHECK_BROKE (a check
that crashed), CANNOT_READ (the keeper's process may not read the swap log or the recorder's folder: not judged). A case goes once per failure and day, again after 6 h if it still fails; DAY_LATE again every hour.

## P5 Investigate an unknown failure (Baker, Opus)

A failure with no fix, or a fix that did not clear it twice, becomes one case for Baker, with the evidence.

Baker:
1. Reads every log the build writes: tick logs, launchd logs of the tick, lane runner logs, job status files, state
   `LOG.txt`.
2. Writes the cause with the file and line that show it.
3. Tries a fix in a copy (a test root), never on the live build first.
4. Writes a proposal in `ops/baker/proposals/<failure>.toml`: the check, the fix command, and a drill case that replays
   the failure on a copy.

The flow guard opens a lab owner case for each new proposal (S11). The lab owner writes its drill case in
`tools/proc/proc_drill.py`, then runs `python3 -B tools/proc/proc_keeper.py adopt baker <proposal>`, which refuses an action
that is not one of the fixes above, a failure that already has a row, a failure no drill case names, and any row with which
the whole drill fails; adopted, the row is appended (twin kept) and `<proposal>.ADOPTED.txt` is written. A fix that needs new
code is a tool request (G2).

## P6 Repair old data (one item at a time)

The data-gap list taken over from LAYERS:
1. HL book merge: held for STRATEGY.
2. ZEC positions, late days: the job was run in a test root; compare, then swap the parts.
3. ZEC flow, Sep-Oct 2025.
4. SOL book tick rule: waits for the owner since 6 Dec.
5. Context hours: a tool change.

Each item:
1. Baker writes a plan.
2. The build's own jobs run it in a test root.
3. The parts are compared field by field (NB44).
4. The swap goes through the build's command.

A merge into STRATEGY's table waits for STRATEGY.

The list lives in `ops/baker/repairs.toml` (Baker's; seeded 8 Dec from LAYERS' `NOW_LAYERS.md` lines 17-22). Each item has a
step (queued, held, plan, test_run, compared, swapped, done), the file that shows its step (evidence), when it last moved
(updated), what comes next, and for a held item who it waits on and their words. Baker changes the item after each step.

The keeper runs P6 every day at 10:15Z:
| Check | Pass when | Failure name |
|---|---|---|
| R1 the list | it reads, and every item has its fields and a known step | REPAIRS_BROKEN |
| R2 one at a time | at most one item in plan, test_run, compared or swapped | REPAIR_TOO_MANY |
| R3 proof of the step | the evidence file of every item at work or done is there | REPAIR_NO_EVIDENCE |
| R4 moving | no item at work has gone 3 days without a step | REPAIR_STALLED |
| R5 waiting | no held item has waited 7 days (Baker raises it again in the morning file) | REPAIR_HELD_LONG |

None has a fix: each is a case to Baker. Item 2's next step (the swap of 55 days' X1.POSX parts: 55 of 55 built, 0 values
changed, 0 emptied, only ZEC S13 and S14 filled) needs a build command that swaps an old day's part; none exists, so Baker's
plan and a tool request (P7) come first.

## P7 Change a build tool

Through the release skill (volat-release) and the test lab's procedure (`testlab/PROCEDURE_TOOL_V1.md`): Baker writes the
request, the lab owner writes the design, the abilities build and test. The 8 build tools are daily_chain, downloads,
feed_day, hl_download, roster, layer0, pct and x1_chains.

## P8 Learn (every evening, 17:25Z: Baker's evening review duty, step 4)

1. Every FIX and CASE line of the day in `ops/proc/log.tsv` becomes one learning with how it ended and, when the same fix
   would clear it again, one proposal for the playbook (P5).
2. The learnings go to Archie, who keeps `docs/NIGHTLY_LESSONS.md`.

## G1, G2: the two procedures every seat has

See `docs/procedures/EVERY_SEAT.md`. Baker's G1 is a keeper procedure, every Sunday at 06:45Z: set-aside states and go
markers of its own fixes older than 14 days and fix logs older than 30 days go to Tidy as one ask (Baker deletes nothing).

## How it runs and how it is proven

- The crew's minute tick (`tools/inbox.py`, launchd `com.tradinglab.inbox`) runs `tools/proc/proc_keeper.py tick`: P1 at
  minute 25 of every hour, P2 at minute 30 from 06:00Z until D is built, P6 every day at 10:15Z, G1 on Sundays. Every check, fix and case is a line in
  `ops/proc/log.tsv`.
- `proc_keeper.py check baker P1` runs the checks only (nothing written); `proc_keeper.py status` shows the last result of each.
- The drill, `python3 -B tools/proc/proc_drill.py --mutants`, replays on throw-away copies of the build's folders (seeded
  from the real 6 Dec build files and the real 7-8 Dec tick logs) the real failures: the 7 Dec night (runners dead, tick
  silent, no go), a failed state, a half restart (NB20), missing holes and rosters, an unclean swap, a missing hour 23, a
  restart under a running job, a fix that runs out, a gone supervisor, a healthy and a slow day, the clock, a broken check,
  adoption, clean-up, a held tick, an unreadable recorder folder, and the repair list (Baker's real list, two items at work,
  a missing step file, a stalled and a long-held item, a broken list) (the last two found by Baker's first practice, 8 Dec); then breaks the keeper on purpose once per planted bug and checks the drill catches each. Proofs:
  `testlab/proofs/PROC_DRILL_<UTC>.txt`.
