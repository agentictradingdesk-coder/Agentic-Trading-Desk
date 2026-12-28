# ARCHITECTURE: build_fill_step V1.0 (builder, 2026-12-10; B8 by builder, 2026-12-10; status: REGISTERED at B8, equal to the code)

Sources used: testlab/tools/build_fill_step/ASK.md (request, design, lab owner rulings 1-5), SCOPE.md, answers.toml,
decisions.toml, testlab/keeper/RULES.md, and the code src/build_fill_step.py as it stands at B8.

The code as built (B8). The command (answers.toml, word for word):
```
/Library/Frameworks/Python.framework/Versions/3.11/bin/python3 -B testlab/tools/build_fill_step/src/build_fill_step.py run D --out-root R --feed F --refill-tool T --settings S [--now UTC] [--cache-tool P] [--fill-tool P] | covers D --fu U --out-root R (DESIGN Steps inside the tool 1 and 2, D as YYYYMMDD. Every path is the caller argument, none in the code, rule R7: R the fill out root, F the recorder feed_v2 root holding sealed/day=<D>/, T the released feed_refill.sh, S its settings file, U the feed union folder. --cache-tool and --fill-tool default to the testlab src paths of cache_every_coin_zip and feed_fill_before_build named in DESIGN Reuses, tests pass stand-ins. --now stands for the clock in tests, default the UTC time of the call)
```
As built: the two defaults are made from the tool's own place (Path(__file__).parents[2] = testlab/tools/, then
cache_every_coin_zip/src/cache_every_coin_zip.py and feed_fill_before_build/src/feed_fill_before_build.py), so no absolute
path is written in the code.

Every file of src/:
| file | holds |
|---|---|
| src/build_fill_step.py | the one command: every def below (stdlib only: argparse, datetime, subprocess, sys, pathlib) |

Every def of src/build_fill_step.py:
| def | layer | does |
|---|---|---|
| day_start | L3 | D 00:00:00Z in unix seconds |
| late_edge | L3 | D+1 10:00:00Z = day_start + 86400 + 36000 |
| cap | L5 | one line: CR and LF to spaces, cut at 300 characters |
| say | L5 | prints cap(line) on stdout |
| last_line | L2 | the last non-empty stdout line of a child, '' when none |
| run_child | L2 | runs one child (a .py with sys.executable -B, else the path itself), no shell, stdin and stderr to DEVNULL, stdout captured as text, pipes closed on return; gives (exit code, last line) |
| first_line | L2 | the first line of a small text file (WAIT_D.txt, from.txt) |
| wait_or_late | L3 | WAIT FILL_WAITING exit 3 before late_edge, LATE DAY_LATE exit 4 at or after it |
| end_word | L3 | the check line to OK / SHORT exit 0, MISSING / FAILED check said exit 1, line word for word |
| cmd_run | L3 | DESIGN step 1: cache, then fill only after cache 0, then check only after fill 0 |
| covers_answer | L3 | DESIGN step 2: COVERED exit 0, or NOT COVERED with one of three reasons exit 3 |
| parse_day | L1 | refuses a day that is not a real YYYYMMDD (usage, exit 2) |
| parse_now | L1 | refuses --now not YYYY-MM-DDTHH:MM:SSZ (usage, exit 2) |
| parse_args | L1 | the run and covers subcommands and their arguments |
| main | L5 | covers, or run with --now (default the call's UTC second) |

## 1. Identity
| field | value |
|---|---|
| tool | build_fill_step (testlab/tools/build_fill_step) |
| version | V1.0 |
| area | Daily_Build |
| owner seat | builder (test lab); requester Baker |
| reviewers | the keeper's reviewer at B6, the tester at T1-T3 |
| status | REGISTERED at B8 |
| asked by | the owner: all missing data is downloaded at the end of the day, before the build (ASK.md Requester) |
| related | calls cache_every_coin_zip and feed_fill_before_build (DESIGN Reuses); read by build_day_v1 / daily_day_v10.py and Baker |

## 2. Purpose and scope
### 2.1 The question it answers
For a UTC day D: are every coin's trades zips out and is D filled and checked, as one word OK / SHORT / WAIT / LATE / MISSING / FAILED with an exit code; and is the union of D made from the filled root (`covers`).
### 2.2 What it does NOT do
Fill (feed_fill_before_build), download (cache_every_coin_zip, feed_refill), make a union or from.txt (feed day job), repair built days (old_day_part_swap), wait or loop (the hourly tick), decide a case (Baker P5). SCOPE.md "Not its job".
### 2.3 Users and how they use it
| user | how | what they read |
|---|---|---|
| build_day_v1 (daily_day_v10.py, hourly tick) | `run D ...`, `covers D ...` | exit code |
| Baker | the day's LOG.txt | the CACHE line, the end line, the B0 line |
### 2.4 Done means
The tester's tests pass: planted roots give each of the six words and both covers answers with the exact lines of answers.toml; test_real_* passes on day 20261209 (why a December day: see 12.2); the tool's own part under 1 s per call.

## 3. Requirements
### 3.1 Functional
| id | the tool must | test |
|---|---|---|
| F1 | run the cache first; cache exit 3 -> no fill, WAIT or LATE | tester's T2 tests |
| F2 | cache exit 1/2 -> FAILED cache exit n, exit 1 | T2 |
| F3 | fill exit 3 -> WAIT/LATE with WAIT_D.txt first line; other non-0 -> FAILED fill exit n | T2 |
| F4 | check line -> OK / SHORT exit 0, MISSING / FAILED exit 1, line word for word | T2 |
| F5 | LATE at or after D+1 10:00:00Z by --now | T2 |
| F6 | covers: COVERED only when from.txt first line equals R/fill_D/feed | T2 |
### 3.2 Non-functional
| id | need | target | measured by |
|---|---|---|---|
| N1 | speed | own part under 1 s per call | tests, keeper real run |
| N2 | memory peak | under 50 MB (no data loaded) | - |
| N3 | disk written | 0 MB (stdout only) | test: no file made by the tool |
| N4 | cores | 1 | - |
| N5 | same output | same lines for the same inputs and --now | T2 |
| N6 | availability | N/A: not a service | - |
| N7 | open files | child pipes closed after each call (L-258) | code review |
### 3.3 Constraints
Mac mini, launchd open-file limit 256 (L-258); Python 3.11 (answers.toml command); stdlib only.
### 3.4 Owner laws that apply
The owner, 8 Dec 2026 13:27:03Z (cmsg above): download missing data before building. Rules R3 R6 R7 R9 R12 R15 R15b R16 (DESIGN Rules that apply).

## 4. Context
```
 sealed day F, zips  -->  [cache child, fill child]  -->  [ build_fill_step ]  -->  stdout lines, exit  -->  build LOG.txt, Baker
 U/UNION_D_D.tsv, .from.txt  -->  [ build_fill_step covers ]  -->  COVERED / NOT COVERED
```
| neighbour | direction | what passes | contract | owner seat |
|---|---|---|---|---|
| cache_every_coin_zip | in | last stdout line, exit 0/3/1/2 | its answers.toml | builder |
| feed_fill_before_build | in | fill exit 0/3; check one line | its answers.toml | builder |
| U (feed_union_y26) | in | file existence, from.txt first line | DESIGN Meanings decided | lab owner |
| build_day_v1 | out | lines and exit code | answers.toml output_row | lab owner |

## 5. Data
### 5.1 Inputs
| input | setting key | path | format | size | checked how | rebuild if missing |
|---|---|---|---|---|---|---|
| child stdout, exit | --cache-tool, --fill-tool | argument paths | text | bytes | exit code | - |
| WAIT_D.txt | --out-root | R/fill_D/WAIT_D.txt | text, first line | bytes | exists | the fill writes it |
| UNION_D_D.tsv, .from.txt | --fu | U/ | text | bytes | exists, first line | feed day job |
### 5.2 Outputs
| output | where | format | fields | who reads it |
|---|---|---|---|---|
| one CACHE line and one end line, or one covers line | stdout (caller appends to LOG.txt) | text line, max 300 chars; the named exception of answers.toml (no parquet written) | answers.toml output_row | build, Baker |
### 5.3 Time
--now UTC YYYY-MM-DDTHH:MM:SSZ, default the call time. LATE when now >= D0 + 86400 + 36000 (D0 = D 00:00:00Z unix seconds). No data read, so no lookahead.
### 5.4 Empty values and refusals
| case | word | never |
|---|---|---|
| no union | NOT COVERED D: no union of D | COVERED |
| tsv without from.txt | NOT COVERED D: union of D made from the recorder alone | COVERED |
| bad argument | usage on stderr, exit 2 | a silent exit |

## 6. Design
### 6.1 Layers
| layer | holds | input | output | contract |
|---|---|---|---|---|
| L1 arguments | parse_args, parse_day, parse_now | argv | paths, D, now | no absolute path in code (R7) |
| L2 children | run_child(tool, args), last_line, first_line | paths | (exit, last stdout line) | pipes closed |
| L3 decide | day_start, late_edge, cmd_run, end_word, wait_or_late, covers_answer | child answers, now | (line, exit) | one definition each |
| L5 entry | main, say, cap | argv | printed lines, exit | every exit prints its word |
### 6.2 Components
```
main -> parse_args -> cmd_run -> run_child(cache) -> run_child(fill) -> run_child(check) -> end_word / wait_or_late
     -> covers_answer (covers subcommand, called from main)
```
### 6.3 The quantity register
| quantity | defined in | unit | inputs |
|---|---|---|---|
| late edge | late_edge(D) | unix s | D |
| end word | end_word(L) | text | check line |
| cover answer | covers_answer(U, R, D) | text | files |
### 6.4 Processes, threads and limits
Children run one after another with subprocess.run (no shell, check=False, no timeout), stdout captured as text, stdin and stderr to DEVNULL, pipes closed on return. No threads.
### 6.5 Errors, refusals and exit codes
| situation | does | exit | logged |
|---|---|---|---|
| OK, SHORT, COVERED | prints line | 0 | stdout |
| FAILED, MISSING | prints line | 1 | stdout |
| bad arguments | usage | 2 | stderr |
| WAIT, NOT COVERED | prints line | 3 | stdout |
| LATE | prints line | 4 | stdout |
### 6.6 Speed and memory design
No data loaded; two small text reads; time is the children's.
### 6.7 Same output every time
No wall clock in lines except through --now; same inputs give same lines.
### 6.8 Extension
A new end word is one branch in end_word.

## 7. Interfaces
### 7.1 The one command
| subcommand | does | arguments | writes | exit codes |
|---|---|---|---|---|
| run | cache, fill, check, word | D --out-root --feed --refill-tool --settings [--now] [--cache-tool] [--fill-tool] | nothing | 0/1/2/3/4 |
| covers | cover answer | D --fu --out-root | nothing | 0/2/3 |
### 7.2 Files and APIs other tools read
The lines of answers.toml output_row.
### 7.3 TOOL.json
N/A: test lab tool; answers.toml command is the contract.

## 8. Implementation
### 8.1 Language, runtime and packages
| item | version | pinned where |
|---|---|---|
| Python | 3.11 | answers.toml command |
| stdlib (argparse, subprocess, pathlib, datetime, sys) | 3.11 | B4 imports |
### 8.2 Code rules
docs/CODING.md; no absolute path in code: the two default child paths are made from Path(__file__).parents[2]; pyright clean (proven at B7, receipt .keeper/state.json run "level 1 pyright" 2026-12-10T14:00:04Z).
### 8.3 Shared code and copies
N/A: children called by path, nothing copied.

## 9. Where everything is placed
### 9.1 The home
testlab/tools/build_fill_step/: ASK.md SCOPE.md ARCHITECTURE.md answers.toml decisions.toml src/build_fill_step.py; the tester's tests/ (conftest.py, test_build_fill_step.py, test_real_sample_day.py, test_extra_lines.py, test_extra_survivors.py) and judge/recount_real.py; the keeper's .keeper/ and receipts/.
### 9.2 Outside the home
| what | where |
|---|---|
| run folders, caches | N/A: none written |
| children's outputs | R/fill_D/ (theirs) |

## 10. Settings
N/A: no settings file; every path is an argument (R7). S is passed through to the children.

## 11. Running it on the Mac
### 11.1 Runner job
N/A: called by the build's tick, not a runner job of its own.
### 11.2 Live services
N/A.

## 12. Tests
### 12.1 Unit tests per layer
The tester's tests/ (T2), with stand-in children via --cache-tool and --fill-tool and planted roots (DESIGN Generic).
### 12.2 Proof of meaning
ASK examples 1-3 as planted cases; every other test uses planted roots only (R12). One exception, with its reason: test_real_* reads day 20261209 read only from the recorder's sealed folder (answers.toml real_days), writes only to a temp test root. Why this does not go against R12: R12's own words in DESIGN say the build's recent days are this tool's job (the recorder's days, not research data), so its 31 May line is about research days; the request's Accepted when names a replay of 9 Dec; and the keeper's REAL GATE needs a test_real_* on the real_sample store (set at B5), and the recorder holds no day before December. If the tester or the lab owner reads R12 otherwise, it is a dispute at T2, not a change here.
### 12.3 Guards
| guard | proves | how |
|---|---|---|
| paths | no machine path beyond the two defaults | review |
| type check | zero errors | pyright |
| same output | same lines | T2 |
### 12.4 Change and refactor gate
N/A: first version.
### 12.5 Performance
Speed test (own part under 1 s with stand-in children) proven at T3, receipt .keeper/state.json run "speed" 2026-12-10T14:51:02Z (1 of 1 passed).
### 12.6 What the steps proved
- Level 1 ruff and pyright: proven at B7, receipt .keeper/state.json runs of 2026-12-10T14:00:04Z (all checks passed, 0 errors).
- test_real_* on day 20261209: proven at B7 and T3, receipt .keeper/state.json run "real sample" 2026-12-10T14:51:02Z (4 passed).
- Known answers and planted inputs: proven at T3, receipt .keeper/state.json run "level 2" 2026-12-10T14:51:02Z (38 of 38 passed).
- Random inputs and recount: proven at T3, receipt .keeper/state.json runs "level 3" and "level 4" 2026-12-10T14:51:02Z (2 of 2, 1 of 1).
- Lines of src/ run by a test: proven at T3, receipt .keeper/state.json run "lines of src/" 2026-12-10T14:51:02Z (125 statements, 100%).
- Planted faults: proven at T3, receipt .keeper/state.json run "level 5" 2026-12-10T14:51:02Z (60 planted, 3 survived, 3 named in survivor_reasons).
- Verdict on real days, both halves: proven at V1, receipt .keeper/state.json runs real_first and real_second 2026-12-10T15:24:14Z (score 1.0000 each).
- Trial by a fresh agent: proven at X1, receipt .keeper/x1_trial_20261210T152445Z.json.
- N2 memory peak and N7 open files: still open, no receipt measures them (no data loaded; pipes closed by subprocess.run).

## 13. Release and install
B8 register by the keeper (testlab/k); install of the build change by the lab owner through lab_install (DESIGN Meanings decided).

## 14. Operations
### 14.1 Watching it
Baker reads the day's LOG.txt lines.
### 14.2 Failure modes
| failure | seen | happens | do |
|---|---|---|---|
| zips not out | WAIT / LATE | no fill, no build | wait / Baker case |
| child crashes | FAILED ... exit n | no build | Baker reads the child's log |
### 14.3 Runbook
`python3 -B src/build_fill_step.py run D --out-root R --feed F --refill-tool T --settings S`; `... covers D --fu U --out-root R`.

## 15. Safety
Writes nothing; never touches F, U, marks or the cache; no secrets printed.

## 16. Documents of the tool
SCOPE.md, ARCHITECTURE.md, answers.toml, decisions.toml in the home.

## 17. Decisions
| id | decision | why | source |
|---|---|---|---|
| D1 | cache first; cache exit 3 skips the fill | fill would only wait too | ruling: testlab/rulings/build_fill_step_4.md (point 1a; DESIGN step 1a) |
| D2 | exits 0/3/4/1 | request decision table | ruling: testlab/rulings/build_fill_step_4.md (point 1b; DESIGN Meanings decided) |
| D3 | LATE at D+1 10:00:00Z | request latest hour | ruling: testlab/rulings/build_fill_step_4.md (point 1c) |
| D4 | check line carried word for word | never recompute | ruling: testlab/rulings/build_fill_step_4.md (point 1d; DESIGN step 1c) |
| D5 | covers needs from.txt naming R/fill_D/feed | UNION tsv has no feed column | ruling: testlab/rulings/build_fill_step_4.md (point 1e; DESIGN step 2) |
| D6 | test_real_* reads 20261209 read only | REAL GATE, Accepted when, R12's own words (12.2) | ruling: testlab/rulings/build_fill_step_4.md (point 1f and point 2) |
Each source in decisions.toml is 'ruling: testlab/rulings/build_fill_step_4.md' (rulings 4 and 5: the DESIGN lines are the lab owner's decisions).

## 18. Words used
| word | means |
|---|---|
| D | the UTC day YYYYMMDD being built |
| R | the fill out root |
| U | the feed union folder |
| B0 line | the check child's one line |

## 19. Risks, open questions, what to revisit
| item | kind | when | who |
|---|---|---|---|
| the feed day job writing from.txt | question | lab owner's build change | lab owner |

## 20. Release checklist
- [x] Every section filled or N/A with its reason
- [x] Every requirement has a passing test: proven at T3, receipt .keeper/state.json run "step check T3" 2026-12-10T14:51:02Z
- [x] Verdict on real days: proven at V1, receipt .keeper/state.json run "step check V1" 2026-12-10T15:24:14Z
- [ ] Registered at B8 (k check writes the row in the lab's tools index)
