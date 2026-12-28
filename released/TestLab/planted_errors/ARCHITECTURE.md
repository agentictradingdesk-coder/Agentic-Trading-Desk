# ARCHITECTURE: planted_errors V0.1 (BUILDER2, 7 Dec 2026; registered by BUILDER at B8, 8 Dec 2026; status: BUILT, proven at T3, receipt receipts/receipts.parquet)

## 1. Identity
| field | value |
|---|---|
| tool | planted_errors (testlab/tools/planted_errors) |
| version | V0.1 (first edition, no CHANGELOG entry yet) |
| area | Test lab (testlab), not in volat_release |
| owner seat | BUILDER2 |
| reviewers | the step keeper's tester steps T1-T3 and the fresh-agent trial X1 (testlab/keeper/flow.toml) |
| status | BUILT: steps B1-X1 ticked; proven at T3, receipt receipts/receipts.parquet (levels 2-4, speed, 100 % of the lines of src/, 60 planted faults with 8 survivors named, 3 test_real_ tests on the real sample) |
| asked by | ASK.md line 1: "Build the planted-errors check for the test lab. A check is trusted only when it catches wrong input it was not told" |
| related | runs the check under test as its own command (--check); calls the lab's receipt tool (testlab/tools/receipt/src/receipt.py) as its own command; read by the tester and any lab member who must show a check is trusted (SCOPE.md "Who calls it") |

## 2. Purpose and scope
### 2.1 The question it answers
Does a check catch wrong input it was not told about: for each planted error in a copy of a table, did the check's keyed findings name its row (caught) or not (missed), and which findings name no planted row (false alarms), counted per kind (ASK.md lines 1-8).
### 2.2 What it does NOT do
| nearest expectation | who does it |
|---|---|
| find errors itself | the check under test (SCOPE.md "Not its job") |
| change the input table | nobody: only a copy is planted (ASK.md line 5) |
| show the check what was planted | nobody: plants.parquet is written after the check ends, outside its folder (ASK.md line 6) |
| define the receipt shape | the receipt tool, used as it is (ASK.md line 8) |
| choose the row keys, the time column or a jump size | the caller, as --key, --time and the plant list's size (answers.toml command, input) |
| write a text report | nobody: parquet out (R3, ASK.md line 7) |
### 2.3 Users and how they use it
| user | how | what they read |
|---|---|---|
| the tester | runs the one command on a check and a table | results.parquet, kinds.parquet, the receipt, exit code |
| a lab member proving a check | runs the one command | kinds.parquet, the receipt |
| a gate | reads the receipt only (R4) | result, n_pass, n_fail |
### 2.4 Done means
For every case of the tester's tests: each plant of the list is made in the copy and nowhere else, the input's bytes are unchanged, a check that names every planted key gives every plant caught and no false alarm, a check that names nothing gives every plant missed, an extra named key gives one false alarm, the same seed gives byte-identical plants.parquet and results.parquet, results equal a separate recount (R9), and the tool's own work takes seconds (R11).

## 3. Requirements
### 3.1 Functional (the tests are the tester's, named at T2; the test column names the kind of test that must prove each)
| id | the tool must | test |
|---|---|---|
| F1 | refuse before any output (exit 2, each fault named): unreadable input or plant list, an unknown kind, n under 1, a listed column not in the table, a --key column not in the table, a value plant listing a --key column, a jump with no size or on a non-numeric column, a time kind with no --time, too few rows for the plants, a check command without {input} or {output} | test_planted_* |
| F2 | write the planted copy in a temporary folder, never touching the input (answers.toml output_row) | test_known_* / test_property_* |
| F3 | make each of the seven kinds as decisions.toml "what each plant kind does to the copy" says | test_known_* |
| F4 | draw rows without repeat with numpy default_rng(--seed); the same seed gives the same plants (decisions.toml "which rows and columns are drawn") | test_property_* |
| F5 | run the check once on the copy, with {input} and {output} replaced by the copy and the findings path | test_known_* |
| F6 | write plants.parquet only after the check ended, outside the check's folder | test_known_* |
| F7 | match findings to plants by exact --key equality: caught, missed, false_alarm (decisions.toml "when a finding matches a plant") | test_known_* / test_recount_* |
| F8 | a failed check or unreadable findings: every plant missed, no false alarm, receipt FAIL (answers.toml output_row) | test_planted_* |
| F9 | write results.parquet, kinds.parquet and one receipt with the counts of decisions.toml "receipt counts, result and pass line" | test_known_* |
| F10 | equal a separate recount of caught, missed and false alarms by different code (R9) | test_recount_* |
### 3.2 Non-functional
| id | need | target | measured by |
|---|---|---|---|
| N1 | speed | the tool's own work, without the check, in seconds (R11); the number is the tester's pass line | test_speed_* |
| N2 | memory peak | the input table twice (input and copy) | N/A: not measured in V0.1, lab tables are small |
| N3 | disk written per run | the copy, the findings, three output parquets, a draft and a receipt | test_known_* |
| N4 | cores | 1 | |
| N5 | same output every time | plants.parquet, results.parquet and kinds.parquet byte-identical on a re-run with the same seed and check; the receipt differs only in its times | test_property_* |
| N6 | availability | N/A: not a service | |
| N7 | readable by any parquet reader | plain pyarrow types | test_known_* |
### 3.3 Constraints
Mac mini; the lab env testlab/.venv (Python 3.11), pyarrow 25.0.0 and numpy 2.4.6 (look-up "libraries"). No runner job: a run takes seconds plus the check's own time.
### 3.4 Owner laws that apply
Lab rules of 7 Dec 2026 (testlab/keeper/RULES.md), set at B2 on the card: R1 check what exists first, R2 one shared base, R3 parquet in and out, R4 one receipt shape, R5 every step timed in the receipt (run_s), R6 a copy of its input and faults planted in copies only, R7 one command and generic, R9 proven by a recount and planted values caught, R10 smallest test first, R11 seconds, R12 never read data from 1 June 2026 on, R13 code rules, R14 SCOPE and ARCHITECTURE as two files.

## 4. Context
```
 IN.parquet ----+                    +--> tmp/copy.parquet --> [ check under test ] --> tmp/findings.parquet --+
 PLANTS.parquet +--> [ planted_errors ]                                                                        |
 --seed --------+          |  <------------------------------------------------------------------------------+
                           +--> OUT_DIR/results.parquet, kinds.parquet, plants.parquet (after the check ended)
                           +--draft parquet--> [ receipt tool ] --> OUT_DIR/receipt_*.parquet --> gate
```
| neighbour | direction | what passes | contract | owner seat |
|---|---|---|---|---|
| the caller's table | in | any parquet table | --input, --key, --time (answers.toml command, input) | the caller |
| the plant list | in | kind, n, columns, size | answers.toml input | the caller |
| the check under test | called | the planted copy in, keyed findings out | --check with {input} and {output}; findings hold the --key columns | the check's owner |
| receipt tool | called | one-row draft parquet | DRAFT_SCHEMA in testlab/tools/receipt/src/receipt.py | BUILDER |
| the caller, a gate | out | results, kinds, plants, receipt | answers.toml output_row, key_columns, receipt_fields | BUILDER2 |

## 5. Data
### 5.1 Inputs
| input | setting key | path | format | size | checked how before start | rebuild if missing |
|---|---|---|---|---|---|---|
| the table | --input | given by the caller | parquet, any schema | lab tables, seconds | readable; --key and --time columns in its schema | the caller's |
| the plant list | --plants | given by the caller | parquet: kind str, n int, columns str, size float or null | a few rows | every rule of F1 | the caller's |
| the seed | --seed | argument | integer | | an integer | |
| the check command | --check | argument | text holding {input} and {output} | | both placeholders present | |
| the row key | --key | argument | comma-separated column names | | each a column of the table | |
| the time column | --time | argument | a column name | | a column of the table when a time kind is listed | |
### 5.2 Outputs
| output | where | format | fields | who reads it |
|---|---|---|---|---|
| the planted copy | a temporary folder (answers.toml output_row) | parquet, the input's columns and types | as the input | the check |
| findings | the same temporary folder, path given as {output} | parquet, written by the check | the --key columns, the rest ignored | planted_errors |
| results.parquet | --out OUT_DIR | parquet | kind, column, the --key columns, outcome | the caller |
| kinds.parquet | --out OUT_DIR | parquet | kind, caught, missed, false_alarms | the caller |
| plants.parquet | --out OUT_DIR, written after the check ended | parquet | kind, column, the --key columns, old, new (text) | the caller, the tester |
| receipt_draft.parquet | --out OUT_DIR | parquet, DRAFT_SCHEMA | 12 draft fields | the receipt tool |
| receipt_*.parquet | --out OUT_DIR (written by the receipt tool) | parquet, RECEIPT_SCHEMA | 13 receipt fields | the gate |
### 5.3 Time
No market clock: values and the --time column are used as stored. time_out_of_order and extra_event read only the --time values of the given table (decisions.toml "what each plant kind does to the copy"). started_utc is the wall clock (UTC, seconds) at the start; run_s is seconds from start to the draft (R5). Lookahead does not apply: no forecast is made. R12: the tool reads only the table it is given and never picks a file (card real_days).
### 5.4 Empty values and refusals
| case | word shown / written | never |
|---|---|---|
| a refusal of F1 | REFUSED on stderr, each fault on its own line, exit 2, nothing written | a partial output |
| missing_value plant | null in the copy's cell; old = the value as text, new = empty in plants.parquet | a filled value |
| check fails or findings unreadable | every plant missed, no false alarm, receipt FAIL, the check's exit code on stderr | a caught plant, a guess |
| empty findings | every plant missed, no false alarm | an error |
| column empty for a row kind or a false alarm | empty text "" in results.parquet and plants.parquet (answers.toml output_row) | a made-up column |

## 6. Design
### 6.1 Layers
| layer | holds | input | output | contract |
|---|---|---|---|---|
| L1 settings | N/A: every path and choice is an argument (R7, R13) | | | |
| L2 readers | load_table, read_or_refuse (input and plant list), read_findings (finding keys cast to the copy's key types) | paths | pyarrow tables, findings keys | read only; refuse or report, never fix |
| L3 compute | names, is_numeric, entry_faults and plant_faults (refusals), time_numbers, midpoint, class Planter (pick: rows from default_rng without repeat; key_of, record, value_plant, row_plant, extra_event, plant; copy: the planted table), sort_key, match (caught, missed, false alarms), per_kind (the counts) | readers' values, seed | the copy, the plant records, results rows, counts | no I/O; one definition each (6.3) |
| L4 writers and runners | run_check (subprocess), ancestors and find_lab_tool (the receipt tool's place), write_new (exclusive create), fingerprint, write_outputs, draft_table, write_receipt (draft, then the receipt tool as a subprocess) | L3 values | files in the temporary folder and OUT_DIR | never overwrite an output |
| L5 entry | parse_args, prepare (read, refuse, draw), refuse, main | argv | exit code | refuses before any output |
### 6.2 Components
```
src/planted_errors.py  main -> parse_args -> OUT_DIR checks -> prepare: read_or_refuse (input, plant list)
                               -> plant_faults (refuse: exit 2) -> Planter(seed).plant
                            -> Planter.copy -> tmp/copy.parquet
                            -> run_check (subprocess: the --check command split by shlex, {input}/{output} = tmp paths)
                            -> read_findings -> match -> per_kind
                            -> write_outputs (results, kinds, then plants) -> draft_table -> write_receipt
                               (receipt_draft.parquet; subprocess: sys.executable -B <lab>/receipt/src/receipt.py DRAFT OUT_DIR)
```
src/ holds one file: src/planted_errors.py. The receipt tool is found by walking up from the code's folder, then the working folder, to the first folder holding receipt/src, never by a fixed ../.. (the keeper's mutation copy moves src/; notebook 2026-12-07).
### 6.3 The quantity register
| quantity | defined in | unit | inputs | name |
|---|---|---|---|---|
| a plant | make_plants | one row: kind, column, key, old, new | the drawn row and column, the kind's rule | plants.parquet row |
| caught / missed | match | per plant | plant key, the set of finding keys | outcome |
| false alarm | match | per finding key | finding keys not in the plant keys | outcome false_alarm |
| caught, missed, false_alarms per kind | per_kind | counts | results rows | kinds.parquet |
| n_cases, n_pass, n_fail, result | main (from per_kind totals) | counts | results rows | receipt fields |
| tool_fp, input_fp | sha16 | 16 hex | bytes of src/planted_errors.py, of IN.parquet | receipt fields |
### 6.4 Processes, threads and limits
One process. Two child processes, one after the other: the check under test (its time is its own; no limit is given by the ask, see section 19) and the receipt tool (under 1 s). No threads.
### 6.5 Errors, refusals and exit codes
| situation | what the tool does | exit code / word | logged where |
|---|---|---|---|
| wrong arguments | usage on stderr | 2 | stderr |
| any fault of F1 | REFUSED, names each, nothing written | 2 | stderr |
| OUT_DIR is not a folder | REFUSED, nothing written | 2 | stderr |
| an output already in OUT_DIR | REFUSED, names it, nothing written | 2 | stderr |
| an output cannot be written (OSError) | REFUSED, says why | 3 | stderr |
| the check fails or its findings are unreadable | goes on: every plant missed, receipt FAIL | 0 | stderr (the check's exit code), the receipt |
| the receipt tool refuses | keeps the outputs, says so | 3 | stderr |
| done | output paths on stdout | 0 | stdout, the receipt |
### 6.6 Speed and memory design
The table is read once into memory and copied once; plants touch only drawn rows (pyarrow take and concat for row kinds, a set of one cell for value kinds). Matching is a set lookup of key tuples. No cache, no workers.
### 6.7 Same output every time
One numpy default_rng(--seed) draws in one fixed order: the plant list's rows in file order, then each plant's n draws. Outputs are in the order of decisions.toml "order of the output rows". No wall clock in results, kinds or plants; only the receipt holds times.
### 6.8 Extension
A new plant kind is one more rule in make_plants and one more name in the kinds list, with its decisions.toml entry and its tests. Nothing else changes.

## 7. Interfaces
### 7.1 The one command
| subcommand | does | arguments | writes | exit codes |
|---|---|---|---|---|
| (none) | plant, run the check, match, write | --check "CMD {input} {output}" --input IN.parquet --plants PLANTS.parquet --seed S --key COLS --time COL --out OUT_DIR (--time may be left out when no time kind is listed) | results.parquet, kinds.parquet, plants.parquet, receipt_draft.parquet, one receipt | 0 / 2 / 3 |

The card's one command, word for word (answers.toml command):

testlab/.venv/bin/python -B testlab/tools/planted_errors/src/planted_errors.py --check "CHECK COMMAND with {input} and {output}" --input IN.parquet --plants PLANTS.parquet --seed S --key COLS --time COL --out OUT_DIR (ask: a parquet table, a list of plants, a random seed and the run command of the check under test, which reads a table and writes its findings as parquet with the row keys; all are arguments, so any table and any check, generic. The ask names the row keys but does not define them, so the caller gives them as --key, the comma-separated columns that name one row in the table and in the findings; --time names the time column the time-out-of-order and extra-event plants need; planted_errors chooses neither)
### 7.2 Files and APIs other tools read
results.parquet, kinds.parquet, plants.parquet (answers.toml output_row, key_columns); the receipt (RECEIPT_SCHEMA of the receipt tool V0.1).
### 7.3 TOOL.json
N/A: the lab card (testlab/k page) holds the command.

## 8. Implementation
### 8.1 Language, runtime and packages
| item | version | pinned where | licence |
|---|---|---|---|
| Python | 3.11 | testlab/.venv | PSF |
| pyarrow | 25.0.0 | testlab/.venv | Apache-2.0 |
| numpy | 2.4.6 | testlab/.venv | BSD-3-Clause |
Imports set at B4 (card): pyarrow, numpy, subprocess, argparse, sys. The code also imports from the standard library: datetime (started_utc), hashlib (the receipt's tool_fp and input_fp, 16 hex), shlex (to split --check without a shell), tempfile (the temporary folder of answers.toml output_row), time (run_s), pathlib (paths) and typing (Any). B7 level 1 passed with them (state.json runs, 7 Dec 2026 22:26Z).
### 8.2 Code rules
R13: every open() in a with-statement, no bare except, one job per function, no machine path in code (every path is an argument; the receipt tool is found from the code's place). Run with -B. ruff and pyright clean (B7 level 1). No tool, coin, date or test name in the code (R7).
### 8.3 Shared code and copies
N/A: the shared base holds nothing (look-up shared_base); the receipt tool is called, not copied.

## 9. Where everything is placed
### 9.1 The home (testlab/tools/planted_errors)
```
planted_errors/
  ASK.md SCOPE.md ARCHITECTURE.md answers.toml decisions.toml
  src/planted_errors.py   the one command (the only file of src/)
  tests/                  the tester's locked tests: conftest.py, test_planted_errors.py, test_extra_*.py
  receipts/receipts.parquet  the keeper's receipts of the steps (proven at T3)
```
### 9.2 Outside the home
| what | where |
|---|---|
| planted copy, findings | a temporary folder made per run and removed at the end |
| results, kinds, plants, draft, receipt | OUT_DIR given by --out |
| caches | N/A: none |

## 10. Settings
N/A: no settings file; every path and choice is an argument (R7, R13).

## 11. Running it on the Mac
### 11.1 Runner job
N/A: seconds plus the check's time; run directly.
### 11.2 Live services
N/A: not a service.

## 12. Tests
### 12.1 Unit tests per layer
| layer | test file | planted data | checks | runs in |
|---|---|---|---|---|
| L2-L5 | tests/test_*.py (the tester's, T2) | small hand-made tables; fake checks that name every planted key, none, or an extra key, or that fail | F1-F10, N1, N5 | testlab/k test |
### 12.2 Proof of meaning
A separate recount by different code: from plants.parquet and the findings, count caught, missed and false alarms per kind and compare with kinds.parquet and the receipt (R9; look-up "proof": count per error type, never only in total).
### 12.3 Guards
| guard | proves | how |
|---|---|---|
| paths | no machine path in code | B7 level 1 check |
| input unchanged | IN.parquet's bytes are the same after a run | test_known_* / test_property_* |
| the check never sees the plants | plants.parquet is absent while the check runs and outside its folder | test_known_* |
| same output | a re-run with the same seed is byte-identical (N5) | test_property_* |
| mutants | the tests catch planted faults | T3 planted faults: 60 planted, 8 survived and named with their reasons (card survivor_reasons); proven at T3, receipt receipts/receipts.parquet |
### 12.4 Change and refactor gate
N/A: first edition.
### 12.5 Performance
test_speed_* (the tester's limit), read from testlab/k check.

## 13. Release and install
N/A for V0.1: kept in testlab/tools/planted_errors; B8 writes its row in the lab's tools index.

## 14. Operations
### 14.1 Watching it
The caller sees the exit code; a gate sees the receipt; the per-kind counts are in kinds.parquet.
### 14.2 Failure modes
| failure | how it is seen | what happens | what to do |
|---|---|---|---|
| a bad plant list or argument | exit 2, faults on stderr | nothing written | fix the list or the argument |
| the check fails | its exit code on stderr, receipt FAIL | every plant missed | read the check's own error |
| the check hangs | the run does not end | nothing is written | stop it by hand; see section 19 |
| receipt refused | exit 3, the receipt tool's faults on stderr | outputs kept, no receipt | read the faults |
### 14.3 Runbook
`testlab/.venv/bin/python -B testlab/tools/planted_errors/src/planted_errors.py --check "CHECK COMMAND with {input} and {output}" --input IN.parquet --plants PLANTS.parquet --seed S --key COLS --time COL --out OUT_DIR` (the card's command, section 7.1)

## 15. Safety
Reads the input table only and plants in a copy (R6, ASK.md line 5); never overwrites; writes only into the temporary folder and OUT_DIR; the plant list reaches OUT_DIR only after the check ended; reads no real day (card real_days).

## 16. Documents of the tool
| file | holds |
|---|---|
| ASK.md | the ask |
| SCOPE.md | what it is and is not |
| ARCHITECTURE.md | this file |
| answers.toml | the contract (B5) and the tester's claims |
| decisions.toml | every design decision with its source |

## 17. Decisions (each in decisions.toml with its source)
| id | decision | options considered | why this one | consequence | owner ruling / date |
|---|---|---|---|---|---|
| D1 | what each of the seven kinds does to the copy: one decisions.toml entry per kind, each citing the ASK.md line that names it (wrong_value, missing_value: line 2; the other five: line 3) | other edits per kind | the plainest edit the kind's name says, so a check is scored on that kind alone | one rule per kind, testable by hand | decisions.toml, ASK.md lines 2-3 |
| D2 | the jump size comes from the plant list, none chosen here | a fixed size / the caller's | the ask gives no size | a jump entry without size is refused | decisions.toml "jump plant and its size", ASK.md line 3 |
| D3 | rows drawn without repeat with default_rng(--seed); value plants never touch --key columns; too few rows refused | draws with repeat | each finding key names at most one plant | a plant list larger than the table is refused | decisions.toml, ASK.md line 2 |
| D4 | a finding matches a plant on exact --key equality | near keys, time windows | the ask: findings "with the row keys" | a check that names a neighbour row is not credited | decisions.toml, ASK.md line 6 |
| D5 | a false alarm has kind empty | give it a kind | a finding that matches no plant has no kind | one false-alarm row in kinds.parquet | decisions.toml, ASK.md line 7 |
| D6 | receipt counts | other counts | the receipt holds one n_pass and one n_fail | per-kind counts in kinds.parquet | decisions.toml "receipt counts", ASK.md line 8 |
| D6b | result PASS only when every plant is caught and no false alarm | a share of plants caught | the ask: "A check is trusted only when it catches wrong input it was not told about" | a plant the check cannot see makes FAIL; the caller chooses the plants | decisions.toml "receipt result and pass line", ASK.md line 1 |
| D7 | order of the output rows | sort by key / plant order | the same seed gives the same plants, so the same rows in the same order | byte-identical re-runs (N5) | decisions.toml, ASK.md line 9 |

## 18. Words used
| word | means |
|---|---|
| plant | one planted error in the copy: kind, column, row key, old and new value |
| kind | one of wrong_value, missing_value, duplicated_row, removed_row, time_out_of_order, jump, extra_event |
| finding | one row of the check's output parquet, read only by its --key columns |
| key | the values of the --key columns of one row |
| caught | a plant with at least one finding of its exact key |
| missed | a plant with no finding of its key |
| false alarm | a finding whose key matches no plant |
| copy | the planted table the check reads, in the temporary folder |
| receipt | one parquet row in the lab shape, written by the receipt tool |
| sha16 | the first 16 hex of the sha256 of a file's bytes |

## 19. Risks, open questions, what to revisit
| item | kind | when it is decided | who |
|---|---|---|---|
| B4's import list (pyarrow, numpy, subprocess, argparse, sys) leaves out the standard-library modules of section 8.1 | closed | B7 level 1 passed with them (7 Dec 2026 22:26Z) | BUILDER2 |
| the ask gives no time limit for the check under test, so a hanging check hangs the run | risk | if a caller needs a limit, a new ask | the owner |
| a key or time column written as timestamp[s] reads back as timestamp[ms] (pyarrow 25, notebook 2026-12-07): findings keys are cast to the input's key types before matching (read_findings) | risk, handled in code | T2 tests | BUILDER2 |
| a duplicated_row or extra_event whose key equals an existing row: a finding of that key counts once, for the plant | risk | T1 claims | tester |

## 20. Release checklist
N/A for V0.1: not released; the step keeper's steps stand in for it in the test lab.
