Build the row count tool for the test lab (the tiny tool of the enforcer proof, try 8). Input: one parquet table and the
name of one of its columns. Output, in parquet: one row per distinct value of that column with the number of rows that
hold it (a missing value counts as its own group), sorted by the value; and one receipt in the lab's receipt shape
(testlab/tools/receipt) with the total. It reads no real day. Generic: any table, any column. Keep it very small.
