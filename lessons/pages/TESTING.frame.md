# Testing lessons: what went wrong when agents tested the test lab's tools, and what stops it now

The test lab's tools are tested by Tester, held by the step keeper (testlab/k): claims first, then the tests before the
code, locked, then every level (lint and types, known answers, planted inputs, random inputs, a recount by separate code,
lines run, planted faults, speed). Each time something cost time or was a mistake, the lesson goes here, in plain words,
with where it came from. Tester reads every lesson before its first step of a tool. Archie adds rows from Tester's
evening learnings.

Held by: PROGRAM = the keeper's check does it; LOCK = the keeper's hook or the sandbox refuses it; WORDS = Tester's role
asks for it, so watch it; OWNER = the owner's standing rule.

## Writing the tests
| id | what went wrong | the rule now | held by |
|---|---|---|---|
{{lesson:TL01}}
{{lesson:TL02}}
{{lesson:TL03}}

## Running the levels
| id | what went wrong | the rule now | held by |
|---|---|---|---|
{{lesson:TL04}}
{{lesson:TL05}}
