# Request: tidy_drive_release_keep
Filed by the TESTLAB seat, 15 Dec 2026, for Tidy (20261215T060605Z_tidy_5f9f5c, 20261215T060621Z_tidy_58373f, 20261215T110357Z_tidy_8558a3); decided yes by the lab owner, ops/labowner/20261215T061418Z_for_testlab.md section 1.

## Requester
Tidy. Release lists can never free the small files of a folder: tools/disk/tidy_drive.py cmd_release (l.937-938) hard-codes "keep": "" on every release row, so purge puts back every file under keep_small_mb (card R7). Example: ASK_baker_20261215T110350Z, 2,992 paths, 6.8 GB on disk, frees 0.49 GB. About 130 GB of WDBLACK is held this way (Tidy's count).

## Job
A next edition of tools/disk/tidy_drive.py: a release list may carry an optional third column keep, empty or notes, read and checked exactly as a yes row's keep. The value is passed into the release row instead of "". keep = notes rows then go through R7 (only notes and links go back) and R16 (the code search refuses a path some code names), with no new code path.

## Not its job
- No new keep value (no "none"). Any value other than empty or notes refuses the row.
- Never-list paths and KEEP rows still refuse first, as now.
- Registering any seat's list in team.toml.

## Who uses it and for which decision
Tidy's release step: whether a seat's released folder is freed whole (small data files too) or only its big files.

## Data it reads
| path (absolute, as stored) | columns used | unit | time stamp meaning | days allowed |
|---|---|---|---|---|
| a seat's release list named in team.toml [[tidy_drive.release]] | path, time_utc, keep (optional) | - | when the seat released the path | any |

## Input
| name | type | unit | meaning | example value |
|---|---|---|---|---|
| keep | text, optional column | - | empty or notes | notes |

## Output
As now. RELEASE rows carry keep; the HOLD receipt's keep column shows it.

## Examples
### Example 1: normal
- Input: a release row for a planted folder with keep = notes, holding a 1 KB .parquet, a README.md and a folder link; no code names it.
- Expected: hold, then purge deletes the .parquet and puts back README.md and the link.
- Worked by: R7 for keep = notes rows.
### Example 2: edge
- Input: a release list without the keep column, or the column empty.
- Expected: exactly as today: every file under keep_small_mb goes back.
- Worked by: read like read_yes (optional column).
### Example 3: must refuse
- Input: a row with keep = none; and a keep = notes row whose path a .py under code_roots names.
- Expected: the first refused (KEEP_VALUES), the second refused by R16; nothing held for either.
- Worked by: KEEP_VALUES l.60 and hold_core's R16 check.

## Accepted when
1. The three examples hold, each with a test that fails on today's tidy_drive.py and passes on the new one.
2. Every existing tidy_drive test still passes.
3. Card R15 gets the line: "a release row may carry keep = notes, read and checked as a yes row's keep (R7, R16)".
# Design: tidy_drive_release_keep
Written by the TESTLAB seat, 15 Dec 2026, from the lab owner's decision (ops/labowner/20261215T061418Z_for_testlab.md section 1).

## Request
Release lists may carry an optional keep column (empty or notes), used as a yes row's keep.

## Closest existing tool
- tools/disk/tidy_drive.py (released through the tidy_drive_* editions; last tidy_drive_readers_v1_1): this is its next edition.

## Reuses
| what | absolute path | used for |
|---|---|---|
| read_tsv with optional columns | ${HOME_DIR}/dev/AI_Trading_Team/tools/disk/tidy_drive.py (yes_rows l.603) | reading keep apart |
| KEEP_VALUES, hold_core keep check | same file l.60, l.780-812 | refusing other values; R16 search |

## Steps inside the tool
1. cmd_release: read the list with read_tsv(lst, ["path", "time_utc"], ("keep",)).
2. keep = row["keep"].strip().lower(); a value not in KEEP_VALUES is a REFUSED note ("keep = V is not empty or notes"), counted bad, row skipped.
3. The release row gets "keep": keep instead of "".
4. Nothing else changes: hold_core already checks keep and runs R16 for keep = notes; purge already applies R7.

## Generic
No settings change.

## Rules that apply
R1 R2 R3 R4 R5 R6 R9 R10 R13 R14 R15.

## Speed budget
As now; the R16 search runs only for keep = notes rows, as for yes rows.

## Meanings decided
| question | decision | source |
|---|---|---|
| 1. Allowed keep values | empty or notes only | lab owner 06:14Z |
| 2. Missing column | empty (today's behaviour) | lab owner 06:14Z |

## Never recompute
Every other rule of release, hold and purge.
