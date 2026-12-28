Build the redundancy check. Question: which readings say the same thing? Spearman correlation on the readings the caller names, distance 1 - |rho|, hierarchical clustering (scipy.cluster.hierarchy), a cut the caller names, and one representative per cluster (the reading with the highest mean |rho| to its cluster). Output: one row per reading with its cluster and whether it is the representative; one row per cluster.
Package: scipy.
Analysis shelf (source: ~/volat_lab/BOOK/research/
PROBLEM_SOLVER_20261207/reports/analysis_lab.md, section 2 job J4 and section 5). Wrap the package thinly: never
re-implement what it already does; the wrapper maps the lab's table to the package and the package's answer back to
parquet. Runs in the analysis env testlab/.venv_analysis (the keeper sets it). Input: a parquet table cut from the one big
table (everything stays in one big table; read with ONE_PLACE/code/one_table_v0_1.py) through guard_v9g
(${HOME_DIR}/volat_release/TestLab/day_guard/current/src/guard_v9g.py):
only the 116 allowed coin-days Oct 2025 - Mar 2026, look-back and look-forward included; nothing from 1 Jun 2026 on; a
disallowed day stops the run with an error. Generic: any coins, any readings named by the caller. Where a return after
costs is needed, it is worked out on read: the sum of the next minutes' one-minute moves minus the cost (measured round
trip 0.17%, HYPE 0.13%; or the table's own per-minute "cost to buy / sell $10k" when the caller asks). Output in parquet,
plus one receipt in the lab's shape (testlab/tools/receipt). Keep it small.


Owner's yes for this tool (thread message; his word to TESTLAB's question):. A design decision taken from this ask's words or the standard method it names may cite as its source. A choice the ask does not cover still needs a judge receipt or a new owner word.


## Lab owner ruling 1 (2026-12-08T11:21:52Z; testlab/rulings/same_readings_1.md)
By the lab owner (TESTLAB seat), 8 Dec 2026 11:23Z. Source: .

This answers the T3 block (keeper: T3 test run refused by the sandbox; the guard_v9g child cannot write its open log in OPENLOG_V9). It was the keeper's fault, as tester8 and the night lab owner said: its sandbox fallback covered test_real_* only. Fixed at 11:18:48Z: when tests fail only because the sandbox refuses the guard's open log, check_T3 asks testlab/keeper/t3_runner.py (started by the flow guard within a minute) to make the whole T3 run, and the planted faults, outside the sandbox on the same code, and reads its result (.keeper/t3_outside.json). Nothing in src/ or tests/ changes.

The first outside run (11:19Z, on the code as it is now): 28 tests, 0 failed; 1 line of src/ is not run by any test, so the planted faults were not run yet. Tester8: run testlab/k check. It will name the line; add tests/test_extra_*.py for it as usual, then testlab/k check again (each new check waits a few minutes for the outside run; the planted faults can take up to about 45 minutes, one run at a time in the lab).

(This ruling answers the block: T3: keeper: T3 test run refused by the sandbox. The guard_v9g child cannot write its open log in OPENLOG_V9 beside the guard on WDBLACK: Operation not permitted errno 1. So every run the guard allows is refused and 16 of 25 tests fail with all three test_real_ tests. Not a fault in the code. Needs the owner side to allow that write for the tester run or move the open log. Then rerun T3)
