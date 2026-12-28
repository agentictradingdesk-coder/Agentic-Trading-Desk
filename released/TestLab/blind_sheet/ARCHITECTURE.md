# ARCHITECTURE: blind_sheet V0.1 (BUILDER2, 7 Dec 2026, made equal to the code at B8 on 8 Dec 2026; status: built)

## 1. Identity
| field | value |
|---|---|
| tool | blind_sheet (testlab/tools/blind_sheet) |
| version | V0.1 (first edition, no CHANGELOG entry yet) |
| area | Test lab (testlab), not in volat_release |
| owner seat | BUILDER2 |
| reviewers | the step keeper's tester steps T1-T3 and the door's fresh-agent trial X1 (testlab/keeper/flow.toml) |
| status | DRAFT |
| asked by | ASK.md line 1: "Build the blind hand sheet for the test lab." |
| related | the lab's receipt tool (testlab/tools/receipt/src/receipt.py), run as its own command by score (ASK.md line 9); reads any lab tool's output table with a case key (ASK.md lines 9-10); read by the person or agent who checks by hand (SCOPE.md) |

## 2. Purpose and scope
### 2.1 The question it answers
How often does a blind hand checker agree with a tool's answers, per stratum, on a drawn sheet whose cases are not all easy and on which the checker cannot see the tool's answers (ASK.md lines 1-8).
### 2.2 What it does NOT do
| nearest expectation | who does it |
|---|---|
| check the cases by hand | the person or agent (ASK.md line 1; SCOPE.md) |
| show the tool's answer on the sheet | nobody: the answer is only in the key (ASK.md lines 5-6) |
| define a receipt shape | the receipt tool, used as it is (ASK.md line 9) |
| choose the case key, the answer column, the lines around, the agreement bar | the caller, by argument (card: command; decisions.toml) |
| write a text document | nobody: parquet only (ASK.md lines 8-9) |
### 2.3 Users and how they use it
| user | how | what they read |
|---|---|---|
| a lab member who checks a tool by hand | runs draw, fills the sheet (case, answer), runs score | sheet.parquet, then scores.parquet and the receipt |
| the tester | runs draw and score on planted tables | every output file |
### 2.4 Done means
For the tester's planted tables: draw writes key.parquet, key_fp.parquet and sheet.parquet with no answer or --hide column on the sheet and the forced strata met; a filled sheet equal to the key gives agreement 1 in every stratum and a PASS receipt; a small sheet's agreement and kappa equal a hand recount from its contingency table; a changed key is refused by its fingerprint with no scores rows and a FAIL receipt (card: output_row, the proof the research names).

## 3. Requirements
### 3.1 Functional (tests are the tester's, named at T2)
| id | the tool must | test |
|---|---|---|
| F1 | draw --strata COL=N cases for each value of each named output column, then the rest up to --n at random, seeded by --seed | test_* (T2) |
| F2 | refuse, writing nothing, a draw that cannot meet --n or whose forced cases exceed --n | test_* (T2) |
| F3 | give the drawn cases numbers 1..n in a seeded random order, so the number and row order give no stratum | test_* (T2) |
| F4 | write key.parquet: case, stratum, output_row, the --case-key columns, answer (text) | test_* (T2) |
| F5 | write key_fp.parquet (key_file = sha256 of key.parquet bytes) after the key and before the sheet | test_* (T2) |
| F6 | write sheet.parquet: case, line (-K..+K), the raw columns except --answer and every --hide column | test_* (T2) |
| F7 | score: refuse a key whose sha256 differs from key_fp, or a filled sheet naming a case not in the key: no scores rows, FAIL receipt, exit non-zero | test_* (T2) |
| F8 | score: per stratum and ALL, n_cases, n_answered, n_agree, agreement, kappa (null when p_e = 1); unanswered stays in n_cases and does not agree | test_* (T2) |
| F9 | score: one receipt in the lab shape through the receipt tool; PASS only when the fingerprint matches and the agreement of every stratum and ALL is >= --pass-line (card: claims) | test_* (T2) |
| F10 | never change an input file; write only into --out DIR / DIR2 | test_* (T2) |
### 3.2 Non-functional
| id | need | target | measured by |
|---|---|---|---|
| N1 | speed | seconds on lab tables; one receipt subprocess per score | the tester's tests (R11) |
| N2 | memory peak | the output table and the raw table at once | N/A: not measured in V0.1, lab tables are small |
| N3 | disk written per run | three files from draw; scores, draft and receipt from score | test_* (T2) |
| N4 | cores | 1 | |
| N5 | same output every time | same --seed and inputs give byte-identical key, key_fp and sheet; the receipt differs only in its times | test_* (T2) |
| N6 | availability | N/A: not a service | |
| N7 | readable by any parquet reader | plain pyarrow types (int64, string, double) | test_* (T2) |
### 3.3 Constraints
Mac mini; the lab env testlab/.venv (Python 3.11), pyarrow 25.0.0 only (look-up "libraries", testlab/k page). No sampling or agreement library: random, hashlib and plain counts (look-up "libraries"). No runner job: a run takes seconds.
### 3.4 Owner laws that apply
Lab rules of 7 Dec 2026 (testlab/keeper/RULES.md), set at B2 on the card: R1, R2, R3, R4, R5, R6, R7, R11, R12, R13, R14; lessons CL01-CL05 (testlab/k page, "rules", "lessons").

## 4. Context
```
 OUT.parquet + RAW.parquet --> [ blind_sheet draw ] --> DIR/key.parquet, DIR/key_fp.parquet, DIR/sheet.parquet
                                                                    |  (the checker fills case, answer)
 FILLED.parquet + key + key_fp --> [ blind_sheet score ] --> DIR2/scores.parquet
                                                   +--draft--> [ receipt tool ] --> DIR2/receipt
```
| neighbour | direction | what passes | contract | owner seat |
|---|---|---|---|---|
| the tool output table | in | one row per case, --case-key and --answer columns | card: input | the caller |
| the raw table | in | any columns, --case-key and --order | card: input | the caller |
| the filled sheet | in | case (int), answer (text) | card: input | the checker |
| receipt tool | out (called) | one-row draft parquet | DRAFT_SCHEMA in testlab/tools/receipt/src/receipt.py | BUILDER |
| the caller | out | key, key_fp, sheet, scores, receipt | card: output_row, key_columns, receipt_fields | BUILDER2 |

## 5. Data
### 5.1 Inputs
| input | setting key | path | format | size | checked how before start | rebuild if missing |
|---|---|---|---|---|---|---|
| tool output | --output | given by the caller | parquet, any schema | lab tables | readable; --case-key, --answer and strata columns present; else refused | the caller's |
| raw table | --raw | given by the caller | parquet, any schema | lab tables | readable; --case-key and --order present; else refused | the caller's |
| draw settings | --case-key, --order, --answer, --hide, --around, --n, --strata, --seed | arguments | names, integers >= 0 | | parsed before any read; else refused | |
| filled sheet | --sheet | given by the checker | parquet: case, answer | small | readable, both columns present; else refused | the checker's |
| key, key fingerprint | --key, --key-fp | written by draw | parquet | small | readable; sha256 of the key bytes equals key_file | rerun draw |
| bar | --pass-line A | a number 0..1 | | | else refused | |
### 5.2 Outputs
| output | where | format | fields | who reads it |
|---|---|---|---|---|
| key.parquet | --out DIR | parquet | case (int64), stratum (string), output_row (int64), the --case-key columns as stored, answer (string) | score, the caller |
| key_fp.parquet | --out DIR | parquet | key_file (string, 64 hex) | score |
| sheet.parquet | --out DIR | parquet | case (int64), line (int64), raw columns except --answer and --hide | the checker |
| scores.parquet | --out DIR2 | parquet | stratum (string), n_cases, n_answered, n_agree (int64), agreement, kappa (double, kappa nullable) | the caller |
| receipt_draft.parquet, receipt | --out DIR2 | DRAFT_SCHEMA, then RECEIPT_SCHEMA (receipt tool) | card: receipt_fields | the gate |
### 5.3 Time
blind_sheet reads values as stored and never converts a clock (card: input). --order only sorts the raw lines. started_utc is the wall clock at score start, in whole seconds (the receipt tool refuses sub-second times: notebook, 7 Dec); run_s from start to the draft. It reads no real day of its own (card: real_days), so there is no lookahead to guard.
### 5.4 Empty values and refusals
| case | word shown / written | never |
|---|---|---|
| a case with no filled row, or an empty answer | unanswered: in n_cases, not in n_answered or n_agree; its own value in kappa | dropped, or counted as agreeing |
| a missing value in a raw cell | kept missing on the sheet | filled |
| kappa with p_e = 1 | null | 0 or 1 |
| fingerprint mismatch, or a filled case not in the key | scores.parquet with zero rows and its columns, FAIL receipt, exit 3 | scores |
| draw cannot meet --n or the strata, a missing column, bad arguments | REFUSED on stderr, exit 2, nothing written | a partial output |

## 6. Design
### 6.1 Layers
| layer | holds | input | output | contract |
|---|---|---|---|---|
| L1 settings | N/A: every path is an argument (R7, R13) | | | |
| L2 readers | load_table, need_columns, file_sha256 | paths | tables, digests | read only; refuses a missing column |
| L3 compute | draw_cases, key_table, lines_around, sheet_table, checker_answers, agree_counts, kappa | tables, seed, arguments | drawn rows, key table, sheet table, score rows | no I/O; one definition each |
| L4 writers | write_new, refuse_taken, find_lab_tool, write_receipt | tables, DIR | parquet files; the receipt tool run through subprocess | refuses an existing output file; key and key_fp written before the sheet |
| L5 entry | main, parse_args, names, parse_strata, parse_pass_line, refuse, cmd_draw, cmd_score | argv | exit code | refuses before any output |
### 6.2 Components
```
src/blind_sheet.py  main -> parse_args -> cmd_draw: parse_strata -> load_table(output, raw) -> need_columns
                                   -> refuse_taken -> draw_cases (seeded draw and shuffle) -> key_table
                                   -> lines_around -> sheet_table -> write_new (key, key_fp, sheet)
                         -> cmd_score: parse_pass_line -> load_table(sheet, key, key_fp) -> need_columns -> refuse_taken
                                   -> file_sha256(key) == key_file? -> checker_answers -> agree_counts -> kappa
                                   -> write_new(scores) -> write_receipt (find_lab_tool, subprocess: receipt tool)
```
### 6.3 The quantity register
| quantity | defined in | unit | inputs | name |
|---|---|---|---|---|
| stratum | draw_cases | text COL=VALUE or rest | output table, --strata | key.parquet stratum |
| case | number_cases | integer 1..n | drawn rows, --seed | key, sheet |
| line | lines_around | integer -K..+K | raw table sorted by --order | sheet.parquet line |
| key_file | file_sha256 | 64 hex | key.parquet bytes | key_fp.parquet |
| n_cases, n_answered, n_agree, agreement | agree_counts | cases, ratio | key, filled sheet | scores.parquet |
| kappa | kappa | ratio | key and checker answers of one stratum | scores.parquet |
| n_pass, n_fail | agree_counts (ALL row) | cases | scores ALL | receipt |
| tool_fp, input_fp | file_sha256 | hex | bytes of src/blind_sheet.py, of key.parquet | receipt |
### 6.4 Processes, threads and limits
One process; one child, the receipt tool, run once by score. No threads. A receipt tool that exits non-zero makes score exit 3.
### 6.5 Errors, refusals and exit codes
| situation | what the tool does | exit code / word | logged where |
|---|---|---|---|
| bad arguments, unreadable input, missing column, strata or --n not met | REFUSED, names it, nothing written | 2 | stderr |
| an output file already in DIR / DIR2, receipt tool fails | REFUSED, says which | 3 | stderr |
| key fingerprint differs, filled case not in the key | empty scores, FAIL receipt | 3 | the receipt |
| done (PASS or FAIL on agreement) | paths on stdout | 0 | stdout |
### 6.6 Speed and memory design
Both tables read once with pyarrow and turned to Python rows; the raw table sorted once by --order and indexed by the case key for lines_around. No cache, no workers.
### 6.7 Same output every time
One random.Random(--seed) for the whole draw: strata in the order given, values in text order, candidate rows in output-table order, then one shuffle for the case numbers. Sheet rows sorted by case, then line; scores rows by stratum text with ALL last. No wall clock in key, key_fp, sheet or scores; the receipt's times are its named difference.
### 6.8 Extension
N/A: two commands by scope ("Keep it small", ASK.md line 10).

## 7. Interfaces
### 7.1 The one command
The card's command, word for word (testlab/k page, "command"):

testlab/.venv/bin/python -B testlab/tools/blind_sheet/src/blind_sheet.py draw --output OUT.parquet --raw RAW.parquet --case-key COLS --order COL --answer COL [--hide COLS] --around K --n N --strata "COL=N,COL=N" --seed S --out DIR ; and command 2: testlab/.venv/bin/python -B testlab/tools/blind_sheet/src/blind_sheet.py score --sheet FILLED.parquet --key DIR/key.parquet --key-fp DIR/key_fp.parquet --pass-line A --out DIR2 (ask: input the tool output table, the raw table, how many cases to draw, the strata to force and a random seed; command 2 reads a filled sheet and the key. The ask names a case key, the answer and the lines around a case but does not define them for any one tool, so the caller gives them: --case-key the columns that name one case in both tables, --answer the output column holding the tool answer, --hide any other column named as an answer, --order the raw column that orders its lines, --around the number of raw lines kept on each side. The ask gives no agreement bar, so the caller gives it as --pass-line; blind_sheet chooses none itself. Generic: any tool output with a case key)

| subcommand | does | arguments | writes | exit codes |
|---|---|---|---|---|
| draw | draws the cases, writes key, key fingerprint, sheet | --output OUT.parquet --raw RAW.parquet --case-key COLS --order COL --answer COL [--hide COLS] --around K --n N --strata "COL=N,COL=N" --seed S --out DIR | key.parquet, key_fp.parquet, sheet.parquet | 0 / 2 / 3 |
| score | checks the key fingerprint, scores the filled sheet | --sheet FILLED.parquet --key DIR/key.parquet --key-fp DIR/key_fp.parquet --pass-line A --out DIR2 | scores.parquet, draft, receipt | 0 / 2 / 3 |
### 7.2 Files and APIs other tools read
key, key_fp, sheet, scores (card: output_row, key_columns); the receipt (RECEIPT_SCHEMA of the receipt tool).
### 7.3 TOOL.json
N/A: the lab card (testlab/k page) holds the command.

## 8. Implementation
### 8.1 Language, runtime and packages
| item | version | pinned where | licence |
|---|---|---|---|
| Python | 3.11 | testlab/.venv | PSF |
| pyarrow | 25.0.0 | testlab/.venv | Apache-2.0 |
Imports (B4, card): argparse, hashlib, os, random, subprocess, sys, pyarrow, pyarrow.parquet; added at B7 for started_utc and run_s: datetime, time (section 19).
### 8.2 Code rules
R13: every open() in a with-statement, no bare except, one job per function, no machine path in code; the receipt tool is found by searching the folders above the code and the working folder, never by a fixed ../.. (notebook, 7 Dec). Own read helper named load_table, not read_table (the C5 hook; notebook, 7 Dec). Run with -B. ruff and pyright clean (B7 level 1).
### 8.3 Shared code and copies
N/A: the shared base holds nothing (look-up shared_base); the receipt tool is run, not copied.

## 9. Where everything is placed
### 9.1 The home (testlab/tools/blind_sheet)
```
blind_sheet/
  ASK.md SCOPE.md ARCHITECTURE.md answers.toml decisions.toml
  src/blind_sheet.py    the one command (draw, score); the only file of src/
  tests/                the tester's locked tests
```
### 9.2 Outside the home
| what | where |
|---|---|
| key, key_fp, sheet | DIR given by draw --out |
| scores, draft, receipt | DIR2 given by score --out |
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
| L2-L5 | tests/test_*.py (the tester's, T2) | a small output table with strata, a raw table, filled sheets, a changed key | F1-F10, N5 | testlab/k test |
### 12.2 Proof of meaning
The research proof row (testlab/k page, look-up "proof"): a small sheet whose agreement and kappa are recounted by hand from its contingency table; a planted sheet equal to the key giving agreement 1 and PASS; a changed key refused by its fingerprint.
### 12.3 Guards
| guard | proves | how |
|---|---|---|
| paths | no machine path in code | B7 level 1 check |
| blind | no --answer or --hide column on the sheet | test_* (T2) |
| fingerprint first | key_fp written before the sheet | test_* (T2), file order |
| mutants | the tests catch planted faults, the survivors named with reasons on the card | proven at T3, receipt receipts/receipts.parquet |
| inputs unchanged | input bytes the same after a run | test_* (T2) |
### 12.4 Change and refactor gate
N/A: first edition.
### 12.5 Performance
The tester's speed tests, read from testlab/k check.

## 13. Release and install
N/A for V0.1: kept in testlab/tools/blind_sheet; B8 writes its row in the lab's tools index.

## 14. Operations
### 14.1 Watching it
The caller sees the exit code; the gate sees the receipt.
### 14.2 Failure modes
| failure | how it is seen | what happens | what to do |
|---|---|---|---|
| bad arguments, input or strata | exit 2 | nothing written | fix the arguments |
| output already in DIR / DIR2 | exit 3 | nothing replaced | give a new folder |
| key changed after draw | exit 3, FAIL receipt | zero scores rows | rerun draw, refill the sheet |
| receipt tool fails | exit 3, its error on stderr | scores may stay in DIR2 | read the error |
### 14.3 Runbook
`testlab/.venv/bin/python -B testlab/tools/blind_sheet/src/blind_sheet.py draw --output OUT.parquet --raw RAW.parquet --case-key COLS --order COL --answer COL --around K --n N --strata "COL=N" --seed S --out DIR`, then the checker fills case and answer, then `... blind_sheet.py score --sheet FILLED.parquet --key DIR/key.parquet --key-fp DIR/key_fp.parquet --pass-line A --out DIR2`.

## 15. Safety
Reads its inputs only; never overwrites; writes only into DIR and DIR2; reads no real day (card: real_days). The key and the sheet go to the same DIR: keeping the key from the checker is the caller's (ASK.md line 7 asks only for a separate file with a recorded fingerprint).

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
| D1 | the case key is --case-key from the caller | blind_sheet picks / caller gives | the ask names a case key but does not define it | generic | ASK.md lines 9-10 |
| D2 | lines around = K before and after in --order, K from --around | fixed K / caller K | the ask gives no number | fewer lines at the table ends | ASK.md line 5 |
| D3 | left off the sheet: --answer and every --hide column | guess by name / caller names | no guessing of answer columns | the caller must name every answer column | ASK.md lines 5-6 |
| D4 | strata forced in the order given, then the rest at random, seeded | other draw orders | the ask's "so many from each answer ... and a random seed" | repeatable draw; over-forcing refused | ASK.md lines 3-4 |
| D5 | case numbers from one seeded shuffle | draw order / shuffle | number and row order must give no stratum (research outside) | | ASK.md line 6 |
| D6 | key_fp = sha256 of the key bytes, written before the sheet | hash of rows / of bytes | the ask: fingerprint recorded before the sheet goes out | any byte change refused | ASK.md line 7 |
| D7 | agreement = n_agree / n_cases, unanswered not agreeing; kappa beside it | answered only / all cases | a blank cannot raise agreement; research proof row | | ASK.md line 8 |
| D8 | receipt PASS when fingerprint matches and every stratum's and ALL agreement >= --pass-line | blind_sheet's own bar / caller's | the ask gives no bar | | ASK.md line 9 |
| D9 | exit 2 for refusals before output, 3 for refusals after reading (existing output, bad fingerprint, receipt tool) | one code / two | the caller can tell a bad call from a failed check | | ASK.md line 8 |

## 18. Words used
| word | means |
|---|---|
| case | one row of the tool output table drawn for the sheet, numbered 1..n |
| case key | the --case-key columns naming one case in both tables |
| stratum | COL=VALUE a case was drawn for, or rest |
| line | a raw table row around a case, numbered -K..+K, 0 the case's own row |
| key | key.parquet: case to the tool answer and output row |
| fingerprint | the sha256 of the key file bytes, in key_fp.parquet |
| filled sheet | the checker's parquet: case, answer |
| unanswered | a key case with no filled row or an empty answer |
| agreement, kappa | n_agree / n_cases; Cohen kappa (p_o - p_e) / (1 - p_e) |

## 19. Risks, open questions, what to revisit
| item | kind | when it is decided | who |
|---|---|---|---|
| the B4 import list has no time or datetime, which started_utc and run_s need; B7 added them (src/blind_sheet.py lines 13 and 19) and the level-1 check took them | settled | B7 | BUILDER2 |
| a case key that matches several raw rows: the first in --order is line 0 | question | at T2 by the tester's claims | tester |
| a row drawn into one stratum also has values of another strata column; it counts only for the stratum drawn | revisit | if a caller needs overlap reported | BUILDER2 |

## 20. Release checklist
N/A for V0.1: not released; the step keeper's steps stand in for it in the test lab.
