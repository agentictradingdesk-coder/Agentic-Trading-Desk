# ARCHITECTURE: hl_into_lab_days V0.1 (builder8, 2026-12-12; status: REGISTERED at B8, equal to src/ as built at B7)

## 1. Identity
| field | value |
|---|---|
| tool | hl_into_lab_days (testlab/tools/hl_into_lab_days) |
| version | V0.1 |
| area | Daily_Build (a step after the nightly HL job) |
| owner seat | TESTLAB (lab owner); built by builder8, tested by tester8 |
| reviewers | the keeper's independent reviews B1-B6; tester8 at T1-T3; V1 verdict; X1 fresh-agent trial |
| status | REGISTERED (B8); TRIAL, not reviewed, in the lab's tools index |
| asked by | Baker 2026-12-12T09:37Z on the lab owner decision 20261212T093542Z_testlab_5a16e5 (ASK.md, Requester) |
| related | upstream hl_live_day_tool (hl.sh, builds live_hl); model old_day_part_swap (B3 lab_tools row); readers: lab_days readers, Baker |

## 2. Purpose and scope
### 2.1 The question it answers
Is day D's HL in lab_days: copy the five built HL parts of day D from live_hl into lab_days and say COPIED, REFUSED or WAIT per part (SCOPE.md, Job).
### 2.2 What it does NOT do
Build HL (hl.sh), file an HL re-run (Baker, ruling 1), replace a part (old_day_part_swap), touch non-HL parts or BUILT_D.ok (SCOPE.md, Not its job). The real back-fill into ${HOME_DIR}/volat_store/lab_days is Baker's after release (ruling 6 point 4); no test or trial writes there (ruling 6 point 1).
### 2.3 Users and how they use it
| user | how | what they read |
|---|---|---|
| runner tick | build job after the HL step, one day | exit code |
| keeper | build job for the back-fill, a day list | exit code |
| Baker | morning duty | the day receipt parquet |
| lab_days readers | lab3 readers | the HL parts in lab_days |
### 2.4 Done means
For 20261210 the five parts are in lab_days with equal bytes and sha per file, codes 16, 15, 12, 14, 7, other_parts_same = every non-HL part of the day, exit 0; 20261105 gives WAIT exit 3; 20261024 gives REFUSED exit 2 (READ_BACK.md); a day in under 30 s (Design, Speed budget). On the X1 trial's empty scratch lab_days, other_parts_same 0 is the expected answer (ruling 7 point 2).

## 3. Requirements
### 3.1 Functional
| id | the tool must | tests (tests/test_hl_into_lab_days.py unless named) |
|---|---|---|
| F1 | copy each part byte for byte into lab_days/day=D, sha per file equal | test_known_example1_planted_day, test_property_copy_is_byte_equal, test_real_example1_20261210 |
| F2 | from 20261027: WAIT exit 3, write nothing, when RESULT_D.tsv is missing, its last line is not rc 0 BUILT, or BUILT_D.ok is missing; any day: WAIT exit 3 when live_hl lacks a part's index.json | test_planted_stopped_result, test_planted_last_line_stopped_after_built, test_planted_rc_not_zero, test_planted_result_missing, test_planted_built_ok_missing, test_planted_live_day_missing, test_planted_one_live_part_missing, test_real_example2_20261105 |
| F3 | refuse before any write when the byte sum is over cap or free space would fall under floor | test_known_cap_edge, test_known_floor_edge |
| F4 | an equal part is not rewritten (REFUSED: already in lab_days, equal, code 0); a different one refuses the day, exit 2, nothing written | test_known_equal_part_skipped, test_known_second_run_changes_nothing, test_planted_different_part, test_planted_one_byte_differs |
| F5 | refuse a day before 20261025, exit 2, naming the 26 Oct write | test_planted_day_before_first, test_real_example3_20261024 |
| F6 | leave every non-HL index.json unchanged and count them | test_planted_only_hl_folders_written, test_extra_other_parts_same_counts_after (test_extra_survivors.py) |
| F7 | write one receipt parquet per day, five rows, columns of answers.toml | test_known_receipt_columns, test_recount_receipt_against_stores |
| F8 | a list: a 3 day goes on, a 2 day stops it and later days get not-run receipts; run exit 2 over 3 over 0 (ruling 4) | test_known_list_0_3_2_stops, test_known_list_0_and_3_exit_3, test_known_list_all_0, test_property_list_exit_and_stop |
| F9 | 20261025 and 20261026 need no RESULT file and no BUILT_D.ok, only the five live_hl parts (ruling 5) | test_known_first_allowed_day_20261025, test_extra_hl_job_empty_before_result_days (test_extra_survivors.py) |
| F10 | argument faults (bad day, bad path, bad --parts, OUT_DIR a file, receipt already there) exit 2 before any day | test_planted_bad_day, test_planted_bad_path, test_planted_receipt_already_there, test_extra_bad_parts, test_extra_out_is_a_file |
### 3.2 Non-functional
| id | need | target | measured by |
|---|---|---|---|
| N1 | speed | under 30 s a day (Design) | test_speed_planted_day, real test time |
| N2 | memory peak | under 200 MB: files are copied in 1 MB chunks, never loaded | real test |
| N3 | disk written per run | the day parts, at most cap 0.5 GB, plus a receipt under 1 MB | receipt bytes |
| N4 | cores | 1 | - |
| N5 | same output every time | a second run writes no part and changes nothing | test_known_second_run_changes_nothing |
| N6 | availability | N/A: a batch job, not a service | - |
| N7 | atomic placing | a reader never sees half a part: tmp folder beside the target, fsync per file, then os.replace (B3 outside row) | test_property_copy_is_byte_equal |
| N8 | live_hl never changed | read only | test_planted_live_hl_not_changed |
### 3.3 Constraints
The Mac disk holds lab_days (258 GB free, 9-16 GB back-fill, ASK.md lab owner facts); Python of testlab/.venv with pyarrow 25.0.0 (B3 libraries row); imports limited to the B4 list.
### 3.4 Owner laws that apply
Raw data never changed and nothing read from 1 Jun 2026 on as market data (builder role); HL values copied, never recomputed (Design); never overwrite (ASK.md, Not its job).

## 4. Context
```
 hl.sh (RESULT_D.tsv, live_hl/days/day=D)  -->  [ hl_into_lab_days ]  -->  lab_days/day=D/X1.HL*  +  receipt parquet  -->  lab3 readers, Baker
```
| neighbour | direction | what passes | contract | owner seat |
|---|---|---|---|---|
| notes/hl/RESULT_D.tsv | in, from 20261027 | last line: job rc N time verdict | text, whitespace split | Metric_Production |
| notes/built/BUILT_D.ok | in, from 20261027 | the file exists | text | Daily_Build |
| live_hl/days/day=D | in | five part folders | lab3 edition 3, index.json | Metric_Production |
| lab_days/day=D | in and out | HL part folders written, others hashed | lab3 edition 3 | TESTLAB |
| OUT_DIR | out | hl_into_lab_days_D.parquet | answers.toml output_row | Baker reads |

## 5. Data
### 5.1 Inputs
| input | setting key | path | format | size | checked how | rebuild if missing |
|---|---|---|---|---|---|---|
| RESULT_D.tsv | --results-dir | RESULT_D.tsv | tsv text | under 1 KB | read_result: last non-empty line, 5+ words, word 2 rc, word 3 0, last word BUILT | hl.sh run, by Baker |
| BUILT_D.ok | --built-dir | BUILT_D.ok | text | under 1 KB | is_file only (the part count is not read) | nightly build |
| live_hl day | --live-hl | day=D/PART | lab3 edition 3 | 361,712 KB for 20261210 (ruling 1) | every PART/index.json present | hl.sh run |
| lab_days day | --lab-days | day=D | lab3 edition 3 | - | HL parts absent or equal; created if absent | nightly build |
### 5.2 Outputs
| output | where | format | fields | who reads it |
|---|---|---|---|---|
| HL part folders | lab_days/day=D/PART | lab3, copied as is | as in live_hl | lab3 readers |
| receipt | OUT_DIR/hl_into_lab_days_D.parquet | parquet (SCHEMA in src) | day, part, verdict, bytes, index_json, codes, other_parts_same, hl_job, sha16, rules_version | Baker |
### 5.3 Time
A day is the folder name YYYYMMDD, UTC; whole folders are copied, so no clock edge inside a day applies. No lookahead: the tool computes nothing from values.
### 5.4 Empty values and refusals
| case | word written | never |
|---|---|---|
| source missing | WAIT: the reason, bytes 0, codes 0, hl_job empty | a copy |
| refused | REFUSED: the reason, nothing written for day D, bytes 0, codes 0 | a partial day |
| equal part there | REFUSED: already in lab_days, equal (day code 0) | a rewrite |
| day after a 2 day in a list | REFUSED: not run, the list stopped at day S, bytes 0 | a write (ruling 4) |

## 6. Design
### 6.1 Layers (functions as named in src/hl_into_lab_days.py)
| layer | holds | input | output | contract |
|---|---|---|---|---|
| L1 arguments | parse_day, get_args, ArgFault | the command line | days, roots, parts, cap, floor, out | the only place a path enters; faults exit 2 |
| L2 readers | read_result, files_of, sha256_file, hash_part, read_index, other_index_sha | paths | values as stored | read only |
| L3 one day | run_day, blank | L2 values | (code, five rows) | gates in order: first day, RESULT and BUILT_D.ok (from FIRST_RESULT_DAY), live parts, existing parts, cap, floor; writes only after every gate passed |
| L4 writer | copy_part, write_receipt | gated parts | files | only HL part folders named in --parts; flock on the tool's own file, so no lock file lands in lab_days |
| L5 entry | main | arguments | receipts, exit code | days in order; a 3 day goes on, a 2 day stops the list and later days get not-run receipts; run exit 2 over 3 over 0 (D7) |
### 6.2 Components
One module src/hl_into_lab_days.py. Constants: FIRST_DAY 20261025, FIRST_RESULT_DAY 20261027 (ruling 5 point 3), WRITE_26OCT, CHUNK 1 MB, DAYS_IN_MONTH, SCHEMA.
### 6.3 The quantity register
| quantity | defined in | unit | inputs |
|---|---|---|---|
| bytes | hash_part | bytes | file sizes of a part |
| sha16 | hash_part | hex | sha256 over the part files in path order, first 16 hex |
| codes | read_index | count | keys of index.json readings, read from the lab_days copy after writing |
| other_parts_same | run_day | count | non-HL index.json sha256 before and after |
| rules_version | read_index | text | index.json format edition and rule, e.g. "3 C1 as-of" |
### 6.4 Processes, threads and limits
One process, one thread; the runner job holds the kill limit.
### 6.5 Errors, refusals and exit codes
| situation | what the tool does | exit |
|---|---|---|
| bad argument, receipt already there | refuses before any output | 2 |
| source missing | WAIT rows, nothing copied | 3 |
| refused (cap, floor, different part, day before 20261025) | REFUSED rows, nothing copied | 2 |
| copy fails midway | the tmp folder is removed (finally), no part placed | error |
| done or all equal | COPIED / equal rows | 0 |
### 6.6 Speed and memory design
shutil.copyfileobj per file in 1 MB chunks, fsync per file; hashes read in 1 MB chunks; no cache.
### 6.7 Same output every time
Parts in --parts order, files sorted by path; no wall clock in the receipt.
### 6.8 Extension
A new HL part is one more name in --parts; no code change.

## 7. Interfaces
### 7.1 The one command
testlab/.venv/bin/python -B testlab/tools/hl_into_lab_days/src/hl_into_lab_days.py --day D [--day D2 ...] --results-dir RESULTS_DIR --built-dir BUILT_DIR --live-hl LIVE_HL_DAYS --lab-days LAB_DAYS --parts X1.HLFLOWX,X1.HLLIQX,X1.HLPOSM,X1.HLPOSX,X1.HLPX --cap-bytes CAP --floor-bytes FLOOR --out OUT_DIR. Real values: --results-dir ${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/team/LAYERS/notes/hl, --built-dir ${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/team/LAYERS/notes/built, --live-hl ${HOME_DIR}/volat_store/live_hl/days, --lab-days ${HOME_DIR}/volat_store/lab_days, --cap-bytes 500000000, --floor-bytes 150000000000 (decisions.toml, cap and floor). Days are arguments, parts are a caller setting (Design, Generic). One --day for the nightly step, a list for the back-fill (ask, Job). It is filed as a build job in the runner, never run by hand (ask, Not its job). Exit 0 done, 2 refused, 3 source missing (Design, Meanings decided 2); with several days every day is tried and the run exits with the largest code of its days, 3 over 2 over 0, so a WAIT is never hidden by a refusal (ask, Example 2: the other days of the back-fill go on). A bad argument or an OUT_DIR receipt already there for a day exits 2 and writes nothing.

(The command above is answers.toml's, word for word. Its list sentence is superseded by ruling 4, which the code follows: a 2 day stops the list and the run exits 2 over 3 over 0; see section 19.)
### 7.2 Files other tools read
The receipt columns as in answers.toml output_row.
### 7.3 TOOL.json
N/A: the test lab keeps the contract in answers.toml.

## 8. Implementation
### 8.1 Language, runtime and packages
| item | version | pinned where |
|---|---|---|
| Python | testlab/.venv | testlab |
| pyarrow | 25.0.0 | testlab/.venv (B3) |
### 8.2 Code rules
docs/CODING.md and the R1-R15 rules (B2); run with -B; pyright and ruff clean via testlab/k check.
### 8.3 Shared code and copies
N/A: no copied code; the lab3 writer pattern (tmp, rename, lock) is rebuilt from the standard library (B3 lab_tools row, adapt).

## 9. Where everything is placed
### 9.1 The home
testlab/tools/hl_into_lab_days: SCOPE.md, READ_BACK.md, ARCHITECTURE.md, answers.toml, decisions.toml, src/hl_into_lab_days.py (the one source file), tests/ (tester8).
### 9.2 Outside the home
| what | where |
|---|---|
| receipts | OUT_DIR given by the runner job |
| parts | lab_days/day=D (a scratch lab_days in every test and trial, rulings 6 and 7) |

## 10. Settings
| key | meaning | example | required |
|---|---|---|---|
| --day | a UTC day, repeated | 20261210 | yes |
| --results-dir, --built-dir, --live-hl, --lab-days | store roots, each must be a folder | answers.toml | yes |
| --parts | HL part names, comma list, no '/' or leading '.' | X1.HLFLOWX,X1.HLLIQX,X1.HLPOSM,X1.HLPOSX,X1.HLPX | yes |
| --cap-bytes, --floor-bytes | limits | 500000000, 150000000000 | yes |
| --out | receipt folder, made if absent | a run folder | yes |

## 11. Running it on the Mac
### 11.1 Runner job
Filed by the tick after the HL step, or by the keeper for the back-fill (ASK.md); writes lab_days/day=D and OUT_DIR, at most 0.5 GB a day, 1 core.
### 11.2 Live services
N/A: batch only.

## 12. Tests
### 12.1 Unit tests per layer
Planted live_hl and lab_days roots in tmp_path, written by tester8: tests/test_hl_into_lab_days.py (known, planted, property, recount, speed, real), tests/test_extra_lines.py and tests/test_extra_survivors.py (T3).
### 12.2 Proof of meaning
test_real_example1_20261210 copies the real day=20261210 into a scratch lab_days and recounts each part's codes and file sha against live_hl; test_real_example2_20261105 and test_real_example3_20261024 run the other two examples on the real stores. Proven at T3, receipt testlab/tools/hl_into_lab_days/.keeper/state.json (runs).
### 12.3 Guards
| guard | proves | how |
|---|---|---|
| other parts | nothing else touched | non-HL index.json sha before and after |
| cap and floor | no write when refused | shutil.disk_usage monkeypatched |
| mutants | tests catch faults | the keeper mutmut run at T3 |
### 12.4 Change and refactor gate
N/A: first edition.
### 12.5 Performance
test_speed_planted_day, and the real test times one day against 30 s.

## 13. Release and install
The keeper steps B8 (register) and the lab release; N/A beyond them in the test lab. Steps passed: T3 10:42:46Z and V1 10:48:52Z (ASK.md ruling 7), receipt testlab/tools/hl_into_lab_days/.keeper/state.json; X1 trial run exit 0 with five COPIED rows into a scratch lab_days, receipt .keeper/x1_trial_20261212T105215Z.json (ruling 7 point 1).

## 14. Operations
### 14.1 Watching it
Baker reads each receipt in the morning duty (ASK.md).
### 14.2 Failure modes
| failure | how seen | what happens | what to do |
|---|---|---|---|
| HL not built | WAIT exit 3 | nothing written | Baker files the HL re-run |
| disk low | REFUSED floor, exit 2 | nothing written, list stops | free space |
| part differs | REFUSED exit 2 | nothing written, list stops | old_day_part_swap |
### 14.3 Runbook
The command of section 7.1 with one --day, or a day list for the back-fill.

## 15. Safety
Writes only the HL part folders named in --parts under lab_days/day=D, never deletes a placed part, never changes live_hl.

## 16. Documents of the tool
| file | holds |
|---|---|
| SCOPE.md | what it is and is not |
| ARCHITECTURE.md | this file |
| answers.toml, decisions.toml | the contract and its decisions |
| src/hl_into_lab_days.py | the code |

## 17. Decisions
| id | decision | source |
|---|---|---|
| D1 | cap 500000000 bytes, floor 150000000000 bytes (decimal GB, ruling 1's words) | a message of the owner (ruling 1) |
| D2 | from 20261027, copy only a day with last RESULT rc 0 BUILT, BUILT_D.ok and every part; else WAIT exit 3, no re-run filed | same cmsg (ruling 1) |
| D3 | 25 and 26 Oct copied with no hl.sh run and no RESULT file, on their five live_hl parts alone; FIRST_RESULT_DAY 20261027 is a named setting | same cmsg (rulings 2 and 5) |
| D4 | equal part skipped (REFUSED: already in lab_days, equal), different part exit 2 | Design Meanings 1 |
| D5 | exits 0, 2, 3 per day | Design Meanings 2, same cmsg |
| D6 | no day before 20261025; the REFUSED reason names the 26 Oct write (write.py 4b7329b4ffebfe0e) | Design Request, same cmsg |
| D7 | day list: a 3 day goes on, a 2 day stops the list (later days REFUSED: not run), run exit 2 over 3 over 0, argument faults exit 2 first | same cmsg (ruling 4) |
| D8 | tests and trials write only a scratch lab_days; X1 uses an empty one | same cmsg (rulings 6 and 7) |

## 18. Words used
| word | means |
|---|---|
| part | one folder lab_days/day=D/X1.HL* with index.json and block files |
| equal | same file paths and same sha256 per file |
| WAIT | source missing, exit 3 |
| codes | keys under readings in a part index.json |

## 19. Risks, open questions, what to revisit
| item | kind | when decided | who |
|---|---|---|---|
| answers.toml command still says largest code, 3 over 2 over 0, every day tried; ruling 4 (D7) replaces it and the code follows ruling 4; answers.toml should be brought in line when the contract is next opened | risk | next edition | lab owner |
| rules_version: index.json has no key of that name; format edition and rule are used | question | open | judge or lab owner |
| equal part verdict word: the ask allows COPIED or REFUSED only, so an equal part is "REFUSED: already in lab_days, equal" with day code 0 | question | open | judge or lab owner |
| the design names the lab3 writer; it is not importable here (B3, B4), so the copy is built from the standard library | risk | open | lab owner |

## 20. Release checklist
- [x] Every section filled or N/A with its reason
- [x] Every requirement has a test (section 3.1)
- [x] Guards pass, mutants caught (T3)
- [x] Proof of meaning on day 20261210 equal (test_real_example1_20261210)
- [x] Performance under 30 s a day (test_speed_planted_day)
- [x] Docs up to date (B8)
- [ ] Reviews answered: section 19 items open
