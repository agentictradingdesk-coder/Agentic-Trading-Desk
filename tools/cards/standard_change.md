# Card: standard_change.py

- level: C

## Purpose
The crew's small changes to how it works, adopted by a program without the owner (book chapter 55): only the
kinds in the owner's catalog (docs/STANDARD_CHANGES.toml), only after a paired trial on held-out worlds, applied
through tools/change.py with the way back rehearsed, and lapsing unless a later study bears them out. A fault lets a
change reach a judge, a check or the limits; keeps a change the trial could not tell from a sham; or leaves a change in
force that nobody can see or undo.

## Requirements
- R1: The tool shall refuse a change that touches a protected path (P1), naming it, before anything else; a file of no kind (P2); an edit not of its kind's form (P3, a line ending at "\n" only, the rule the trial and the question checker read the phrase list by: tools/check_question.py hope_list); and shall send a kind whose trial needs agent runs to the owner (P4).
- R2: The tool shall run the candidate, a byte copy of the current file, the kind's planted-wrong arm and a comment line on the held-out worlds whose seeds are in the owner's folder, and keep the change only when the candidate is PROMOTE, the sham UNSURE, the planted-wrong REJECT and the comment not PROMOTE; the numbers (per world and the arms' totals) go to the owner's folder only, the lab keeping whether the change was kept and each arm's verdict in words.
- R3: The tool shall apply a kept change only through tools/change.py (plan, rehearse, apply), write every event as one line of ops/improve/LOG.tsv (tabs and line ends in its text as spaces, no quoting, and read back by the same rule, so a text that begins with a double quote is one field) and in the week's report, and take any change back to its former bytes with one command.
- R4: The tool shall let a kept change lapse after lapse_weeks unless, by its lapse date, a study sealed after it names its id exactly in its CLOSE.md, committed in the lab's git as it is by the time confirm is given (the close's time is its commit's, never the clock given; a state with no confirmed_at is no confirmation), or the gold reads made by its lapse date bear it out, however late the step runs (tools/gold.py bears_out), and end a change so borne out kept, with its row in the change ledger.
- R5: The tool's step, back and week are the owner's and the conductor's, never an agent's (the guards); check, due and confirm are anyone's.

## Design
- inputs: docs/STANDARD_CHANGES.toml, work/_changes/ID/CHANGE.toml, the owner's trial/held_out.json, tools/bias_world.py
- outputs: ops/improve/LOG.tsv, ops/improve/ID/(STATE.json, TRIAL.json, change.toml), ops/improve/WEEK_MONDAY.md, work/_changes/ID/DECIDED, the owner's trial/ID.json; through change.py: ops/changes/sc-ID/ and docs/CHANGES.md
- clock: --now (the conductor's slot); the clock otherwise
- reuses: tools/change.py (plan, rehearse, apply, back, ledger), tools/bias_world.py

## Hazards
- H1: keep a change | done when it should not be | a change that hurts, or does nothing, enters how the crew works | guard: R2
- H2: change a file | done when it should not be | a judge, a check, the limits or the catalog changed by a program | guard: R1, R5
- H3: undo a change | not done when it should | a bad change stays because its way back fails | guard: R3
- H4: let a change lapse | too early or too late | a change stays in force with nothing bearing it out, or one borne out is dropped | guard: R4
- H5: show a trial's numbers | done when it should not be | the crew tunes later proposals on the held-out worlds' counts and gains | guard: R2

## Review
