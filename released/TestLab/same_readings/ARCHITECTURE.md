# ARCHITECTURE: same_readings V0.1 (BUILDER8, 7 Dec 2026; made equal to the code at B8, 8 Dec 2026; status: REGISTERED at B8)

## 1. Identity
| field | value |
|---|---|
| tool | same_readings (testlab/tools/same_readings) |
| version | V0.1 (first edition, no CHANGELOG yet) |
| area | test lab, analysis shelf |
| owner seat | BUILDER8 (keeper crew: builder8, tester tester6) |
| reviewers | the keeper's independent review of each step, then the tester's T steps and the judge |
| status | B1-B7, J1, T2, T3, V1, X1 ticked (.keeper/state.json steps); B8 register |
| asked by | ASK.md: "Build the redundancy check. Question: which readings say the same thing?"; |
| related | calls guard_v9g (subprocess) and the receipt tool testlab/tools/receipt (subprocess); read by what_matters (its clusters come from same_readings output, what_matters ASK.md) |

## 2. Purpose and scope
### 2.1 The question it answers
Which of the readings the caller names say the same thing: one cluster label per reading from scipy hierarchical clustering on 1 - |Spearman rho|, cut where the caller says, and one representative per cluster (ASK.md line 1).
### 2.2 What it does NOT do
It does not choose which readings a study keeps (the study does), does not score importance (what_matters), does not cut the big table (one_table_v0_1.py), does not judge coin-days (guard_v9g), and works out no return after costs (decisions.toml).
### 2.3 Users and how they use it
| user | how | what they read |
|---|---|---|
| a study or agent | the one command of section 7.1 on a table it cut | readings.parquet, clusters.parquet, the receipt |
| what_matters | reads clusters as its input | readings.parquet |
### 2.4 Done means
Every test of the tester passes at T3, and on planted readings with a known block structure the clusters and representatives equal the known answer and a direct scipy call on the same table (research row proof).

## 3. Requirements
### 3.1 Functional
| id | the tool must | test |
|---|---|---|
| F1 | give every named reading one fcluster label from rho, distance 1 - abs rho, linkage, cut | the tester's tests (T2) |
| F2 | mark one representative per cluster: highest mean abs rho to its cluster (decisions.toml) | the tester's tests |
| F3 | stop with an error, no data files, on a coin-day the guard refuses or a time on or after 2026-06-01 | the tester's tests |
| F4 | refuse a missing or non-numeric column, fewer than two readings, a reading with no finite rho | the tester's tests |
| F5 | write one receipt through the receipt tool on every run, PASS or FAIL | the tester's tests |
### 3.2 Non-functional
| id | need | target | measured by |
|---|---|---|---|
| N1 | speed | N/A: no number in the ask, see section 19 | testlab/k test time |
| N2 | memory peak | N/A: no number in the ask; reads only the named columns | - |
| N3 | disk written per run | two small parquet files and one receipt | the tests |
| N4 | cores | 1 | - |
| N5 | same output every time | same rows on a re-run (scipy is deterministic, rows sorted) | the tester's tests |
| N6 | availability | N/A: not a live service | - |
| N7 | small | "Keep it small." (ASK.md): one module | code review at B7 |
### 3.3 Constraints
Runs in testlab/.venv_analysis (ASK.md). Imports scipy, numpy, pyarrow, argparse, subprocess, sys (B4 card) and, from the standard library, hashlib (input_fp, tool_fp), time (started_utc, run_s) and pathlib. Data from 1 Jun 2026 on is never read: CUTOFF_S = 1780272000 (2026-06-01 00:00 UTC) refuses it in the code before the guard is asked.
### 3.4 Owner laws that apply
"import them and make them work"; wrap the package thinly, never re-implement it (ASK.md); "everything stays in one big table"; parquet in, parquet out (role file).

## 4. Context
```
 table cut from the big table --> [ same_readings ] --> readings.parquet, clusters.parquet, receipt --> studies, what_matters
                  guard_v9g <--(subprocess)--|--(subprocess)--> receipt tool
```
| neighbour | direction | what passes | contract | owner seat |
|---|---|---|---|---|
| input parquet | in | coin, time, named readings | answers.toml input | the caller |
| guard_v9g | out and back | coin-days; allowed or refused | its exit code | owner |
| receipt tool | out | the receipt fields | testlab/tools/receipt | lab |

## 5. Data
### 5.1 Inputs
| input | setting key | path | format | size | checked how before start | rebuild if missing |
|---|---|---|---|---|---|---|
| the cut table | --input | the caller's path | parquet | caller's | columns exist and readings numeric; every coin-day through --guard; no time on or after 2026-06-01 | the caller cuts it again with one_table_v0_1.py |
### 5.2 Outputs
| output | where | format | fields | who reads it |
|---|---|---|---|---|
| readings.parquet | --out | parquet | reading, cluster, is_representative | studies, what_matters |
| clusters.parquet | --out | parquet | cluster, representative | studies |
| receipt | written by the receipt tool | lab receipt | answers.toml receipt_fields | the lab |
### 5.3 Time
--time is UTC, cast to microseconds; a coin-day is (coin, day of (time_us - 1) // 86400 s), the guard's day edge: a minute ending at 00:00 belongs to the day before (coin_days). Rho is a same-row statistic, so no look-ahead can enter it; no future value is read.
### 5.4 Empty values and refusals
| case | written | never |
|---|---|---|
| a row with a named reading null | the row is left out of rho (decisions.toml) | a filled value |
| a refused run | no data files, receipt FAIL with the error text | a partial readings file |

## 6. Design
### 6.1 Layers
| layer | holds | input | output | contract |
|---|---|---|---|---|
| L1 entry | parse_args, main, exit codes | arguments | a run | refuses before any data file is written |
| L3 reader | read_input (pq.ParquetFile, only coin, time and the named columns), matrix | path, names | table, rows-by-readings array | read only; checks columns exist and readings are numeric |
| L2 gate | coin_days (the 2026-06-01 refusal, the guard's day edge), ask_guard | table | allowed or Refused | nothing used past a refusal |
| L4 compute | rho_matrix (spearmanr), cluster (squareform, linkage, fcluster), representatives | array | labels, representative | the package does the math |
| L5 writers | write_tables (two parquet files), sha16, find_receipt_tool, write_receipt (subprocess) | results | files | data files written only when the run passes |
### 6.2 Components
```
src/same_readings.py: main -> run: read_input -> coin_days -> ask_guard(guard subprocess) -> matrix -> rho_matrix
                      -> cluster -> representatives ; main -> write_tables -> write_receipt(receipt tool subprocess)
```
The guard (guard_v9g has no command line) is run as its own child: python -B -c GUARD_DRIVER GUARD.py coin day ..., which loads the guard from its path and calls check(day, 'same_readings', coin) for each coin-day; a refusal makes the child exit non-zero. The receipt draft is written as OUT_DIR/receipt_draft.part, given to testlab/tools/receipt/src/receipt.py (found in the folders above the code and the working folder) and removed after.
### 6.3 The quantity register
| quantity | defined in | unit | inputs | name |
|---|---|---|---|---|
| rho | scipy.stats.spearmanr | none | named readings | Spearman rho |
| distance | 1 - abs(rho), squareform | none | rho | distance |
| cluster | scipy fcluster on linkage | label from 1 | distance, cut, method | cluster |
| representative | same_readings.pick_representative | reading name | abs rho, labels | representative |
### 6.4 Processes, threads and limits
One process; two child processes (guard, receipt) each waited for; no threads.
### 6.5 Errors, refusals and exit codes
| situation | what the tool does | exit code | logged where |
|---|---|---|---|
| a refused input, day or column | no data files, receipt FAIL, "REFUSED: ..." on stderr | 3 | receipt, stderr |
| no finite rho (a constant column, too few rows) | no data files, receipt FAIL | 3 | receipt, stderr |
| done, but the receipt tool fails | both files, its stderr passed on | 3 | stderr |
| done | both files, receipt PASS | 0 | receipt |
### 6.6 Speed and memory design
Only the coin, time and named columns are read; rho is one matrix of readings by readings. No cache.
### 6.7 Same output every time
Rows sorted by reading name order as named and by cluster; no wall clock in the data files (only in the receipt).
### 6.8 Extension
A new linkage method needs no code: --method goes to scipy as is.

## 7. Interfaces
### 7.1 The one command
| subcommand | does | arguments | writes | exit codes |
|---|---|---|---|---|
| (one) | the check | --input --readings --cut --coin --time --guard --out [--method] (answers.toml command) | readings.parquet, clusters.parquet, receipt | 0 / 3 |

The card's one command, word for word:

testlab/.venv_analysis/bin/python -B testlab/tools/same_readings/src/same_readings.py --input IN.parquet --readings A,B,C --cut D --coin COL --time COL --guard GUARD.py --out OUT_DIR [--method M] (ask: the readings the caller names, a cut the caller names, runs in the analysis env testlab/.venv_analysis, input a parquet table cut from the one big table through guard_v9g, generic any coins and any readings named by the caller. --guard is the path of guard_v9g, run as its own command through subprocess, never imported, so a test can give it a planted guard; --method is the scipy linkage method, decisions.toml)
### 7.2 Files and APIs other tools read
readings.parquet and clusters.parquet, fields as in answers.toml output_row; key columns reading and cluster.
### 7.3 TOOL.json
N/A: the test lab keeps the contract in answers.toml, not TOOL.json.

## 8. Implementation
### 8.1 Language, runtime and packages
| item | version | pinned where | licence |
|---|---|---|---|
| Python | the one of testlab/.venv_analysis | the keeper | PSF |
| scipy | 1.17.1 (research row libraries) | testlab/.venv_analysis | BSD |
| numpy, pyarrow | as installed there | testlab/.venv_analysis | BSD, Apache |
### 8.2 Code rules
docs/CODING.md, rules R1-R7, R9-R14 and lessons of B2; run with -B; pyright and ruff clean in testlab/k check; no machine path in code.
### 8.3 Shared code and copies
N/A: no copy; the shared base is empty (look-up row shared_base).

## 9. Where everything is placed
### 9.1 The home
```
testlab/tools/same_readings/
  ASK.md SCOPE.md ARCHITECTURE.md answers.toml decisions.toml
  src/same_readings.py      the one module, the only file of src/
  tests/                    the tester's, locked (conftest.py, test_same_readings.py, test_extra_main.py, test_extra_faults.py)
```
### 9.2 Outside the home
| what | where |
|---|---|
| outputs | --out, the caller's folder |
| receipt | where the receipt tool writes it |

## 10. Settings
N/A: no settings file; everything comes as arguments (section 7.1).

## 11. Running it on the Mac
### 11.1 Runner job
N/A: run as one command by the caller in the analysis env.
### 11.2 Live services
N/A: not a service.

## 12. Tests
### 12.1 Unit tests per layer
Written by the tester at T2 (tests/), not read before B7.
### 12.2 Proof of meaning
Planted readings in known blocks (shared latent plus small noise) give known clusters and representatives; the result is compared with a direct scipy call on the same table (research row proof).
### 12.3 Guards
| guard | proves | how |
|---|---|---|
| type check | zero errors | pyright in testlab/k check |
| mutants | the tests catch planted faults | mutmut at T3 |
| planted guard | a refused day stops the run | a test gives --guard a planted guard |
### 12.4 Change and refactor gate
N/A: first edition.
### 12.5 Performance
The time of testlab/k test.

## 13. Release and install
N/A: release is the keeper's B8 register step and the owner's, not this file's.

## 14. Operations
### 14.1 Watching it
The receipt of each run.
### 14.2 Failure modes
| failure | how it is seen | what happens | what to do |
|---|---|---|---|
| a refused coin-day | receipt FAIL, non-zero exit | no data files | cut the table to allowed days |
| a constant reading | receipt FAIL | no data files | leave that reading out |
### 14.3 Runbook
The command of section 7.1; a re-run is the same command.

## 15. Safety
The input is only read; nothing from 1 Jun 2026 on is read; outputs go only to --out.

## 16. Documents of the tool
| file | holds |
|---|---|
| SCOPE.md | what it is and is not |
| ARCHITECTURE.md | this file |
| answers.toml | the contract (B5) |
| decisions.toml | each design decision and its source |

## 17. Decisions
| id | decision | options considered | why this one | consequence | owner ruling |
|---|---|---|---|---|---|
| D1 | the cut is a height on 1 - abs rho, fcluster criterion distance | distance / maxclust | research row outside | the caller names a distance | decisions.toml source |
| D2 | linkage method from --method, else scipy default | fixed / caller | wrap thinly (ASK.md) | no method set by the wrapper | decisions.toml source |
| D3 | rows: all coins pooled, rows with every reading present | per coin / pooled | generic any coins (ASK.md) | one rho matrix | decisions.toml source |
| D4 | representative: highest mean abs rho to the others; tie to first named | ASK.md rule | ASK.md line 1 | one per cluster | decisions.toml source |
| D5 | disallowed day stops the run | skip / stop | ASK.md | no partial output | decisions.toml source |
| D6 | no return after costs | work out / not | not needed for rho | none | decisions.toml source |
| D7 | receipt counts and result | - | ASK.md receipt line | answers.toml | decisions.toml source |

## 18. Words used
| word | means |
|---|---|
| reading | a numeric column the caller names |
| rho | Spearman rank correlation of two readings over the rows used |
| cut | the distance height at which the tree is cut |
| cluster | the fcluster label, from 1 |
| representative | the one reading that stands for its cluster |
| coin-day | a coin and a UTC date |

## 19. Risks, open questions, what to revisit
| item | kind | when it is decided | who |
|---|---|---|---|
| decision sources are ASK.md lines; the owner's message id for 20:36Z is not in ASK.md | question | before B7 | owner |
| no speed or memory number in the ask | question | T3 | judge |
| pooling coins may hide per-coin differences | risk | a later ask | owner |

## 20. Release checklist
- [ ] Every section filled or N/A with its reason; every fact with its source
- [ ] Every functional requirement has a test that passed
- [ ] Guards of 12.3 all pass; mutants all caught
- [ ] Proof of meaning: planted blocks and the direct scipy call EQUAL
- [ ] Performance measured
- [ ] Docs of section 16 up to date
- [ ] Reviews answered point by point
