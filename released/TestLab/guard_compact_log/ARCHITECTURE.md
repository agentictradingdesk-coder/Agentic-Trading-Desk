# ARCHITECTURE: guard_compact_log V1_3 (builder, 2026-12-10; status: B8, equal to the code in src/)

The command: testlab/.venv/bin/python -B testlab/tools/guard_compact_log/src/guard_open_check.py --coin <COIN> --day <YYYY-MM-DD>

The files of src/:
| file | holds |
|---|---|
| src/guard_v9g.py | the guard (V1_2 copied unchanged) with the V1_3 writer: _Proc, _PROC, _mine, _now, _store, _line, _head, _log, _hour, _logpath, _append, flush, ONE, MAX_LINE, CURRENT |
| src/guard_v8.py | byte copy of DAY_GUARD_V9G_V1_2/src/guard_v8.py (ruling 3) |
| src/ALLOWED_DAYS.parquet | byte copy of DAY_GUARD_V9G_V1_2/src/ALLOWED_DAYS.parquet, placed by the lab owner (ruling 3) |
| src/guard_open_check.py | the one command: USAGE, parse(argv), main(argv) |

The defs written for V1_3:
| def | file | does |
|---|---|---|
| _Proc | guard_v9g.py | per-process state: pid, prog, head, foot, n, seen, files, cd |
| _mine() | guard_v9g.py | the _Proc of this pid; a forked child (pid changed) gets a new one |
| _now() | guard_v9g.py | the utc text '%Y-%m-%dT%H:%M:%SZ', one clock read per line |
| _store(p) | guard_v9g.py | the store s of an opened path (ruling 2 point 3) |
| _line(o) | guard_v9g.py | compact JSON bytes with newline, why cut to fit MAX_LINE (1,000) |
| _head(P, t) | guard_v9g.py | the h line once per process; also called by _install at import |
| _log(p, coin, day, ok, reason, via) | guard_v9g.py | V1_2 values, counters, then an x line or a first-time o line |
| _hour(utc) | guard_v9g.py | YYYYMMDDTHH from the line's own t |
| _logpath(prog, t) | guard_v9g.py | LOGD/<program>_<YYYYMMDDTHH>.jsonl, program without extension |
| _append(line, t, P) | guard_v9g.py | one os.write on O_WRONLY or O_APPEND or O_CREAT, sets CURRENT |
| flush() | guard_v9g.py | the f line once per process (h first if none), returns CURRENT |
| parse(argv), main(argv) | guard_open_check.py | arguments and the one guarded open_table, exit 0 or 2 |

Every fact below cites ASK.md (the lab owner's ask, 09 Dec 2026 23:59Z), answers.toml (B5) or the V1_2 source
${HOME_DIR}/volat_release/TestLab/day_guard/DAY_GUARD_V9G_V1_2/src/guard_v9g.py (function names). Design decisions are in decisions.toml.

## 1. Identity
| field | value |
|---|---|
| tool | guard_compact_log, released as DAY_GUARD_V9G_V1_3, module name guard_v9g kept (ask: Job) |
| version | V1_3, next edition of DAY_GUARD_V9G_V1_2 |
| area | TestLab/day_guard |
| owner seat | builder (keeper crew), tester tests |
| reviewers | the keeper's independent review of each step, then the tester (T-steps) |
| status | B8 register; code in src/ passed B7, T3 and V1 (ruling 4 on the judge) |
| asked by | lab owner, 09 Dec 2026 23:59Z, priority 1 (disk) (ask: Requester) |
| related | every lab program imports guard_v9g; the sequence reader moves to it in its own next edition (ask: Not its job) |

## 2. Purpose and scope
### 2.1 The question it answers
Which coin-days did a run open, by which store and way, and was anything refused, logged in a compact form: one short line per
distinct (store, coin, day, via) a process opens, every refusal, a header and a footer, in one file per program and utc hour
(ask: Requester, Job).
### 2.2 What it does NOT do
No change to which days are allowed or to any refusal; no change to any importing program; no packing, moving or deleting of old
log files (ask: Not its job).
### 2.3 Users and how they use it
| user | how | what they read |
|---|---|---|
| every lab program reading a coin-day | `import guard_v9g` by name, as today | nothing new; refusals as V1_2 |
| audits, Tidy | read LOGD | the .jsonl lines |
| tester, keeper | src/guard_open_check.py (the one command, answers.toml command) | the printed path, exit code |
### 2.4 Done means
The ask's "Accepted when": Examples 1-4 pass; V1_2 tests/test_same_as_v1_1.py passes with V1_2 as old and this src as new; on the
Requester's real read the log is at most 10 KB, its "o" lines name exactly the distinct (store, coin, day, via) of the V1_2 log of
the same read, and every reader output equals V1_2's apart from def_hash.

## 3. Requirements
### 3.1 Functional
| id | the tool must | test (tester names them at T2) |
|---|---|---|
| F1 | write each line with one os.write on an O_APPEND or O_CREAT descriptor of LOGD/<program>_<YYYYMMDDTHH>.jsonl before the call returns, one file shared by all processes of the program in that hour (Job 1) | Example 2, Example 4 |
| F2 | a line is at most 1,000 bytes; a longer refusal reason is cut to fit (Job 1) | Example 3 with a long reason |
| F3 | compact JSON, keys in the ask's order, four kinds h, o, x, f (Job 2) | Example 1 |
| F4 | an "o" line only the first time a process opens a (store, coin, day, via) (Job 2) | Example 1 (n 7, 2 o lines) |
| F5 | an "x" line for every refused open, d "not allowed", no date anywhere in the line (Job 2, Example 3) | Example 3 |
| F6 | footer once per process at normal exit or flush(), with n, files, cd; flush() returns the current file (Job 3) | Example 1, Example 4 (no footer) |
| F7 | allowed and refused exactly as V1_2, hooks unchanged (Job 4) | test_same_as_v1_1.py |
| F8 | store s as Job point 2 defines it | Example 1 (TABLE, numbers/SIZESPEED_V0_9) |
### 3.2 Non-functional
| id | need | target | measured by |
|---|---|---|---|
| N1 | speed | a set lookup per open, one short write per new key; tests under 60 s; the real read about 15 s (ask: Speed budget) | k test run time |
| N2 | memory peak | one set of keys and two sets (files, coin-days) per process: grows only with distinct keys | code read at T3 |
| N3 | disk written | real read at most 10 KB (ask: Accepted when), against 0.69 MB for V1_2 (ask: Requester) | real read |
| N4 | cores | 1 per process, as V1_2 | - |
| N5 | same output | readers' outputs equal V1_2's apart from def_hash (ask: Accepted when) | real read compare |
| N6 | availability | N/A: a module, not a service | - |
| N7 | other | N/A: no screen | - |
### 3.3 Constraints
testlab/.venv Python with the stdlib plus numpy, pandas, pyarrow as installed (B4 list). WDBLACK holds LOGD; disk is the reason
for the ask.
### 3.4 Owner laws that apply
Raw data never touched; no file deleted; programs import guard_v9g by name (ask: Rules that apply). Rules R7, R9, R11, R12, R13, R16
(B2 rows).

## 4. Context
```
 lab program --import--> [ guard_v9g V1_3 + guard_v8 (copy) ] --append--> LOGD/<program>_<hour>.jsonl --> audits, tests
                               | judges (unchanged)
                               v
                 ${DATA_DRIVE}/LAB_DATA/ONE_PLACE/TABLE, numbers store (read as stored)
```
| neighbour | direction | what passes | contract | owner seat |
|---|---|---|---|---|
| lab programs | in | protected opens | V1_2 functions and hooks, unchanged | each program |
| TABLE, numbers store | in | read only through the guard | guard_v8 ALLOWED, ALLOWED_CD | data feed |
| LOGD | out | compact JSON lines | answers.toml output_row | audits, Tidy |

## 5. Data
### 5.1 Inputs
| input | setting key | path | format | size | checked how | rebuild if missing |
|---|---|---|---|---|---|---|
| V1_2 code and data | - | DAY_GUARD_V9G_V1_2/src/guard_v9g.py, guard_v8.py, ALLOWED_DAYS.parquet | python, parquet | 3 files | guard_v8.py and ALLOWED_DAYS.parquet byte for byte | release folder |
| guarded data | - | ${DATA_DRIVE}/LAB_DATA/ONE_PLACE/TABLE/coin=<COIN>/day=<YYYYMMDD>, numbers/<NAME>/... | parquet, as stored | per day | guard_v8 allowed list | N/A: never written |
### 5.2 Outputs
| output | where | format | fields | who reads it |
|---|---|---|---|---|
| log line | LOGD/<program>_<YYYYMMDDTHH>.jsonl, LOGD as V1_2 | JSON lines (the ask's Output, an exception to parquet out named by the ask) | h: k,t,p,r,g,prog,sha; o: k,t,p,s,c,d,v; x: k,t,p,s,c,d,v,why; f: k,t,p,n,files,cd | audits, Tidy, tests |
### 5.3 Time
t of a line is the utc text V1_2 writes, time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()) at the call. The file hour is that
text's first 13 characters with '-' removed, YYYYMMDDTHH, taken from the line itself, never from a second clock read
(decisions.toml). The guard's allowed days and day edges are guard_v8's, unchanged.
### 5.4 Empty values and refusals
| case | written | never |
|---|---|---|
| refused coin-day | "x" line, d 'not allowed', why masked as V1_2 ('<date>') and cut to fit 1,000 bytes | a date in s, d or why |
| no coin / day | c '' and d '' as V1_2 | null |
| no line written yet | flush() writes the header and footer and returns the current file | - |
| killed process | header and lines already written stay; no footer (Example 4) | a half line |

## 6. Design
### 6.1 Layers
| layer | holds | input | output | contract |
|---|---|---|---|---|
| L1 rules | src/guard_v8.py (copy, unchanged) | coin, day | allowed or refusal | byte for byte V1_2 |
| L2 guard | guard_v9g.py: hooks, _judge, guard functions (unchanged) | opens | calls _log | V1_2 except _log, flush and the writer |
| L3 writer | guard_v9g._log builds the V1_2 values, then _mine (the _Proc of this pid), _store, the per-process sets and counters, _line (compact JSON, cut to MAX_LINE 1,000 bytes), _logpath and _append (one os.write) | V1_2 values | at most one line | one os.write of the whole line, O_APPEND |
| L4 entry | src/guard_open_check.py: parse(argv), main(argv) | --coin, --day | exit 0 / 2, prints flush() | answers.toml command |
| data | src/ALLOWED_DAYS.parquet (byte copy of V1_2) | - | read by guard_v8 | unchanged |
### 6.2 Components
```
guard_open_check.py --> guard_v9g.open_table --> guard_v8.open_table
                             | _judge / _g
                             v
     _install (at import) --> _head: the h line once per process
     _log(p, coin, day, ok, reason, via) --> t = _now(); P = _mine(); _head(P, t) --> n += 1; files.add(p); cd.add((coin, day))
                             | refused: _line('x', ...) --> _append
                             | allowed, key (s, c, d, v) not in SEEN: SEEN.add; _line('o', ...) --> _append
     flush() / atexit --> footer once (_line('f', ...)) --> _append; returns CURRENT
     _append(line, t, P) --> _logpath(P.prog, t) = LOGD/<program>_<_hour(t)>.jsonl --> os.open(O_WRONLY|O_APPEND|O_CREAT); os.write; os.close; CURRENT
```
### 6.3 The quantity register
| quantity | defined in | unit | inputs | name |
|---|---|---|---|---|
| file hour | guard_v9g._hour(t) | text YYYYMMDDTHH | line t | hour |
| store | guard_v9g._store(p) | text folder | opened path | s |
| protected opens | guard_v9g._log | count | every call of _log | n |
| distinct files | guard_v9g._log | count | opened paths | files |
| distinct coin-days | guard_v9g._log | count | (coin, day) | cd |
| log file path | guard_v9g._append | absolute path | LOGD, program, hour | CURRENT |
### 6.4 Processes, threads and limits
No process or thread is started by the tool. Every process of a program writes to the same hour file; each line is one os.write on
an O_APPEND descriptor, at most 1,000 bytes, so lines never mix (Job 1). The pid, the SEEN set and the counters are per process; a
forked child (pid changed) starts its own header, set and counters.
### 6.5 Errors, refusals and exit codes
| situation | what the tool does | exit code | logged where |
|---|---|---|---|
| refused open (guard_open_check) | the V1_2 exception propagates unchanged; the check script prints it and the path | 2 | "x" line |
| allowed open | prints flush() path as the last line | 0 | "o" line the first time |
| bad arguments | prints usage, opens nothing | 2 | nothing |
| a failed log write (disk full) | the OSError is raised from _log, as V1_2 | non-zero | nothing |
### 6.6 Speed and memory design
One set lookup per open; one open, write, close per new line; no pandas, no buffer. Memory grows only with distinct keys.
### 6.7 Same output every time
json.dumps(dict, separators=(',', ':')) with keys in the ask's order; one line ends with '\n'. Only t, p, r differ run to run.
### 6.8 Extension
N/A: a new log field is a new edition by the owner's ask, not an extension point.

## 7. Interfaces
### 7.1 The one command
testlab/.venv/bin/python -B testlab/tools/guard_compact_log/src/guard_open_check.py --coin <COIN> --day <YYYY-MM-DD>. It imports guard_v9g (src/guard_v9g.py, the module name kept) and opens the coin-day through the guard with open_table(coin, day), so the process writes its header line and, the first time, one "o" line (or an "x" line when refused) to LOGD/<program>_<YYYYMMDDTHH>.jsonl, then calls flush() (footer) and prints the file path it returns as its last line. Exit 0 when the open was allowed, 2 when the guard refused it (raised exactly as V1_2 raises it). Any other lab program uses the tool by import guard_v9g as today, with no change to that program (the ask: Job, Not its job, Input example G.open_numbers(src, BTC, 2025-10-21))

| subcommand | does | arguments | writes | exit codes |
|---|---|---|---|---|
| (none) | one guarded open_table | --coin <COIN>, --day <YYYY-MM-DD> | header, o or x, footer | 0 / 2 |
### 7.2 Files and APIs other tools read
The .jsonl line format of 5.2; the module API of V1_2 (open_table, open_numbers, open_numbers_meta, open_cache, metadata_rows,
metadata_cache, prices, check, path, flush, LOGD, RUN_ID) unchanged in name and signature.
### 7.3 TOOL.json
N/A at B8: written at release by the owner's release steps.

## 8. Implementation
### 8.1 Language, runtime and packages
| item | version | pinned where | licence |
|---|---|---|---|
| Python | testlab/.venv | testlab/.venv | PSF |
| numpy, pandas, pyarrow | as installed in testlab/.venv | B4 list | BSD / Apache |
### 8.2 Code rules
Run with -B; pyright and ruff clean (k check); the code hook; docs/CODING.md. The copied V1_2 lines stay as they are.
### 8.3 Shared code and copies
| copy in the home | source | role | patched |
|---|---|---|---|
| src/guard_v8.py | DAY_GUARD_V9G_V1_2/src/guard_v8.py | allowed list and checks | no |
| src/guard_v9g.py | DAY_GUARD_V9G_V1_2/src/guard_v9g.py | the guard | yes: _log's write part, flush(), _append; new _store, _line, _head, SEEN and counters |
| src/ALLOWED_DAYS.parquet | DAY_GUARD_V9G_V1_2/src/ALLOWED_DAYS.parquet | allowed days read by guard_v8 | no (byte copy) |
| src/guard_open_check.py | GUARD_HOURLY_LOG V1_2 src/guard_open_check.py | the one command | yes: footer and new tool name |

## 9. Where everything is placed
### 9.1 The home
```
testlab/tools/guard_compact_log/
  ASK.md SCOPE.md answers.toml decisions.toml ARCHITECTURE.md
  src/guard_v9g.py src/guard_v8.py src/guard_open_check.py src/ALLOWED_DAYS.parquet
  tests/   (tester)
  receipts/ (the keeper)
```
### 9.2 Outside the home
| what | where |
|---|---|
| log files | LOGD as V1_2 (<src folder>/OPENLOG_V9); in the release, ${DATA_DRIVE}/LAB_DATA/ONE_PLACE/guard_log/OPENLOG_V9 (ask: Data it reads) |

## 10. Settings
N/A: the guard has no settings file in V1_2; LOGD and NUM are module constants, unchanged (Job point 4).

## 11. Running it on the Mac
### 11.1 Runner job
N/A: imported by every program; the check command runs in seconds.
### 11.2 Live services
N/A: no service.

## 12. Tests
### 12.1 Unit tests per layer
Written by the tester at T2 from the ask's four examples (with tests/test_extra_*.py at T3).
Requirements F1-F8: proven at T3, receipt receipts/receipts.parquet.
### 12.2 Proof of meaning
V1_2's own tests/test_same_as_v1_1.py with V1_2 as old and this src as new, and the real read compare of the "o" lines with the
V1_2 log of the same read (ask: Accepted when).
The tests: proven at T3, receipt receipts/receipts.parquet.
The real read compare: passed by the keeper's V1 judge after ruling 4 (V1_2's run header row is not an open).
### 12.3 Guards
| guard | proves | how |
|---|---|---|
| type check | zero errors | pyright in k check |
| mutants | tests catch planted faults | the keeper's mutant run at T3 |
| real run | real TABLE days through the guard | test_real_* on real_sample ${DATA_DRIVE}/LAB_DATA/ONE_PLACE/TABLE |
### 12.4 Change and refactor gate
V1_2 and V1_3 on the same opens: same allowed and refused results; "o" keys equal the distinct V1_2 keys (ask: Accepted when).
### 12.5 Performance
Tests under 60 s; the real read about 15 s (ask: Speed budget).

## 13. Release and install
N/A at B8: the release (DAY_GUARD_V9G_V1_3) is the owner's release step after B8; the keeper's B8 check registers the tool.

## 14. Operations
### 14.1 Watching it
The size of LOGD per hour; one file per program and hour.
### 14.2 Failure modes
| failure | how it is seen | what happens | what to do |
|---|---|---|---|
| disk full | OSError from _log | the open fails loudly | free WDBLACK (Tidy) |
| LOGD not writable | OSError from _log | same | fix the folder |
### 14.3 Runbook
The one command of 7.1; reading a log: one json.loads per line.

## 15. Safety
Raw data never written; old log files never touched or deleted; log files opened only in append mode.

## 16. Documents of the tool
| file | holds |
|---|---|
| SCOPE.md | what it is and is not |
| answers.toml | the contract (B5) |
| decisions.toml | design decisions with sources |
| ARCHITECTURE.md | this file |
| src/guard_v9g.py, src/guard_v8.py, src/guard_open_check.py, src/ALLOWED_DAYS.parquet | the code and its data copy (sections 6.1, 8.3) |

## 17. Decisions
See decisions.toml (one entry each): file hour from the line's t; o lines per process; store; one shared file per program and hour
with one os.write per line; compact JSON in the ask's key order; refusal reason cut to 1,000 bytes; footer once per process at
flush and atexit; guard_v8 and ALLOWED_DAYS copied unchanged.

## 18. Words used
| word | means |
|---|---|
| line | one log entry, one of the four kinds h, o, x, f |
| key | (store, coin, day, via) of an allowed open |
| hour | YYYYMMDDTHH from the line's own t |
| program | the program name V1_2 writes |
| LOGD | the log folder, as V1_2 |

## 19. Risks, open questions, what to revisit
| item | kind | when it is decided | who |
|---|---|---|---|
| decisions.toml sources are ASK.md lines; on a real-days tool the keeper may need a lab owner ruling | closed: rulings 1 and 2, sources set to the ruling | B6 | lab owner |
| LOGD in the test home is under src/; tests set G.LOGD | closed by the tester's tests | T2 | tester |
| level 1 findings on lines copied unchanged from V1_2 | closed: ruling 3 leaves them out of level 1 | B7 | lab owner |
| a forked child inherits SEEN and counters: reset them when os.getpid() changes | closed: _mine() makes a new _Proc when the pid differs | B7 | builder |
| the V1 judge counted V1_2's run header row as an open | closed: ruling 4 changes the judge only | V1 | lab owner |

## 20. Release checklist
- [ ] Every section filled or N/A with its reason
- [ ] Every requirement has a passed test
- [ ] Guards of 12.3 pass; mutants caught
- [ ] Proof of meaning: o lines equal the V1_2 distinct keys
- [ ] Performance within 3.2
- [ ] Tests from the install
- [ ] Docs of section 16 up to date
- [ ] Reviews answered
- [ ] Release sha16 recorded
