# ARCHITECTURE: speed_check V0.1 (BUILDER, 7 Dec 2026; status: DRAFT)

## 1. Identity
| field | value |
|---|---|
| tool | speed_check (testlab/tools/speed_check) |
| version | V0.1, first edition |
| area | test lab, not in volat_release |
| owner seat | BUILDER |
| reviewers | tester steps T1-T3 and the judge J1 (testlab/keeper/flow.toml) |
| status | DRAFT |
| asked by | ASK.md line 1 |
| related | runs the caller's command; runs the receipt tool testlab/tools/receipt as its own command (answers.toml receipt_fields) |

## 2. Purpose and scope
### 2.1 The question it answers
Before a real run: the estimated time and memory of the full run, fitted from timed runs on small inputs of growing size, and whether the time estimate passes the limit (ASK.md lines 1-6).
### 2.2 What it does NOT do
Run the full input (nobody: ASK.md line 8). Make the small inputs (the caller). Time a command's steps (the command, at {steps}). Define a receipt shape (the receipt tool). Write a text report (nobody).
### 2.3 Users and how they use it
| user | how | what they read |
|---|---|---|
| a lab member before a real run | the one command | exit code, OUT_DIR/speed.parquet, the receipt |
| the tester | planted commands of known growth | the same files |
### 2.4 Done means
Planted straight-line and square commands give time_exponent near 1 and 2; an estimate over --limit-s gives FAIL, under it PASS; fastest_step names the planted slow step; the full input is never run (ASK.md lines 4-8).

## 3. Requirements
### 3.1 Functional (tests are the tester's, T2)
| id | the tool must | test |
|---|---|---|
| F1 | run --run once per input, {input} {output} {steps} replaced, in the given order | T2 |
| F2 | record per run size, wall_s, peak_mem_bytes, output_bytes, exit_code | T2 |
| F3 | fit log value on log size for time and memory, read at --full-size | T2 |
| F4 | write one estimate row (5.2) | T2 |
| F5 | name fastest_step when the command writes step times | T2 |
| F6 | FAIL the receipt when the estimated wall_s passes --limit-s | T2 |
| F7 | never run the full input: only --inputs paths reach {input} | T2 |
| F8 | write one receipt through the receipt tool, run as its own command | T2 |
| F9 | refuse before any output on bad arguments (5.1) | T2 |
### 3.2 Non-functional
| id | need | target | measured by |
|---|---|---|---|
| N1 | speed | own work under 1 s beside the timed runs | T2 tests |
| N2 | memory peak | N/A: holds a handful of rows | |
| N3 | disk | speed.parquet, draft, receipt, runs/ in OUT_DIR | T2 |
| N4 | cores | 1, runs one after another | |
| N5 | same output | same rows, columns, types; measured values differ by design | T2 |
| N6 | availability | N/A: not a service | |
| N7 | readable | plain pyarrow types | T2 |
### 3.3 Constraints
Mac mini, testlab/.venv with numpy 2.4.6 and pyarrow; psutil not installed (look-up "libraries", testlab/k page).
### 3.4 Owner laws that apply
testlab/keeper/RULES.md rules R1, R3, R4, R5, R7, R11, R13 and lessons CL02-CL05, as set at B2.

## 4. Context
```
caller --run/--inputs/--sizes--> [speed_check] --one run per input--> [caller's command]
                                   +--> OUT_DIR/speed.parquet
                                   +--draft--> [receipt tool] --> OUT_DIR receipt
```
| neighbour | direction | what passes | contract | owner seat |
|---|---|---|---|---|
| caller | in | command text, inputs, sizes, full size, limit | answers.toml command, input | caller |
| caller's command | called | input, output and steps paths; back exit code, files | answers.toml command | caller |
| receipt tool | called | one-row draft | DRAFT_SCHEMA, testlab/tools/receipt/src/receipt.py | BUILDER |

## 5. Data
### 5.1 Inputs
| input | key | format | checked before start |
|---|---|---|---|
| command | --run | text holding {input}; {output}, {steps} optional | else refused |
| small inputs | --inputs | comma list of paths, never read by speed_check | two or more, as many as --sizes |
| sizes | --sizes | comma list of numbers, caller's unit | growing, above 0, else refused |
| full size | --full-size | number, same unit | above 0 |
| limit | --limit-s | seconds | above 0 |
| step times | {steps} | parquet: step text, seconds float | written by the command |
### 5.2 Outputs
| output | where | fields |
|---|---|---|
| speed.parquet | OUT_DIR | kind, size, wall_s, peak_mem_bytes, output_bytes, exit_code, time_exponent, mem_exponent, limit_s, over_limit, fastest_step (answers.toml output_row) |
| draft.parquet, receipt | OUT_DIR | DRAFT_SCHEMA in src/speed_check.py, the lab receipt shape (answers.toml receipt_fields) |
| runs/NN_output, runs/NN_steps.parquet | OUT_DIR/runs | what run NN writes at {output} and {steps} |
### 5.3 Time
wall_s is time.monotonic around one run. started_utc and written_utc are UTC whole seconds (receipt tool refuses sub-second). No data and no real day read (answers.toml real_days).
### 5.4 Empty values and refusals
| case | written | never |
|---|---|---|
| column unused by the row kind | null | zero |
| bad arguments | REFUSED on stderr, exit 2, nothing written | partial output |
| a failed run, or under two runs | run rows written, estimate row with empty estimates and empty over_limit, receipt FAIL (estimate_row, draft_table) | a guess |
| a step missing in a run, or not above 0 | that run left out of the step's fit; a step with under two points is not fitted (fastest_step) | a guess |

## 6. Design
### 6.1 Layers
| layer | holds | contract |
|---|---|---|
| L1 settings | N/A: all paths and limits are arguments (R7, R13) | |
| L2 runner, readers | fill, run_once, rss_bytes, output_bytes, read_steps, time_runs | one child per run; reads no input |
| L3 compute | fit_power, fastest_step, run_row, estimate_row | no I/O, one definition each |
| fingerprints | sha16, file_sha | sha256, first 16 hex |
| L4 writers | write_parquet, draft_table, ancestors, find_receipt_tool, run_receipt | never overwrite; receipt tool run as its own command |
| L5 entry | parse_args, split_list, numbers, arg_faults, refuse, main | refuses before any output |
### 6.2 Components
src/ holds one file: src/speed_check.py (all functions above).
```
main -> parse_args -> split_list, numbers -> arg_faults (else refuse)
     -> time_runs: for each input fill -> run_once -> rss_bytes -> output_bytes -> read_steps -> run_row
     -> estimate_row -> fit_power, fastest_step
     -> file_sha, sha16 -> draft_table -> write_parquet (speed.parquet, draft.parquet)
     -> run_receipt -> find_receipt_tool -> ancestors
```
### 6.3 The quantity register
| quantity | defined in | unit | inputs |
|---|---|---|---|
| wall_s | run_once | s | time.monotonic before and after the child |
| peak_mem_bytes | rss_bytes | bytes | ru_maxrss of that child from os.wait4 (times 1024 off macOS) |
| output_bytes | output_bytes | bytes | files at {output}, summed |
| time_exponent, mem_exponent and estimates | fit_power | none, s, bytes | decisions.toml D1, D2 |
| over_limit | estimate_row | bool | decisions.toml D3 |
| fastest_step | fastest_step | text | decisions.toml D4 |
| result, n_cases, n_pass, n_fail | draft_table | text, counts | answers.toml receipt_fields |
### 6.4 Processes, threads and limits
One process, children one at a time (subprocess.Popen, reaped by os.wait4 for each child's own rusage). No threads, no kill limit (section 19).
### 6.5 Errors, refusals and exit codes
| situation | does | exit |
|---|---|---|
| bad arguments | REFUSED, nothing written | 2 |
| OUT_DIR holds speed.parquet or runs/, an output cannot be written, or the receipt tool fails or passes 60 s | REFUSED, says which | 3 |
| receipt FAIL | rows written | 1 |
| receipt PASS | paths on stdout | 0 |
### 6.6 Speed and memory design
Runs one after another, smallest first; no cache, no workers.
### 6.7 Same output every time
Run rows in --inputs order, then the estimate row; fixed columns and types.
### 6.8 Extension
N/A: one job ("Keep it small", ASK.md line 8).

## 7. Interfaces
### 7.1 The one command
testlab/.venv/bin/python -B testlab/tools/speed_check/src/speed_check.py --run "COMMAND with {input} and {output}, and {steps} when it writes step times" --inputs IN1,IN2,IN3 --sizes S1,S2,S3 --full-size N --limit-s SECONDS --out OUT_DIR

The card's command, word for word: testlab/.venv/bin/python -B testlab/tools/speed_check/src/speed_check.py --run "COMMAND with {input} and {output}, and {steps} when it writes step times" --inputs IN1,IN2,IN3 --sizes S1,S2,S3 --full-size N --limit-s SECONDS --out OUT_DIR (ask: a run command with the place of its input marked, a list of inputs of growing size and a time limit for the full run; all are arguments, so any command and any input kind, generic. The ask gives sizes in the caller unit, coin-days or rows, so the caller gives the size of each input as --sizes and the size of the full run it is told about as --full-size, in that same unit; speed_check never reads or runs the full input, it only takes its size)

Exit 0/1/2/3 (6.5; answers.toml command).
### 7.2 Files other tools read
speed.parquet and the receipt (5.2).
### 7.3 TOOL.json
N/A: the lab card holds the command.

## 8. Implementation
### 8.1 Language, runtime and packages
Python 3.11, numpy 2.4.6, pyarrow, all in testlab/.venv. Imports (B4): argparse, os, subprocess, time, resource, numpy, pyarrow; the code also uses hashlib, sys and pyarrow.parquet.
### 8.2 Code rules
R13: with-statement for every open, no bare except, no machine path; receipt tool found by searching folders above the code; run with -B; ruff and pyright clean.
### 8.3 Shared code and copies
N/A: shared base empty (look-up shared_base); the receipt tool is run, not copied.

## 9. Where everything is placed
### 9.1 The home
testlab/tools/speed_check: ASK.md, SCOPE.md, ARCHITECTURE.md, answers.toml, decisions.toml, src/speed_check.py (the only file of src/), tests/.
### 9.2 Outside the home
OUT_DIR from --out: speed.parquet, draft.parquet, the receipt, runs/NN_output and runs/NN_steps.parquet. No caches.

## 10. Settings
N/A: no settings file, all arguments (R7, R13).

## 11. Running it on the Mac
N/A: run directly in the lab, not a runner job or a service.

## 12. Tests
### 12.1 Unit tests per layer
The tester's tests/test_*.py at T2, with planted straight-line, square, failing and step-writing commands.
### 12.2 Proof of meaning
Planted commands of known growth give the known exponent (look-up "proof").
### 12.3 Guards
Paths: B7 level 1. Full input never run: T2. Mutants: T3.
### 12.4 Change gate
N/A: first edition.
### 12.5 Performance
The tester's speed tests in testlab/k check.

## 13. Release and install
N/A: test lab tool; B8 registers it.

## 14. Operations
### 14.1 Watching it
Exit code and receipt.
### 14.2 Failure modes
Bad arguments: exit 2. OUT_DIR holds speed.parquet or runs/: exit 3. Receipt tool fails: exit 3. A hung command: not stopped (section 19).
### 14.3 Runbook
The one command of 7.1, with the caller's command, inputs, sizes, full size, limit and OUT_DIR.

## 15. Safety
Never reads, changes or fully runs the inputs; never overwrites; writes only in OUT_DIR; runs only the command the caller gives.

## 16. Documents of the tool
ASK.md the ask; SCOPE.md scope; ARCHITECTURE.md this file; answers.toml the contract; decisions.toml each decision with its source.

## 17. Decisions (each in decisions.toml)
| id | decision | options | why | source |
|---|---|---|---|---|
| D1 | time fit: polyfit log wall_s on log size, slope time_exponent, read at --full-size | class list / power law | one slope says straight line (1) or worse | ASK.md line 5 |
| D2 | memory fit the same way, slope mem_exponent | none / same fit | the ask wants memory of the full run | ASK.md line 5 |
| D3 | FAIL when estimated wall_s is greater than --limit-s | greater / greater or equal | "passes the limit" | ASK.md line 6 |
| D4 | fastest step = step with the largest slope of log seconds on log size | largest share / largest slope | "grew fastest" is growth | ASK.md line 6 |
| D5 | runs in --inputs order; sizes not growing refused | sort / refuse | inputs "of growing size" | ASK.md line 3 |
| D6 | pass_line = 'estimated wall_s <= limit_s', pass_line_utc = started_utc | empty / the ask's limit | the receipt tool refuses empty text | ASK.md line 6 |

## 18. Words used
| word | means |
|---|---|
| run | one start of the command on one small input |
| size | an input's size in the caller's unit |
| full run | the run of --full-size, never started |
| estimate | the fitted line read at --full-size |
| exponent | slope of log value on log size |
| limit | --limit-s |

## 19. Risks, open questions, what to revisit
| item | kind | when | who |
|---|---|---|---|
| a timed run exits non-zero: the code gives receipt FAIL and empty estimates (answers.toml receipt_fields, claim C7) | settled in the contract, no owner source beyond it | revisit if the owner asks | judge, BUILDER |
| under two runs: empty estimates, receipt FAIL (claim C7) | settled in the contract | revisit if the owner asks | judge, BUILDER |
| a step missing from some runs: fitted on the runs that have it, skipped under two points (fastest_step) | the code's reading, no source in the ask | revisit if the owner asks | BUILDER |
| no kill limit for a hung command | risk, open | next edition | BUILDER |
| ru_maxrss is bytes on macOS, kilobytes elsewhere: rss_bytes handles both | risk, handled | | |
| tempfile not a B4 import, so runs are kept in OUT_DIR/runs | kept as is | | |

## 20. Release checklist
N/A: not released; the keeper's steps stand in for it.
