# Card: conductor.py

- level: B

## Purpose
Starts the crew's scheduled work (book chapter 9) once per scheduled slot, after launchd starts it between two
heartbeats, and stops on any state it does not know. A fault runs a job twice (two desk turns on one study, two
autopsies of one run), runs it on a list nobody made (an empty answer read as "everything"), starts agents the owner
has not budgeted for, or runs on through a broken setting, a dead run's lock or a clock gone backwards.

## Requirements
- R1: The tool shall start each job at most once per scheduled slot: a launch id of the job and its slot, a lock held while it runs, a 'launch' line written before any work, and a second start of the same slot, or one while the lock is held by a run younger than max_minutes, refused with a line and no work.
- R2: The tool shall stop, with a stop line, exit 3 and an A13 page and no work, on unreadable settings (crew.toml, the job's schedule, LIMITS.toml), a clock behind the ledger's last line, a lock older than the job's max_minutes, a missing input the job needs, and a work list without its header; a list of 0 items is written as nothing to do and changes no file.
- R3: The tool shall, after a gap, start a job once for all its slots missed since its last start, and write in the launch line how many slots it covers and which were missed.
- R4: The tool shall start no agent while LIMITS.toml [agents] night_budget_usd is not a positive number, or while the night's spend in the kept records, plus team.toml [usage] max_budget_usd for each item of every agent run launched tonight and not done, plus that cap for each item of this start, would pass it: the start is held with a line and an A14 ticket. The check and the launch line are made under one lock, so two starts at the same moment cannot both pass on the same spend (found while building the owner's budget of 3 Dec 2026 20:24Z: test OC1b).
- R5: The tool shall, in a simulated night, run the programs that judge (the charter, the forward referee, the ladder of chapter 4, the standard changes of chapter 5) for real and never stand in for them, and pass each program its slot ({slot}).
- R6: The tool shall start no job while OPS/HALT is there: the start is held with a line, without a ticket, and the slot is not made up for later (found on 24 Dec 2026, when the big button was built: the mail looked for ops/HALT, the jobs did not).

## Design
- inputs: OPS/running/crew.toml, OPS/running/schedule/com.tradinglab.crew.JOB.plist, OPS/LIMITS.toml, the work list (tools/crew_lists.py), OPS/morning/MORNINGS.csv (maestro), work/*/records (spend)
- outputs: OPS/night/conductor/LAUNCHES.tsv, locks/JOB.lock, alerts (A13, A14); starts tools/start_agent.sh --night or a program per item
- reads: the ops folder and the lab's work tree
- writes: the conductor's ledger and locks, the alert ledger; what the started jobs write is theirs
- clock: --now in tests; the clock otherwise; a slot is the latest scheduled time at or before now
- reuses: night_world.start_times (the same reading of the schedule as launchd's), alerts.apply, heartbeat stamps

## Hazards
- H1: start a job | done when it should not be | a second start of one slot: the study gets two turns | guard: R1
- H2: start a job | done when it should not be | a broken setting, a dead lock or an empty list is read as permission | guard: R2
- H3: catch up after sleep | done when it should not be | every missed slot is replayed, or the missed ones are hidden | guard: R3
- H4: start an agent | done when it should not be | the crew spends money the owner never budgeted | guard: R4
- H5: judge in a simulated night | done when it should not be | a stand-in decides what the charter or the referee would have | guard: R5
- H6: start agents together | done when it should not be | two starts before any spend each see $0 and both run past the night's budget | guard: R4
- H7: start a job | done when it should not be | somebody has pressed the big button, and the next slot starts an agent all the same | guard: R6

## Review
