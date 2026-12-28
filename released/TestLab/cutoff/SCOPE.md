# cutoff: scope

## Job
Given a run command that reads one parquet table and writes one parquet table, the time column of each, and a list of cut times (or a count of random cut times), run the tool on the full input and on a copy with every row after each cut removed, compare the output rows at or before the cut with the lab's compare tool (testlab/tools/compare), check that a tool given a planted column holding the next row's value is caught, and write in parquet one row per finding (the cut, the key, the column, the value with and without later rows), one row per cut with its counts, and one receipt in the lab's receipt shape (testlab/tools/receipt) (the ask).

## Not its job
- Its own comparison of two tables: it reuses the compare tool in testlab/tools/compare, "never its own comparison" (the ask).
- Its own receipt shape: it writes "one receipt in the lab's receipt shape (testlab/tools/receipt)" (the ask).
- Tools with more than one table in or out: it is "Generic: any tool with one table in and out" (the ask).
- Changing the input it is given: it writes "a copy of the input with every row after the cut removed" and runs the tool on the full input and on that copy (the ask).
- Writing a text document as output: "Output, in parquet" (the ask).
- Anything beyond the cut-off test: "Keep it small" (the ask).

## Who calls it
- The test lab, as "the cut-off test for the test lab" (the ask): a check that a tool which "reads data up to minute t" gives "the same answers for every minute up to t whether or not later rows exist" (the ask).
