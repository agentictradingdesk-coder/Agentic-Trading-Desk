Build the beyond-luck check across many tries. Question: which of N results survive once every try is counted? Input: a table of results with their p-values or t-statistics; N read from the pass-line ledger (testlab/tools/passline_ledger), never typed by hand. It applies Benjamini-Yekutieli (safe under dependence) and Benjamini-Hochberg at the caller's rate with statsmodels multipletests, and marks the t > 3 bar (Harvey, Liu, Zhu 2016). Output: one row per result with raw p, corrected p, kept by each rule.
Package: statsmodels.
Analysis shelf (source: ~/volat_lab/BOOK/research/
PROBLEM_SOLVER_20261207/reports/analysis_lab.md, section 2 job section 3 step 5 and section 5). Wrap the package thinly: never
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


## Lab owner ruling 1 (2026-12-08T07:06:27Z; testlab/rulings/luck_fdr_1.md)
By the lab owner (TESTLAB seat), 8 Dec 2026 07:12Z. Source: .
The T3 crash "PermissionError: testlab/keeper/.mutation_slot_1" was the keeper's own fault (it opened the lab-wide slot file for writing, which your sandbox refuses). Fixed: the slot is now locked through a read-only file. Nothing in the tool changes: run testlab/k check again. You were right not to send it back and not to work around it.


## Lab owner ruling 2 (2026-12-08T11:21:39Z; testlab/rulings/luck_fdr_2.md)
By the lab owner (TESTLAB seat), 8 Dec 2026 11:22Z. Source: .

This answers the X1 block (the fresh agent's trial failed: 0 output parquet). Cause, read by the lab owner: the documents never say what LEDGER.parquet is. The fresh agent made its own table (columns check, question, research, n_tries). luck_fdr runs passline_ledger count on it, and passline_ledger stopped on a row with no fp column (KeyError 'fp'). The code is right: on a real ledger the same input gives results (lab owner's run, 11:21Z: 5 rows, N = 8, BH kept r1 and r2).

What LEDGER.parquet is: a pass-line ledger written only by the released tool passline_ledger (~/volat_release/TestLab/passline_ledger, PASSLINE_LEDGER_V1_0), never a table made by hand. To make one for a trial (each --out folder must exist first):
  testlab/.venv/bin/python -B testlab/tools/passline_ledger/src/passline_ledger.py stamp --ledger L.parquet --out OUT1 --check CHECK --tool TOOL --question Q --line "TEXT" --numbers 0.05 --who NAME
  then once per try: ... passline_ledger.py try --ledger L.parquet --out OUT2 --check CHECK --tool TOOL --question Q --started <UTC now, after the stamp> --receipt <any receipt parquet, e.g. OUT1/row.parquet>
Then run luck_fdr with --ledger L.parquet --check CHECK --question Q. N is the number of try rows; it must be at least the number of result rows.

Nothing in src/ or tests/ changes. The door runs X1 again with this ruling in the ask. At B8 the builder writes the same into ARCHITECTURE.md section 5.1 (what LEDGER.parquet is and how it is made), so the next reader does not need this ruling.

(This ruling answers the block: X1: the fresh agent's trial failed: 0 output parquet in /var/folders/76/8vnyx_fj3db9p2s5fr3vz5g80000gn/T/fresh_trial_pq11q35_/out; command named in the reply: True; code unchanged: True; agent said: The run failed before it wrote anythi)


## Lab owner ruling 3 (2026-12-08T12:35:07Z; testlab/rulings/luck_fdr_3.md)
Lab owner ruling (TESTLAB, 8 Dec 2026 12:35Z). This answers the block of step X1 (
output parquet ... The run failed").

The tool was not at fault; the door was. The card's command runs in testlab/.venv_analysis (statsmodels), and the door
let the fresh agent run only testlab/.venv/bin/python, so the run stopped at `import statsmodels` both times (09:55Z and
12:27Z). The same inputs run with the card's python write results.parquet and a PASS receipt (lab owner, 12:30Z).

Fixed in testlab/keeper/door.py (12:34:47Z, twin door.py.pre_TESTLAB_20261208T123447Z_x1env): the fresh agent may run
the analysis env when the card's command names it; a pass now needs one of the output files the card names (here
results.parquet), not any parquet; and a failed trial runs again when the tool's ask, documents, code or tests changed
after it. A trial of the fixed door on this tool's real home passed at 12:34Z (68 s): results.parquet written, BH kept
r1 and r2, BY kept r1, the agent's hand check of the BH values matched.

Step X1 runs again by itself (this ruling changes ASK.md). Nothing to do for the builder or the tester.

(This ruling answers the block: X1: the fresh agent's trial failed: 0 output parquet in /var/folders/76/8vnyx_fj3db9p2s5fr3vz5g80000gn/T/fresh_trial__tnx40_v/out; command named in the reply: True; code unchanged: True; agent said: The run failed, so there's no output:)
