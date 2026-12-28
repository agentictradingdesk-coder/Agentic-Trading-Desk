# row_count (ROW_COUNT_V1_0)

Edition ROW_COUNT_V1_0, released 2026-12-07T21:51:47Z by the TESTLAB seat. Every step of the test lab's fixed path (flow_one: scope, rules,
research, contract, architecture, judge, tests before code, owner's yes, build, every test level, verdict, a fresh
agent's trial, register) passed with an independent review; STATUS.md lists each step and its receipt.

What it does: Given one parquet table and the name of one of its columns, write a parquet table with one row per distinct value of that column and the number of rows that hold it (a missing value counts as its own group), sorted by the value, plus one receipt in the lab's receipt shape (testlab/tools/receipt) holding the total row count.

Run: `testlab/.venv/bin/python -B testlab/tools/row_count/src/row_count.py --table TABLE.parquet --column NAME --out OUT_DIR (the ask: one parquet table and the name of one of its columns, both arguments so any table and any column, generic, R7)` from this folder, with `${HOME_DIR}/dev/AI_Trading_Team/testlab/.venv/bin/python`.
Input: one parquet table, any columns and types, units and clock as stored (ask: any table, any column). --column names one of its columns (ask). The table is only read, never changed (SCOPE.md). It reads no real day (ask)
Output: OUT_DIR/counts.parquet: one row is one distinct value of the --column column, with the number of rows that hold it (ask). Two columns: the value, under the same name and type as the input column, and n_rows. A missing value is one row of its own (ask). Rows are sorted by the value (ask), with the missing-value row last, as pyarrow sort_by places nulls by default (research rows libraries and outside). An empty table gives counts.parquet with zero rows and its two columns. A column name that is not in the table writes no counts and exits non-zero
Real days: no: the ask says it reads no real day; it reads only the table given as an argument

## How to change
A change is a new edition, never an edit here: ask the test lab (testlab/k ask row_count <ask file>), the keeper takes the
tool through every step again, then `python3 -B testlab/keeper/release_testlab.py row_count --version <next>` releases it.
