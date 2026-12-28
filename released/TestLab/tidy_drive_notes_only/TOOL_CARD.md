# tidy_drive_notes_only: tool card (TIDY_DRIVE_NOTES_ONLY_V1_0)

## What it does
A next edition of tools/disk/tidy_drive.py in which a yes row with keep = notes makes purge put back only its notes (a NOTE_EXT name under keep_small_mb) and its links and delete every other file, small data files too, after ask and hold have checked under [tidy_drive] code_roots that no code file names the path (any reader or UNKNOWN refuses the row).

## Command
`python3 src/tidy_drive.py ask <owner> --why <text> [--keep notes] <path ...> | hold <yes_file> [--dry] | purge (the edition of tools/disk/tidy_drive.py, same commands, settings from team.toml [tidy_drive]: keep_small_mb, reach, never, named_in, code_roots, code_ext, code_skip, code_search_seconds)`

## Inputs
Not parquet: this lab program reads and writes TSV, as tools/disk/tidy_drive.py does today (rule R3 is not in the design's rules). Inputs: approved/tidy/YES_*.tsv with columns path, owner, said_utc, said_by, source (text, said_utc = UTC time of the owner's yes, YYYY-MM-DDTHH:MMZ) and the new optional keep (text, empty or notes after strip and lower); the HOLD receipt ops/tidy/receipts/HOLD_<UTC>.tsv with path, hold_path, bytes (int, bytes), files, newest_utc, owner, said_utc, said_by, yes_file, status and the new optional keep (an old receipt without keep reads keep empty); the held drive paths (file names, sizes in bytes, links); the code files under team.toml [tidy_drive] code_roots whose name ends in a code_ext and whose size is at most 2,000,000 bytes.

## Outputs
ASK file (TSV): one row per asked path, the old seven columns path, gb, frees_gb, newest_utc, files, why, in_use then keep (notes or empty) and readers (the code files naming the path, sorted, joined with '; ', first 5 and +N more, '-' when none, 'UNKNOWN: WHY' when a root cannot be read or the search passes code_search_seconds). HOLD receipt (TSV): one row per held path, today's columns plus keep last. PURGE receipt (TSV): one row per file of a held path, status DELETED for a small non-note file of a keep = notes row, PUT_BACK for its notes and links, and today's statuses for every other row. Not parquet (see input).  Key columns: ASK file and HOLD receipt: path. PURGE receipt: the file's path within its held path.. Receipt: The tool's own receipts in ops/tidy/receipts: HOLD_<UTC>.tsv rows with keep; PURGE_<UTC>.tsv rows with status; the R14 purge line (n deleted, n put back, GB freed) plus '; keep = notes rows: <d> small files deleted' when any notes row; the code search line 'code search: <roots> roots, <n> files read in <s> s, <k> skipped'..

## Limits
Real days: no: it reads no market day. It reads the owner's yes files, its own TSV receipts, team.toml and file names and sizes on the drive; its tests work on planted copies only (card R6).. Imports: csv,datetime,os,re,shutil,stat,subprocess,sys,time. Mutation survivors: tidy_drive.xǁPurgeViewǁline__mutmut_7 

## Tests
tests/ (pytest). Pass lines: {"tests": "every test passes", "coverage": "every line of src/ is run by a test (100%)", "planted_faults": "every planted fault is caught, or named with its reason", "speed": "the tester's speed test passes", "chance": "on shuffled input the judge sits at its chance line (when the tool has one)", "real_days": "the verdict on real days passes in both halves; a FAIL stays a FAIL"}. Judge: tests.

## How to change
A change is a new edition through the test lab's keeper and release_testlab.py; never edit an installed edition.

## Owner
the owner (asked 7 Dec 2026). Built by builder5, tested by tester5,
kept by the TESTLAB seat.
