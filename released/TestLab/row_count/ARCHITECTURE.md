# ARCHITECTURE: row_count V0.1 (BUILDER2, 7 Dec 2026; status: built and checked, registered at B8; equal to src/row_count.py as of B8)

## 1. Identity
| field | value |
|---|---|
| tool | row_count (testlab/tools/row_count) |
| version | V0.1 (first edition, no CHANGELOG entry yet) |
| area | Test lab (testlab), not in volat_release |
| owner seat | BUILDER2 |
| reviewers | the step keeper's tester steps T1-T3 and the door's fresh-agent trial X1 (testlab/keeper/flow.toml) |
| status | built (B7), tested at every level (T3), fresh trial passed (X1), registered (B8) |
| asked by | ASK.md (the tool's home): "Build the row count tool for the test lab (the tiny tool of the enforcer proof, try 8)" |
| related | calls the lab's receipt tool (testlab/tools/receipt/src/receipt.py) as its own command; called by the enforcer proof (try 8), lab members and checks, the tester's tests (SCOPE.md) |

## 2. Purpose and scope
### 2.1 The question it answers
How many rows of one parquet table hold each distinct value of one named column (a missing value as its own group), as a parquet table sorted by the value, with one lab receipt holding the total row count.
### 2.2 What it does NOT do
| nearest expectation | who does it |
|---|---|
| count several columns, sums, means, shares | not in scope (SCOPE.md); another tool |
| filter, clean or change the input | nobody here: the input is only read |
| choose a coin, a day or a file | the caller, through the arguments (R7) |
| decide pass or fail for a gate | the gate, reading the receipt (R4) |
| define the receipt shape | the receipt tool, used as it is (R1, R2) |
### 2.3 Users and how they use it
| user | how | what they read |
|---|---|---|
| the enforcer proof (try 8) | runs the one command | exit code, OUT_DIR/counts.parquet, the receipt |
| a lab member or check | runs the one command on its table | counts.parquet |
| the tester | runs it on planted and random tables | counts.parquet, the receipt, exit codes |
### 2.4 Done means
For every table of the tester's tests: counts.parquet equals a separate collections.Counter recount (R9), the sum of n_rows equals the input row count, a missing column is refused with nothing written, and one run on a table of 1,000,000 rows takes under 5 s (R11).

## 3. Requirements
### 3.1 Functional (tests are the tester's, named at T2; the test column names the claim each must prove)
| id | the tool must | test |
|---|---|---|
| F1 | write counts.parquet: one row per distinct value of --column, with n_rows | test_known_* |
| F2 | count a missing value (null) as one group of its own | test_known_* / test_property_* |
| F3 | sort rows by the value, the null row last | test_known_* / test_property_* |
| F4 | keep the value column's name and type as in the input | test_known_* |
| F5 | an empty table gives counts.parquet with zero rows and both columns | test_known_* |
| F6 | refuse a column that is not in the table, or a table that cannot be read, with nothing written | test_planted_* |
| F7 | write one receipt in the lab shape with n_cases = the input row count | test_known_* |
| F8 | equal a separate recount by different code | test_recount_* |
| F9 | never change the input table | test_planted_* / test_property_* |
### 3.2 Non-functional
| id | need | target | measured by |
|---|---|---|---|
| N1 | speed | under 5 s for 1,000,000 rows | test_speed_* |
| N2 | memory peak | the input table once plus its counts (in memory, no streaming) | N/A: not measured in V0.1, tables in the lab are small |
| N3 | disk written per run | counts.parquet, the draft and the receipt, each about the size of the counts | test_known_* |
| N4 | cores | 1 | |
| N5 | same output every time | counts.parquet byte-identical on a re-run; the receipt differs only in its times (started_utc, run_s, written_utc) | test_property_* |
| N6 | availability | N/A: not a service | |
| N7 | readable by any parquet reader | plain pyarrow types | test_known_* |
### 3.3 Constraints
Mac mini; the lab env testlab/.venv (Python 3.11), pyarrow 25.0.0 (card, look-up "libraries"). No runner job: a run takes seconds.
### 3.4 Owner laws that apply
Lab rules of 7 Dec 2026 (testlab/keeper/RULES.md), as set at B2 on the card: R1 check what exists first, R2 one shared base, R3 parquet in and out, R4 one receipt shape, R6 a copy of its input, R7 one command and generic, R9 proven by a recount, R10 smallest test first, R11 seconds, R12 no data from 1 June 2026 on, R13 code rules, R14 SCOPE and ARCHITECTURE as two files.

## 4. Context
```
 TABLE.parquet --> [ row_count ] --> OUT_DIR/counts.parquet --> caller
                         |
                         +--draft parquet--> [ receipt tool ] --> OUT_DIR/receipt_*.parquet --> gate
```
| neighbour | direction | what passes | contract | owner seat |
|---|---|---|---|---|
| the caller's table | in | any parquet table | --table, --column (card: command, input) | the caller |
| receipt tool | out (called) | one-row draft parquet | DRAFT_SCHEMA in testlab/tools/receipt/src/receipt.py | BUILDER |
| the caller | out | counts.parquet | card: output_row, key_columns | BUILDER2 |

## 5. Data
### 5.1 Inputs
| input | setting key | path | format | size | checked how before start | rebuild if missing |
|---|---|---|---|---|---|---|
| the table | --table | given by the caller | parquet, any schema | any; seconds up to 1,000,000 rows | readable as parquet, --column in its schema; else refused, nothing written | the caller's |
| the column name | --column | argument | text | | must be a column of the table | |
### 5.2 Outputs
| output | where | format | fields | who reads it |
|---|---|---|---|---|
| counts.parquet | --out OUT_DIR | parquet | the value column (named as --column, input type), n_rows (int64) | the caller |
| receipt_draft.parquet | --out OUT_DIR | parquet, the receipt tool's DRAFT_SCHEMA | 12 draft fields | the receipt tool |
| receipt_*.parquet | --out OUT_DIR (written by the receipt tool) | parquet, RECEIPT_SCHEMA | 13 receipt fields (section 18) | the gate |
### 5.3 Time
No market clock: values are counted as stored. started_utc is the wall clock (UTC, seconds) at the start of the run; run_s is time.perf_counter seconds from start to the draft. Lookahead does not apply (no time axis); R12 is kept because the tool reads only the table it is given and never picks a file.
### 5.4 Empty values and refusals
| case | word shown / written | never |
|---|---|---|
| null in the column | one row with a null value and its n_rows, last | dropped, filled with 0 or "" |
| empty table | counts.parquet with zero rows | no file, or an error |
| column missing / table unreadable | REFUSED on stderr, exit 2, nothing written | a partial output |

## 6. Design
### 6.1 Layers
| layer | holds | input | output | contract |
|---|---|---|---|---|
| L1 settings | N/A: every path is an argument (R13); module constants only (COUNTS, DRAFT, TOOL, PASS_LINE, LAB_LAYOUTS, DRAFT_SCHEMA) | | | |
| L2 reader | load_column | --table, --column | pyarrow table of the one column | read only (pq.ParquetFile(...).read(columns=[name])); raises Refused on an unreadable table or a missing column |
| L3 compute | count_values | the one-column table | counts table, sorted, nulls last | one definition of n_rows; no I/O |
| L4 writers | write_new (exclusive create, mode "xb"), fingerprint, ancestors, find_lab_tool, draft_table, write_receipt (draft, then the receipt tool as a subprocess) | counts, fingerprints, times | files in OUT_DIR | never overwrite a file |
| L5 entry | parse_args, refuse, main | argv | exit code | refuses before any output |
### 6.2 Components
```
src/row_count.py  main -> parse_args -> load_column -> count_values -> write_new(counts.parquet)
                       -> fingerprint (sha16 of a file's bytes) -> draft_table -> write_receipt
                          (write_new(receipt_draft.parquet); find_lab_tool("receipt") searches every folder above
                           this code and above the working folder, in the layouts (), (tools), (testlab, tools);
                           subprocess: sys.executable -B <found receipt.py> OUT_DIR/receipt_draft.parquet OUT_DIR)
                       -> refuse (REFUSED line on stderr, returns the exit code)
```
Two exception classes: Refused (exit 2) and ToolFailed (exit 3).
src/ holds one file: src/row_count.py.
### 6.3 The quantity register
| quantity | defined in | unit | inputs | name |
|---|---|---|---|---|
| n_rows | count_values | rows | the value column | n_rows |
| n_cases | main | rows | input table row count | receipt n_cases |
| n_pass | main | rows | sum of n_rows | receipt n_pass |
| tool_fp, input_fp | fingerprint | 16 hex | bytes of src/row_count.py, of the table file | receipt fields |
### 6.4 Processes, threads and limits
One process; one child process for the receipt tool, which ends in under 1 s (receipt ARCHITECTURE N1). No threads.
### 6.5 Errors, refusals and exit codes
| situation | what the tool does | exit code / word | logged where |
|---|---|---|---|
| wrong arguments | usage on stderr | 2 | stderr |
| OUT_DIR is not a folder, table unreadable or column missing | REFUSED, names it, nothing written | 2 | stderr |
| counts.parquet or receipt_draft.parquet already in OUT_DIR | REFUSED, names the taken files, nothing written | 3 | stderr |
| the receipt tool not found or refuses, or a write fails (OSError) | REFUSED, says which | 3 | stderr |
| done | counts and receipt paths on stdout | 0 | stdout |
### 6.6 Speed and memory design
Reads only the one column (pyarrow.parquet.ParquetFile(...).read(columns=[name])); counts with Table.group_by(name).aggregate count_all, nulls kept as a group; sorts with sort_by. No cache, no workers.
### 6.7 Same output every time
counts.parquet: one fixed column order (value, n_rows), sorted, written by pyarrow with default settings: byte-identical on a re-run. The receipt's times are its named by-design difference.
### 6.8 Extension
N/A: one job by scope (one column, one count); another measure is another tool.

## 7. Interfaces
### 7.1 The one command
| subcommand | does | arguments | writes | exit codes |
|---|---|---|---|---|
| (none) | count rows per value, write the receipt | --table TABLE.parquet --column NAME --out OUT_DIR | counts.parquet, receipt_draft.parquet, one receipt | 0 / 2 / 3 |

The card's one command, word for word:
testlab/.venv/bin/python -B testlab/tools/row_count/src/row_count.py --table TABLE.parquet --column NAME --out OUT_DIR (the ask: one parquet table and the name of one of its columns, both arguments so any table and any column, generic, R7)
### 7.2 Files and APIs other tools read
counts.parquet (card: output_row, key_columns); the receipt (RECEIPT_SCHEMA of the receipt tool V0.1).
### 7.3 TOOL.json
N/A: the lab card (testlab/k page) holds the command.

## 8. Implementation
### 8.1 Language, runtime and packages
| item | version | pinned where | licence |
|---|---|---|---|
| Python | 3.11 | testlab/.venv | PSF |
| pyarrow | 25.0.0 | testlab/.venv | Apache-2.0 |
Imports in src/row_count.py: pyarrow, pyarrow.parquet, subprocess, sys, time, hashlib, pathlib (the B4 card list), plus argparse and datetime from the standard library (not on the B4 list; level 1 at B7 took them).
### 8.2 Code rules
R13: every open() in a with-statement, no bare except, one job per function, no machine path in code (the receipt tool's path is searched in the folders above this file and above the working folder, never ../.. from __file__, so the keeper's mutant copy still finds it). Run with -B. ruff and pyright clean (B7 level 1).
### 8.3 Shared code and copies
N/A: the shared base holds nothing (look-up shared_base); the receipt tool is called, not copied.

## 9. Where everything is placed
### 9.1 The home (testlab/tools/row_count)
```
row_count/
  ASK.md SCOPE.md ARCHITECTURE.md answers.toml decisions.toml
  src/row_count.py       the one command (the only file of src/)
  tests/                 the tester's locked tests (conftest.py, test_row_count.py, test_extra_*.py)
  proof/                 the B7 dispute proof (module_setup_name_taken_by_pytest.py)
  receipts/receipts.parquet  the receipts of the checks
```
### 9.2 Outside the home
| what | where |
|---|---|
| counts, draft, receipt | OUT_DIR given by --out |
| caches | N/A: none |

## 10. Settings
N/A: no settings file; every path is an argument (R13).

## 11. Running it on the Mac
### 11.1 Runner job
N/A: seconds; run directly.
### 11.2 Live services
N/A: not a service.

## 12. Tests
### 12.1 Unit tests per layer
| layer | test file | planted data | checks | runs in |
|---|---|---|---|---|
| L2-L5 | tests/test_row_count.py (T2) and tests/test_extra_*.py (T3), the tester's, locked | small planted tables, nulls, empty, missing column, random tables | F1-F9, N1, N5 | testlab/k test |
### 12.2 Proof of meaning
A separate recount with collections.Counter over the column's Python values must equal counts.parquet (R9; look-up "proof").
### 12.6 Claims checked, each with its step and its receipt
| claim | step | receipt |
|---|---|---|
| F1-F9, known answers and planted inputs (38 of 38 tests) | proven at T3, level 2 | receipts/receipts.parquet |
| random inputs (3 of 3) | proven at T3, level 3 | receipts/receipts.parquet |
| equal to the separate collections.Counter recount (2 of 2) | proven at T3, level 4 | receipts/receipts.parquet |
| N1 speed: 1,000,000 rows under 5 s (1 of 1) | proven at T3, speed | receipts/receipts.parquet |
| every line of src/row_count.py run by a test (92 of 92, 100%) | proven at T3, coverage | receipts/receipts.parquet |
| planted faults: 241 planted, 7 survived, all 7 named with their reason on the card | proven at T3, level 5 | receipts/receipts.parquet |
| a fresh agent ran the card's command and its output matched the card, code unchanged | proven at X1 | receipts/receipts.parquet |
### 12.3 Guards
| guard | proves | how |
|---|---|---|
| paths | no machine path in code | B7 level 1 check |
| schemas | counts has two columns, the value's type kept | test_known_* |
| mutants | the tests catch planted faults | T3 planted faults |
| input unchanged | the table's bytes are the same after a run | test_planted_* / test_property_* |
### 12.4 Change and refactor gate
N/A: first edition.
### 12.5 Performance
test_speed_* (the tester's limit), read from testlab/k check.

## 13. Release and install
N/A for V0.1: kept in testlab/tools/row_count; B8 writes its row in the lab's tools index.

## 14. Operations
### 14.1 Watching it
The caller sees the exit code; the gate sees the receipt.
### 14.2 Failure modes
| failure | how it is seen | what happens | what to do |
|---|---|---|---|
| column missing | exit 2 | nothing written | give a column of the table |
| OUT_DIR already holds counts.parquet | exit 3 | nothing replaced | give a new OUT_DIR |
| receipt refused | exit 3, receipt tool's faults on stderr | counts kept, no receipt | read the faults |
### 14.3 Runbook
testlab/.venv/bin/python -B testlab/tools/row_count/src/row_count.py --table TABLE.parquet --column NAME --out OUT_DIR (the ask: one parquet table and the name of one of its columns, both arguments so any table and any column, generic, R7)

## 15. Safety
Reads the table only; never overwrites; writes only into OUT_DIR; reads no real day (ask).

## 16. Documents of the tool
| file | holds |
|---|---|
| ASK.md | the ask |
| SCOPE.md | what it is and is not |
| ARCHITECTURE.md | this file |
| answers.toml | the contract (B5) and the tester's claims |
| decisions.toml | every design decision with its source |

## 17. Decisions (each also in decisions.toml with its source)
| id | decision | options considered | why this one | consequence | owner ruling / date |
|---|---|---|---|---|---|
| D1 | input: one table and one column, both arguments | fixed file / arguments | generic (ask line 4) | any table, any column | ASK.md line 4 |
| D2 | null is one group | drop / own group | ask line 3 | a null row in counts | ASK.md line 3 |
| D3 | sort ascending by value, null last | nulls first / last | ask line 3; pyarrow's default places nulls last | stable order | ASK.md line 3 |
| D4 | count with pyarrow group_by count_all | Counter / value_counts / group_by | look-up libraries | one library call | ASK.md line 4 (keep it very small) |
| D5 | receipt n_cases = input rows, n_pass = sum of n_rows, result PASS when equal | other counts | ask line 4 (receipt with the total); card receipt_fields | the receipt proves no row was lost | ASK.md line 4 |
| D6 | pass_line = 'n_pass = n_cases' and pass_line_utc = started_utc, not empty | empty / a text | the receipt tool refuses empty text (its F4), and the ask wants its shape | differs from answers.toml "empty"; see section 19 | ASK.md line 3 |
| D7 | receipt and draft written into OUT_DIR | another folder | one place for the run's outputs | the caller finds all three | ASK.md line 4 |

## 18. Words used
| word | means |
|---|---|
| value | one distinct value of --column, null included |
| n_rows | the number of input rows that hold the value |
| total | the number of rows of the input table (n_cases) |
| receipt | one parquet row in the lab shape, written by the receipt tool |
| draft | the one-row parquet handed to the receipt tool |
| sha16 | the first 16 hex of the sha256 of a file's bytes |

## 19. Risks, open questions, what to revisit
| item | kind | when it is decided | who |
|---|---|---|---|
| answers.toml (B5) says pass_line empty, but the receipt tool refuses empty text; D6 fills it ('n_pass = n_cases') | settled: the tester's locked tests passed at T3 with D6, no dispute was raised | tester, the owner |
| column types group_by cannot key (list, struct): refused with exit 2 | revisit | if a caller needs them | BUILDER2 |
| memory: the whole column is read at once | risk | if a table exceeds the Mac's memory | BUILDER2 |

## 20. Release checklist
N/A for V0.1: not released; the step keeper's steps stand in for it in the test lab.
