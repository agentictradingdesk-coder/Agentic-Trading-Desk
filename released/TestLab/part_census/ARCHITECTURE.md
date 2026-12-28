# ARCHITECTURE: part_census V0.1 (builder, 2026-12-08; status: DRAFT)

Every fact names its source: ASK.md (the ask, the design, rulings 1 and 2), SCOPE.md, answers.toml (B5), decisions.toml, the B3 rows.

## 1. Identity
| field | value |
|---|---|
| tool | part_census (testlab/tools/part_census) |
| version | V0.1 (first edition, not released) |
| area | TestLab, for Daily_Build checks (Baker P3 Q2) |
| owner seat | builder (code), tester (tests), the keeper holds the steps |
| reviewers | the keeper's step reviewers and the tester at T3 |
| status | DRAFT |
| asked by | , 07:52Z (ASK.md, Requester and Design Request) |
| related | reads through lab3/days.py (Days purpose check, index only); markers written by built_marker_v2.py; read by Baker P3 Q2 |

## 2. Purpose and scope
### 2.1 The question it answers
For a built day D: is each part's row count and size within the spread of the same part over the built days before D (window, default 7)? One parquet row per part (ASK.md Job; SCOPE.md).
### 2.2 What it does NOT do
| not this | who does it |
|---|---|
| list the lab days or a day's folder | nobody: part names come only from BUILT_D.ok |
| read a part's values | day_recount (ASK.md Not its job) |
| rebuild, swap, move or delete a part | the build (Baker) |
| read .aside_ states | nobody, by ask |
| judge an off-spread part as wrong | Baker, P5 |
### 2.3 Users and how they use it
| user | how | what they read |
|---|---|---|
| procedure keeper, P3 Q2 | the one command, daily 09:30Z once D is built | PART_CENSUS_D.parquet, stdout counts |
| Baker | same command | the OFF_SPREAD parts by name, one line each in the morning check |
### 2.4 Done means
For the newest built day: 131 rows, every index_sha16 equal to the marker's, days_in_window 7, BASE.A1, TAIL.A1, X1.POSX, X1.VOLX as NO_FILE, every other part IN_SPREAD or OFF_SPREAD (ASK.md Accepted when). One day under 1 s, the first run with 7 days under 10 s (design Speed budget).

## 3. Requirements
### 3.1 Functional
| id | the tool must | test |
|---|---|---|
| F1 | refuse a day with no BUILT_D.ok, exact message, exit 2, nothing written | the tester's refusal test (Example 3) |
| F2 | take part names only from the marker, never list a folder | planted extra folder not in marker |
| F3 | window: walk back from D-1, at most 2 x window calendar days, take days with a marker | Example 2, 20261028 gives 6 |
| F4 | rows and bytes per part by kind (decisions.toml rows and bytes) | planted index per kind |
| F5 | status per ruling 2 point 2 order, SHA_DIFFERS first (decisions.toml) | planted halved rows, NEW_PART, GONE_PART, NO_FILE, changed index |
| F6 | write CENSUS_D.parquet once; read a stored day back only when its stored sha16s equal that day's marker now, else count it again and write a new file beside the old one, never overwriting (ruling 2 point 8) | second run reads the store; a planted rebuilt window day is counted again |
| F7 | output columns exactly the ask's Output table | schema test |
| F8 | real run on the real store for 20261206 (REAL GATE) | test_real_ tests |
| F9 | read only the build's records and its own store, write only --out and --store (ruling 2 point 10) | written files listed after a run |
### 3.2 Non-functional
| id | need | target | measured by |
|---|---|---|---|
| N1 | speed | one day under 1 s, first run 7 days under 10 s, limit 300 s | design Speed budget; keeper real run |
| N2 | memory peak | small: about 131 x 8 index JSON, read one at a time | not measured, section 19 |
| N3 | disk written | two small parquets per day | the files |
| N4 | cores | 1 | single process |
| N5 | same output every time | same rows and order on a re-run | re-run test |
| N6 | availability | N/A: not a service | - |
| N7 | parquet out, no text output file | R15, R15b | output check |
### 3.3 Constraints
testlab/.venv Python, packages limited to the B4 list: sys, importlib, json, os, datetime, argparse, numpy, pyarrow, pyarrow.parquet. No subprocess, so no receipt tool run from inside (answers.toml receipt_fields).
### 3.4 Owner laws that apply
read and write as fast as possible, read the data once, parquet only (design Speed budget). : all tools made for real cases (REAL DATA rule). Rules R1 R3 R4 R5 R6 R7 R9 R10 R11 R12 R13 R14 R15 R15b R16 (card rules).

## 4. Context
```
 BUILT_D.ok markers --+
 lab_days index.json -+--> [ part_census ] --> CENSUS_D.parquet (store) + PART_CENSUS_D.parquet --> Baker P3 Q2
 REASONS.txt ---------+         ^ lab3/days.py Days(root, check).index only
```
| neighbour | direction | what passes | contract | owner seat |
|---|---|---|---|---|
| markers folder LAYERS/notes/built | in | part names, sha16, NO_FILE line | BUILT_D.ok text format (answers.toml input) | Baker build |
| lab_days root | in | index.json per part, REASONS.txt, data file sizes | lab3 edition 3 (days.py) | LAB |
| lab3/days.py | in (loaded from --lab-code) | Days index | index(day, part) returns JSON plus _sha16 | LAB |
| census store | in and out | CENSUS_W.parquet | answers.toml output_row | this tool |
| out folder | out | PART_CENSUS_D.parquet | ask Output table | this tool |

## 5. Data
### 5.1 Inputs
| input | setting key | path | format | size | checked how | rebuild if missing |
|---|---|---|---|---|---|---|
| marker | --markers | BUILT_D.ok | text, 131 lines on 6 Dec | small | exists, else refusal | build's built_marker_v2.py |
| part index | --lab-days | day=D/PART/index.json | JSON, lab3 edition 3 | up to about 100 KB | _sha16 vs marker | the build |
| REASONS.txt | --lab-days | day=D/PART/REASONS.txt | text | small | opened by name, absent means no NO_FILE | the build |
| data files | --lab-days | names from the index, stat only | lz4 blocks | MB | os.stat by name | the build |
| stored census | --store | CENSUS_W.parquet | parquet | small | read back only if its sha16s equal W's marker now, else counted again (ruling 2 point 8) | this tool |
### 5.2 Outputs
| output | where | format | fields | who reads it |
|---|---|---|---|---|
| PART_CENSUS_D.parquet | --out | parquet | ask Output table (answers.toml output_row) | Baker |
| CENSUS_D.parquet | --store | parquet | day, part, index_sha16, kind, rows, bytes; a rebuilt day's new count goes in a new file beside the old (name: section 19) | this tool, later runs |
| stdout | console | text lines | status counts and OFF_SPREAD parts with numbers | the caller |
### 5.3 Time
No clock column. A day is YYYYMMDD text. Window days are calendar days before D, never D or later, so no look-ahead (decisions.toml window). The guard's (d0, d0+86400] edge does not apply: no time stamp is read (answers.toml input).
### 5.4 Empty values and refusals
| case | word | never |
|---|---|---|
| no marker for D | refusal text on stderr, exit 2 | a parquet |
| part in no window day | NEW_PART, spread columns null | zero spread |
| window part missing from D | GONE_PART, D's columns null | a dropped row |
| fewer window days | days_in_window says the number | a failure |
| window below 1 | refused, exit 2 | a run |

## 6. Design
### 6.1 Layers
| layer | holds | input | output | contract |
|---|---|---|---|---|
| L1 arguments | argparse of --day --window --markers --lab-days --lab-code --store --out | argv | paths and limits | no path in code (R13) |
| L2 readers | read_marker, load_days_module, part_index, has_no_file, file_bytes, read_stored_census | L1 paths | values as stored | read only, by name |
| L3 compute | rows_of_index, bytes_of_index, window_days, spread, status_of | L2 values | numbers, statuses | one definition each (6.3) |
| L4 writers | write_census, write_result | L3 | parquet files | written once, never over a stored file; only in --store and --out (ruling 2 point 10) |
| L5 entry | main | argv | exit 0 or 2 | refuses before any output |
### 6.2 Components
```
main -> window_days -> read_marker (D and each window day)
     -> census_of_day (D, and window days not in the store) -> part_index, rows_of_index, bytes_of_index, has_no_file
     -> read_stored_census -> spread -> status_of -> write_census, write_result, print summary
```
### 6.3 The quantity register
| quantity | defined in | unit | inputs |
|---|---|---|---|
| rows of a part | rows_of_index | rows | index kind BIN rows, TABLE tables rows, BAND bands shape product, readings shape or shapes product (decisions.toml) |
| bytes of a part | bytes_of_index | bytes | os.stat of each data file the index names, index.json not counted (decisions.toml) |
| window min, median, max | spread | rows, bytes | stored census of window days having the part, median the lower middle (decisions.toml) |
| status | status_of | - | SHA_DIFFERS, NO_FILE, NEW_PART, OFF_SPREAD, IN_SPREAD, GONE_PART (decisions.toml) |
| days_in_window | window_days | days | markers found |
### 6.4 Processes, threads and limits
One process, no threads. The keeper's 300 s limit is the stop (design Speed budget).
### 6.5 Errors, refusals and exit codes
| situation | what the tool does | exit code |
|---|---|---|
| no marker for D, or window below 1 | refuses, stderr text, writes nothing | 2 |
| index missing for a marker part (NotBuilt) | not caught: the run stops with the error, nothing written for D | non-zero, section 19 |
| done | both parquets, summary on stdout | 0 |
### 6.6 Speed and memory design
Each index read once; a stored day is read from parquet and not recounted while its sha16s equal its marker's (ruling 2 point 8). Data files stat only, no block opened.
### 6.7 Same output every time
Rows in D's marker order, then GONE_PART rows by part name (section 19). No wall clock in any output.
### 6.8 Extension
A new index kind is one branch in rows_of_index and bytes_of_index.

## 7. Interfaces
### 7.1 The one command
| subcommand | does | arguments | writes | exit codes |
|---|---|---|---|---|
| run (the only one) | census and verdict of D | answers.toml command | CENSUS_D.parquet, PART_CENSUS_D.parquet | 0, 2 |
check, units, read, submit: N/A, the keeper runs the tests (testlab/k test).

The card's one command, word for word (answers.toml command, D the day YYYYMMDD):
```
testlab/.venv/bin/python -B testlab/tools/part_census/src/part_census.py --day D --window 7 --markers ${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/team/LAYERS/notes/built --lab-days ${HOME_DIR}/volat_store/lab_days --lab-code ${HOME_DIR}/volat_release/Metric_Production/lab/current/tree/team/LAB3/code --store ops/baker/census/days --out ops/baker/census (ask: Input day text YYYYMMDD and window int64 default 7; design: Generic, any lab days root and markers folder given as arguments, R13; Speed budget, the census store and the result paths. --lab-code is the folder that holds the lab3 package: lab3.days is loaded from it with importlib, B4 imports sys and importlib, and only Days(root, 'check').index(day, part) is called, research row lab_tools. Every path is an argument, nothing is fixed in the code)
```
The part before " (ask:" is what is run; the bracket is the card's own note of where each argument comes from.
### 7.2 Files other tools read
PART_CENSUS_D.parquet, schema the ask's Output table; a change goes through a new keeper step.
### 7.3 TOOL.json
N/A: the lab's tools are listed by the keeper at B8 (register).

## 8. Implementation
### 8.1 Language, runtime and packages
| item | version | pinned where |
|---|---|---|
| Python | testlab/.venv | the lab env |
| numpy, pyarrow | as installed in testlab/.venv | the lab env |
### 8.2 Code rules
docs/CODING.md and the lab hook; pyright and ruff clean at B7 level 1; run with -B; docstrings name inputs, outputs, refusals.
### 8.3 Shared code and copies
| copy in the home | source | role |
|---|---|---|
| none | lab3/days.py is loaded from --lab-code, never copied | reader |

## 9. Where everything is placed
### 9.1 The home
```
testlab/tools/part_census/
  ASK.md SCOPE.md ARCHITECTURE.md answers.toml decisions.toml
  src/part_census.py      the code (B7)
  tests/                  the tester's
```
### 9.2 Outside the home
| what | where |
|---|---|
| result | --out, ops/baker/census (answers.toml command) |
| census store | --store, ops/baker/census/days |

## 10. Settings
| key | meaning | example | required |
|---|---|---|---|
| --day | D, YYYYMMDD | 20261206 | yes |
| --window | built days before D | 7 | default 7 |
| --markers | markers folder | LAYERS/notes/built | yes |
| --lab-days | lab days root | ${HOME_DIR}/volat_store/lab_days | yes |
| --lab-code | folder holding lab3 | Metric_Production/lab/current/tree/team/LAB3/code | yes |
| --store | census store | ops/baker/census/days | yes |
| --out | result folder | ops/baker/census | yes |

## 11. Running it on the Mac
### 11.1 Runner job
N/A: run by the procedure keeper as one command (answers.toml command), not a runner job.
### 11.2 Live services
N/A: not a service.

## 12. Tests
### 12.1 Unit tests per layer
Written by the tester at T2 from answers.toml; the builder does not read tests/ before B7.
### 12.2 Proof of meaning
The real 20261206 run: 131 rows, sha16 equal to the marker, the four NO_FILE parts (ASK.md Example 1).
### 12.3 Guards
| guard | how |
|---|---|
| paths | no machine path in src (R13), checked at level 1 |
| type check | pyright at B7 |
| mutants | the keeper's mutant run at T3 |
| same output | re-run test |
### 12.4 Change and refactor gate
N/A: first edition.
### 12.5 Performance
Measured by the keeper's real run at B7 and T3.

## 13. Release and install
N/A here: the keeper's B8 register step and the owner's release; the template's home_v1.py steps are not this lab's.

## 14. Operations
### 14.1 Watching it
Exit code and stdout summary in Baker's P3 Q2.
### 14.2 Failure modes
| failure | seen | what to do |
|---|---|---|
| D not built | exit 2, refusal text | run once BUILT_D.ok exists |
| index missing | error, exit non-zero | Baker investigates the build |
| stored census wrong | numbers off | Baker, never the tool deletes |
### 14.3 Runbook
The answers.toml command with --day D.

## 15. Safety
Reads only the build's own records (markers, index.json, the data files they name, by stat, REASONS.txt) and its own store; never lists a folder; writes only --store and --out (ruling 2 point 10); never deletes or overwrites; no value of any reading read (R12).

## 16. Documents of the tool
| file | holds |
|---|---|
| ASK.md | request, design, rulings 1 and 2 |
| SCOPE.md | what it is and is not |
| ARCHITECTURE.md | this file |
| answers.toml | the contract |
| decisions.toml | every decision with its source |

## 17. Decisions
| id | decision | source |
|---|---|---|
| D1 | spread is window min to max | ruling 2 point 1 |
| D2 | status order SHA_DIFFERS, NO_FILE, NEW_PART, OFF_SPREAD, IN_SPREAD; GONE_PART row | ruling 2 point 2 |
| D3 | window walk back at most 2 x window calendar days | ruling 2 point 3 |
| D4 | rebuilt days count as built, .aside_ never read | ruling 2 point 4 |
| D5 | rows by kind from the index | ruling 2 point 5 |
| D6 | bytes by stat of data files, index.json not counted | ruling 2 point 6 |
| D7 | median of an even count is the lower middle | ruling 2 point 7 |
| D8 | a stored day is read back only when its stored sha16s equal its marker now; else counted again, new file beside the old, never overwritten | ruling 2 point 8 |
| D9 | refusal text for a day with no marker, exit 2 | ruling 2 point 9 |
| D10 | reads only the build's records and its store, writes only --out and --store | ruling 2 point 10 |
All in decisions.toml, each with source 'ruling: testlab/rulings/part_census_2.md' (the lab owner, citing).

## 18. Words used
| word | means |
|---|---|
| D | the built day asked for |
| marker | BUILT_D.ok in the markers folder |
| part | a folder the marker names, with index.json |
| window | built days before D, up to --window |
| census | one day's rows and bytes per part |
| spread | window min to max of a part |

## 19. Risks, open questions, what to revisit
| item | kind | when decided | who |
|---|---|---|---|
| data file names of BIN, TABLE and BAND parts: readings are code.field.lz4 (days.py block); the others are named by lab3/bins.py and lab3/tb.py, read at B7 | question | B7 | builder |
| row order: marker order, GONE_PART rows after, by name; not stated in the ask | question | B7 judge | judge |
| a marker part with no index.json (NotBuilt): stop or a status; the ask names none | question | B7 or owner | lab owner |
| memory peak not measured | revisit | T3 | tester |
| name of the new census file for a rebuilt day (ruling 2 point 8 says beside the old, not how named) | question | B7 judge | judge |

## 20. Release checklist
- [ ] Every section filled or N/A with its reason
- [ ] Every requirement has a passing test (B7, T3)
- [ ] Guards pass, mutants caught (T3)
- [ ] Real 20261206 run matches Example 1
- [ ] Speed within section 3.2
- [ ] Registered at B8
