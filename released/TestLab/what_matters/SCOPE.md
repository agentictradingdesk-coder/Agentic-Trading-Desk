# what_matters: scope

## Job
Answer "which readings matter once copies are handled?" by "Clustered permutation importance: shuffle all readings of one cluster together (clusters from same_readings' output) inside time-ordered cross-validation with a gap between train and test (purged), with a scikit-learn model the caller names", writing in parquet "one row per cluster and fold with the drop in score, and the mean and spread per cluster", "plus one receipt in the lab's shape (testlab/tools/receipt)" (the ask).

## Not its job
- Finding the clusters: they come in "from same_readings' output" (the ask); it does not group readings itself.
- Re-implementing the model or the importance method: "Wrap the package thinly: never re-implement what it already does; the wrapper maps the lab's table to the package and the package's answer back to parquet" (the ask). The model is "a scikit-learn model the caller names" (the ask); it does not pick one.
- Choosing coins or readings: "Generic: any coins, any readings named by the caller" (the ask).
- Reading any data but "a parquet table cut from the one big table ... through guard_v9g", "only the 116 allowed coin-days Oct 2025 - Mar 2026, look-back and look-forward included; nothing from 1 Jun 2026 on" (the ask). "a disallowed day stops the run with an error" (the ask), never a skip.
- Setting costs other than the ask's: "measured round trip 0.17%, HYPE 0.13%; or the table's own per-minute 'cost to buy / sell $10k' when the caller asks" (the ask).
- Writing a text document as output: "Output in parquet" (the ask).
- Growing beyond the job: "Keep it small" (the ask).

## Who calls it
- The analysis shelf: "Analysis shelf ('import them and make them work' ... section 2 job J5 and section 5)", run "in the analysis env testlab/.venv_analysis" (the ask).
- The caller who names the model, the coins and the readings: "with a scikit-learn model the caller names", "any coins, any readings named by the caller" (the ask).
- The tester's tests, through the keeper's steps (testlab/keeper/flow.toml).
