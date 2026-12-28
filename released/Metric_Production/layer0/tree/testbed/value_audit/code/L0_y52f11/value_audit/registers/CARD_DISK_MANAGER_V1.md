# CARD DISK_MANAGER V1: the daily disk check (DSK for the JUDGE, board 16c, 6 Oct 2026). PAPER F258.

Code: code/disk_manager_v3.py 692eab54ec9a7d74 (edition 3; editions 1 daa0a79a4509bd7c and 2 efdb758e369c11ae stay as they are: why in part 5). Plan it reads: the newest registers/DISK_PLAN_V<n>.md (today DISK_PLAN_V2.md 4151449674b57863: its blocks drives, scan, homes). It runs on the Mac with no Claude session and no account: the runner's daily job, launchd or a Terminal line (part 2), as ).

## 1. Purpose and meaning
What it is: a read-only check of every drive against the plan, once a day. It never moves, deletes or changes a file; it writes only its two new report files and one heartbeat line.
What it is: (a drive full in days): it says each morning how full each drive is, how fast it grows, how many days are left, and what sits in the wrong place or over its budget, before it hurts.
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
| S07 flags | WARN70, WARN85 (drives); WRONG_PLACE, NO_HOME, OVER_BUDGET, MISSING (folders); TIMEOUT, ERROR (measures) | rules 5 to 10 |

The scale and the limits: filled by the test run (part 5).

## 2. Inputs and outputs
Inputs: the plan (--plan, default the newest registers/DISK_PLAN_V<n>.md in the value_audit base folder); df of each mount of the drives block; du -sk of each folder to measure; the previous reports DISK_REPORT_*.tsv in the out folder.
Outputs (never over an existing file):
- <out>/DISK_REPORT_<YYYYMMDD>.tsv and .md (out default ${DATA_DRIVE}/judge_scratch/disk); a second run the same UTC day writes DISK_REPORT_<YYYYMMDD>T<HHMMSS>Z.tsv and .md.
- one line appended to the heartbeat file (--hb, default ${DATA_DRIVE}/judge_scratch/hb/DSK.txt): '<date -u> DSK REPORT <drive> <pct>% ... | <warnings or none> | <report .md> <sha16>'.
- exit 0 when the report is written (warnings or not); 2 when the plan cannot be read (nothing written).
TSV columns: kind (DRIVE or FOLDER), drive, path, home, budget_gb, measure, size_bytes, size_source (measured, last:<report date>, not_measured), used_bytes, free_bytes, used_pct, growth_per_day_bytes, days_left, flags, note.
How it runs without a Claude session: (a) the JUDGE's daily job (16e) runs it right after the backups; (b) the owner, in Terminal: /Library/Frameworks/Python.framework/Versions/3.11/bin/python3 ${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/testbed/value_audit/code/disk_manager_v3.py; (c) any LaunchAgent the owner installs can run that same line.
Test-only arguments: --df-file <tsv> (drive, size, used, free bytes, in place of df), --now <YYYY-MM-DDTHH:MM:SSZ> (the run's time), --full (measure weekly rows today).

## 3. Source and processing (each rule is one marked line group in the code: '# M:r<n>')
1. Read the plan's three fenced blocks (```drives, ```scan, ```homes); a block missing or a row with the wrong number of columns: exit 2, nothing written. (the plan's data section)
2. Each drive: statvfs of its mount (or the --df-file row): size = blocks x frsize; free = bavail x frsize; used = (blocks - bfree) x frsize; used_pct = 100 x used / (used + free), 2 decimals (df's Capacity). A folder is a mount when os.path.ismount says so or its statvfs fsid differs from its parent folder's (edition 2: macOS says /System/Volumes/Data is not a mount, its fsid 16777229 differs from /System/Volumes 16777235, job 7269). A drive not mounted: its row says ERROR not_mounted and its folders are not scanned. On APFS the internal disk's used is the whole container's (every volume shares its free space): 43.05% on 6 Oct 07:47Z, where df's Data line says 41%.
3. Warnings: used_pct >= warn2_pct gives WARN<warn2> (WARN85) only; else used_pct >= warn1_pct gives WARN<warn1> (WARN70). Exactly at a level warns.
4. Drive growth: the earlier reports in the out folder whose run time is at least 20 hours and at most 7 days before now (edition 3: a second run the same day never turns minutes into a rate a day); growth_7d = (used now - used in the oldest of them) / days between; none without one. days_left = free / growth_7d when growth_7d > 0, else 'none'.
5. Scan: each child of each scan folder (names starting with '.' skipped) is matched to a homes row of its drive: the exact path, else a wildcard row '<folder>/<prefix>*' (same folder, name starts with prefix); none: NO_HOME.
6. WRONG_PLACE: a homes row whose home is not its drive, and whose path exists.
7. MISSING: a homes row measured daily or weekly whose path does not exist (a note, not a warning).
8. Measure (du -sk, KiB x 1024 bytes; one du per path, a 3,600 s limit, then TIMEOUT): rows measured daily; weekly rows on a Sunday (UTC) or with --full; never rows never (the owner's Photos library); NO_HOME children daily. A weekly row not measured today takes the size of the newest earlier report that measured it (size_source last:<YYYYMMDD>), else not_measured.
9. OVER_BUDGET: a size (measured or last) above budget_gb x 10^9 bytes; a wildcard row's budget applies to each matching child.
10. Folder growth: size now minus size in the newest earlier report at least 20 hours old (same path, both sizes known), per day of time between the two runs.
11. Write the new TSV and MD (DISK_REPORT_<YYYYMMDD>, or DISK_REPORT_<YYYYMMDD>T<HHMMSS>Z when that exists; never over a file), then append one heartbeat line. Exit 0.
12. Read only: nothing is opened for writing but the two new reports and the heartbeat (append); nothing is moved or deleted.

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
| E20 | the default plan | no --plan | the newest registers/DISK_PLAN_V<n>.md (DISK_PLAN_V2.md today) |
| E21 | an earlier report 1 hour old | one report at 07:00Z, run at 08:00Z | growth empty, days_left none |

## 5. Test cases and results
- T1, every case through the code, planted under ${DATA_DRIVE}/judge_scratch/work_DSK/tests (planted drives, plans, df numbers and earlier reports; no real drive in E1 to E18, E21):
  - edition 1 (draft dm_d1.py = code/disk_manager_v1.py daa0a79a4509bd7c), job 7264: 23 of 23 PASS (E1 to E18 with E7a, E8a, E9a, E10b, E12a).
  - edition 2 (code/disk_manager_v2.py efdb758e369c11ae), job 7270: 25 of 25 PASS (adds E19, E20).
  - edition 3 (code/disk_manager_v3.py 692eab54ec9a7d74, the one to run), job 7273: 26 of 26 PASS (adds E21).
- Breaks, each one rule changed in a copy (work_DSK/tests/dm_<job>/B*.py), every one CAUGHT on each edition (jobs 7264, 7270, 7273): B1 warnings with > in place of >= (E8 and E9 fail); B2 dot names kept (E3 fails); B3 no 7-day window (E10 and E10b fail); B4 never rows measured (E13 fails); B5 budget off by 1,000 (E7 fails).
- T2, the independent reading: no oracle (a read-only check, not a producer); the expected answers of part 4 are exact flags and numbers, written into this card before the code (work_DSK/parts/card_p2.md, then work_DSK/draft/dm_d1.py).
- T3, the real drives:
  - edition 1, job 7265 (07:32Z, 544 s): DISK_REPORT_20261006.md 86ce63260ab281d7: WDBLACK 26.30%, Expansion 88.48% WARN85, OVER_BUDGET 3, NO_HOME 93, MISSING 2; and one fault: the internal disk read "not mounted" (os.path.ismount('/System/Volumes/Data') is False on macOS; job 7269 showed its fsid 16777229 against /System/Volumes 16777235). Fixed in edition 2 (rule 2).
  - edition 3, job 7274 (07:49Z, 725 s, plan DISK_PLAN_V2.md 4151449674b57863): DISK_REPORT_20261006T074913Z.md 5c3fa5a9faa14683 and .tsv d1a4a43008d6371e: internal 43.05% (994.6 GB, 566.4 GB free), WDBLACK 25.88% (1,482.4 GB free), Expansion 88.64% WARN85 (681.7 GB free); 208 folder rows, 185 measured, 23 weekly or never not measured on a Tuesday; OVER_BUDGET 3 (work_DB2 89.9 GB, work_EXT2 31.4 GB, work_FIF 28.8 GB against 20 GB a lane), NO_HOME 93, MISSING 1 (volat_l0b_old, not made yet by DB2); the live tree 221.3 GB with its data stores, the repo folder 34.4 GB.
- T4, read only: E17 (the planted trees unchanged: 31 entries, names, sizes and times, before and after every run); the real runs wrote only their two reports in ${DATA_DRIVE}/judge_scratch/disk and one line in hb/DSK.txt.
- T5, the same inputs give the same bytes: two runs of scenario B: TSV d127080ae9d7d7b1 and MD 6857f742763ce20c both times (job 7264, work_DSK/tests/dm_7264/out_main_B).
- T6, the scale and the limits: a weekday run on the real drives takes 9 to 12 minutes (544 s and 725 s), mostly du of judge_scratch (167 to 720 folders) and of the live tree; on Sundays (or --full) the weekly Expansion rows are measured too: the census job 7115's du of those folders ran over 2 hours, so the Sunday run needs a long slot (each du stops at 7,200 s with TIMEOUT); growth and days left appear from the first report 20 hours older than a run (7 Oct).

## How the daily job runs it (for the JUDGE's 16e; no Claude session)
After the commit and the backups: /Library/Frameworks/Python.framework/Versions/3.11/bin/python3 ${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/testbed/value_audit/code/disk_manager_v3.py (exit 0 with the report written; its hb line carries every warning). Sundays: declare 180 minutes.
