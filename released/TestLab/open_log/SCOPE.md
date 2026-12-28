# open_log: scope

## Job
In two parts, record every file a run opens, "with the run's own run id, the time and the mode, into one parquet log per run" (part 1, the log: "a small module a run imports first (or a start command that runs the program under it)"), and, "given a run id and the list of allowed days (a parquet table, or a first and last day) and the pattern that reads a day out of a path", read "that run's log only (selected by its run id, never by a time window)", pass "only when every open of the run was of an allowed day or of a file that holds no day", scan "the program's code for file opens that do not go through the logged route", and write in parquet "one row per open outside the list and one row per unlogged open in the code, and one receipt in the lab's receipt shape (testlab/tools/receipt)" (part 2, the check) (the ask).

## Not its job
- Choosing the allowed days or the day pattern: the caller gives "the list of allowed days" and "the pattern that reads a day out of a path" (the ask).
- Selecting a run's opens by a time window: it reads the log "selected by its run id, never by a time window" (the ask).
- Its own receipt shape: it writes "one receipt in the lab's receipt shape (testlab/tools/receipt)" (the ask).
- One program or one day pattern only: it is "Generic: any program, any day pattern" (the ask).
- Writing a text document as output: "Output, in parquet" (the ask).
- Anything beyond the open log and the day check: "Keep it small" (the ask).

## Who calls it
- A run that must "never open a day outside its allowed list" (the ask): it imports the log first, or is started under the log's start command (the ask, part 1).
- The test lab, as "the open log and day check for the test lab" (the ask), to check a run's log by its run id and scan that program's code (the ask, part 2).
