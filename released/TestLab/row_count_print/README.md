# row_count_print (ROW_COUNT_PRINT_V1_0)

Edition ROW_COUNT_PRINT_V1_0, released 2026-12-10T22:57:14Z by the TESTLAB seat. Every step of the test lab's fixed path (flow_one: scope, rules,
research, contract, architecture, judge, tests before code, owner's yes, build, every test level, verdict, a fresh
agent's trial, register) passed with an independent review; STATUS.md lists each step and its receipt.

What it does: Print, on the screen, the rows per distinct value of one column of one parquet table (the same counts row_count V1_0 writes to counts.parquet), so a seat that cannot read parquet can see them.

Run: `testlab/.venv/bin/python -B testlab/tools/row_count_print/src/row_count_print.py --table TABLE.parquet --column NAME [--print] [--out OUT_DIR] (design step 1). --table and --column are required, any parquet table and any of its columns, so it is generic. At least one of --print and --out is given, neither is refused with exit 2 (design step 3)` from this folder, with `${HOME_DIR}/dev/AI_Trading_Team/testlab/.venv/bin/python`.
Input: one parquet table, any columns and types, units and clock as stored (ask, Data it reads: any table given, the tool reads no day by itself). --column names the one column that is read. The table is only read, never changed (ask, Not its job)
Output: With --print, on the screen: one line is one distinct value of the column, then a tab, then n_rows, the number of rows that hold it. A missing value is the word NULL. The lines are in the order of row_count V1_0, by value with NULL last. The last line is TOTAL, a tab and the row count of the table. Exit 0 (ask, Output). A tab or line break inside a value is printed as one space (design, Hazards). An empty table prints only TOTAL and 0 (ask, Example 2). With --print alone no file is written. With --out: OUT_DIR/counts.parquet and the receipt, exactly as row_count V1_0 leaves them, written by V1_0 itself (design step 3). With both, the files and the print. A column that is not in the table: V1_0 refusal on stderr, exit 2, nothing on stdout, nothing written (design step 4). The count, the sort and that refusal come from the released row_count only (design, Never recompute)
Real days: no: the ask says the tool reads no day by itself, it reads only the one table given as --table, and the design says planted tables only in the test lab (R12)

## How to change
A change is a new edition, never an edit here: ask the test lab (testlab/k ask row_count_print <ask file>), the keeper takes the
tool through every step again, then `python3 -B testlab/keeper/release_testlab.py row_count_print --version <next>` releases it.
