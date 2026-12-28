# planted_errors: scope

## Job
Given a parquet table, a list of plants (kind, how many, which columns: "a wrong value, a missing value, a duplicated row, a removed row, a time out of order, a jump or bump in a series, an extra event"), a random seed and the run command of the check under test, write a copy of the table with the plants made, keep the list of what was planted in its own file the check never sees, run the check on the copy, match the check's keyed findings to the plants, and write in parquet one row per plant (kind, key, caught or missed), one row per finding that matches no plant (a false alarm), and one receipt in the lab's receipt shape (testlab/tools/receipt) with caught, missed and false alarms per kind (the ask).

## Not its job
- Changing the input table: it writes "a copy of the table with the plants made (never touching the original)" (the ask).
- Showing the check what was planted: the list of plants is kept "in its own file the check never sees" (the ask).
- Finding errors itself: it "runs the check on the copy, and matches the check's findings to the plants" (the ask); the finding is the check's job.
- Its own receipt shape: it writes "one receipt in the lab's receipt shape (testlab/tools/receipt)" (the ask).
- Checks that do not write keyed findings: the check under test "reads a table and writes its findings as parquet with the row keys" (the ask).
- Plants that differ for the same seed: "The same seed gives the same plants" (the ask).
- Writing a text document as output: "Output, in parquet" (the ask).
- Anything beyond planting, running and matching: "Keep it small" (the ask).

## Who calls it
- The test lab, as "the planted-errors check for the test lab" (the ask): it shows whether a check is trusted, since "A check is trusted only when it catches wrong input it was not told about" (the ask). It is "Generic: any table and any check that writes keyed findings" (the ask).
