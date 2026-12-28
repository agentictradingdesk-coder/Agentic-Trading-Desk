# ARCHITECTURE: what_matters V0.1 (builder9, 7 Dec 2026; B8 by builder2, 8 Dec 2026; status: REGISTERED at B8)

## 1. Identity
| field | value |
|---|---|
| tool | what_matters (testlab/tools/what_matters) |
| version | V0.1, the first build |
| area | test lab, analysis shelf |
| owner seat | builder9 (builds), tester6 (tests), the step keeper (testlab/keeper/flow_one.toml) |
| reviewers | the keeper's independent review at each step, the judge at J1 |
| status | registered at B8; the code is src/what_matters.py (one file) |
| asked by | ASK.md: (analysis shelf, job J5) |
| related | input from same_readings (clusters); receipt tool testlab/tools/receipt run as its own command |

## 2. Purpose and scope
### 2.1 The question it answers
Which readings matter once copies are handled (ASK.md line 1): clustered permutation importance inside purged, time-ordered folds.
### 2.2 What it does NOT do
It does not make the clusters (same_readings does), does not cut the table or apply the guard (the caller does, through guard_v9g), does not pick a model, a fold count, a gap, a repeat count or a seed (the caller names each), and judges nothing (pass_line none, answers.toml receipt_fields).
### 2.3 Users and how they use it
| user | how | what they read |
|---|---|---|
| STRATEGY studies, Doc | the one command (answers.toml command) | folds.parquet, clusters.parquet, the receipt |
### 2.4 Done means
Every tester test passes at B7 and T3; on synthetic data a pure-noise cluster drops near zero and a duplicated reading's cluster keeps its importance (research row proof).

## 3. Requirements
### 3.1 Functional
| id | the tool must | test |
|---|---|---|
| F1 | shuffle all readings of one cluster together with one row order (decisions.toml D1); shuffled_drops | proven at T3, receipt receipts/receipts.parquet |
| F2 | cut folds with sklearn TimeSeriesSplit(n_splits=K, gap=G) on distinct minutes (D2); run_folds | proven at T3, receipt receipts/receipts.parquet |
| F3 | refuse G smaller than H for a forward-return target (D3); parse_args | proven at T3, receipt receipts/receipts.parquet |
| F4 | write folds.parquet and clusters.parquet as in answers.toml output_row, spread as D4; fold_table, cluster_table | proven at T3, receipt receipts/receipts.parquet |
| F5 | work out the return after costs on read (D5); with --cost fixed the round trip comes from --round-trip (required, no default) and --round-trip-coin COIN=FRACTION; no coin name in src/ (lab ruling what_matters_2); round_trips, return_target | proven at T3, receipt receipts/receipts.parquet |
| F6 | stop with an error and no output on a row outside ALLOWED.parquet or on/after 1 Jun 2026 (answers.toml input); check_days | proven at T3, receipt receipts/receipts.parquet |
| F7 | write one receipt through the receipt tool (answers.toml receipt_fields); write_receipt, find_receipt_tool | proven at T3, receipt receipts/receipts.parquet |
| V1 | the verdict on real days in both halves: judge/recount_real.py (the tester's, lab ruling what_matters_3), no ok column in the tool | proven at V1, receipt receipts/receipts.parquet |
### 3.2 Non-functional
| id | need | target | measured by |
|---|---|---|---|
| N1 | speed | N/A: the ask sets none; set by the tester if needed | T3 |
| N2-N4 | memory, disk, cores | N/A: the ask sets none; one process, the whole table in memory | - |
| N5 | same output every time | same seed gives byte-identical tables | T2 |
| N6 | availability | N/A: not a service | - |
| N7 | none | N/A | - |
### 3.3 Constraints
Runs in testlab/.venv_analysis (ASK.md); the B4 list is sklearn, numpy, pyarrow, subprocess, importlib, argparse; the code also imports the standard modules datetime, hashlib, json, math, os, sys and time (src/what_matters.py lines 6-22).
### 3.4 Owner laws that apply
"Wrap the package thinly: never re-implement what it already does" (ASK.md); nothing from 1 Jun 2026 on (ASK.md); "Keep it small" (ASK.md).

## 4. Context
```
 guard_v9g cut of the one big table + same_readings clusters --> [ what_matters ] --> folds.parquet, clusters.parquet, receipt --> studies
```
| neighbour | direction | what passes | contract | owner seat |
|---|---|---|---|---|
| caller's table | in | IN.parquet, ALLOWED.parquet | answers.toml input | caller |
| same_readings | in | CLUSTERS.parquet (reading, cluster) | answers.toml input | builder of same_readings |
| receipt tool | out | the receipt | testlab/tools/receipt | lab |

## 5. Data
### 5.1 Inputs
| input | argument | format | checked how before start |
|---|---|---|---|
| table | --table | parquet: coin, t, readings, target or move col, cost cols when --cost table | every CLUSTERS reading present, else error |
| clusters | --clusters | parquet: reading, cluster | read only |
| allowed days | --allowed-days | parquet: coin, day | every (coin, day of t) present and t before 1 Jun 2026, else error |
| round trips | --round-trip FRACTION, --round-trip-coin COIN=FRACTION (repeatable) | fractions (0.0017 = 0.17 percent) | with --cost fixed --round-trip is required; a bad COIN=FRACTION pair, or either one with --cost table, is an error |
### 5.2 Outputs
| output | where | format | fields |
|---|---|---|---|
| folds | OUT_DIR/folds.parquet | parquet | cluster, fold, n_train, n_test, base_score, drop_mean |
| clusters | OUT_DIR/clusters.parquet | parquet | cluster, n_readings, readings, drop_mean, drop_std, n_folds |
| receipt | written by the receipt tool | its parquet shape | answers.toml receipt_fields |
### 5.3 Time
t is the UTC minute; a day is the UTC date of t. Folds are time-ordered with a gap of G minutes (D2); with a forward return the gap must be at least H (D3), so no train target reaches the test minutes.
### 5.4 Empty values and refusals
| case | written | never |
|---|---|---|
| a row without all H next minutes | no target, left out of fit and score (D5) | a filled value |
| a score that cannot be worked out | drop_mean null, counted in n_fail | a zero |
| every row lacks a target | both tables with zero rows, receipt FAIL | an error with no receipt |

## 6. Design
### 6.1 Layers
| layer | holds | contract |
|---|---|---|
| L2 readers | read the three parquets with pyarrow | read only |
| L3 compute | target on read (D5), folds (D2, D3), fit, score, cluster shuffle (D1), means and spread (D4) | the model, the folds and the score are sklearn's |
| L4 writers | the two tables, then the receipt tool by subprocess | no table on an error |
| L5 entry | argparse, every argument required | errors before any output |
### 6.2 Components
One file src/what_matters.py: main -> parse_args (round_trips) -> load_model -> read_inputs (read_clusters, unix_seconds, check_days, column, return_target) -> run_folds (score, shuffled_drops) -> fold_table, cluster_table (written as folds.parquet, clusters.parquet) -> write_receipt (fingerprint, find_receipt_tool, the receipt tool by subprocess). A refusal raises Refused and main returns 2 before any output.
### 6.3 The quantity register
| quantity | function | unit |
|---|---|---|
| return after costs | return_target (D5) | percent |
| drop | shuffled_drops, called by run_folds (D1) | the scorer's unit |
| spread | cluster_table (D4) | the scorer's unit |
### 6.4 Processes
One process; one subprocess for the receipt tool, which must exit 0.
### 6.5 Errors and exit codes
| situation | does | exit |
|---|---|---|
| a missing input, column, disallowed day, date on/after 1 Jun 2026, G below H, a model not in sklearn, --cost fixed without --round-trip, a round-trip argument with --cost table | error, no output | 2 |
| the receipt tool fails | error | 3 |
| done | tables and receipt | 0 |
### 6.6 Speed and memory
The whole table in memory; the model is fitted once per fold, never per shuffle (D1).
### 6.7 Same output every time
One generator from the --seed via sklearn.utils.check_random_state; rows sorted by cluster then fold.
### 6.8 Extension
N/A: one job only ("Keep it small", ASK.md).

## 7. Interfaces
### 7.1 The one command
testlab/.venv_analysis/bin/python -B testlab/tools/what_matters/src/what_matters.py --table IN.parquet --clusters CLUSTERS.parquet --allowed-days ALLOWED.parquet --model sklearn.MODULE.CLASS --model-params PARAMS_JSON --target COL or --target-return-minutes H --move-col COL --cost fixed or table [--round-trip FRACTION] [--round-trip-coin COIN=FRACTION ...] --n-splits K --gap G --n-repeats R --seed S --scoring NAME --out OUT_DIR (ask: runs in the analysis env testlab/.venv_analysis, a scikit-learn model the caller names, any coins, any readings named by the caller, time-ordered cross-validation with a gap. Every file and every setting is an argument with no default, so the tool picks no model, no fold count, no gap, no repeat count, no seed and no cost itself. With --cost fixed, --round-trip FRACTION (no default, required: a run without it stops with an error, a non-zero exit and no tables) is the round trip of every coin not named, and --round-trip-coin COIN=FRACTION, given once per coin, sets one coin own round trip; the unit is a fraction (0.0017 = 0.17 percent). Either one given with --cost table stops the run with an error. The lab real command passes --cost fixed --round-trip 0.0017 --round-trip-coin HYPE=0.0013, and no coin name is in the code (lab ruling what_matters_2, decisions.toml D5). --scoring names a scikit-learn scorer, and when it is left out the model own score method is used, so the score is the package answer, never one the tool makes. The model class is loaded by importlib from the name the caller gives and must come from sklearn. The receipt tool is a lab tool run as its own command through subprocess, never imported, research row lab_tools and B4)

In the code: every argument required except --scoring (left out: the model's own score method) and the round trips: --round-trip is required with --cost fixed and refused with --cost table, --round-trip-coin is optional and repeatable. The lab's real command passes --cost fixed --round-trip 0.0017 --round-trip-coin HYPE=0.0013 (lab ruling what_matters_2).
### 7.2 Files other tools read
folds.parquet and clusters.parquet, columns in 5.2.
### 7.3 TOOL.json
N/A: the test lab keeps the contract in answers.toml.

## 8. Implementation
### 8.1 Packages
Python in testlab/.venv_analysis; scikit-learn 1.9.0 (research row libraries), numpy, pyarrow.
### 8.2 Code rules
docs/CODING.md, rules and lessons of B2; pyright and ruff through testlab/k check.
### 8.3 Shared code and copies
N/A: the shared base holds no function yet (research row shared_base).

## 9. Where everything is placed
### 9.1 The home
testlab/tools/what_matters/: ASK.md SCOPE.md answers.toml decisions.toml ARCHITECTURE.md, src/what_matters.py (the only file of src/), tests/ and judge/recount_real.py (the tester's), receipts/receipts.parquet (the keeper's).
### 9.2 Outside the home
OUT_DIR given by the caller.

## 10. Settings
N/A: no settings file; every setting is an argument (answers.toml command).

## 11. Running it on the Mac
N/A: run by the caller or the tests in the analysis env; no runner job, no service.

## 12. Tests
### 12.1 Unit tests
Written by tester6 at T2 before the code; not read by the builder before B7.
### 12.2 Proof of meaning
Research row proof: noise cluster near zero, duplicated reading keeps its cluster's importance, one-reading clusters checked against sklearn permutation_importance, no train row in the gap.
### 12.3 Guards
The keeper's level checks: ruff, pyright, R-rule scans, mutants (T3).
### 12.4 Change gate
N/A: first build.
### 12.5 Performance
N/A: no target set by the ask.

## 13. Release and install
N/A: the keeper's B8 registers the tool; the volat_release steps are not part of this lab's flow.

## 14. Operations
### 14.1 Watching it
The receipt of each run.
### 14.2 Failure modes
| failure | seen | what to do |
|---|---|---|
| input missing or disallowed day | exit 2, message | fix the caller's cut |
| receipt tool fails | exit 3 | check testlab/tools/receipt |
### 14.3 Runbook
The one command in answers.toml.

## 15. Safety
Inputs are only read; nothing deleted; no data from 1 Jun 2026 on is accepted.

## 16. Documents of the tool
| file | holds |
|---|---|
| SCOPE.md | what it is and is not |
| answers.toml | the contract |
| decisions.toml | the design decisions and their sources |
| ARCHITECTURE.md | this file |

## 17. Decisions
| id | decision | options | why | source |
|---|---|---|---|---|
| D1 | one row order for all of a cluster's readings, model fit once per fold, R repeats averaged | shuffle each reading alone | the ask says shuffle the cluster together | decisions.toml D1, (owner's yes, ASK.md last paragraph) |
| D2 | TimeSeriesSplit on distinct minutes, gap in minutes | split on rows | keeps all coins of a minute in one fold | decisions.toml D2, |
| D3 | refuse G below H | allow any G | the ask says purged | decisions.toml D3, |
| D4 | spread = sample std over folds | population std, range | the usual spread | decisions.toml D4, |
| D5 | return = sum of next H moves minus cost (--cost fixed: --round-trip for coins not named, --round-trip-coin for named ones, fractions times 100; or the table's $10k costs / 100) | a coin constant in the code (refused by R7) | the ask's words; lab ruling what_matters_2 | decisions.toml D5, |
| D6 | no --scoring: the model's own score method, as sklearn permutation_importance does | a fixed scorer | the score is the package's answer | decisions.toml D6, |

## 18. Words used
| word | means |
|---|---|
| reading | a column of IN.parquet named in CLUSTERS.parquet |
| cluster | a group of readings from same_readings |
| fold | one TimeSeriesSplit train/test pair |
| drop | base score minus the score after the cluster shuffle |
| gap | minutes left out between train and test |

## 19. Risks, open questions, what to revisit
| item | kind | decided when | who |
|---|---|---|---|
| none of D1-D6 is open: each cites the owner's yes (ASK.md last paragraph), as decisions.toml says | settled | B6 | - |
| the --allowed-days check is an extra check on the caller's guard_v9g cut, not a replacement for the guard (the ask puts the guard on the caller) | risk | J1 | the judge |
| the gap G is the caller's; its minimum H is D3 | revisit | J1 | the judge |
| the round-trip arguments of lab ruling what_matters_2 are in the tests and the code (src/what_matters.py round_trips) | settled | B7 | - |
| the real-days verdict is the tester's judge/recount_real.py, not an ok column in the tool (lab ruling what_matters_3) | settled | V1 | tester |

## 20. Release checklist
- [ ] Every section filled or N/A with its reason
- [ ] Every requirement has a passed test
- [ ] Level checks pass; mutants caught
- [ ] Proof of meaning passed
- [ ] Performance: N/A, none set
- [ ] Tests run in the analysis env
- [ ] Documents of section 16 up to date
- [ ] Reviews answered
- [ ] Registered at B8
