# ARCHITECTURE: idea_pool V0.1 (builder, 2026-12-10; written at B6, before any code; made equal to the code at B8)

Sources used throughout: ASK.md (the request, the lab owner's Design appended to it, rulings 1 to 3), SCOPE.md, the keeper page (`testlab/k page`: rules, lessons, imports, look-up), answers.toml (the B5 contract), decisions.toml. "Design N" is step N of ASK.md "Steps inside the tool".

## 1. Identity
| field | value |
|---|---|
| tool | idea_pool (testlab/tools/idea_pool) |
| version | V0.1, first edition |
| area | Strategy (idea-to-strategy process, build list piece C1) |
| owner seat | TESTLAB (lab owner), built by builder |
| reviewers | the keeper's B6 reviewer, and tester5 (T steps, ruling 1) |
| status | built; T3 and X1 ticked 2026-12-10 (.keeper/state.json); registered at B8; not released yet |
| asked by | STRATEGY (Sleuth), 2026-12-10T18:32Z, decisions D427 and D428, plan 21.300 and 21.301 (ASK.md Requester) |
| related | imports PROVENANCE_V1_0 and strategy_receipt. The step keeper (piece B1) and Scout call it |

## 2. Purpose and scope
### 2.1 The question it answers
Which trading ideas does the lab have, is this one new, and how far did each get? (ASK.md Job and Who uses it)
### 2.2 What it does NOT do
| expected | who does it |
|---|---|
| judge an idea or pick the next | Scout (ASK.md Not its job) |
| find ideas | the research skill |
| decide a status, step or link | whoever types the status command (ruling 1) |
| write the seed cards' words | Sleuth (Design meaning 6) |
### 2.3 Users and how they use it
| user | how | what they read |
|---|---|---|
| Scout (steps 1 and 2) | add and status under strategy_receipt seal, show | the exit code, the refusal line, the pool |
| Nitpick | show, check | was it tried before |
| step keeper (B1) | the exit code of add under seal | a refused card |
### 2.4 Done means
Examples 1 to 3 of ASK.md hold with ruling 1's values: three ideas in the pool with their status, step and link, the repeat accepted as a new row linked to (b), both refusals with nothing written. The planted fourth card on a made-up mechanism is I0005 with no link (Design Generic). check says PASS, and FAIL when any other file is in the pool folder. One add in under 1 s.

## 3. Requirements
### 3.1 Functional (numbered; each one tested, section 12)
The tests are the tester's: tests/test_idea_pool.py (T2) and tests/test_extra_lines.py (T3). All 172 passed at T3 (.keeper/t3_outside.json).
| id | the tool must | test (the start of its name) |
|---|---|---|
| F1 | init make the pool and ledger folders where settings say, and change nothing that is there | test_known_init_makes_both_folders |
| F2 | add write one new row: next free id, status NEW, step_reached 1, no link | test_known_one_add_is_one_full_row, test_known_examples_2_and_3_then_the_fourth_card_is_i0005 |
| F3 | add refuse an unfit card (section 5.4), one line, nothing written | test_planted_empty_field, test_planted_rough_size, test_planted_source, test_extra_field, test_extra_sources |
| F4 | add refuse a repeat of an idea with a result and no what_is_new | test_planted_repeat_with_nothing_new |
| F5 | add refuse a look-alike (Jaccard 0.6 or more) with no same_as | test_planted_look_alike, test_recount_look_alike_by_exact_fractions |
| F6 | status write one new row holding the idea's card fields and the typed status, step and link | test_known_example_1, test_property_a_status_row_keeps_every_card_field |
| F7 | status refuse an unknown id or status, a step outside 1 to 14, a link that is not found | test_planted_status, test_planted_step, test_planted_link_that_points_at_nothing |
| F8 | never rewrite a part, and read the pool as the newest row per id | test_property_pool_equals_a_plain_dictionary_after_every_command, test_known_newest_row_past_ten_parts |
| F9 | check find a missing or foreign stamp, a changed or lost part, any other file, a gap in the parts or ids | test_planted_fault_that_check_must_find |
| F10 | add and status leave a receipt with the contract's fields, and refuse outside seal | test_known_receipt_of_add_and_status, test_known_under_the_real_seal, test_planted_add_and_status_outside_seal |
### 3.2 Non-functional (each with a number and how it is measured)
| id | need | target | measured by |
|---|---|---|---|
| N1 | speed | one add under 1 s, limit 300 s (Design Speed budget) | test_speed_one_add_to_a_pool_of_three_hundred_parts, proven at T3, receipt receipts/receipts.parquet |
| N2 | memory peak | under 300 MB (pyarrow and hundreds of rows) | not measured yet |
| N3 | disk written per change | one part and one stamp, under 50 KB together | not measured yet |
| N4 | cores | 1 | one process |
| N5 | same output every time | the same commands give the same rows, apart from written_at | test_property_pool_equals_a_plain_dictionary_after_every_command |
| N6 | availability | N/A: a command, not a service | - |
| N7 | one writer | no pool file without an idea_pool stamp | check |
### 3.3 Constraints
The lab Python with pyarrow 25.0.0 (look-up, libraries). The pool is on ${DATA_DRIVE} (Design 1). No market data.
### 3.4 Owner laws that apply (quote each with its date)
testlab/keeper/RULES.md of 7 Dec 2026, the Design's list: R1 "Never make a second copy of something that exists", R3 "Parquet in, parquet out" (the card TOML is the human's input), R4, R5, R7 "Generic: no coin name, no date and no test name inside the code", R9 "Proven before used" (this tool: proven at T3, receipt receipts/receipts.parquet), R12, R13 "no machine path typed in the code", R14, R15.

## 4. Context
```
 CARD.toml or typed status --> [ idea_pool, under strategy_receipt seal ] --> POOL_DIR/part_N.parquet --> Scout, Nitpick
                                    |                  |
                  plans and decisions files      LEDGER_DIR stamps, and the run's receipt
```
| neighbour | direction | what passes | contract | owner seat |
|---|---|---|---|---|
| idea card | in | one idea | TOML, answers.toml input (1) | Scout, Sleuth |
| PLAN.md | in, only for a link | entry numbers | a heading line "### 21.100 ..." or a dated line "21.241 (20..." (6.3, ruling 3) | STRATEGY |
| DECISIONS_STRATEGY.tsv | in, only for a link | the id column | TSV with the header id, utc, topic, words, status, replaced_by (read 2026-12-10) | STRATEGY |
| provenance.py PROVENANCE_V1_0 | in (import) | stamp, read_ledger, write_new, fingerprint | its own file | TESTLAB |
| strategy_receipt.py | in (import) | open_receipt and the Receipt methods | its own file | TESTLAB |

## 5. Data (research-tool-design 0c)
### 5.1 Inputs (every one; data is never copied into the home, H8)
| input | setting key | path | format | size | checked how before start | rebuild if missing |
|---|---|---|---|---|---|---|
| settings | --settings DIR | settings/settings.parquet | parquet, one row | KB | all seven keys there, else exit 2 | placed by the lab owner |
| card | --card | as given | TOML | KB | reads as TOML, else exit 2 | the writer |
| pool parts | pool_dir | part_N.parquet | parquet, one row each | KB each | the contract's columns, one row per part, else exit 3 | none: never deleted |
| ledger | ledger_dir | the stamps beside the pool | parquet | KB each | read only by check | none |
| plans file | plans_file | from settings | markdown | one file | exists, else exit 3 | STRATEGY |
| decisions file | decisions_file | from settings | TSV | one file | exists and has a column id, else exit 3 | STRATEGY |
### 5.2 Outputs
| output | where | format | fields | who reads it |
|---|---|---|---|---|
| part_N.parquet | pool_dir | parquet, exclusive create | answers.toml output_row | show, check, Scout, Nitpick |
| one stamp per part | ledger_dir | parquet, PROVENANCE_V1_0 | its LEDGER_SCHEMA | check |
| staged receipt | the seal's staging folder | strategy_receipt form | answers.toml receipt_fields | strategy_receipt |
| show, check | stdout | lines | the pool, or the findings and PASS or FAIL | a person |
### 5.3 Time
written_at is the tool's own clock, UTC to the second, as text YYYY-MM-DDTHH:MM:SSZ (Design 4). The newest row is the one with the highest N, never the highest written_at: two writes can share one second. No market time is read, so no lookahead is possible.
### 5.4 Empty values and refusals
Each is one line on stderr, "REFUSED: " and the words below, exit 2, nothing written. The first one found, in this order, is the one printed.
| case | words | never |
|---|---|---|
| a wrong command or a shortened flag | the argument parser's own words | a guess |
| settings missing, unreadable, not one row, or a key missing or empty | "settings missing: PATH", "settings cannot be read: PATH", "settings must hold one row: PATH", "settings miss KEY: PATH", "settings hold no good KEY: PATH" | a typed path |
| the pool or ledger folder missing | "pool_dir is not there, run init first: PATH" (or ledger_dir) | made by itself |
| strategy_receipt or provenance missing | "strategy_receipt is not there: PATH", "provenance is not there: PATH" (provenance is tested last on add and status) | a row with no stamp |
| add or status not under seal | strategy_receipt's own line | a row with no receipt |
| the card is not there or not TOML | "card cannot be read: PATH: why" | a guess |
| a card field missing or only spaces | "mechanism is empty", "if false is empty", "other explanation is empty", "rough size against the fee is empty", "rough size source is empty", "sources is empty" | a row with a gap |
| rough size is text, true/false or not finite | "rough size against the fee is not a number" | a guess |
| a text field, same_as or what_is_new that is not text | "mechanism is not text" (and so on) | turned into text |
| sources not a list, a link that is blank or not text | "sources is not a list of link and verified", "sources is empty", "source LINK is not text" | a guess |
| a source with no true/false mark | "source LINK has no verified mark" | taken as not verified |
| same_as not in the pool | "idea ID is not in the pool" | a dead link |
| same_as has a result, no what_is_new | "idea I0002 already has a result NOT SHOWN: say what is new" | a silent repeat |
| look-alike, no same_as | "looks like idea I0002: name same_as" | a silent repeat |
| status: id not in the pool | "idea ID is not in the pool" | a new idea |
| status: not one of the five | "status S is not one of NEW, IN WALK, SHOWN, NOT SHOWN, CANNOT TELL" | stored |
| status: step | "step N is outside 1 to 14" | stored |
| status: link | "result link L is not a path, a plan entry or a decision id" | stored |
| show: id not in the pool | "idea ID is not in the pool" | an empty print |
Nulls: result_link, same_as and what_is_new are null when none.

## 6. Design
### 6.1 Layers (calls go down only; each layer one job)
| layer | holds | input | output | contract |
|---|---|---|---|---|
| L1 settings | load_settings, read_settings_row, load_module, need_folders | --settings | the seven keys, the two modules | the only place paths come from |
| L2 readers | part_paths, read_pool, parse_card, read_card, plan_has, decision_has, link_found | settings paths | rows as stored | read only |
| L3 compute | latest, id_number, next_id, word_set, look_alike, is_blank, as_size, empty_fault, source_fault, card_fault, repeat_fault, status_fault, clock_text, card_row, stamp_faults, run_fault | rows | the row to write, or a refusal line | no file read or written; only clock_text reads the clock |
| L4 writers | stage_receipt, bytes_print, write_part, write_row | one row | part, stamp, staged receipt | exclusive create |
| L5 entry | open_receipt, run_init, run_add, run_status, run_show, run_check, parse_args, say, main | argv | exit code | every refusal before any write |
### 6.2 Components
```
src/idea_pool.py (L1 to L5)
   imports by path from settings:  provenance.py (PROVENANCE_V1_0),  strategy_receipt.py
```
Order of add and status: open_receipt (refuses outside seal), read the card (add), read the pool, every refusal, build the row, stage the whole receipt through r.done(), write the part, read its fingerprint back against the same table written in memory (a part not written whole is never stamped, exit 3), stamp the part, exit 0. Seal keeps a receipt only when the tool ends with 0, so a write that fails leaves no receipt for it.
### 6.3 The quantity register (one definition each)
| quantity | defined in | unit | inputs | name |
|---|---|---|---|---|
| pool as read | latest | rows | parts: for each idea_id the row with the highest N | latest state (decisions.toml) |
| next idea_id | next_id | text | "I" and four digits (more after I9999), 1 + the highest id number | idea_id |
| word set | word_set | set | mechanism in lower case, every run of letters and digits | - |
| look-alike | look_alike | 0 to 1 | shared words / all words of the two sets, against the newest row of each idea. Over or at the look_alike setting: the idea with the highest share is named, the lowest id on a tie | Jaccard 0.6 (decisions.toml) |
| ideas in pool | latest | count | number of idea_id after the write | receipt number |
A link: one that starts with "/" must be a path that exists; digits, a dot and digits (N) must be an entry of the plans file; "D" and digits must be a whole value of the id column of the decisions file; anything else is refused.
A plan entry N (ruling 3, decisions.toml) is a line of one of two forms, N matched whole (21.10 does not find 21.100):
- a heading: one or more "#", spaces, N, then a space ("### 21.100 MONDAY PRICES");
- a dated line: N at the start of the line, then " (20" ("21.241 (2026-12-10T15:23Z").
Any other line that starts with a number is prose ("0.79 / 0.89).") and is not an entry.
### 6.4 Processes, threads and limits
One process, no threads, no child. Seal runs it and holds its run limit.
### 6.5 Errors, refusals and exit codes
| situation | what the tool does | exit code | logged where |
|---|---|---|---|
| done, or check PASS | | 0 | receipt (add, status) |
| check FAIL | prints each finding, then FAIL | 1 | stdout |
| a refusal (5.4), settings or the pool folder missing | one line, nothing written | 2 | stderr |
| a file unreadable, a write failed, part_N taken by another add at the same moment | one line, "FAILED: " and why (for a taken part: run it again) | 3 | stderr |
Under seal, seal itself ends with 3 when the tool ends with 2 (strategy_receipt run_seal).
### 6.6 Speed and memory design
All parts are read once per call, in one read of the whole list (pq.ParquetDataset of the sorted paths, named columns), row k being part k. The plans or the decisions file is read once, and only when the link has that form. No cache at this size (Design Speed budget). Only check reads the ledger.
### 6.7 Same output every time
Parts sorted by N as a number, show sorted by idea_id. The only clock value is written_at, with the receipt's and stamp's own times.
### 6.8 Extension
The folders, the files and the look-alike line are settings. A new status or card field is a code change and a new edition.

## 7. Interfaces
### 7.1 The one command
Word for word as answers.toml:
```
python3 -B src/idea_pool.py {init | add --card CARD.toml | status --id ID --status S --step N --result-link L | show [--id ID] | check} [--settings DIR]   (DIR holds settings.parquet and is settings/ in the tool home when not given. add and status run under strategy_receipt seal, design 6, outside it they are refused. Exit 0 done or check PASS, 1 check FAIL, 2 refused and nothing written, 3 failed. Under seal, seal itself ends with 3 when the tool ends with 2)
```
| subcommand | does | arguments | writes | exit codes |
|---|---|---|---|---|
| init | makes the two folders | - | pool_dir, ledger_dir | 0 / 2 / 3 |
| add | one new idea | --card, required | one part, one stamp, the receipt | 0 / 2 / 3 |
| status | a new state of one idea | all four required | one part, one stamp, the receipt | 0 / 2 / 3 |
| show | prints the pool, or one idea | --id | nothing | 0 / 2 / 3 |
| check | one writer, nothing changed, no gap | - | nothing | 0 / 1 / 2 / 3 |
check passes when every part's latest stamp names a program file idea_pool.py and the fingerprint the part has now, pool_dir holds nothing but parts, every stamped part is still there, and part numbers and idea ids each run from 1 with no gap (Design 5). An empty pool passes with 0 ideas. Its last line is "PASS: I ideas, P parts, F faults" (or FAIL).
With no --settings the tool uses settings/settings.parquet of its home, so add and status then write to the lab's real pool: a trial gives its own --settings.
### 7.2 Files and APIs other tools read
part_N.parquet with the columns of answers.toml output_row. A change of columns is a new edition.
### 7.3 TOOL.json
N/A: the keeper's tool card is made at B8.

## 8. Implementation
### 8.1 Language, runtime and packages
| item | version | pinned where | licence |
|---|---|---|---|
| Python | the lab env (tomllib is in its standard library) | testlab/.venv | PSF |
| pyarrow | 25.0.0 (look-up, libraries) | lab env | Apache 2.0 |
### 8.2 Code rules
docs/CODING.md and R13: every open in a with, no bare except, small functions, no typed machine path. R15: named columns, no read inside a loop.
### 8.3 Shared code and copies (H1-H3, H17, 0d)
None copied. The two modules are imported from the paths in settings (provenance_path, receipt_lib). B4 imports: argparse, datetime, hashlib, importlib, io, os, re, sys, time, tomllib, pathlib, pyarrow, pyarrow.parquet and those two.

## 9. Where everything is placed
### 9.1 The home (dev tree: testlab/tools/idea_pool)
```
idea_pool/  ASK.md SCOPE.md ARCHITECTURE.md answers.toml decisions.toml
  src/idea_pool.py
  settings/settings.parquet   (placed by the lab owner, section 10)
  tests/                      (the tester's: conftest.py, test_idea_pool.py, test_extra_lines.py)
  receipts/receipts.parquet   (the keeper's)
```
### 9.2 Outside the home
| what | where |
|---|---|
| the pool | pool_dir, first edition ${DATA_DRIVE}/LAB_DATA/ONE_PLACE/PROCESS_V1/IDEA_POOL (Design 1) |
| the stamps | ledger_dir, a folder beside it, never inside (check allows only parts in the pool) |
| receipts | the run folder of strategy_receipt seal |

## 10. Settings
settings/settings.parquet, one row. A missing key is refused, exit 2.
| key | meaning | example | required |
|---|---|---|---|
| pool_dir | the pool folder | ${DATA_DRIVE}/LAB_DATA/ONE_PLACE/PROCESS_V1/IDEA_POOL | yes |
| ledger_dir | the stamps folder | ${DATA_DRIVE}/LAB_DATA/ONE_PLACE/PROCESS_V1/IDEA_POOL_LEDGER | yes |
| plans_file | plan entries | ${DATA_DRIVE}/LAB_DATA/ONE_PLACE/plans/PLAN.md | yes |
| decisions_file | decision ids | ${HOME_DIR}/volat_lab/SEATS/STRATEGY/DECISIONS_STRATEGY.tsv | yes |
| provenance_path | the stamp module | ${HOME_DIR}/volat_release/TestLab/provenance/PROVENANCE_V1_0/src/provenance.py | yes |
| receipt_lib | the receipt module, the released edition (ruling 3) | ${HOME_DIR}/volat_release/TestLab/strategy_receipt/STRATEGY_RECEIPT_V1_0/src/strategy_receipt.py | yes |
| look_alike | the Jaccard line, float64 | 0.6 | yes |

## 11. Running it on the Mac
### 11.1 Runner job
N/A: one short command by hand or by the step keeper, under strategy_receipt seal for add and status.
### 11.2 Live services (if any)
N/A: no service.

## 12. Tests (written first; small, planted, seconds; run by `units`)
### 12.1 Unit tests per layer
| layer | test file | planted data | checks | runs in |
|---|---|---|---|---|
| all | tests/test_idea_pool.py, tests/test_extra_lines.py | cards, a pool in tmp_path, and the real plans and decisions files for test_real_ | F1 to F10: 172 passed, every line of src/idea_pool.py run (337 of 337), 60 of 60 planted faults caught: proven at T3, receipt receipts/receipts.parquet | k test |
### 12.2 Proof of meaning
Example 1 with ruling 1's values: the plan entry and decision it names are read in the real files (R9). Random add and status commands against a plain dict model, equal after every one (look-up, proof row).
### 12.3 Guards (each contract of section 6 as a test)
| guard | proves | how |
|---|---|---|
| refusal writes nothing | every row of 5.4 | file lists of pool and ledger before and after |
| append-only | no part is rewritten | bytes before and after |
| paths | no typed machine path | keeper level 1 |
| type check | zero errors | pyright, keeper level 1 |
### 12.4 Change and refactor gate
N/A: first edition.
### 12.5 Performance
One add timed against N1 in test_speed.

## 13. Release and install (H20-H22, the seven steps of H21)
| step | command | where | proof |
|---|---|---|---|
| 1 to 7 | the keeper's B7, T3, X1, B8 and release steps | testlab | keeper receipts |
Rollback: use the edition before. The pool's parts are never touched by a release.

## 14. Operations
### 14.1 Watching it
check, by Nitpick or the lab owner. No heartbeat: not a service.
### 14.2 Failure modes
| failure | how it is seen | what happens | what to do |
|---|---|---|---|
| settings or drive missing | exit 2 | nothing written | place the settings, mount the drive |
| stopped between the part and its stamp, or the part not written whole (exit 3) | check FAIL, "part_N.parquet has no stamp" (3 when the part cannot be read) | the part is there | tell the lab owner |
| seal says the step is not a step of steps.parquet (the X1 trial, at steps 1 and 9 of the released library) | seal exits 2 | the tool is not run, nothing written | TESTLAB adds the step to the library's step list |
| seal refuses after the tool ended with 0 (a step list missing a field) | seal exits 2 | the part is in the pool with no receipt | tell the lab owner |
| a file written by hand in the pool | check FAIL | named | tell the lab owner |
### 14.3 Runbook
The command of 7.1. Nothing to restart.

## 15. Safety
Never deletes or rewrites a part. Writes only pool_dir, ledger_dir and the seal's staging folder. Reads no secret and no market data.

## 16. Documents of the tool
| file | holds |
|---|---|
| ASK.md | the request, the design and the rulings |
| SCOPE.md | what it is and is not |
| ARCHITECTURE.md | this file |
| answers.toml, decisions.toml | the contract and the source of each decision |

## 17. Decisions (one row per decision; the reasoning kept)
Every value and its source is in decisions.toml. The choices of structure:
| id | decision | options considered | why this one (trade-off) | consequence | source |
|---|---|---|---|---|---|
| D1 | one row per part, newest N wins | one table rewritten, or parts | old rows are never rewritten | hundreds of small files | Design 4, meaning 2 |
| D2 | the ledger is beside the pool | inside, or beside | check says no other file in the folder | two folders | Design 5, answers.toml |
| D3 | the receipt is staged before the part is written | before, or after | seal drops the receipt when the tool fails | no receipt for a row that was never written | strategy_receipt run_seal |
| D4 | a race on part_N ends with exit 3 | try again, or stop | the refusals must be judged against the new pool | the caller runs it again | Design 4 exclusive create |

## 18. Words used (one definition each)
| word | means |
|---|---|
| pool | the folder of parts, read as the newest row of each idea |
| part | one parquet file holding one row: one idea at one write |
| card | the TOML form a person fills in for one idea |
| result | status SHOWN, NOT SHOWN or CANNOT TELL |
| stamp | a PROVENANCE_V1_0 ledger row: this file was made by this program |
| seal | strategy_receipt's command that runs a step tool and keeps its receipt |

## 19. Risks, open questions, what to revisit
| item | kind | when it is decided | who |
|---|---|---|---|
| settings/settings.parquet (R13 keeps the paths out of the code): placed by TESTLAB before B7; tests make their own planted settings folder (ruling 3) | closed | placed 2026-12-10 | TESTLAB |
| the released strategy_receipt refused steps 1 and 9 in the X1 trial, so add and status cannot run under its seal until its steps.parquet lists steps 1 and 2 | risk | before the first real add | TESTLAB |
| a hidden file macOS puts in the pool folder would make check FAIL, as the design says "no other file" | risk | at the first real init | TESTLAB |
| same_as naming an idea with no result yet needs no what_is_new (Design 3 refuses only one with a result) | revisit | after first use | STRATEGY |

## 20. Release checklist (ticked with evidence before step 5 of section 13)
- [ ] Every section filled or N/A with its reason; every fact with its source
- [ ] Every functional and non-functional requirement has a test that passed (job numbers): F1 to F10, N1 and N5 yes (T3); N2 and N3 not measured
- [ ] Guards of 12.3 all pass; mutants all caught
- [ ] Proof of meaning: the independent answer and the rebuild of a known real result EQUAL
- [ ] Performance measured on the full workload within section 3.2 (job number)
- [ ] Tests from the install with the dev tree and GitHub forbidden: check, units, one real run, ISOLATION OK
- [ ] Docs of section 16 up to date in this edition; the agent card set passed a blind agent
- [ ] 2 reviews answered point by point
- [ ] RUN_PROOF.md and BASELINE.tsv written; the same RELEASE sha16 in home, install and GitHub
