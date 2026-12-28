# tidy_drive_holes: tool card (TIDY_DRIVE_HOLES_V1_0)

## What it does
A next edition of tools/disk/tidy_drive.py whose code search says UNKNOWN with its reason, never "no reader", for a path when part of the code was not searched for that path: a large code file is read in pieces, a file that cannot be read is named, and the files inside one asked or yes path are left out for that path alone.

## Command
`python3 src/tidy_drive.py ask <owner> --why <text> [--keep notes] <path ...> | hold <yes_file> [--dry] (the next edition of tools/disk/tidy_drive.py: the same commands and arguments, nothing new to type; settings from team.toml [tidy_drive])`

## Inputs
Not parquet: this lab program reads and writes TSV, as tools/disk/tidy_drive.py does today (rule R3 is not in the design's rules). Inputs: the folder paths of ask, or approved/tidy/YES_*.tsv with columns path, owner, said_utc, said_by, source (text, said_utc = UTC time of the owner's yes) and the optional keep (empty or notes); and the code under team.toml [tidy_drive] code_roots: every regular file of any size whose name ends in a code_ext, read as text or, if binary, all the same. A file above 2,000,000 bytes is read in pieces and finds the same readers as if read whole. Folders in code_skip are never entered and links are not followed, as today; the search runs at most code_search_seconds (seconds). A code file inside an asked or yes path is left out for that path alone and searched for the others, all in one walk. The scheduled jobs, runner jobs, keep lists and registers are read as today.

## Outputs
READERS file (TSV, ops/tidy/checks/READERS_<UTC>.tsv, columns path and reader, both text): one row per searched path and file that reads it, every pair, sorted; a path with no reader has one row with '-', an UNKNOWN path one row with 'UNKNOWN: <reason>'. ASK file (TSV): one row per asked path, the same nine columns as today; its readers column holds the first 5 readers and '+N more', or '-', or the same 'UNKNOWN: <reason>'. New reasons, for a path with no reader only: (1) some code file could not be read: 'cannot read <full path of the first such file>: <error> (<n> not searched)', for every such path; (2) else, no code file outside the path was read: 'no code searched for this path'. Reasons of today stay, first in this order: code_roots not set, a root or folder that cannot be read (both for every path), the time limit. A path with a reader keeps its readers under (1). When files could not be read, the command's last line is 'code search NOT WHOLE: <n> files not searched, first <full path>: every path with no reader is UNKNOWN'; a search cut by the time limit keeps today's CUT SHORT line as the last one. Not parquet (see input).  Key columns: READERS file: path, reader. ASK file and HOLD receipt: path.. Receipt: No new receipt: the HOLD, PURGE and RESTORE receipts in ops/tidy/receipts keep their columns. The record of a search is the READERS file (path, reader) and the line 'code search: <roots> roots, <n> files read in <s> s, <k> skipped', k being the code files that could not be read. Exit codes as today: ask exits 1 when a path is refused, has a reader or is UNKNOWN; hold refuses such a row, holds nothing of it and exits 1..

## Limits
Real days: no: it reads no market day. It reads the owner's yes files, team.toml and the text of programs and registers; its tests work on planted copies, never a real drive.. Imports: csv,datetime,glob,json,os,re,shutil,stat,subprocess,sys,time,tomllib. Mutation survivors: tidy_drive.x_cmd_check__mutmut_92 // tidy_drive.x_hold_rows_now__mutmut_98 // tidy_drive.x_watched_texts__mutmut_40 

## Tests
tests/ (pytest). Pass lines: {"tests": "every test passes", "coverage": "every line of src/ is run by a test (100%)", "planted_faults": "every planted fault is caught, or named with its reason", "speed": "the tester's speed test passes", "chance": "on shuffled input the judge sits at its chance line (when the tool has one)", "real_days": "the verdict on real days passes in both halves; a FAIL stays a FAIL"}. Judge: tests.

## How to change
A change is a new edition through the test lab's keeper and release_testlab.py; never edit an installed edition.

## Owner
the owner (asked 7 Dec 2026). Built by builder, tested by tester,
kept by the TESTLAB seat.
