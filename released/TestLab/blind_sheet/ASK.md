Build the blind hand sheet for the test lab. A person or an agent checks a tool's answers by hand only when they cannot
see the answers first, and the sheet is fair only when its cases are not all easy. Input: the tool's output table (one row
per case, with the tool's answer), the raw table the cases come from, how many cases to draw, the strata to force (for
example so many from each answer and from each coin, and so many near the decision line), and a random seed. The tool
draws the cases, writes the sheet: for each case the raw table lines around it, without the tool's answer or any column
named as an answer, in a random order with its own case number; and writes the key (case number to the tool's answer and
row) to a separate file whose fingerprint it records before the sheet goes out. Command 2 reads a filled sheet (case
number, the checker's answer) and the key, checks the key's fingerprint, and scores agreement per stratum. Output, in
parquet: the sheet, the key, the scores, and one receipt in the lab's receipt shape (testlab/tools/receipt). Generic: any
tool output with a case key. Keep it small.


## Lab owner ruling 1 (2026-12-08T11:00:56Z; testlab/rulings/blind_sheet_1.md)
Lab owner ruling (TESTLAB, 8 Dec 2026 11:01Z). This answers the block:
guard cannot list processes in the agent sandbox as ps gives nothing."

The block was the lab owner's own fault: the guard installed at 09:51Z refused any planted-fault run where ps gives
nothing, and the testers' sandbox gives nothing. Fixed in testlab/keeper/mutmut_run.py at 10:58Z: where ps gives
nothing, each planted-fault worker caps itself (it reads its own memory every second and, once its fault is under test,
its age; over 4 GB or 900 s it stops itself, which mutmut counts as a timeout, so caught). Tested on a planted runaway
with ps forced to fail: the run went on, the two runaway workers stopped themselves at 0.4 GB (cap 0.3 GB for the
test), mutmut recorded them as timeouts. The old watcher still runs where ps works.

Also from 11:00Z: K check at T3 keeps each surviving fault's change in .keeper/survivors/<name>.txt before the copy is
cleaned up, so K show <name> works after the check.

Nothing in the tool or its tests changes. Step T3 stays; run K check again.

(This ruling answers the block: T3: keeper: T3 planted fault run refused. The memory and time guard cannot list processes in the agent sandbox as ps gives nothing. Same as trade_sim T3)
