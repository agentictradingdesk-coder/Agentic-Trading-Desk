# lead_lag: scope

Every line below quotes or follows testlab/tools/lead_lag/ASK.md, and nothing else.

## Job
For the pairs of series the caller names, compute the "Cross-correlation of one-minute (or finer, as the table allows) moves at lags the caller names, per month and per half of the span, with the lag of the peak", and write it to parquet as "one row per pair, lag and month; one row per pair with the peak lag and its stability across months", plus "one receipt in the lab's shape (testlab/tools/receipt)" (ask, lines 1 and 12-13).

## Not its job
- It does not pick the pairs, the readings or the lags: "Generic: any coins, any readings named by the caller" and "at lags the caller names" (ask, lines 1 and 10).
- It does not use an outside package for the scan: "Package: none (in-house, on DuckDB or Polars)" (ask, line 2).
- It does not cut or keep its own copy of the data: its input is "a parquet table cut from the one big table ... through guard_v9g" (ask, lines 6-8).
- It does not run on any day outside "the 116 allowed coin-days Oct 2025 - Mar 2026, look-back and look-forward included", nor on anything "from 1 Jun 2026 on": "a disallowed day stops the run with an error" (ask, lines 9-10).
- It does not write text as its output: "Output in parquet" (ask, line 12).
- It does not grow past the ask: "Keep it small" (ask, line 13).

## Who calls it
A caller who asks "does one series move before another (BTC on Binance before a coin on Hyperliquid), by how much and is it stable?" (ask, line 1), running it as one command in "the analysis env testlab/.venv_analysis (the keeper sets it)" (ask, line 6), on a parquet table cut through guard_v9g (ask, lines 6-8).
