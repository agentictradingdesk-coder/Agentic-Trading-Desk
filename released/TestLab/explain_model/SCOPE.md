# explain_model: scope

## Job
Given a fitted scikit-learn or LightGBM model and a parquet table cut from the one big table through the guard, answer "what drove a fitted model's answer, overall and for one minute?" by wrapping the shap package thinly to get SHAP values for the rows the caller names, and write in parquet one row per row and reading with its SHAP value, one row per reading with the mean absolute value, plus one receipt in the lab's shape (testlab/tools/receipt) (the ask).

## Not its job
- Choosing readings: it is "for explaining a model to the owner, never for choosing readings" (the ask).
- Re-implementing SHAP: "never re-implement what it already does; the wrapper maps the lab's table to the package and the package's answer back to parquet" (the ask).
- Fitting the model: it explains "a fitted model's answer" (the ask).
- Its own receipt shape: "one receipt in the lab's shape (testlab/tools/receipt)" (the ask).
- Reading days outside the allowed set: "only the 116 allowed coin-days Oct 2025 - Mar 2026, look-back and look-forward included; nothing from 1 Jun 2026 on; a disallowed day stops the run with an error" (the ask).
- Choosing coins or readings itself: "Generic: any coins, any readings named by the caller" (the ask).
- Choosing its own cost: a return after costs uses "measured round trip 0.17%, HYPE 0.13%; or the table's own per-minute \"cost to buy / sell $10k\" when the caller asks" (the ask).
- Output other than parquet: "Output in parquet" (the ask).
- Anything beyond the explanation: "Keep it small" (the ask).

## Who calls it
- A lab member explaining a model, the ask), as job J5 (explanation) of the analysis shelf ("Analysis shelf (\"import them and make them work\"", the ask), run in the analysis env testlab/.venv_analysis.
