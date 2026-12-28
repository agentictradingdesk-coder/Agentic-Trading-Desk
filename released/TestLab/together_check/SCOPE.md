# together_check: scope

## Job
Given a parquet table cut from the one big table through guard_v9g, two event streams A and B named by the caller, a window and a lag, run pyunicorn EventSeries event coincidence analysis and write a parquet table with one row per pair, window and lag holding the coincidence rate, the null rate and its spread under a null that keeps the bursts, and the share of null draws at or beyond, plus one receipt in the lab's shape (testlab/tools/receipt); the ask: "do events of stream A follow events of stream B within a window more often than chance?".

## Not its job
- Re-implementing what pyunicorn already does; the ask: "Wrap the package thinly: never re-implement what it already does; the wrapper maps the lab's table to the package and the package's answer back to parquet."
- Using the Poisson null; the ask: "against a null that keeps the bursts (shift whole waves in time, or shuffle within the same hour of day), not the Poisson null."
- Choosing the window, the lag, the coins or the readings itself; the ask: "window and lag from the caller" and "Generic: any coins, any readings named by the caller."
- Reading any day outside the allowed coin-days, or carrying on past one; the ask: "only the 116 allowed coin-days Oct 2025 - Mar 2026, look-back and look-forward included; nothing from 1 Jun 2026 on; a disallowed day stops the run with an error."
- Keeping its own copy of the data; the ask: "everything stays in one big table; read with ONE_PLACE/code/one_table_v0_1.py".
- Writing a text document as output, or making its own receipt shape; the ask: "Output in parquet, plus one receipt in the lab's shape (testlab/tools/receipt)."
- Growing past a thin wrapper; the ask: "Keep it small."

## Who calls it
- A lab member or check that asks, for two event streams it names, whether A's events follow B's within a window more often than chance; the ask: "Question: do events of stream A follow events of stream B within a window more often than chance?"
- Callers that need a return after costs worked out on read; the ask: "Where a return after costs is needed, it is worked out on read".
- The tester's tests, through its one command.
