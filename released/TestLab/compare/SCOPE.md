# compare: scope

## Job
Take two parquet tables and the names of their key columns, match the rows by key, and write in parquet the rows only in the first table, the rows only in the second, and each cell that differs (key, column, first value, second value), with an optional number tolerance per column, plus one receipt in the lab's receipt shape with the counts.

## Not its job
- Deciding whether a difference is good or bad, or passing or failing a gate: it reports the differences and counts; a gate reads the receipt.
- Reading, picking or fetching data itself: both tables and the key columns come in as arguments (paths and names); no coin, date or test name inside the code.
- Changing either input: it reads copies and writes only its own outputs.
- Writing text documents (.txt, .csv, .json, reports): parquet in, parquet out; any page for a person is made later from the parquet.
- Matching tables whose key columns differ, guessing keys, or matching rows without a key (fuzzy or by position).
- Fixing column names or types between the two tables (renames, unit conversions); a time is compared as a time, to the second, never by storage unit (CL01).
- Writing its own receipt shape: it calls the receipt tool (testlab/tools/receipt).
- Treating a missing value as equal to anything but a missing value; tolerances apply only to number columns that are given one.

## Who calls it
- The test lab's checks that ask "are these two tables the same?": the old and new version of a tool's output, a live value against the build's value, and a recount against a tool's own count (the recount level of testlab/k check and the tester's test_recount_* tests).
- Builder and Tester through the one command on its card, on one coin and one day at a time, on copies of the inputs.
- Gates, indirectly: they read only its receipt.
