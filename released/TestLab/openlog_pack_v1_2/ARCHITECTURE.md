# ARCHITECTURE: openlog_pack_v1_2 OPENLOG_PACK_V1_2 (builder3, 2026-12-09; status: step B6, before any code)

## 1. Identity
| field | value |
|---|---|
| tool | openlog_pack_v1_2 (testlab/tools/openlog_pack_v1_2) |
| version | OPENLOG_PACK_V1_2, next edition of openlog_pack_jsonl OPENLOG_PACK_JSONL_V1_0 (code OPENLOG_PACK_V1_1) |
| area | Disk housekeeping of the lab's logs (Tidy) |
| owner seat | builder3 (test lab) |
| reviewers | the tester (T steps of the keeper) and the keeper's reviewer |
| status | step B6 (architecture) of testlab/keeper/flow.toml; no code yet |
| asked by | the lab owner, 9 Dec 2026 19:34Z, for Tidy, priority 1 (disk) (ASK.md Requester) |
| related | reads the files written by guard_v9g flush() (13 columns), its older edition (11 columns) and the guard's next edition (.jsonl); code copied from ${HOME_DIR}/volat_release/TestLab/openlog_pack_jsonl/current; readers of its packs: the lab owner, Sleuth, Tidy |

## 2. Purpose and scope
### 2.1 The question it answers
Which finished hours of OPENLOG_V9 are packed, and is every row and every byte of their files kept, now that an hour may also hold old 11-column .parquet files and .parquet files pyarrow cannot open?
### 2.2 What it does NOT do
- Never changes how originals are removed: as V1_1, only after the tar and the pack are verified (ASK.md Not its job).
- Never changes the guard or what it logs (ASK.md Not its job).
- Never repairs an unreadable file: its bytes go into the tar as stored and it adds no rows (ASK.md Not its job, Job point 2).
- Never guesses run_id or guard for an old row: both stay null (design Never recompute).
- Never packs an hour with a .parquet of any other column set, nor one with a bad .jsonl line: that hour is FAIL (ASK.md Job points 1 and 2, Example 4).
### 2.3 Users and how they use it
| user | how (runner job, page, chain, live service) | what they read |
|---|---|---|
| Tidy | hourly run of the one command with HOUR all; first the hours 20261207T12, T13, T14 and T17 | the printed last line, PACK_LEDGER.parquet |
| lab owner, Sleuth | read PACK_DIR/day=D/hour=HH.parquet; an old row is one whose guard is null | the 13 guard columns plus src_file |
### 2.4 Done means
The four examples of ASK.md pass, Tidy's run packs 20261207T12, T13, T14 and T17, and every V1_1 test still passes except those that expect these hours to fail (ASK.md Accepted when).

## 3. Requirements
### 3.1 Functional (numbered; each one tested, section 12)
| id | the tool must | test |
|---|---|---|
| F1 | keep every V1_1 behaviour: folder OPENLOG_V9 only, hour regexes, WAIT rule, PACKED skip, jsonl rows | the V1_1 tests kept |
| F2 | pack a .parquet of exactly the 11 old columns as rows of the 13 guard columns with run_id and guard null | ASK.md Examples 1 and 2 |
| F3 | set aside a .parquet pyarrow cannot open: a tar member under its base name with sha256 equal to the original, no rows, named in the ledger row with reason unreadable parquet and its tar member; the hour PACKED | ASK.md Example 3 |
| F4 | remove a set-aside original with the others, only after the tar and the pack are verified | ASK.md Job point 2 |
| F5 | FAIL the hour, nothing packed or moved, the reason in the ledger, other hours going on, on any other .parquet column set or a bad .jsonl line | ASK.md Example 4, Job point 2 |
### 3.2 Non-functional (each with a number and how it is measured)
| id | need | target | measured by |
|---|---|---|---|
| N1 | speed | tests under 60 s; the real hours within V1_1's measured time (design Speed budget) | the keeper's speed level and the real run |
| N2 | memory peak | 4 GB cap, as V1_1 | resource peak RSS in the run |
| N3 | disk written per run | one pack and one tar.zst per hour, as V1_1 | pack_bytes and tar_bytes in the ledger |
| N4 | cores | 1 | one process, no pool |
| N5 | same output every time | same pack rows in the same order on a re-run | files sorted by name, rows in file order |
| N6 | availability (live services only) | N/A: a batch run, not a live service | N/A |
| N7 | one heavy job at a time | runs alone, hourly | Tidy's schedule |
### 3.3 Constraints
The Mac mini shared with the live feed; testlab/.venv Python with pyarrow and zstandard (B3 libraries row), as V1_1.
### 3.4 Owner laws that apply (quote each with its date)
- the owner 8 Dec 2026 06:51Z and 07:00Z: read and write as fast as possible; read the data once; fast formats only, parquet, no text.
- the owner 7 Dec 2026 21:03Z: ALL TOOLS NEED TO BE MADE FOR REAL CASES FROM NOW ON.
- The lab owner, 9 Dec 2026 19:34Z (ASK.md Not its job): no change to how originals are removed, no change to the guard, no repair of the unreadable file.

## 4. Context
```
 guard_v9g and its older and next editions -- OPENLOG_V9 .parquet (13 or 11 columns, or unreadable) and .jsonl -- [ openlog_pack_v1_2 ] -- hour pack, tar.zst, ledger -- Tidy, lab owner, Sleuth
```
| neighbour | direction | what passes | contract (file, schema, sha16) | owner seat |
|---|---|---|---|---|
| OPENLOG_V9 13-column files | in | PROGRAM_YYYYMMDDTHHMMSSZ_PID_NS_ROWS.parquet | guard_v9g.py flush(); receipts/real_sample_schema.parquet | lab owner |
| OPENLOG_V9 11-column files | in | the same name, without run_id and guard | ASK.md Job point 1; receipts/real_sample_schema.parquet | lab owner |
| OPENLOG_V9 jsonl files | in | PROGRAM_YYYYMMDDTHH_PID.jsonl | openlog_pack_jsonl ruling 1 | lab owner |
| settings file | in | LOG_DIR, PACK_DIR, TAR_DIR, MIN_AGE_H | KEY=VALUE text, unknown keys refused | Tidy |
| PACK_DIR | out | day=YYYYMMDD/hour=HH.parquet and PACK_LEDGER.parquet | output_row of answers.toml | Tidy |
| TAR_DIR | out | OPENLOG_V9_YYYYMMDDTHH.tar.zst | tar of base names, zstd | Tidy |

## 5. Data (research-tool-design 0c)
### 5.1 Inputs (every one; data is never copied into the home, H8)
| input | setting key | path (relative to its root) | format, edition | size | checked how before start | rebuild if missing |
|---|---|---|---|---|---|---|
| guard open log | LOG_DIR | ${DATA_DRIVE}/LAB_DATA/ONE_PLACE/guard_log/OPENLOG_V9 (ASK.md Data it reads) | parquet (13 or 11 columns) and jsonl | the 4 old hours are smaller than the 240137-file hour (design Speed budget) | base name must be OPENLOG_V9, folder must exist, else REFUSED | N/A: a log, never rebuilt |
| ledger | PACK_DIR | PACK_LEDGER.parquet | parquet | one row per hour | read if present, the new columns added empty to an old ledger, else empty | started empty |
### 5.2 Outputs
| output | where (OUT, never inside the home or volat_release) | format | fields (DATA_DICTIONARY.tsv) | who reads it |
|---|---|---|---|---|
| hour pack | PACK_DIR/day=YYYYMMDD/hour=HH.parquet | parquet, zstd | utc, program, program_sha16, pid, file, coin, day, allowed, refused, reason, via, run_id, guard, src_file, src_bytes, src_sha256 | lab owner, Sleuth |
| hour tar | TAR_DIR/OPENLOG_V9_YYYYMMDDTHH.tar.zst | tar, zstd | every original file of the hour, set-aside ones included, base names | audits, restore |
| ledger | PACK_DIR/PACK_LEDGER.parquet | parquet | hour, n_files, n_rows, bytes_in, pack_bytes, tar_bytes, tar_listing_equal, rows_equal, sha_equal, moved, status, at_utc, and new: reason, aside_files, aside_reasons, aside_members | Tidy |
### 5.3 Time
Every clock is UTC. A .parquet file's hour is the YYYYMMDDTHH of its second stamp; a .jsonl file's hour is the YYYYMMDDTHH in its name, as V1_1. An hour is due when now is at least HH:00 + 1 h + MIN_AGE_H. now is the UTC clock, or --now for tests. A log, not market data: the guard's day edges do not apply.
### 5.4 Empty values and refusals
| case | word shown / written | never |
|---|---|---|
| hour too young | WAIT, nothing written or moved | a pack of a growing hour |
| folder not OPENLOG_V9 | REFUSED, exit 2 | reading or moving anything |
| unreadable parquet | set aside in the tar, no rows, named in the ledger; the hour PACKED | a failed hour, a repaired file |
| other column set, bad jsonl line, or any check differs | FAIL, .tmp removed, nothing moved, the reason in the ledger, exit 1 | a partial pack or a moved original |
| run_id and guard of an 11-column row | null | a guessed value |
| hour already PACKED | skipped, no new row | a second pack |

## 6. Design
### 6.1 Layers (calls go down only; each layer one job)
| layer | holds | input | output | contract (each a test, section 12.3) |
|---|---|---|---|---|
| L1 settings | read_settings | settings file | LOG_DIR, PACK_DIR, TAR_DIR, MIN_AGE_H | the only place a path comes from |
| L2 readers | list_hours, read_hour_files, rows_of, rows_of_jsonl, value_fits, same_types, to_schema, widen_old, read_ledger | LOG_DIR, PACK_DIR | rows of one file in the 13 guard types, or a set-aside mark; the ledger | read only; each file read once as bytes |
| L3 compute | hour_of, rows_field, due_hours, read_tar_members, verify_hour | names, hours, now; pack and tar on disk | hour; expected rows; due; check flags | one definition of due and of verified |
| L4 writers | write_tar, write_pack, move_aside, append_ledger, remove_quiet | L2 and L3 | tar.zst, pack, ledger row | .tmp then rename; originals moved only after verify |
| L5 entry | parse_args, check_call, ledger_row, pack_hour, main | --hour, --settings, --now | exit 0, 1 or 2 and one last printed line | refuses before any output |
### 6.2 Components
```
main -- parse_args -- read_settings -- check_call -- read_ledger -- list_hours (hour_of) -- due_hours
     -- per due hour: pack_hour
          pack_hour -- write_tar (read_hour_files, on_file: rows_of (widen_old, or set aside) or rows_of_jsonl)
                    -- write_pack -- verify_hour (read_tar_members; set-aside files by sha256 only) -- move_aside -- ledger_row
                    -- on FAIL: remove_quiet -- ledger_row
     -- per hour: append_ledger (read_ledger)
```
### 6.3 The quantity register (one definition each)
| quantity | defined in (function) | unit | inputs | card / catalog name |
|---|---|---|---|---|
| hour of a file | openlog_pack.hour_of | YYYYMMDDTHH | file name | hour |
| expected rows of a file | openlog_pack.rows_field | rows | name or lines; 0 for a set-aside file | rows_equal |
| unreadable | openlog_pack.rows_of | bool | pq.ParquetFile on the bytes raises | aside_reasons |
| due | openlog_pack.due_hours | bool | hour, now, MIN_AGE_H | status WAIT |
| n_files, n_rows, bytes_in | openlog_pack.pack_hour | count, count, bytes | every file of the hour | ledger columns |
| rows_equal, sha_equal, tar_listing_equal | openlog_pack.verify_hour | bool | pack and tar re-read from disk | ledger columns |
### 6.4 Processes, threads and limits
One process, one thread, one hour at a time, as V1_1. A killed run leaves only .tmp files and moves nothing.
### 6.5 Errors, refusals and exit codes
| situation | what the tool does | exit code / word | logged where |
|---|---|---|---|
| folder not OPENLOG_V9, bad call or settings | refuses before any output | 2, REFUSED | ledger, last printed line |
| unreadable parquet | sets it aside, packs the rest | 0, PACKED | ledger aside columns |
| other column set, bad jsonl line or a failed check | removes .tmp, moves nothing, other hours go on | 1, FAIL | ledger reason |
| done, every hour PACKED or WAIT | nothing more | 0 | ledger, last printed line |
### 6.6 Speed and memory design
As V1_1: LOG_DIR listed once; each file read once as bytes, sha256 and rows both from those bytes; an 11-column table gets two null string columns (pa.nulls) appended, no copy of the other columns; one hour in memory at a time.
### 6.7 Same output every time
Files sorted by name inside an hour; pack rows in that order; tar members in the same order; aside lists in name order; at_utc only in the ledger.
### 6.8 Extension
N/A: one more column set and one set-aside case; another would be a new edition with its own ask.

## 7. Interfaces
### 7.1 The one command
| subcommand | does | arguments (each with its rule) | writes | exit codes |
|---|---|---|---|---|
| pack | packs due hours, WAIT the rest | --hour HOUR (YYYYMMDDTHH or all), --settings SETTINGS, --now YYYYMMDDTHHMMSSZ for tests | pack, tar.zst, ledger rows | 0 / 1 / 2 |

The whole command, word for word from answers.toml:

```
testlab/.venv/bin/python -B testlab/tools/openlog_pack_v1_2/src/openlog_pack.py pack --hour HOUR --settings SETTINGS [--now YYYYMMDDTHHMMSSZ]. HOUR is a UTC hour YYYYMMDDTHH (e.g. 20261207T13) or all (every finished hour whose end is at least MIN_AGE_H hours before now). SETTINGS is a KEY=VALUE text file (ops/tidy/openlog_pack/openlog_pack.env for Tidy) holding LOG_DIR, PACK_DIR, TAR_DIR and MIN_AGE_H=2, as V1_1; on the real log Tidy runs it with LOG_DIR ${DATA_DRIVE}/LAB_DATA/ONE_PLACE/guard_log/OPENLOG_V9 (the ask: Data it reads, Input) and its own TAR_DIR. --now replaces the run clock, for tests only, default the UTC clock. Tests and the tester copy real files of OPENLOG_V9 into a folder named OPENLOG_V9 in tmp_path and never pack the real folder
```
### 7.2 Files and APIs other tools read
The hour pack, schema unchanged (an old row has guard null); PACK_LEDGER.parquet with four new columns (answers.toml output_row).
### 7.3 TOOL.json
N/A: the test lab keeps the card in answers.toml, not a TOOL.json.

## 8. Implementation
### 8.1 Language, runtime and packages
| item | version | pinned where | licence |
|---|---|---|---|
| Python | testlab/.venv | testlab/.venv | PSF |
| pyarrow, pyarrow.parquet | as V1_1 | testlab/.venv (B3 libraries row) | Apache 2.0 |
| zstandard | as V1_1 | testlab/.venv (B3 libraries row) | BSD |
| stdlib | as V1_1 (B4 imports) | B4 imports | PSF |
### 8.2 Code rules
docs/CODING.md and the keeper's level 1 (ruff, pyright, R rules); no machine path in code; run with -B; small functions with docstrings.
### 8.3 Shared code and copies (H1-H3, H17, 0d)
src/openlog_pack.py starts as a copy of openlog_pack_jsonl's src/openlog_pack.py (ASK.md Job: copy the released openlog_pack_jsonl), changed only in rows_of, read_hour_files, verify_hour, pack_hour, read_ledger, ledger_row, LEDGER_SCHEMA and the new widen_old.

## 9. Where everything is placed
### 9.1 The home (dev tree: testlab/tools/openlog_pack_v1_2)
```
openlog_pack_v1_2/
  ASK.md SCOPE.md ARCHITECTURE.md answers.toml decisions.toml
  src/openlog_pack.py         the one command and all layers (the only file of src/)
  tests/                      the tester's tests, V1_1's kept
  receipts/                   the keeper's receipts and real sample
```
### 9.2 Outside the home
| what | where |
|---|---|
| run folders, ledger | PACK_DIR from the settings |
| caches | N/A: none |
| live outputs (services) | N/A: none |
| runner jobs | Tidy's hourly job |

## 10. Settings
| key | meaning | example | required |
|---|---|---|---|
| LOG_DIR | the folder to pack, base name OPENLOG_V9 | ${DATA_DRIVE}/LAB_DATA/ONE_PLACE/guard_log/OPENLOG_V9 | yes |
| PACK_DIR | hour packs and the ledger | a folder set by Tidy | yes |
| TAR_DIR | tar.zst of the originals | a folder set by Tidy | yes |
| MIN_AGE_H | hours after an hour's end before it is due | 2 | yes |
Unknown keys refused; read as text, nothing executed.

## 11. Running it on the Mac
### 11.1 Runner job
```
# Tidy's hourly job: the one command of section 7.1 with --hour all
# WRITES PACK_DIR, TAR_DIR, LOG_DIR (originals leave only after verify)
# MEM_MB: 4096 cap
# CORES: 1
```
### 11.2 Live services (if any)
N/A: a batch tool, no service.

## 12. Tests (written first; small, planted, seconds; run by `units`)
### 12.1 Unit tests per layer
| layer | test file | planted data | checks | runs in |
|---|---|---|---|---|
| L1 to L5 | testlab/tools/openlog_pack_v1_2/tests (the tester's, read at B7) | real hours 20261207T12, T13, T14, T17 copied to tmp_path; a made-up hour of two 11-column and one 13-column file; a 12-column file | ASK.md Examples 1 to 4 and every V1_1 test | testlab/k check |
### 12.2 Proof of meaning
Example 1's n_rows equals the sum of its files' rows, counted separately; Example 3's tar member sha256 equals the original's, counted separately (lab owner, from Job points 1 and 2).
### 12.3 Guards (each contract of section 6 as a test)
| guard | shows | how |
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
Every V1_1 test must still pass except those that expect these hours to fail (ASK.md Accepted when).
### 12.5 Performance
The keeper's speed level; tests under 60 s (design Speed budget).

## 13. Release and install (H20-H22, the seven steps of H21)
| step | command | where | evidence |
|---|---|---|---|
| 1 change | edit src, testlab/k check | testlab/tools/openlog_pack_v1_2 | keeper levels |
| 2 edition | the keeper's B8 register | testlab | keeper receipts |
| 3 install | N/A: run from the lab home | testlab | keeper |
| 4 test from the install | the keeper's real run | testlab | receipts |
| 5 current | N/A: the owner's release | none | none |
| 6 records, GitHub | N/A: the owner's | none | none |
| 7 commit | the owner commits | GitHub | commit id |
Reviews: the tester and the keeper's reviewer.

## 14. Operations
### 14.1 Watching it
Tidy reads the printed last line and PACK_LEDGER.parquet, aside columns included, after each hourly run.
### 14.2 Failure modes
| failure | how it is seen | what happens | what to do |
|---|---|---|---|
| wrong folder | REFUSED, exit 2 | nothing written | fix LOG_DIR in the settings |
| unreadable parquet | PACKED, aside columns name it | its bytes kept in the tar | nothing: the tar holds it |
| other column set or bad jsonl line | FAIL, exit 1, reason in the ledger | nothing moved, other hours go on | look at the named file, ask for a new edition |
| run too slow or killed | job kill limit | only .tmp left, nothing moved | rerun |
| disk full | write error, FAIL | nothing moved | Tidy frees space, rerun |
### 14.3 Runbook
Normal: the command of section 7.1 with --hour all. One hour: --hour 20261207T17. Re-run: the same command; PACKED hours are skipped.

## 15. Safety
Originals leave LOG_DIR only after the tar on disk holds them with every member's sha256 checked; guard never touched; only OPENLOG_V9 packed; no secrets.

## 16. Documents of the tool
| file | holds |
|---|---|
| ASK.md | the lab owner's request |
| SCOPE.md | what it is and is not |
| ARCHITECTURE.md | this file |
| answers.toml | the card: command, input, output_row, receipt fields |
| decisions.toml | every design decision with its source |
| README.md, CHANGELOG.md | N/A: the test lab keeps these in the card and the keeper's receipts |

## 17. Decisions (one row per decision; the reasoning kept)
| id | decision | options considered | why this one (trade-off) | consequence | owner ruling / date |
|---|---|---|---|---|---|
| D1 | 11-column files pack with run_id and guard null; any other set fails | fail / widen / guess | one 13-column schema, nothing guessed | an old row is guard null | ASK.md Job point 1, 9 Dec 19:34Z |
| D2 | unreadable means pyarrow cannot open the bytes as parquet | footer check / pyarrow open | the design's meaning | a wrong column set is not unreadable | ASK.md Meanings decided |
| D3 | an unreadable file is set aside in the tar, no rows, named in the ledger | fail the hour / set aside | the rest of the hour packs | the hour is PACKED | ASK.md Job point 2 |
| D4 | a bad jsonl line still fails the hour | set aside / fail | openlog_pack_jsonl ruling 1 unchanged | as V1_1 | ASK.md Job point 2 |
| D5 | ledger gets reason and aside list columns | one text column / lists | an hour may hold more than one unreadable file | old ledgers read with them empty | engineering (B5 answers.toml) |

## 18. Words used (one definition each)
| word | means |
|---|---|
| hour | YYYYMMDDTHH of a file name's UTC stamp |
| due | now is at least the hour's end plus MIN_AGE_H |
| old row | a pack row whose guard is null, from an 11-column file |
| set aside | an unreadable .parquet kept only as a tar member |
| PACKED, WAIT, FAIL, REFUSED | the ledger's status words of section 5.4 |

## 19. Risks, open questions, what to revisit
| item | kind (risk / question / revisit) | when it is decided | who |
|---|---|---|---|
| the real hours may be moved by Tidy before the real tests run | risk | B7 real tests | builder3, tester |
| an old ledger of 12 columns must be rewritten in the new schema | question | B7 tests | builder3 |
| the 11-column real files may store string or large_string | risk | B7, cast as V1_1 same_types | builder3 |

## 19b. What the checks showed
- Level 1, the tester's tests and the real tests: still open at this step (B6, no code).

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
