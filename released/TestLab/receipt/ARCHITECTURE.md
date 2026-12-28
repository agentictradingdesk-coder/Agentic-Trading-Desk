# ARCHITECTURE: receipt V0.1 (BUILDER, 7 Dec 2026; status: DRAFT)

## 1. Identity
| field | value |
|---|---|
| tool | receipt (TEST_LAB/tools/receipt) |
| version | V0.1 (first edition, no CHANGELOG entry yet) |
| area | Test lab (TEST_LAB), not yet in volat_release |
| owner seat | BUILDER |
| reviewers | the step keeper's review step (TEST_LAB/k); names given there |
| status | DRAFT |
| asked by | |
| related | called by every lab check (rule R4); read later by the gate; imports pyarrow only (step B4) |

## 2. Purpose and scope
### 2.1 The question it answers
What happened in one run of one check: which tool edition, which check, which input, against which pass line written when, with what result and counts, in how many seconds. Always the same 13 columns, so the gate can read every receipt the same way.
### 2.2 What it does NOT do
| nearest expectation | who does it |
|---|---|
| run the check, decide PASS or FAIL | the check itself |
| write or move a pass line | the owner (rule R8) |
| read many receipts and decide go / no go | the gate (later) |
| compute a tool or input fingerprint | the check hands it in (sha16) |
| keep logs or raw outputs | not kept (lesson BL5) |
### 2.3 Users and how they use it
| user | how | what they read |
|---|---|---|
| any lab check | runs the one command at the end of its run with its one-row draft | exit code 0, and the receipt path on stdout |
| the gate | reads the receipts folder | the receipt parquet files only |
| the owner | asks for a text view made from the parquet at the end (rule R3) | that view |
### 2.4 Done means
A valid draft gives exactly one receipt whose 13 columns equal the draft plus written_utc, checked by a separate recount with different code; every planted bad draft in section 12 is refused with exit 2 and nothing written; one write takes under 1 s.

## 3. Requirements
### 3.1 Functional
| id | the tool must | test |
|---|---|---|
| F1 | write one receipt, fixed schema of 13 columns, from a valid one-row draft | test_valid_draft_writes_one_receipt |
| F2 | refuse a draft with a missing, extra or wrongly typed column | test_missing_column, test_extra_column, test_wrong_type |
| F3 | refuse a draft with not exactly one row | test_two_rows, test_zero_rows |
| F4 | refuse empty text, a fingerprint that is not 16 lowercase hex, a result other than PASS / FAIL | test_bad_fingerprint, test_bad_result, test_empty_text |
| F5 | refuse negative counts, n_pass + n_fail != n_cases, negative or non-finite run_s, null in any field | test_counts_do_not_add, test_negative_run_s, test_null |
| F6 | never overwrite: a second write cannot replace a receipt | test_never_overwrites |
| F7 | the stored values equal the draft, by a separate recount (rule R9) | test_recount_equal |
### 3.2 Non-functional
| id | need | target | measured by |
|---|---|---|---|
| N1 | speed | under 1 s per receipt | the unit run time |
| N2 | memory peak | N/A: one row | |
| N3 | disk written per run | one file, under 10 KB | test_valid_draft_writes_one_receipt |
| N4 | cores | 1 | |
| N5 | same output every time | same values for the same draft; written_utc is the one by-design difference (BL57) | test_recount_equal |
| N6 | availability | N/A: not a service | |
| N7 | readable by any parquet reader | plain pyarrow types, no extension types | test_recount_equal |
### 3.3 Constraints
Mac mini; Python 3.11 in ${HOME_DIR}/volat_env/testlab_py311 (the lab env); pyarrow 25.0.0 (k libs arrow). No runner job needed: a receipt takes milliseconds.
### 3.4 Owner laws that apply
Lab rules of 7 Dec 2026: R1 check what exists first, R2 one shared base, R3 parquet in and out, R4 every check writes the same receipt and a gate reads only receipts, R5 every step timed and the time in the receipt, R7 one command, generic, R8 pass lines written before the run, R9 proven before used, R13 code rules, R14 SCOPE and ARCHITECTURE as two files.

## 4. Context
```
 a lab check  --draft.parquet-->  [ receipt ]  --receipt_*.parquet-->  receipts folder  -->  the gate
```
| neighbour | direction | what passes | contract | owner seat |
|---|---|---|---|---|
| a lab check | in | one-row draft parquet | DRAFT_SCHEMA in src/receipt.py | the check's builder |
| the gate | out | receipt parquet files | RECEIPT_SCHEMA in src/receipt.py | the gate's builder |

## 5. Data
### 5.1 Inputs
| input | setting key | path | format | size | checked how before start | rebuild if missing |
|---|---|---|---|---|---|---|
| draft | argument 1 | given by the check | parquet, DRAFT_SCHEMA, one row | under 10 KB | every rule of F2-F5 before anything is written | the check writes it again |
### 5.2 Outputs
| output | where | format | fields | who reads it |
|---|---|---|---|---|
| receipt_<started>_<pid>_<key8>.parquet | argument 2, the receipts folder | parquet, RECEIPT_SCHEMA | the 13 of section 18 | the gate |
### 5.3 Time
All times are UTC, timestamp in seconds. pass_line_utc: when the pass line was written. started_utc: when the check run started. written_utc: when this tool wrote the receipt (wall clock, the only value not from the draft). run_s: the check's own measured seconds. The tool reads no market data, so lookahead does not apply; R8 (pass line before run) is visible as pass_line_utc <= started_utc and is judged by the gate, not refused here.
### 5.4 Empty values and refusals
| case | word written | never |
|---|---|---|
| any null or empty text in the draft | REFUSED, exit 2, nothing written | a receipt with a blank |

## 6. Design
### 6.1 Layers
| layer | holds | input | output | contract |
|---|---|---|---|---|
| L1 settings | N/A: the two paths come in as arguments (R13) | | | |
| L2 reader | read_draft, to_seconds | draft path | pyarrow table, UTC timestamps brought back to seconds (a lost fraction raises) | read only |
| L3 validate | validate_draft, schema_faults, value_faults | table | list of faults | no I/O |
| L4 writer | write_receipt, receipt_name, receipt_bytes | valid table, folder | receipt path | exclusive create, never overwrite; a failed write removes only the file it made |
| L5 entry | main, refuse | argv | exit code | refuses before any output |
### 6.2 Components
```
src/receipt.py   main -> read_draft -> to_seconds -> validate_draft (schema_faults, value_faults)
                 -> write_receipt (receipt_bytes, receipt_name); refuse writes REFUSED and the faults to stderr
                 DRAFT_SCHEMA (12 columns), RECEIPT_SCHEMA (13 columns), TS = timestamp s UTC
tests/           conftest.py, test_receipt.py, test_extra_receipt.py, test_extra_layers.py, test_extra_counts.py,
                 test_extra_inprocess.py, test_extra_write_error.py (the tester's, locked)
```
src/ holds one file: src/receipt.py.
### 6.3 The quantity register
| quantity | defined in | unit | inputs | name |
|---|---|---|---|---|
| written_utc | write_receipt | UTC second | wall clock | written_utc |
| key8 | receipt_name | 8 hex | sha256 of the key columns | file name part |
### 6.4 Processes, threads and limits
One process, no threads, ends in under 1 s.
### 6.5 Errors, refusals and exit codes
| situation | what the tool does | exit code / word | logged where |
|---|---|---|---|
| wrong argument count | usage on stderr | 2 | stderr |
| draft missing, unreadable, or breaks F2-F5 | REFUSED with every fault named, nothing written | 2 | stderr |
| receipts folder missing or receipt name taken | REFUSED, nothing written | 3 | stderr |
| done | receipt path on stdout | 0 | stdout |
### 6.6 Speed and memory design
N/A: one row in, one row out.
### 6.7 Same output every time
Column order and types fixed by RECEIPT_SCHEMA; values copied, never rounded; written_utc is the named by-design difference.
### 6.8 Extension
A new field is a new edition of the schema (V0.2), announced to the gate; old receipts keep their edition. Not done silently.

## 7. Interfaces
### 7.1 The one command
| subcommand | does | arguments | writes | exit codes |
|---|---|---|---|---|
| (none) | validate a draft and write its receipt | DRAFT_PARQUET RECEIPTS_DIR | one receipt | 0 / 2 / 3 |
### 7.2 Files and APIs other tools read
RECEIPT_SCHEMA in src/receipt.py (V0.1); a change is a new edition.
### 7.3 TOOL.json
N/A: the lab card (step keeper) holds the command; one command, two arguments.

## 8. Implementation
### 8.1 Language, runtime and packages
| item | version | pinned where | licence |
|---|---|---|---|
| Python | 3.11 | testlab_py311 env | PSF |
| pyarrow | 25.0.0 | testlab_py311 env | Apache-2.0 |
### 8.2 Code rules
R13: every open() in a with-statement, no bare except, one job per function, no machine path in code. Run with -B.
### 8.3 Shared code and copies
N/A: the shared base holds nothing yet (k base); no copies.

## 9. Where everything is placed
### 9.1 The home (TEST_LAB/tools/receipt)
```
receipt/
  SCOPE.md ARCHITECTURE.md
  src/receipt.py        the one command and the schema (the only file of src/)
  tests/                the tester's locked tests: planted drafts, recount, layers, write errors
```
### 9.2 Outside the home
| what | where |
|---|---|
| receipts | the folder the caller gives (argument 2) |
| caches | N/A: none |

## 10. Settings
N/A: no settings file; both paths are arguments (R13).

## 11. Running it on the Mac
### 11.1 Runner job
N/A: milliseconds; runs inside the check that calls it.
### 11.2 Live services
N/A: not a service.

## 12. Tests
### 12.1 Unit tests per layer
| layer | test file | planted data | checks | runs in |
|---|---|---|---|---|
| L2-L5 | tests/test_receipt.py | one valid draft and one bad draft per F2-F6 fault | F1-F7 | k test |
### 12.2 Proof of meaning
The written receipt is read back by different code (ParquetFile row by row to Python values) and compared field by field with the draft dict; each planted fault must be refused (R9).
### 12.3 Guards
| guard | proves | how |
|---|---|---|
| paths | no machine path in code | grep of src for /Users and /Volumes in the tests |
| schemas | the receipt has exactly RECEIPT_SCHEMA | test_valid_draft_writes_one_receipt |
| mutants | each rule is caught by its own planted draft only | one planted fault per test (BL25) |
| cases ran | at least one valid write really happened | test asserts the file exists and has 1 row (BL56) |
### 12.4 Change and refactor gate
N/A: first edition.
### 12.5 Performance
Unit run time read from k test.

## 13. Release and install
N/A for V0.1: the test lab keeps it in TEST_LAB/tools/receipt; release by the volat-release skill when the owner says.

## 14. Operations
### 14.1 Watching it
The calling check sees the exit code; the gate sees a missing receipt.
### 14.2 Failure modes
| failure | how it is seen | what happens | what to do |
|---|---|---|---|
| bad draft | exit 2, faults on stderr | nothing written | fix the check's draft |
| receipts folder missing | exit 3 | nothing written | make the folder |
| disk full | exit 3 (OSError) | no partial receipt kept | free space |
### 14.3 Runbook
The command (as on the card): `python src/receipt.py DRAFT_PARQUET RECEIPTS_DIR`, run with -B in the lab
(`python -B src/receipt.py DRAFT_PARQUET RECEIPTS_DIR`).

## 15. Safety
Never overwrites or deletes (exclusive create); writes only into the folder it is given; reads no data.

## 16. Documents of the tool
| file | holds |
|---|---|
| SCOPE.md | what it is and is not |
| ARCHITECTURE.md | this file |

## 17. Decisions
| id | decision | options considered | why this one | consequence | owner ruling / date |
|---|---|---|---|---|---|
| D1 | input is a one-row parquet draft | command-line flags / JSON / parquet | R3: nothing a program reads is text | a check writes one tiny parquet | R3, 7 Dec 2026 |
| D2 | one file per receipt, never appended | one shared table / one file each | no rewrite, no lock between checks | the gate reads a folder | R4, 7 Dec 2026 |
| D3 | the R8 order is recorded, not refused | refuse / record | judging is the gate's job (SCOPE) | the gate checks pass_line_utc <= started_utc | SCOPE.md |
| D4 | counts are n_cases, n_pass, n_fail with n_pass + n_fail = n_cases | free counts / fixed three | one shape for every check | a check maps its counts to cases | this draft |

## 18. Words used
| word | means |
|---|---|
| tool | name of the tool that was checked |
| tool_fp | sha16 (16 lowercase hex) of the checked tool's code edition |
| check | name of the check that ran |
| input_fp | sha16 of the input the check ran on |
| pass_line | the pass line as written (text of the rule) |
| pass_line_utc | when the pass line was written |
| started_utc | when the check run started |
| result | PASS or FAIL, as decided by the check |
| n_cases, n_pass, n_fail | cases checked, passed, failed |
| run_s | seconds the check run took |
| written_utc | when the receipt was written |
| draft | the one-row parquet a check hands in (all fields but written_utc) |

## 19. Risks, open questions, what to revisit
| item | kind | when it is decided | who |
|---|---|---|---|
| is sha16 the only fingerprint form the lab will use | question | before the first gate | the owner |
| do some checks need more than three counts | revisit | when a check cannot map to cases | the owner |

## 20. Release checklist
N/A for V0.1: not released; the step keeper's steps stand in for it in the test lab.
