# ARCHITECTURE: predict_check V0.1 (BUILDER6, 7 Dec 2026; status: REGISTERED at B8, 8 Dec 2026)

## 1. Identity
| field | value |
|---|---|
| tool | predict_check (testlab/tools/predict_check) |
| version | V0.1 (first edition, no CHANGELOG yet) |
| area | test lab, analysis shelf |
| owner seat | BUILDER6 (keeper step B6) |
| reviewers | the keeper's B6 reviewer, then the tester (T3) and the judge |
| status | REGISTERED (B8); tests proven at T3, receipt receipts/receipts.parquet |
| asked by | ASK.md: |
| related | calls guard_v9g (subprocess) and testlab/tools/receipt (subprocess); imports alphalens-reloaded |

## 2. Purpose and scope
### 2.1 The question it answers
Does one reading rank the next move? IC per horizon, mean return by quantile, top-minus-bottom spread, turnover, decay (ASK.md line 1), and a per-coin time-series rank correlation.
### 2.2 What it does NOT do
It does not cut the table (the caller does, with one_table_v0_1.py), does not score a stored forecast (scoring_kit), does not judge luck over many tries (luck_fdr), and re-implements nothing alphalens does (ASK.md line 4).
### 2.3 Users and how they use it
| user | how | what they read |
|---|---|---|
| a lab member or study | the one command (section 7.1) | by_quantile.parquet, by_coin.parquet, the receipt |
### 2.4 Done means
The tester's tests pass at B7 and T3: a factor equal in rank to the next move gives IC 1, its reverse -1, the per-date IC equals a scipy.stats.spearmanr recount, a disallowed day stops the run (look-up row proof).

## 3. Requirements
### 3.1 Functional
| id | the tool must | test |
|---|---|---|
| F1 | give IC mean and std per horizon from alphalens factor_information_coefficient | tester's B7 tests |
| F2 | give mean return and turnover per horizon and quantile, spread and rank autocorrelation per horizon | tester's B7 tests |
| F3 | give Spearman rho per coin and horizon | tester's B7 tests |
| F4 | stop with an error, no parquet, receipt FAIL, on a disallowed coin-day or a time on or after 2026-06-01 | tester's B7 tests |
| F5 | take off the cost on read when the caller asks (none, fixed from --round-trip and --round-trip-coin, table) | tester's B7 tests |
| F6 | write one receipt through the receipt tool | tester's B7 tests |
### 3.2 Non-functional
| id | need | target | measured by |
|---|---|---|---|
| N1 | speed | N/A: the ask sets no number ("Keep it small") | T3 |
| N2 | memory peak | N/A: the ask sets no number | T3 |
| N3 | disk written per run | two small parquet files and a receipt | T3 |
| N4 | cores | 1 | code (no workers) |
| N5 | same output every time | rows sorted by key columns | tester's re-run test |
| N6 | availability | N/A: not a service | |
| N7 | runs in testlab/.venv_analysis | the card's command | T3 |
### 3.3 Constraints
Python of testlab/.venv_analysis (set by the keeper); imports only alphalens, pandas, numpy, pyarrow, scipy, subprocess (card imports).
### 3.4 Owner laws that apply
"import them and make them work"; "everything stays in one big table"; nothing from 1 Jun 2026 on; a disallowed day stops the run with an error (ASK.md lines 3-10).

## 4. Context
```
 one big table --(caller cuts)--> IN.parquet --> [ predict_check ] --> by_quantile.parquet, by_coin.parquet, receipt
                                                    | subprocess: guard_v9g, receipt tool
```
| neighbour | direction | what passes | contract | owner seat |
|---|---|---|---|---|
| IN.parquet | in | coin, time, reading, move, optional cost columns | card input | caller |
| guard_v9g | call | coin-days, allowed or not | card command (--guard) | owner |
| receipt tool | call | the receipt fields | card receipt_fields | lab |
| OUT_DIR | out | two parquet files | card output_row | caller |

## 5. Data
### 5.1 Inputs
| input | setting key | path | format | size | checked how before start | rebuild if missing |
|---|---|---|---|---|---|---|
| the cut table | --input | caller's path | parquet | caller's | named columns exist and are numeric; every coin-day through the guard; no time on or after 2026-06-01 | the caller cuts it again |
### 5.2 Outputs
| output | where | format | fields | who reads it |
|---|---|---|---|---|
| by_quantile.parquet | --out | parquet | card output_row | caller |
| by_coin.parquet | --out | parquet | card output_row | caller |
| receipt | written by the receipt tool | parquet | card receipt_fields | lab |
### 5.3 Time
Every time is UTC; --time is read as int64 unix seconds of the minute end (a timestamp column is cast to seconds). A day follows the guard's day edges (d0, d0+86400]: a minute ending at 00:00 belongs to the day before (check_days). The forward return at horizon h is the sum of the next h one-minute moves after the reading minute (decisions.toml D1), so the reading never sees its own future; the tester's planted one-bar shift proves it (look-up row proof).
### 5.4 Empty values and refusals
| case | written | never |
|---|---|---|
| reading or forward return missing (a horizon past the coin's last row) | the row is dropped by alphalens | a filled value |
| a refused run | no parquet, receipt FAIL with the error text | a partial result |

## 6. Design
### 6.1 Layers
| layer | holds | input | output | contract |
|---|---|---|---|---|
| L0 helpers | num, whole, class Refused | values, a refusal | float, int, exit code and error text | no logic |
| L5 arguments | parse_args, horizons_of, settings | argv | namespace, horizons, grid, quantiles, round trips | refuses bad arguments (exit 2) |
| L2 read | numeric, read_input | --input | a pandas frame of the named columns (t as int64 unix seconds) | read only, pq.ParquetFile(...).read(columns=...) |
| L2 guard | check_days | coin-days with the guard's day edges (d0, d0+86400] | allowed or an error | guard run by subprocess (GUARD_CHILD), never imported |
| L3 compute | wide, forward_returns, grid_rows, run_alphalens, per_coin_rho, analyse | the frame | the quantities and the two tables | one definition each (6.3) |
| L4 write | fingerprint, find_lab_tool, write_receipt | L3 results | receipt through the receipt tool (subprocess) | the draft is removed after |
| L5 entry | run, main | arguments | both parquet files, exit code | refuses before any output |
### 6.2 Components
```
main -> parse_args -> horizons_of -> run: settings -> read_input -> check_days (subprocess guard)
     -> analyse: forward_returns (wide) -> grid_rows -> run_alphalens -> per_coin_rho
     -> pq.write_table by_quantile.parquet, by_coin.parquet -> write_receipt (find_lab_tool, fingerprint, subprocess receipt tool)
```
### 6.3 The quantity register
| quantity | defined in | unit | inputs |
|---|---|---|---|
| forward return | forward_returns | fraction | move, cost |
| ic_mean, ic_std | alphalens.performance.factor_information_coefficient | rank correlation | factor data |
| mean_return | alphalens.performance.mean_return_by_quantile | fraction | factor data |
| spread | alphalens.performance.compute_mean_returns_spread | fraction | mean returns |
| turnover | alphalens.performance.quantile_turnover | share | factor data |
| rank_autocorr | alphalens.performance.factor_rank_autocorrelation | rank correlation | factor data |
| rho | per_coin_rho (scipy.stats.spearmanr) | rank correlation | reading, forward return |
### 6.4 Processes, threads and limits
One process; two child processes (guard, receipt tool) run to completion through subprocess.
### 6.5 Errors, refusals and exit codes
| situation | what the tool does | exit code | logged where |
|---|---|---|---|
| missing or non-numeric column, grid not 1 or 5, bad argument, no rows | no parquet, receipt FAIL with the error | 2 | receipt, stderr |
| disallowed day, time on or after 2026-06-01, OUT_DIR already holds a result, guard or receipt tool failed | no parquet, receipt FAIL with the error | 3 | receipt, stderr |
| alphalens refuses | no parquet, receipt FAIL with its error | 4 | receipt, stderr |
| done | both files, receipt PASS | 0 | receipt |
### 6.6 Speed and memory design
Only the named columns are read; no cache.
### 6.7 Same output every time
Rows sorted by horizon, quantile and by coin, horizon; no wall clock in the parquet results.
### 6.8 Extension
N/A: one reading per run by the ask; a new statistic is another alphalens call in run_alphalens.

## 7. Interfaces
### 7.1 The one command
The card's command, word for word (answers.toml command):

`testlab/.venv_analysis/bin/python -B testlab/tools/predict_check/src/predict_check.py --input IN.parquet --reading R --move COL --horizons 1,5,15 --grid 1 --coin COL --time COL --guard GUARD.py --out OUT_DIR [--quantiles Q] [--cost none|fixed|table] [--round-trip FRACTION] [--round-trip-coin COIN=FRACTION ...] [--cost-buy COL --cost-sell COL] (lab ruling predict_check_1: with --cost fixed the round trips come in as arguments, --round-trip for every coin not named, default 0.0017, and --round-trip-coin for one coin, repeatable, no coin name in the code; the lab real command passes --cost fixed --round-trip-coin HYPE=0.0013; ask: for one reading and horizons the caller names, a fixed grid of 1 or 5 minutes the caller chooses, the coins as the cross-section, runs in the analysis env testlab/.venv_analysis, generic any coins and any readings named by the caller, cost on read when the caller asks. --guard is the path of guard_v9g, run as its own command through subprocess, never imported, so a test can give it a planted guard. alphalens is imported, as research rows libraries and outside found)`

Defaults in the code: --quantiles 5, --cost none, --round-trip 0.0017. Exit codes: 0 written (receipt PASS), 2 bad argument or input, 3 a disallowed day, a time on or after 2026-06-01, OUT_DIR already holding a result, or the guard or receipt tool failed, 4 alphalens refused.
### 7.2 Files and APIs other tools read
by_quantile.parquet and by_coin.parquet, columns as in the card output_row; key columns as in the card.
### 7.3 TOOL.json
N/A: the test lab keeps the command in the keeper's card.

## 8. Implementation
### 8.1 Language, runtime and packages
| item | version | pinned where |
|---|---|---|
| Python | of testlab/.venv_analysis | the keeper |
| alphalens-reloaded, pandas, numpy, pyarrow, scipy | as installed in testlab/.venv_analysis | the keeper |
### 8.2 Code rules
docs/CODING.md, the keeper's level-1 check (ruff, pyright), run with -B, no machine path in code.
### 8.3 Shared code and copies
N/A: the shared base holds nothing yet (look-up row shared_base); guard and receipt tool are run, not copied.

## 9. Where everything is placed
### 9.1 The home
```
testlab/tools/predict_check/
  ASK.md SCOPE.md ARCHITECTURE.md answers.toml decisions.toml
  src/predict_check.py
  tests/   (the tester's)
```
### 9.2 Outside the home
| what | where |
|---|---|
| outputs | the caller's --out |
| caches | none |

## 10. Settings
N/A: no settings file; every input is a command argument (section 7.1).

## 11. Running it on the Mac
### 11.1 Runner job
N/A: run as one command in the test lab.
### 11.2 Live services
N/A: not a service.

## 12. Tests
### 12.1 Unit tests per layer
Written by the tester at T2, before the code; not read by the builder before B7.
### 12.2 Proof of meaning
IC 1 for a factor equal in rank to the next move, -1 for its reverse; the per-date IC recounted with scipy.stats.spearmanr (look-up row proof).
### 12.3 Guards
| guard | shows | how | step and receipt |
|---|---|---|---|
| no future | no later minute used | planted one-bar shift changes the result | proven at T3, receipt receipts/receipts.parquet |
| day guard | disallowed day stops the run | planted guard via --guard | proven at T3, receipt receipts/receipts.parquet |
| lint and types | clean | keeper level 1 | B7 and T3, receipt receipts/receipts.parquet |
| mutants | tests catch faults | keeper T3 mutmut | proven at T3, receipt receipts/receipts.parquet |
### 12.4 Change and refactor gate
N/A: first edition.
### 12.5 Performance
Measured at T3 by the keeper.

## 13. Release and install
N/A: the keeper's B8 registers the tool; the volat_release seven steps are not part of the test lab flow.

## 14. Operations
### 14.1 Watching it
The receipt of each run.
### 14.2 Failure modes
| failure | how it is seen | what happens | what to do |
|---|---|---|---|
| disallowed day | receipt FAIL, error text | nothing written | cut the table to allowed days |
| alphalens refuses (too few rows) | receipt FAIL | nothing written | give more rows or fewer quantiles |
### 14.3 Runbook
The card's command; a re-run writes the same files.

## 15. Safety
The input is only read; data from 1 Jun 2026 on is refused; outputs go only to --out.

## 16. Documents of the tool
| file | holds |
|---|---|
| ASK.md | the ask |
| SCOPE.md | what it is and is not |
| ARCHITECTURE.md | this file |
| answers.toml | the contract |
| decisions.toml | the design decisions and their sources |

## 17. Decisions
| id | decision | why | source |
|---|---|---|---|
| D1 | forward return = sum of next h one-minute moves, given to alphalens as precomputed forward returns | ASK.md line 11 | decisions.toml |
| D2 | grid 1 or 5, else refused | ASK.md line 1 | decisions.toml |
| D3 | quantiles as the caller gives, else alphalens default | ASK.md line 4 (thin wrap) | decisions.toml |
| D4 | cost none, fixed (--round-trip-coin for a named coin, else --round-trip default 0.0017; lab command HYPE=0.0013), or table | ASK.md lines 11-12, ruling predict_check_1 | decisions.toml |
| D5 | per-coin rho by scipy.stats.spearmanr | ASK.md line 1 | decisions.toml |
| D6 | disallowed day stops the run | ASK.md lines 9-10 | decisions.toml |
| D7 | receipt counts and result | ASK.md line 13 | decisions.toml |

## 18. Words used
| word | means |
|---|---|
| reading | the caller's numeric column ranked across coins |
| horizon | minutes ahead the forward return covers |
| IC | the cross-section Spearman rank correlation of reading and forward return, per date |
| decay | ic_mean read across horizons |
| grid | the minutes used as dates, every 1 or 5 minutes |

## 19. Risks, open questions, what to revisit
| item | kind | when it is decided | who |
|---|---|---|---|
| decisions source the owner's yes (ASK.md); a choice beyond the ask's words needs a judge receipt | settled | B5 | owner |
| per-coin round trip matched by the coin column text against --round-trip-coin names (no coin name in code, ruling predict_check_1) | settled | B5 | lab owner |
| alphalens max_loss default may drop rows silently | risk | B7 | judge |

## 20. Release checklist
- [x] Every section filled or N/A with its reason
- [x] Every requirement has a passing test (proven at B7 and T3, receipt receipts/receipts.parquet)
- [x] Guards of 12.3 pass; mutants caught (proven at T3, receipt receipts/receipts.parquet)
- [x] Proof of meaning equal (proven at T3, receipt receipts/receipts.parquet)
- [ ] Registered by the keeper (B8: testlab/k check writes the row in the lab's tools index)
