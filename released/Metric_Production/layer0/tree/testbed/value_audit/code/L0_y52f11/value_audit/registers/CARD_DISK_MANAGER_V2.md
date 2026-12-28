# CARD DISK_MANAGER V2: the daily disk check and the folder tree (DSK for the JUDGE, board 3c, 6 Oct 2026). PAPER F258.

V2 = registers/CARD_DISK_MANAGER_V1.md 827382f42765f68e (kept) with the folder tree (rules 13 to 15, cases E22 to E29; the JUDGE 07:41:33Z) and the workers (E30; THE WAY OF WORKING, the JUDGE 09:49:51Z).

Code: code/disk_manager_v5.py 374861d9efca678e (edition 5 = edition 4 with --workers, default 2; edition 4 code/disk_manager_v4.py 30cf9f450b97f291 = edition 3 plus the folder tree; editions 1 daa0a79a4509bd7c, 2 efdb758e369c11ae, 3 692eab54ec9a7d74 and 4 stay as they are: why in part 5). Plan it reads: the newest registers/DISK_PLAN_V<n>.md (today DISK_PLAN_V5.md fd0f806eeff68c6d: its blocks drives, scan, homes). Notes it reads: the newest ops/FOLDER_NOTES_V<n>.tsv (today FOLDER_NOTES_V2.tsv 6cbedba2e775cbc7). It runs on the Mac with no Claude session and no account: the runner's daily job, launchd or a Terminal line (part 2), as ).

## 1. Purpose and meaning
What it is: a read-only check of every drive against the plan, once a day, and the folder tree of the drives. It never moves or deletes a file; it writes only its two new report files, the tree's two files and one heartbeat line.
What it is: (a drive full in days): it says each morning how full each drive is, how fast it grows, how many days are left, and what sits in the wrong place or over its budget, before it hurts. And : TREE_DRIVES.md at the repo root, rewritten each day, every parent folder with its size, files, home, budget and description.
How to read it: one line per drive (used percent, free GB, growth a day, days left, warnings) and one line per folder of the plan (size, budget, growth, flags). An empty growth means no earlier report to compare with; days left 'none' means the drive is not growing.
Who reads it: the owner (the .md, a few lines); the JUDGE relays every warning (board 16e); lanes read their own work_<TAG> line (budget 20 GB).

| setting | meaning | from |
|---|---|---|
| S01 used_pct | used / size of each drive, percent, 2 decimals | df (statvfs) |
| S02 free_bytes | free bytes of each drive | df |
| S03 growth_7d | mean daily growth of a drive's used bytes over the reports of the last 7 days | the reports |
| S04 days_left | free / growth_7d, 1 decimal; 'none' when growth_7d <= 0 or unknown | S02, S03 |
| S05 size_bytes | the du size (KiB x 1024) of each folder of the plan and of each child of a scan folder | du -sk |
| S06 growth_day | a folder's change in size per day against the previous report | the reports |
| S07 flags | WARN70, WARN85 (drives); WRONG_PLACE, NO_HOME, OVER_BUDGET, MISSING, NO_DESCRIPTION (folders); TIMEOUT, ERROR (measures) | rules 5 to 10, 13 |
| S08 the tree | per parent folder: size (blocks, GB = 10^9 bytes), files, home, budget, description, flags | rules 13 to 15 |

The scale and the limits: filled by the test run (part 5).

## 2. Inputs and outputs
Inputs: the plan (--plan, default the newest registers/DISK_PLAN_V<n>.md in the value_audit base folder); df of each mount of the drives block; du -sk of each folder to measure; the previous reports DISK_REPORT_*.tsv in the out folder.
Outputs (never over an existing file):
- <out>/DISK_REPORT_<YYYYMMDD>.tsv and .md (out default ${DATA_DRIVE}/judge_scratch/disk); a second run the same UTC day writes DISK_REPORT_<YYYYMMDD>T<HHMMSS>Z.tsv and .md.
- TREE_DRIVES.md at the repo root (--tree-md; rewritten only when it changes, the old one first kept as <out>/TREE_DRIVES.md.v_<sha16>, never in the repo) and NEW imports/TREE_DRIVES_<YYYYMMDD>.json (--tree-json-dir; TREE_DRIVES_<YYYYMMDD>T<HHMMSS>Z.json when the day's exists).
- one line appended to the heartbeat file (--hb, default ${DATA_DRIVE}/judge_scratch/hb/DSK.txt): '<date -u> DSK REPORT <drive> <pct>% ... | <warnings or none> | <report .md> <sha16> | tree <TREE_DRIVES.md> <sha16> <json> <sha16>'.
- exit 0 when the report is written (warnings or not); 2 when the plan cannot be read (nothing written).
TSV columns: kind (DRIVE or FOLDER), drive, path, home, budget_gb, measure, size_bytes, size_source (measured, last:<report date>, not_measured), used_bytes, free_bytes, used_pct, growth_per_day_bytes, days_left, flags, note.
How it runs without a Claude session: (a) the JUDGE's daily job (16e) runs it right after the backups; (b) the owner, in Terminal: /Library/Frameworks/Python.framework/Versions/3.11/bin/python3 ${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/testbed/value_audit/code/disk_manager_v5.py; (c) any LaunchAgent the owner installs can run that same line.
Other arguments: --notes, --tree-md, --tree-json-dir, --tree-roots (default the repo and the live tree), --no-tree, --workers (du and file counts at once, default 2). Test-only arguments: --df-file <tsv> (drive, size, used, free bytes, in place of df), --now <YYYY-MM-DDTHH:MM:SSZ> (the run's time), --full (measure weekly rows today).

## 3. Source and processing (each rule is one marked line group in the code: '# M:r<n>')
1. Read the plan's three fenced blocks (```drives, ```scan, ```homes); a block missing or a row with the wrong number of columns: exit 2, nothing written. (the plan's data section)
2. Each drive: statvfs of its mount (or the --df-file row): size = blocks x frsize; free = bavail x frsize; used = (blocks - bfree) x frsize; used_pct = 100 x used / (used + free), 2 decimals (df's Capacity). A folder is a mount when os.path.ismount says so or its statvfs fsid differs from its parent folder's (edition 2: macOS says /System/Volumes/Data is not a mount, its fsid 16777229 differs from /System/Volumes 16777235, job 7269). A drive not mounted: its row says ERROR not_mounted and its folders are not scanned. On APFS the internal disk's used is the whole container's (every volume shares its free space): 43.05% on 6 Oct 07:47Z, where df's Data line says 41%.
3. Warnings: used_pct >= warn2_pct gives WARN<warn2> (WARN85) only; else used_pct >= warn1_pct gives WARN<warn1> (WARN70). Exactly at a level warns.
4. Drive growth: the earlier reports in the out folder whose run time is at least 20 hours and at most 7 days before now (edition 3: a second run the same day never turns minutes into a rate a day); growth_7d = (used now - used in the oldest of them) / days between; none without one. days_left = free / growth_7d when growth_7d > 0, else 'none'.
5. Scan: each child of each scan folder (names starting with '.' skipped) is matched to a homes row of its drive: the exact path, else a wildcard row '<folder>/<prefix>*' (same folder, name starts with prefix); none: NO_HOME.
6. WRONG_PLACE: a homes row whose home is not its drive, and whose path exists.
7. MISSING: a homes row measured daily or weekly whose path does not exist (a note, not a warning).
8. Measure (du -sk, KiB x 1024 bytes; one du per path, --workers at once (default 2; edition 4 ran 4), a 7,200 s limit (--limit), then TIMEOUT): rows measured daily; weekly rows on a Sunday (UTC) or with --full; never rows never (the owner's Photos library); NO_HOME children daily. A weekly row not measured today takes the size of the newest earlier report that measured it (size_source last:<YYYYMMDD>), else not_measured.
9. OVER_BUDGET: a size (measured or last) above budget_gb x 10^9 bytes; a wildcard row's budget applies to each matching child.
10. Folder growth: size now minus size in the newest earlier report at least 20 hours old (same path, both sizes known), per day of time between the two runs.
11. Write the new TSV and MD (DISK_REPORT_<YYYYMMDD>, or DISK_REPORT_<YYYYMMDD>T<HHMMSS>Z when that exists; never over a file), then append one heartbeat line. Exit 0.
12. Read only: nothing is opened for writing but the two new reports, the tree's two files and the heartbeat (append); nothing is moved or deleted.
13. The notes: the newest ops/FOLDER_NOTES_V<n>.tsv (--notes): path (a trailing * = every child of that folder whose name starts so), description, home, who writes, source. A folder's description is its exact row, else a wildcard row; none, or an empty description: NO_DESCRIPTION, counted in the report like NO_HOME (the JUDGE 07:41:33Z).
14. The tree: every FOLDER row of the report, plus every folder of each tree root (--tree-roots, the repo and the live tree) to depth 3, names starting with '.' not listed but their files counted in the folders above; a data store (_feed_ssd, data_storage, L5_STATE_*) is never walked: its size by du total only, its files unknown; sizes of walked folders count each file once (hard links), in blocks of 512 bytes; the files of every WDBLACK folder are counted, Expansion's are not (exFAT, millions of files).
15. The tree's outputs: TREE_DRIVES.md at the repo root (rewritten only when it changes; the old one kept first in the report folder as <out>/TREE_DRIVES.md.v_<sha16 of its bytes>, never in the repo, opened new ('x')) and NEW imports/TREE_DRIVES_<YYYYMMDD>.json (TREE_DRIVES_<YYYYMMDD>T<HHMMSS>Z.json when the day's exists), one record per folder: path, drive, size_bytes, files, home, budget_gb, description, flags. The heartbeat line ends with ' | tree <TREE_DRIVES.md> <sha16> <json> <sha16>'.

## 4. Edge cases (each planted under work_DSK/tests, exact answers)
| case | edge | planted | expected |
|---|---|---|---|
| E1 | a clean plant | every child has a home, under budget, drives at 50% | no flag at all; the hb line's warnings part reads 'none' |
| E2 | a child with no home | int/dev/stray | FOLDER row int/dev/stray flags NO_HOME, size_source measured |
| E3 | a hidden child | int/dev/.hidden | no row for it |
| E4 | home is another drive, path present | ssd/drive (home Expansion) | WRONG_PLACE |
| E5 | home is another drive, path absent | ssd/gone_elsewhere (home Expansion) | no WRONG_PLACE |
| E6 | a daily row, path absent | ssd/volat_l0b_old | MISSING |
| E7 | over budget | ssd/js/work_BIG 300 KB, budget 0.0001 GB | OVER_BUDGET |
| E7a | under budget | ssd/js/work_OK 8 KB, budget 20 GB | no flag |
| E8 | exactly 70 percent | used 700, free 300 | WARN70 |
| E8a | just under 70 | used 6999, free 3001 | no warning |
| E9 | exactly 85 percent | used 850, free 150 | WARN85 only |
| E9a | just under 85 | used 8499, free 1501 | WARN70 |
| E10 | growth over 2 days | earlier reports used 1000 (2 days before) and 1100 (1 day before), now 1200, free 800 | growth_per_day 100, days_left 8.0 |
| E10b | a report older than 7 days | one more report 10 days before, used 0 | ignored: still 100 and 8.0 |
| E11 | not growing | earlier 1200, now 1200 | days_left none |
| E12 | weekly on a weekday | a weekly row, run on Tuesday, earlier report measured it | size_source last:<date>, the earlier size |
| E12a | weekly on a Sunday | the same row, --now a Sunday | size_source measured |
| E13 | never | the photos row, --full | size_source not_measured, no du |
| E14 | second run the same day | run twice | 2 TSV files; the first unchanged |
| E15 | wildcard budget | work_BIG and work_OK under 'js/work_*' | one row each, own flags |
| E16 | plan without homes | a plan file missing the homes block | exit 2, no report, no hb line |
| E17 | read only | the planted tree | names, sizes and times equal before and after |
| E18 | no earlier report | first run | growth empty, days_left none |
| E19 | a real mount and a fake one | no --df-file: internal = /System/Volumes/Data, FAKE = a planted folder | internal read (not ERROR); FAKE: ERROR not_mounted |
| E20 | the default plan | no --plan | the newest registers/DISK_PLAN_V<n>.md, the same as the listing's highest n (DISK_PLAN_V5.md at job 8302) |
| E21 | an earlier report 1 hour old | one report at 07:00Z, run at 08:00Z | growth empty, days_left none |
| E22 | the tree's folders | a planted tree root TP with a, a/b, a/b/c, a/b/c/d, .git, _feed_ssd, noreadme_dir; work_A and work_B under the scanned js | the json holds exactly TP, a, a/b, a/b/c, _feed_ssd, noreadme_dir, work_A, work_B; TREE_DRIVES.md written |
| E23 | a description, and none | notes rows for TP, TP/a and work_A only | TP/a reads 'folder a'; TP/a/b flagged NO_DESCRIPTION; the report and the hb line count NO_DESCRIPTION 5 |
| E24 | a data store | TP/_feed_ssd holding a 50,000-byte file | never walked: files null, size_bytes at least 50,000 (du) |
| E25 | the second run | the same run 1 hour later | the first TREE_DRIVES.md kept in the report folder as TREE_DRIVES.md.v_<its sha16>, byte for byte; the new one differs; TREE_DRIVES_20261006T090000Z.json made |
| E26 | the depth limit | a/b/c/d/deep at depth 4 | no row for a/b/c/d; a/b/c counts 2 files |
| E27 | dot folders | TP/.git/g | no row for .git; TP counts 4 files (f1, f2, deep, g; not the store's) |
| E28 | no old tree in the repo | the second run | no TREE_DRIVES.md.v_* and no .tmp_* beside TREE_DRIVES.md |
| E29 | the tree in the daily line | the second run's heartbeat line | ends with ' | tree <TREE_DRIVES.md> <its sha16> <the json> <its sha16>', both sha16 equal to the files' |
| E30 | the workers | scenario B with --workers 1 and --workers 4 | the same report bytes (TSV 8d0d8a34413e260e); no fixed worker count left in the code |

## 5. Test cases and results
- T1, every case through the code, planted under ${DATA_DRIVE}/judge_scratch/work_DSK/tests (planted drives, plans, df numbers and earlier reports; no real drive in E1 to E18, E21):
  - edition 1 (draft dm_d1.py = code/disk_manager_v1.py daa0a79a4509bd7c), job 7264: 23 of 23 PASS (E1 to E18 with E7a, E8a, E9a, E10b, E12a).
  - edition 2 (code/disk_manager_v2.py efdb758e369c11ae), job 7270: 25 of 25 PASS (adds E19, E20).
  - edition 3 (code/disk_manager_v3.py 692eab54ec9a7d74), job 7273: 26 of 26 PASS (adds E21).
  - edition 4 draft d4b (work_DSK/draft/dm_d4b.py 7851c96776747376), job 7869: 31 PASS and 1 FAIL, E20, a fault of the test, not the code: it expected DISK_PLAN_V2.md as the newest plan while DISK_PLAN_V4.md was the newest; 7 breaks caught. Checking it showed d4b kept the old TREE_DRIVES.md in the repo root (one new file a day for the nightly commit): changed in d4c.
  - edition 4 (code/disk_manager_v4.py 30cf9f450b97f291 = draft d4c), job 8294 (5 s, CORES 1, peak 25.1 MB): 34 of 34 PASS (adds E22 to E29; E20 reads the newest plan from the listing), 9 breaks caught.
  - edition 5 (code/disk_manager_v5.py 374861d9efca678e, the one to run), job 8302 (5 s, CORES 1, peak 25.5 MB): 35 of 35 PASS (adds E30), 9 breaks caught.
- Breaks, each one rule changed in a copy (work_DSK/tests/dm_<job>/B*.py), every one CAUGHT on each edition (jobs 7264, 7270, 7273): B1 warnings with > in place of >= (E8 and E9 fail); B2 dot names kept (E3 fails); B3 no 7-day window (E10 and E10b fail); B4 never rows measured (E13 fails); B5 budget off by 1,000 (E7 fails); and on editions 4 and 5 (jobs 7869, 8294, 8302): B6 every folder described (E23 fails); B7 data stores walked (E24 fails); on editions 4 (d4c) and 5: B8 the old tree kept in the repo (E28 fails); B9 the tree left out of the daily line (E29 fails).
- T2, the independent reading: no oracle (a read-only check, not a producer); the expected answers of part 4 are exact flags and numbers, written into this card before the code (work_DSK/parts/card_p2.md, then work_DSK/draft/dm_d1.py).
- T3, the real drives:
  - edition 1, job 7265 (07:32Z, 544 s): DISK_REPORT_20261006.md 86ce63260ab281d7: WDBLACK 26.30%, Expansion 88.48% WARN85, OVER_BUDGET 3, NO_HOME 93, MISSING 2; and one fault: the internal disk read "not mounted" (os.path.ismount('/System/Volumes/Data') is False on macOS; job 7269 showed its fsid 16777229 against /System/Volumes 16777235). Fixed in edition 2 (rule 2).
  - edition 3, job 7274 (07:49Z, 725 s, plan DISK_PLAN_V2.md 4151449674b57863): DISK_REPORT_20261006T074913Z.md 5c3fa5a9faa14683 and .tsv d1a4a43008d6371e: internal 43.05% (994.6 GB, 566.4 GB free), WDBLACK 25.88% (1,482.4 GB free), Expansion 88.64% WARN85 (681.7 GB free); 208 folder rows, 185 measured, 23 weekly or never not measured on a Tuesday; OVER_BUDGET 3 (work_DB2 89.9 GB, work_EXT2 31.4 GB, work_FIF 28.8 GB against 20 GB a lane), NO_HOME 93, MISSING 1 (volat_l0b_old, not made yet by DB2); the live tree 221.3 GB with its data stores, the repo folder 34.4 GB.
  - edition 5, job 8305 (10:41Z to 11:38Z, 3,428 s, CORES 2, peak 33.0 MB; plan DISK_PLAN_V5.md fd0f806eeff68c6d, notes ops/FOLDER_NOTES_V2.tsv 6cbedba2e775cbc7): DISK_REPORT_20261006T104111Z.md 2163b724336a7de4 and .tsv 82e4733dca7637ce: internal 43.28% (564.2 GB free), WDBLACK 33.83% (1,323.5 GB free; +158.9 GB since 07:49Z, 146.6 of it judge_scratch/packs_l0b, BLD's packs), Expansion 89.90% WARN85 (605.8 GB free); 167 folder rows; OVER_BUDGET 4 (Expansion TradingPlatform_backup 72.6 GB of 30: the exFAT tree copy; work_DB2 89.9, work_EXT2 31.4 and work_FIF 28.8 GB of 20), NO_HOME 52 (8 WDBLACK top folders, 44 judge_scratch top folders: plants_*, health*_, levels_v2 and v3, words2_*), NO_DESCRIPTION 1127; the tree: ${HOME_DIR}/dev/TradingPlatform_repo/TREE_DRIVES.md 042cb218655af942 (2,436 lines) and imports/TREE_DRIVES_20261006.json fff339f88e60a244.
- T4, read only: E17 (the planted trees unchanged: 31 entries, names, sizes and times, before and after every run); the real runs wrote only their two reports in ${DATA_DRIVE}/judge_scratch/disk and one line in hb/DSK.txt.
- T5, the same inputs give the same bytes: two runs of scenario B: TSV d127080ae9d7d7b1 and MD 6857f742763ce20c both times (job 7264, work_DSK/tests/dm_7264/out_main_B).
- T6, the scale and the limits: editions 1 and 3 (4 du at once, no tree) took 9 to 12 minutes on a weekday (544 s and 725 s), mostly du of judge_scratch (167 to 720 folders) and of the live tree; edition 5 (2 du at once, plus the tree) took 3,428 s (57 min: 25 s of CPU, 262 s of system time, the rest waiting on the drives while BLD wrote 55 GB an hour to WDBLACK), peak memory 33.0 MB; on Sundays (or --full) the weekly Expansion rows are measured too: the census job 7115's du of those folders ran over 2 hours, so the Sunday run needs a long slot (each du stops at 7,200 s with TIMEOUT); growth and days left appear from the first report 20 hours older than a run (7 Oct).

## How the daily job runs it (for the JUDGE's 16e; no Claude session)
After the commit and the backups: /Library/Frameworks/Python.framework/Versions/3.11/bin/python3 ${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/testbed/value_audit/code/disk_manager_v5.py (exit 0 with the report and the tree written; its hb line carries every warning and the tree's two sha16). Declare '# CORES 2', '# MEM_MB: 40' (33.0 MB measured plus 10 percent, rounded up), 90 minutes on weekdays and 240 on Sundays (the weekly Expansion rows). The hb line's time is the run's start (the report's time), appended when the run ends. TREE_DRIVES.md changes each day, so the nightly commit after the manager carries it; run the manager before the commit, or its tree waits a day.
