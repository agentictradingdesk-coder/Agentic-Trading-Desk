# ARCHITECTURE: openlog_pack V0.1 (builder, 2026-12-09; status: REGISTER, step B8, equal to src/openlog_pack.py)

## 1. Identity
| field | value |
|---|---|
| tool | openlog_pack (testlab/tools/openlog_pack) |
| version | V0.1, first edition |
| area | Disk housekeeping of the lab's logs (Tidy) |
| owner seat | builder (test lab) |
| reviewers | the tester (T steps of the keeper) and the keeper's reviewer |
| status | step B8 (register) of testlab/keeper/flow.toml; code built at B7, tests passed at B7 (receipt receipts/receipts.parquet) |
| asked by | Tidy with Sleuth through the coordinator, 9 Dec 2026 10:34Z; owner's words |
| related | reads the files written by guard_v9g.py flush(); order and ledger style taken from feed_day_move; readers of its packs: gate_v3f read-back, the keeper, Archie |

## 2. Purpose and scope
### 2.1 The question it answers
Which finished hours of OPENLOG_V9 are packed, and is every row and every byte of their small files kept? It turns about 240 thousand one-row parquet files per hour into one hour pack plus one zstd tar, verified, so WDBLACK gains about 30 GB on the 7-9 Dec backlog.
### 2.2 What it does NOT do
- Never changes guard_v9g.py or what the guard logs (the guard is stamped).
- Never deletes: originals leave only after the verified tar holds them byte for byte.
- Never touches the current hour or an hour whose end is less than MIN_AGE_H (2 h) ago (ruling 1 point 2).
- Never packs a folder other than OPENLOG_V9.
- Never re-judges or re-masks a guard row; never reads the packs back for audits (gate_v3f, keeper and Archie do that).
### 2.3 Users and how they use it
| user | how (runner job, page, chain, live service) | what they read |
|---|---|---|
| Tidy | hourly run of the one command with HOUR all; once for the backlog | the printed last line, PACK_LEDGER.parquet |
| gate_v3f read-back, keeper, Archie | read PACK_DIR/day=D/hour=HH.parquet filtered by run_id or program | the 13 guard columns plus src_file |
### 2.4 Done means
Tidy runs pack all on the real backlog (about 4.1 million files, 7-9 Dec), WDBLACK gains about 30 GB, every hour of the ledger is PACKED with rows_equal, sha_equal and tar_listing_equal true, and a gate_v3f read-back of one 8 Dec run by run_id finds the same rows in the pack as in the tar. Each hour within 300 s (design Speed budget).

## 3. Requirements
### 3.1 Functional (numbered; each one tested, section 12)
| id | the tool must | test |
|---|---|---|
| F1 | refuse any LOG_DIR whose base name is not OPENLOG_V9, exit 2, a REFUSED ledger row, nothing else written | the tester's Example 3 test |
| F2 | group files by the hour of the name stamp, regex _(\d{8}T\d{2})\d{4}Z_, program names with underscores included | the tester's Generic tests |
| F3 | mark WAIT every hour whose end plus MIN_AGE_H is after now; pack all at 10:45Z packs up to 20261209T07 | the tester's Example 2 test |
| F4 | write one pack per hour with every row of every file, 13 guard columns as stored plus src_file, src_bytes, src_sha256 | the tester's Example 1 and real tests |
| F5 | write one tar.zst per hour holding the original files byte for byte | the tester's Example 1 and real tests |
| F6 | verify from disk (rows, distinct src_file, tar names and sizes, sha256 per member) before moving any original; any difference makes the hour FAIL and moves nothing | the tester's planted unreadable file test |
| F7 | skip an hour already PACKED in the ledger | the tester's re-run test |
### 3.2 Non-functional (each with a number and how it is measured)
| id | need | target | measured by |
|---|---|---|---|
| N1 | speed | 300 s per hour of 240137 files (design Speed budget) | the keeper's speed test and the real run log |
| N2 | memory peak | 4 GB cap on the backlog run (design Speed budget) | resource peak RSS in the run |
| N3 | disk written per run | one pack (about tens of MB) and one tar.zst (about 1-2 GB a day of hours) per hour | pack_bytes and tar_bytes in the ledger |
| N4 | cores | 1 | one process, no pool |
| N5 | same output every time | same pack rows in the same order on a re-run of the same files | files sorted by name before reading |
| N6 | availability (live services only) | N/A: not a live service, a batch run | N/A |
| N7 | one heavy job at a time | runs alone, hourly | Tidy's schedule |
### 3.3 Constraints
The Mac mini shared with the live feed; WDBLACK at 161 GB free on 9 Dec 10:34Z; SEAGATE8 holds the tars (844 GB free); testlab/.venv Python with pyarrow 25.0.0 and zstandard 0.25.0 (B3 libraries row); listing OPENLOG_V9 takes 28-37 s for 4.1 million names.
### 3.4 Owner laws that apply (quote each with its date)
- Read and write as fast as possible; read the data once; fast formats only, parquet, no text.
- ALL TOOLS NEED TO BE MADE FOR REAL CASES FROM NOW ON.
- Start prompt: nothing is deleted (move aside, verified).
- Heavy jobs froze the Mac (23 Nov, 8 Dec): one heavy job at a time with a memory and time cap.

## 4. Context
```
 guard_v9g flush() -- OPENLOG_V9 small parquets -- [ openlog_pack ] -- hour pack, tar.zst, ledger -- gate_v3f, keeper, Archie, Tidy
```
| neighbour | direction | what passes | contract (file, schema, sha16) | owner seat |
|---|---|---|---|---|
| OPENLOG_V9 (guard_v9g flush) | in | PROGRAM_YYYYMMDDTHHMMSSZ_PID_NS_ROWS.parquet, 13 columns | guard_v9g.py flush() and _log(); receipts/real_sample_schema.parquet | coordinator |
| settings file | in | LOG_DIR, PACK_DIR, TAR_DIR, MIN_AGE_H | KEY=VALUE text, unknown keys refused | Tidy |
| PACK_DIR | out | day=YYYYMMDD/hour=HH.parquet and PACK_LEDGER.parquet | output_row of answers.toml | Tidy |
| TAR_DIR | out | OPENLOG_V9_YYYYMMDDTHH.tar.zst | tar of base names, zstd | Tidy |

## 5. Data (research-tool-design 0c)
### 5.1 Inputs (every one; data is never copied into the home, H8)
| input | setting key | path (relative to its root) | format, edition | size | checked how before start | rebuild if missing |
|---|---|---|---|---|---|---|
| guard open log | LOG_DIR | ${DATA_DRIVE}/LAB_DATA/ONE_PLACE/checks/story_states_v0_1/picture_v1/cont_model_v1/plan_ab/MODEL1/tool_v4/OPENLOG_V9 | parquet per process exit, pandas to_parquet | about 1.9 GB and 240137 files an hour (ruling 1) | base name must be OPENLOG_V9, folder must exist, else REFUSED | N/A: a log, never rebuilt |
| ledger | PACK_DIR | PACK_LEDGER.parquet | parquet | one row per hour | read if present, else empty | started empty |
### 5.2 Outputs
| output | where (OUT, never inside the home or volat_release) | format | fields (DATA_DICTIONARY.tsv) | who reads it |
|---|---|---|---|---|
| hour pack | PACK_DIR/day=YYYYMMDD/hour=HH.parquet | parquet, zstd | utc, program, program_sha16, pid, file, coin, day, allowed, refused, reason, via, run_id, guard, src_file, src_bytes, src_sha256 | gate_v3f, keeper, Archie |
| hour tar | TAR_DIR/OPENLOG_V9_YYYYMMDDTHH.tar.zst | tar, zstd | original files, base names | audits, restore |
| ledger | PACK_DIR/PACK_LEDGER.parquet | parquet | hour, n_files, n_rows, bytes_in, pack_bytes, tar_bytes, tar_listing_equal, rows_equal, sha_equal, moved, status, at_utc | Tidy |
### 5.3 Time
Every clock is UTC. The hour of a file is the YYYYMMDDTHH of its name stamp: seconds HH:00:00 to HH:59:59 belong to hour HH. An hour is due when now is at least HH:00 + 1 h + MIN_AGE_H (ruling 1 point 2). now is the UTC clock, or --now for tests. It is a log, not market data, so the guard's day edges do not apply. No future is read: only finished hours are packed.
### 5.4 Empty values and refusals
| case | word shown / written | never |
|---|---|---|
| hour too young | WAIT, nothing written or moved | a pack of a growing hour |
| folder not OPENLOG_V9 | REFUSED, exit 2 | reading or moving anything |
| unreadable file or any check differs | FAIL, .tmp removed, nothing moved, exit 1 | a partial pack or a moved original |
| hour already PACKED | skipped, no new row | a second pack |
| empty guard text cell | kept as stored | a filled value |

## 6. Design
### 6.1 Layers (calls go down only; each layer one job)
| layer | holds | input | output | contract (each a test, section 12.3) |
|---|---|---|---|---|
| L1 settings | read_settings | settings file | LOG_DIR, PACK_DIR, TAR_DIR, MIN_AGE_H | the only place a path comes from; unknown keys refused |
| L2 readers | list_hours, read_hour_files, rows_of, same_types, read_ledger | LOG_DIR, PACK_DIR | names by hour; per file name, bytes, mtime; rows of one file in the first file's types; the ledger | read only; each file read once as bytes |
| L3 compute | hour_of, rows_field, due_hours, read_tar_members, verify_hour | names, hours, now; pack and tar on disk | hour of a name; ROWS field; WAIT or due; check flags | one definition of due and of verified |
| L4 writers | write_tar, write_pack, move_aside, append_ledger, remove_quiet | L2 and L3 | tar.zst, pack, ledger row; .tmp removed on FAIL | .tmp then rename; originals moved only after verify |
| L5 entry | parse_args, check_call, ledger_row, pack_hour, main | --hour, --settings, --now | exit 0, 1 or 2 and one last printed line | refuses before any output |
### 6.2 Components
```
main -- parse_args -- read_settings -- check_call -- read_ledger -- list_hours (hour_of) -- due_hours
     -- per due hour: pack_hour
          pack_hour -- write_tar (read_hour_files, on_file: rows_of, same_types, rows_field)
                    -- write_pack -- verify_hour (read_tar_members) -- move_aside -- ledger_row
                    -- on FAIL: remove_quiet -- ledger_row
     -- per hour: append_ledger (read_ledger)
```
### 6.2b Every def of src/openlog_pack.py (the only file of src/)
| def | layer | does |
|---|---|---|
| Refused (class) | L5 | a bad call, bad settings or a folder not OPENLOG_V9: exit 2 |
| HourFail (class) | L2/L3 | an hour that cannot be packed: FAIL, nothing moved |
| read_settings | L1 | KEY=VALUE file to the four settings; refuses unknown, missing or bad keys |
| hour_of | L3 | base name to YYYYMMDDTHH by RX_HOUR, None if no stamp or not parquet |
| rows_field | L3 | the ROWS field of the name, -1 if not a number |
| due_hours | L3 | hour to due: now at least hour start + 1 h + MIN_AGE_H |
| list_hours | L2 | LOG_DIR listed once with os.scandir, names sorted per hour |
| read_hour_files | L2 | each file read once: name, bytes, mtime; unreadable is HourFail |
| rows_of | L2 | parquet rows of one file from its bytes, the 13 GUARD_COLS |
| same_types | L2 | casts string and large_string to the hour's first file's types; other differences HourFail |
| read_ledger | L2 | PACK_LEDGER.parquet in LEDGER_SCHEMA, empty if none |
| write_tar | L4 | streams the files into a zstd tar (PAX), calls on_file per file |
| write_pack | L4 | the hour table to parquet zstd at the .tmp path |
| move_aside | L4 | removes the originals after a verified pack |
| append_ledger | L4 | adds ledger rows, .tmp then rename |
| read_tar_members | L3 | the tar.zst re-read from disk: name, size, sha256 |
| verify_hour | L3 | rows_equal, tar_listing_equal, sha_equal from disk |
| ledger_row | L5 | one ledger row with defaults and at_utc |
| remove_quiet | L4 | removes .tmp files and an empty day folder |
| pack_hour | L5 | one due hour: tar, pack, verify, move, ledger row PACKED or FAIL |
| parse_args | L5 | the one command's arguments |
| check_call | L5 | refuses a folder not OPENLOG_V9, a bad HOUR or --now; gives the run clock |
| main | L5 | runs the command, prints the last line, returns the exit code |
### 6.3 The quantity register (one definition each)
| quantity | defined in (function) | unit | inputs | card / catalog name |
|---|---|---|---|---|
| hour of a file | openlog_pack.hour_of | YYYYMMDDTHH | file name | hour |
| due | openlog_pack.due_hours | bool | hour, now, MIN_AGE_H | status WAIT |
| n_files, n_rows, bytes_in | openlog_pack.pack_hour (from the files read by read_hour_files) | count, count, bytes | files of the hour | ledger columns |
| rows_equal, sha_equal, tar_listing_equal | openlog_pack.verify_hour | bool | pack and tar re-read from disk | ledger columns |
### 6.4 Processes, threads and limits
One process, one thread, one hour at a time; Tidy's job gives it the 4 GB memory cap and the time cap. Stopped by the job's kill limit; a killed run leaves only .tmp files, which the next run overwrites, and moves nothing.
### 6.5 Errors, refusals and exit codes
| situation | what the tool does | exit code / word | logged where |
|---|---|---|---|
| folder not OPENLOG_V9, bad call or settings | refuses before any output | 2, REFUSED | ledger, last printed line |
| unreadable file or a failed check | removes .tmp, moves nothing | 1, FAIL | ledger |
| done, every hour PACKED or WAIT | | 0 | ledger, last printed line |
### 6.6 Speed and memory design
LOG_DIR listed once with os.scandir; each file read once as bytes, sha256 and rows both from those bytes (pa.BufferReader); one hour in memory at a time (about 1.9 GB of bytes in, kept only as long as the tar needs them); hours already PACKED skipped from the ledger. Measured: listing 37 s, metadata of an hour 54 s (design Speed budget).
### 6.7 Same output every time
Files sorted by name inside an hour; pack rows in that order and file row order; tar members in the same order; at_utc is the only clock value, and it sits in the ledger, not in the pack.
### 6.8 Extension
N/A: one folder, one job; a new log folder would be a new tool version with its own ask.

## 7. Interfaces
### 7.1 The one command
| subcommand | does | arguments (each with its rule) | writes | exit codes |
|---|---|---|---|---|
| pack | packs due hours, WAIT the rest | --hour HOUR (YYYYMMDDTHH or all), --settings SETTINGS, --now YYYYMMDDTHHMMSSZ for tests | pack, tar.zst, ledger rows | 0 / 1 / 2 |

The whole command, word for word from answers.toml:

```
testlab/.venv/bin/python -B testlab/tools/openlog_pack/src/openlog_pack.py pack --hour HOUR --settings SETTINGS [--now YYYYMMDDTHHMMSSZ]. HOUR is a UTC hour YYYYMMDDTHH (e.g. 20261209T02) or all (every finished hour whose end is at least MIN_AGE_H hours before now). SETTINGS is a KEY=VALUE text file (settings/openlog_pack.env) holding LOG_DIR, PACK_DIR, TAR_DIR and MIN_AGE_H=2; on the real log Tidy runs it with LOG_DIR ${DATA_DRIVE}/LAB_DATA/ONE_PLACE/checks/story_states_v0_1/picture_v1/cont_model_v1/plan_ab/MODEL1/tool_v4/OPENLOG_V9 and TAR_DIR /Volumes/SEAGATE8/volat_archive/openlog_v9 (Tidy may change it). --now replaces the run clock, for tests only, default the UTC clock. Tests and the tester copy real files of OPENLOG_V9 into a folder named OPENLOG_V9 in tmp_path and never pack the real folder (the ask: Input, Not its job)
```
### 7.2 Files and APIs other tools read
The hour pack and PACK_LEDGER.parquet, schemas as in answers.toml output_row; a change of columns is a new version with its own ask.
### 7.3 TOOL.json
N/A: the test lab keeps the card in answers.toml (command, input, output_row), not a TOOL.json.

## 8. Implementation
### 8.1 Language, runtime and packages
| item | version | pinned where | licence |
|---|---|---|---|
| Python | testlab/.venv | testlab/.venv | PSF |
| pyarrow | 25.0.0 | testlab/.venv (B3 libraries row) | Apache 2.0 |
| zstandard | 0.25.0 | testlab/.venv (B3 libraries row) | BSD |
| stdlib | argparse, hashlib, io, os, re, sys, tarfile, time, datetime, typing | B4 imports | PSF |
| pyarrow.parquet | with pyarrow 25.0.0 | testlab/.venv | Apache 2.0 |
### 8.2 Code rules
docs/CODING.md and the keeper's level 1 (ruff, pyright, R rules); no machine path in code, every path from the settings; run with -B; small functions with docstrings that say inputs, outputs and refusals.
### 8.3 Shared code and copies (H1-H3, H17, 0d)
N/A: no copied code; the shared base holds no function yet (B3 shared_base row), and feed_day_move gives only the order, not code.

## 9. Where everything is placed
### 9.1 The home (dev tree: testlab/tools/openlog_pack)
```
openlog_pack/
  SCOPE.md ARCHITECTURE.md answers.toml decisions.toml
  src/openlog_pack.py         the one command and all layers (the only file of src/)
  tests/                      the tester's tests
  receipts/                   the keeper's receipts and real sample
  judge/recount_real.py       the separate recount of the real halves
  proof/                      the dispute proofs of B7
```
### 9.2 Outside the home
| what | where |
|---|---|
| run folders, ledger | PACK_DIR from the settings, PACK_LEDGER.parquet |
| caches | N/A: none |
| live outputs (services) | N/A: none |
| runner jobs | Tidy's hourly job |

## 10. Settings
| key | meaning | example | required |
|---|---|---|---|
| LOG_DIR | the folder to pack, base name OPENLOG_V9 | the OPENLOG_V9 path of section 5.1 | yes |
| PACK_DIR | hour packs and the ledger | a folder on WDBLACK set by Tidy | yes |
| TAR_DIR | tar.zst of the originals | /Volumes/SEAGATE8/volat_archive/openlog_v9 | yes |
| MIN_AGE_H | hours after an hour's end before it is due | 2 | yes |
Unknown keys refused; read as text, nothing executed.

## 11. Running it on the Mac
### 11.1 Runner job
```
# Tidy's hourly job: the one command of section 7.1 with --hour all
# WRITES PACK_DIR, TAR_DIR, LOG_DIR (originals moved out after verify)
# MEM_MB: 4096 cap
# CORES: 1
```
### 11.2 Live services (if any)
N/A: a batch tool, no service.

## 12. Tests (written first; small, planted, seconds; run by `units`)
### 12.1 Unit tests per layer
| layer | test file | planted data | checks | runs in |
|---|---|---|---|---|
| L1 to L5 | testlab/tools/openlog_pack/tests (the tester's, read at B7) | real OPENLOG_V9 files copied to tmp_path, a planted unreadable file | Examples 1 to 3, Generic | testlab/k check |
### 12.2 Proof of meaning
Example 1 counts come from the lab owner's separate recount (ruling 1): 240137 files, 240137 rows, 1901303061 bytes. The test_real_ tests copy real hours 20261208T14 and 20261207T13 into tmp_path.
### 12.3 Guards (each contract of section 6 as a test)
| guard | proves | how |
|---|---|---|
| paths | no machine path outside settings | keeper level 1 R rules |
| direction | calls go down the layers only | review at B8 against section 6.1 |
| nothing unused | every function is used | ruff and the review |
| one definition | each quantity defined once | section 6.3 against the code |
| type check | zero errors | pyright in keeper level 1 |
| schemas | outputs match answers.toml | the tester's tests |
| same output | a re-run gives the same pack | the tester's re-run test |
| isolation | nothing read outside the settings | real run by the keeper |
| home unchanged | the code checked is the code run | the keeper's code hash |
| mutants | tests catch planted faults | the keeper's levels |
### 12.4 Change and refactor gate
N/A: first edition.
### 12.5 Performance
The keeper's speed level and the real run; target 300 s per hour of section 3.2.

## 13. Release and install (H20-H22, the seven steps of H21)
| step | command | where | proof |
|---|---|---|---|
| 1 change | edit src, testlab/k check | testlab/tools/openlog_pack | keeper levels |
| 2 edition | N/A: the keeper's B8 register | testlab | keeper receipts |
| 3 install | N/A: run from the lab home | testlab | keeper |
| 4 test from the install | the keeper's real run | testlab | receipts |
| 5 current | N/A | | |
| 6 records, GitHub | N/A: the owner's | | |
| 7 commit | the owner commits | GitHub | commit id |
Reviews: the tester and the keeper's reviewer.

## 14. Operations
### 14.1 Watching it
Tidy reads the printed last line and PACK_LEDGER.parquet after each hourly run.
### 14.2 Failure modes
| failure | how it is seen | what happens | what to do |
|---|---|---|---|
| wrong folder | REFUSED, exit 2 | nothing written | fix LOG_DIR in the settings |
| unreadable file or check differs | FAIL, exit 1 | nothing moved, .tmp removed | look at the file, rerun the hour |
| run too slow or killed | job kill limit | only .tmp left, nothing moved | rerun; the hour is not PACKED |
| disk full | write error, FAIL | nothing moved | Tidy frees space, rerun |
### 14.3 Runbook
Normal: the command of section 7.1 with --hour all. One hour: --hour 20261209T02. Re-run: the same command; PACKED hours are skipped. Logs: PACK_LEDGER.parquet.

## 15. Safety
Nothing deleted: originals move out only after the tar on disk holds them, every member's sha256 checked; guard_v9g.py never touched; only OPENLOG_V9 packed; no secrets.

## 16. Documents of the tool
| file | holds |
|---|---|
| SCOPE.md | what it is and is not |
| ARCHITECTURE.md | this file |
| answers.toml | the card: command, input, output_row, receipt fields |
| decisions.toml | every design decision with its source |
| README.md, REQUIREMENTS.md, CHANGELOG.md, TOOL_CHECKLIST.md, TOOL_CARD.md | N/A: the test lab keeps these in the card and the keeper's receipts |

## 17. Decisions (one row per decision; the reasoning kept)
| id | decision | options considered | why this one (trade-off) | consequence | owner ruling / date |
|---|---|---|---|---|---|
| D1 | age counted from the hour's end, 2 h | from start / from end | a run starting at 08:59Z may read its rows after 09:00Z | hours wait up to 3 h | ruling 1 point 2, 9 Dec 10:46Z |
| D2 | only OPENLOG_V9 | any folder / only OPENLOG_V9 | the ask's Not its job | VIEWERS_LOG refused | |
| D3 | originals leave only after verify from disk | move then verify / verify then move | nothing is deleted | a FAIL hour stays in place | |
| D4 | a WAIT is not a case | count WAIT / not | lesson L-028 | receipts count only PACKED, FAIL, REFUSED | |
| D5 | guard not changed, packing instead | one appended file a day / packing | guard_v9g is stamped | no reader change | design Meanings decided, 9 Dec |

## 18. Words used (one definition each)
| word | means |
|---|---|
| hour | YYYYMMDDTHH of a file name's UTC stamp |
| due | now is at least the hour's end plus MIN_AGE_H |
| pack | PACK_DIR/day=YYYYMMDD/hour=HH.parquet |
| tar | TAR_DIR/OPENLOG_V9_YYYYMMDDTHH.tar.zst |
| moved | the hour's originals removed from LOG_DIR after the verified tar holds them |
| PACKED, WAIT, FAIL, REFUSED | the ledger's status words of section 5.4 |

## 19. Risks, open questions, what to revisit
| item | kind (risk / question / revisit) | when it is decided | who |
|---|---|---|---|
| an hour of 1.9 GB held in memory for the tar | risk | B7 speed and memory levels | builder |
| a file still being written in a due hour | risk, low: due hours end 2 h before now | B7 tests | builder |
| prevention at the source (batch minutes per process) | revisit | ruling 4, asked of Sleuth | Sleuth |

## 19b. What the checks showed
- Tests: the tester's tests and the test_real_ tests passed, proven at B7, receipt receipts/receipts.parquet.
- Code checks: ruff, pyright and the R rules of level 1 passed, proven at B7, receipt receipts/receipts.parquet.
- Not checked here: the backlog run on all of 7-9 Dec and the 30 GB gain; Tidy runs it after this register.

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
