# Card: run_lock.py

- level: B
- level note: proposed by its builder on 6 Dec 2026; only the owner sets a level. A fault lets two runs of one member work at once (their records and notes mix) or keeps a member from starting at all; it cannot change data, results or another member's files.

## Purpose
One run per member at a time (found 6 Dec 2026: two runs of one member at 09:08Z mixed their records; the rule was held
by the coordinator's habit only, docs/RULES_INVENTORY.tsv). tools/start_agent.sh takes the member's lock before a night
run and gives it back at the end; a second start of the same member is refused while the first runs. The worst a fault
could do: let two runs of one member overlap, or block a member after a run that died.

## Requirements
- R1: The tool shall take a member's lock (ops/run_locks/MEMBER.lock, holding the run's pid, task and start time UTC) in one step that two starts cannot both win, and exit 0.
- R2: The tool shall refuse a take (exit 3, lock unchanged) while the lock's run is alive, and say which task holds it, since when and its pid.
- R3: The tool shall take over a lock whose run is no longer alive (its pid gone), and say so on stderr.
- R4: The tool shall give a lock back only for the run that holds it (the same pid); a release by another pid changes nothing.
- R5: The tool shall refuse (exit 2) a member name that is not letters, digits, - or _, so no lock is written outside ops/run_locks.

## Design
- inputs: python3 tools/run_lock.py take MEMBER TASK PID | release MEMBER PID
- outputs: ops/run_locks/MEMBER.lock/ (a folder: made with mkdir, which one start wins) holding pid, task, since
- reads: the lock's files; whether a pid is alive (os.kill(pid, 0), a check, never a signal)
- writes: ops/run_locks/ only
- clock: since = the UTC time of the take
- reuses: none

## Hazards
- H1: take | done when it should not be | two runs of one member at once, records and notes mixed | guard: R1, R2
- H2: take | not done when it should | a run that died keeps its member blocked | guard: R3
- H3: release | done when it should not be | one run frees another run's lock, the next start overlaps it | guard: R4
- H4: take | done when it should not be | a member name with a path writes a lock outside ops/run_locks | guard: R5

## Review
