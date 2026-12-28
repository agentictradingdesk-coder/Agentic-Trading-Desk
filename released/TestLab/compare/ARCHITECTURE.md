# ARCHITECTURE: compare V0.1 (BUILDER, 7 Dec 2026; status: DRAFT)

## 1. Identity
| field | value |
|---|---|
| tool | compare (testlab/tools/compare) |
| version | V0.1 (first edition, no CHANGELOG entry yet) |
| area | Test lab (testlab), not yet in volat_release |
| owner seat | BUILDER |
| reviewers | the step keeper's review step (testlab/k); names given there |
| status | DRAFT |
| asked by | |
| related | calls the receipt tool (testlab/tools/receipt, its one command); read by lab checks, testlab/k check recount level, the tester's test_recount_* tests, and the gate (receipts only) |

## 2. Purpose and scope
### 2.1 The question it answers
Are two parquet tables with the same key columns the same? Which keys are in one table only, and which cells differ (key, column, first value, second value), with an absolute tolerance per number column if given.
### 2.2 What it does NOT do
| nearest expectation | who does it |
|---|---|
| decide good or bad, pass a gate | the gate, reading the receipt |
| read, pick or fetch data | the caller gives both paths and the key names |
| rename columns, convert units or types | the caller, before the compare |
| match without a key (fuzzy, by position), guess keys | nobody: refused |
| write its own receipt shape | the receipt tool |
| write a text page for a person | made later from the parquet (R3) |
### 2.3 Users and how they use it
| user | how | what they read |
|---|---|---|
| lab checks (old vs new output, live vs build, recount vs own count) | the one command on copies of the inputs | the receipt; the three parquet outputs when FAIL |
| Builder, Tester | the one command, one coin and one day at a time | the same |
| the gate | reads the receipts folder | receipts only |
### 2.4 Done means
For planted pairs of tables, the three outputs and the receipt counts equal an independent recount written with different code (Python dict loops in the tests); every refusal case of 6.5 exits 2 with nothing written; two 1,000,000-row tables with 10 columns compare in under 10 s on the Mac mini.

## 3. Requirements
### 3.1 Functional (test names are the tester's, set at T1/T2; listed here by requirement)
| id | the tool must | test |
|---|---|---|
| F1 | write only_first.parquet: every row of the first table whose key is not in the second, all its columns as read | test for F1 (tester) |
| F2 | write only_second.parquet, the same for the second table | test for F2 (tester) |
| F3 | write cells.parquet: one row per differing cell of matched keys: key columns, column, first, second (values as text) | test for F3 (tester) |
| F4 | a missing value equals only a missing value | test for F4 (tester) |
| F5 | --tol COL=ABS: number columns given one are equal when abs(first - second) <= ABS; all others compare exactly | test for F5 (tester) |
| F6 | times compare to the second whatever the storage unit (s, ms, us, ns), as UTC (CL01) | test for F6 (tester) |
| F7 | refuse, exit 2 and write nothing: a missing input, key columns not in both, a duplicate key in either table, column names or types that differ, a --tol column that is not a number column or not in the table, a negative or non-finite tolerance | tests for F7 (tester) |
| F8 | write one receipt through the receipt tool: result PASS when no row is only in one table and no cell differs, else FAIL; n_cases = keys in either table, n_pass = matched keys with no differing cell, n_fail = n_cases - n_pass | test for F8 (tester) |
| F9 | the outputs and counts equal an independent recount (R9) | test_recount_* (tester) |
### 3.2 Non-functional
| id | need | target | measured by |
|---|---|---|---|
| N1 | speed | 1,000,000 rows x 10 columns per table under 10 s | run_s in the receipt of the speed test |
| N2 | memory peak | under 2 GB for 1,000,000 x 10 | not measured by a test; revisit (section 19) |
| N3 | disk written per run | the three outputs (sized by the differences) and one receipt | the outputs |
| N4 | cores | what pyarrow's join and compute use by default | |
| N5 | same output every time | outputs sorted by the key columns (and column), so a re-run writes the same values | re-run test (tester) |
| N6 | availability | N/A: not a service | |
| N7 | readable by any parquet reader | plain pyarrow types | the tests read with pyarrow.parquet |
### 3.3 Constraints
Mac mini; the lab Python in testlab/.venv (the keeper's hook runs it); pyarrow 25.0.0 (testlab/k libs arrow, step B3). No package may be installed (the sandbox), so datacompy and the like are out (B3 row "outside").
### 3.4 Owner laws that apply
Lab rules of 7 Dec 2026 on the card: R1 check what exists first (B3 rows), R2 one shared base (empty: k base), R3 parquet in and out, R4 every check writes the same receipt, R5 every step timed and the time in the receipt, R6, R7 one command and generic (no coin, date or test name in the code), R9 proven before used, R10, R11, R12, R13 code rules, R14 SCOPE and ARCHITECTURE as two files. Lessons CL01 (times to the second, not storage unit), CL02, CL03, CL05 of docs/CODING_LESSONS.md.

## 4. Context
```
 first.parquet, second.parquet, --keys, --tol  -->  [ compare ]  -->  OUT_DIR/only_first, only_second, cells .parquet
                                                         |
                                                         +--draft.parquet-->  [ receipt ]  -->  OUT_DIR/receipts/receipt_*.parquet  -->  the gate
```
| neighbour | direction | what passes | contract | owner seat |
|---|---|---|---|---|
| the caller (a check) | in | two parquet paths, key names, tolerances, OUT_DIR | answers.toml (B5) | the check's builder |
| receipt tool | out | one-row draft parquet | DRAFT_SCHEMA in testlab/tools/receipt/src/receipt.py | BUILDER |
| the gate | out (indirect) | the receipt | RECEIPT_SCHEMA of the receipt tool | the gate's builder |

## 5. Data
### 5.1 Inputs
| input | setting key | path | format | size | checked how before start | rebuild if missing |
|---|---|---|---|---|---|---|
| first table | --first | given by the caller (a copy) | parquet | up to ~1,000,000 rows | exists, readable, has the keys, unique keys | the caller |
| second table | --second | given by the caller (a copy) | parquet | the same | the same, and same column names and types as the first (a timestamp unit difference is allowed) | the caller |
| key names | --keys | comma list | text argument | | each in both tables | |
| tolerances | --tol | COL=ABS comma list, optional | text argument | | column is a number column in both; ABS finite and >= 0 | |
### 5.2 Outputs
| output | where | format | fields | who reads it |
|---|---|---|---|---|
| only_first.parquet | OUT_DIR | parquet | all columns of the first table, as read | the caller when FAIL |
| only_second.parquet | OUT_DIR | parquet | all columns of the second table, as read | the caller when FAIL |
| cells.parquet | OUT_DIR | parquet | the --keys columns, column (string), first (string), second (string) | the caller when FAIL |
| draft.parquet | OUT_DIR | parquet, the receipt tool's DRAFT_SCHEMA (one row) | tool, tool_fp, check, input_fp, pass_line, pass_line_utc, started_utc, result, n_cases, n_pass, n_fail, run_s | the receipt tool |
| receipt_*.parquet | OUT_DIR/receipts, by the receipt tool | parquet, RECEIPT_SCHEMA | section 18 | the gate |
### 5.3 Time
A timestamp column in either table is cast to timestamp[s] (UTC) before comparing, so a time stored in ms and the same time in s are equal (CL01; the pyarrow 25 round trip of timestamp[s] to [ms] in the notebook). Sub-second parts are dropped by the cast; this is the stated rule "to the second". The tool reads no market data and decides nothing over time, so lookahead does not apply. started_utc is taken at the start of main; run_s is measured with time.monotonic.
### 5.4 Empty values and refusals
| case | word shown / written | never |
|---|---|---|
| a null on both sides | equal, no cell row | a differing cell |
| a null on one side only | a cell row, the null side written as a null string | a blank text, "0", "nan" |
| NaN on both sides of a float | equal | |
| an input breaks 5.1 | REFUSED on stderr, exit 2, nothing written | partial outputs |

## 6. Design
### 6.1 Layers
| layer | holds | input | output | contract |
|---|---|---|---|---|
| L1 settings | N/A: everything is an argument (R7, R13) | | | |
| L2 reader | load | path | pyarrow table | read only (pq.ParquetFile(...).read(columns=...)) |
| L3 check | check_inputs, same_type, is_number, duplicate_faults | two tables, keys, tolerances | list of faults | no I/O |
| L3 compute | to_seconds, only_rows, row_name, differs, value_text, cells_schema, diff_cells, fn | two tables, keys, tolerances | only_first, only_second, cells tables | vectorised pyarrow; one definition per quantity |
| fingerprints | file_sha | file paths | sha16 | read only |
| L4 writers | taken_names, write_parquet, draft_table, ancestors, find_receipt_tool, run_receipt | tables, counts | files in OUT_DIR; the receipt command run | exclusive create, never overwrite |
| L5 entry | parse_args, parse_tol, refuse, compare, main | argv | exit code | refuses before any output |
### 6.2 Components
```
src/compare.py   main -> parse_args, parse_tol -> load x2 -> check_inputs -> taken_names (OUT_DIR free)
                      -> compare: to_seconds x2 -> only_rows x2 (pyarrow join: left anti)
                                  -> diff_cells (inner join; differs per non-key column: equal / NaN / abs diff <= tol, null rules)
                      -> file_sha (tool_fp, input_fp) -> write_parquet x3 -> draft_table -> write_parquet (draft.parquet)
                      -> run_receipt (find_receipt_tool searches upward; subprocess, its one command, 60 s)
```
src/ holds one file only: src/compare.py.
### 6.3 The quantity register
| quantity | defined in | unit | inputs | name |
|---|---|---|---|---|
| a cell differs | diff_cells | yes / no | first, second, tol | cells row |
| n_cases | compare | keys | rows of first + rows of second - matched keys | n_cases |
| n_pass | compare | keys | matched keys with no cells row | n_pass |
| n_fail | draft_table | keys | n_cases - n_pass | n_fail |
| result | compare (clean), draft_table | PASS / FAIL | only_first, only_second, cells all empty | result |
| input_fp | file_sha | sha16 | sha256 of first file bytes, then second file bytes | input_fp |
| tool_fp | file_sha | sha16 | sha256 of src/compare.py bytes | tool_fp |
### 6.4 Processes, threads and limits
One process; pyarrow may use its own thread pool. One child process: the receipt command, waited on, with a 60 s limit; a hang there is exit 3.
### 6.5 Errors, refusals and exit codes
| situation | what the tool does | exit code / word | logged where |
|---|---|---|---|
| wrong or missing arguments | usage on stderr | 2 | stderr |
| an input breaks 5.1 (F7) | REFUSED, every fault named, nothing written | 2 | stderr |
| OUT_DIR missing or an output name taken | REFUSED, nothing written | 3 | stderr |
| a write fails, or the receipt command exits non-zero | stops, names the step | 3 | stderr |
| done (PASS or FAIL) | receipt path on stdout | 0 | stdout |
### 6.6 Speed and memory design
Both tables are loaded whole (1,000,000 x 10 is a few hundred MB). Keys are matched with pyarrow Table.join (hash join in C++), never a Python loop. Each non-key column is compared once, vectorised, on the inner join; only the differing cells are turned into text. No cache.
### 6.7 Same output every time
Every output is sorted by the key columns (cells also by column); text of a value is one function (value_text); no wall clock in the three outputs; written_utc and started_utc in the receipt are the named by-design differences.
### 6.8 Extension
A new comparison rule (a relative tolerance, say) is a new flag and a new edition, announced in the CHANGELOG; the output schema stays.

## 7. Interfaces
### 7.1 The one command
The card's command (answers.toml), word for word:
`testlab/.venv/bin/python -B testlab/tools/compare/src/compare.py --first FIRST.parquet --second SECOND.parquet --keys KEY1,KEY2 --tol COL=ABS,COL2=ABS --out OUT_DIR`

| subcommand | does | arguments | writes | exit codes |
|---|---|---|---|---|
| (none) | compare two tables | --first PATH --second PATH --keys K1[,K2..] [--tol COL=ABS[,..]] --out OUT_DIR | three parquet outputs and one receipt | 0 / 2 / 3 |
### 7.2 Files and APIs other tools read
The three outputs' columns (5.2) and the receipt tool's RECEIPT_SCHEMA. A change is a new edition.
### 7.3 TOOL.json
N/A: the lab card (step keeper, answers.toml) holds the command.

## 8. Implementation
### 8.1 Language, runtime and packages
| item | version | pinned where | licence |
|---|---|---|---|
| Python | 3.11 | testlab/.venv | PSF |
| pyarrow, pyarrow.parquet, pyarrow.compute | 25.0.0 | testlab/.venv (B4) | Apache-2.0 |
### 8.2 Code rules
R13 and docs/CODING.md: every open() in a with-statement, no bare except, small functions named for what they return, no machine path, no coin, date or test name in the code. Run with -B. The try around a write covers its close too (notebook, receipt B7).
### 8.3 Shared code and copies
N/A: the shared base holds no function yet (k base, B3); no copies. The receipt tool is run as its command, not imported (B4).

## 9. Where everything is placed
### 9.1 The home (testlab/tools/compare)
```
compare/
  SCOPE.md ARCHITECTURE.md answers.toml
  src/compare.py        the one command (the only file in src/)
  tests/                the tester's tests (not read by the builder before B7)
```
### 9.2 Outside the home
| what | where |
|---|---|
| outputs and receipt | OUT_DIR given by the caller |
| caches | N/A: none |

## 10. Settings
N/A: no settings file; every value is an argument (R7, R13).

## 11. Running it on the Mac
### 11.1 Runner job
N/A: seconds; runs inside the check that calls it.
### 11.2 Live services
N/A: not a service.

## 12. Tests
### 12.1 Unit tests per layer
| layer | test file | planted data | checks | runs in |
|---|---|---|---|---|
| L2-L5 | tests/ (the tester's, T1-T2) | small planted table pairs, one fault each | F1-F9 | testlab/k test |
### 12.2 Proof of meaning
An independent recount in the tests with Python dicts (key tuple -> row) gives only_first, only_second and the differing cells; they must equal the tool's outputs and the receipt counts (R9).
### 12.3 Guards
| guard | proves | how |
|---|---|---|
| paths | no machine path in code | tools/check_code.py and the keeper's hook |
| schemas | outputs have the columns of 5.2 | the tester's tests |
| mutants | each rule caught by its own planted pair | one planted fault per test |
| cases ran | a non-empty compare really happened | n_cases > 0 asserted |
### 12.4 Change and refactor gate
N/A: first edition.
### 12.5 Performance
A 1,000,000-row planted pair; run_s from the receipt against N1.

## 13. Release and install
N/A for V0.1: the test lab keeps it in testlab/tools/compare; step B8 registers it; a release to volat_release is the owner's call.

## 14. Operations
### 14.1 Watching it
The caller sees the exit code and the receipt; the gate sees a missing receipt.
### 14.2 Failure modes
| failure | how it is seen | what happens | what to do |
|---|---|---|---|
| bad input | exit 2, faults on stderr | nothing written | fix the caller's input or arguments |
| OUT_DIR missing or taken | exit 3 | nothing written | give a new folder |
| disk full | exit 3 | a partly written output may stay; no receipt | free space, rerun in a new folder |
| receipt tool refuses | exit 3, its stderr passed on | outputs stay, no receipt | fix and rerun in a new folder |
### 14.3 Runbook
`testlab/.venv/bin/python -B testlab/tools/compare/src/compare.py --first A.parquet --second B.parquet --keys K --out OUT_DIR`

## 15. Safety
Reads its inputs only; writes only in OUT_DIR, with exclusive create; never deletes or overwrites; no data from 1 Jun 2026 on is read by the tool itself (it reads only what it is given).

## 16. Documents of the tool
| file | holds |
|---|---|
| SCOPE.md | what it is and is not |
| ARCHITECTURE.md | this file |
| answers.toml | the contract (B5) |

## 17. Decisions
| id | decision | options considered | why this one | consequence | owner ruling / date |
|---|---|---|---|---|---|
| D1 | build on pyarrow joins | datacompy / pandas / pyarrow | nothing else installed, none may be installed (B3) | fast C++ join, small code | B3 rows, 7 Dec 2026 |
| D2 | cell values written as text | typed per column / text | one schema for any table (generic, R7) | readers parse when they need a type | card output_row |
| D3 | one input_fp for two inputs: sha16 of both files' bytes in order | two fields / one combined | the receipt shape has one input_fp (no own shape, SCOPE) | the pair is fingerprinted together | SCOPE.md |
| D4 | times cast to seconds before compare | compare as stored / to the second | CL01 and the card's input line | sub-second differences are not seen | card input, CL01 |
| D5 | a FAIL result still exits 0 | exit 1 on FAIL | judging is the gate's job | a caller reads the receipt, not the exit code | SCOPE.md |

## 18. Words used
| word | means |
|---|---|
| key | the values of the --keys columns of one row |
| matched key | a key in both tables |
| only_first / only_second | rows whose key is in that table only |
| cell | one non-key column of one matched key |
| differing cell | a cell whose first and second values are not equal under 5.3, 5.4 and --tol |
| tolerance | absolute, per number column: equal when abs(first - second) <= ABS |
| n_cases, n_pass, n_fail, result | as in 6.3 |
| sha16 | the first 16 lowercase hex of a sha256 |

## 19. Risks, open questions, what to revisit
| item | kind | when it is decided | who |
|---|---|---|---|
| memory peak for 1,000,000 rows not tested | revisit | at T3 or the first real large compare | Tester |
| nested or list columns: compared exactly or refused | question | at B7 if a test asks | the owner via a dispute |
| sub-second times dropped by the "to the second" rule | risk | if a check needs ms | the owner |

## 20. Release checklist
N/A for V0.1: not released; the step keeper's steps stand in for it in the test lab.
