# tidy_drive_release_keep: tool card (TIDY_DRIVE_RELEASE_KEEP_V1_0)

## What it does
A next edition of tools/disk/tidy_drive.py in which "a release list may carry an optional third column keep, empty or notes" and "the value is passed into the release row instead of """, so keep = notes release rows go through R7 (only notes and links go back) and R16 (the code search refuses a path some code names) with no new code path (ASK.md, Job).

## Command
`python3 src/tidy_drive.py release [--dry] (the same command and argument as the released tidy_drive, nothing new to type; ask, check, hold, purge, restore, report, sandbox and openfiles unchanged. Settings from team.toml [tidy_drive] and [[tidy_drive.release]] as now, no settings change: ASK.md Design, Generic)`

## Inputs
Not parquet, as the released version: this lab program reads and writes TSV and text. Input: each seat's release list named in team.toml [[tidy_drive.release]] (seat, list, roots), a TSV with columns path (text, one plain absolute path), time_utc (text, YYYY-MM-DDTHH:MM:SSZ, UTC, when the seat released the path) and, new, an optional column keep (text: empty or notes, read case-blind after strip, as a yes row's keep; ASK.md Data it reads and Input). A list without the keep column reads every row as keep empty (ASK.md Example 2, Meanings decided 2). The rest as the released contract: the files under each path, the text of code files under code_roots for the R16 search, the HOLD receipts already written.

## Outputs
As the released version (ASK.md Output: As now). One RELEASE row per accepted list row, given to hold_core with keep = the list row's keep instead of the fixed empty value; the HOLD receipt in ops/tidy/receipts has one row per held path and its keep column now shows that keep (empty or notes). A list row whose keep is not empty or notes is one REFUSED line 'REFUSED <path>: keep = <V> is not empty or notes', kept in ops/tidy/checks/RELEASE_ROWS_<UTC>.txt with the other refused and skipped rows, counted bad, and nothing held for it (ASK.md Design steps 2-3, Example 3). For keep = notes, purge then puts back only notes and links (card R7) and hold_core refuses a path some code under code_roots names (R16) (ASK.md Example 1 and 3). Never-list paths and KEEP rows refuse first, as now.  Key columns: Release list: path, time_utc (one row a release, as now). HOLD receipt and RELEASE_ROWS file: path (as the released version).. Receipt: No new receipt and no new column: the HOLD, PURGE and RESTORE receipts in ops/tidy/receipts and the RELEASE_ROWS_<UTC>.txt file keep their columns and lines (ASK.md Output: As now); the HOLD receipt's existing keep column carries the release row's keep. Printed lines and exit codes as today: release exits 1 when any row is refused (a bad keep value counts as refused) and 0 when nothing is refused; --dry writes and moves nothing..

## Limits
Real days: no: it reads no market day. It reads seats' release lists, team.toml, the files under the released paths and the text of programs for the R16 search; its tests work on planted copies of those trees, never a real drive.. Imports: csv,datetime,os,re,shutil,stat,subprocess,sys,time. Mutation survivors: tidy_drive.x_hold_rows_now__mutmut_315 // tidy_drive.x_hold_rows_now__mutmut_375 // tidy_drive.x_owner_of__mutmut_9 // tidy_drive.x_purge_line__mutmut_22 // tidy_drive.x_reach_reason__mutmut_16 // tidy_drive.x_settings__mutmut_10 // tidy_drive.xǁNameFinderǁ__init____mutmut_5 // tidy_drive.xǁTallyǁ__init____mutmut_2 tidy_drive.x_owner_of__mutmut_9: equivalent. Two different ledger keys of the same length cannot both equal the path or both be a folder above it, so > and >= pick the same key, and the empty key leaves best empty either way

## Tests
tests/ (pytest). Pass lines: {"tests": "every test passes", "coverage": "every line of src/ is run by a test (100%)", "planted_faults": "every planted fault is caught, or named with its reason", "speed": "the tester's speed test passes", "chance": "on shuffled input the judge sits at its chance line (when the tool has one)", "real_days": "the verdict on real days passes in both halves; a FAIL stays a FAIL"}. Judge: tests.

## How to change
A change is a new edition through the test lab's keeper and release_testlab.py; never edit an installed edition.

## Owner
the owner (asked 7 Dec 2026). Built by builder2, tested by tester2,
kept by the TESTLAB seat.
