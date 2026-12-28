# ARCHITECTURE: old_day_part_swap_v1_1 V1.1 (builder, 15 Dec 2026; status: B8 register, made equal to src/)

## 1. Identity
| field | value |
|---|---|
| tool | old_day_part_swap_v1_1 (testlab/tools/old_day_part_swap_v1_1) |
| version | V1.1, the next edition of OLD_DAY_PART_SWAP_V1_0 (${HOME_DIR}/volat_release/TestLab/old_day_part_swap/current) |
| area | TestLab (a repair command for Baker's item 6) |
| owner seat | builder (build), the step keeper holds the steps |
| reviewers | the keeper's independent reviewer at each step, the tester at T2 and T3 |
| status | B8 register (B7 08:25:56Z, T3 08:36:39Z, V1 closed 08:48:38Z, X1 closed 08:49:45Z, .keeper/state.json) |
| asked by | TESTLAB 15 Dec 2026 02:41Z, from the lab owner's notes ops/labowner/20261213T140100Z_for_testlab.md and 20261213T141333Z (ASK.md Requester); no owner's words for this tool itself |
| related | reads the roots made by day_rebuild_seller; reuses V1_0's swap order, lab3 days.py and tb.py, drt_state.py, drt_packs.py, raw_roll_year_v6.py, built_marker_v2.py (B4 imports); read by Baker (repair item 6) |

## 2. Purpose and scope
### 2.1 The question it answers
Put a whole row of consecutive rebuilt, ACCEPTED days into the store in one all-or-nothing stop, each day from its own root: lab parts, chain state, repaired feed files with UNION tables, build_raw copies and remade packs; then rewrite the BUILT markers and write one parquet receipt with old and new sha256 of every file (ASK.md Job, SCOPE.md).
### 2.2 What it does NOT do
It does not rebuild days (day_rebuild_seller) or judge them (Baker's verdicts are an input). It never deletes: parts go aside beside the day, every other old file into the old folder. It never runs beside a nightly build, its preparation, the raw roll or the hourly move. It does not write BUILT markers by hand (built_marker_v2 does). It does not change second names of replaced files, nor repaired files outside the next build's window (it only lists them) (SCOPE.md Not its job).
### 2.3 Users and how they use it
| user | how (runner job, page, chain, live service) | what they read |
|---|---|---|
| TESTLAB seat | the one command, first with --dry for the plan, then for real, between two nightly builds | stdout plan, RECEIPT.parquet |
| Baker | reads the receipt to move item 6 to swapped | RECEIPT.parquet: verdict, check |
### 2.4 Done means
On a planted three-day store every refusal of the lab owner's lists is shown before any change, a failure in the middle of the renames puts every old file back, and a full run leaves the store equal to the roots; then the real row 20261129..20261212 with --dry gives a plan with sizes and free room per disk, and the real run gives SWAPPED, SAME, LEFT_OUT_OF_WINDOW, LEFT_AS_STORED or LEFT_FOR_NIGHTLY for every file, every check PASS or SECOND_NAME_OLD_BYTES, the whole stop under 60 minutes (ASK.md Accepted when, Speed budget; rulings 1-9). V1 is the real --dry only; the real run is the TESTLAB seat's after V1 passed (ruling 7 decision 6).

## 3. Requirements
### 3.1 Functional (numbered; each one tested, section 12)
| id | the tool must | test |
|---|---|---|
| F1 | refuse a gap in the row, a day not ACCEPTED, or a row that does not end at the newest built day, worded "the row ends at D1, the newest built day is D2" | example 2, T2 |
| F2 | refuse a root without chain_state/CHAIN_STATE.tsv ("root of D has no chain_state/CHAIN_STATE.tsv"), without RECEIPT.parquet, without COMPARE_D.tsv, whose CHAIN_STATE.tsv misses a file the live WORK holds for D, or whose lab_days/day=D misses a live part that its COMPARE_D.tsv lists with a verdict other than NOT BUILT ("root of D misses the live part P"); a missing live part that COMPARE_D.tsv leaves out or names NOT BUILT stays as stored, verdict LEFT_AS_STORED, no part name in the code (ruling 6 decisions 2 and 3) | example 3, T2 planted COMPARE files |
| F3 | refuse an input sha16 in a new index.json that will not match the part standing after the swap, or a later stored day naming a swapped part | T2 |
| F4 | choose the feed files: RECEIPT input rows with a non-empty exchange (rows with an empty exchange are the root's own tables, never feed files; NOT_RECORDED_D.tsv is listed SAME, place fill, when the root copy has the store's sha256, else refused "root of D has another NOT_RECORDED_D.tsv", ruling 6 decision 1) inside STREAM_WINDOWS_V2.tsv for the next build whose sha256 differs from the live file; refuse two days naming other bytes for one file; list repaired files outside the window as LEFT_OUT_OF_WINDOW | T2 |
| F5 | take build_raw copies, packs found by stale_day_packs (remade by the nightly pack maker with DONE and fill), FILL and LATE receipts and UNION_FD_FD.tsv with .from.txt along; refuse a swapped file day with no UNION table in the root | T2 |
| F6 | check room per disk against --min-free-gb (default 100); refuse naming the short disk | T2 floor short on one disk |
| F7 | take the hourly move lock by mkdir (present: refuse "hourly move running (lock path)"), RAWROLL.lock, and check part locks and --busy-lock locks free; release only its own | T2 lock present |
| F8 | list every reason found before any change, one REFUSED row per day, exit 2, every store byte-identical | example 3, T2 |
| F9 | --dry: run every check, write PLANNED rows and disk rows, change nothing | T2, V1 real dry |
| F10 | copy everything beside its place under an unfinished name, read back by sha256 (files) and Days.block (parts), then rename; parts aside as .aside_stamp, other old files to the old folder; on a failure during renames put every old file back | T2 injected failure |
| F11 | resolve day=D by realpath once; swap inside the real folder; refuse and put back when the resolution changes | T2 day as link |
| F12 | list other hard links of a replaced file under --second-names with check SECOND_NAME_OLD_BYTES | T2 hard link |
| F13 | after the renames: built_marker_v2 run(D) per day, one lab3 read of the newest PCT, the dry raw roll check of the next day, the pack check of F14, receipt last | example 1, V1 |
| F14 | remake stale packs with the nightly's year_ready_v2.py (--pack-maker) and --ready-settings (two-column TSV, refused on a missing or unknown name, a path not on disk, or k equal to kf): before any change and on --dry run check --day N and refuse when a MISSING item's day (the READY tsv day column) is not N, worded "year ready check of N misses items before N: READY tsv path" (N's own items never refuse; check --day M is not run before the swap, ruling 9 decisions 1 and 2), keeping that MISSING list; stale packs with K and KF DONE markers, fire lists and trades fill go to the old folder; reader-day inside M's window SWAPPED after one make --day M, after it LEFT_FOR_NIGHTLY, before it LEFT_OUT_OF_WINDOW; then check --day M rc 0, check --day N with no new MISSING beyond LEFT_FOR_NIGHTLY; never make --day N; --out under OLD/ready; a failed make after the renames is exit 3 (ruling 7 decisions 2 and 3, ruling 9 decisions 2 to 4) | T2 planted year_ready script, planted roll of M's oldest reader-day |
### 3.2 Non-functional (each with a number and how it is measured)
| id | need | target | measured by |
|---|---|---|---|
| N1 | speed | whole stop under 60 minutes; the dry run measures one day's copy and multiplies (ASK.md Speed budget) | the dry plan's estimate and the real run's time |
| N2 | memory peak | N/A: files are copied in chunks, not loaded; no number in the ask | none |
| N3 | disk written per run | the size of every copy (parts, chain state, feed files, build_raw copies, packs), shown per disk in the dry plan, plus one parquet | dry plan disk rows |
| N4 | cores | 1 | none |
| N5 | same output every time | the same verdicts and sha256 on the same inputs; stamp differs by design | T2 |
| N6 | availability (live services only) | N/A: not a live service | none |
| N7 | never delete | every old file kept: parts aside, others in the old folder | T2 file count before and after |
### 3.3 Constraints
testlab/.venv/bin/python -B, pyarrow 25.0.0 and the standard library (hashlib, os.replace, shutil.disk_usage, fcntl). Every copy sits beside its place under an unfinished name, so the rename stays on one file system. WDBLACK had 135 GB free with the roots taking about 101 GB (ruling 3 facts); the floor is 100 GB per disk.
### 3.4 Owner laws that apply (quote each with its date)
the owner 7 Dec 2026 21:03Z: all tools made for real cases (REAL DATA). the owner 8 Dec 2026 06:51Z and 07:00Z: parquet out, no text table (R15). Never delete (ASK.md Not its job, R12). the owner 8 Dec 2026 06:50Z: the lab owner defines, the abilities implement (rulings 1-3).

## 4. Context
```
 ROW.tsv + VERDICTS.tsv + roots (lab_days, chain_state, RECEIPT.parquet, fu)
   == read by ==  [ old_day_part_swap_v1_1 ]
   == writes ==  LAB_DAYS day=D parts, WORK files, FEED_UNION files and UNION tables,
                 YEAR_ROOT build_raw and packs, BUILT markers (by built_marker_v2), OLD_DIR, RECEIPT.parquet
   == read by ==  Baker
```
| neighbour | direction | what passes | contract (file, schema, sha16) | owner seat |
|---|---|---|---|---|
| rebuild roots | in | parts, CHAIN_STATE.tsv, RECEIPT.parquet, fu files, UNION tables | answers.toml input 3 | day_rebuild_seller |
| verdicts file | in | ACCEPTED per day | answers.toml input 2 | Baker |
| LAB_DAYS | in and out | parts, index.json, .lock_PART | answers.toml input 4 | the nightly build |
| WORK | in and out | chain files of day D | answers.toml input 5 | the nightly build |
| FEED_UNION, YEAR_ROOT | in and out | feed files, UNION tables, build_raw copies, packs, RAWROLL.lock | answers.toml inputs 6-8 | feed and raw roll |
| BUILT_DIR | in and out | BUILT_D.ok via built_marker_v2 | answers.toml input 9 | the nightly build |
| RECEIPT.parquet | out | one row per file or part | answers.toml output_row | Baker |

## 5. Data (research-tool-design 0c)
### 5.1 Inputs (every one; data is never copied into the home, H8)
| input | setting key | path (relative to its root) | format, edition | size | checked how before start | rebuild if missing |
|---|---|---|---|---|---|---|
| row file | --row | one file | tsv day, root | 14 lines for item 6 | consecutive days | TESTLAB writes it |
| verdicts | --verdicts | one file | tsv day, verdict | 14 lines | ACCEPTED per day | Baker |
| root lab days | ROW.tsv root | lab_days/day=D/PART | lab3 | about 131 parts a day | every live part present, sha16 inputs | day_rebuild_seller |
| root chain state | ROW.tsv root | chain_state/CHAIN_STATE.tsv | tsv day path bytes sha256 from | 441 rows in root_20261209 | each file present, bytes and sha256 read back | day_rebuild_seller |
| root receipt | ROW.tsv root | RECEIPT.parquet | parquet | small | columns of the real sample | day_rebuild_seller |
| live lab days | --lab-days | day=D | lab3 | as above | realpath, part locks | the nightly |
| chain WORK | --work | the paths of CHAIN_STATE.tsv | npz, tsv as stored | per day | every live file listed in the root | the nightly |
| feed union | --feed-union | binance-futures, hyperliquid, UNION_FD_FD.tsv | csv.gz, tsv | per file | sha256 now | feed tools |
| year root | --year-root | build_raw, packs | as stored | per file | RAWROLL.lock, stale_day_packs | raw roll, pack maker |
| stream windows | --stream-windows | one file | tsv | small | file days of the next build | the nightly |
| root compare | ROW.tsv root | COMPARE_D.tsv | tsv one row per part with its verdict | about 131 rows | present; read for parts the root leaves out | day_rebuild_seller |
| pack maker | --pack-maker | year_ready_v2.py | python script | one file | on disk; check --day N with no MISSING item of a day before N | the nightly |
| ready settings | --ready-settings | one file | tsv name, value | 14 or 15 lines | names complete and known, paths on disk, k not kf | builder at B7: proof/ready_settings_real.tsv, written by proof/write_ready_settings.py with the 15 rows of ruling 8 decision 3 (12 paths OK on disk) |
| second names | --second-names | WL/feedday | hard links | small | nlink above 1 | none |
| built markers | --built | BUILT_D.ok | presence | tiny | newest built day | the nightly |
### 5.2 Outputs
| output | where (OUT, never inside the home or volat_release) | format | fields (DATA_DICTIONARY.tsv) | who reads it |
|---|---|---|---|---|
| RECEIPT.parquet | --out | parquet | day, place, path, link, verdict, reason, old_sha256, new_sha256, old_bytes, new_bytes, aside, check, stamp (answers.toml output_row) | Baker |
| swapped files and parts | the live stores named by arguments | as stored, byte copies | as the root holds them | the nightly's readers |
| old files | --old and part.aside_stamp | as they were | unchanged | nobody until Baker's two nightly builds pass |
### 5.3 Time
A day is the UTC day YYYYMMDD of a folder or file name; the tool reads no time stamp inside a file and no market row, so no minute edge applies. The only clock is the call stamp %Y%m%dT%H%M%SZ (UTC) in aside names and the receipt. Lookahead: N/A, it copies files already built.
### 5.4 Empty values and refusals
| case | word shown / written | never |
|---|---|---|
| any refusal | REFUSED rows with every reason, aside empty | a partial swap |
| a file with no old copy | old_sha256 empty, old_bytes -1 | a guessed sha |
| a repaired file outside the window, or a stale pack reader-day before M's window | LEFT_OUT_OF_WINDOW, nothing moved | a silent skip |
| a live part the root's COMPARE leaves out or names NOT BUILT | LEFT_AS_STORED, old_sha256 = new_sha256 | a refusal or a silent skip |
| a stale pack reader-day after M's window | LEFT_FOR_NIGHTLY, moved to the old folder | stale bytes under a DONE marker |
| a failed after check | check holds the reason, exit 3 | PASS |

## 6. Design
### 6.1 Layers (calls go down only; each layer one job)
| layer | holds | input | output | contract (each a test, section 12.3) |
|---|---|---|---|---|
| L1 settings | parse_args in src/row_swap.py | the command line | paths, floor, dry | no path in the code (R7, R13) |
| L2 readers | src/rs_read.py: is_day, read_pairs, read_row, read_verdicts, read_chain_state, read_receipt_inputs, read_windows, table_rows, read_compare, read_settings, ready_missing, has_data_rows, file_sha, part_files, part_sha, part_size, index_sha16, index_inputs, parts_of | paths | values as stored | read only |
| L3 checks and plan | src/rs_plan.py: classes Item and Ctx; arg, to_date, from_date, flock_free, take_locks, release_locks, newest_built_day, check_row, check_work_listed, left_as_stored, check_root, resolve_days, standing_sha16, check_inputs_sha16, feed_rows, in_window, live_file_sha, pick_feed_files, pick_union_and_fill, check_settings, pick_not_recorded, load_packs_module, pack_place, pick_packs, mount_of, check_room, nofile_room, take_part_locks, build_plan, hash_plan | readers' values | a plan or every reason | all reasons listed, nothing changed |
| L4 move | src/rs_move.py: class SwapError; to_move, stage_copies, read_back, guard_days, aside_path, move, rename_all, put_back, swap | the plan | the stores changed, or put back | unfinished name, read back, rename; all or nothing |
| L5 after and receipt | src/rs_after.py: second_names, rs_plan_moves, find_marker_tool, run_child, run_markers, read_newest_pct, dry_roll_check, next_day, ready_call, ready_before (check --day N before, the plan's refusal), before_pass, packs_aside, ready_after (make and check of M, check of N after), ready_row, ready_missing_new, planned_packs, to_row, refused_rows, write_receipt, exit_code | the moves | check texts, RECEIPT.parquet | receipt last |
| L6 entry | print_plan, plan, finish, main in src/row_swap.py | arguments | exit 0 / 2 / 3 | a refusal changes nothing |
### 6.2 Components
```
row_swap.main == parse_args == rs_read readers == rs_plan checks (every reason)
   == refused: write_receipt, exit 2
   == dry: write_receipt with PLANNED and disk rows, exit 0
   == else rs_move stage_copies, read_back, rename_all (put_back on failure)
   == rs_after run_markers, read_newest_pct, dry_roll_check, second_names, write_receipt
```
### 6.3 The quantity register (one definition each)
| quantity | defined in (function) | unit | inputs | card / catalog name |
|---|---|---|---|---|
| file sha256 | rs_read.file_sha | hex | the file bytes | old_sha256, new_sha256 |
| part sha256 | rs_read.part_sha | hex | sorted file names and file sha256 of the part | old_sha256, new_sha256 |
| bytes | rs_read.file_sha, rs_read.part_sha | bytes | file sizes | old_bytes, new_bytes |
| free room after | rs_plan.check_room | bytes | shutil.disk_usage minus copies per disk | disk rows |
### 6.4 Processes, threads and limits
One process; children for built_marker_v2 run(D), the nightly pack maker and the dry raw roll check (subprocess, their rc and reason in check). Locks are released in a finally block; the hourly lock folder is removed only when this call made it.
Open files (ruling 13): every part lock of every row day stays open for the whole stop (about 55 a day, about 770 for the real row). Before take_part_locks takes them, rs_plan.nofile_room counts the need (row days times .lock_ files found, plus a margin of 64, NOFILE_MARGIN) and, when the soft RLIMIT_NOFILE is below it, raises the soft limit to the need with resource.setrlimit; when the hard limit is below the need it refuses before any lock, "open-file limit H below the N files the part locks need" (exit 2), never an Errno 24 midway.
### 6.5 Errors, refusals and exit codes
| situation | what the tool does | exit code / word | logged where |
|---|---|---|---|
| any check of steps 1-5 fails | every reason listed, nothing changed | 2, REFUSED | the receipt reason |
| a copy fails to read back or a rename fails | every old file put back, unfinished copies removed | 2, REFUSED | the receipt reason |
| an after check fails | the swap stands, the reason in check | 3 | the receipt check |
| a year_ready make or check after the renames is not rc 0 | the swap stands, READY tsv named in check | 3 | the receipt check |
| done | every row SWAPPED, SAME, LEFT_OUT_OF_WINDOW, LEFT_AS_STORED or LEFT_FOR_NIGHTLY, checks PASS | 0 | the receipt |
### 6.6 Speed and memory design
Each file is hashed once while copying (chunked read, sha256 on the fly) and once on read back; the dry run times one day's copy and multiplies for the estimate. No cache.
### 6.7 Same output every time
Receipt rows sorted by day, place, path; reasons sorted; no wall clock but the stamp.
### 6.8 Extension
A new place is one reader in rs_read and one picker in rs_plan; no other file changes.

## 7. Interfaces
### 7.1 The one command
| subcommand | does | arguments (each with its rule) | writes | exit codes |
|---|---|---|---|---|
| check | N/A: no subcommands, --dry does the checks | none | nothing | none |
| units | N/A: tests run by testlab/k test | none | nothing | none |
| run | the command below | as answers.toml command | the stores, RECEIPT.parquet | 0 / 2 / 3 |
| read | N/A: Baker reads the parquet | none | nothing | none |
| submit | N/A: TESTLAB runs it by hand between two nightly builds | none | nothing | none |
The card's one command, word for word (answers.toml command):

testlab/.venv/bin/python -B testlab/tools/old_day_part_swap_v1_1/src/row_swap.py --row ROW.tsv --verdicts VERDICTS.tsv --old OLD_DIR --lab-days LAB_DAYS --work WORK --built BUILT_DIR --feed-union FEED_UNION --year-root YEAR_ROOT --stream-windows STREAM_WINDOWS_V2.tsv --second-names WL_FEEDDAY --pack-maker YEAR_READY.py --ready-settings READY_SETTINGS.tsv --hourly-lock HOURLY_LOCK_DIR [--busy-lock LOCK ...] [--min-free-gb 100] [--dry] --out RECEIPT.parquet. Every path is an argument and none is written in the code (ruling 1 decision 5, R7). For item 6: --row ${DATA_DRIVE}/judge_scratch/drt_row/ROW_SWAP_20261129_20261212.tsv --verdicts ${HOME_DIR}/dev/AI_Trading_Team/ops/testlab/drt_row/VERDICTS.tsv --old ${DATA_DRIVE}/judge_scratch/row_swap_old_20261215 --lab-days ${HOME_DIR}/volat_store/lab_days --work ${DATA_DRIVE}/judge_scratch/work_P1 --built ${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/team/LAYERS/notes/built --feed-union ${DATA_DRIVE}/feed_union_y26 --year-root ${DATA_DRIVE}/volat_year_20250910 --hourly-lock ${DATA_DRIVE}/LAB_DATA/lab_days_junsep_copy/.hourly_move.lock --stream-windows ${HOME_DIR}/volat_release/Metric_Production/layer0/current/tree/team/LAYERS/scripts/raw_v2/STREAM_WINDOWS_V2.tsv --second-names ${DATA_DRIVE}/judge_scratch/work_LAYERS/feedday --pack-maker ${HOME_DIR}/volat_release/Daily_Build/daily_chain/DAILY_CHAIN_V1_0_2/tree/team/ARCH/tools/year_ready_v2.py --ready-settings ${HOME_DIR}/dev/AI_Trading_Team/testlab/tools/old_day_part_swap_v1_1/proof/ready_settings_real.tsv --out ${DATA_DRIVE}/judge_scratch/row_swap_old_20261215/RECEIPT_ROW_SWAP.parquet (paths of ruling 7 decisions 2, 3, 4 and 5; ready_settings_real.tsv is written at B7 from run_day_v48 l.3169-3172 and the nightly run that built 20261212). V1 runs this with --dry only (ruling 7 decision 6); the real run without --dry is the TESTLAB seat, after V1 passed. --ready-settings is a two-column TSV name, value with the names producers, reader-map, for, k, kf, seller, ext, first-day, day-build, pk, fire-reader, fill, workers, fire-kinds and optional py; the tool adds mode, --day and --out (a folder under --old) itself. --min-free-gb defaults to 100 (ruling 1 decision 6, one floor for every disk, ruling 3 decision 13). Exit 0 when no row is REFUSED (LEFT_AS_STORED and LEFT_FOR_NIGHTLY count like SAME, ruling 6 decision 2, ruling 7 decision 2c) and every check is PASS (or SECOND_NAME_OLD_BYTES), exit 2 on a refusal (found before any change, nothing changed, the receipt written; this includes a year_ready check --day N run before any change and on --dry that shows a MISSING item of a day before N, ruling 9 decision 2), exit 3 when a step after the renames (marker, PCT read, year_ready make or check of M, check of N, dry roll check) does not pass: the swap stands and the receipt says which check failed and names the READY tsv

Since ruling 8 the values of ready_settings_real.tsv come from the nightly that built 20261212 (LAYER0_V1_2_4), written by proof/write_ready_settings.py; since ruling 13 a refusal can also be the open-file limit (section 6.4).

For item 6 the paths are those of answers.toml command (ruling 7 decision 5): --hourly-lock ${DATA_DRIVE}/LAB_DATA/lab_days_junsep_copy/.hourly_move.lock, --second-names ${DATA_DRIVE}/judge_scratch/work_LAYERS/feedday, --pack-maker ${HOME_DIR}/volat_release/Daily_Build/daily_chain/DAILY_CHAIN_V1_0_2/tree/team/ARCH/tools/year_ready_v2.py, --ready-settings ${HOME_DIR}/dev/AI_Trading_Team/testlab/tools/old_day_part_swap_v1_1/proof/ready_settings_real.tsv.

src/ holds five files: src/row_swap.py (L1 and L6), src/rs_read.py (L2), src/rs_plan.py (L3), src/rs_move.py (L4), and src/rs_after.py (L5).
### 7.2 Files and APIs other tools read
RECEIPT.parquet with the columns of 5.2: text columns, old_bytes and new_bytes int64.
### 7.3 TOOL.json
N/A: the test lab keeps the command in answers.toml and the keeper card.

## 8. Implementation
### 8.1 Language, runtime and packages
| item | version | pinned where | licence |
|---|---|---|---|
| Python | testlab/.venv | testlab/.venv | PSF |
| pyarrow | 25.0.0 | testlab/.venv | Apache-2.0 |
### 8.2 Code rules
docs/CODING.md and the keeper rules: no machine path, day or coin in code (R7, R13), run with -B, pyright and ruff clean, small named functions with docstrings; parquet read with ParquetFile(p).read(columns=...) (CA023); lab readers called with named arguments (CA004); is_file() before unlink in finally (CA010).
### 8.3 Shared code and copies (H1-H3, H17, 0d)
N/A: V1_0's swap order is re-written, not copied; lab3 days.py, tb.py, drt_state.py, drt_packs.py and built_marker_v2.py are loaded from their released paths (B4 imports).

## 9. Where everything is placed
### 9.1 The home (dev tree: testlab/tools/old_day_part_swap_v1_1)
```
old_day_part_swap_v1_1/  ASK.md SCOPE.md ARCHITECTURE.md answers.toml decisions.toml
  src/row_swap.py src/rs_read.py src/rs_plan.py src/rs_move.py src/rs_after.py  tests/ (the tester's)
```
### 9.2 Outside the home
| what | where |
|---|---|
| run folders, ledger | --out, the receipt parquet TESTLAB names |
| caches | N/A: none |
| live outputs (services) | N/A: none |
| runner jobs | N/A: run by TESTLAB between two nightly builds |

## 10. Settings
| key | meaning | example | required |
|---|---|---|---|
| --row | the row file | ${DATA_DRIVE}/judge_scratch/drt_row/ROW_SWAP_20261129_20261212.tsv | yes |
| --verdicts | Baker's verdicts | ${HOME_DIR}/dev/AI_Trading_Team/ops/testlab/drt_row/VERDICTS.tsv | yes |
| --old | the folder for old files, new and empty | ${DATA_DRIVE}/judge_scratch/row_swap_old_20261215 | yes |
| --lab-days | the store's lab days | ${HOME_DIR}/volat_store/lab_days | yes |
| --work | the chain WORK | ${DATA_DRIVE}/judge_scratch/work_P1 | yes |
| --built | the BUILT markers | ${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/team/LAYERS/notes/built | yes |
| --feed-union | feed day files and UNION tables | ${DATA_DRIVE}/feed_union_y26 | yes |
| --year-root | build_raw and packs | ${DATA_DRIVE}/volat_year_20250910 | yes |
| --stream-windows | STREAM_WINDOWS_V2.tsv | the nightly's file | yes |
| --second-names | where second hard links lie | ${DATA_DRIVE}/judge_scratch/work_LAYERS/feedday | yes |
| --pack-maker | the nightly's year_ready_v2.py | ${HOME_DIR}/volat_release/Daily_Build/daily_chain/DAILY_CHAIN_V1_0_2/tree/team/ARCH/tools/year_ready_v2.py | yes |
| --ready-settings | two-column TSV of year_ready's values (producers, reader-map, for, k, kf, seller, ext, first-day, day-build, pk, fire-reader, fill, workers, fire-kinds, py) | testlab/tools/old_day_part_swap_v1_1/proof/ready_settings_real.tsv, full path | yes |
| --hourly-lock | the hourly move lock folder | ${DATA_DRIVE}/LAB_DATA/lab_days_junsep_copy/.hourly_move.lock | yes |
| --busy-lock | a nightly build or preparation lock, repeated | the build's lock | no |
| --min-free-gb | floor per disk | 100 | no |
| --dry | check and plan only | flag | no |
| --out | the receipt parquet | RECEIPT.parquet | yes |

## 11. Running it on the Mac
### 11.1 Runner job
N/A: TESTLAB runs the command by hand between two nightly builds (ASK.md Rules that apply).
### 11.2 Live services (if any)
N/A: not a live service.

## 12. Tests (written first; small, planted, seconds; run by `units`)
### 12.1 Unit tests per layer
| layer | test file | planted data | checks | runs in |
|---|---|---|---|---|
| all | the tester's tests/ (T2, never read before B7) | a planted store with three days, WORK, feed files, build_raw, packs, a UNION table, a hard-linked second name, a file outside the window, a day as a link, the hourly lock present, a floor short on one disk | F1-F13 | testlab/k test |
### 12.2 Proof of meaning
After a full planted run every store file equals the roots byte for byte (sha256); after an injected rename failure every old file is back with its old sha256 (ASK.md Accepted when).
### 12.3 Guards (each contract of section 6 as a test)
| guard | proves | how |
|---|---|---|
| paths | no machine path in code | keeper level 1 (R13) |
| byte-identical refusal | a refusal changes nothing | sha of every file before and after each planted fault |
| put back | a failure during renames leaves the old store | injected failure at each rename |
| type check | zero errors | pyright in testlab/k check |
### 12.4 Change and refactor gate
N/A: a new edition with a new job (a row, not one part); V1_0 stays as released.
### 12.5 Performance
The real --dry gives the estimate from one day's copy; the real run's time is compared with 60 minutes.

## 13. Release and install (H20-H22, the seven steps of H21)
| step | command | where | proof |
|---|---|---|---|
| 1 change | B7 build | testlab/tools/old_day_part_swap_v1_1 | testlab/k test |
| 2 edition | B8 register | the keeper | receipts/receipts.parquet |
| 3 install | the owner's release | released by the owner | N/A for the builder |

## 14. Operations
### 14.1 Watching it
TESTLAB reads the dry plan, then the receipt; Baker moves item 6 to swapped, then done after two passing nightly builds.
### 14.2 Failure modes
| failure | how it is seen | what happens | what to do |
|---|---|---|---|
| a nightly build or the hourly move runs | REFUSED, lock named | nothing changed | run between builds |
| a root misses chain state or UNION | REFUSED naming day and root | nothing changed | rebuild the root |
| disk short | REFUSED naming the disk | nothing changed | free room |
| a rename fails | every old file put back, REFUSED | store as before | read the reason, rerun |
| an after check fails | exit 3, check reason | swap stands | read the reason; old files are in OLD_DIR and aside |
### 14.3 Runbook
The command of 7.1 with the settings of section 10: first with --dry (the tester's V1), then without by the TESTLAB seat after V1 passed, between two nightly builds.

## 15. Safety
Never deletes: parts aside, other old files in --old. A refusal changes nothing. Writes only the stores named by arguments, the old folder and the receipt. Real tests run --dry or refusals on the real roots, or copy one real root into a scratch store; never the live stores.

## 16. Documents of the tool
| file | holds |
|---|---|
| ASK.md | the request, the design and rulings 1-14 |
| proof/write_ready_settings.py, proof/ready_settings_real.tsv | the real --ready-settings file of item 6 (ruling 8) |
| SCOPE.md | what it is and is not |
| ARCHITECTURE.md | this file |
| answers.toml, decisions.toml | the contract and the decisions with sources |

## 17. Decisions (one row per decision; the reasoning kept)
| id | decision | options considered | why this one (trade-off) | consequence | owner ruling / date |
|---|---|---|---|---|---|
| D1 | row: no gap, all ACCEPTED, ends at the newest built day | allow shorter rows | PCT of the newest day names the row's parts by sha16 | example 2 refused | ruling 1, 15 Dec 02:43Z |
| D2 | ACCEPTED = second field the word ACCEPTED | any word | one line per day in the verdicts file | no guessing | ruling 1 |
| D3 | every reason listed, one REFUSED row per day | first reason only | operator fixes all at once | example 3 names both | ruling 1 decision 4 |
| D4 | root holds parts, CHAIN_STATE.tsv covering live WORK, RECEIPT.parquet, UNION | fewer | 14:01Z refusals | example 3 | ruling 1 decisions 7, 10 |
| D5 | sha16 inputs match after the swap, no later day names a swapped part | no check | lab3 STALE_INPUT | refusal | ruling 1 (design step 3 stands) |
| D6 | feed files inside the window that differ; others LEFT_OUT_OF_WINDOW | swap all | the next build reads only the window | listed, not moved | ruling 1 decision 8 |
| D7 | floor 100 GB per disk | one disk | copies land on two disks | REFUSED naming the disk | ruling 3 decision 13 |
| D8 | locks: hourly mkdir lock, RAWROLL.lock, part and busy locks | fewer | single writer | refusals | ruling 3 decision 11 |
| D9 | day as a link: realpath once, swap inside | swap the link | the job's copy keeps the new bytes | link column | ruling 3 decision 12 |
| D10 | second names listed, not changed | relink | ruling 1 decision 9 | SECOND_NAME_OLD_BYTES rows | ruling 1 |
| D11 | --dry writes PLANNED and disk rows | text plan | parquet out (R15) | plan in the receipt | ruling 3 decision 13 |
| D12 | hourly lock path required, no default in src | default in code | no path in code | the path in the command | rulings 1 and 3 |
| D13 | after checks: marker, PCT read, dry roll and pack check | fewer | example 1 facts | exit 3 on failure | ruling 2 |
| D14 | live parts the root leaves out or COMPARE names NOT BUILT: LEFT_AS_STORED; HOLES kept as stored | refuse all, hard-coded part list | reads the rebuild tool's own record; stricter mask | HOLES and X1.HL parts listed | ruling 6, 15 Dec 06:15Z |
| D15 | empty-exchange RECEIPT rows are not feed files; NOT_RECORDED SAME by sha256 | treat as feed | they are the root's own tables | no false "other bytes" refusal | ruling 6 decision 1 |
| D16 | packs remade by year_ready_v2 make --day M, check M and N, LEFT_FOR_NIGHTLY after M's window | leave all MISSING, make --day N, a stand-in maker | made anew in the same stop by the nightly's own maker, never before N's fill gate | exit 3 on a failed make | ruling 7 decision 2 |
| D17 | one --ready-settings file | sixteen arguments | the nightly owns the list | refused on missing or unknown names | ruling 7 decision 3 |
| D18 | V1 runs --dry only | live stop in V1 | the final stop after the dry plan is read | TESTLAB makes the real run | ruling 7 decision 6 |
| D19 | before the swap check --day N, refuse only a MISSING item of a day before N; no check of M before | check M rc 0 before, no check before, make M before | the nightly's roll deletes M's first reader-days, so check M fails after every nightly; N's window is what the next build reads; make before would write before the refusals | refusal names the READY tsv of N; make --day M after remakes the rolled days | ruling 9, 15 Dec 07:19Z |
| D20 | raise the soft open-file limit to the part locks' need before taking them; refuse when the hard limit is short | the runner raises its limit; fewer locks; release per day | the seat's launchd run gets the same 256; fewer locks weaken the single-writer guard | rs_plan.nofile_room, exit 2 with "open-file limit H below the N files the part locks need" | ruling 13, 15 Dec 08:20Z |

## 18. Words used (one definition each)
| word | means |
|---|---|
| D | the UTC day YYYYMMDD of a row day |
| FD | the UTC day of a feed file |
| row | the consecutive days of one call |
| root | the rebuild folder of one day |
| stop | one call that swaps the whole row |
| aside | part.aside_stamp: the old part kept beside the day |
| old folder | --old: every other old file |
| newest built day | the highest day=D in LAB_DAYS with BUILT_D.ok |

## 19. Risks, open questions, what to revisit
| item | kind (risk / question / revisit) | when it is decided | who |
|---|---|---|---|
| SCOPE.md now holds rulings 1-9 (B1 redo, 15 Dec 07:25Z) | closed | B1 | builder |
| proof/ready_settings_real.tsv: the values of ruling 8 decision 3 (the nightly that built 20261212, LAYER0_V1_2_4 run_day_v48), written at B7; producers moves with M before the real run (ruling 8 decision 5) | closed at B7; producers is the TESTLAB seat's before the real run | B7, real run | builder, TESTLAB |
| the open-file limit of a launched job (256) was below the part locks' need (ruling 13) | closed at B7 by rs_plan.nofile_room | B7 | builder |
| the V1 FAILs of 07:07Z, 07:55Z and 08:17:55Z were read and cleared (rulings 11, 12, 14) | closed | V1 | labowner, tester |
| the row days are past 1 Jun 2026; real tests touch only roots and dry runs | question | T2 | the tester and the keeper |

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
