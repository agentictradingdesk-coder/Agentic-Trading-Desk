# rule_sweep: scope

## Job
For a grid of entry signals and exit shapes (target, stop, time limit) named by the caller, run vectorbt (community edition) on the one-minute prices of a parquet table cut through guard_v9g, and write parquet with one row per trade (worst move against, best move for, time to target, which came first) and one row per rule (trades, win rate, net per trade after costs), plus one receipt in the lab's shape (testlab/tools/receipt).

## Not its job
- Re-implementing what vectorbt already does: the ask says "Wrap the package thinly: never re-implement what it already does; the wrapper maps the lab's table to the package and the package's answer back to parquet."
- Choosing coins, readings, signals or exit shapes itself: the ask says "Generic: any coins, any readings named by the caller."
- Reading any day outside the guard: the ask says "only the 116 allowed coin-days Oct 2025 - Mar 2026, look-back and look-forward included; nothing from 1 Jun 2026 on; a disallowed day stops the run with an error."
- Keeping its own copy of the data: the ask says "everything stays in one big table; read with ONE_PLACE/code/one_table_v0_1.py".
- Writing a text document as output: the ask says "Output in parquet, plus one receipt in the lab's shape (testlab/tools/receipt)."
- Making its own receipt shape: it uses the lab's receipt tool, as the ask names it.
- Growing beyond the ask: the ask says "Keep it small."

## Who calls it
- The analysis shelf, job J11, as the ask names it ("Analysis shelf (... section 2 job J11 and section 5)").
- Any caller who names a grid of entry signals and exit shapes and the coins and readings to use, in the analysis env testlab/.venv_analysis (the ask: "Runs in the analysis env testlab/.venv_analysis (the keeper sets it)").
- The tester's tests.
