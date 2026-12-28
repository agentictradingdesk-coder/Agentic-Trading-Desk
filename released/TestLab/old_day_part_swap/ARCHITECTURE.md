# ARCHITECTURE: old_day_part_swap V0.1 (builder3, 8 Dec 2026; status: DRAFT)

## 1. Identity
| field | value |
|---|---|
| tool | old_day_part_swap (testlab/tools/old_day_part_swap) |
| version | V0.1 (first edition, no CHANGELOG yet) |
| area | TestLab (a build command of the Daily_Build, asked by baker) |
| owner seat | builder3 (build), the step keeper holds the steps |
| reviewers | the keeper's independent reviewer at each step, the tester at T2 and T3 |
| status | DRAFT |
| asked by | Baker 8 Dec 2026 13:19Z, changed 13:45Z after the lab owner's design (message 20261208T134421Z_labowner_e7af58); no owner's words for this tool itself (ASK.md Requester) |
| related | adapts the swap order of lab3/write.py write_part (PCT_V1_5, l.437-444, l.486-503), reads blocks back by lab3/days.py Days.block's own method (l.191-202, pyarrow lz4 codec, ruling old_day_part_swap_4) and is_part (l.93), runs built_marker_v2.py run(D) after a swap on a marked day; read by baker repair step "swapped" (items 2 and 6) |

## 2. Purpose and scope
### 2.1 The question it answers
Swap one part of one old, already built day D in lab_days, with every part of D that reads it, for the same parts made in a test root, only when the compare file's line for D allows it; old parts are set aside, never deleted (ASK.md Job).
### 2.2 What it does NOT do
It does not make parts (the maker: posx_late_days_v1.sh, PRICE_V1_2), does not judge the compare (Baker at "compared"), never deletes an old part, never swaps more than the named parts of one day, never a day not built or being built, never runs by hand (ASK.md Not its job; SCOPE.md).
### 2.3 Users and how they use it
| user | how (runner job, page, chain, live service) | what they read |
|---|---|---|
| baker | one build job per day in the runner, repair step "swapped" (BAKER_PROCEDURES P6) | RECEIPT.parquet: verdict, aside, other_parts_same, index_json |
### 2.4 Done means
Item 2: the 55 days of COMPARE_ALL.txt, one call each naming X1.POSX, PCT and BAND.X1.POSX, every receipt row SWAPPED with other_parts_same = other_parts_total and index_json yes, each old part in aside; a recount of X1.POSX.S13/S14 ZEC gives the compare's numbers (20251201: 1440 and 1440). Each job under 30 s, limit 300 s (ASK.md Accepted when, Speed budget).

## 3. Requirements
### 3.1 Functional (numbered; each one tested, section 12)
| id | the tool must | test |
|---|---|---|
| F1 | refuse when the compare has no line for D, a field on it is not a reading code of a named part, emptied is not 0, or the lab part's index.json is newer than the compare; one reason naming every compare fault (Example 3: no line for 20261207, names X1.POSX not PRICE) | the tester's Example 3 test |
| F2 | refuse a new_root with a path component holding aside or .tmp_, or with zero or two day=D/part folders with index.json, or an index whose day or part does not match | Example 2, Example 1(b) |
| F3 | refuse a day not built: no lab_days/day=D, a named part without index.json, or neither BUILT_D.ok nor every part folder passing is_part | T2 planted days |
| F4 | refuse when a part of D whose index inputs name a swapped part is not in the call, naming them | Example 1(c) |
| F5 | refuse when a .lock_part is held (flock LOCK_EX or LOCK_NB fails), releasing every lock taken | T2 planted held lock |
| F6 | copy each new part byte for byte to part.tmp_stamp, read every block back as Days.block does (sha16 against the index, lz4 decompress to the index's shape), with pyarrow's lz4 codec (ruling old_day_part_swap_4); on a failed read remove only that tmp and refuse | T2 planted bad block |
| F7 | swap: part to part.aside_stamp, part.tmp_stamp to part, one stamp per call; then built_marker_v2 run(D) when BUILT_D.ok exists | Example 1(a) |
| F8 | a refusal changes nothing in lab_days or the built folder (byte-identical) | each planted fault |
| F9 | write the receipt parquet last, one row per named part | every test |
### 3.2 Non-functional (each with a number and how it is measured)
| id | need | target | measured by |
|---|---|---|---|
| N1 | speed | one call under 30 s, limit 300 s (ASK.md Speed budget) | the tester's `time` at T3 |
| N2 | memory peak | N/A: files are copied, not loaded; no number in the ask | none |
| N3 | disk written per run | the size of the named parts (copies) plus one small parquet | T3 |
| N4 | cores | 1 | none |
| N5 | same output every time | the same verdicts and sha16 on the same inputs; stamp differs by design | T2 |
| N6 | availability (live services only) | N/A: not a live service | none |
| N7 | never delete | every old part kept as part.aside_stamp | T2 |
### 3.3 Constraints
testlab/.venv/bin/python -B with the B4 imports only: pyarrow, pyarrow.parquet, and the standard library. lz4 is not installed, so blocks are read back as Days.block does (days.py l.191-202: sha16 against the index, lz4 decompress to the index's shape), with pyarrow's Codec('lz4') (ruling old_day_part_swap_4). tmp, aside and part sit in the same day folder (one file system, so rename works).
### 3.4 Owner laws that apply (quote each with its date)
read and write as fast as possible, read the data once, fast formats only, parquet, no text (R15, R15b). : all tools made for real cases (REAL DATA). Never delete: old parts go to aside (ASK.md Rules, R12 as in PRICE_V1_2 meaning 5).

## 4. Context
```
 NEW_ROOT/.../day=D/<part> + COMPARE_FILE + LAB_DAYS/day=D + BUILT_DIR/BUILT_D.ok
   -->  [ old_day_part_swap ]  -->  LAB_DAYS/day=D/<part> (new), <part>.aside_stamp (old), RECEIPT.parquet  -->  baker
```
| neighbour | direction | what passes | contract (file, schema, sha16) | owner seat |
|---|---|---|---|---|
| test root (maker output) | in | the new part folders | index.json + lz4 blocks, answers.toml input 2 | the maker |
| compare file | in | the line for D | text, answers.toml input 3 | the maker / baker |
| lab_days day=D | in and out | part folders, .lock_part | answers.toml input 1 and 5 | the build |
| BUILT_DIR | in and out | BUILT_D.ok presence, rewritten by built_marker_v2 | answers.toml input 4 | the build |
| RECEIPT.parquet | out | one row per named part | answers.toml output_row | baker |

## 5. Data (research-tool-design 0c)
### 5.1 Inputs (every one; data is never copied into the home, H8)
| input | setting key | path (relative to its root) | format, edition | size | checked how before start | rebuild if missing |
|---|---|---|---|---|---|---|
| lab day | --lab-days | day=D/part (index.json + blocks) | lab3 | one part, e.g. X1.POSX 56 lz4 files | is_part, sha16 of every index.json | N/A: the build |
| new parts | --new-root | any depth .../day=D/part | lab3 | the same | exactly one folder per part, index day and part match | the maker |
| compare | --compare | the given file | text line per day | 55 lines | one line for D | the maker |
| built marker | --built | BUILT_D.ok | presence | tiny | exists or every folder is_part | the build |
### 5.2 Outputs
| output | where (OUT, never inside the home or volat_release) | format | fields (DATA_DICTIONARY.tsv) | who reads it |
|---|---|---|---|---|
| RECEIPT.parquet | --out | parquet | day, part, verdict, reason, aside, other_parts_same, other_parts_total, index_json, new_index_sha16, old_index_sha16, dependents, compare_line, marker_rc, stamp (answers.toml output_row) | baker |
| swapped parts | --lab-days day=D | lab3, byte copies | as the maker wrote them | the build's readers |
### 5.3 Time
A day is the folder day=D, the UTC day YYYYMMDD; the tool reads no time inside blocks, so no day edge applies. The only clocks are the compare file's and the lab index.json's mtime (F1) and the call stamp %Y%m%dT%H%M%S%fZ (UTC) in aside names and the receipt. Lookahead: N/A, a copy of parts already built.
### 5.4 Empty values and refusals
| case | word shown / written | never |
|---|---|---|
| any refusal | REFUSED rows, reason text, aside empty, marker_rc -1 | a partial swap |
| day with no marker | marker_rc -1, no marker written | a new BUILT_D.ok |
| no compare line | compare_line empty | a guessed line |

## 6. Design
### 6.1 Layers (calls go down only; each layer one job)
| layer | holds | input | output | contract (each a test, section 12.3) |
|---|---|---|---|---|
| L1 settings | parse_args | the command line | paths, day, parts | no path in the code (R7, R13) |
| L2 readers | read_compare_line, find_new_parts, day_index_sha, read_index | paths | values as stored | read only |
| L3 checks | check_compare, check_new_root, check_built, check_dependents | readers' values | a reason or none | first failing group is the reason (decisions.toml) |
| L4 writers | take_locks, copy_and_read_back, swap_parts, run_marker, write_receipt | checked parts | lab_days changes, receipt | tmp then aside then rename; receipt last |
| L5 entry | main | arguments | exit 0 / 2 | a refusal changes nothing |
### 6.2 Components
```
main -> parse_args -> read_compare_line -> check_compare -> find_new_parts -> check_new_root
     -> day_index_sha (before) -> check_built -> check_dependents -> take_locks
     -> copy_and_read_back (as Days.block, pyarrow lz4) -> swap_parts -> release locks
     -> day_index_sha (after) -> run_marker (if BUILT_D.ok) -> write_receipt
```
### 6.3 The quantity register (one definition each)
| quantity | defined in (function) | unit | inputs | card / catalog name |
|---|---|---|---|---|
| other_parts_same | old_day_part_swap.count_same | count | index sha16 before and after | other_parts_same |
| dependents | old_day_part_swap.check_dependents | names | inputs keys part or D/part | dependents |
| index sha16 | lab3 days.sha16_file | text | index.json | new_index_sha16, old_index_sha16 |
### 6.4 Processes, threads and limits
One process; one child for built_marker_v2 run(D) (subprocess, its rc in the receipt). Locks are released in a finally block. The runner's job limit stops a hung call.
### 6.5 Errors, refusals and exit codes
| situation | what the tool does | exit code / word | logged where |
|---|---|---|---|
| a missing input or a failed check | REFUSED rows, nothing changed in lab_days | 2 | the receipt reason |
| a failed block read back | removes only that tmp folder, REFUSED | 2 | the receipt reason |
| done | every named part SWAPPED | 0 | the receipt |
### 6.6 Speed and memory design
The compare file is read once and only D's line kept; each new part is read once (its copy, shutil.copy2 per file); each index.json of the day hashed once before and once after; one parquet write at the end. No cache.
### 6.7 Same output every time
Receipt rows in the call's part order; dependents sorted and comma joined; no wall clock but the stamp.
### 6.8 Extension
N/A: generic over any day, part and test-root layout (ASK.md Generic); no code change for a new part.

## 7. Interfaces
### 7.1 The one command
| subcommand | does | arguments (each with its rule) | writes | exit codes |
|---|---|---|---|---|
| check | N/A: no subcommands | none | nothing | none |
| units | N/A: tests run by testlab/k test | none | nothing | none |
| run | testlab/.venv/bin/python -B testlab/tools/old_day_part_swap/src/old_day_part_swap.py --day D --part PART [--part PART ...] --new-root NEW_ROOT --compare COMPARE_FILE --lab-days LAB_DAYS_ROOT --built BUILT_DIR --out RECEIPT.parquet | as answers.toml command | lab_days day=D, RECEIPT.parquet | 0 / 2 |
| read | N/A: the parquet is read by baker | none | nothing | none |
| submit | N/A: the build runner files the job (design meaning 7) | none | nothing | none |
The card's one command, word for word (answers.toml command):

testlab/.venv/bin/python -B testlab/tools/old_day_part_swap/src/old_day_part_swap.py --day D --part PART [--part PART ...] --new-root NEW_ROOT --compare COMPARE_FILE --lab-days LAB_DAYS_ROOT --built BUILT_DIR --out RECEIPT.parquet. Every path is an argument, none is written in the code (R7): for the real lab --lab-days ${HOME_DIR}/volat_store/lab_days and --built ${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/team/LAYERS/notes/built; tests give a planted lab_days root and a planted built folder (ASK.md design, Generic: proven on a planted lab_days root, not the live one). It runs as one build job per call in the build runner, the job lock being the part lock of design step 6, never by hand (design meaning 7). Exit 0 when every named part is SWAPPED, exit 2 on a refusal (the receipt is written either way); a refusal changes nothing in --lab-days or --built (proven at T3, receipt receipts/receipts.parquet; real days at V1, the same receipt)

src/ holds one file: src/old_day_part_swap.py (the whole tool, layers L1-L5 of section 6.1).
### 7.2 Files and APIs other tools read
RECEIPT.parquet with the columns of 5.2: text columns, other_parts_same, other_parts_total and marker_rc int64.
### 7.3 TOOL.json
N/A: the test lab keeps the command in answers.toml and the keeper card.

## 8. Implementation
### 8.1 Language, runtime and packages
| item | version | pinned where | licence |
|---|---|---|---|
| Python | testlab/.venv | testlab/.venv | PSF |
| pyarrow | 25.0.0 | testlab/.venv | Apache-2.0 |
### 8.2 Code rules
docs/CODING.md and the keeper rules: no machine path or day in code (R7, R13), run with -B, pyright and ruff clean, small named functions with docstrings.
### 8.3 Shared code and copies (H1-H3, H17, 0d)
N/A: write.py's swap order is re-written, not copied; lab3 days.py and built_marker_v2.py are loaded or run from their released paths given as arguments (B3 rows).

## 9. Where everything is placed
### 9.1 The home (dev tree: testlab/tools/old_day_part_swap)
```
old_day_part_swap/  ASK.md SCOPE.md ARCHITECTURE.md answers.toml decisions.toml  src/old_day_part_swap.py  tests/ (the tester's)
```
### 9.2 Outside the home
| what | where |
|---|---|
| run folders, ledger | --out, the receipt the build job names |
| caches | N/A: none |
| live outputs (services) | N/A: none |
| runner jobs | the build runner's job file per call (design meaning 7) |

## 10. Settings
| key | meaning | example | required |
|---|---|---|---|
| --day | the day D | 20251201 | yes |
| --part | a part to swap, repeated | X1.POSX | yes |
| --new-root | the test-root day folder | ${DATA_DRIVE}/judge_scratch/work_LAYERS/test_roots/posx_late_20261205/day_20251201 | yes |
| --compare | the compare file | .../posx_late_20261205/COMPARE_ALL.txt | yes |
| --lab-days | the lab days root | ${HOME_DIR}/volat_store/lab_days | yes |
| --built | the built markers folder | ${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/team/LAYERS/notes/built | yes |
| --out | the receipt parquet | RECEIPT.parquet | yes |

## 11. Running it on the Mac
### 11.1 Runner job
One build job per call in the build runner, like the nightly PRICE job (RUN/Q_DL2); the job's lock is the part lock (design meaning 7). The job text is the runner's, not this tool's.
### 11.2 Live services (if any)
N/A: not a live service.

## 12. Tests (written first; small, planted, seconds; run by `units`)
### 12.1 Unit tests per layer
| layer | test file | planted data | checks | runs in |
|---|---|---|---|---|
| all | the tester's tests/ (T2, never read before B7) | a planted lab_days root with one marked and one unmarked day, two parts not in the examples | F1-F9 | testlab/k test |
### 12.2 Proof of meaning
After a swap the lab day's parts equal the test root's file for file (sha16); a recount of X1.POSX.S13/S14 ZEC gives the compare's 1440 and 1440 for 20251201 (ASK.md Accepted when).
### 12.3 Guards (each contract of section 6 as a test)
| guard | proves | how |
|---|---|---|
| paths | no machine path in code | keeper level 1 (R13) |
| byte-identical refusal | a refusal changes nothing | sha of every file before and after each planted fault |
| type check | zero errors | pyright in testlab/k check |
| mutants | the tests catch planted faults | mutmut at T3 |
### 12.4 Change and refactor gate
N/A: first edition.
### 12.5 Performance
Timed at T3 on one real day copy (X1.POSX, 56 lz4 files), under 30 s.

## 13. Release and install (H20-H22, the seven steps of H21)
| step | command | where | proof |
|---|---|---|---|
| 1 change | B7 build | testlab/tools/old_day_part_swap | testlab/k test |
| 2 edition | B8 register | the keeper | receipts/receipts.parquet |
| 3 install | the owner's release | released by the owner | N/A for the builder |

## 14. Operations
### 14.1 Watching it
Baker reads each job's receipt and moves the repair item to "swapped".
### 14.2 Failure modes
| failure | how it is seen | what happens | what to do |
|---|---|---|---|
| a reader not made in the test root | REFUSED, dependents not in the call | nothing changed | the maker makes it, then the compare covers it |
| the build is writing the part | REFUSED, the build is writing part | nothing changed | run after the tick |
| a block fails to read back | REFUSED | the tmp removed, lab part kept | remake the part |
| disk full | copy error, REFUSED | the tmp removed | free space |
### 14.3 Runbook
The command of 7.1 with the lab roots of section 10, one day per job, after Baker's "compared".

## 15. Safety
Never deletes an old part (aside); a refusal changes nothing; writes only lab_days day=D of the named parts, BUILT_D.ok through built_marker_v2 on a marked day, and the receipt. Real tests never write into the live lab_days.

## 16. Documents of the tool
| file | holds |
|---|---|
| ASK.md | the request, the lab owner's design and rulings 1 and 3 |
| SCOPE.md | what it is and is not |
| ARCHITECTURE.md | this file |
| answers.toml, decisions.toml | the contract and the decisions with sources |

## 17. Decisions (one row per decision; the reasoning kept)
| id | decision | options considered | why this one (trade-off) | consequence | owner ruling / date |
|---|---|---|---|---|---|
| D1 | a refused call writes one REFUSED row per named part, same reason | one row / one per part | ASK.md Output, design step 10 | all or none in the receipt | ruling old_day_part_swap_3, 8 Dec 16:16Z (cmsg 13:27:03Z, 06:50Z, 11:11:35Z) |
| D2 | check order: compare, new_root, built, dependents, lock, read back; every compare fault in one reason | other orders | ruling old_day_part_swap_1 (compare first, name both parts) | Example 3 one message | ruling 1, 8 Dec 14:50Z, adopted by ruling old_day_part_swap_3, 8 Dec 16:16Z (cmsg 13:27:03Z, 06:50Z, 11:11:35Z) |
| D3 | a compare field belongs to a part when it is a readings key of its new index.json | name prefix / readings key | design step 4, meaning 5 | generic over parts | ruling old_day_part_swap_3, 8 Dec 16:16Z (cmsg 13:27:03Z, 06:50Z, 11:11:35Z) |
| D4 | built = BUILT_D.ok, or every part folder is_part | marker only / marker or is_part | design meaning 1 | item 2 days are swappable | ruling old_day_part_swap_3, 8 Dec 16:16Z (cmsg 13:27:03Z, 06:50Z, 11:11:35Z) |
| D5 | the readers of the part are swapped in the same call, all or none | part alone / with readers | design meaning 2 | no STALE_INPUT | ruling old_day_part_swap_3, 8 Dec 16:16Z (cmsg 13:27:03Z, 06:50Z, 11:11:35Z) |
| D6 | new_root has one day=D/part, no aside or .tmp_ component | name rule / compare match | design meaning 3 | Example 2 refused | ruling old_day_part_swap_3, 8 Dec 16:16Z (cmsg 13:27:03Z, 06:50Z, 11:11:35Z) |
| D7 | built_marker_v2 run(D) after a swap on a marked day | keep / rewrite | design meaning 4 | marker matches the day | ruling old_day_part_swap_3, 8 Dec 16:16Z (cmsg 13:27:03Z, 06:50Z, 11:11:35Z) |
| D8 | compare gate: one line, emptied 0, fields of named parts, lab part not newer | thresholds / gate | design meaning 5 | the tool does not judge | ruling old_day_part_swap_3, 8 Dec 16:16Z (cmsg 13:27:03Z, 06:50Z, 11:11:35Z) |

## 18. Words used (one definition each)
| word | means |
|---|---|
| D | the UTC day YYYYMMDD of the folder day=D |
| part | a folder day=D/part with its index.json (is_part) |
| reader (dependent) | a part of D whose index inputs name a swapped part |
| aside | part.aside_stamp: the old part kept beside the day |
| stamp | the call's UTC time %Y%m%dT%H%M%S%fZ |

## 19. Risks, open questions, what to revisit
| item | kind (risk / question / revisit) | when it is decided | who |
|---|---|---|---|
| decisions D1-D8: sourced by ruling old_day_part_swap_3 (16:16Z), which adopts them word for word under the owner's cmsg of 13:27:03Z, 06:50Z and 11:11:35Z | revisit | decided at B6 | the lab owner |
| built_marker_v2.py is outside the sandbox; how the tool reaches it (path argument) is not in the command. Block read-back no longer loads days.py (ruling old_day_part_swap_4) | risk | B7 | the judge |
| item 6 days (20261207 on) are past 1 Jun 2026 | question | T2 | the tester and the keeper |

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
