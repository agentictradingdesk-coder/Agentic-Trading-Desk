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
