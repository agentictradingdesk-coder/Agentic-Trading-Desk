# line_census: scope

## Job
Given the source files (parquet, csv or line-per-record text), how each one counts its own lines (the file's own row count, or a row-number column), a reader's output table and the output column that names each line's source file and row, count the lines of each source file from the file itself and of each file found in the output, and write in parquet one row per source file (lines in, lines out, missing, doubled), one row per missing or doubled line, and one receipt in the lab's receipt shape (testlab/tools/receipt), so that a reader or cache that loses lines cannot lose them silently (ask: "A reader or a cache that loses lines loses them silently").

## Not its job
- Fixing, filling or dropping lines, or changing the source files or the output table: it only counts and lists (ask: "The census counts the lines ... and lists every source line that is missing, kept twice or not from any source").
- Knowing any one reader: it takes any reader whose output keeps the source and row (ask: "Generic: any reader whose output keeps the source and row").
- Reading a reader's output that does not name each line's source file and row: that column is an input (ask: "the column in the output that names each line's source file and row").
- Making its own receipt shape: it writes one receipt in the lab's receipt shape (ask: "one receipt in the lab's receipt shape (testlab/tools/receipt)").
- Writing a text document as output: its outputs are parquet and the receipt (ask: "Output, in parquet").
- Growing beyond the census (ask: "Keep it small").

## Who calls it
- The test lab, which asked for it (ask: "Build the line census for the test lab").
- Any check of a reader or a cache whose output keeps each line's source file and row (ask: "Generic: any reader whose output keeps the source and row").
