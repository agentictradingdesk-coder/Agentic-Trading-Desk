Printed from lessons/LESSONS.tsv by tools/lessons.py print. Do not edit this page: change the table with tools/lessons.py.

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
| TL01 | (7 Dec 2026, trial 1, tool receipt) a locked test asked parquet to give back seconds, which it never does; the build stopped until the owner reopened it | ask only what the format can hold; when unsure, write a small check of the format itself first | WORDS + PROGRAM (the dispute) |
| TL02 | (7 Dec 2026, dry run) tests passed with no code, so they proved nothing | the keeper runs the tests with src/ moved aside; every test must fail before the code exists | PROGRAM (T2) |
| TL03 | (7 Dec 2026, trial 1) planted faults: mutmut 3 found none, because the tests imported src.<module> | tests import <module>; the keeper's tests/conftest.py puts src/ on the path | PROGRAM (T2 check) |

## Running the levels
| id | what went wrong | the rule now | held by |
|---|---|---|---|
| TL04 | (7 Dec 2026, trial 1) a planted fault that made the run hang was counted as surviving | a time-out counts as caught: the fault changed the result | PROGRAM (T3) |
| TL05 | (7 Dec 2026, owner) a test that is wrong must not stop the team | the builder disputes with proof; the keeper runs the proof; only that test changes, and the planted faults caught may not drop; two disputes per tool, then the owner | PROGRAM (dispute) |
