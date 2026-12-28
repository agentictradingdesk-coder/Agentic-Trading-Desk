# ARCHITECTURE: repair_wait_met V0.1 (builder4 for the TESTLAB seat, 2026-12-12; status: REGISTERED at B8, equal to src/ at 14:50Z)

## 1. Identity
| field | value |
|---|---|
| tool | repair_wait_met (test lab home testlab/tools/repair_wait_met; released area by the TESTLAB seat after B8) |
| version | V0.1 (first edition) |
| area | Procedure checks (P6 check R6 of the procedure keeper) |
| owner seat | TESTLAB (built by builder4, tested by tester4, steps held by testlab/k) |
| reviewers | the keeper's independent review at each step, and tester4 at T1-T3 |
| status | REGISTERED at B8 (all tests and T3 levels passed, receipt .keeper/t3_outside.json) |
| asked by | baker, REQUEST.md 2026-12-12T10:20Z (case 20261212T101611Z_keeper_72221b); design by labowner 10:50Z (ASK.md) |
| related | called by tools/proc/proc_keeper.py P6 through tools/proc/seats/baker.py (R6, added by TESTLAB after release); reads ops/baker/repairs.toml and testlab/tools/NAME/STATUS.md written by the keeper |

## 2. Purpose and scope
### 2.1 The question it answers
For each repair item that names the tool it waits for (waits_for_tool), is that tool out now (its STATUS.md line 3 says "All steps passed") and did the item last move before that time? Baker is told the day the wait is met, not 3 days later (ASK.md Job).
### 2.2 What it does NOT do
| nearest expectation | who does it instead |
|---|---|
| change repairs.toml, move a step, file a job | Baker (P6 "Baker changes the item after each step") |
| guess the awaited tool from "next" or "waiting_on" | nobody: Baker writes waits_for_tool |
| judge if the awaited tool works on real days | the test lab's steps (testlab/k) |
| send the case to Baker | P6 (proc_keeper.py) |
| the form checks R1-R5 of the list | tools/proc/seats/baker.py |
### 2.3 Users and how they use it
| user | how (runner job, page, chain, live service) | what they read |
|---|---|---|
| procedure keeper P6 (10:15Z) | runs the command as check R6 | exit code and stdout lines |
| Baker | reads the P6 case | the REPAIR_WAIT_MET item lines |
### 2.4 Done means
Example 1 (drill copy repairs_before_20261212.toml, now 2026-12-11T10:15:00Z) prints items 6 and 2 as REPAIR_WAIT_MET and "REPAIR_WAIT_MET (2 items)", exit 1; Example 2 (live list) prints "ok no item waits for a tool", exit 0; Example 3 ("../../ops/proc") is refused, exit 2; a full run under 50 ms plus Python start (ASK.md Examples, Speed budget).

## 3. Requirements
### 3.1 Functional (numbered; each one tested, section 12)
| id | the tool must | test |
|---|---|---|
| F1 | keep only items with a non-empty waits_for_tool, in list order | tester4's tests at T2 (items without the field) |
| F2 | out = yes when STATUS.md line 3 contains "All steps passed", no otherwise, missing when STATUS.md is absent | T2 tests on planted tools roots |
| F3 | status_time = the UTC ISO time in the parentheses ending line 1, else "-" | T2 test line 1 without a time |
| F4 | result REPAIR_WAIT_MET ID TOOL out since TIME only when out = yes, a time exists and updated is strictly before it; else ok | T2 tests before / equal / after |
| F5 | check line and exit: none kept = "ok no item waits for a tool" exit 0; any met = "REPAIR_WAIT_MET (N items)" exit 1; else "ok N items wait, none met" exit 0 | T2 tests on Example 1 and 2 |
| F6 | refuse (exit 2, "REFUSED: ...") an unreadable or non-TOML list, a waits_for_tool that is not one folder name, a kept item with no id or a bad updated, a time after now; the name check comes before any STATUS.md read | T2 refusal tests, Example 3 |
| F7 | read each STATUS.md once per tool even when several items wait on it, first 3 lines only | T2 test two items, one tool |
| F8 | write nothing, delete nothing | T2 test: tools root unchanged |
### 3.2 Non-functional (each with a number and how it is measured)
| id | need | target | measured by |
|---|---|---|---|
| N1 | speed | under 50 ms plus Python start on the live list (6 items) | the keeper's B7 run time |
| N2 | memory peak | under 30 MB (Python start; inputs under 10 kB) | not measured separately: N/A, inputs are tiny |
| N3 | disk written per run | 0 MB | F8 test |
| N4 | cores | 1 | single process |
| N5 | same output every time | byte-identical stdout on a re-run with the same files and now | T2 re-run test |
| N6 | availability (live services only) | N/A: not a service, a one-shot command | - |
| N7 | other | none | - |
### 3.3 Constraints
The Mac mini; the lab Python testlab/.venv/bin/python (3.11 or later, for tomllib); standard library only (B4 imports: tomllib, argparse, sys, pathlib, datetime); no data store is read.
### 3.4 Owner laws that apply (quote each with its date)
| law | source |
|---|---|
| no path or time typed in the code: list, now and tools root are arguments | rules R7, R13 (testlab/keeper/RULES.md), design Steps 1 |
| read the data once; read and write as fast as possible | design Speed budget |
| never delete; a tool writes no text document as output (here: no file at all, stdout only) | Builder role, design Steps 6 |
| fully autonomous desk: nobody waits for the owner | AGENTS.md Rule 1 (the owner, 10 Dec 2026) |

## 4. Context
```
 ops/baker/repairs.toml (Baker)  ----\
                                      --  [ repair_wait_met check ]  --  stdout lines + exit  --  P6 R6  --  Baker case
 testlab/tools/NAME/STATUS.md (keeper)/
```
| neighbour | direction | what passes | contract (file, schema, sha16) | owner seat |
|---|---|---|---|---|
| repair list (ops/baker/repairs.toml or a drill copy) | in | items: id, updated, waits_for_tool | TOML array of tables [[item]] (answers.toml input) | Baker |
| testlab/tools/NAME/STATUS.md | in | line 1 time, line 3 words | keeper text: "# NAME: status (UTC)", line 3 "Step list: X. All steps passed: ..." | test lab keeper |
| P6 R6 (tools/proc/seats/baker.py) | out | stdout lines, exit 0/1/2 | ok()/bad() l.60-66 | TESTLAB (adds R6 after release) |

## 5. Data (research-tool-design 0c)
### 5.1 Inputs (every one; data is never copied into the home, H8)
| input | setting key | path (relative to its root) | format, edition | size | checked how before start | rebuild if missing |
|---|---|---|---|---|---|---|
| repair list | --list | absolute path given by the caller | TOML, read once with tomllib in binary mode | under 10 kB | tomllib parse; failure is REFUSED exit 2 | N/A: Baker's file |
| STATUS.md per awaited tool | --tools-root plus waits_for_tool | TOOLS_ROOT/NAME/STATUS.md | keeper text, first 3 lines with readline() on newline="" (CA024) | under 2 kB | name check first; absent file means out missing | N/A: the keeper writes it |
### 5.2 Outputs
| output | where (OUT, never inside the home or volat_release) | format | fields (DATA_DICTIONARY.tsv) | who reads it |
|---|---|---|---|---|
| item lines and check line | stdout only | tab-separated text lines (the ask's Output; no file, so no parquet) | id, tool, out, status_time, result; then the check line | P6 R6, which logs it |
### 5.3 Time
All times are UTC ISO strings to the second (YYYY-MM-DDTHH:MM:SSZ), parsed to aware UTC datetimes and compared. updated = the item's last step; status_time = when the keeper wrote STATUS.md; now = the check's clock. A STATUS.md time or an updated after now is refused, so a drill on a past list cannot see a later status (design Meanings 4). No market day is read, so no day edges apply.
### 5.4 Empty values and refusals
| case | word shown / written | never |
|---|---|---|
| no item with waits_for_tool | "ok no item waits for a tool" | an empty output |
| STATUS.md absent | out "missing", status_time "-", result ok | a refusal or a guessed time |
| line 1 without a time | status_time "-", result ok | the file mtime |
| bad list, bad name, bad id or updated, time after now | "REFUSED: ..." exit 2 | a partial item table |

## 6. Design
### 6.1 Layers (calls go down only; each layer one job)
| layer | holds | input | output | contract (each a test, section 12.3) |
|---|---|---|---|---|
| L1 settings | N/A: no settings file; the three arguments are the only paths and times | - | - | no typed path (R7/R13) |
| L2 readers | read_list (tomllib), read_status_head (first 3 lines) | paths from L5 | items as stored; the 3 lines or None | read only |
| L3 compute | parse_iso, check_name, kept_items, parse_status, item_result, check_line, build_rows | readers' values | rows and the check line | one definition per quantity |
| L4 writers | format_lines (tab-separated text) | L3 rows | stdout text | nothing written to disk |
| L5 entry | main and command_parser: argparse subcommand check | --list, --now, --tools-root | exit 0 / 1 / 2 | refuses before any item line |
### 6.2 Components
```
src/repair_wait_met.py
  main                                       parse the command, run the check, print; return 0 / 1 / 2
    -- command_parser()                      argparse: check --list --now --tools-root (built once, kept in PARSERS)
    -- parse_iso(now)                        UTC ISO to the second, else REFUSED
    -- build_rows(list, now, root)           every item line worked before anything is printed
         -- read_list(path)                  tomllib, rb
         -- kept_items(items, now, root)     skip empty names; check_name, id, updated checks (refuse first)
              -- check_name(name, label, root)
         -- read_status_head(root, name)     first 3 lines, once per tool (dict for this run)
         -- parse_status(lines, name, now)   out, status_time text, status_time
         -- item_result(id, tool, updated, status)   ok or REPAIR_WAIT_MET text
    -- check_line(rows)                      check line and exit code
    -- format_lines(rows, check)             tab-separated lines
  Refused                                    the exception that becomes "REFUSED: ..." exit 2
```
### 6.3 The quantity register (one definition each)
| quantity | defined in (function) | unit | inputs | card / catalog name |
|---|---|---|---|---|
| out | parse_status | yes / no / missing | STATUS.md line 3 | out |
| status_time | parse_status | UTC ISO | STATUS.md line 1 | status_time |
| result | item_result | text | out, status_time, updated | result |
| check line and exit | check_line | text, int | the rows | check line |
### 6.4 Processes, threads and limits
One process, no threads, started by P6; it ends in well under one second. P6's own limit stops it if it hangs.
### 6.5 Errors, refusals and exit codes
| situation | what the tool does | exit code / word | logged where |
|---|---|---|---|
| list unreadable or not TOML | REFUSED: LIST: error | 2 | stdout, P6 log |
| waits_for_tool not one folder name | REFUSED: item ID: waits_for_tool must be one folder name under testlab/tools/ (no "/" or "..") | 2 | stdout |
| kept item with no id or bad updated | REFUSED: item ID: FIELD | 2 | stdout |
| updated or status time after now | REFUSED: ... after now | 2 | stdout |
| a wait met | item lines, REPAIR_WAIT_MET (N items) | 1 | stdout |
| done, none met | item lines, ok check line | 0 | stdout |
### 6.6 Speed and memory design
Each file is read once; a STATUS.md is read once per tool (a dict of name to parsed head, this run only); only the first 3 lines are read. No cache across runs.
### 6.7 Same output every time
Lines in list order; no wall clock is read (now is an argument); no random; the same files and now give byte-identical stdout.
### 6.8 Extension
A new field or result word is one change in item_result and format_lines; nothing else is shared.

## 7. Interfaces
### 7.1 The one command
| subcommand | does | arguments (each with its rule) | writes | exit codes |
|---|---|---|---|---|
| check | reads the list and the awaited tools' STATUS.md, prints the lines | --list (TOML path, required), --now (UTC ISO, required), --tools-root (folder, required) | nothing (stdout) | 0 / 1 / 2 |
Full command: testlab/.venv/bin/python -B testlab/tools/repair_wait_met/src/repair_wait_met.py check --list LIST_TOML --now UTC_ISO --tools-root TOOLS_ROOT. Other template subcommands (units, read, submit): N/A, the keeper runs the tests and P6 runs the tool.
### 7.2 Files and APIs other tools read
Only stdout, whose form is the ask's Output table (answers.toml output_row). A change of form is a new edition announced to the TESTLAB seat and Baker.
### 7.3 TOOL.json
N/A for the test lab home: the keeper's card (state.json card: command, input, output_row) is the tool's card; B8 registers it.

## 8. Implementation
### 8.1 Language, runtime and packages
| item | version | pinned where | licence |
|---|---|---|---|
| Python | the lab venv, 3.11 or later | testlab/.venv | PSF |
| tomllib, argparse, sys, pathlib, datetime | standard library | B4 imports | PSF |
### 8.2 Code rules
docs/CODING.md and testlab/keeper/RULES.md R3 R6 R7 R9 R12 R13; no machine path in code; run with -B; pyright clean; small functions with docstrings that say inputs, outputs and refusals; lesson CA024 (readline() on newline="", never splitlines()).
### 8.3 Shared code and copies (H1-H3, H17, 0d)
N/A: no code is copied; the shared base testlab/base holds no function yet (B3 row shared_base).

## 9. Where everything is placed
### 9.1 The home (dev tree: testlab/tools/repair_wait_met)
```
repair_wait_met/
  ASK.md SCOPE.md READ_BACK.md ARCHITECTURE.md answers.toml decisions.toml STATUS.md
  src/repair_wait_met.py       the one command (B7)
  tests/                       tester4's tests (locked)
  .keeper/                     the keeper's state and receipts
```
### 9.2 Outside the home
| what | where |
|---|---|
| run folders, ledger | N/A: no run folder; P6 logs stdout (proc_keeper.py log) |
| caches | none |
| live outputs (services) | none |
| runner jobs | none: P6 calls it |

## 10. Settings
| key | meaning | example | required |
|---|---|---|---|
| --list | the repair list | ${HOME_DIR}/dev/AI_Trading_Team/ops/baker/repairs.toml | yes |
| --now | the check's clock, UTC ISO | 2026-12-11T10:15:00Z | yes |
| --tools-root | folder holding each tool's STATUS.md | ${HOME_DIR}/dev/AI_Trading_Team/testlab/tools | yes |
No settings file; unknown arguments are refused by argparse (exit 2).

## 11. Running it on the Mac
### 11.1 Runner job
N/A: no runner job; P6 runs it in its 10:15Z slot, in well under one second, writing nothing.
### 11.2 Live services (if any)
N/A: not a service.

## 12. Tests (written first; small, planted, seconds; run by `units`)
### 12.1 Unit tests per layer
| layer | test file | planted data | checks | runs in |
|---|---|---|---|---|
| L2-L5 | tester4's tests/ (written at T2, locked) | planted tools roots in a temp folder (alpha_tool, beta_tool), TOML lists | F1-F8, N5 | testlab/k test |
| real | test_real_* | the real drill list and the real STATUS.md files (real_sample) | Example 1 | testlab/k check at B7 |
### 12.2 Proof of meaning
Example 1 was worked by hand in ASK.md: feed_fill_before_build line 1 2026-12-10T17:11:10Z, item 6 updated 2026-12-08T14:20:38Z; old_day_part_swap line 1 2026-12-08T17:34:45Z, item 2 updated 2026-12-08T13:11:00Z. The tool must print the same.
### 12.3 Guards (each contract of section 6 as a test)
| guard | proves | how |
|---|---|---|
| paths | no machine path in src | keeper level 1 scan (R7/R13) |
| direction | entry calls compute, compute calls readers | one file, reviewed at B7 |
| nothing unused | every function used by check | pyright and ruff at B7 |
| one definition | each quantity in one function | register 6.3 |
| type check | zero errors | pyright with testlab/.venv |
| schemas | output form | T2 tests compare lines exactly |
| same output | re-run byte-identical | T2 test |
| isolation | reads only the list and TOOLS_ROOT/NAME/STATUS.md | name check refusal tests |
| home unchanged | nothing written | F8 test |
| mutants | N/A: the keeper's tester steps decide | - |
### 12.4 Change and refactor gate
N/A: first edition; a later edition is compared on Example 1 and 2 outputs.
### 12.5 Performance
The keeper's B7 run times the real test; target section 3.2 N1.

## 13. Release and install (H20-H22, the seven steps of H21)
| step | command | where | proof |
|---|---|---|---|
| 1 change | B7 code in src/ | testlab/tools/repair_wait_met | testlab/k check B7 |
| 2 edition | B8 register | testlab/k | B8 check |
| 3-7 install, current, records, commit | the TESTLAB seat's release after all steps pass | TESTLAB | STATUS.md "All steps passed" |
Rollback: P6 R6 points back to the previous edition (TESTLAB).

## 14. Operations
### 14.1 Watching it
P6 logs every run; a REPAIR_WAIT_MET becomes a Baker case; REPAIRS_BROKEN goes to Baker as a broken list.
### 14.2 Failure modes
| failure | how it is seen | what happens | what to do |
|---|---|---|---|
| list broken | REFUSED, exit 2 | no item lines | Baker fixes repairs.toml |
| bad waits_for_tool | REFUSED, exit 2 | no STATUS.md read | Baker writes one folder name |
| STATUS.md rewritten by a reopen | out no | the item waits again | nothing: that is the meaning of out (design Hazards) |
| run too slow | P6 limit | P6 reports it | measure; inputs are tiny |
### 14.3 Runbook
Normal run: the command in 7.1 with the live list, now and testlab/tools. Re-run: the same command. Rollback: TESTLAB points R6 back.

## 15. Safety
Reads two kinds of small text files only; writes nothing and deletes nothing; refuses any waits_for_tool that could leave the tools root ("/", backslash, "..", leading "."), before any read; no secrets.

## 16. Documents of the tool
| file | holds |
|---|---|
| ASK.md | request and design |
| SCOPE.md | what it is and is not |
| ARCHITECTURE.md | this file |
| answers.toml | the contract (B5) |
| decisions.toml | each design decision with its source |
| STATUS.md | the keeper's status of this tool |

## 17. Decisions (one row per decision; the reasoning kept)
| id | decision | options considered | why this one (trade-off) | consequence | owner ruling / date |
|---|---|---|---|---|---|
| D1 | out = line 3 contains "All steps passed" | equality / contains | the keeper's line 3 has more words; equality never matches | follows the keeper's wording | ASK Output column out; design Meanings 1 |
| D2 | met only when updated is strictly before status_time | before-or-equal / strictly | the ask says "before"; equal means moved at that second | equal gives ok | ASK Output column result; design Meanings 3 |
| D3 | only waits_for_tool, no R1-R5 dependence | parse next / skip on R1 fault | the ask forbids guessing; skipping would hide Example 1 | R6 runs on lists R1 rejects | ASK Not its job 2, Accepted when; design Meanings 2 |
| D4 | now refuses later times | ignore now / refuse | a drill on a past list must not count a later status | exit 2 on future times | ASK Input now; design Meanings 4 |
| D5 | missing STATUS.md = out missing, ok | refuse / missing | a tool not yet asked is a wait not met | exit 0 | ASK Output column out; design Meanings 5 |
| D6 | stdout lines, no file | parquet / stdout | the ask's Output is P6's text lines; P6 logs them | nothing written | ASK Output; design Meanings 7 |

## 18. Words used (one definition each)
| word | means |
|---|---|
| item | one [[item]] table of the repair list |
| kept item | an item with a non-empty waits_for_tool |
| out | yes / no / missing from STATUS.md line 3 |
| status_time | the UTC time in the parentheses ending STATUS.md line 1 |
| wait met | out yes, a status_time, and updated strictly before it |
| now | the check's clock given by the caller |
| tools root | the folder holding each tool's folder and STATUS.md |

## 19. Risks, open questions, what to revisit
| item | kind (risk / question / revisit) | when it is decided | who |
|---|---|---|---|
| print-only tool: the door's X1 counted *.parquet on such tools before | risk | at the door after T3 | the keeper (a keeper fault if it fails that way) |
| R6 line in baker.py and waits_for_tool in the live list | revisit | after release | TESTLAB seat and Baker |
| ask lists item.step as used, design never reads it | question (noted at B5 review) | B7 | builder4: not read, as the design's steps |

## 20. Release checklist (ticked with evidence before step 5 of section 13)
- [ ] Every section filled or N/A with its reason; every fact with its source
- [ ] Every functional and non-functional requirement has a test that passed (job numbers)
- [ ] Guards of 12.3 all pass; mutants all caught
- [ ] Proof of meaning: the independent answer and the rebuild of a known real result EQUAL
- [ ] Performance measured on the full workload within section 3.2 (job number)
- [ ] Tests from the install with the dev tree and GitHub forbidden: check, units, one real run, ISOLATION OK
- [ ] Docs of section 16 up to date in this edition; the agent card set passed a blind agent
- [ ] 2 reviews answered point by point
- [ ] RUN_PROOF.md and BASELINE.tsv written; the same RELEASE sha16 in home, install and GitHub

### 20.1 Register (B8, builder4, 2026-12-12)
#### The command (answers.toml card command, word for word)
testlab/.venv/bin/python -B testlab/tools/repair_wait_met/src/repair_wait_met.py check --list LIST_TOML --now UTC_ISO --tools-root TOOLS_ROOT (all three required, no path or time in src: design Steps 1, R7/R13; P6 passes --tools-root ${HOME_DIR}/dev/AI_Trading_Team/testlab/tools and its slot time). Exit 0: no wait met (check line "ok no item waits for a tool" or "ok N items wait, none met"); exit 1: at least one wait met (check line "REPAIR_WAIT_MET (N items)"); exit 2: REFUSED with the reason on stdout (unreadable or non-TOML list, a waits_for_tool that is not one folder name, an item with waits_for_tool but no id or a bad updated, a time after now)

#### Every file of src/
| file | holds |
|---|---|
| src/repair_wait_met.py | the one command: Refused, read_list, read_status_head, parse_iso, check_name, kept_items, parse_status, item_result, check_line, build_rows, format_lines, command_parser, main (section 6.2) |

#### Evidence of each claim (step and receipt on every row)
| claim | step and receipt |
|---|---|
| level 1 ruff and pyright clean | proven at B7, receipt .keeper/state.json runs (level 1 ruff, level 1 pyright) |
| test_real_* on the real drill copy, live list and real STATUS.md files pass (3 of 3) | proven at B7 and T3, receipt .keeper/state.json runs (real sample) |
| every test passes (56 of 56) | proven at T3, receipt .keeper/t3_outside.json |
| every line of src/ run by a test (117 of 117, 100%) | proven at T3, receipt .keeper/t3_outside.json |
| planted faults: 60 planted, 4 survived, each named with its reason in the card survivor_reasons | proven at T3, receipt .keeper/t3_outside.json |
| speed: both speed tests pass | proven at T3, receipt .keeper/t3_outside.json |
| Example 1 (drill copy, items 6 and 2 met, exit 1) and Example 2 (live list, ok) | proven at T3, receipt .keeper/t3_outside.json (test_real_drill_copy_on_real_tools_root, test_real_live_list) |
| Example 3 refusal of ../../ops/proc | proven at T3, receipt .keeper/t3_outside.json (test_planted_tool_name_refused) |
Ruling 1 (empty or spaces-only waits_for_tool is skipped; n is the met count in REPAIR_WAIT_MET, the kept count in ok) is in kept_items and check_line, proven at T3, receipt .keeper/t3_outside.json.
