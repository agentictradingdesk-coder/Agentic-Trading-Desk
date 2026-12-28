# perf_report: scope

## Job
Given a parquet table of paper trades or a daily return series, cut from the one big table through the guard, answer "how did a set of paper trades do?" by wrapping the quantstats package thinly to get its metrics (Sharpe, worst drawdown, hit rate, monthly table, worst day and week), and write parquet tables of the metrics and the monthly table plus one receipt in the lab's shape (testlab/tools/receipt) (the ask).

## Not its job
- Re-implementing a metric: "never re-implement what it already does; the wrapper maps the lab's table to the package and the package's answer back to parquet" (the ask).
- HTML as output: "parquet tables of the metrics and the monthly table (no HTML as the output; a chart file may be written beside it)" (the ask).
- Its own receipt shape: "one receipt in the lab's shape (testlab/tools/receipt)" (the ask).
- Reading days outside the allowed set: "only the 116 allowed coin-days Oct 2025 - Mar 2026, look-back and look-forward included; nothing from 1 Jun 2026 on; a disallowed day stops the run with an error" (the ask).
- Choosing coins or readings itself: "Generic: any coins, any readings named by the caller" (the ask).
- Choosing its own cost: a return after costs uses "measured round trip 0.17%, HYPE 0.13%; or the table's own per-minute \"cost to buy / sell $10k\" when the caller asks" (the ask).
- Anything beyond the report: "Keep it small" (the ask).

## Who calls it
- A lab member who asks "how did a set of paper trades do?" (the ask), as job J13 of the analysis shelf ("Analysis shelf (\"import them and make them work\"", the ask), run in the analysis env testlab/.venv_analysis.
