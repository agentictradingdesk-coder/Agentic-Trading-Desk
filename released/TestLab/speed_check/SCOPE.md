# speed_check: scope

## Job
Run a given command once on each of a list of small inputs of growing size, record each run's wall time, peak memory and
output size, fit how the time grows with the input (straight line, or worse), estimate the time and memory of the full
run it is told about, and fail when that estimate passes the given time limit (ask: lines 2-6).

## Not its job
- Running the full input itself: it must never do that (ask: line 8).
- Knowing any one command or input kind: it is generic, any command and any input kind (ask: line 8).
- Making the small inputs: they come in as a list (ask: lines 2-3).
- Timing a command's steps itself: it only names the step that grew fastest when the command writes step times (ask: lines 6-7).
- Writing a text document: its output is parquet (one row per run, one row with the estimate) and one receipt in the
  lab's receipt shape, made by testlab/tools/receipt (ask: lines 7-8).

## Who calls it
Whoever is about to start a real run in the test lab: the rule is to time every step on one small input before any real
run, and this check is the program that does it (ask: lines 1-2).
