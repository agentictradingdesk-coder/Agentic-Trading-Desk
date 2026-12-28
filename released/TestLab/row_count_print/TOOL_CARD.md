# row_count_print: tool card (ROW_COUNT_PRINT_V1_0)

## What it does
Print, on the screen, the rows per distinct value of one column of one parquet table (the same counts row_count V1_0 writes to counts.parquet), so a seat that cannot read parquet can see them.

## Command
`testlab/.venv/bin/python -B testlab/tools/row_count_print/src/row_count_print.py --table TABLE.parquet --column NAME [--print] [--out OUT_DIR] (design step 1). --table and --column are required, any parquet table and any of its columns, so it is generic. At least one of --print and --out is given, neither is refused with exit 2 (design step 3)`

## Inputs
one parquet table, any columns and types, units and clock as stored (ask, Data it reads: any table given, the tool reads no day by itself). --column names the one column that is read. The table is only read, never changed (ask, Not its job)

## Outputs
With --print, on the screen: one line is one distinct value of the column, then a tab, then n_rows, the number of rows that hold it. A missing value is the word NULL. The lines are in the order of row_count V1_0, by value with NULL last. The last line is TOTAL, a tab and the row count of the table. Exit 0 (ask, Output). A tab or line break inside a value is printed as one space (design, Hazards). An empty table prints only TOTAL and 0 (ask, Example 2). With --print alone no file is written. With --out: OUT_DIR/counts.parquet and the receipt, exactly as row_count V1_0 leaves them, written by V1_0 itself (design step 3). With both, the files and the print. A column that is not in the table: V1_0 refusal on stderr, exit 2, nothing on stdout, nothing written (design step 4). The count, the sort and that refusal come from the released row_count only (design, Never recompute)  Key columns: value: one printed line per distinct value, the missing value included once. In counts.parquet (--out): the value column, named as --column, as in row_count V1_0. Receipt: With --print alone: no receipt, because nothing is written (ask, Input). With --out: the receipt of row_count V1_0, unchanged (design step 3): tool, tool_fp, check, input_fp, pass_line, pass_line_utc, started_utc, result, n_cases, n_pass, n_fail, run_s, written_utc.

## Limits
Real days: no: the ask says the tool reads no day by itself, it reads only the one table given as --table, and the design says planted tables only in the test lab (R12). Imports: ${HOME_DIR}/volat_release/TestLab/row_count/ROW_COUNT_V1_0/src/row_count.py,argparse,importlib,sys,pathlib. Mutation survivors:  

## Tests
tests/ (pytest). Pass lines: {"tests": "every test passes", "coverage": "every line of src/ is run by a test (100%)", "planted_faults": "every planted fault is caught, or named with its reason", "speed": "the tester's speed test passes", "chance": "on shuffled input the judge sits at its chance line (when the tool has one)", "real_days": "the verdict on real days passes in both halves; a FAIL stays a FAIL"}. Judge: tests.

## How to change
A change is a new edition through the test lab's keeper and release_testlab.py; never edit an installed edition.

## Owner
the owner (asked 7 Dec 2026). Built by builder8, tested by tester7,
kept by the TESTLAB seat.
