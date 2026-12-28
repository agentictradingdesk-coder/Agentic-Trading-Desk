Build the speed check for the test lab. Runs that take hours waste the day; the rule is to time every step on one small
input before any real run, and no program does it. Input: a run command with the place of its input marked, a list of
inputs of growing size (for example 1, 2 and 4 coin-days, or 1,000 / 10,000 / 100,000 rows), and a time limit for the
full run. The check runs the command once per input, records wall time, peak memory and the output's size, fits how the
time grows with the input (straight line, or worse), and from that estimates the time and memory of the full run it is
told about. It refuses (fails) when the estimate passes the limit, and names the step that grew fastest when the command
writes step times. Output, in parquet: one row per run and one row with the estimate, and one receipt in the lab's receipt
shape (testlab/tools/receipt). Generic: any command, any input kind. It must never run the full input itself. Keep it small.
