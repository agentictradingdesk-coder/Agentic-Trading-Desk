# compare (COMPARE_V1_0)

Edition COMPARE_V1_0, released 2026-12-07T22:38:51Z by the TESTLAB seat. Every step of the test lab's fixed path (flow_one: scope, rules,
research, contract, architecture, judge, tests before code, owner's yes, build, every test level, verdict, a fresh
agent's trial, register) passed with an independent review; STATUS.md lists each step and its receipt.

What it does: Take two parquet tables and the names of their key columns, match the rows by key, and write in parquet the rows only in the first table, the rows only in the second, and each cell that differs (key, column, first value, second value), with an optional number tolerance per column, plus one receipt in the lab's receipt shape with the counts.

Run: `testlab/.venv/bin/python -B testlab/tools/compare/src/compare.py --first FIRST.parquet --second SECOND.parquet --keys KEY1,KEY2 --tol COL=ABS,COL2=ABS --out OUT_DIR` from this folder, with `${HOME_DIR}/dev/AI_Trading_Team/testlab/.venv/bin/python`.
Input: two parquet tables with the same column names and types, any columns, units as stored. The key columns given by --keys are in both and unique per row in each. Times are UTC timestamps compared to the second whatever the storage unit. A missing value equals only a missing value. --tol gives an absolute tolerance per number column, others compare exactly
Output: OUT_DIR/cells.parquet: one row is one cell that differs between rows with the same key: the key columns, column, first, second, the values written as text. OUT_DIR/only_first.parquet and only_second.parquet: one row is one input row whose key is in that table only, all its columns as read
Real days: 

## How to change
A change is a new edition, never an edit here: ask the test lab (testlab/k ask compare <ask file>), the keeper takes the
tool through every step again, then `python3 -B testlab/keeper/release_testlab.py compare --version <next>` releases it.
