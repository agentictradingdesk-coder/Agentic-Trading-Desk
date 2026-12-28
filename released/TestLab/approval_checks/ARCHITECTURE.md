# ARCHITECTURE: approval_checks V0.1 (BUILDER, 2026-12-11; status: built, registered at B8)

Sources: ASK.md (request, design, lab owner rulings 1 to 6: testlab/rulings/approval_checks_1.md to approval_checks_6.md),
answers.toml (B5), decisions.toml, SCOPE.md, the B3 rows, the sources of onefmt_open.py, of its store reader lab3/days.py
and of PROVENANCE_V1_0.

Command (answers.toml command, word for word):
python3 -B src/approval_checks.py CHECK --out OUT [--table TABLE] [--picks T --rule RULE --bases BASES] [--settings DIR]   (CHECK is later, clocks, late or cliff; later takes --picks, --rule and --bases, the other three take --table; OUT is made when not there; DIR is settings/ in the tool home when not given. Exit: 0 PASS, 1 FAIL or CANNOT TELL, 2 a refused call, 3 a fault)

Files of src/: src/approval_checks.py (entry, settings, the three table checks, the writers), src/later.py (the check later),
src/approval_parts.py (what these two share: the settings' type, a line, an outcome, the table reader and its refusals),
src/child/sitecustomize.py, src/child/cut_reader.py and src/child/control_rule.py (what runs inside a rule's own process).

## 1. Identity
| field | value |
|---|---|
| tool | approval_checks (testlab/tools/approval_checks) |
| version | V0.1 |
| area | TestLab, the idea-to-strategy process (a gate of the keeper) |
| owner seat | BUILDER (build); lab owner TESTLAB (design, settings, rulings); requester STRATEGY |
| reviewers | the keeper's B6 reviewer; the TESTER at T1 to T3; the judge at J1 |
| status | built; T3 and V1 ticked 2026-12-11T10:40Z and 10:48Z (.keeper/state.json). The T3 run behind it, .keeper/t3_outside.json of 10:39:40Z: 582 tests passed, every line of src/ run, 60 planted faults, 59 caught, 1 left and named (later.x_run_control__mutmut_3) |
| asked by | STRATEGY, through the lab owner, 11 Dec 2026 (ASK.md, Requester) |
| related | step_recount (same form of settings, receipt and last line); onefmt_open.py (the reader a rule reads through); PROVENANCE_V1_0 (the stamp) |

## 2. Purpose and scope
### 2.1 The question it answers
May this rule be approved: does it use nothing from later, pay the same at other seconds, still pay when bought late, and stand on no cliff at its cuts. One FAIL or one CANNOT TELL means no.
### 2.2 What it does NOT do
| expected | done by |
|---|---|
| choose a rule or a limit | the rule's seat; the lab owner, in the settings |
| find the moments, make a reading, work out r | the run whose table is read |
| write a result page | the run |
| recount the bars of steps 5 and 6 | step_recount |
### 2.3 Users and how they use it
| user | how | what they read |
|---|---|---|
| the keeper | one call a check, at steps 5 and 9 (a concept), 6 and 14 (a strategy) | the exit code and the last line |
| Scout, Nitpick | the same command, before they hand in | the printed lines, OUT/approval_CHECK_K.parquet |
### 2.4 Done means
ASK.md, Accepted when: An older base, made with hindsight (size_rank) FAILS later and the honest picks pass it; every pass line is met exactly at its limit, just under and just over, as the rulings say; the three examples come out as written. Proven at T3, receipt .keeper/t3_outside.json (test_real_c17_*, test_known_c7_*, test_known_c2_*, test_planted_c2_*).

## 3. Requirements
### 3.1 Functional
| id | the tool must | test |
|---|---|---|
| F1 | clocks: the lines a first half, a second half, b, c; the two means printed | tester, T2 |
| F2 | clocks, concept form (a column third): the lines third first half and third second half, in place of those of F1 | tester, T2 |
| F3 | late: the two halves at 3, 9, 30 and 60 s, and 60 s share | tester, T2 |
| F4 | cliff: for each cut the two halves and the share at step -1 and at step 1 | tester, T2 |
| F5 | later: run the rule again for each sampled moment on cut data, compare every column; the line same | tester, T2 |
| F6 | later: the lines hindsight, not live, outside files | tester, T2 |
| F7 | later: the control first; a control that gets a later value is a fault, exit 3, never a PASS | tester, T2 |
| F8 | CANNOT TELL in each case of answers.toml output_row, and which of FAIL and CANNOT TELL is said first | tester, T2 |
| F9 | refuse the call (exit 2, reason on stderr, nothing written) in each case of answers.toml input | tester, T2 |
| F10 | write OUT/approval_CHECK_K.parquet by exclusive create, K the next free number, then one stamp | tester, T2 |
| F11 | change no input | tester, T2 |
| F12 | run on the real sample (test_real_ tests) | tester, T2 |
| F13 | later (ruling 5): fail the line outside files for a way to read files that cannot be seen, and print "outside files: cannot be seen: NAME" | tester, T3: test_extra_unseen_*, test_extra_a_file_outside_however_it_is_opened |
The tests of C1 to C18 (answers.toml, claims) carry their claim's number in their name.
### 3.2 Non-functional
| id | need | target | measured by |
|---|---|---|---|
| N1 | speed | clocks, late, cliff under 2 s; later under 10 minutes for 300 moments, four children at a time (ASK.md, Speed budget) | test_speed_c18_* |
| N2 | memory peak | one run's table, or the base tables of one check, held once | N/A: no job |
| N3 | disk written per run | one small table and one stamp in OUT; the cut copies of at most CHILDREN moments at a time, in a temporary folder, removed | the test's folder |
| N4 | cores | CHILDREN (4) for later, 1 for the rest | the settings |
| N5 | same output every time | the same lines and rows on a second run (a rule that gives the same answers) | tester, T2 |
| N6 | availability | N/A: not a live service | - |
| N7 | other | N/A: no screen | - |
### 3.3 Constraints
The lab's Python (testlab/.venv, python3 -B) with pyarrow; no network; the keeper's sandbox; inputs read in place; sealed key folders never opened; no day from 1 June 2026 on.
### 3.4 Owner laws that apply
ASK.md "Rules that apply": R1 R2 R3 R4 R5 R6 R7 R9 R10 R11 R12 R13 R14 R15 (testlab/keeper/RULES.md). Parquet in, parquet out. r is read as stored (ASK.md, Never recompute). No idea's, coin's or reading's name in the code, every limit in the settings (ASK.md, Generic).

## 4. Context
```
 settings DIR                             --+
 TABLE (clocks, late, cliff)              --+-->  [ approval_checks ]  -->  printed lines, exit code  -->  the keeper, Scout, Nitpick
 T, RULE, BASES (later)                   --+        |          ^       -->  OUT/approval_CHECK_K.parquet + stamp
                                                     v          |
                              one child a moment: RULE, the cut copies, the cut reader (later only)
```
| neighbour | direction | what passes | contract | owner seat |
|---|---|---|---|---|
| the run's tables | in | trades or moments with r, readings, picks | answers.toml input (2) to (5) | the run |
| RULE | call, one child process a moment | RULE --coin C --t T --bases DIR2 --out F; F is one row | answers.toml input (5) | the run |
| onefmt_open.py (${DATA_DRIVE}/LAB_DATA/ONE_PLACE/CANDIDATES_ONEFMT_20261210) | read through, inside the child | the reader's calls, cut | section 6.3 | lab owner |
| settings.parquet | in | limits and the two paths | answers.toml input (1) | lab owner |
| PROVENANCE_V1_0 (${HOME_DIR}/volat_release/TestLab/provenance/PROVENANCE_V1_0) | call | write_new(table, path), stamp(ledger, output, program, version, run_id, inputs) | its LEDGER_SCHEMA | lab owner |

## 5. Data
### 5.1 Inputs
| input | setting key | path | format | size | checked how before start | rebuild if missing |
|---|---|---|---|---|---|---|
| settings | --settings DIR | DIR/settings.parquet (key, value) | parquet | KB | all keys of section 10 there, each read as its type; the two paths there; else exit 2 | the lab owner |
| clocks table | --table | clock, coin, t, day, r, oldest_reading_s, oldest_reading, perhaps third | parquet | KB to MB | columns, listed clocks and thirds, unique keys, days; else exit 2 | the run |
| late table | --table | delay, coin, t, day, r | parquet | KB to MB | the same | the run |
| cliff table | --table | cut, step, coin, t, day, r | parquet | KB to MB | the same | the run |
| picks | --picks | coin, t, picked, any reading and rank columns | parquet | KB | columns, picked is bool, unique keys, days; else exit 2 | the run |
| bases | --bases | every .parquet file of the folder; known_t or else t, perhaps live | parquet | MB | a folder; each table has known_t or t; days; else exit 2 | the run |
| rule | --rule | one Python program | .py | KB | a file; else exit 2 | the run |
Real sample (set at B5): PICKS.parquet and OLD_BASE.parquet; their schemas are kept in receipts/real_sample_schema.parquet.
### 5.2 Outputs
| output | where | format | fields | who reads it |
|---|---|---|---|---|
| receipt | OUT/approval_CHECK_K.parquet (such as approval_clocks_1.parquet) | parquet | check string, line string, value float64, limit float64, result string | the keeper, Scout, Nitpick |
| stamp | OUT/provenance/ | PROVENANCE_V1_0 ledger file | its LEDGER_SCHEMA; inputs = the tables, the rule and the settings read; run_id = "CHECK K, S s", S the seconds of the run | a trace |
| lines | stdout (a refused call and a fault: stderr) | text for a person | answers.toml output_row | every user |
### 5.3 Time
t is the decision, unix seconds UTC; day is the calendar day as stored. The first half is the days up to and with HALF_DAY, the second the days after it. A table that holds a t at or after 1 June 2026 00:00:00 UTC, or a day from 2026-06-01 on, is refused; that one date is the lab's fixed law and stands in the code.
How looking ahead is made impossible in later, for a moment t: a base row reaches the rule only when its known_t (else t) is strictly before t, and a row with an empty one never does; a reader value reaches it only when its stamp is at or before t. The store's step k of a day is stamped day start + k x step (lab3/days.py, at). The control (6.2) tries the cut at each run before any moment is judged.
### 5.4 Empty values and refusals
| case | word shown / written | never |
|---|---|---|
| a clock, delay, step, third or half with no row; an empty r; a reading too old or with no age; unlike moments or row counts | CANNOT TELL (what is missing), every value null | a mean of what is left, PASS |
| clock 0, delay 0 or step 0 pays nothing or less | the share line FAIL, value null | a share of a loss |
| no picked or no refused row; the rule gives no answer | CANNOT TELL | PASS on fewer moments |
| both sides of a compared column empty (null or not a number) | the same | a difference |
| one side empty | a difference | the same |
| a column of T that F does not give | named as not compared | passed over in silence |

## 6. Design
### 6.1 Layers
| layer | holds | input | output | contract |
|---|---|---|---|---|
| L1 settings | the settings loader | DIR | limits, the two paths, the provenance module | the only place a limit or a machine path comes from; refuses (exit 2) before any output |
| L2 readers | one a table: columns, listed values, unique keys, days (load_columns, check_days and check_keys of approval_parts.py) | paths | plain rows | read only; refuses (exit 2) |
| L3 checks | clocks, late, cliff (approval_checks.py), later (later.py) | rows, limits | an Outcome: the lines, the extra printed words, why it cannot be told | no write in OUT; one definition a quantity (6.3) |
| L4 writers | printed lines, receipt, stamp | an Outcome | text, parquet | exclusive create |
| L5 entry | parse the call, run one check, the exit code | argv | 0, 1, 2, 3 | the one command |
| child | sitecustomize.py, cut_reader.py, control_rule.py | the environment | the cut reader, the list of files opened | runs in the rule's process only; imported by no other layer |
### 6.2 Components
```
src/approval_checks.py
  entry -> settings -> the reader of the check's table -> clocks | late | cliff -> receipt, stamp -> lines
                    -> later.py:
     1 names    hindsight columns of T and the bases; base rows with live false
     2 sample   every picked row, as many refused (random.Random(SEED) over them in order of coin, t)
     3 control  control_rule.py as if it were the rule: a value after its cut -> fault, exit 3
     4 moments  CHILDREN at a time, each:
          DIR2 = a new temporary folder, each base table with only the rows known before t
          child: RULE --coin C --t T --bases DIR2 --out F
             environment: LAB_CUT_S = t; src/child first in PYTHONPATH; LAB_READER_PATH; LAB_OPENED_LIST, the list file;
                LAB_RULE_FOLDER, the folder of RULE; TMPDIR and the working folder = the moment's own folder
             sitecustomize.py, which Python runs before RULE, puts in place
                - the name onefmt_open: any import of it, wherever RULE points its path, gives cut_reader.py
                - the audit hook (sys.addaudithook): each file opened and each program started goes in the list file
                - the openers of pyarrow and duckdb, wrapped: their native opens do not reach the hook, so each path
                  they are given is listed
                - ruling 5: the imports that cannot be seen are listed, arrow's file systems refused (6.3)
          compare F with T's row; remove the folder
     5 lines    same, hindsight, not live, outside files
```
A child whose list file does not begin with the mark that sitecustomize.py writes had no cut and no hook: that is a fault (exit 3), never an answer.
The control: control_rule.py runs through the very same path as a rule. (a) A planted base table with rows just before, at and after its cut: only the one before may be seen. (b) Through the cut reader, at the first sampled moment, for the reader's own first coin (the moment's coin, when the reader names none): price bins, minute closes and the first clock reading of the day (at most 20 readings tried); nothing stamped after the cut may be seen. cut_reader.py counts the values it withheld. When none was withheld there, the control runs once more at noon of the reader's own first open day; when again none, or the reader names no such day, the reader's cut is not shown to hold, and same is CANNOT TELL.
### 6.3 The quantity register
| quantity | defined in | unit | inputs | source |
|---|---|---|---|---|
| a mean of a clock, delay or step | one function | costs a trade after the fee | r of its rows, all days or one half | ASK.md, Steps 4 to 6 |
| the mean of the 11; of the 12 | clocks | costs | the mean of the clocks' means | ruling 1; ASK.md, Steps 4 |
| b | clocks | clocks | of the 11, those whose mean over all rows is above 0 | ruling 1 |
| c, 60 s share, CUT STEP share | one function | a share | a mean over that of clock 0, delay 0, step 0; at the limit counts, within 1e-9 | ASK.md, Meanings decided 2 and 3; ruling 3 |
| third, a half | clocks | costs | over the 12 clocks, mean of third 3 less that of third 1 | ASK.md, Steps 4; ruling 3 |
| one step away | cliff | rows | the step's row count differs from step 0's N by CLIFF_STEP x N, give or take one row; one step more, the other fewer | ASK.md, Steps 6; ruling 3 |
| the same | later | yes or no | every column of F against T's: numbers within 1e-9, else equal, or both empty | ASK.md, Steps 1 |
| above zero | one function | - | more than 0 | ASK.md, Meanings decided 1 |
What the cut reader does with each call of onefmt_open.py:
| call | handed on |
|---|---|
| read, text, band, candidate | the real array; steps stamped after the cut emptied (not a number, no word, the store's own absent value); an array that is not one day of even steps, or whose step is not the one the store names: cannot be cut |
| at | the same, in each of its arrays |
| price_bins | only bins whose end te is at or before the cut |
| minute_close | minutes that end after the cut emptied |
| hl_minutes, slim | only rows stamped at or before the cut, by the column t (slim), else as_of_utc (hl_minutes), each the minute's end; neither there: as the next row |
| pct, words, liqmap, liqmap_steps, and any call or name not in this table | cannot be cut: the child is told so and the check is CANNOT TELL, naming the call |
| step, kind, codes, COINS, OPEN_COINS, PARTS, FIRST, LAST, Refused | as they are: no reading's value |
pct is a whole day's table, words a file's path, and the two liqmap calls a map made after the fact by the reader's own words; none has a stamp that says when it was known.
Files a rule opens:
| file | taken as |
|---|---|
| DIR2, F | allowed |
| Python's own installation and the system's (time zones, libraries), RULE and the .py modules beside it | allowed: the program, not its data |
| any file while a call of the cut reader runs | allowed: the reader at work |
| a file of the reader's folders opened by the rule itself, past the cut reader | CANNOT TELL: a reader call that cannot be cut |
| any other file, T among them, and one that is not there; a program the rule starts | an outside file: FAIL, named |
| an import of polars, duckdb, ctypes, cffi or subprocess asked for by a program in RULE's folder (a library's own import is let be) | cannot be seen: FAIL, named; the import itself goes on (ruling 5) |
| pyarrow.fs, any name ending in FileSystem, used by RULE, or a file system it hands to a wrapped arrow reader | cannot be seen: FAIL, named, and the use is refused (ruling 5) |
This is no wall against an ill-meaning program; it finds the careless one (ruling 5).
### 6.4 Processes, threads and limits
One parent. Only later starts children: CHILDREN at a time, through subprocess from a small thread pool; each runs one moment. A child is stopped after 600 s, the speed budget of the whole check, and counts as a rule that gives no answer. A fault stops the pool: the running children end, no new one starts. Temporary folders go with their moment.
### 6.5 Errors, refusals and exit codes
| situation | what the tool does | exit code / word | logged where |
|---|---|---|---|
| every line passes | prints, writes | 0, PASS | the receipt |
| a line fails | prints, writes | 1, FAIL (the lines) | the receipt |
| it cannot be told | prints, writes | 1, CANNOT TELL (why) | the receipt |
| a FAIL and a CANNOT TELL | CANNOT TELL; in later the FAIL | 1 | the receipt |
| a refused call, and arguments argparse refuses | reason on stderr, writes nothing | 2 | stderr |
| the control gets a later value; a child ran without its cut; OUT cannot be written; the stamp fails; anything else | reason on stderr; a receipt of this run whose stamp failed is taken away | 3 | stderr |
### 6.6 Speed and memory design
Only the named columns of a table are read. In later each base table is read once and filtered in memory for each moment; the child's own start and the reader's import are most of its time. No cache.
### 6.7 Same output every time
The sample by seed over sorted rows, results put back in the order of the sample, names sorted, no wall clock in the receipt; K by exclusive create.
### 6.8 Extension
A new limit is a settings row. A new call of the reader is one row of the table in 6.3 and its test; until then it is CANNOT TELL, never a silent pass. A new check is one function that gives an Outcome.

## 7. Interfaces
### 7.1 The one command
| subcommand | does | arguments | writes | exit codes |
|---|---|---|---|---|
| clocks, late, cliff | one check of one table | --table TABLE, --out OUT, --settings DIR | the receipt and stamp | 0 / 1 / 2 / 3 |
| later | the rule run again on cut data | --picks T, --rule RULE, --bases BASES, --out OUT, --settings DIR | the receipt and stamp | 0 / 1 / 2 / 3 |
### 7.2 Files and APIs other tools read
OUT/approval_CHECK_K.parquet, the exit code and the last printed line (answers.toml output_row is their contract). A changed column or word is a new edition, said to the keeper's seat by inbox.
### 7.3 TOOL.json
N/A: a test lab tool; the keeper's card holds the command.

## 8. Implementation
### 8.1 Language, runtime and packages
| item | version | pinned where | licence |
|---|---|---|---|
| Python | the lab's (testlab/.venv), run with -B; the children by the same one | the keeper | PSF |
| pyarrow | 25.0.0, as installed in testlab/.venv | the keeper's venv | Apache 2.0 |
| standard library | subprocess, sys.addaudithook, importlib, tempfile, random, concurrent.futures, argparse and the like | - | PSF |
### 8.2 Code rules
RULES.md R13: no machine path in code, a with for every open, no bare except, small functions, docstrings with inputs, outputs, refusals; ruff and pyright clean. Fixed numbers in src, all from the ask or its rulings: the clocks, delays, steps and thirds, the 1e-9, the one row, the first refused day, and the 600 s of 6.4. Three more are the builder's and change no result word of a table check: the noon and the 20 tries of the control (6.2), and the five names a printed list shows before "and N more".
### 8.3 Shared code and copies
| what | source | role |
|---|---|---|
| provenance (write_new, stamp) | PROVENANCE_V1_0/src/provenance.py, from the settings | imported, not copied |
| the one format reader | onefmt_open.py, from the settings | loaded inside a child by cut_reader.py, not copied |

## 9. Where everything is placed
### 9.1 The home (testlab/tools/approval_checks)
```
approval_checks/
  ASK.md SCOPE.md ARCHITECTURE.md answers.toml decisions.toml
  src/approval_checks.py approval_parts.py later.py
  src/child/sitecustomize.py cut_reader.py control_rule.py
  settings/settings.parquet          the lab owner's
  tests/                             the tester's
  judge/                             the tester's judge on the real tables (V1)
  receipts/                          the keeper's
  scratch/                           in-between files, emptied before a run ends
```
### 9.2 Outside the home
| what | where |
|---|---|
| receipts and their stamps | OUT and OUT/provenance/ |
| cut copies, F, the list of opened files | a temporary folder a moment, removed |
| the reader's own log of opens | where onefmt_open.py writes it (its OPENLOG folder) |
| caches, live outputs, runner jobs | none |

## 10. Settings
| key (settings.parquet) | meaning | example | required |
|---|---|---|---|
| HALF_DAY | the last day of the first half | 2026-02-02 | yes |
| SEED | draws the refused rows of later | 7 | yes |
| AGE_MAX_S | the oldest a reading may be, seconds | 5 | yes |
| SHARE_CLOCKS | the least share of clock 0 | 0.6666666667 | yes |
| CLOCKS_OVER_ZERO | the fewest of the 11 above zero | 9 | yes |
| SHARE_LATE | the least share of delay 0 left at 60 s | 0.5 | yes |
| SHARE_CLIFF | the least share of step 0 | 0.6666666667 | yes |
| CLIFF_STEP | one step, as a share of the moments | 0.05 | yes |
| CHILDREN | children at a time | 4 | yes |
| READER_PATH | the one format reader, the file | ${DATA_DRIVE}/LAB_DATA/ONE_PLACE/CANDIDATES_ONEFMT_20261210/onefmt_open.py | yes |
| PROVENANCE_PATH | the folder that holds provenance.py | ${HOME_DIR}/volat_release/TestLab/provenance/PROVENANCE_V1_0/src | yes |
The names of the last two are from ruling 4. Nothing in the table is executed as text; any other key is not read.

## 11. Running it on the Mac
### 11.1 Runner job
N/A: run directly in the lab.
### 11.2 Live services
N/A: not a service.

## 12. Tests
### 12.1 Unit tests per layer
The tester's (T2): planted tables in the form of answers.toml and the real schema (receipts/real_sample_schema.parquet), planted rules and bases, and test_real_ tests on the real sample with OUT in a test folder.
### 12.2 Proof of meaning
Three methods (B3): each pass line at its limit, just under and just over; planted leaks, each of which must be caught (a base with a later row, a reader value after the cut, a file outside, the control given a later value); the real data both ways as ASK.md accepts. All three proven at T3, receipt .keeper/t3_outside.json; the two halves of the real days at V1, score 1.0 each, receipt .keeper/state.json.
### 12.3 Guards
| guard | proves | how |
|---|---|---|
| the cut | nothing later reaches a rule | the control, in every run and with a cut broken on purpose |
| paths | no machine path in src | the keeper's scan at B7 |
| generic | no limit or name in src | planted settings with other limits |
| read only | inputs unchanged | fingerprints before and after |
| never over | a receipt is never written over | two runs give K 1 and 2 |
| same output | N5 | a second run |
| mutants | the tests catch planted faults | T3: 59 of 60 caught, the one left named (section 1) |
### 12.4 Change and refactor gate
N/A: first edition.
### 12.5 Performance
Timed by the tests (N1).

## 13. Release and install
The keeper writes the tool's row in the lab's index at B8; a release is the lab owner's.

## 14. Operations
### 14.1 Watching it
The exit code and the last printed line; OUT holds every check made there.
### 14.2 Failure modes
| failure | how it is seen | what happens | what to do |
|---|---|---|---|
| a table misses a clock, a delay, a step or a half | CANNOT TELL (what) | not approved | the run makes the table whole |
| the rule reads what cannot be cut | CANNOT TELL (the call or file) | not approved | the rule reads another way, or the lab owner adds the call to 6.3 |
| the control gets a later value | exit 3 | no answer | the builder: the cut is broken |
| the store's disk is away | exit 2 | nothing written | mount it |
### 14.3 Runbook
python3 -B testlab/tools/approval_checks/src/approval_checks.py clocks --table clocks.parquet --out OUT
python3 -B testlab/tools/approval_checks/src/approval_checks.py later --picks T.parquet --rule PICK.py --bases BASES --out OUT

## 15. Safety
Writes only OUT and its own temporary folders, and deletes only what this run made. Changes no input. Opens no sealed key folder and no day from 1 June 2026 on; the reader refuses such a day too. The child's hook sees and reports, it is no prison: a rule is the lab's own program, not an enemy's (ruling 5; what is still not seen: 19).

## 16. Documents of the tool
| file | holds |
|---|---|
| ASK.md | the request, the design, the rulings |
| SCOPE.md | what it is and is not |
| ARCHITECTURE.md | this file |
| answers.toml, decisions.toml | the contract and the decisions with their sources |
README, CHANGELOG, TOOL_CARD: N/A in the test lab; the keeper's card holds them.

## 17. Decisions
| id | decision | options considered | why this one | consequence | source |
|---|---|---|---|---|---|
| D1 | the cut reader is put in place by name inside the child, not only first on the path | path alone / path and name | the reader's own page tells a user to put its folder first on the path, which would pass the cut by | a rule needs no change | ASK.md, Hazards |
| D2 | a reader call with no stamp, and a direct read of the reader's files, is CANNOT TELL | hand it on / FAIL / CANNOT TELL | a cut not really made gives a false PASS; the ask lets a rule open the reader's folders, so it is no FAIL | some real rules may come out CANNOT TELL | ruling 4 (decision 17) |
| D3 | Python, the system, RULE and the .py modules beside it are no outside files | count every open / leave the program's own out | no Python program could pass otherwise | a later value typed into the rule's own .py file is not seen | builder (engineering) |
| D4 | the control runs the same path as a rule and must withhold something | a check of its own / the same path | a control that had nothing to withhold proves nothing | one child more a run | ASK.md, Steps 2 and Hazards |
| D5 | the receipt is written before the lines are printed | after / before | a gate must not read PASS from a run that then faults | a fault prints no PASS | builder (engineering) |
| D6 | the seconds of the run go in the stamp's run_id | a second receipt / run_id | the stamp has no field for them; no other receipt is asked | one ledger row | answers.toml receipt_fields |
| D7 | what cannot be seen is not allowed: the imports and file systems of 6.3 FAIL | name the limit only / FAIL | a rule that reads a file through a native library left no trace | a rule may not use polars or duckdb at all, not even on its cut bases | ruling 5 |
| D8 | an unseen import is listed and let run, not stopped | raise / list | a rule that hides the error hides nothing, and the files duckdb opens are still named | - | builder (engineering) |
| D9 | the control asks at the first sampled moment, at noon of the first open day only when that withheld nothing | the other way round | one child less a run | - | builder (engineering) |
Every threshold, window and sort is in decisions.toml with its source.

## 18. Words used
| word | means |
|---|---|
| moment | one coin and second at which the rule decides |
| picked, refused | a moment the rule says yes to, or no |
| clock | the second in the minute at which the rule decides (0, 5 to 55); clock 0 is the minute's end |
| the 11 | the clocks 5 to 55 |
| half | the days up to and with HALF_DAY, or after it |
| base | a table a rule ranks against |
| cut | the moment after which nothing is handed on |
| control | a planted rule that asks for later values and must get none |
| cost | the unit of r: one trade's cost, after the fee, as the run stores it |
| pass line | one row of the receipt |

## 19. Risks, open questions, what to revisit
| item | kind | when it is decided | who |
|---|---|---|---|
| opens by native code (pyarrow, duckdb) do not reach the audit hook (tried at B7); the openers of 6.2 are wrapped and ruling 5 refuses the rest it names | risk | accepted (ruling 5). Still not seen: pyarrow.dataset.FileSystemDataset and any other native library; pyarrow._fs imported by the rule itself; an import by exec in a namespace with no __file__, or through a library's own helper; a path built up inside a SQL text | lab owner |
| the real cut reader is tried by a test on price_bins, minute_close and read only; at, candidate, band, text, slim and hl_minutes on planted readers | risk | when a real rule uses one | TESTER |
| whether Strategy 1's own rule programs use a reader call that cannot be cut (pct, words, liqmap): the programs were not given | question | when they are first checked | lab owner, STRATEGY |
| an oldest_reading_s below 0 (a reading from after the read): no line of the page speaks of it | question | if the lab owner rules on it | lab owner |
| a picks table with few columns proves little: same holds only what the rule gives and T holds; the rest is named as not compared | risk | accepted (answers.toml) | lab owner |

## 20. Release checklist
- [x] Every section filled or N/A with its reason; every fact with its source
- [x] Every functional requirement, and N1, has a test that passed (T3); N2 to N4 have no test of their own that the builder knows of
- [x] Guards of 12.3 pass; 59 of 60 mutants caught, the one left named
- [x] Proof of meaning: the examples, the planted leaks, the two real cases of ASK.md (T3)
- [x] Performance within section 3.2 (test_speed_c18_*, T3)
- [x] The real sample tests pass (5 of 5, T3)
- [x] Documents of section 16 up to date
- [x] Reviews: B6 ticked by the keeper's reviewer
- [x] Registered at B8 (the row is written by testlab/k check)
