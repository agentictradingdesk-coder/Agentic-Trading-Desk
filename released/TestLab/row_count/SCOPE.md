# row_count: scope

## Job
Given one parquet table and the name of one of its columns, write a parquet table with one row per distinct value of that column and the number of rows that hold it (a missing value counts as its own group), sorted by the value, plus one receipt in the lab's receipt shape (testlab/tools/receipt) holding the total row count.

## Not its job
- Counting more than one column at once, or any measure other than a row count (no sums, means or shares).
- Filtering, cleaning or changing the input table; it reads a copy and never writes to it.
- Choosing a coin, a day or a file itself: the table and the column come in as arguments (generic, R7).
- Reading any real day of data (the ask: "It reads no real day"): it reads only the table it is given.
- Writing a text document as output (R3): its outputs are parquet only.
- Deciding pass or fail for any gate: it only writes the counts and the receipt; a gate reads the receipt (R4).
- Making its own receipt shape: it uses the lab's receipt tool as it is (R1, R2).

## Who calls it
- The test lab's enforcer proof (try 8), as the tiny tool that walks every step of the keeper.
- Any lab member or check that needs the group sizes of one column of a parquet table, through its one command (R7).
- The tester's tests, on planted and random tables.
