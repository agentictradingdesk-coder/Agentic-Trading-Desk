Build the pass-line ledger for the test lab. A pass line written after a run is worthless, and a check run many times
until it passes must say how many tries it took. The ledger is one append-only parquet file. Command 1, stamp: writes one
row (check name, tool, question, the pass line as text and as numbers, who, the time from the clock, the fingerprint of
the row) before any run; a second stamp for the same check and question is a new row and never replaces the first.
Command 2, try: records one run of a check (check name, tool, question, the run's start time, the receipt file it wrote)
and refuses it, with a non-zero exit, when the run started before the newest stamp of its pass line, or when no stamp
exists. Command 3, count: the number of tries per check and question, read from the ledger, never typed by hand (other
tools read this count as N). No command deletes or rewrites a row; the ledger checks its own rows' fingerprints on every
read and stops when one was changed. Output of each command: parquet, and one receipt in the lab's receipt shape
(testlab/tools/receipt). Generic: any check, any question. Keep it small.
