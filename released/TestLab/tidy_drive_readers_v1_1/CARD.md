# tidy_drive_readers_v1_1: tool card (TIDY_DRIVE_READERS_V1_1_V1_0)

## What it does
A new version of the released tidy_drive_readers whose reader search does what the ask says, "leave out DSK's records" (ASK.md, Job), so that "a path named only there is not read by anyone" (ASK.md, Job), while "a program (.py, .sh), settings file or seat page naming the path still counts as a reader" (ASK.md, Job).

## Command
`python3 src/tidy_drive.py ask <owner> --why <text> [--keep notes] <path ...> | hold <yes_file> [--dry] (the same commands and arguments as the released tidy_drive_readers, nothing new to type, ASK.md Input: the path asked, as now; settings from team.toml [tidy_drive], which gains one list, reader_skip_records, the DSK record paths, as ASK.md Generic says: a list in settings, not code)`

## Inputs
Not parquet, as the released version: this lab program reads and writes TSV and text (ASK.md Data it reads: the trees the released tidy_drive_readers already searches, as now). Inputs as the released contract: the asked paths or approved/tidy/YES_*.tsv (path, owner, said_utc, said_by, source, optional keep), the text of code files under code_roots with code_ext, code_skip, code_search_seconds (seconds), and the watch_files and named_in texts. New: team.toml [tidy_drive] reader_skip_records, a list of absolute path patterns (text, fnmatch style, a folder entry covering every file under it), filled with the record paths ASK.md Job names under ${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/team/DSK: inventory/INV_*.tsv, trees_daily, trees_hourly, FOLDER_LEDGER_V1.tsv, notes, hourly_watch, disk_manager. Only file paths are read from that list (ASK.md Data it reads: file paths only, to exclude).

## Outputs
As the released version (ASK.md Output: As now): READERS file ops/tidy/checks/READERS_<UTC>.tsv, columns path and reader (text), one row per searched path and file that reads it, a path with no reader one row '-', an UNKNOWN path one row 'UNKNOWN: <reason>'; ASK file one row per asked path with the same nine columns; HOLD receipt as today. The one change: a reader file under a reader_skip_records entry is never a row and never counted, so a path named only in DSK records gets '-' and keep = notes allows its hold (ASK.md Example 1), and a .py, .sh, settings file or seat page naming it, DSK/tools/*.py included, still gives a row and a refused hold (ASK.md Examples 2 and 3).  Key columns: READERS file: path, reader. ASK file and HOLD receipt: path (as the released version).. Receipt: No new receipt and no new column: the HOLD, PURGE and RESTORE receipts in ops/tidy/receipts and the READERS file keep their columns (ASK.md Output: As now). The search line 'code search: <roots> roots, <n> files read in <s> s, <k> skipped' stays as today; files left out by reader_skip_records are not readers and add to no count of readers. Exit codes as today: ask exits 1 when a path is refused, has a reader or is UNKNOWN; hold refuses such a row and exits 1..

## Limits
Real days: no: it reads no market day. It reads the owner's yes files, team.toml and the text of programs, registers and the DSK folder paths; its tests work on planted copies of those trees, never a real drive.. Imports: csv,datetime,fnmatch,json,os,re,shutil,stat,subprocess,sys,time,tomllib. Mutation survivors: tidy_drive.x_cmd_check__mutmut_77 // tidy_drive.x_cmd_purge__mutmut_186 // tidy_drive.x_hold_rows_now__mutmut_243 // tidy_drive.x_purge_row__mutmut_130 // tidy_drive.x_reach_reason__mutmut_12 // tidy_drive.x_yes_rows__mutmut_5 // tidy_drive.xǁPurgeViewǁline__mutmut_8 // tidy_drive.xǁScreenǁclose__mutmut_58 tidy_drive.x_cmd_check__mutmut_77: drops encoding utf-8 from the OK list open, and the lab machine and the test run default to UTF-8 so the written bytes are the same and no test can tell the two apart

## Tests
tests/ (pytest). Pass lines: {"tests": "every test passes", "coverage": "every line of src/ is run by a test (100%)", "planted_faults": "every planted fault is caught, or named with its reason", "speed": "the tester's speed test passes", "chance": "on shuffled input the judge sits at its chance line (when the tool has one)", "real_days": "the verdict on real days passes in both halves; a FAIL stays a FAIL"}. Judge: tests.

## How to change
A change is a new edition through the test lab's keeper and release_testlab.py; never edit an installed edition.

## Owner
the owner (asked 7 Dec 2026). Built by builder7, tested by tester7,
kept by the TESTLAB seat.
