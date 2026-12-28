# ARCHITECTURE: cutoff V0.1 (BUILDER2, 7 Dec 2026; registered by BUILDER3 at B8, 8 Dec 2026; status: BUILT, proven at T3, receipt receipts/receipts.parquet)

## 1. Identity
| field | value |
|---|---|
| tool | cutoff (testlab/tools/cutoff) |
| version | V0.1 (first edition, no CHANGELOG entry yet) |
| area | Test lab (testlab), not in volat_release |
| owner seat | BUILDER2 |
| reviewers | the step keeper's tester steps T1-T3 and the door's fresh-agent trial X1 (testlab/keeper/flow.toml) |
| status | BUILT: steps B1-T3 ticked; proven at T3, receipt receipts/receipts.parquet |
| asked by | ASK.md line 1: "Build the cut-off test for the test lab." |
| related | runs the tool under test (any command with one table in and out), the lab's compare tool (testlab/tools/compare/src/compare.py) and receipt tool (testlab/tools/receipt/src/receipt.py), each as its own command (ASK.md lines 5-6, 9); read by the test lab and its gates (SCOPE.md) |

## 2. Purpose and scope
### 2.1 The question it answers
Does a tool with one parquet table in and out give the same output rows at or before a cut time whether or not the input rows after the cut exist; if not, which cut, key, column and values differ (ASK.md lines 1-7). It also proves it can fail, by catching a planted column that holds the next row's value (ASK.md lines 7-8).
### 2.2 What it does NOT do
| nearest expectation | who does it |
|---|---|
| compare two tables itself | the compare tool, run as its own command (ASK.md lines 5-6, "never its own comparison") |
| define a receipt shape | the receipt tool, used as it is (ASK.md line 9) |
| test tools with several tables in or out | not in scope (SCOPE.md; ASK.md line 9) |
| change the input table | nobody: cut copies go to a temporary folder (SCOPE.md) |
| choose the key of an output row | the caller, with --key (decisions.toml) |
| find why a tool leaks | the tool's builder, reading the findings |
### 2.3 Users and how they use it
| user | how | what they read |
|---|---|---|
| the test lab (a gate or a member) | runs the one command on a tool and a table | exit code, OUT_DIR/findings.parquet, cuts.parquet, the receipt |
| the tester | runs it on planted leaking and clean tools | the same files |
### 2.4 Done means
For the tester's tools and tables: a clean tool gives zero findings and a PASS receipt; a tool that reads a later row gives at least one finding at a cut that hides that row, with the cut, key, column and both values; the planted check is caught on every run; each tool run and compare is a separate command; the input file is unchanged after the run (ASK.md lines 1-9).

## 3. Requirements
### 3.1 Functional (tests are the tester's, named at T2)
| id | the tool must | test |
|---|---|---|
| F1 | for each cut, write a copy of the input keeping only rows with --in-time at or before the cut | test_* (T2) |
| F2 | run the tool under test on the full input and on each copy, through its --run command with {input} and {output} replaced | test_* (T2) |
| F3 | keep only output rows with --out-time at or before the cut, from both runs, and compare them with the compare tool keyed by --key | test_* (T2) |
| F4 | write one findings row per compare difference: cut, key, column, with_later, without_later, planted | test_* (T2) |
| F5 | write one cuts row per cut: cut, n_rows_full, n_rows_cut, n_findings, planted; and one row for the planted check | test_* (T2) |
| F6 | take cuts from --cuts, or draw --random N distinct input times seeded by --seed | test_* (T2) |
| F7 | plant planted_next (the next row's --in-time) in each table given to the pass-through tool, and report it caught when a cut gives a finding | test_* (T2) |
| F8 | write one receipt in the lab shape through the receipt tool: PASS only when n_fail is 0 and the plant was caught | test_* (T2) |
| F9 | a tool run that fails gives that cut one finding with column empty and the error text in with_later, and a FAIL receipt | test_* (T2) |
| F10 | never change the input file; write only into OUT_DIR and a temporary folder | test_* (T2) |
### 3.2 Non-functional
| id | need | target | measured by |
|---|---|---|---|
| N1 | speed | two tool runs and one compare per cut, plus the plant runs; cutoff's own work is seconds | the tester's tests (R11) |
| N2 | memory peak | one input table and two output tables at once | N/A: not measured in V0.1, lab tables are small |
| N3 | disk written per run | findings.parquet, cuts.parquet, draft and receipt in OUT_DIR; copies and outputs in a temporary folder removed at the end | test_* (T2) |
| N4 | cores | 1; cuts run one after another | |
| N5 | same output every time | same rows for the same arguments and seed; the receipt differs only in its times | test_* (T2) |
| N6 | availability | N/A: not a service | |
| N7 | readable by any parquet reader | plain pyarrow types (text, timestamp, int64, bool) | test_* (T2) |
### 3.3 Constraints
Mac mini; the lab env testlab/.venv (Python 3.11), pyarrow 25.0.0 (look-up "libraries", testlab/k page). No runner job: a run takes seconds to minutes, depending on the tool under test.
### 3.4 Owner laws that apply
Lab rules of 7 Dec 2026 (testlab/keeper/RULES.md), set at B2 on the card: R1, R2, R3, R4, R6, R7, R9, R11, R12, R13 (testlab/k page, "rules").

## 4. Context
```
 IN.parquet --cut copies--> [ tool under test ] --outputs--> [ cutoff ] --two tables per cut--> [ compare tool ]
                                                                 |  <--cells, only_first, only_second--+
                                                                 +--> OUT_DIR/findings.parquet, cuts.parquet
                                                                 +--draft--> [ receipt tool ] --> OUT_DIR/receipt
```
| neighbour | direction | what passes | contract | owner seat |
|---|---|---|---|---|
| the caller's table | in | any parquet table with --in-time | card: input | the caller |
| tool under test | out and in (called) | a parquet table in, a parquet table out | --run text with {input} and {output} (card: command) | the caller |
| compare tool | out and in (called) | two parquet tables, --keys; back cells.parquet, only_first.parquet, only_second.parquet | testlab/tools/compare/answers.toml | BUILDER |
| receipt tool | out (called) | one-row draft parquet | DRAFT_SCHEMA in testlab/tools/receipt/src/receipt.py | BUILDER |
| the caller | out | findings.parquet, cuts.parquet, receipt | card: output_row, key_columns, receipt_fields | BUILDER2 |

## 5. Data
### 5.1 Inputs
| input | setting key | path | format | size | checked how before start | rebuild if missing |
|---|---|---|---|---|---|---|
| the table | --input | given by the caller | parquet, any schema | lab tables, seconds | readable, --in-time in its schema; else refused, nothing written | the caller's |
| run command | --run | text | must hold {input} and {output} | | else refused | |
| time columns | --in-time, --out-time | names | --in-time checked in the input; --out-time checked in each output | | | |
| key | --key | comma-separated output column names | passed as is to compare | | | |
| cuts | --cuts T1,T2 or --random N --seed S | UTC times, or a count and a seed | exactly one of the two | | else refused | |
### 5.2 Outputs
| output | where | format | fields | who reads it |
|---|---|---|---|---|
| findings.parquet | --out OUT_DIR | parquet | cut (timestamp UTC), key (text), column (text), with_later (text), without_later (text), planted (bool) | the caller |
| cuts.parquet | --out OUT_DIR | parquet | cut (timestamp UTC), n_rows_full, n_rows_cut, n_findings (int64), planted (bool) | the caller |
| receipt_draft.parquet | --out OUT_DIR | DRAFT_SCHEMA | the draft fields | the receipt tool |
| receipt_*.parquet | --out OUT_DIR (written by the receipt tool) | RECEIPT_SCHEMA | the receipt fields (card: receipt_fields) | the gate |
### 5.3 Time
All times UTC. A cut copy keeps input rows with --in-time at or before the cut; the compared output rows are those with --out-time at or before the cut (decisions.toml, first decision). started_utc is the wall clock at start (seconds); run_s is time from start to the draft. Cutoff itself has no lookahead to guard: it is the guard. It reads no real day of its own (card: real_days).
### 5.4 Empty values and refusals
| case | word shown / written | never |
|---|---|---|
| a row in one run only | one finding: column empty, the row's values as text on its side, the other side empty | dropped |
| a missing value in a cell | as compare writes it (missing equals only missing) | filled |
| tool under test fails | one finding: column empty, with_later = the error text; receipt FAIL | a silent skip |
| no finding | findings.parquet with zero rows and its columns | no file |
| bad arguments, input unreadable, --in-time missing | REFUSED on stderr, exit 2, nothing written | a partial output |

## 6. Design
### 6.1 Layers
| layer | holds | input | output | contract |
|---|---|---|---|---|
| L1 settings | N/A: every path is an argument (R7, R13) | | | |
| L2 reader | read_input | --input, --in-time | the input table | read only; refuses a missing column |
| L3 compute | cut_times, cut_copy, plant_next, keep_until, to_findings | table, cuts, seed, compare outputs | cut list, copies, planted tables, finding rows | no I/O; one definition each |
| L4 runners and writers | run_tool, run_compare, write_tables, write_receipt | file paths | files in the temporary folder and OUT_DIR | each tool, compare and receipt run as its own command through subprocess |
| L5 entry | main | argv | exit code | refuses before any output |
### 6.2 Components
Files of src/: src/cutoff.py and src/passthrough.py (no other file).
```
src/cutoff.py     main -> parse_args -> check_args (read_input -> load_table; cut_list -> parse_cut | random_cuts -> as_utc)
                  Lab.test_tool: Lab.run (Lab.place -> run_tool -> read_output) on the full input once and on each
                    keep_until copy -> Lab.compare_cuts -> compare_all (stack -> run_compare -> find_lab_tool, ancestors)
                    -> to_findings (row_text) or run_failed
                  Lab.test_plant: plant_next (full, each copy) -> Lab.pass_through (passthrough.main) -> Lab.compare_cuts
                  -> write_outputs (write_new) -> fingerprint -> draft_table -> write_receipt (subprocess: receipt tool)
                  refusals: refuse; exceptions Refused (exit 2), ToolFailed (exit 3)
src/passthrough.py  main: reads its input table, writes it unchanged to its output (the tool given the planted column)
```
The full-input output is made once and reused for every cut. All cuts' pairs go to the compare tool in one run, tagged by
the column __cutoff_cut__ (compare_all). Proven at T3, receipt receipts/receipts.parquet.
### 6.3 The quantity register
| quantity | defined in | unit | inputs | name |
|---|---|---|---|---|
| cut copy | cut_copy | rows | input, cut | (temporary file) |
| n_rows_full, n_rows_cut | keep_until | rows | outputs, cut | cuts.parquet |
| n_findings | to_findings | rows | compare outputs | cuts.parquet |
| planted_next | plant_next | the --in-time type | one table's own rows, sorted by --in-time | planted column |
| n_cases, n_pass, n_fail | main | cuts | cuts.parquet rows (planted = false) | receipt |
| tool_fp, input_fp | fingerprint | 16 hex | bytes of src/cutoff.py, of the input file | receipt |
### 6.4 Processes, threads and limits
One process; child processes one at a time: the tool under test (the full run once, then once per cut copy), the compare tool (once for the tool under test, once for the planted check) and the receipt tool. The pass-through tool src/passthrough.py is called in process (passthrough.main) on written files. No threads. A child that exits non-zero is a finding (tool under test) or a refusal (compare, receipt).
### 6.5 Errors, refusals and exit codes
| situation | what the tool does | exit code / word | logged where |
|---|---|---|---|
| wrong arguments, input unreadable, --in-time missing, --run without {input} or {output} | REFUSED, names it, nothing written | 2 | stderr |
| findings.parquet already in OUT_DIR, compare or receipt tool fails | REFUSED, says which | 3 | stderr |
| tool under test fails | a finding, receipt FAIL | 0 when the receipt is written | findings.parquet |
| done | paths on stdout | 0 | stdout |
### 6.6 Speed and memory design
The full-input run is done once, not per cut. Copies are filtered with pyarrow.compute on --in-time. No cache, no workers.
### 6.7 Same output every time
--random draws with random.Random(--seed); cuts sorted ascending; findings sorted by cut, key, column; written with pyarrow defaults. The receipt's times are its named by-design difference.
### 6.8 Extension
N/A: one job by scope ("Keep it small", ASK.md line 10).

## 7. Interfaces
### 7.1 The one command
| subcommand | does | arguments | writes | exit codes |
|---|---|---|---|---|
| (none) | the cut-off test | --run TEXT --input IN.parquet --in-time COL --out-time COL --key COLS (--cuts T1,T2 or --random N --seed S) --out OUT_DIR | findings.parquet, cuts.parquet, draft, receipt | 0 / 2 / 3 |

The command, word for word from the card:

testlab/.venv/bin/python -B testlab/tools/cutoff/src/cutoff.py --run "TOOL COMMAND with {input} and {output}" --input IN.parquet --in-time COL --out-time COL --key COLS (--cuts T1,T2 | --random N --seed S) --out OUT_DIR (ask: a run command that reads one parquet table and writes one parquet table, the time column of each, and a list of cut times or a count of random cut times; all are arguments, so any tool with one table in and out, generic. The ask names the key of a finding but does not define it, so the caller gives it as --key: the comma-separated output columns that name one output row, passed as is to the compare tool; cutoff chooses no key itself)
### 7.2 Files and APIs other tools read
findings.parquet and cuts.parquet (card: output_row, key_columns); the receipt (RECEIPT_SCHEMA of the receipt tool).
### 7.3 TOOL.json
N/A: the lab card (testlab/k page) holds the command.

## 8. Implementation
### 8.1 Language, runtime and packages
| item | version | pinned where | licence |
|---|---|---|---|
| Python | 3.11 | testlab/.venv | PSF |
| pyarrow | 25.0.0 | testlab/.venv | Apache-2.0 |
Imports (B4, card): argparse, pathlib, random, subprocess, sys, tempfile, pyarrow, pyarrow.compute, pyarrow.parquet.
The code also imports the standard library's datetime, hashlib, shlex, time and typing, and the file beside it, passthrough.
### 8.2 Code rules
R13: every open() in a with-statement, no bare except, one job per function, no machine path in code; sibling lab tools are found by searching the folders above the code and the working folder, never by a fixed ../.. (notebook, 7 Dec). Run with -B. ruff and pyright clean (B7 level 1); pyarrow.compute called through pc.call_function.
### 8.3 Shared code and copies
N/A: the shared base holds nothing (look-up shared_base); compare and receipt are run, not copied.

## 9. Where everything is placed
### 9.1 The home (testlab/tools/cutoff)
```
cutoff/
  ASK.md SCOPE.md ARCHITECTURE.md answers.toml decisions.toml
  src/cutoff.py         the one command
  src/passthrough.py    the pass-through tool for the planted check
  tests/                the tester's locked tests
```
### 9.2 Outside the home
| what | where |
|---|---|
| findings, cuts, draft, receipt | OUT_DIR given by --out |
| cut copies, tool outputs, compare outputs | a tempfile.TemporaryDirectory, removed at the end |
| caches | N/A: none |

## 10. Settings
N/A: no settings file; every path is an argument (R7, R13).

## 11. Running it on the Mac
### 11.1 Runner job
N/A: run directly in the lab.
### 11.2 Live services
N/A: not a service.

## 12. Tests
### 12.1 Unit tests per layer
| layer | test file | planted data | checks | runs in |
|---|---|---|---|---|
| L2-L5 | tests/test_*.py (the tester's, T2) and tests/test_extra_*.py (T3) | small tables, a clean tool, a tool that reads the next row, a failing tool, the real sample testlab/real_cases/cuts/CUT_SOL_20251014.parquet | F1-F10, N5 | testlab/k test; proven at T3, receipt receipts/receipts.parquet |
### 12.2 Proof of meaning
The planted column is the built-in proof that the test can fail (ASK.md lines 7-8; look-up "proof"); a clean pass-through on the input without the plant must give zero findings.
### 12.3 Guards
| guard | proves | how |
|---|---|---|
| paths | no machine path in code | B7 level 1 check |
| one comparison | no comparison code of its own | compare run as a command (tests, code review) |
| mutants | the tests catch planted faults | T3 |
| input unchanged | the input's bytes are the same after a run | test_* (T2) |
### 12.4 Change and refactor gate
N/A: first edition.
### 12.5 Performance
The tester's speed tests, read from testlab/k check.

## 13. Release and install
N/A for V0.1: kept in testlab/tools/cutoff; B8 writes its row in the lab's tools index.

## 14. Operations
### 14.1 Watching it
The caller sees the exit code; the gate sees the receipt.
### 14.2 Failure modes
| failure | how it is seen | what happens | what to do |
|---|---|---|---|
| bad arguments or input | exit 2 | nothing written | fix the arguments |
| OUT_DIR already holds findings.parquet | exit 3 | nothing replaced | give a new OUT_DIR |
| compare or receipt tool fails | exit 3, its error on stderr | partial files may stay in OUT_DIR | read the error |
| tool under test hangs | the run does not end | N/A in V0.1: no kill limit | stop it by hand; see section 19 |
### 14.3 Runbook
`testlab/.venv/bin/python -B testlab/tools/cutoff/src/cutoff.py --run "TOOL {input} {output}" --input IN.parquet --in-time COL --out-time COL --key COLS --cuts T1,T2 --out OUT_DIR`

## 15. Safety
Reads the input only; never overwrites; writes only into OUT_DIR and its temporary folder; reads no real day (card: real_days). It runs the command the caller gives, so it runs only what the caller would run anyway.

## 16. Documents of the tool
| file | holds |
|---|---|
| ASK.md | the ask |
| SCOPE.md | what it is and is not |
| ARCHITECTURE.md | this file |
| answers.toml | the contract (B5) |
| decisions.toml | every design decision with its source |

## 17. Decisions (each also in decisions.toml with its source)
| id | decision | options considered | why this one | consequence | owner ruling / date |
|---|---|---|---|---|---|
| D1 | a copy keeps rows at or before the cut; outputs compared at or before the cut | before / at or before | ASK.md line 4 ("every row after the cut removed") | a row at the cut is kept | ASK.md line 4 |
| D2 | the compare key is --key from the caller | cutoff picks / caller gives | the ask names a key but does not define it | generic | ASK.md line 6 |
| D3 | every compare output row is a finding, no tolerance | tolerance / none | "Any difference is a finding" | float noise is a finding | ASK.md line 6 |
| D4 | planted_next built per table, given to a pass-through tool | plant into the tool under test / pass-through | a generic tool cannot be made to read a column it does not know | the plant proves cutoff, not the tool | ASK.md line 7 |
| D5 | --random draws distinct input times with --seed | any time / input times | each input time is a distinct copy | repeatable, no duplicate copies | ASK.md line 4 |
| D6 | receipt counts per cut; PASS when n_fail is 0 and the plant caught | other counts | "the test proves it can fail" | a run whose plant is missed fails | ASK.md line 8 |
| D7 | pass_line = 'n_fail = 0 and planted caught', pass_line_utc = started_utc | empty / a text | the receipt tool refuses empty text | | ASK.md line 9 |

## 18. Words used
| word | means |
|---|---|
| cut | a UTC time; the copy keeps input rows at or before it |
| cut copy | the input with every row after the cut removed |
| full run, cut run | the tool under test run on the full input, on the cut copy |
| finding | one difference the compare tool reports between the two runs' output rows at or before the cut |
| with_later, without_later | the value in the full run, in the cut run, as text |
| planted_next | the next row's --in-time value, built from one table's own rows |
| caught | the planted check gives at least one finding |
| receipt | one parquet row in the lab shape, written by the receipt tool |

## 19. Risks, open questions, what to revisit
| item | kind | when it is decided | who |
|---|---|---|---|
| a tool under test that hangs is not stopped (no kill limit in the ask) | risk | if the tester asks for a limit at T2 | tester, BUILDER2 |
| how the key of a row is written as one text (key column values joined) | question | at T2 by the tester's claims | tester |
| a tool whose output has no row at or before a cut gives n_rows 0 in both runs, no finding | revisit | if a caller needs it reported | BUILDER2 |

## 20. Release checklist
N/A for V0.1: not released; the step keeper's steps stand in for it in the test lab.
