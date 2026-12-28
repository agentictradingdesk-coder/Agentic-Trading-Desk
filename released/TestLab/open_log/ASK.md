Build the open log and day check for the test lab. A program must never open a day outside its allowed list (five reads
of shut days were found today). Two parts. Part 1, the log: a small module a run imports first (or a start command that
runs the program under it), which records every file the run opens, with the run's own run id, the time and the mode,
into one parquet log per run. Part 2, the check: given a run id and the list of allowed days (a parquet table, or a
first and last day) and the pattern that reads a day out of a path, it reads that run's log only (selected by its run id,
never by a time window) and passes only when every open of the run was of an allowed day or of a file that holds no day.
It also scans the program's code for file opens that do not go through the logged route and lists them. Output, in
parquet: one row per open outside the list and one row per unlogged open in the code, and one receipt in the lab's
receipt shape (testlab/tools/receipt). Generic: any program, any day pattern. Keep it small.
