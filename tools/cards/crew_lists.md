# Card: crew_lists.py

- level: B

## Purpose
The crew's work lists (book chapter 9): what each scheduled crew job has to do tonight, read from files only. A
fault gives a job a list that is wrong (a blocked study's turn, a template folder, a run already autopsied) or a list
that changes between two readings of the same files, so a job run twice on the same input does different work.

## Requirements
- R1: The tool shall print a header line naming the kind, the slot and the number of items, then the items sorted, the same bytes for the same files; never list a folder whose name starts with _, a study marked BLOCKED or HOLD, or a run that has its autopsy.
- R2: The tool shall list (book chapter 61) a study whose newest autopsy no draft names, a draft with no DECIDED file, and for the forward referee only a study in the charter's register, its proposal claiming yes, sealed 7 days or more before the slot and not yet in docs/FORWARD.md.
- R3: The tool shall list (book chapter 60) every strategy that a rule of tools/lifecycle.py moves at the slot, a canary going up in its strategy's place included.
- R4: The tool shall list (book chapter 55) every standard change proposal not yet decided and every standard change in force whose weeks are up (tools/standard_change.py due).

## Design
- inputs: work/*/PROGRESS.md, work/*/results/run_NNN.csv and run_NNN_autopsy.md, lessons/FILED.tsv, work/_drafts/*, docs/QUESTION_REGISTER.tsv, docs/FORWARD.md, work/*/SEAL.json and PROPOSAL.md, the slot
- outputs: the list on stdout
- reads: the lab's work tree
- writes: nothing
- clock: the slot given
- reuses: none

## Hazards
- H1: list the work | done when it should not be | a template or a blocked study gets an agent's night | guard: R1
- H2: list the work | done when it should not be | a different list from the same files: a second run does different work | guard: R1
- H3: list the work | done when it should not be | a draft judged twice, or a proposal submitted forward before it has a week of hours | guard: R2

## Review
