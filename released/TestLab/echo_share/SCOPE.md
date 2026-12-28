# echo_share: scope

## Job
Given a parquet table cut from the one big table and the event-time columns the caller names (one or several streams), fit Hawkes processes with the package tick and write parquet with one row per stream (baseline rate, branching ratio) and one row per pair of streams (cross-excitation), plus one receipt in the lab's shape (ask: "Fits Hawkes processes with tick to event times the caller names (one or several streams)", "one row per stream with baseline rate, branching ratio (the share of self-triggered events), and one row per pair with the cross-excitation").

## Not its job
- Re-implementing the Hawkes fit or anything else tick already does: it only maps the lab's table to tick and tick's answer back to parquet (ask: "Wrap the package thinly: never re-implement what it already does; the wrapper maps the lab's table to the package and the package's answer back to parquet").
- Reading any day outside the 116 allowed coin-days Oct 2025 - Mar 2026, look-back and look-forward included; a disallowed day stops the run with an error, not a skip (ask: "only the 116 allowed coin-days Oct 2025 - Mar 2026, look-back and look-forward included", "a disallowed day stops the run with an error").
- Reading anything from 1 Jun 2026 on (ask: "nothing from 1 Jun 2026 on").
- Reading the data any way but through the one big table's reader and guard_v9g (ask: "read with ONE_PLACE/code/one_table_v0_1.py) through guard_v9g").
- Choosing coins, streams or readings itself: the caller names them (ask: "Generic: any coins, any readings named by the caller").
- Making its own cost: a return after costs, where needed, uses the measured round trip (0.17%, HYPE 0.13%) or the table's own per-minute cost when the caller asks (ask: "measured round trip 0.17%, HYPE 0.13%; or the table's own per-minute \"cost to buy / sell $10k\" when the caller asks").
- Making its own receipt shape: it uses the lab's receipt tool (ask: "plus one receipt in the lab's shape (testlab/tools/receipt)").
- Writing a text document as output (ask: "Output in parquet").
- Growing beyond the wrap (ask: "Keep it small").

## Who calls it
- the owner's analysis shelf, job J9, to see how much of an event stream is echoes of itself and whether one stream excites another (ask: "Analysis shelf", "section 2 job J9", "Question: how much of an event stream is echoes of itself, and does one stream excite another (coins, venues)?").
- Any lab member who names a table cut from the one big table and its event-time columns (ask: "Generic: any coins, any readings named by the caller").
- The tester's tests, run in the analysis env (ask: "Runs in the analysis env testlab/.venv_analysis (the keeper sets it)").
