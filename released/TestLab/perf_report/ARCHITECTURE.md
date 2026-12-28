# ARCHITECTURE: perf_report V0.1 (builder6, 7 Dec 2026; B8 register by builder4, 8 Dec 2026)

Sources: ASK.md, answers.toml (B5), decisions.toml, B3 rows and B4 imports (testlab/k page).

## 1. Identity
| field | value |
|---|---|
| tool | perf_report, V0.1, test lab analysis shelf (ASK.md job J13) |
| seats | builder6 (B steps), tester (T steps), reviewer each step, judge (J1) |
| asked by | (ASK.md) |
| related | guard_v9g and testlab/tools/receipt, each run as its own command |

## 2. Purpose and scope
### 2.1 The question it answers
How did a set of paper trades do: Sharpe, worst drawdown, hit rate, monthly table, worst day and week, from quantstats, as parquet (ASK.md line 1).
### 2.2 What it does NOT do
No HTML, no metric re-implemented (ASK.md: "never re-implement"), no cutting of the big table, no trade simulation.
### 2.3 Users and how they use it
Crew and the owner run the one command (7.1) and read metrics.parquet, monthly.parquet, the receipt.
### 2.4 Done means
Every tester test passes at B7, test_real_* included.

## 3. Requirements
### 3.1 Functional
| id | the tool must | source |
|---|---|---|
| F1 | turn trades into a daily series on entry days, no zero days; or take a daily series as given | D1 |
| F2 | read trade returns as after costs; cost only with --gross (round trips from --round-trip and --round-trip-coin) or --cost-buy/--cost-sell | D2, D3 |
| F3 | write metrics.parquet: sharpe, max_drawdown, win_rate (hit rate = share of days above 0), worst_day, worst_week | D4, D5 |
| F4 | write monthly.parquet from quantstats.stats.monthly_returns | D4 |
| F5 | stop on a day the guard_v9g at --guard disallows or a row on or after 1 Jun 2026 | D6 |
| F8 | hold no machine path and no coin name in the code: guard path and round trips come as arguments | ruling perf_report_1 (R7, R13) |
| F6 | write one receipt through the receipt tool | D7 |
| F7 | on a refusal: no metrics files, FAIL receipt, exit non-zero | answers.toml output_row |
### 3.2 Non-functional
Speed: seconds per small table (testlab/k test). Memory: whole table in pandas. Disk: two small parquet files and a receipt. One core. Same output on a re-run. Availability: N/A, not a service.
### 3.3 Constraints
testlab/.venv_analysis (ASK.md); imports quantstats, pandas, pyarrow, subprocess (B4); nothing from 1 Jun 2026 on.
### 3.4 Owner laws that apply
"Wrap the package thinly", "everything stays in one big table", "Keep it small" (ASK.md).

## 4. Context
caller's parquet -> perf_report (calls guard_v9g, receipt tool) -> metrics.parquet, monthly.parquet, receipt.

## 5. Data
### 5.1 Inputs
TABLE.parquet (--input), only read; columns named by --time, --ret, --coin, --cost-buy, --cost-sell (answers.toml input). --guard: path of guard_v9g.py (guard_v8 from the same folder if needed). --round-trip FRACTION (default 0.0017) and --round-trip-coin COIN=FRACTION (repeatable), used with --gross.
### 5.2 Outputs
metrics.parquet (metric, value, n_days); monthly.parquet (year, month, ret); receipt (answers.toml receipt_fields).
### 5.3 Time
UTC; a trade's day is the UTC day of its entry time (D1). No look-ahead.
### 5.4 Empty values and refusals
Missing column, empty table, disallowed day, row on or after 1 Jun 2026, quantstats error: FAIL receipt with the error, no metrics files.

## 6. Design
### 6.1 Layers
parse_args (guard path, round trips) -> read_table (pyarrow) -> check_days (the --guard guard_v9g by subprocess) -> daily_series (D1-D3) -> metrics_rows, monthly_rows (quantstats.stats only) -> write_outputs, write_receipt (receipt tool by subprocess) -> main.
### 6.2 Components
One file, src/perf_report.py, with the functions of 6.1.
### 6.3 The quantity register
daily return (fraction, daily_series, D1-D3); sharpe, max_drawdown, win_rate, worst_day, worst_week, monthly ret (quantstats.stats, D4, D5).
### 6.4 Processes, threads and limits
One process, two child commands waited on.
### 6.5 Errors, refusals and exit codes
0 when both files and a PASS receipt are written; non-zero on any refusal or failure (answers.toml). The exact non-zero value: section 19.
### 6.6 Speed and memory design
Whole table in memory; no cache.
### 6.7 Same output every time
Rows in D4 metric order and by year, month; no wall clock in the parquet files.
### 6.8 Extension
A new metric is one more quantstats.stats call.

## 7. Interfaces
### 7.1 The one command
The card's one command (answers.toml command), word for word:

testlab/.venv_analysis/bin/python -B testlab/tools/perf_report/src/perf_report.py --input TABLE.parquet --kind trades|daily --time COL --ret COL [--coin COL] --guard GUARD_V9G.py [--gross [--round-trip FRACTION] [--round-trip-coin COIN=FRACTION ...]] [--cost-buy COL --cost-sell COL] --out OUT_DIR (lab ruling perf_report_1: the guard path and the round trips come in as arguments, no path or coin name in the code; the lab real command passes --gross --round-trip-coin HYPE=0.0013; ask: From a table of trades or a daily return series, quantstats metrics, runs in the analysis env testlab/.venv_analysis; the caller names the columns, ask: Generic: any coins, any readings named by the caller)

Its arguments: --input, --kind trades or daily, --time, --ret, --coin, --guard, --gross, --round-trip, --round-trip-coin, --cost-buy, --cost-sell, --out. The lab real command passes --gross --round-trip-coin HYPE=0.0013.
### 7.2 Files and APIs other tools read
metrics.parquet, monthly.parquet (answers.toml output_row).
### 7.3 TOOL.json
N/A: the contract is answers.toml.

## 8. Implementation
### 8.1 Language, runtime and packages
Python in testlab/.venv_analysis; quantstats, pandas, pyarrow as installed there.
### 8.2 Code rules
docs/CODING.md; -B; pyright and ruff clean.
### 8.3 Shared code and copies
N/A: the shared base is empty (B3).

## 9. Where everything is placed
### 9.1 The home
testlab/tools/perf_report/: ASK.md, SCOPE.md, ARCHITECTURE.md, answers.toml, decisions.toml, src/perf_report.py, tests/.
### 9.2 Outside the home
Run outputs in OUT_DIR given by the caller; no caches, no live outputs, no runner jobs.

## 10. Settings
N/A: every input is a command argument.

## 11. Running it on the Mac
### 11.1 Runner job
N/A: run by the caller.
### 11.2 Live services
N/A: none.

## 12. Tests
### 12.1 Unit tests per layer
The tester's, at T2, with test_real_* on the real sample.
### 12.2 Proof of meaning
Known-answer series by hand and quantstats called directly (B3 proof row).
### 12.3 Guards
testlab/k check level 1; mutants at T3.
### 12.4 Change and refactor gate
N/A: first edition.
### 12.5 Performance
testlab/k test time.

## 13. Release and install
testlab/k register at B8.

## 14. Operations
### 14.1 Watching it
The receipt of each run.
### 14.2 Failure modes
Bad input or a refused day: FAIL receipt, nothing else written; fix the table or cut it through guard_v9g.
### 14.3 Runbook
The command of 7.1.

## 15. Safety
Input only read; nothing deleted; nothing from 1 Jun 2026 on read.

## 16. Documents of the tool
SCOPE.md, ARCHITECTURE.md, answers.toml (contract), decisions.toml (decisions and sources).

## 17. Decisions
| id | decision | source |
|---|---|---|
| D1 | a trade counts on its UTC entry day; no zero days; same-day combining open (19) | the owner, choice 1 |
| D2 | trade returns read as after costs | same, choice 3 |
| D3 | cost only with --gross (--round-trip-coin for a named coin, else --round-trip default 0.0017; lab command HYPE=0.0013) or --cost-buy/--cost-sell ((buy+sell)/10000) | owner yes, ruling perf_report_1 |
| D4 | sharpe rf 0, 365 periods, annualised; other quantstats defaults; worst_week = worst by week |, choice 2 |
| D5 | hit rate = quantstats win_rate on days: share of days above 0, not of trades | owner yes |
| D6 | coin-days to the guard_v9g at --guard; stop on a disallowed day or 1 Jun 2026 on | owner yes, ruling perf_report_1 |
| D7 | receipt counts as answers.toml; PASS when both files written | owner yes |
| D8 | no chart file | owner yes |

## 18. Words used
daily series: one return per UTC day with a trade, a fraction. trade return: one paper trade's return, a fraction. round trip: a buy and a sell together. hit rate: share of days above 0.

## 19. Risks, open questions, what to revisit
| item | who decides |
|---|---|
| how trades entered on the same day combine into one day return (sum, compound, mean): owner did not say | the judge at J1, receipt R-number at B7 |
| pass_line text and pass_line_utc of the receipt | the judge |
| the exact non-zero exit code(s) | the judge |
| no zero days raises win_rate and Sharpe against a calendar series (owner choice 1) | decided by the owner |

## 20. Release checklist
- [ ] Every section filled or N/A
- [ ] Every requirement tested (B7)
- [ ] Guards pass, mutants caught (T3)
- [ ] Proof of meaning equal
- [ ] Registered (B8)
