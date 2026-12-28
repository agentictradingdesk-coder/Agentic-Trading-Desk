# row_count: tool card (ROW_COUNT_V1_0)

## What it does
Given one parquet table and the name of one of its columns, write a parquet table with one row per distinct value of that column and the number of rows that hold it (a missing value counts as its own group), sorted by the value, plus one receipt in the lab's receipt shape (testlab/tools/receipt) holding the total row count.

## Command
`testlab/.venv/bin/python -B testlab/tools/row_count/src/row_count.py --table TABLE.parquet --column NAME --out OUT_DIR (the ask: one parquet table and the name of one of its columns, both arguments so any table and any column, generic, R7)`

## Inputs
one parquet table, any columns and types, units and clock as stored (ask: any table, any column). --column names one of its columns (ask). The table is only read, never changed (SCOPE.md). It reads no real day (ask)

## Outputs
OUT_DIR/counts.parquet: one row is one distinct value of the --column column, with the number of rows that hold it (ask). Two columns: the value, under the same name and type as the input column, and n_rows. A missing value is one row of its own (ask). Rows are sorted by the value (ask), with the missing-value row last, as pyarrow sort_by places nulls by default (research rows libraries and outside). An empty table gives counts.parquet with zero rows and its two columns. A column name that is not in the table writes no counts and exits non-zero  Key columns: counts.parquet: the value column (named as --column), one row per distinct value, the missing value included once (ask). Receipt: the lab receipt shape, written by the receipt tool run as its own command (ask: one receipt in the lab receipt shape, testlab/tools/receipt): tool, tool_fp, check (row_count), input_fp of the input table, pass_line and pass_line_utc empty (the ask names no pass line), started_utc, result, n_cases, n_pass, n_fail, run_s, written_utc. The receipt holds the total (ask) as n_cases = the number of rows in the input table. The receipt tool leaves result and counts to the caller (its SCOPE); here n_pass = the sum of n_rows in counts.parquet, n_fail = n_cases minus n_pass, result PASS when n_fail is 0, else FAIL.

## Limits
Real days: no: the ask says it reads no real day; it reads only the table given as an argument. Imports: pyarrow,pyarrow.parquet,subprocess,sys,time,hashlib,pathlib. Mutation survivors: row_count.x_find_lab_tool__mutmut_5 // row_count.x_main__mutmut_4 // row_count.x_main__mutmut_8 // row_count.x_parse_args__mutmut_2 // row_count.x_write_receipt__mutmut_12 // row_count.x_write_receipt__mutmut_20 // row_count.x_write_receipt__mutmut_24 // row_count.x_write_receipt__mutmut_8 row_count.x_find_lab_tool__mutmut_5: equivalent in the lab, the empty layout already finds testlab/tools/receipt from src above, the other layouts are never reached // row_count.x_main__mutmut_4: equivalent, started is written as a second timestamp in DRAFT_SCHEMA so one microsecond is cut off and never reaches any output // row_count.x_main__mutmut_8: equivalent, argparse reads sys.argv after the program name itself when given None // row_count.x_write_receipt__mutmut_8: equivalent in output, -B only stops the child writing .pyc files, no file the tool promises changes // row_count.x_write_receipt__mutmut_12: equivalent on this Mac, its disk ignores letter case so RECEIPT finds receipt/src/receipt.py // row_count.x_write_receipt__mutmut_20: equivalent, check=None is falsy like check=False // row_count.x_write_receipt__mutmut_24: equivalent, check defaults to False in subprocess.run

## Tests
tests/ (pytest). Pass lines: {"tests": "every test passes", "coverage": "every line of src/ is run by a test (100%)", "planted_faults": "every planted fault is caught, or named with its reason", "speed": "the tester's speed test passes", "chance": "on shuffled input the judge sits at its chance line (when the tool has one)", "real_days": "the verdict on real days passes in both halves; a FAIL stays a FAIL"}. Judge: tests.

## How to change
A change is a new edition through the test lab's keeper and release_testlab.py; never edit an installed edition.

## Owner
the owner (asked 7 Dec 2026). Built by builder2, tested by tester3,
kept by the TESTLAB seat.
