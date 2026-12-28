# Card: session_record.py

- level: B
- level note: proposed by its builder on 6 Dec 2026; only the owner sets a level. A fault makes the learning counts wrong: a lesson called learned when the behaviour did not change, or a broken rule left unseen. It changes no data and no result.

## Purpose
The evidence that a lesson was learned (book chapter 12): what each night run's record shows, run by run, counted from the record and never from the agent's own
report. Found 6 Dec 2026: a block by the project's guard (a hook) was not counted as a refusal, so every refused cd,
kill or start counted 0 and the counts hid the rule breaks the guard stopped. Also the check Maestro runs each morning
across the members: every member's runs since a time, each refused step, and each kind a member tried again in another run.
The worst a fault could do: a member keeps trying a forbidden step and the counts say it never did.

## Requirements
- R1: The tool shall count every tool call in a record once (by its tool_use_id).
- R2: The tool shall count as refused each call answered with a refusal (permission denied, an approval nobody could give), once however many refusal results the record holds for it.
- R3: The tool shall count the lessons brief as read only when its call was answered, not refused.
- R4: The tool shall list each shell command that reads data/tables outside a saved try, for a person to judge.
- R5: The tool shall add one line per record to docs/LEARNING.csv with --log ARM, never twice, and summary shall group the lines by arm and by week.
- R6: The tool shall count as refused a call the project's guard blocked (a hook's "BLOCKED by the project's guard").
- R7: The tool shall, with --refusals, print each refused call: the tool, the start of its input and the first line of the reason, so a reader sees which rule was tried. The reason is the line that names the refusal (a tool's own REFUSED line, not "Exit code 1").
- R8: The tool shall, with members --since <UTC time>, read every record under work/*/records/ whose start (from its file name) is at or after that time, and print each member's runs (start, task, calls, refused), each run once by its session id even when one session was kept in two task folders (6 Dec 2026, 09:08Z), each refused call as in R7, and each kind of refusal the member hit in two or more of those runs ("tried again", with its number of runs and of refusals, so nobody adds them up by hand), where the kind is the guard's reason (the member's name left out), "an approval nobody can give in a night run", or else the reason line.
- R9: The tool shall refuse (exit 2, nothing read) members with no --since, or a --since that is not a UTC time YYYY-MM-DDTHH:MM[:SS]Z.

## Design
- inputs: work/STUDY/records/*.jsonl (kept by tools/keep_record.py); results/run_*.cmd (saved tries)
- outputs: one line per record on stdout; with --refusals, the refused calls under it; with --log, docs/LEARNING.csv;
  with members --since, one block per member that ran since then (a member with no run there is unknown, never fine)
- reads: the records and the saved tries only (members: every work/*/records/*.jsonl, chosen by file name)
- writes: docs/LEARNING.csv (only with --log)
- clock: none (the record's file name holds its start time; members takes --since from the caller, never the clock)
- reuses: none

## Hazards
- H1: refused | not done when it should | a guard block counts 0, a rule break the guard stopped is hidden | guard: R6
- H2: refused | done when it should not be | one refused call counted twice, the counts overstate breaks | guard: R2
- H3: brief_read | done when it should not be | a refused brief counted as read | guard: R3
- H4: log | done when it should not be | a record logged twice, the summary doubles it | guard: R5
- H5: members | not done when it should | a run at or after --since left out, a member's rule break unseen | guard: R8
- H6: members | done when it should not be | a run before --since counted, an old break reported as today's | guard: R8
- H7: members | done when it should not be | a bad or missing --since reads every record, all history reported as new | guard: R9
- H9: members | done when it should not be | one session kept in two folders counted as two runs, its refusals twice | guard: R8
- H8: tried again | not done when it should | the same rule tried in two runs not flagged, so no rule is proposed | guard: R8

## Review
