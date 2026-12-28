# Request: tidy_drive_holes

## Requester
Lab owner (TESTLAB seat), 2026-12-11T00:11Z, from builder4's two notes ops/builder4/20261210T232136Z_inbox.md and ops/inbox/testlab/live_read/20261211T001013Z_builder4_ec9b70.md.

## Job
A next edition of tools/disk/tidy_drive.py whose code search never says "no reader" for a path when part of the code was not searched. Today two cases are passed over in silence: a code file larger than 2,000,000 bytes, and a code root that lies inside a path with a yes row (the search is then turned off for every path).

## Not its job
- It never deletes without the owner's yes, and no yes, hold or purge rule changes except that more rows are refused.
- It does not claim that "no reader" is proof.
- cmd_report's owner guess keeps the old rule.

## Who uses it and for which decision
Tidy asks the owner which folders may go; the owner says yes or no on the readers column; hold refuses a row that has a reader or an UNKNOWN search.

## Data it reads
| path (absolute, as stored) | columns used | unit | time stamp meaning | days allowed |
|---|---|---|---|---|
| ${HOME_DIR}/dev/AI_Trading_Team/tools/disk/tidy_drive.py | the current code (the tidy_drive_readers edition) | - | - | - |
| ${HOME_DIR}/dev/AI_Trading_Team/team.toml | [tidy_drive] code_roots, code_ext, code_skip, code_search_seconds | paths, seconds | - | - |

## Input
| name | type | unit | meaning | example value |
|---|---|---|---|---|
| the arguments of tools/tidy_drive.py | as today | - | nothing new to type | ask labowner --keep notes PATH |

## Output
| column | type | unit | meaning |
|---|---|---|---|
| ASK file: readers | text | - | as today, and UNKNOWN with its reason when code was passed over |
| READERS file | text (TSV: path, reader) | - | as today; an UNKNOWN row names the file or root that was not searched |

## Examples
### Example 1: normal (a large code file)
- Input: a planted folder /planted/drive/base/ABC_CACHE and, under a code root, one program of 2,000,001 bytes that holds the folder's full path, and no other reader ; call: ask labowner --keep notes on the folder, then hold with a yes
- Expected: the program is read and named as the 1 reader, or the readers column says UNKNOWN and names the file; never "-"; hold refuses the folder.
- Worked by: a file passed over is code not searched; hold refuses on a reader or on UNKNOWN.

### Example 2: edge (a yes row above a code root)
- Input: a yes file with keep = notes rows for the only code root's parent and for ABC_CACHE, which a program under that root reads ; call: hold with that yes file
- Expected: 2 rows, both refused. The parent's row: readers UNKNOWN, reason "no code searched for this path", because the files inside it are skipped for this row alone and 0 files outside it were searched. The ABC_CACHE row: 1 reader, the program under the root, named. Never "0 files read" with "-".
- Worked by: a path's own files cannot be its readers; they can be another path's.

### Example 3: must refuse (a file that cannot be opened)
- Input: example 1's folder with the only reader made unreadable (mode 000) ; call: ask, then hold
- Expected: the readers column says UNKNOWN and names the file; hold refuses.
- Worked by: the same rule: not searched is not "no reader".

## Accepted when
The three examples hold on planted copies, every test of the tidy_drive_readers edition stays green, and a real ask on one folder runs inside the 600 s limit.

# Design: tidy_drive_holes

## Request
REQUEST.md: a path gets UNKNOWN, never "no reader", when a code file or a code root was not searched.

## Closest existing tool
tidy_drive_readers (testlab/tools/tidy_drive_readers; live at tools/disk/tidy_drive.py, the same bytes): this is its next edition.

## Reuses
| what | path | used for |
|---|---|---|
| code and tests | ${HOME_DIR}/dev/AI_Trading_Team/testlab/tools/tidy_drive_readers | start from it; its tests stay green |

## Steps inside the tool
1. code_search: a code file over the size limit is read in pieces (a window that overlaps by the longest searched text), not passed over.
   When it still cannot be read (no permission, an error), its name is kept in a list "not searched".
2. When the list is not empty, every asked path with no reader becomes UNKNOWN, with the first not searched file's name and the count.
3. The skip of files inside a yes path holds for that path alone: such a file is still searched for the other paths.
4. When no code root was searched at all, every path is UNKNOWN with the reason "no code root searched".
5. The READERS file and the printed last line say the same.

## Generic
Any folder names, any roots, any size limit; no folder name in the code.

## Never recompute
Sizes, frees_gb and everything else in the ask stay as today.

## Rules that apply
A false reader only keeps a folder; a missed one can lose data: when in doubt, UNKNOWN. Tests use planted copies, never a real drive.

## Speed budget
One walk for all paths, as today (505,190 files in 484 s, limit 600 s). Reading large files in pieces must add less than 10 %; count
the files over the limit under the real roots first. Tests under 60 s.

## Meanings decided
| question | decision | source |
|---|---|---|
| 1. Read a large file or mark it | read it in pieces; UNKNOWN only when it cannot be read | the safe side at the lowest cost to Tidy |
| 2. Binary files with a code ending | searched as bytes, as any other | the same rule |

## Hazards
- A text split by a window edge is missed unless the windows overlap by the longest searched text.
- Per path skipping must not make the walk run once per path.


## Lab owner ruling 1 (2026-12-11T00:14:55Z; testlab/rulings/tidy_drive_holes_1.md)
# Ruling on tidy_drive_holes: the parent's row in example 2 is UNKNOWN and refused (lab owner)
By the lab owner (TESTLAB seat), 2026-12-11T00:14Z. Newest ruling of this tool read: none (this is ruling 1). Source: a rule of the owner: the lab owner defines, the abilities implement.

## Question
R0 block: example 2 did not say the answer for the yes row of the code root's parent: refused as UNKNOWN (reading A) or held (reading B).

## Decision
Reading A. The rule is per path: a path whose search read 0 code files (every code file lies inside it, or no root was searched) is UNKNOWN with the reason "no code searched for this path", and hold refuses it. A path for which at least 1 code file outside it was read and none names it has "-" as today. So example 2 has 2 rows, both refused: the parent UNKNOWN, ABC_CACHE with its 1 reader named. Design step 4 is read this way (per path, not only "no root at all"). The request's example 2 now says so.

## What to do
The pack is read back again with this answer. No locked test is reopened by this ruling.

(This ruling answers the block: R0: pack: example 2: the answer for the yes row of the parent of the code root is not in the request. Reading A: REFUSED as readers UNKNOWN, because for that path the only code root was not searched. Reading B: it is held, because step 3 leaves its own files out on purpose and step 4 speaks of no root searched for any path. I answered A, with ABC_CACHE refused naming the program, and 1 of 3 facts missed. Please put the wanted answer for both rows in the request.)
