# predict_check: scope

## Job
For one reading and the horizons the caller names, read a parquet table cut from the one big table through guard_v9g and, "using alphalens-reloaded on a fixed grid (1 or 5 minutes, the caller's choice) with the coins as the cross-section", give "the rank correlation with the next move (IC) per horizon, mean return by quantile, the top-minus-bottom spread, turnover and how the edge fades with horizon (decay)", "plus a per-coin time-series rank correlation", written in parquet as "one row per horizon and quantile, one row per coin", "plus one receipt in the lab's shape (testlab/tools/receipt)" (the ask).

## Not its job
- Re-doing what the package does: "Wrap the package thinly: never re-implement what it already does; the wrapper maps the lab's table to the package and the package's answer back to parquet" (the ask).
- Reading days outside the guard: "only the 116 allowed coin-days Oct 2025 - Mar 2026, look-back and look-forward included; nothing from 1 Jun 2026 on; a disallowed day stops the run with an error" (the ask).
- Keeping its own copy of the data: "everything stays in one big table; read with ONE_PLACE/code/one_table_v0_1.py" (the ask).
- Fixing coins or readings: "Generic: any coins, any readings named by the caller" (the ask).
- Its own receipt shape: "one receipt in the lab's shape (testlab/tools/receipt)" (the ask).
- Writing a text document as output: "Output in parquet" (the ask).
- Anything beyond the predictive power check: "Keep it small" (the ask).

## Who calls it
- A caller who asks "does a reading rank the next move?" and names the reading, the horizons, the grid (1 or 5 minutes) and, when wanted, the table's own per-minute cost instead of the measured round trip (the ask), as job J3 of the analysis shelf (the ask: "Analysis shelf ... section 2 job J3").
