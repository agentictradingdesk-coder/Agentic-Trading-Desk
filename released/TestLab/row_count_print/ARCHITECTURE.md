# ARCHITECTURE: row_count_print V0.1 (BUILDER8, 10 Dec 2026; written at B6 before any code, made equal to the code at B8)

## 1. Identity
| field | value |
|---|---|
| tool | row_count_print (testlab/tools/row_count_print) |
| version | V0.1 (first edition) |
| area | Test lab |
| owner seat | BUILDER8 |
| reviewers | the keeper's independent review of each step, TESTER7 (T2, T3), the fresh trial (X1) |
| status | BUILT, at B8 (register) |
| asked by | Scribe, 2026-12-10T22:14Z (ASK.md, Requester); design by the lab owner, 10 Dec 2026 |
| related | imports the released row_count V1_0; read by Scribe |

## 2. Purpose and scope
### 2.1 The question it answers
How many rows of one parquet table hold each distinct value of one column, printed on the screen, so a seat that cannot read parquet can see it.
### 2.2 What it does NOT do
As in SCOPE.md: no change to row_count V1_0 or its outputs, one column only, no sums, means or shares, no change to the input, no pass or fail.
### 2.3 Users and how they use it
| user | how | what they read |
|---|---|---|
| Scribe | the hourly check of the fast_judge service: --column coin and --column judged, with --print | the printed lines |
### 2.4 Done means
The ask's three examples and the empty planted table give exactly the expected lines and exit codes, each call in under 1 s. The ask's "Accepted when" (one real hour) waits for the first real MINUTES.parquet (section 19).

## 3. Requirements
### 3.1 Functional (the tests are the tester's, in tests/test_row_count_print.py)
| id | the tool must | asked by | test |
|---|---|---|---|
| F1 | --print: one line per distinct value, value then a tab then n_rows, in V1_0's order | ask, Output | test_known_example_1_coin, test_known_count_and_order_come_from_v1_0 |
| F2 | print a missing value as NULL, after the other values | ask example 1 | test_known_example_1_coin, test_known_all_missing |
| F3 | print TOTAL, a tab and the table's row count as the last line, exit 0 | ask examples 1 and 2 | test_known_example_2_judged |
| F4 | an empty table prints only TOTAL and 0 | ask example 2 | test_known_example_2_empty_table |
| F5 | a column not in the table: V1_0's refusal on stderr, exit 2, nothing on stdout, nothing written | ask example 3 | test_planted_example_3_missing_column, test_planted_missing_column_with_out_writes_nothing |
| F6 | neither --print nor --out: refused, exit 2 | design step 3 | test_planted_neither_print_nor_out |
| F7 | --out: counts.parquet and the receipt exactly as V1_0 leaves them; with --print too, both happen | design step 3 | test_known_out_alone_leaves_v1_0_files, test_known_print_and_out_both_happen |
| F8 | --print alone writes no file, and the input is never changed | design step 5 | test_planted_print_alone_writes_no_file_and_keeps_the_input |
| F9 | a tab or a line break inside a value is printed as one space | design, Hazards | test_known_tab_and_breaks_become_one_space |
### 3.2 Non-functional
| id | need | target | measured by |
|---|---|---|---|
| N1 | speed | 1 s a call (ask, Speed budget) | test_speed_one_call_within_1_s (best of 3 calls, 900 rows) |
| N2 | memory peak | N/A: one column of one hour, hundreds of rows | |
| N3 | disk written per run | none with --print alone | F8 |
| N4 | cores | 1 | |
| N5 | same output every time | the same printed lines on a re-run | test_property_shuffled_rows_give_the_same_print |
| N6 | availability | N/A: not a service | |
### 3.3 Constraints
The lab's python testlab/.venv/bin/python, with pyarrow 25.0.0 reached through row_count (look-up, libraries).
### 3.4 Owner laws that apply
The lab rules set at B2: R1, R3, R4, R6, R7, R9, R12, R13 (the design's own list), and lessons CL02, CL03.

## 4. Context
```
 TABLE.parquet --> [ row_count_print ] --> lines on the screen --> Scribe
                        | imports
                        v
                   row_count V1_0 (released) --> counts.parquet and receipt, only with --out
```
| neighbour | direction | what passes | contract | owner seat |
|---|---|---|---|---|
| the caller's table | in | any parquet table | --table, --column | the caller |
| row_count V1_0 | called in the same process | load_column, count_values, Refused, refuse, main | the released src/row_count.py | the test lab |

## 5. Data
### 5.1 Inputs
| input | setting key | path | format | size | checked how before start | rebuild if missing |
|---|---|---|---|---|---|---|
| the table | --table | given by the caller | parquet, any columns, types, units and clock as stored | a real hour is hundreds of rows | V1_0's load_column: readable, and the column is there | the caller's |
### 5.2 Outputs
| output | where | format | fields | who reads it |
|---|---|---|---|---|
| the printed lines | stdout, with --print | text lines | value, tab, n_rows; last line TOTAL | Scribe |
| counts.parquet and the receipt | --out folder, written by V1_0 | as V1_0 | as V1_0 | the caller |
### 5.3 Time
N/A: no clock is read; a time value is counted as stored, and the tool reads no day by itself (ask, Data it reads).
### 5.4 Empty values and refusals
| case | word shown | never |
|---|---|---|
| a missing value | NULL, last before TOTAL | a blank, or left out |
| an empty table | TOTAL and 0 | an error |
| a column not in the table, or a table that cannot be read | V1_0's REFUSED line on stderr, exit 2 | a line on stdout |

## 6. Design
### 6.1 Layers
| layer | holds | input | output | contract |
|---|---|---|---|---|
| L1 settings | the place of the released row_count.py, below the home folder | | a path | the only path in the code |
| L2 readers | N/A: V1_0's load_column | | | |
| L3 compute | N/A: V1_0's count_values | | | nothing is counted a second way |
| L4 writers | count_lines: V1_0's counts and row count to text lines | counts, row count | list of lines | no file, no counting |
| L5 entry | load_row_count, parse_args, main | argv | exit code | refuses before any output |
### 6.2 Components
```
main -> parse_args -> neither --print nor --out: refused, exit 2
     -> load_row_count   (importlib, from the released file)
     -> --out given:   V1_0 main(--table, --column, --out); a non-zero exit ends the run with that exit
     -> --print given: V1_0 load_column -> V1_0 count_values -> count_lines -> stdout
     -> V1_0 Refused:  V1_0 refuse (REFUSED on stderr, exit 2)
```
src/ holds one file, src/row_count_print.py. With both flags V1_0 runs first, so TOTAL is the last line on the screen.
### 6.3 The quantity register
| quantity | defined in | unit | inputs | name |
|---|---|---|---|---|
| n_rows | V1_0 count_values, not here | rows | the column | n_rows |
| total | the row count of the table V1_0's load_column returns | rows | the column | TOTAL |
### 6.4 Processes, threads and limits
One process. With --out, V1_0 starts its receipt tool as it always does.
### 6.5 Errors, refusals and exit codes
| situation | what the tool does | exit code | logged where |
|---|---|---|---|
| wrong arguments, or neither --print nor --out | refused before anything is read | 2 | stderr |
| a column not in the table, or a table that cannot be read | V1_0's refusal | 2 | stderr |
| --out: V1_0 ends with another exit | the same exit, nothing printed after it | V1_0's | stderr |
| done | | 0 | stdout |
### 6.6 Speed and memory design
One column read once with --print alone; nothing kept.
### 6.7 Same output every time
V1_0's sort fixes the order; no clock or chance in the lines.
### 6.8 Extension
N/A: one job by scope.

## 7. Interfaces
### 7.1 The one command
| subcommand | does | arguments | writes | exit codes |
|---|---|---|---|---|
| (none) | prints the counts, or leaves V1_0's files, or both | --table, --column, at least one of --print and --out | nothing with --print alone | 0 / 2, with --out also V1_0's 3 |

The contract's one command, word for word:
testlab/.venv/bin/python -B testlab/tools/row_count_print/src/row_count_print.py --table TABLE.parquet --column NAME [--print] [--out OUT_DIR] (design step 1). --table and --column are required, any parquet table and any of its columns, so it is generic. At least one of --print and --out is given, neither is refused with exit 2 (design step 3)
### 7.2 Files and APIs other tools read
None of its own; with --out, V1_0's.
### 7.3 TOOL.json
N/A: the lab's card holds the command.

## 8. Implementation
### 8.1 Language, runtime and packages
| item | version | pinned where | licence |
|---|---|---|---|
| Python | 3.11 | testlab/.venv | PSF |

Imports (B4): the released row_count.py (loaded from its file), argparse, importlib, sys, pathlib; and types, standard library, for one type hint.
### 8.2 Code rules
R13; run with -B; ruff and pyright clean; one job per function.
### 8.3 Shared code and copies
N/A: row_count V1_0 is imported from its release, not copied.

## 9. Where everything is placed
### 9.1 The home
```
testlab/tools/row_count_print/
  ASK.md SCOPE.md ARCHITECTURE.md answers.toml decisions.toml
  src/row_count_print.py   the one command (the only file of src/)
  tests/                   the tester's locked tests (conftest.py, test_row_count_print.py, test_extra_faults.py)
  proof/                   the B7 dispute's proof (pyarrow_import_writes_stderr.py)
  receipts/receipts.parquet   the receipts of the checks
```
### 9.2 Outside the home
Read: ${HOME_DIR}/volat_release/TestLab/row_count/ROW_COUNT_V1_0/src/row_count.py and the caller's table. Written: only the caller's --out folder, by V1_0.

## 10. Settings
N/A: every input is an argument.

## 11. Running it on the Mac
N/A: run directly, well under a second; not a service.

## 12. Tests
### 12.1 Unit tests per layer
The tester's, at T2 and T3: the ask's three examples and the empty planted table, then F6 to F9 (the names are in 3.1).
### 12.2 Proof of meaning
The expected lines are the request's hand count of the 10 planted rows, never recorded from the tool (look-up, proof; R9).
### 12.3 Guards
Input unchanged; no file written with --print alone; V1_0's files unchanged with --out; the keeper's planted faults.
### 12.4 Change and refactor gate
N/A: first edition.
### 12.5 Performance
1 s a call (ask, Speed budget).
### 12.6 Claims checked, each with its step and its receipt
| claim | step | receipt |
|---|---|---|
| known answers and planted inputs (21 of 21 tests) | proven at T3, level 2 | receipts/receipts.parquet |
| random inputs (2 of 2) | proven at T3, level 3 | receipts/receipts.parquet |
| equal to the separate recount (2 of 2) | proven at T3, level 4 | receipts/receipts.parquet |
| one call within 1 s (1 of 1) | proven at T3, speed | receipts/receipts.parquet |
| every line of src/row_count_print.py run by a test (44 of 44) | proven at T3, coverage | receipts/receipts.parquet |
| planted faults in the code: a sample of 60, none survived | proven at T3, level 5 | receipts/receipts.parquet |
| the lab's own table testlab/TOOLS_INDEX.parquet counted right (1 of 1) | proven at T3, real sample | receipts/receipts.parquet |
| a fresh agent ran the command and its output matched the card | proven at X1 | receipts/receipts.parquet |

## 13. Release and install
B8 writes its row in the lab's tools index; a release is the keeper's.

## 14. Operations
The caller sees the exit code and the lines. A refusal names its cause on stderr; the caller corrects the argument. Normal run: the command of section 7.1, from the lab's root.

## 15. Safety
Reads only; writes nothing unless --out is given; never overwrites (V1_0's own rule).

## 16. Documents of the tool
| file | holds |
|---|---|
| ASK.md | the request and the design |
| SCOPE.md | what it is and is not |
| ARCHITECTURE.md | this file |
| answers.toml, decisions.toml | the contract; each decision with its source |

## 17. Decisions (each is in decisions.toml with its whole source line)
| id | decision | source in ASK.md |
|---|---|---|
| D1 | a missing value is the word NULL, last before TOTAL | Meanings decided 1 |
| D2 | the last line is TOTAL, a tab and the table's row count | Output |
| D3 | --print and --out together: both happen | Meanings decided 2 |
| D4 | neither given: refused, exit 2 | Meanings decided 3 |
| D5 | an empty table prints only TOTAL and 0 | Meanings decided 4 |
| D6 | a tab or line break inside a value is printed as one space | Hazards |
| D7 | the count, the sort and the missing-column refusal come from V1_0 only | Never recompute |
| D8 | nothing is written unless --out is given | Steps inside the tool 5 |
| D9 | the limit is 1 s a call | Speed budget |

## 18. Words used
| word | means |
|---|---|
| value | one distinct value of the column, the missing value included once |
| n_rows | the rows that hold the value |
| TOTAL | the table's row count |
| V1_0 | the released row_count V1_0 |

## 19. Risks, open questions, what to revisit
| item | kind | when it is decided | who |
|---|---|---|---|
| no real MINUTES.parquet exists yet, so "Accepted when" cannot be run | risk | the first real hour | Scribe |
| the ask's examples call row_count.py, the design names src/row_count_print.py; the design is followed | note | settled by the design | lab owner |
| with both flags V1_0's own two path lines come on the screen before the counts, and the column is read once by V1_0 and once for the print | note | settled: the tests accept it | tester |
| in a member's sandbox pyarrow may write its own cpu_info lines on stderr; stdout and the exit code are right | note | settled by the B7 dispute | tester |
| V1_0 finds the receipt tool from the working folder, so --out is run from the lab's root | risk | with --out only | caller |
| a stored text "NULL" and a missing value print alike; the missing one is the later line | risk | if a caller needs it | Scribe |
| a column V1_0 cannot count (a list, or one named n_rows) ends in V1_0's own error, non-zero | risk | if a caller needs it | test lab |

## 20. Release checklist
N/A for V0.1: not released; the keeper's steps stand in for it, ticked up to X1, with B8 open.
