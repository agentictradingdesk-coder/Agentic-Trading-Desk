# ARCHITECTURE: gate V0.1 (BUILDER2, 7 Dec 2026; status: DRAFT)

## 1. Identity
| field | value |
|---|---|
| tool | gate (testlab/tools/gate) |
| version | V0.1 (first edition, no CHANGELOG entry yet) |
| area | Test lab (testlab), not in volat_release |
| owner seat | BUILDER2 |
| reviewers | the step keeper's tester steps T1-T3 and the door's fresh-agent trial X1 (testlab/keeper/flow.toml) |
| status | registered at B8 (8 Dec 2026); the newest/tie/empty-list meanings follow lab owner ruling 1 (testlab/rulings/gate_1.md) |
| asked by | ASK.md line 1: "Build the gate for the test lab." |
| related | reads the receipt files of the receipt tool (testlab/tools/receipt) and runs that tool as its own command to write its own receipt (ASK.md lines 2, 7); called by whoever is about to run a tool on real days (SCOPE.md) |

## 2. Purpose and scope
### 2.1 The question it answers
May this tool, at this version fingerprint, run on real days: has every check it needs a newest receipt for this version that passed, with its pass line written before its run (ASK.md lines 1-6)?
### 2.2 What it does NOT do
| nearest expectation | who does it |
|---|---|
| run the lab checks | the checks themselves; the gate only reads their receipts (SCOPE.md) |
| read a tool's code, outputs or logs | nobody: the gate reads receipts only (ASK.md line 2) |
| choose which checks a tool needs | the caller, in the checks table (ASK.md line 3) |
| define the receipt shape | the receipt tool (ASK.md line 7) |
| compute a tool's version fingerprint | the caller gives it as --tool-fp (ASK.md line 3) |
### 2.3 Users and how they use it
| user | how | what they read |
|---|---|---|
| a member or a runner about to run a tool on real days | runs the one command | exit code (0 pass, 1 fail), OUT_DIR/gate.parquet |
| the tester | runs it on small fake receipt folders | the same, and the gate's own receipt |
### 2.4 Done means
For the tester's fake receipts: all-pass gives exit 0 and a pass verdict; each fail reason (no receipt, receipt failed, pass line not before the run, other version fingerprint, an older pass hidden by a newer fail, no needed check listed) gives exit 1 with that reason in its check row's why; one receipt in the lab shape is written for every judged run (ASK.md lines 4-7; look-up "proof").

## 3. Requirements
### 3.1 Functional (tests are the tester's, named at T2)
| id | the tool must | test |
|---|---|---|
| F1 | take the needed checks as the distinct check values of rows with tool = --tool and required true | test_* (T2) |
| F2 | read every receipt_*.parquet in --receipts and keep those with tool = --tool and check = a needed check | test_* (T2) |
| F3 | for each needed check, pick the newest receipt with tool_fp = --tool-fp (latest written_utc, then started_utc; a tie passes only if every tied receipt passes) | test_* (T2) |
| F4 | pass a check only when that receipt has result PASS and pass_line_utc < started_utc | test_* (T2) |
| F5 | write gate.parquet: one row per needed check (check, found, passed, why) in check name order, then one verdict row (check null) | test_* (T2) |
| F6 | verdict pass only when at least one check is needed and every needed check passed; exit 0 on pass, 1 on fail | test_* (T2) |
| F7 | write one receipt in the lab shape through the receipt tool, run as its own command | test_* (T2) |
| F8 | refuse with exit 2 and write nothing when it cannot judge (bad arguments, missing columns, unreadable file, FP not 16 lowercase hex) | test_* (T2) |
| F9 | never read anything but the checks table and receipt files; never change them | test_* (T2), code review |
### 3.2 Non-functional
| id | need | target | measured by |
|---|---|---|---|
| N1 | speed | reads a folder of small one-row files; seconds | the tester's tests (R11 not on the card; no target set) |
| N2 | memory peak | the checks table and one row per receipt | N/A: not measured in V0.1, receipt folders are small |
| N3 | disk written per run | gate.parquet, the draft and the receipt | test_* (T2) |
| N4 | cores | 1 | |
| N5 | same output every time | same gate.parquet for the same inputs; the receipt differs only in its times | test_* (T2) |
| N6 | availability | N/A: not a service | |
| N7 | readable by any parquet reader | plain pyarrow types (text, bool) | test_* (T2) |
### 3.3 Constraints
Mac mini; the lab env testlab/.venv (Python 3.11), pyarrow 25.0.0 (look-up "libraries", testlab/k page). No runner job.
### 3.4 Owner laws that apply
Lab rules of 7 Dec 2026 (testlab/keeper/RULES.md), set at B2 on the card: R1, R2, R3, R4, R5, R7, R8, R13 (testlab/k page, "rules").

## 4. Context
```
 CHECKS.parquet --+
                  +--> [ gate ] --> OUT_DIR/gate.parquet, exit 0/1
 RECEIPTS_DIR ----+        |
                           +--draft--> [ receipt tool ] --> OWN_RECEIPT_DIR/receipt_*.parquet
```
| neighbour | direction | what passes | contract | owner seat |
|---|---|---|---|---|
| the caller | in | --tool, --tool-fp, the checks table | card: input | the caller |
| the receipt files | in | one-row receipt parquets | RECEIPT_SCHEMA in testlab/tools/receipt/src/receipt.py | BUILDER |
| receipt tool | out (called) | one-row draft parquet | DRAFT_SCHEMA in testlab/tools/receipt/src/receipt.py | BUILDER |
| the caller | out | gate.parquet, exit code, the gate's receipt | card: output_row, key_columns, receipt_fields | BUILDER2 |

## 5. Data
### 5.1 Inputs
| input | setting key | path | format | size | checked how before start | rebuild if missing |
|---|---|---|---|---|---|---|
| tool name | --tool | text | non-empty | | else refused | |
| version fingerprint | --tool-fp | text | 16 lowercase hex (the receipt tool's FP rule) | | else refused | |
| checks table | --checks | given by the caller | parquet with tool, check, required (bool) | small | readable, the three columns with those types; else refused | the caller's |
| receipt folder | --receipts | given by the caller | folder of receipt_*.parquet | small files | a folder; each receipt file readable with the receipt fields; else refused | the checks' |
| out folders | --out, --receipt-dir | given by the caller | folders | | exist; gate.parquet not already in --out; else refused | |
### 5.2 Outputs
| output | where | format | fields | who reads it |
|---|---|---|---|---|
| gate.parquet | --out OUT_DIR | parquet | check (text, null on the verdict row), found (bool, null on the verdict row), passed (bool), why (text) | the caller |
| gate_receipt_draft.parquet | --out OUT_DIR | DRAFT_SCHEMA | the draft fields | the receipt tool |
| receipt_*.parquet | --receipt-dir (written by the receipt tool) | RECEIPT_SCHEMA | card: receipt_fields | a later gate, the lab |
### 5.3 Time
All times UTC, whole seconds, as the receipt tool stores them. Newest = latest written_utc, then started_utc (decisions.toml). A check passes only when pass_line_utc is strictly before started_utc (decisions.toml). The gate's started_utc is the wall clock at start; its pass_line_utc is the modification time of src/gate.py. No real day is read (card: real_days).
### 5.4 Empty values and refusals
| case | word shown / written | never |
|---|---|---|
| no receipt for a check | found false, passed false, why "no receipt for this tool and check" | dropped |
| receipts only for other fingerprints | found false, passed false, why names that | counted |
| a null in a receipt field the gate needs | passed false, why says which field is empty | treated as a pass |
| no needed check listed | only the verdict row: passed false, why says so; exit 1 | a pass |
| bad arguments or unreadable files | REFUSED on stderr, exit 2, nothing written | a partial output |

## 6. Design
### 6.1 Layers
| layer | holds | input | output | contract |
|---|---|---|---|---|
| L1 settings | N/A: every path is an argument (R7, R13) | | | |
| L2 readers | load_checks, load_receipt, load_receipts | --checks, --receipts | the checks table, one dict per receipt file with its file name | read only; refuse missing columns |
| L3 compute | needed_checks, order_key, newest, receipt_fault, judge_check, verdict_row | tables, --tool, --tool-fp | check rows and the verdict row | no I/O; one definition each |
| L4 writers | fingerprint, find_receipt_tool, write_gate, write_own_receipt | rows, paths | gate.parquet, draft, receipt (subprocess: receipt tool) | never overwrite |
| L5 entry | parse, check_args, run, main | argv | exit code 0/1/2 | refuses before any output |
### 6.2 Components
```
src/gate.py   main -> load_checks -> needed_checks
                   -> load_receipts -> for each needed check: newest -> judge_check
                   -> verdict_row -> write_gate -> write_own_receipt (subprocess: receipt tool) -> exit 0/1
```
### 6.3 The quantity register
| quantity | defined in | unit | inputs | name |
|---|---|---|---|---|
| needed checks | needed_checks | check names | checks table, --tool | gate.parquet check |
| newest receipt | newest | one receipt row | receipts, --tool, --tool-fp, check | why text |
| passed | judge_check | bool | newest receipt's result, pass_line_utc, started_utc | gate.parquet passed |
| verdict | verdict_row | bool | check rows | verdict row, exit code |
| n_cases, n_pass, n_fail | main | needed checks | check rows | own receipt |
| tool_fp, input_fp | fingerprint | 16 hex | src/gate.py bytes; --tool, --tool-fp, checks file bytes | own receipt |
### 6.4 Processes, threads and limits
One process; one child process, the receipt tool, at the end. No threads.
### 6.5 Errors, refusals and exit codes
| situation | what the tool does | exit code / word | logged where |
|---|---|---|---|
| verdict pass | gate.parquet, receipt | 0 | stdout: paths |
| verdict fail | gate.parquet, receipt | 1 | stdout: paths |
| bad arguments, missing or wrong columns, unreadable file, bad FP, gate.parquet already there | REFUSED, names it, nothing written | 2 | stderr |
| the receipt tool refuses | REFUSED with its error; gate.parquet stays | 2 | stderr |
### 6.6 Speed and memory design
Each receipt file is read once, only its needed columns; filtering with pyarrow.compute. No cache.
### 6.7 Same output every time
Check rows sorted by check name, the verdict row last; written with pyarrow defaults. The receipt's times are its named by-design difference.
### 6.8 Extension
N/A: one job by scope ("Keep it small", ASK.md line 8).

## 7. Interfaces
### 7.1 The one command
| subcommand | does | arguments | writes | exit codes |
|---|---|---|---|---|
| (none) | judge one tool version | --tool NAME --tool-fp FP --checks CHECKS.parquet --receipts RECEIPTS_DIR --out OUT_DIR --receipt-dir OWN_RECEIPT_DIR | gate.parquet, draft, receipt | 0 / 1 / 2 |

The card's one command, word for word:

testlab/.venv/bin/python -B testlab/tools/gate/src/gate.py --tool NAME --tool-fp FP --checks CHECKS.parquet --receipts RECEIPTS_DIR --out OUT_DIR --receipt-dir OWN_RECEIPT_DIR (ask: input is a tool name and its version fingerprint and the list of checks that tool needs; the gate reads receipts only, the receipt tool files, so the folder they are in is an argument too; all are arguments, so any tool and any list of checks, generic). Exit 0 when the verdict is pass, 1 when it is fail (ask: exit 0 on pass, 1 on fail); exit 2 when it cannot judge at all (a missing or unreadable argument file, a checks table without the columns tool, check, required, an FP not 16 lowercase hex as the receipt tool requires, a receipt file that cannot be read), with the reason on stderr and no output, because a run that could not judge is neither pass nor fail
### 7.2 Files and APIs other tools read
gate.parquet (card: output_row, key_columns); the receipt (RECEIPT_SCHEMA of the receipt tool).
### 7.3 TOOL.json
N/A: the lab card (testlab/k page) holds the command.

## 8. Implementation
### 8.1 Language, runtime and packages
| item | version | pinned where | licence |
|---|---|---|---|
| Python | 3.11 | testlab/.venv | PSF |
| pyarrow | 25.0.0 | testlab/.venv | Apache-2.0 |
Imports (B4, card): pyarrow, pyarrow.parquet, pyarrow.compute, argparse, sys, os, subprocess, datetime. The code also imports the standard modules hashlib (fingerprints), re (the FP rule), time (run_s) and typing (Any), accepted by the B7 level-1 check.
Files of src/: src/gate.py (the one command; every function above is in it).
### 8.2 Code rules
R13: every open() in a with-statement, no bare except, one job per function, no machine path in code; the receipt tool is found by searching the folders above the code and the working folder, never by a fixed ../.. (notebook, 7 Dec). Run with -B. ruff and pyright clean (B7 level 1); pyarrow.compute called through pc.call_function; own readers named load_* and parquet read with pq.ParquetFile(...).read(columns=...) (C5 hook, notebook).
### 8.3 Shared code and copies
N/A: the shared base holds nothing (look-up shared_base); the receipt tool is run, not copied.

## 9. Where everything is placed
### 9.1 The home (testlab/tools/gate)
```
gate/
  ASK.md SCOPE.md ARCHITECTURE.md answers.toml decisions.toml
  src/gate.py           the one command
  tests/                the tester's locked tests
```
### 9.2 Outside the home
| what | where |
|---|---|
| gate.parquet, draft | OUT_DIR given by --out |
| the gate's receipt | --receipt-dir |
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
| L2-L5 | tests/test_*.py (the tester's, T2) | small checks tables and fake receipt folders | F1-F9, N5 | testlab/k test |
### 12.2 Proof of meaning
Accept and reject cases (look-up "proof"): one all-pass case, and one case per fail reason (no receipt, receipt failed, pass line after the run, other version fingerprint, an older pass hidden by a newer fail), each checked by exit code and its row's why.
### 12.3 Guards
| guard | proves | how |
|---|---|---|
| paths | no machine path in code | B7 level 1 check |
| receipts only | it opens no file but the checks table and receipt files | code review, tests |
| mutants | the tests catch planted faults | T3 |
### 12.4 Change and refactor gate
N/A: first edition.
### 12.5 Performance
The tester's speed tests, if any, read from testlab/k check.

## 13. Release and install
N/A for V0.1: kept in testlab/tools/gate; B8 writes its row in the lab's tools index.

## 14. Operations
### 14.1 Watching it
The caller sees the exit code and gate.parquet; the lab sees the receipt.
### 14.2 Failure modes
| failure | how it is seen | what happens | what to do |
|---|---|---|---|
| bad arguments or files | exit 2 | nothing written | fix the arguments |
| a corrupt receipt file in the folder | exit 2 naming the file | nothing written, so a bad file never hides a newer fail | fix or move the file |
| the receipt tool refuses | exit 2, its error | gate.parquet stays, no receipt | read the error |
### 14.3 Runbook
`testlab/.venv/bin/python -B testlab/tools/gate/src/gate.py --tool NAME --tool-fp FP --checks CHECKS.parquet --receipts RECEIPTS_DIR --out OUT_DIR --receipt-dir OWN_RECEIPT_DIR`

Tests: the tester's tests pass and every line of src/ is run, proven at T3, receipt receipts/receipts.parquet. Planted faults caught or named with their reason (card: survivor_reasons), proven at T3, receipt receipts/receipts.parquet.

## 15. Safety
Reads the checks table and receipt files only; never overwrites; writes only gate.parquet and the draft in OUT_DIR and its receipt in --receipt-dir; reads no real day (card: real_days).

## 16. Documents of the tool
| file | holds |
|---|---|
| ASK.md | the ask |
| SCOPE.md | what it is and is not |
| ARCHITECTURE.md | this file |
| answers.toml | the contract (B5) |
| decisions.toml | every decision with its source |

## 17. Decisions (each also in decisions.toml with its source)
| id | decision | options considered | why this one | consequence | owner ruling / date |
|---|---|---|---|---|---|
| D1 | needed = rows with tool = --tool and required true, distinct checks | all rows / these | the table names its tool and required | other tools' rows ignored | ASK.md line 3 |
| D2 | newest = latest written_utc, then started_utc; a tie passes only if all tied pass | started only / written then started | written_utc is the receipt's own save time | a tie never hides a fail | ASK.md line 4 |
| D3 | pass = result PASS and pass_line_utc strictly before started_utc | at or before / strictly before | "written before its run" | a pass line in the start's second fails | ASK.md line 5 |
| D4 | why reasons in a fixed order, naming the file | free text / fixed order | one reason per row | same why every time | ASK.md line 7 |
| D5 | no needed check = fail | pass / fail | no tool runs until its checks passed | an empty list never opens the gate | ASK.md line 1 |
| D6 | own receipt: tool and check 'gate', counts per needed check, pass_line_utc = src/gate.py time | started time / file time | the pass rule is fixed in the code before the run | the gate's receipt can pass a gate | ASK.md line 7 |
| D7 | check rows in check name order, verdict last; refuse with exit 2 when it cannot judge | 0/1 only / 0/1/2 | a run that could not judge is neither pass nor fail | callers treat any non-zero as no run | ASK.md line 7 |

## 18. Words used
| word | means |
|---|---|
| needed check | a check value on a row with tool = --tool and required true |
| receipt | one parquet row in the lab shape, written by the receipt tool |
| newest receipt | the matching receipt with the latest written_utc, then started_utc |
| version fingerprint | the 16-hex tool_fp the caller gives and the receipt carries |
| verdict | pass only when every needed check passed and at least one is needed |

## 19. Risks, open questions, what to revisit
| item | kind | when it is decided | who |
|---|---|---|---|
| hashlib is not on the B4 import list but the fingerprints need it | gap | at B7 (level 1 has accepted unlisted standard modules before) | BUILDER2 |
| cutoff's receipts set pass_line_utc = started_utc, so they fail this gate (D3) | conflict between tools | by the owner or maestro (ops/builder2/20261207T190736Z_inbox.md) | owner |
| receipt files not named receipt_*.parquet are not read | revisit | if the tester's receipts use another name | tester, BUILDER2 |

## 20. Release checklist
N/A for V0.1: not released; the step keeper's steps stand in for it in the test lab.
