# luck_fdr: scope

Every line below quotes or follows testlab/tools/luck_fdr/ASK.md, and nothing else.

## Job
For "a table of results with their p-values or t-statistics", with "N read from the pass-line ledger (testlab/tools/passline_ledger), never typed by hand", apply "Benjamini-Yekutieli (safe under dependence) and Benjamini-Hochberg at the caller's rate with statsmodels multipletests", mark "the t > 3 bar (Harvey, Liu, Zhu 2016)", and write "one row per result with raw p, corrected p, kept by each rule" in parquet, "plus one receipt in the lab's shape (testlab/tools/receipt)" (ask, lines 1 and 12-13).

## Not its job
- It does not compute the corrections itself: "Wrap the package thinly: never re-implement what it already does" and "Package: statsmodels" (ask, lines 2 and 4-5).
- It does not take N from the caller or the code: N is "read from the pass-line ledger (testlab/tools/passline_ledger), never typed by hand" (ask, line 1).
- It does not choose the rate: the rules run "at the caller's rate" (ask, line 1).
- It does not make the results it judges: its input is "a table of results with their p-values or t-statistics" (ask, line 1).
- It does not cut or keep its own copy of the data: input comes "cut from the one big table ... through guard_v9g", "only the 116 allowed coin-days Oct 2025 - Mar 2026"; "nothing from 1 Jun 2026 on; a disallowed day stops the run with an error" (ask, lines 6-10).
- It does not write text as its output: "Output in parquet" (ask, line 12).
- It does not grow past the ask: "Keep it small" (ask, line 13).

## Who calls it
A caller who asks "which of N results survive once every try is counted?" (ask, line 1), running it as one command in "the analysis env testlab/.venv_analysis (the keeper sets it)" (ask, line 6).
