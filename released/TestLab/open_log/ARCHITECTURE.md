# ARCHITECTURE: open_log V0.1 (builder2, 7 Dec 2026; status: REGISTERED at B8, 8 Dec 2026, made equal to src/)

Sources used throughout: testlab/tools/open_log/ASK.md (the ask, cited by line as "ask L1".."ask L9"), SCOPE.md, answers.toml
(the B5 contract, reviewed), decisions.toml, and the look-up rows on the card (`testlab/k page`).

## 1. Identity
| field | value |
|---|---|
| tool | open_log (testlab/tools/open_log) |
| version | V0.1, the first build in the test lab |
| area | test lab tools (testlab/tools) |
| owner seat | builder2 (the step keeper gave the tool to BUILDER2, `testlab/k tools`, 7 Dec 2026 17:21Z) |
| reviewers | the keeper's independent reviewer at each step; the tester (T steps) |
| status | registered (step B8 of the keeper's flow); B7, T3, V1 and X1 ticked (.keeper/state.json) |
| asked by | the ask, testlab/tools/open_log/ASK.md: "Build the open log and day check for the test lab" (ask L1) |
| related | calls the receipt tool (testlab/tools/receipt) as its own command for the receipt (ask L8-L9); read by the test lab and by any run that must keep to its allowed days (SCOPE.md, Who calls it) |

## 2. Purpose and scope
### 2.1 The question it answers
Did this run (one run id) open only files of its allowed days, or files that hold no day, and does its code open files only through
the logged route? Today the lab cannot tell: "five reads of shut days were found today" (ask L1-L2).
### 2.2 What it does NOT do
| nearest expectation | who does it instead |
|---|---|
| choose the allowed days or the day pattern | the caller gives both (SCOPE.md, Not its job) |
| select opens by a time window | never: by run id only (ask L5-L6) |
| block an open as it happens | window_guard (volat_release INDEX.md, look-up row lab_tools); open_log logs and checks after the run |
| its own receipt shape | the receipt tool (ask L8-L9) |
| write a text report | none: output is parquet (ask L7-L8) |
### 2.3 Users and how they use it
| user | how | what they read |
|---|---|---|
| a run that must keep to its allowed days | started under `open_log.py run`, or imports the hook module first (ask L2-L3) | nothing; it writes its log |
| the test lab (tester, builders) | `open_log.py check` on a run id | outside.parquet, unlogged.parquet, the receipt |
### 2.4 Done means
The tester's locked tests pass (keeper step B7), including the proof from the look-up (row proof): a small program run under the log in
a subprocess opens one allowed day, one shut day and one no-day file; the log holds those opens with the run id, and the check
fails with exactly one outside row (the shut day), and passes when the shut-day open is removed.

## 3. Requirements
### 3.1 Functional
| id | the tool must | test |
|---|---|---|
| F1 | record every file the run opens, with run id, time (UTC) and mode, into one parquet log per run (ask L3-L4) | the tester's tests (written at T2) |
| F2 | be started either as a start command running the program under it, or as a module the run imports first (ask L2-L3) | tester's tests |
| F3 | read only the log of the given run id, never by time window (ask L5-L6) | tester's tests |
| F4 | take the allowed days as a parquet table or a first and last day, both kept (ask L4-L5; decisions.toml) | tester's tests |
| F5 | read days from paths with the caller's pattern and format, any pattern (ask L5, L9) | tester's tests |
| F6 | pass only when every open is of an allowed day or holds no day (ask L6; decisions.toml) | tester's tests |
| F7 | scan the code for opens not through the logged route and list them (ask L7; decisions.toml) | tester's tests |
| F8 | write outside.parquet, unlogged.parquet and one receipt via the receipt tool (ask L7-L9) | tester's tests |
### 3.2 Non-functional
| id | need | target | measured by |
|---|---|---|---|
| N1 | speed | the hook adds one list append per open; check runs in seconds on a log of thousands of rows | `testlab/k test` time |
| N2 | memory peak | the log rows of one run in memory (one small tuple per open) | not measured: N/A beyond the tests |
| N3 | disk written per run | one log file per run, three outputs per check (a few KB) | the tests' tmp folders |
| N4 | cores | 1 | by design |
| N5 | same output every time | outside rows sorted by opened_utc, path; unlogged rows by code_file, line | tester's tests |
| N6 | availability | N/A: not a live service | |
| N7 | small | "Keep it small" (ask L9): two source files | the code |
### 3.3 Constraints
The lab's Python env testlab/.venv (pyarrow installed, look-up row libraries); the B4 import list: sys, re, ast, datetime, subprocess,
pyarrow, pyarrow.parquet (card, imports). The code also imports, all from the standard library: argparse, hashlib, os, tempfile, time,
collections.abc, pathlib (src/open_log.py) and atexit, os, runpy, typing (src/open_log_hook.py); the level-1 check at B7 took them.
The keeper's level-1 check on src/ (rules R3, R4, R7, R13 on the card).
### 3.4 Owner laws that apply
Parquet in, parquet out, never a text document as output (builder role file, 7 Dec 2026). Never read data from 1 Jun 2026 on: the tool
reads no data day itself (answers.toml real_days). Rules R3, R4, R7, R13 and lessons CL01, CL02 (card, set at B2).

## 4. Context
```
 the run's program --(opens, via audit hook)--> [ open_log hook ] --> LOG_DIR/RUN_ID.parquet
 LOG_DIR/RUN_ID.parquet + allowed days + day pattern + program code --> [ open_log check ] --> OUT_DIR/outside.parquet,
                                                                         OUT_DIR/unlogged.parquet, receipt (receipt tool)
```
| neighbour | direction | what passes | contract | owner seat |
|---|---|---|---|---|
| the watched program | in | its file opens (audit events) | PEP 578 "open" event: path, mode, flags (look-up row outside) | the caller |
| allowed-day table | in | a date column | parquet, --day-column, date32 or text in --day-format (answers.toml input) | the caller |
| receipt tool | out | the receipt fields | testlab/tools/receipt, run as its own command (answers.toml receipt_fields) | builder |

## 5. Data
### 5.1 Inputs
| input | setting key | path | format | size | checked how before start | rebuild if missing |
|---|---|---|---|---|---|---|
| run log | --run-id, --log-dir | LOG_DIR/RUN_ID.parquet | parquet: run_id, opened_utc, path, mode | KB | file exists and has the four columns; else receipt FAIL with the reason | re-run the program under the log |
| allowed days | --allowed-days + --day-column, or --first-day + --last-day | caller's | parquet or two YYYY-MM-DD days | KB | column exists; days parse; exactly one of the two forms given, else exit 2 | the caller |
| day pattern | --day-pattern, --day-format | N/A | regex and strptime format | N/A | regex compiles, else exit 2 | the caller |
| program code | --code | one .py file or a folder | Python source | KB | exists, else exit 2; a file that does not parse is one unlogged row with call "unparsed" | the caller |
### 5.2 Outputs
| output | where | format | fields | who reads it |
|---|---|---|---|---|
| run log | LOG_DIR/RUN_ID.parquet | parquet | run_id string, opened_utc timestamp[us, UTC], path string, mode string | open_log check |
| outside.parquet | OUT_DIR | parquet | run_id, opened_utc, path, mode, day (date32) | the lab |
| unlogged.parquet | OUT_DIR | parquet | code_file string, line int64, call string | the lab |
| receipt | written by the receipt tool in OUT_DIR | the lab receipt shape | answers.toml receipt_fields | the lab, the keeper |
### 5.3 Time
opened_utc is the wall clock in UTC at the audit event, timestamp with microseconds (answers.toml output_row). It is a record only: the
check never selects by time (ask L5-L6). "A day" is the date the caller's pattern and format read out of a path. No lookahead question:
the tool reads no market data.
### 5.4 Empty values and refusals
| case | written | never |
|---|---|---|
| no run log for the run id | no open rows; receipt FAIL with "no log for run id" | an empty PASS |
| a run with no outside open and no unlogged call | both outputs with zero rows and their columns; receipt PASS | a missing file |
| a pattern match that does not parse as a day | counted as a day outside the list (decisions.toml) | skipped |
| an open with a file descriptor instead of a path | path written as "fd:N"; holds no day | dropped |

## 6. Design
### 6.1 Layers
| layer | holds | input | output | contract |
|---|---|---|---|---|
| L1 hook (src/open_log_hook.py) | RunLog and LOG (the row buffer), path_text, mode_of, record, audit (the audit hook), logged (the logged route), log_table, write_log (at the interpreter's end, via atexit), warm_up (one write into memory first), start, run_program | audit "open" events, logged() calls | LOG_DIR/RUN_ID.parquet | records only; stops recording before it writes, so its own write is not logged |
| L2 readers (src/open_log.py) | read_log, read_allowed (with read_day, table_day), check_args (also lists the .py files of --code) | paths from the arguments | rows, an allowed-day test, file list | read only |
| L3 compute | days_in_path, outside_opens, unlogged_calls (with dotted, import_names, full_name, opens_unlogged, through_logged) | L2 values | rows | one definition each (6.3) |
| L4 writers | write_new (exclusive create), draft_table, write_receipt (runs the receipt tool, found by find_lab_tool and ancestors) | L3 rows | parquet files, receipt | write into OUT_DIR only, never over a file |
| L5 entry | main: subcommands run and check; check_parser, refuse, fingerprint | argv | exit codes | refuses (exit 2) before any output when an argument is missing or bad |
### 6.2 Components
```
open_log.py run  --subprocess-->  python -B open_log_hook.py RUN_ID LOG_DIR PROGRAM ARGS
                                       | installs sys.addaudithook, runs PROGRAM as __main__
                                       v at interpreter end: writes LOG_DIR/RUN_ID.parquet
open_log.py check --> check_args (read_allowed) --> read_log --> outside_opens --+
                  --> check_args file list --> unlogged_calls (ast) --+--> write_new x2 --> draft_table --> write_receipt
                                                                                        --> receipt tool (subprocess)
```
### 6.3 The quantity register
| quantity | defined in | unit | inputs | name |
|---|---|---|---|---|
| days of a path | open_log.days_in_path | dates | path, pattern, format | every regex match read with strptime |
| outside open | open_log.outside_opens | rows | log, allowed set | an open with at least one day not in the set (decisions.toml) |
| unlogged call | open_log.unlogged_calls, open_log.opens_unlogged | rows | code files | a call named in decisions.toml (ARROW_IO, pandas/polars read_ and scan_, subprocess, ctypes, os run calls) whose path argument is not a logged(...) call |
| n_cases, n_pass, n_fail | open_log.check, open_log.draft_table | opens | log rows, outside rows | answers.toml receipt_fields; result PASS only when the log was read, no outside row and no unlogged row |
### 6.4 Processes, threads and limits
`run` starts one child process (subprocess.run, no shell) and waits; its exit code is the child's. `check` starts the receipt tool once.
No threads. A child that hangs is the caller's to stop; the log is written only when the child's interpreter ends, so a killed child
leaves no log, which the check reports as FAIL "no log for run id".
### 6.5 Errors, refusals and exit codes
| situation | what the tool does | exit code | logged where |
|---|---|---|---|
| a missing or bad argument, both or neither allowed-day form, a regex that does not compile | refuses before any output, names it | 2 | stderr |
| no run log | writes empty outputs and receipt FAIL with the reason | 1 | receipt |
| check done, FAIL | outputs and receipt written | 1 | receipt |
| check done, PASS | outputs and receipt written | 0 | receipt |
| outside.parquet or unlogged.parquet already in OUT_DIR | refuses before writing, names the taken files | 3 | stderr |
| the receipt tool fails, is not found, or a write fails (OSError) | stops, keeps what was written, names it | 3 | stderr |
| run | the child's exit code | child's | the log |
### 6.6 Speed and memory design
The hook appends one tuple per open to a list; no I/O during the run. The log is one file written once. The check loads one log and
scans each code file once with ast.
### 6.7 Same output every time
Outputs sorted (N5); no wall clock in outside.parquet or unlogged.parquet other than the logged opened_utc; the receipt's times come
from the receipt shape.
### 6.8 Extension
A new kind of unlogged call is one more name in the scan's name list (a meaning change: a new decisions.toml entry first).

## 7. Interfaces
### 7.1 The one command
The card's command, word for word:

testlab/.venv/bin/python -B testlab/tools/open_log/src/open_log.py run --run-id ID --log-dir LOG_DIR -- PROGRAM ARGS (part 1, the start command: it runs the program as a child process under the log, with the log module imported first; a program may also import the module first itself, given OPEN_LOG_RUN_ID and OPEN_LOG_DIR in its environment) and testlab/.venv/bin/python -B testlab/tools/open_log/src/open_log.py check --run-id ID --log-dir LOG_DIR (--allowed-days DAYS.parquet --day-column COL | --first-day YYYY-MM-DD --last-day YYYY-MM-DD) --day-pattern REGEX --day-format FORMAT --code PATH --out OUT_DIR (part 2, the check). Ask: a small module a run imports first (or a start command that runs the program under it); given a run id and the list of allowed days (a parquet table, or a first and last day) and the pattern that reads a day out of a path; Generic: any program, any day pattern. The day pattern is a regular expression and --day-format the strptime form of the text it matches, both given by the caller, so the tool chooses no pattern (SCOPE.md, Not its job)

| subcommand | does | arguments | writes | exit codes |
|---|---|---|---|---|
| run | runs PROGRAM under the log | --run-id ID, --log-dir LOG_DIR, then -- PROGRAM ARGS | LOG_DIR/RUN_ID.parquet (from the child) | the child's; 2 on bad arguments |
| check | checks one run's log and the code | --run-id, --log-dir, (--allowed-days + --day-column, or --first-day + --last-day), --day-pattern, --day-format, --code, --out | outside.parquet, unlogged.parquet, receipt | 0 / 1 / 2 / 3 |
`run` starts the child as `python -B src/open_log_hook.py RUN_ID LOG_DIR PROGRAM ARGS` with OPEN_LOG_RUN_ID and OPEN_LOG_DIR removed
from its environment; open_log_hook.run_program then starts the log and runs PROGRAM as __main__ (runpy).
The import route: a program imports open_log_hook first and calls start(run_id, log_dir), or the hook takes OPEN_LOG_RUN_ID and
OPEN_LOG_DIR from the environment (answers.toml command). The route for readers the hook cannot see: logged(path, mode) records the
open and returns the path unchanged, so `pq.read_table(logged(p))` is logged.
### 7.2 Files and APIs other tools read
The three parquet schemas of 5.2; the receipt in the receipt tool's shape. A change to a schema is a new contract (keeper step B5).
### 7.3 TOOL.json
N/A: the keeper's card (answers.toml, `testlab/k page`) holds the command, arguments and outputs in this lab.

## 8. Implementation
### 8.1 Language, runtime and packages
| item | version | pinned where | licence |
|---|---|---|---|
| Python | the testlab/.venv interpreter | testlab/.venv | PSF |
| pyarrow | as installed in testlab/.venv | testlab/.venv | Apache-2.0 |
### 8.2 Code rules
docs/CODING.md (a hook checks every .py file); run with -B; pyright clean in `testlab/k check` (call pyarrow.compute functions as
pc.call_function if used; shared notebook, compare B7); read parquet with pq.ParquetFile(...).read(columns=...) (notebook, compare B7);
docstrings say inputs, outputs, refusals. No literal path to the lab in code; the receipt tool is found by searching the folders above
the code and the working folder, never ../.. from __file__ (notebook, compare B7).
### 8.3 Shared code and copies
N/A: the shared base testlab/base holds no function yet (look-up row shared_base); nothing copied.

## 9. Where everything is placed
### 9.1 The home (testlab/tools/open_log)
```
open_log/
  ASK.md SCOPE.md ARCHITECTURE.md answers.toml decisions.toml
  src/open_log.py        the one command (run, check), readers, compute, writers
  src/open_log_hook.py   the small module a run imports first: audit hook, logged(), log writer
  tests/                 the tester's locked tests (never read by the builder before B7)
  receipts/              the keeper's receipts (receipts.parquet)
  .keeper/               the keeper's state
```
src/ holds exactly these two files: src/open_log.py and src/open_log_hook.py.
### 9.2 Outside the home
| what | where |
|---|---|
| run logs | LOG_DIR given by the caller |
| check outputs and receipt | OUT_DIR given by the caller |
| caches | N/A: none |

## 10. Settings
N/A: no settings file; every input is an argument (7.1). The two environment names OPEN_LOG_RUN_ID and OPEN_LOG_DIR serve only the
import route.

## 11. Running it on the Mac
### 11.1 Runner job
N/A: the lab runs it as a command (`testlab/k test` for the tests); no runner job.
### 11.2 Live services
N/A: not a service.

## 12. Tests
### 12.1 Unit tests per layer
Written by the tester at T2, locked; the builder reads them only at B7 (builder role file).
### 12.2 Proof of meaning
The look-up row proof: a small program run under the log in a fresh subprocess opens an allowed day, a shut day and a no-day file; the
expected answer is known by hand (one outside row, the shut day; FAIL), as CPython tests its own audit hooks (look-up row proof).
### 12.3 Guards
| guard | proves | how |
|---|---|---|
| type check | zero errors | pyright in `testlab/k check` |
| code rules | docs/CODING.md, rules R3 R4 R7 R13 | the keeper's level-1 check |
| mutants | the tests catch planted faults | the keeper's mutant run (T3) |
| same output | a re-run gives the same outputs | sorted rows (6.7); tester's tests |
### 12.4 Change and refactor gate
N/A: first version.
### 12.5 Performance
`testlab/k test` run time, read at B7.

## 13. Release and install
N/A: release is the keeper's B8 (register) step in this lab, not the volat_release seven steps.

## 14. Operations
### 14.1 Watching it
The receipt of each check (result, n_fail).
### 14.2 Failure modes
| failure | how it is seen | what happens | what to do |
|---|---|---|---|
| child killed or os._exit | no log file | check: receipt FAIL "no log for run id" | run again |
| a reader the hook cannot see (pyarrow C++, a subprocess) | unlogged.parquet row | receipt FAIL | wrap the path in logged() |
| disk full when writing the log | the child's stderr at its end | no log; check FAIL | free space, run again |
### 14.3 Runbook
Run: `testlab/.venv/bin/python -B testlab/tools/open_log/src/open_log.py run --run-id ID --log-dir LOG_DIR -- PROGRAM ARGS`.
Check: `... open_log.py check --run-id ID --log-dir LOG_DIR --first-day D1 --last-day D2 --day-pattern REGEX --day-format FMT --code PATH --out OUT_DIR`.

## 15. Safety
It only reads the log, the day list and the code, and writes into LOG_DIR and OUT_DIR. It never changes raw data and opens no data day.
The hook cannot be removed once added (look-up row outside), so it does one list append per open and nothing else.

## 16. Documents of the tool
| file | holds |
|---|---|
| SCOPE.md | what it is and is not (B1) |
| answers.toml | the contract (B5) |
| ARCHITECTURE.md | this file (B6) |
| decisions.toml | every meaning and design decision with its source |

## 17. Decisions
| id | decision | options considered | why this one | consequence | source |
|---|---|---|---|---|---|
| D1 | record opens with sys.addaudithook | wrap builtins.open / audit hook | the hook sees every Python-level open, os.open included (look-up row outside) | opens made in C (pyarrow readers) are not seen: D4 | decisions.toml |
| D2 | log written once, at the interpreter's end | write per open / at end | no I/O inside the hook; small | a killed run leaves no log: FAIL | decisions.toml |
| D3 | log file name RUN_ID.parquet in LOG_DIR | one file per run / one shared file | "one parquet log per run" (ask L4); selection by run id is the file name (ask L5-L6) | no time window anywhere | decisions.toml |
| D4 | readers the hook cannot see go through logged(path, mode) | none / logged route | the ask names a "logged route" (ask L7) | the scan lists calls not through it | decisions.toml |
| D5 | the code scan uses ast, by call name | regex on text / ast | ast sees calls, not comments or strings | a call through an alias of another name is not seen: section 19 | decisions.toml |
| D6 | a path's days are every regex match | first match / every match | strictest reading of "never open a day outside its allowed list" (ask L1) | a path with two days needs both allowed | decisions.toml |

## 18. Words used
| word | means |
|---|---|
| run | one start of a program, named by its run id |
| run id | the name the caller gives a run; the log's file name |
| open | one audit "open" event, or one logged() call, in a run |
| allowed day | a date in the caller's table, or from the first to the last day, both kept |
| day of a path | a regex match in the path, read with the caller's format |
| unlogged open | a call in the code to a reader or writer named in decisions.toml whose path is not given through logged() |

## 19. Risks, open questions, what to revisit
| item | kind | when it is decided | who |
|---|---|---|---|
| the hook module needs os and atexit, not on the B4 import list: settled at B7, the level-1 check took them | settled | B7 | builder2 |
| a call through an alias (from pyarrow.parquet import read_table as r): settled, import_names and full_name follow import aliases in the same file | settled | B7 | builder2 |
| pyarrow's C++ opens are not audit events: hence logged() and the unlogged scan | risk, kept | B7 | builder2, tester |
| pq.write_table at the interpreter's end failed ("cannot register atexit after shutdown"): warm_up writes once into memory at start | settled | B7 | builder2 |

## 20. Release checklist
- [x] Every section filled or N/A with its reason; every fact with its source (B6 check)
- [x] Every functional requirement has a test that passed: proven at B7 and T3, receipt receipts/receipts.parquet
- [x] Guards of 12.3 pass; planted faults caught or named (817 planted, 29 survived, all 29 named): proven at T3, receipt receipts/receipts.parquet
- [x] Proof of meaning: the allowed, shut and no-day case: proven at T3, receipt receipts/receipts.parquet
- [x] Real sample: test_real_* passed on ${DATA_DRIVE}/LAB_DATA/ONE_PLACE/TABLE: proven at T3, receipt receipts/receipts.parquet
- [x] Trial by a fresh agent (both parts ran, FAIL with one outside open as planted): proven at X1, receipt receipts/receipts.parquet
- [x] Performance: the tester's speed test passed at T3
- [x] Tests from the install: N/A in the test lab (B8 register)
- [x] Docs of section 16 up to date (B8)
- [x] Reviews answered (the keeper's independent reviews)
- [ ] Registered (B8, written by testlab/k check)
