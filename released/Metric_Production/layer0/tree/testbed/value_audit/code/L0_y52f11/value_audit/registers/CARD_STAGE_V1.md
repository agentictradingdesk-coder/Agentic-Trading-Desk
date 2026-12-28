# CARD STAGE V1: the stage tool (DSK for the JUDGE, board 3g, 6 Oct 2026). PAPER F258.

Code: ${HOME_DIR}/dev/TradingPlatform_repo/ops/stage_v1.py 8348bc284da0998a (= work_DSK/draft/stage_d3.py; the drafts d1 05ca0d033c3b66fd and d2 e705ee2f6297d0ac were never used). Asked by the JUDGE 09:31:29Z (board 3g), built to BLD's facts relayed 10:11:45Z (code/paths_v1.py e76599a8904cc60c line 18). It needs no Claude session and no account.

## 1. Purpose and meaning
- What it does: copies the raw Tardis files a build reads more than once from the Expansion drive to ${DATA_DRIVE}/judge_scratch/stage/<batch>/, checks every copy, and deletes the copies when the build is done. Nothing else in the project may delete there; the tool deletes only what its own sealed manifest lists.
- Why: the readers re-read raw files many times; the Expansion drive is an exFAT USB drive shared with the Tardis pulls; the SSD is fast.
- Who uses it: the build jobs (BLD first). A build exports VOLAT_STORE=<stage>/<batch>/binance-futures; the hyperliquid reader reads dirname(STORE)/hyperliquid, so a batch holds binance-futures/ and hyperliquid/ with the source's file names.

## 2. Commands, exit codes, files
- stage <batch> <raw file> [...] or stage <batch> --list <file> (one raw file a line: its full path, or its path below the Tardis root /Volumes/Expansion/volat_archive/pulled_20260910_eramap/tardis). Exit 0 every file OK (prints VOLAT_STORE=...); 1 the batch FAILED (a copy differs, its source changed during the copy, its time not kept, or a read error; nothing deleted: unstage removes it); 2 refused before any copy.
- unstage <batch>: exit 0 done (the batch folder removed, its manifest moved to stage/_unstaged/<batch>__MANIFEST_<time>.tsv); 1 some files kept and named (a symlink, a changed file); 3 refused, nothing deleted (no manifest, an edited manifest, a row outside the batch).
- status [<batch>]: each batch's state (OK, FAILED, INCOMPLETE), files, bytes, seal; the stage's total against its budget; the drive's used percent and free GB.
- Files: stage/<batch>/MANIFEST.tsv (a header line; columns rel_path, src_size, src_mtime_ns, src_sha256, dst_size, dst_mtime_ns, dst_sha256, status; the last line '# END state <OK|FAILED> files <n> bytes <b> ok <n> seconds <s> body_sha256 <sha256 of every byte above it>'); stage/LEDGER.tsv (one line per event: time, STAGED, FAILED, UNSTAGED, UNSTAGED_PARTLY, REFUSED_STAGE or REFUSED_UNSTAGE, batch, files, bytes, the whole manifest's sha256, a note); stage/.lock (one stage or unstage at a time).
- Options: --src-root, --stage-root (it must be a folder named stage inside one named judge_scratch), --budget-gb (200), --max-pct (85); tests only: --test-pause S.

## 3. Rules (each marked '# M:s<n>' in the code)
1. s1 the stage root is judge_scratch/stage; its parent must exist (the drive mounted).
2. s2 every source is a regular file (no symlink, no folder) below the Tardis root; a single bad one refuses the whole batch before any copy; a batch name is letters, digits, _ . - and must be new.
3. s3 the stage's bytes plus the batch's stay within the budget (200 GB, DISK_PLAN_V5.md), and the drive stays at or under 85 percent used after the copy.
4. One sequential copy: each file opened new ('x', never over a file), written, fsync'd; s4 its modification time set to the source's to the nanosecond (the readers' pack_fresh compares size and mtime_ns); read only (0444).
5. s6 the source's size and mtime_ns read before and after its copy, and the bytes read counted: any change is CHANGED_DURING_COPY. The source's sha256 comes from the bytes read for the copy (a second read of the Expansion would double its reads; a change during the copy shows in size and time).
6. The copy is read back from the SSD without the cache (macOS F_NOCACHE); its size and sha256 must equal the source's (else DIFFER), its time the source's (else TIME_NOT_KEPT).
7. s5 the seal: unstage reads the manifest only when the sha256 of its body equals its END line and the ledger holds the whole manifest's sha256 for that batch (a hand edit breaks one or both: refused, nothing deleted).
8. s7 every row must stay inside the batch folder (no absolute path, no '..'): one bad row refuses the whole unstage.
9. s8 no symlink on a listed path (each folder below the batch checked with lstat, and the real path must stay inside the batch); s9 a listed file is deleted only if it still has the manifest's size and mtime_ns; else kept and named.
10. Unstage then removes the empty folders below the batch; only when nothing was kept, it moves the manifest to stage/_unstaged/ and removes the empty batch folder. Files in the batch folder that the manifest does not list (a reader's cache) are never deleted.

## 4. Edge cases and tests (planted under ${DATA_DRIVE}/judge_scratch/work_DSK/tests/st_8295; job 8295, 55 s, CORES 1, peak 101.4 MB)
| case | planted | expected | result |
|---|---|---|---|
| S1 copy equal | 4 files (3,000,000, 1,000,000, 500,000 and 0 bytes) with nanosecond mtimes, named by full path and by path below the root | rc 0; bytes, sha256 and mtime_ns equal; mode 0444; END state OK files 4 bytes 4500000; the ledger's STAGED line holds the manifest's sha256; VOLAT_STORE printed | PASS |
| S2 source untouched | the same 4 sources | size, mtime_ns and sha256 unchanged after the run | PASS |
| S3 changed during the copy | a 20 MB source, appended to during a 6 s pause after its first read | rc 1, CHANGED_DURING_COPY, END state FAILED, the ledger FAILED, no VOLAT_STORE | PASS |
| S4a unlisted file, another batch | a reader's file in batch b1; batch b3 | unstage b1: rc 0, its 4 listed files gone, the reader's file and b3 untouched, the manifest moved | PASS |
| S4c symlink | a listed copy replaced by a symlink to a file outside | rc 1, kept and named, the outside file unchanged | PASS |
| S4d symlinked folder | the batch's hyperliquid folder replaced by a symlink to an outside folder holding a same-size, same-time file | rc 1, KEPT_SYMLINK_PATH, the outside file unchanged | PASS |
| S4e sealed row outside | a manifest sealed right (body and ledger) with the row ../../../outside/keep.txt | rc 3, nothing deleted | PASS |
| S5 edited manifest | one row removed by hand; then the same with the body seal recomputed | rc 3 both times (seal False; then ledger False), both copies kept | PASS |
| S6 unstage | batches b3 (OK) and b2 (FAILED) | rc 0, folders removed, the ledger UNSTAGED | PASS |
| S7 refusals | a source outside the root, a symlink source, a budget of 0.000001 GB, an existing batch, the name '../x', a missing file, a stage root not judge_scratch/stage | rc 2 each, no batch folder made | PASS |
| S8 status | after the above | b4 OK files 2 seal ok; b7 EDITED; the budget line | PASS |
| S9 copy changed after staging | a reader appends to a staged copy | rc 1, KEPT_CHANGED, the file kept | PASS |
Breaks, each one rule changed in a copy (work_DSK/tests/st_8295/M*.py), all CAUGHT: M1 time not kept (S1 fails); M2 no change check (S3 fails); M3 no seal check (the edited manifest was accepted, its files deleted and the manifest moved, so the test's next step crashed: caught, not case by case); M4 follows symlinked folders (S4d fails); M5 no inside check (S4e fails); M6 no unchanged check (S9 fails); M7 no root guard (S7 fails). The same 12 cases also passed in the workspace (Linux) before the job.

## 5. The real drives (job 8303, 10:38Z, 0.6 s, CORES 1, peak 41.6 MB)
Staged batch dsk_smoke_8303: binance-futures/book_snapshot_25_ENAUSDT_2026-08-01.csv.gz (27,231,731 bytes, mtime_ns 1789031106790000000) and hyperliquid/derivative_ticker_AAVE_2026-07-20.csv.gz (337,179 bytes): rc 0, 2 OK, manifest f6b1a02ff603a18e; each copy equal to its source in bytes, size and mtime_ns (exFAT keeps times to 10 ms; the copy keeps them exactly); status: 0.03 GB of 200 GB, WDBLACK 33.6% used, 1,327.8 GB free; unstage rc 0, DELETED 2, the batch folder removed; the sources unchanged. SMOKE PASS. The Tardis files sit flat in each exchange folder (<type>_<symbol>_<date>.csv.gz), so a batch is flat too.

## 6. How a build job uses it
    PY=/Library/Frameworks/Python.framework/Versions/3.11/bin/python3; S=${HOME_DIR}/dev/TradingPlatform_repo/ops/stage_v1.py
    $PY $S stage <batch> --list <a file of raw paths> || exit 1
    export VOLAT_STORE=${DATA_DRIVE}/judge_scratch/stage/<batch>/binance-futures
    (the build)
    $PY $S unstage <batch>
One batch is staged or unstaged at a time (the lock); declare '# CORES 1' for these steps. Measured speed: 663 MB/s for 27.6 MB (10:38Z); a 10 GB batch from the exFAT drive will be slower (not measured yet).

## 7. Limits (known)
- A crash in the middle of a stage leaves a manifest without its END line: status shows INCOMPLETE and unstage refuses it; the owner (or DSK on his word) removes it by hand. A file being written when the crash came is not in the manifest.
- The budget counts the bytes in the stage folder now (a batch staged at the same moment waits for the lock).
- The source's sha256 is from the one read made for the copy (rule 5).
