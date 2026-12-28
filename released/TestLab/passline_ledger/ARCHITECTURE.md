# ARCHITECTURE: passline_ledger V0.1 (BUILDER, 7 Dec 2026; registered at B8, 8 Dec 2026)

Command (answers.toml command, word for word):
testlab/.venv/bin/python -B testlab/tools/passline_ledger/src/passline_ledger.py stamp|try|count --ledger LEDGER.parquet --out OUT_DIR [stamp: --check NAME --tool NAME --question ID --line TEXT --numbers V1,V2 --who NAME] [try: --check NAME --tool NAME --question ID --started UTC_ISO --receipt RECEIPT.parquet] (one command, three subcommands: the ask names stamp, try and count; every name and path is an argument, R7 and R13)
Files of src/: src/passline_ledger.py (the one command; every function is listed in 6.2).
Proven: F1-F8 and claims C1-C12 proven at T3 (levels 2-5 passed, 100% of src/ lines run, 574 planted faults with 17 named survivors), receipt receipts/receipts.parquet. Real sample proven at T3 (test_real_ tests, 2 passed), receipt receipts/receipts.parquet. Fresh-agent trial proven at X1, receipt receipts/receipts.parquet.

## 1. Identity
| field | value |
|---|---|
| tool | passline_ledger (testlab/tools/passline_ledger) |
| version | V0.1 (first edition, no CHANGELOG entry yet) |
| area | Test lab (testlab), not yet in volat_release |
| owner seat | BUILDER |
| reviewers | the step keeper's independent review of each step (testlab/k); the tester at T1-T3 |
| status | registered (B8); B7 and T3 ticked round 3, 7 Dec 2026 |
| asked by | |
| related | calls the receipt tool (testlab/tools/receipt, its one command); read by any lab check before a run (stamp), its runner (try), and any tool that needs N (count) |

## 2. Purpose and scope
### 2.1 The question it answers
Was this check's pass line written before this run, and how many tries has this check and question had? Today nothing in the lab records either (B3 row lab_tools: the nearest tools are text-file tools in other areas).
### 2.2 What it does NOT do
| nearest expectation | who does it |
|---|---|
| run a check, judge a run | the check itself; the gate reads its receipt |
| choose, change or approve a pass line | the owner (R8); the ledger only stores what it is given |
| delete, rewrite or repair a row | nobody: refused; a changed row stops every command |
| write its own receipt shape | the receipt tool |
| write a text page for a person | made later from the parquet (R3) |
### 2.3 Users and how they use it
| user | how | what they read |
|---|---|---|
| whoever sets a pass line (tester, a study member) | `stamp`, before any run | row.parquet, the receipt |
| a check's runner, or the keeper around a run | `try`, once per run | the exit code (refused or not), the receipt |
| tools that need N (a report, the referee, a gate) | `count` | count.parquet |
### 2.4 Done means
On planted ledgers: a stamp adds exactly one row and keeps every earlier row; a try started before the newest stamp, or with no stamp, exits non-zero and adds no row; count equals an independent recount of the try rows (R9); a ledger with one changed cell stops every command non-zero; every command writes one receipt the receipt tool accepts; each command runs in under 1 s on a 10,000-row ledger.

## 3. Requirements
### 3.1 Functional (test names are the tester's, set at T1/T2; listed here by requirement)
| id | the tool must | test |
|---|---|---|
| F1 | stamp: add one row (kind stamp, check, tool, question, line, numbers, who, at_utc from the clock, fp) and write it to OUT_DIR/row.parquet | test for F1 (tester) |
| F2 | stamp: a second stamp for the same check and question is a new row; the first stays unchanged | test for F2 (tester) |
| F3 | try: add one row (kind try, check, tool, question, started_utc, receipt, at_utc, fp) when a stamp for its check and question exists and started_utc is not before the newest stamp's at_utc | test for F3 (tester) |
| F4 | try: refuse with a non-zero exit and add no row when no stamp exists, or started_utc is strictly before the newest stamp's at_utc; row.parquet has zero rows | test for F4 (tester) |
| F5 | count: OUT_DIR/count.parquet with check, question, n_tries = number of try rows, read from the ledger | test for F5 (tester) |
| F6 | every command checks every row's fp on read and stops non-zero, writing nothing to the ledger, when one does not match | test for F6 (tester) |
| F7 | every command writes one receipt through the receipt tool | test for F7 (tester) |
| F8 | no command deletes or rewrites a row: the ledger after a command starts with the ledger before it, row for row | test for F8 (tester) |
### 3.2 Non-functional
| id | need | target | measured by |
|---|---|---|---|
| N1 | speed | under 1 s per command on a 10,000-row ledger | run_s in the receipt |
| N2 | memory peak | under 200 MB (the ledger is small: one row per stamp or run) | not measured by a test; revisit (section 19) |
| N3 | disk written per run | the ledger once more (it is written whole, 6.6), row.parquet or count.parquet, one receipt | the files |
| N4 | cores | 1 | |
| N5 | same output every time | count.parquet sorted by check, question; row.parquet is the one row | re-run test (tester) |
| N6 | availability | N/A: not a service | |
| N7 | readable by any parquet reader | plain pyarrow types | the tests read with pyarrow.parquet |
### 3.3 Constraints
Mac mini; the lab Python in testlab/.venv; pyarrow 25.0.0 (B3 row libraries). No package may be installed (the sandbox). Parquet files cannot be appended in place, so an append writes the file again (6.6).
### 3.4 Owner laws that apply
Lab rules of 7 Dec 2026 set at B2: R1, R2, R3 parquet in and out, R4 the same receipt, R5 timed, R7 one command and generic, R8 pass lines written before the run and never moved without the owner, R9 proven before used, R10, R11, R13 code rules, R14. Lessons CL01-CL05, TL01, TL03, TL05.

## 4. Context
```
 arguments, the clock, LEDGER.parquet  -->  [ passline_ledger stamp|try|count ]  -->  LEDGER.parquet (+1 row), OUT_DIR/row.parquet or count.parquet
                                                         |
                                                         +--draft.parquet-->  [ receipt ]  -->  OUT_DIR/receipts/receipt_*.parquet  -->  the gate
```
| neighbour | direction | what passes | contract | owner seat |
|---|---|---|---|---|
| the caller | in | subcommand and arguments | answers.toml command (B5) | the caller |
| LEDGER.parquet | in and out | all rows | answers.toml input (B5) | this tool |
| receipt tool | out | one-row draft parquet | DRAFT_SCHEMA in testlab/tools/receipt/src/receipt.py | BUILDER |
| the gate, tools needing N | out | receipt, count.parquet | RECEIPT_SCHEMA; answers.toml output_row | their builders |

## 5. Data
### 5.1 Inputs
| input | setting key | path | format | size | checked how before start | rebuild if missing |
|---|---|---|---|---|---|---|
| the ledger | --ledger | given by the caller | parquet, columns of answers.toml input | one row per stamp or run | every row's fp recomputed; columns exactly as answers.toml | created empty by the first stamp; a try or count with no ledger finds no stamp / no tries |
| names | --check --tool --question --who | text arguments | | | not empty | |
| the pass line | --line, --numbers | text and a comma list of numbers | | | numbers parse as finite floats | |
| run start, receipt | --started, --receipt | UTC ISO time, a path | | | the time parses with a UTC offset | |
### 5.2 Outputs
| output | where | format | fields | who reads it |
|---|---|---|---|---|
| the ledger | --ledger | parquet | kind, check, tool, question, line, numbers, who, at_utc, started_utc, receipt, fp | this tool |
| row.parquet | OUT_DIR (stamp, try) | parquet | the ledger's columns; one row, or zero on a refused try | the caller |
| count.parquet | OUT_DIR (count) | parquet | check, question, n_tries | tools needing N |
| receipt_*.parquet | OUT_DIR/receipts, by the receipt tool | RECEIPT_SCHEMA | section 18 | the gate |
### 5.3 Time
at_utc is the clock (datetime.now(timezone.utc)) when the row is written, stored as timestamp UTC in microseconds; started_utc is the caller's time in the same type. Refused means started_utc < the newest stamp at_utc of the same check and question, compared as stored (answers.toml input; decisions.toml). The tool reads no market data, so lookahead does not apply.
### 5.4 Empty values and refusals
| case | word shown / written | never |
|---|---|---|
| a field the row kind does not have (line on a try, receipt on a stamp) | empty text, empty list, or null time, as answers.toml input says | a made-up value |
| no ledger yet | stamp creates it; try is refused (no stamp); count writes zero rows | an error for a missing file on stamp |
| a refused try | REFUSED on stderr, row.parquet with zero rows, a FAIL receipt | a ledger row |
| a changed row | STOPPED with the row numbers on stderr, a FAIL receipt | any write to the ledger |
| receipt pass line when no stamp applies (stamp, count, refused try, stopped) | the contract line the command applied (CONTRACT_LINE) and the time B5 passed its review, 2026-12-07T16:04:45Z (CONTRACT_UTC), by ruling 1 (testlab/rulings/passline_ledger_1.md) | an empty pass line (the receipt tool refuses it) |

## 6. Design
### 6.1 Layers
| layer | holds | input | output | contract |
|---|---|---|---|---|
| L1 settings | N/A: everything is an argument (R7, R13); module constants SCHEMA, COUNT_SCHEMA, DRAFT_SCHEMA, CONTRACT_LINE, CONTRACT_UTC, RECEIPT_LIMIT_S | | | |
| L2 reader | read_ledger, file_bytes | path | pyarrow table (empty with the schema when the file is missing); raw bytes | read only |
| L3 check | bad_rows, row_fp, time_text | row dicts | row numbers whose fp does not match | no I/O |
| L3 compute | new_stamp, new_try, with_fp, newest_stamp, tries_per_pair, sha16 | arguments, rows | a row, the newest stamp, the count table | one definition per quantity |
| L4 writers | append_row, write_receipt, find_receipt_tool, ancestors | tables | files; the receipt command run | the ledger is replaced whole, never edited in place (6.6) |
| L5 entry | main, run_command, parse_args, utc_time, float_list, to_second | argv | exit code | refuses before any ledger write |
### 6.2 Components
```
src/passline_ledger.py  main -> parse_args (utc_time, float_list) -> file_bytes -> read_ledger -> bad_rows (row_fp, time_text)
                          stopped (bad rows): no command run
                          else run_command:
                            stamp: new_stamp (with_fp) -> append_row -> OUT_DIR/row.parquet
                            try:   newest_stamp; refused -> OUT_DIR/row.parquet with 0 rows
                                   else new_try (with_fp) -> append_row -> OUT_DIR/row.parquet
                            count: tries_per_pair -> OUT_DIR/count.parquet
                          all:   draft (sha16, to_second) -> write_receipt: OUT_DIR/draft.parquet,
                                 find_receipt_tool (ancestors) -> receipt tool (subprocess) -> OUT_DIR/receipts/
```
### 6.3 The quantity register
| quantity | defined in | unit | inputs | name |
|---|---|---|---|---|
| row fingerprint | row_fp | sha256 hex | the row's fields except fp, in column order | fp |
| newest stamp | newest_stamp | time | stamp rows of the same check and question | (internal) |
| refused | run_command | yes / no | started_utc, newest stamp at_utc | exit code, receipt result |
| n_tries | tries_per_pair | tries | try rows per check and question | n_tries |
| n_cases, n_pass, n_fail, result | main | rows | the fp read (answers.toml receipt_fields) | receipt |
| input_fp | sha16 | sha16 | ledger bytes before the command | input_fp |
| tool_fp | sha16 | sha16 | src/passline_ledger.py bytes | tool_fp |
| receipt times | to_second | seconds | pass_line_utc and started_utc cut to the second for the receipt tool's seconds shape; the ledger keeps microseconds | receipt |
### 6.4 Processes, threads and limits
One process. One child process: the receipt command, waited on with a 60 s limit; a hang there is exit 3.
### 6.5 Errors, refusals and exit codes
| situation | what the tool does | exit code / word | logged where |
|---|---|---|---|
| wrong or missing arguments | usage on stderr, nothing written | 2 | stderr |
| a refused try (no stamp, or started before the newest stamp) | no ledger row, row.parquet with zero rows, FAIL receipt | 1, REFUSED | stderr, receipt |
| a row's fp does not match | nothing written to the ledger, a FAIL receipt | 3, STOPPED and the row numbers | stderr, receipt |
| a write fails, or the receipt command exits non-zero | stops, names the step | 3 | stderr |
| done | receipt path on stdout | 0 | stdout |
### 6.6 Speed and memory design
The ledger is read whole (one row per stamp or run: small). An append writes the old rows plus the new row to a new file beside the ledger and moves it over the old one with os.replace, so a reader sees either the old ledger or the new one, never half. Rows are copied as read, so none is rewritten (F8). No cache.
### 6.7 Same output every time
count.parquet sorted by check, question; fp is computed from the fields in one fixed order with one text form per type. at_utc and the receipt times are the named by-design differences.
### 6.8 Extension
A new subcommand or column is a new edition with a CHANGELOG line; old rows keep their fp, so a column is never added to an existing ledger without the owner.

## 7. Interfaces
### 7.1 The one command
| subcommand | does | arguments | writes | exit codes |
|---|---|---|---|---|
| stamp | stamps a pass line | --ledger --out --check --tool --question --line --numbers --who | ledger +1 row, row.parquet, receipt | 0 / 2 / 3 |
| try | records one run | --ledger --out --check --tool --question --started --receipt | ledger +1 row (or none), row.parquet, receipt | 0 / 1 / 2 / 3 |
| count | tries per check and question | --ledger --out | count.parquet, receipt | 0 / 2 / 3 |
### 7.2 Files and APIs other tools read
count.parquet (check, question, n_tries) and the receipt tool's RECEIPT_SCHEMA. A change is a new edition.
### 7.3 TOOL.json
N/A: the lab card (answers.toml command) holds the command.

## 8. Implementation
### 8.1 Language, runtime and packages
| item | version | pinned where | licence |
|---|---|---|---|
| Python | 3.11 | testlab/.venv | PSF |
| pyarrow, pyarrow.parquet | 25.0.0 | testlab/.venv (B4) | Apache-2.0 |
| hashlib, argparse, datetime, os, subprocess, sys | standard library | | PSF |
### 8.2 Code rules
R13 and docs/CODING.md: every open() in a with-statement, no bare except, small functions named for what they return, no machine path, no check, tool or question name in the code. Run with -B. The try around a write covers its close too (notebook, receipt B7). The receipt tool is found from the working folder or the folders above the code, never by ../.. from __file__ (notebook, compare B7).
### 8.3 Shared code and copies
N/A: the shared base holds no function yet (B3 row shared_base); no copies. The receipt tool is run as its command, not imported (B4).

## 9. Where everything is placed
### 9.1 The home (testlab/tools/passline_ledger)
```
passline_ledger/
  ASK.md SCOPE.md ARCHITECTURE.md answers.toml decisions.toml
  src/passline_ledger.py   the one command (the only file of src/)
  proof/receipt_refuses_contract_draft.py   the B7 dispute proof
  tests/                   the tester's tests: conftest.py, test_passline_ledger.py, test_extra_inprocess.py,
                           test_extra_faults.py, test_extra_results.py, test_extra_real.py
  receipts/                the keeper's receipts (receipts.parquet)
```
### 9.2 Outside the home
| what | where |
|---|---|
| the ledger | --ledger given by the caller |
| outputs and receipt | OUT_DIR given by the caller |
| caches | N/A: none |

## 10. Settings
N/A: no settings file; every value is an argument (R7, R13).

## 11. Running it on the Mac
### 11.1 Runner job
N/A: under a second; runs inside the check or keeper that calls it.
### 11.2 Live services
N/A: not a service.

## 12. Tests
### 12.1 Unit tests per layer
| layer | test file | planted data | checks | runs in |
|---|---|---|---|---|
| L2-L5 | tests/ (the tester's, T2-T3) | small planted ledgers: no stamp, two stamps, a try before and at the stamp time, one changed cell | F1-F8, proven at T3, receipt receipts/receipts.parquet | testlab/k test |
| real | tests/test_extra_real.py | the real_sample receipt parquet (state.json real_sample) | the tool on a real lab store, proven at T3, receipt receipts/receipts.parquet | testlab/k test |
### 12.2 Proof of meaning
An independent recount in the tests: count try rows per (check, question) with a Python dict, recompute each fp with separate code, and compare with count.parquet and the receipt counts (R9). Tamper battery from B3 row proof: a removed, altered or reordered row is caught.
### 12.3 Guards
| guard | proves | how |
|---|---|---|
| paths | no machine path in code | tools/check_code.py and the keeper's hook |
| append only | the ledger after starts with the ledger before | F8 test |
| schemas | outputs have the columns of 5.2 | the tester's tests |
| mutants | each rule caught by its own planted case | the keeper's mutant runs |
### 12.4 Change and refactor gate
N/A: first edition.
### 12.5 Performance
A 10,000-row planted ledger; run_s from the receipt against N1.

## 13. Release and install
N/A for V0.1: the test lab keeps it in testlab/tools/passline_ledger; step B8 registers it; a release to volat_release is the owner's call.

## 14. Operations
### 14.1 Watching it
The caller sees the exit code and the receipt; the gate sees a missing receipt or a FAIL.
### 14.2 Failure modes
| failure | how it is seen | what happens | what to do |
|---|---|---|---|
| a changed row | exit 3, STOPPED and the row number | nothing written to the ledger | the owner decides; the tool never repairs |
| a refused try | exit 1, REFUSED | no ledger row, FAIL receipt | stamp the pass line first, then run again |
| disk full during an append | exit 3 | the old ledger stays (os.replace not reached) | free space, run again |
| receipt tool refuses | exit 3, its stderr passed on | the ledger row stays, no receipt | fix and run again with a new OUT_DIR |
### 14.3 Runbook
`testlab/.venv/bin/python -B testlab/tools/passline_ledger/src/passline_ledger.py stamp --ledger L.parquet --out OUT --check C --tool T --question Q --line "TEXT" --numbers 1,2 --who W`, then `try ... --started 2026-12-07T10:00:00Z --receipt R.parquet`, then `count --ledger L.parquet --out OUT`.

## 15. Safety
Never deletes or edits a row; writes the ledger only by a whole-file replace with the old rows copied as read; writes outputs only in OUT_DIR; reads no market data.

## 16. Documents of the tool
| file | holds |
|---|---|
| ASK.md | the ask |
| SCOPE.md | what it is and is not |
| ARCHITECTURE.md | this file |
| answers.toml | the contract (B5) |
| decisions.toml | the design decisions, each with its source |

## 17. Decisions
| id | decision | options considered | why this one | consequence | owner ruling / date |
|---|---|---|---|---|---|
| D1 | the newest stamp of the same check and question is the one a try is held against | any stamp / the first / the newest | the ask's words | older stamps stay but do not refuse | decisions.toml, ask line 6 |
| D2 | refused only when started strictly before the newest stamp | before / before or equal | the ask word "before" | a start equal to the stamp time is accepted | decisions.toml, ask line 6 |
| D3 | stamps and tries in one file, told apart by kind | two files / one | the ask: one append-only parquet file | count and refusal read one file | decisions.toml, ask line 2 |
| D4 | an append writes the whole file anew and replaces the old one | in-place append (parquet cannot) / one file per row / whole replace | the ask: one file; parquet has no in-place append | write time grows with the ledger, fine for its size | decisions.toml, ask line 2 |
| D5 | fp is sha256 of the row's other fields | none / a hash chain / a hash per row | the ask: the fingerprint of the row; B3 rows outside and proof | each changed row is named | decisions.toml, ask line 3 |
| D6 | the receipt is written by the receipt tool's command | own code / the tool | the ask names testlab/tools/receipt; R1, R2 | one receipt shape in the lab | decisions.toml, ask line 9 |

## 18. Words used
| word | means |
|---|---|
| pass line | what a check must reach to pass, given as text and numbers, for one check and question |
| stamp | a ledger row of kind stamp: a pass line and when it was written |
| try | a ledger row of kind try: one run of a check, with its start time and receipt file |
| newest stamp | the stamp row with the largest at_utc for a check and question |
| refused | a try that started before the newest stamp, or has no stamp |
| fp | sha256 hex of a row's fields other than fp |
| n_tries | the number of try rows for a check and question |
| sha16 | the first 16 lowercase hex of a sha256 |

## 19. Risks, open questions, what to revisit
| item | kind | when it is decided | who |
|---|---|---|---|
| the receipt tool refuses an empty pass_line and a null pass_line_utc | settled | ruling 1 (testlab/rulings/passline_ledger_1.md): the contract line and CONTRACT_UTC (6.5, 5.4) | the keeper's technical ruling, 7 Dec 2026 17:05Z |
| the receipt tool takes times in seconds; at_utc and started_utc are in microseconds | settled in code | to_second cuts only the receipt's copy; the ledger keeps microseconds | B7 |
| two stamps or tries written at the same moment by two callers: the last replace wins and one row is lost | risk | if the lab ever runs two callers on one ledger | the owner |
| memory and time on a large ledger not tested | revisit | at T3 | Tester |

## 20. Release checklist
N/A for V0.1: not released; the step keeper's steps stand in for it in the test lab.
