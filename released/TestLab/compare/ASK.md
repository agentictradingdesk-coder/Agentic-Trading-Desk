Build the compare tool for the test lab. Many checks in the lab ask one question: are two tables the same? (the old and
the new version of a tool's output, a live value and the build's value, a recount and the tool's own count). The tool
takes two parquet tables and the names of the key columns, matches the rows by key, and writes in parquet: the rows only
in the first table, the rows only in the second, and each cell that differs (key, column, first value, second value).
Numbers may be given a tolerance per column; a missing value equals only a missing value. It also writes one receipt in
the lab's receipt shape (the receipt tool in testlab/tools/receipt) with the counts. It must be generic (any two tables
with the same key columns) and fast: a million rows in seconds. Keep it small.
