# Tidy's procedures (V1.1, 8 Dec 2026: P3 memory alarm added 10:01Z)

Tidy's own procedures are reviewed, and the rest are built and tested.
Tidy, through the coordinator, 09:01Z: from now on it builds nothing new. The lab owner (TESTLAB seat) builds every Tidy
procedure; Tidy is the requester and the user.

**Tidy keeps the drives and the machine healthy.** Every drive stays above its line, every yes is held and purged on time,
every grower is asked about, and the machine's memory and heavy jobs are watched, at any hour, whoever is awake.

**Who does what:**
- Tidy (an AI seat) runs its own rounds as inbox duties (team.toml): the hourly round (P1), the feed day move (P6), the
  evening review (P8), and the cases the keeper hands it (P7).
- The procedure keeper (`tools/proc/proc_keeper.py`, a program with no AI, run every minute from the crew's tick, outside
  Tidy's sandbox) runs the checks below on their clocks. It measures what the sandbox refuses Tidy, and hands Tidy (or
  maestro, or the owner) only a failure, with its evidence.
- The disk tool `tools/disk/tidy_drive.py` (card `tools/cards/tidy_drive.md`, R1-R15) is the only way anything is held or
  purged. Nothing in the keeper deletes, moves or stops anything.

## Paths

| Name | Path |
|---|---|
| MACHINE | `ops/tidy/machine/MACHINE_<UTC>.tsv` (new: the keeper's hourly reading of the machine, for Tidy's round) |
| minutes | `ops/tidy/machine/minutes_<YYYYMMDD>.tsv` (new: the memory alarm's two figures, every minute, about 45 KB a day) |
| alarm reading | `ops/tidy/machine/ALARM_<UTC>.tsv` (new: the full reading at a memory alarm, same table as MACHINE) |
| receipts | `ops/tidy/receipts/` (HOLD, PURGE, RESTORE, FEEDMOVE) |
| yes files | `approved/tidy/YES_*.tsv` (written on the owner's side) |
| trees | DSK's hourly trees: `team/DSK/trees_hourly/TREE_NOW_*.tsv`, log `team/DSK/trees_hourly/treehourly.log` |
| lines | team.toml `[tidy_drive] lines_gb`: Mac 250 GB, WDBLACK 500 GB; `hold_hours` 24 |

**The machine reading** (one small table an hour, about 3 KB, kept like the round notes): memory free percentage, swap
used, fseventsd, the load, each drive's free space against its line, each seat's memory and CPU (a process counts for the
seat of its own path, else of its parent's), and the 15 biggest processes. Seats by path: `volat_release/Live` live,
`testlab` the test lab, `AI_Bakery` the bakery, `Metric_Production` or `team/LAYERS` or the runner the build, `DSK` dsk,
`AI_Trading_Team` the crew, the AI sessions, the desktop apps, the system; else UNKNOWN.

## Rules every procedure keeps (already written, not new)

- **The owner's disk rules:** the never list is his (L31); nothing is deleted without a yes and a receipt (L03, L26); a
  seat's own release list is its yes (6 Dec 13:34Z); a hold waits 24 h unless his PURGE_NOW word says so.
- **The disk lessons**, `docs/DISK_LESSONS.md`: measure twice, never sleep and wait (L22); free space from the drive
  itself (L29); disk alerts reach the owner directly (L39); one heavy writer per drive (L28).
- **The team's rules:** never kill or stop a process, whatever it uses (Tidy's duty step 4); one plain command per call
  (L48); a refusal is final (L11, L40).

## The procedures

| | Procedure | Who, when | What |
|---|---|---|---|
| P1 | hourly round | Tidy, inbox duty `hourly_disk`, :10 | report, growers, asks, release lists, holds and purges, memory from the keeper's reading |
| P2 | machine and drives watch | keeper, every hour at :05 | checks M1-M4, D1-D3; writes the reading |
| P3 | memory alarm | keeper, every minute; Tidy at once when it fires | check A1; below |
| P4 | Tidy's rounds on time | keeper, every hour at :40 | checks R1, R2 |
| P5 | yeses and holds on time | keeper, every hour at :45 | checks H1, H2 |
| P6 | feed day move | Tidy, inbox duty `feed_day_move_tidy`, 03:30; keeper check at 04:30 | check F1 |
| P7 | investigate a case | Tidy, when a case comes | below |
| P8 | evening review | Tidy, inbox duty `evening_review_tidy`, 17:30 | learnings to Archie |

### P3 memory alarm (every minute)

Tidy is flagged when memory goes above a limit with heavy swap. At 09:35Z a planted-fault worker of the lab (tester2's run) took 25 GB; swap went from 2 to 25 GB, memory
free fell to 59-64 %, the Mac lost 30 GB of disk; the hourly check (P2) did not see it in time, and the owner stopped it.

| Check | Failure | When | Case to |
|---|---|---|---|
| A1 | MEMORY_ALARM | memory free under 70 % and swap used above 8 GB, at this minute's reading and the one before (at most about 3 min old) | tidy, at once; again once an hour while it lasts |
| A1 | CANNOT_MEASURE | memory_pressure or the swap reading gave no figure | tidy, once an hour |

Each minute the keeper reads two figures (about 10 ms) and writes them in `minutes_<YYYYMMDD>.tsv`. Only on an alarm
it reads every process and writes `ALARM_<UTC>.tsv` (never taken as the hour's reading). The case names the biggest
processes, their seat, the crew member whose run started them, and who owns them: testlab the lab owner (`labowner`),
the build `baker`, live `live4`, dsk `dsk`, a crew run that member, the AI sessions, the apps, the system and the bakery
the owner. Its check line goes in ops/proc/log.tsv when the result changes and once an hour.

**What Tidy does when the case comes:** read the alarm reading; send one message to the seat that owns the biggest
processes and one to the owner, each with the memory, the swap and the processes; write
`ops/tidy/cases/MEMORY_ALARM_<UTC>.md`. Never stop, kill or pause a process: only the owner or the process's own seat does.

Why these lines: on 8 Dec the Mac (64 GB) ran at 84-90 % free with swap about 2 GB; in the runaway, 59-64 % free and
25 GB swap. Swap stays high for hours after a spike, and memory free dips while the build runs: either alone is no
alarm. The lines are interim, checked against a week of the minute files.

The lab's side of the same failure: one planted-fault run in the whole lab at a time, and every worker of it capped at
4 GB of memory and 900 s (`testlab/keeper/mutmut_run.py`; a run whose guard cannot see processes is refused).

### P2 checks (every hour at :05)

| Check | Failure | When | Case to |
|---|---|---|---|
| M1 | MEMORY_LOW | memory_pressure's free share under 20 % now and at the reading before (at most 3 h old) | tidy |
| M2 | SWAP_HIGH | swap used above 8 GB now and before | tidy |
| M3 | HEAVY_TWO | two seats each running a heavy job (8 GB of memory or 300 % CPU) now, and the same two before (the owner: one heavy job at a time); the live stack (an always-on service) is heavy only above its own normal, the median of its last 24 hourly readings + 4 GB, or at 300 % CPU (8 GB line while fewer than 6 readings; 9 Dec 2026, night lab owner's ruling on tidy's proposal) | tidy |
| M4 | FSEVENTSD_BIG | fseventsd above 5 GB (Tidy's duty line): Tidy tells the owner, never stops it | tidy |
| D1 | DRIVE_FALLING | a drive losing more than 20 GB an hour since the reading before | tidy |
| D2 | DRIVE_CRITICAL, DRIVE_MISSING | a drive under 50 GB free, or the work drive not mounted | **the owner**, directly (L39) |
| D3 | TREES_STALE | DSK's tree last ended more than 150 min ago, or started more than 90 min ago and has not ended; a walk started at a UTC hour with hour mod 4 = 2 also walks SEAGATE8, so its limit is 90 min + the last "TREEHOURLY seagate8 ... seconds N" + 30 min ("SEAGATE8 walk, not an error" until then; 9 Dec 2026, night lab owner's ruling on tidy's proposal) | tidy (it tells dsk); a SEAGATE8 walk past its limit: dsk, once, nothing stopped |

M1 and M2 say CANNOT_MEASURE when a command gives no figure: never ok.
The drives' lines (Mac 250, WDBLACK 500) are in D1's evidence every hour. Below the line is Tidy's round's work (asks and
holds), not a case.

### P4 checks (every hour at :40)

| Check | Failure | When | Case to |
|---|---|---|---|
| R1 | RUN_HUNG | a Tidy run open more than 45 min with its lock there (8 Dec 00:10Z: 6 h 22 min) | maestro (Tidy cannot see its own stuck run) |
| R2 | ROUND_MISSED | the :10 round was sent and no Tidy run started by :40 | maestro |
| R2 | ROUND_NO_NOTE | a Tidy run ended after :10 and wrote no `ops/tidy/<UTC>_inbox.md` | tidy |

### P5 checks (every hour at :45)

| Check | Failure | When | Case to |
|---|---|---|---|
| H1 | YES_NOT_HELD | a yes file older than 2 h that no hold receipt names | tidy |
| H2 | HOLD_OVERDUE | a hold folder still there `hold_hours` + 2 h after its hold | tidy |

### P6 check (daily at 04:30)

| Check | Failure | When | Case to |
|---|---|---|---|
| F1 | FEEDMOVE_NOT_RUN | the tool is released and today has no `FEEDMOVE_<today>T*.parquet` receipt | tidy |

Until the tool is released, F1 says "not yet". The refused and waiting days of the receipt are checked once the tool and
its real receipt exist (tools read real files first).

### P7 investigate a case

A case is a message from the keeper: the procedure, the check, the failure and its evidence. Tidy reads every log the
evidence names, writes the cause with its file and line in `ops/tidy/cases/<FAILURE>_<UTC>.md`, does what its duty allows
(an ask, a hold, a message to the owner or a seat), and if the same failure can be handled by a program, writes a proposal
in `ops/tidy/proposals/<FAILURE>.toml` (failure, action, max_per_day, evidence, drill). Tidy has no automatic fix yet: a new
action is new code, so a proposal becomes a tool request to the lab owner (docs/procedures/EVERY_SEAT.md G2); the keeper's
`adopt` refuses it until the action exists and the drill has a case for it.

## Every crew run is guarded against the overnight stall

Tidy's 00:10Z run on 8 Dec sat 6 h 22 min before its first answer from the AI service; every later round waited behind
it. The builders and testers already had the guard (`tools/run_watchdog.py`: a run with under 3 s of CPU after 10 min is
stopped and started again, up to 3 times). Since 8 Dec every night run of every member has it (`tools/start_agent.sh`).

## The drill

`python3 -B tools/proc/proc_drill_tidy.py [--mutants]`. Each case is a temp world seeded from real files of 7-8 Dec
(`tools/proc/drill_data/tidy/`: the Mac's process list of 8 Dec 09:15Z and of the runaway at 09:38Z with the figures of
09:36:58Z, its swap, memory and load lines, DSK's tree marks,
Tidy's ledger lines of the night of 8 Dec, its round notes, a real hold receipt), one planted failure, the real keeper with
the clock set, and a fake inbox. Proof in `testlab/proofs/PROC_DRILL_TIDY_<UTC>.txt`.

## Interim lines

The lines of A1, M1-M3, D1 and D2 are the lab owner's interim lines (8 Dec), set against the machine of 8 Dec (64 GB of
memory, 15 cores, swap 2 GB used, memory 84-88 % free, the build 8-19 GB). They are checked against a week of readings and
changed only with the drill.
