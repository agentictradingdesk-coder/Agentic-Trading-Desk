# Card: trade.py

- level: C

## Purpose
The owner's money count (book Part 6): turns a forecast try into trades with a stop and every cost, decides which drops
to take, and prints the owner's bars. A fault here shows money that is not there, or hides a loss larger than a trade
was allowed to lose, and the owner acts on it.

## Requirements
- R1: The tool shall charge each fill the fee on its own amount (the entry fee on the money paid, the exit fee on the money the sale brings in), and half the spread on each side (bought higher, sold lower).
- R2: The tool shall place a stop under every trade at stop_sigmas usual hourly moves below the price paid, and when the next hour's low reaches it, sell at the stop less stop_slip_pct.
- R3: The tool shall record for every trade its worst loss known in advance (the stop, the slip, the exit half spread, both fees), and no trade it counts shall lose more; the recorded figure is rounded up, never down.
- R4: The tool shall take a trade only when the forecast times U plus one minus the forecast times D is above min_expected_pct.
- R5: The tool shall write each trade's reason from what was known at the entry: the forecast, the expected money, U, D and the readings.
- R6: The tool shall count the rival, every sharp drop whose result can be known, with the same stop, exit and costs, beside every result, also when the forecast takes no trade.
- R7: The tool shall measure a coin's usual hourly move for the stop on the months before the trade's month only, from prices exactly one hour apart, and take no trade when those months hold too few such moves.
- R8: The tool shall refuse a try whose saved command is not this study's walk-forward command for that same try, or whose model is not the one its walk used (the command, the same set of files the model may read, a .py added beside it or gone being a change, and every file's bytes as in results/run_NNN_model.sha256; a try without that record is refused).
- R9: The tool shall settle a trade only at the price of exactly the next hour and with that hour's low, and take no trade when either is missing.
- R10: The tool shall measure U and D only on earlier drops whose exit, and so whose outcome, was known before the trade's month began.
- R11: The tool shall rewrite the trades file on every run, so that a run with no trade leaves no earlier trades in it.

## Design
- inputs: the study's results/run_NNN.cmd (the model's command) and results/run_NNN_model.sha256 (the model its walk used); data/tables prices_*.csv (time, coin, price, low) and readings_*.csv, or --fresh with a folder and a first month; team.toml [trading]
- outputs: results/run_NNN_trades.csv (one row per taken trade: subject, when, month, reason, stop_pct, worst_known_pct, stopped, net_pct, net_usd); the bars printed
- reads: the study folder, the tables, team.toml
- writes: results/run_NNN_trades.csv only
- clock: a trade at hour t uses the price and readings at t, the forecast from a model trained on months before t's month, the usual move from months before, and U and D from drops whose exit was before the month began; the result uses the price at exactly t + 1 hour and that hour's low (known at t + 1)
- reuses: walk_forward.forecast_all, measures.forecast_cases_rows, measures.read_rows

## Hazards
- H1: take a trade | done when it should not be | a trade chosen with knowledge of later hours, money that will not come live | guard: R4, R7, R10
- H2: sell at the stop | not done when it should | a loss larger than the trade was allowed | guard: R2, R3, R9
- H3: charge the costs | not done when it should | money shown that the costs would take | guard: R1
- H4: write the reason | too early or too late | a reason written after the outcome, fitted to it | guard: R5
- H5: show the rival | not done when it should | a result judged without the plain alternative | guard: R6
- H6: count a try | done when it should not be | money counted for a program that was never this sealed try | guard: R8
- H7: settle a trade | too early or too late | a trade settled at a later price across a gap in the data | guard: R9
- H8: keep an old result | too long or too short | an empty run shows the earlier run's trades | guard: R11

## Review
- 2026-12-03 | Skeptic, rounds 1-23; pass called by the owner | 6930b78367846270 | PASS | reviews/skeptic/2026-12-03_pilot-tool-cards-PASS.md
