# ARCHITECTURE: reading_finder V0.1 (BUILDER4, 10 Dec 2026; status: built, equal to the code at B8)

## 1. Identity
| field | value |
|---|---|
| tool | reading_finder (testlab/tools/reading_finder), V0.1, test lab, owner seat BUILDER4 |
| asked by | STRATEGY (Sleuth), ASK.md, 2026-12-10T18:32Z, piece C8; design by the night lab owner, in ASK.md; ruling 1 (testlab/rulings/reading_finder_1.md) |
| related | runs the lab's lookup metric_brief_v3.py; writes its receipt with strategy_receipt; read by Scout and Nitpick |

## 2. Purpose and scope
2.1 Question: for a concept's words, every stored reading the lookup finds, with its card's lines, split into usable and excluded with the reason (ASK.md Job).
2.2 Not done: choosing readings, computing one, replacing the lookup, parsing the registers, dropping a reading for its scope (SCOPE.md).
2.3 Users: Scout at step 8; Nitpick to check a reading's meaning and allowed use.
2.4 Accepted when (ASK.md): for premium and open interest, the same codes and statuses as the lookup, usable split from excluded with the quoted reason, in under 10 seconds. Proven at T3, receipt .keeper/state.json runs, step T3, 2026-12-10T22:22:36Z.

## 3. Requirements
| id | the tool must |
|---|---|
| F1 | refuse (exit 2, one line, nothing written): a run last day that is not a date or is after last_allowed_day; scope not coin or market; empty words or an empty code; bad settings; not under seal |
| F2 | refuse when a register file the lookup names is missing; when the lookup ends not 0 or prints nothing (its last stderr line quoted); on a line or LABEL it does not know (the line quoted) |
| F3 | hold every reading the lookup prints, each printed text kept word for word, null when its line is not printed |
| F4 | split usable from excluded, why_excluded quoted from the lookup (6.4) |
| F5 | write a missing reading as one row: status NOT FOUND, why_excluded "NEW: " and the words |
| F6 | give one row per code, usable rows first, each part in the lookup's order |
| F7 | fill scope_match and runs_to and drop no row for either |
| F8 | write one strategy_receipt receipt (5.2) and print one line per row |
| N1 | speed: one word set under 10 s |
Constraints: the crew's Python 3.11, pyarrow 25.0.0. Rules: R1 R3 R4 R7 R9 R12 R13 R14 R15 (B2).

## 4. Context
words, scope, run last day, codes -> [reading_finder] -> metric_brief_v3.py (child process, reads its five registers) -> printed text -> [reading_finder] -> receipt with table "readings" -> Scout, Nitpick.

## 5. Data
5.1 Inputs, read only: settings.parquet (section 10); the lookup's printed text (answers.toml, input 3). The registers are named to the receipt and checked to exist, never parsed here.
5.2 Outputs, through the strategy_receipt library (ruling 1 replaces the design's words on scope):
| receipt part | what it holds |
|---|---|
| inputs, role "register" | the lookup file and its register files |
| scope | empty: no coins, no days (first_day and last_day EMPTY), since no market moment is read |
| left out, kind "rule" | "readings that start after the run last day " and that day, with their count, 0 included; reason "FIRST DAY is after the run last day" |
| table "readings" | one row per reading (5.3) |
| number "found" | the readings the words printed, n = the same count |
| number "usable" | the usable rows, n = the rows of the table |
strategy_receipt's own steps.parquet holds the step name only for step 8 (the lab owner's message 20261210T214003Z_testlab_4b9687), so seal does not demand this table or these numbers; this tool writes them always.
5.3 Columns of "readings", in order: code, name, status, flag, means, unit, scope_text, step, window, may_use, first_day, last_day, card, empty_means, never_as, read_it_as, runs_to (string); scope_match, usable (bool); why_excluded (string).
5.4 Time: FIRST DAY and LAST DAY are text yyyymmdd, as printed. No clock, no market data.
5.5 Empty: null, never 0 and never an empty text. A "nothing matched" answer is one row with code null and found 0. A missing reading's runs_to and scope_match are null.

## 6. Design
6.1 Layers, one file, and every function in it:
| layer | class or function | what it does |
|---|---|---|
| refusals | Refused; Parser.error | a refusal is one line and exit 2; a bad argument is a refusal too |
| L1 settings | load_settings | the one row of settings.parquet, or a refusal |
| L2 readers | load_module | a python file as a module, its main not run |
| L2 readers | register_paths | the register files the lookup names, all there or refused |
| L2 readers | ask_lookup | one child call of the lookup, its print as rows |
| L2 readers | missing_row, start_row, parse | the print as rows; any other line is refused |
| L3 compute | is_day, is_late, reason, judge | the split, the reason, scope_match, runs_to |
| L3 compute | merged | one row per code, in the words' place first |
| L4 writers | write_receipt, shown | the receipt; one line for a person |
| L5 entry | parse_args, as_day, check_args, run_find, main | arguments, the order of work, exit codes |
6.2 Order: arguments; settings; argument checks; open the receipt (refused by the library when not under seal); register files exist; one child call with --grep W, one more with the codes when given; parse; split; write; print. Every refusal comes before the first write.
6.3 Register paths: the lookup file is loaded as a module (its main does not run) and its own path constants METRICS, METRICS2, TRAPS and CATALOGS are read, so its environment overrides hold for the check, the receipt and the child alike. Nothing else of it is called: every answer comes from the child's print.
6.4 Split, the first that holds gives why_excluded:
| order | excluded when | why_excluded |
|---|---|---|
| 1 | the flag starts STOP | the flag without its first word |
| 2 | the flag holds "not in the nightly build" (the CANDIDATE caution) | the STATUS text, which names the reader path; the flag when no STATUS is printed |
| 3 | the flag holds "never the basis of a claim" | the flag without its first word |
| 4 | the STATUS or the CARD line starts NO_CARD, and MAY USE starts NONE (ruling 1) | "NO_CARD" |
| 5 | FIRST DAY is after the run last day | "no day inside the run: FIRST DAY " and that day |
Any other reading is usable and keeps its RULE or CAUTION flag in the flag column. The left out count of 5.2 is the readings excluded by order 5.
6.5 Parsing: the print is cut at line ends only. "== CODE  name" starts a block; "== CODE: NOT FOUND in" is an unknown code; a line of three spaces, a known LABEL, a colon and a space is one field, its value kept as printed; STOP, CAUTION or RULE is the flag, the whole line; the whole print "nothing matched" is one missing row. Any other line is refused, as is a field printed twice in one block.
6.6 A code both found by the words and typed with --code is one row, in its words place. "found" counts the readings the words printed; "usable" counts the table's usable rows.
6.7 Exit: 0 done; 2 refused, nothing written; 3 failed. Under seal, seal itself ends with 3 when the tool ends with 2.
6.8 Extension: new words, codes or registers need no code change; a new LABEL in the lookup is refused until it is added here.

## 7. Interfaces
7.1 Command:
```
python3 -B src/reading_finder.py find --words W --scope coin|market --run-last-day YYYY-MM-DD [--code CODE ...] [--settings DIR]   (DIR holds settings.parquet and is settings/ in the tool home when not given. It runs under strategy_receipt seal, outside it it is refused. Exit 0 done, 2 refused and nothing written, 3 failed. Under seal, seal itself ends with 3 when the tool ends with 2)
```
The step number is the caller's, given to seal (step 8 for Scout's concept design).
7.2 Library: open_receipt, input, scope, left_out, table, number, done of strategy_receipt, loaded from the receipt_lib setting.
7.3 TOOL.json: N/A, the keeper's card stands in.

## 8. Implementation
8.1 Files of src/: src/reading_finder.py (the only one).
8.2 Python 3.11, pyarrow 25.0.0. Imports: argparse, datetime, importlib.util, pathlib, subprocess, sys, types, typing, pyarrow, pyarrow.parquet, plus the lookup file and the strategy_receipt library, both by path from settings.
8.3 Where answers.toml (B5) differs from the code, ruling 1 holds: its receipt_fields still say last day = the run last day and nothing left out (now 5.2), and its output_row and decisions.toml give the STATUS text for NO_CARD (now "NO_CARD", 6.4).

## 9. Where everything is placed
Home testlab/tools/reading_finder: ASK.md, READ_BACK.md, SCOPE.md, ARCHITECTURE.md, answers.toml, decisions.toml, settings/settings.parquet, src/reading_finder.py, tests/, proof/, receipts/. Outputs only in the seal's stage, which seal moves to the run's receipts/ folder.

## 10. Settings
settings/settings.parquet, one row, all string, placed by the lab owner (message 20261210T214003Z_testlab_4b9687).
| key | meaning |
|---|---|
| lookup_path | the lab's lookup, the released metric_brief_v3.py |
| receipt_lib | the strategy_receipt library file |
| last_allowed_day | last run day answered, 2026-05-31 |
A missing file, a missing or empty key, or a row count that is not one is refused.

## 11. Running it on the Mac
Run directly in the lab, under strategy_receipt seal; no service and no schedule.

## 12. Tests
By the tester: tests/test_reading_finder.py, tests/test_extra_entry.py, tests/test_extra_sv_units.py, helpers in tests/conftest.py. The checks, all at T3, 2026-12-10T22:22:36Z, in .keeper/state.json runs:
| check | result |
|---|---|
| known answers and planted inputs | 128 of 128 passed |
| random inputs | 2 of 2 passed |
| equal to the separate recount of the lookup's print (R9) | 2 of 2 passed |
| speed, under 10 s (N1) | 2 of 2 passed |
| on the real registers (premium, open interest, basis) | 3 passed |
| lines of src/ run by a test | 100% |
| planted faults | 60 planted, 58 caught, 2 named with their reason |
A fresh agent's trial (X1, .keeper/x1_trial_20261210T222332Z.json) found 33 readings for premium, 25 usable and 8 excluded.

## 13. Release and install
Registered in the lab's tools index by the keeper at B8; not released to ${HOME_DIR}/volat_release.

## 14. Operations
Watch the exit code and the one refusal line. When the lookup's edition changes, its fingerprint in the receipt shows it.

## 15. Safety
Everything is read only; no market data; no run last day past last_allowed_day; nothing is written outside the seal's stage; the lookup is run with an argument list, never through a shell.

## 16. Documents of the tool
ASK.md (with the design and ruling 1), READ_BACK.md, SCOPE.md, ARCHITECTURE.md, answers.toml, decisions.toml.

## 17. Decisions (each in decisions.toml, or in ruling 1)
| id | decision |
|---|---|
| D1 | the lookup is the released metric_brief_v3.py |
| D2 | what usable means |
| D3 | a CANDIDATE reading is listed, not usable |
| D4 | found counts before any split |
| D5 | scope never removes a row |
| D6 | a last day after the run's: the row stays usable, runs_to ends at the run |
| D7 | a missing reading is one NEW row |
| D8 | the receipt holds table "readings" and numbers "found" and "usable" |
| D9 | NO_CARD is read on the STATUS or the CARD line, its reason "NO_CARD" (ruling 1 point 2) |
| D10 | the receipt's scope is empty, and the late readings are a left out row (ruling 1 point 1) |

## 18. Words used
reading: a stored value with a code. lookup: metric_brief_v3.py. register: a TSV the lookup reads. flag: the lookup's STOP, CAUTION or RULE line. run last day: the last day the run may use. seal: strategy_receipt's command that runs a step tool and keeps its receipt.

## 19. Risks, open questions, what to revisit
| item | kind |
|---|---|
| a FIRST DAY or LAST DAY that is not eight digits is kept as printed and compared with nothing | limit |
| a new LABEL, or a register cell holding a line break, is refused, not guessed | limit |
| a lookup that needs more than 10 s is waited for: the child call has no time limit | limit |
| the 33 readings of premium are a count of 10 Dec 2026; they change with the registers | limit |

## 20. Release checklist
N/A: not released; the keeper's steps stand in for it.
