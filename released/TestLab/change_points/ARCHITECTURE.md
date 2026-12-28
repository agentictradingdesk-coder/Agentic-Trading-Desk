# ARCHITECTURE: change_points V0.2 (BUILDER, 2026-12-08; status: DRAFT)

Sources: the card (ask, rules, lessons, imports, runs, command, input, output_row, receipt_fields, real_days), lab owner ruling 1 (testlab/rulings/change_points_1.md, the end of ASK.md), decisions.toml (each decision cites the ruling or the owner's yes), the B3 look-up rows.

## 1. Identity
| field | value |
|---|---|
| tool | change_points (testlab/tools/change_points) |
| version | V0.2 (rewritten to ruling 1) |
| area | test lab, analysis shelf |
| owner seat | BUILDER (code), TESTER (tests) |
| reviewers | the keeper's step reviews and the B7 judge |
| status | DRAFT |
| asked by | (ask) |
| related | reads cuts made by testlab/keeper/make_real_cut.py; runs testlab/tools/receipt as its own command |

## 2. Purpose and scope
### 2.1 The question it answers
When did a series' behaviour change: offline change points, PELT or binary segmentation with ruptures, on one numeric cut column named by --column (ask; ruling point 6).
### 2.2 What it does NOT do
Picks no method, penalty or number of breaks; builds no series (no rank correlation, no return after costs: the caller adds such a column to its cut, ruling point 6); reads no store and runs no guard_v9g (ruling points 1 and 2); re-implements no search.
### 2.3 Users and how they use it
| user | how | what they read |
|---|---|---|
| lab members, studies | the one command, in testlab/.venv_analysis | change_points.parquet and the receipt |
### 2.4 Done means
The tester's tests pass at B7, with at least one test_real_* on the real cuts, none failed or skipped.

## 3. Requirements
### 3.1 Functional
| id | the tool must | test |
|---|---|---|
| F1 | run rpt.Pelt or rpt.Binseg as --method says, with --model and --min-size, predict with --pen or --n-bkps (exactly one) | T2 tests |
| F2 | write one row per change point: coin, minute_t (int64), mean_before, mean_after | T2 tests |
| F3 | treat each input cut file as one series in minute_t order, leaving out rows whose --column value is empty | T2 tests, test_real_* |
| F4 | refuse any input with a minute_t at or after 1780272000, nonzero exit, message naming the minute, before any value is used | planted-guard test |
| F5 | write one receipt through the receipt tool, PASS or FAIL | T2 tests |
### 3.2 Non-functional
| id | need | target | measured by |
|---|---|---|---|
| N1 | speed | N/A: the ask sets none; the keeper's limits hold | testlab/k test |
| N2 | memory | N/A: one coin-day cut, about 1440 rows, at a time | not measured |
| N3 | disk | one small parquet plus one receipt | OUT_DIR |
| N4 | cores | 1 | no workers |
| N5 | same output every time | rows sorted by coin, minute_t | a re-run test if written |
| N6 | availability | N/A: not a service | |
### 3.3 Constraints
testlab/.venv_analysis; imports ruptures, numpy, pyarrow, subprocess plus the standard library (B4); parquet in, parquet out.
### 3.4 Owner laws that apply
nothing from 1 Jun 2026 on (R12); wrap the package thinly (ask); ruling 1.

## 4. Context
```
 make_real_cut.py (through guard_v9g) gives CUT_COIN_DAY.parquet files
 the cuts, named with --input, are read by [ change_points ]
 change_points writes OUT_DIR/change_points.parquet, then the receipt through the receipt tool (subprocess)
```
| neighbour | direction | what passes | contract | owner seat |
|---|---|---|---|---|
| cut files | in | coin, minute_t, the --column series | ruling point 1 | the caller |
| receipt tool | out | the receipt fields | testlab/tools/receipt | the lab |

## 5. Data
### 5.1 Inputs
| input | setting key | path | format | size | checked before start | rebuild if missing |
|---|---|---|---|---|---|---|
| cut files | --input, one or more | e.g. testlab/real_cases/cuts/CUT_SOL_20251014.parquet | parquet | one coin-day each | coin string, minute_t int64, --column numeric; no minute_t at or after 1780272000 | make_real_cut.py |
### 5.2 Outputs
| output | where | format | fields | who reads it |
|---|---|---|---|---|
| change_points.parquet | --out OUT_DIR | parquet | coin string, minute_t int64, mean_before float64, mean_after float64 | the caller |
| receipt | OUT_DIR, by the receipt tool | parquet | the card's receipt_fields | the lab |
### 5.3 Time
minute_t, int64 unix seconds, the minute end, read and written as stored; no other time column is read or written (ruling point 3). The cut maker already holds the guard's day edges (d0, d0+86400].
### 5.4 Empty values and refusals
| case | written | never |
|---|---|---|
| a --column value empty | the row is left out of the series | a filled zero |
| a series with no change point | no row | a made-up row |
| no change point in any series | change_points.parquet with zero rows | no file |
| a refused run | receipt FAIL with the error, no change_points.parquet, nonzero exit | a partial output |

## 6. Design
### 6.1 Layers
| layer | holds | input | output | contract |
|---|---|---|---|---|
| L1 arguments | argparse | command line | options | exactly one of --pen/--n-bkps, method pelt or binseg |
| L2 reader | pq.ParquetFile(path).read(columns=[coin, minute_t, column]) | each --input | columns as stored | read only, types checked |
| L3 lock | max minute_t against 1780272000 | L2 | ok or an error naming the minute | before any value is used |
| L4 compute | drop empty values, sort by minute_t, ruptures fit and predict, segment means with numpy | one series | change point rows | ruptures does the search |
| L5 writers | change_points.parquet, the receipt command | rows | files | parquet only |
### 6.2 Components
```
main: parse_args, input_fp, arg_faults, then for each input read_cut (schema_faults) and late_minutes;
      on any fault write_receipt(draft_row FAIL) and exit 2;
      else search (series, find_points per cut), write change_points.parquet, write_receipt(draft_row PASS)
write_receipt: draft parquet, then the receipt tool (find_receipt_tool, ancestors) run through subprocess; sha16 for tool_fp
```
All of it is in the one file src/change_points.py.
### 6.3 The quantity register
| quantity | defined in | unit | inputs | name |
|---|---|---|---|---|
| segment mean | change_points.find_points | the column's units | series, breakpoints | decisions.toml |
### 6.4 Processes
One process; one child command (receipt), waited on.
### 6.5 Errors and exit codes
| situation | what the tool does | exit code | logged where |
|---|---|---|---|
| refused input, option or minute | no change_points.parquet, receipt FAIL, message on stderr | 2 | receipt, stderr |
| the receipt tool exits non-zero | its stderr passed on | 3 | stderr |
| done | change_points.parquet and receipt PASS | 0 | receipt |
### 6.6 Speed and memory
Only three columns read; one series in memory at a time.
### 6.7 Same output every time
Rows sorted by coin, minute_t; no wall clock in change_points.parquet.
### 6.8 Extension
A new method is one more --method value mapped to its ruptures class in one place.

## 7. Interfaces
### 7.1 The one command
The card's command, word for word:

testlab/.venv_analysis/bin/python -B testlab/tools/change_points/src/change_points.py --input CUT.parquet [--input CUT2.parquet ...] --column COL --method pelt|binseg --model l2|l1|rbf --min-size M (--pen P | --n-bkps K) --out OUT_DIR (ruling: testlab/rulings/change_points_1.md point 6, the series is one numeric cut column named by --column, a rolling rank correlation is a column the caller adds to its own cut first; point 1, the tool reads cut files the caller names, one parquet per coin-day; point 2, no --guard argument and guard_v9g is never run. Ask: offline change points, PELT or binary segmentation, the caller choice, with ruptures, runs in testlab/.venv_analysis. --method pelt runs rpt.Pelt and binseg rpt.Binseg, --model and --min-size go to it as they are, --pen goes to predict(pen=) and --n-bkps to predict(n_bkps=), exactly one of the two is required, decisions.toml)

| subcommand | does | arguments | writes | exit codes |
|---|---|---|---|---|
| (one) | the whole run, src/change_points.py main | the card's command line | OUT_DIR/change_points.parquet and the receipt | 0 written / 2 refused / 3 the receipt tool failed |
### 7.2 Files other tools read
change_points.parquet (section 5.2) and the receipt.
### 7.3 TOOL.json
N/A: the test lab keeps the command on the card.

## 8. Implementation
### 8.1 Packages
| item | version | pinned where | licence |
|---|---|---|---|
| Python, ruptures, numpy, pyarrow | as in testlab/.venv_analysis | the keeper | PSF / BSD / BSD / Apache |
### 8.2 Code rules
docs/CODING.md, the card's rules and lessons; -B; pyright and ruff clean.
### 8.3 Shared code
N/A: no copies; the receipt tool is run as a command.

## 9. Where everything is placed
### 9.1 The home
```
testlab/tools/change_points/
  SCOPE.md ARCHITECTURE.md answers.toml decisions.toml
  src/change_points.py
  tests/   (the tester's)
```
### 9.2 Outside the home
| what | where |
|---|---|
| outputs | the caller's --out OUT_DIR |

## 10. Settings
N/A: all are command-line arguments.

## 11. Running it on the Mac
### 11.1 Runner job
N/A: run by the caller or the keeper's tests.
### 11.2 Live services
N/A.

## 12. Tests
### 12.1 Unit tests
The tester's T2 tests, each named with what it proves.
### 12.2 Proof of meaning
Planted step series with known breaks and levels (B3 proof row): found minutes and segment means equal the planted ones.
### 12.3 Guards
| guard | proves | how |
|---|---|---|
| real data | runs on the real cuts | test_real_* on CUT_SOL_20251014 and the BTC, ETH, HYPE cuts |
| second lock | refuses minute_t from 1780272000 | planted-guard test |
| types | zero errors | pyright in testlab/k check |
| mutants | tests catch planted faults | the keeper's mutmut |
### 12.4 Change gate
The B5 rewrite to ruling 1; tests follow at T2.
### 12.5 Performance
N/A: no target.

## 13. Release and install
N/A here: B8 registers with the keeper; a release is the owner's.

## 14. Operations
### 14.1 Watching it
The receipt of each run.
### 14.2 Failure modes
| failure | how it is seen | what happens | what to do |
|---|---|---|---|
| ruptures not importable | receipt FAIL | no output | run in testlab/.venv_analysis |
| minute_t from 1 Jun 2026 | receipt FAIL, minute named | no output | cut allowed days only |
### 14.3 Runbook
The card's command line, once per run.

## 15. Safety
Inputs only read; nothing deleted; nothing from 1 Jun 2026 on.

## 16. Documents of the tool
| file | holds |
|---|---|
| SCOPE.md | what it is and is not |
| ARCHITECTURE.md | this file |
| decisions.toml | each decision with its source |

## 17. Decisions
| id | decision | why | owner ruling |
|---|---|---|---|
| D1 | input = cut files named with --input, coin, minute_t, --column read as stored | ruling point 1 | ruling: testlab/rulings/change_points_1.md |
| D2 | no --guard; minute_t at or after 1780272000 refused, minute named | ruling point 2 | same |
| D3 | minute_t int64 is the only time column | ruling point 3 | same |
| D4 | series = one numeric column, no series built by the tool | ruling point 6 | same |
| D5 | output coin, minute_t, mean_before, mean_after | ruling point 6 | same |
| D6 | each cut file one series, empty values left out | ruling points 1 and 4 | same |
| D7 | ruptures does the search with the caller's settings | ask: wrap thinly | |
| D8 | minute_t = row at the breakpoint index; plain segment means | ruptures end indices | same |
| D9 | receipt counts and PASS rule | ask: lab receipt | same |

## 18. Words used
| word | means |
|---|---|
| series | the --column values of one cut file, in minute_t order, empty ones left out |
| change point | a ruptures breakpoint index before the last, the first row of a new segment |
| cut | one parquet per coin-day made by make_real_cut.py |

## 19. Risks, open questions, what to revisit
| item | kind | when decided | who |
|---|---|---|---|
| exit code 2 for a refused run, 3 for a failed receipt tool; the card says only nonzero | settled | B7 | the tests |
| the J1 claims still name the old --rank-corr and --gaps; they need a redo at J1 | risk | J1 | the tester |

## 20. Release checklist
- [ ] Every section filled or N/A with its reason
- [ ] Every functional requirement has a passing test
- [ ] Guards of 12.3 pass; mutants caught
- [ ] Proof of meaning: planted breaks found
- [ ] Docs of section 16 up to date
- [ ] Reviews answered point by point
- [ ] B8 registered
