# Card: screen_gate.py

- level: B

## Purpose
The screen's gate (book chapter 48): the live edition and the changed copy served side by side from one copy of
the data at one time, every golden route compared, old against new. A fault lets a change that broke another tab reach
the owner as clean, or blocks a clean change; the page check, the tracer and the owner's eye on the before and after
stand behind it.

## Requirements
- R1: The tool shall serve both editions from one copy of every table the data dictionary names and the live record, with the clock frozen at one time and no live helper.
- R2: The tool shall fetch every route of team.toml [[screen.route]] from both editions and compare what a reader sees, with each number's source.
- R3: The tool shall call a route BLANK when either side does not answer, answers an error, or answers a page with no content.
- R4: The tool shall fail when a route outside the changed tabs differs, and name the route, unless it answers with content and is the same both times it is asked again.
- R5: The tool shall fail when the changed tabs show no difference.
- R6: The tool shall write gate.json with the verdict, every route's result and both editions' fingerprints, and keep every route's page, old and new.
- R7: The tool shall exit 0 only on PASS, 1 on FAIL and 2 when either side is not an edition of the screen.

## Design
- inputs: --old (default screen_editions/<CURRENT>), --new (default screen/), --changed, --data (default data/), --now; team.toml [[screen.route]]
- outputs: OUT/gate.json, OUT/old/*.html, OUT/new/*.html; one line per route and the verdict printed
- reads: both editions, the data's tables named in docs/DATA_DICTIONARY.tsv and its live record, team.toml
- writes: OUT only (default scratch/screen_gate/NEW_FINGERPRINT/); a temporary copy of the data, removed at the end
- clock: one frozen time for both servers; the live snapshot made once from the copy
- reuses: nothing in tools/ (the editions' own server.py and live_helper.py)

## Hazards
- H1: compare two editions | done when it should not be | the two sides read different data or times and differ by themselves, hiding a real break among false ones | guard: R1, R4
- H2: check a route | not done when it should | a broken tab not on the list is never looked at | guard: R2
- H3: call a route the same | done when it should not be | a blank or failing page passes | guard: R3
- H4: pass a change | done when it should not be | a change that broke another tab, or that did nothing, reaches the owner as clean | guard: R4, R5
- H6: copy the data | done when it should not be | a new table's section shows ABSENT in the check's copy and the change still passes, unseen (the Part 7 example, 5 Dec 2026) | guard: R1
- H5: keep the evidence | not done when it should | the owner cannot see the before and after, or a verdict about another copy is used | guard: R6, R7

## Review
