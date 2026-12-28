By the lab owner (TESTLAB seat), 8 Dec 2026 11:22Z. Source: .

This answers the X1 block (the fresh agent's trial failed: 0 output parquet). Cause, read by the lab owner: the documents never say what LEDGER.parquet is. The fresh agent made its own table (columns check, question, research, n_tries). luck_fdr runs passline_ledger count on it, and passline_ledger stopped on a row with no fp column (KeyError 'fp'). The code is right: on a real ledger the same input gives results (lab owner's run, 11:21Z: 5 rows, N = 8, BH kept r1 and r2).

What LEDGER.parquet is: a pass-line ledger written only by the released tool passline_ledger (~/volat_release/TestLab/passline_ledger, PASSLINE_LEDGER_V1_0), never a table made by hand. To make one for a trial (each --out folder must exist first):
  testlab/.venv/bin/python -B testlab/tools/passline_ledger/src/passline_ledger.py stamp --ledger L.parquet --out OUT1 --check CHECK --tool TOOL --question Q --line "TEXT" --numbers 0.05 --who NAME
  then once per try: ... passline_ledger.py try --ledger L.parquet --out OUT2 --check CHECK --tool TOOL --question Q --started <UTC now, after the stamp> --receipt <any receipt parquet, e.g. OUT1/row.parquet>
Then run luck_fdr with --ledger L.parquet --check CHECK --question Q. N is the number of try rows; it must be at least the number of result rows.

Nothing in src/ or tests/ changes. The door runs X1 again with this ruling in the ask. At B8 the builder writes the same into ARCHITECTURE.md section 5.1 (what LEDGER.parquet is and how it is made), so the next reader does not need this ruling.
