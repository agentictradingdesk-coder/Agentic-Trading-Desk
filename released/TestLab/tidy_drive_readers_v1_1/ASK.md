# Request: tidy_drive_readers_v1_1
Written by the lab owner (TESTLAB seat), 12 Dec 2026, from Tidy's report of 12 Dec 09:35Z (ops/inbox/testlab/live_read/20261212T093556Z_tidy_041ad5.md); the owner asked for space today.

## Requester
Tidy. The reader search of tidy_drive (released tool tidy_drive_readers) counts DSK's own records as readers, so keep = notes refuses 33 of 46 cleared test-output paths. All 33 refusals are DSK records, not code (evidence ops/tidy/checks/HOLD_DRY_LINES_20261212T093538Z.txt).

## Job
In the reader search, leave out DSK's records: forensics/team/DSK/inventory/INV_*.tsv, DSK/trees_daily, DSK/trees_hourly, DSK/FOLDER_LEDGER_V1.tsv, DSK/notes, DSK/hourly_watch, DSK/disk_manager. A path named only there is not read by anyone. A program (.py, .sh), settings file or seat page naming the path still counts as a reader.

## Not its job
- Deleting anything (Tidy's hold and the owner's word stay as they are).
- Changing any other rule of the reader search.

## Who uses it and for which decision
Tidy: whether a cleared path may be held (moved aside) to free space.

## Data it reads
| path (absolute, as stored) | columns used | unit | time stamp meaning | days allowed |
|---|---|---|---|---|
| ${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/team/DSK | file paths only (to exclude) | - | - | - |
| the trees the released tidy_drive_readers already searches | as now | - | - | - |

## Input
| name | type | unit | meaning | example value |
|---|---|---|---|---|
| the path asked | path | - | as now | a strategy_test_out folder |

## Output
As now; the readers list no longer holds DSK record files.

## Examples
### Example 1: normal
- Input: a path named only in DSK/inventory/INV_20261201.tsv.
- Expected: no reader; keep = notes allows the hold.
- Worked by: Tidy's 09:35Z dry run (33 such paths).
### Example 2: edge
- Input: a path named in DSK/inventory/INV_x.tsv and in a .py under team/LAYERS.
- Expected: one reader (the .py); hold refused.
- Worked by: the rule above.
### Example 3: must refuse
- Input: a path named in a DSK program (DSK/tools/*.py).
- Expected: reader counted (DSK programs are not records); hold refused.
- Worked by: only the named record folders are left out.

## Accepted when
1. The three examples hold, with a test each (fail before, pass after).
2. Tidy's 46 cleared paths re-run: the 33 DSK-only refusals pass, the rest unchanged.

# Design: tidy_drive_readers_v1_1
Written by the lab owner (TESTLAB seat), 12 Dec 2026.

## Request
Leave DSK's record files out of the reader search.

## Closest existing tool
- tidy_drive_readers (released, testlab/tools/tidy_drive_readers): the search itself; this is a new version of it.

## Reuses
| what | absolute path | used for |
|---|---|---|
| tidy_drive_readers src | ${HOME_DIR}/dev/AI_Trading_Team/testlab/tools/tidy_drive_readers/src | the search |

## Steps inside the tool
1. As now. 2. Before counting a hit as a reader, drop it if its file is under one of the named DSK record paths.

## Generic
The excluded record paths are a list in settings, not code.

## Rules that apply
R1 R2 R3 R4 R5 R6 R9 R10 R13 R14 R15.

## Speed budget
As the released version.

## Meanings decided
| question | decision | source |
|---|---|---|
| 1. A record | a file under the named DSK folders or INV_*.tsv / FOLDER_LEDGER_V1.tsv | lab owner |
| 2. A reader | any program, settings file or seat page naming the path | lab owner |

## Never recompute
The rest of the search is unchanged.
