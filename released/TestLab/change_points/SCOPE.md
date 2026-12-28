# change_points: scope

## Job
Given a parquet table cut through guard_v9g and a numeric series the caller names (including "a rolling rank correlation of a reading with the next move (the edge's own series)"), find "Offline change points (PELT or binary segmentation, the caller's choice, with ruptures)" and write in parquet "one row per change point (time, segment means before and after)", plus "one receipt in the lab's shape (testlab/tools/receipt)" (the ask).

## Not its job
- Re-implementing change-point search: "Wrap the package thinly: never re-implement what it already does; the wrapper maps the lab's table to the package and the package's answer back to parquet" (the ask).
- Reading data any way but "a parquet table cut from the one big table ... through guard_v9g", or any day outside "only the 116 allowed coin-days Oct 2025 - Mar 2026, look-back and look-forward included"; "nothing from 1 Jun 2026 on; a disallowed day stops the run with an error" (the ask).
- Fixing coins or readings in the code: "Generic: any coins, any readings named by the caller" (the ask).
- Choosing the method for the caller: PELT or binary segmentation is "the caller's choice" (the ask).
- Writing a text document as output: "Output in parquet" (the ask).
- Growing beyond the ask: "Keep it small" (the ask).

## Who calls it
- The caller who asks "when did a series' behaviour change?" on "any numeric series the caller names", including the edge's own series (the ask), on the analysis shelf (the ask), run in "the analysis env testlab/.venv_analysis" (the ask).
