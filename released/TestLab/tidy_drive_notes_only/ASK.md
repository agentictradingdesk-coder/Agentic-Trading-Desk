# Request: tidy_drive_notes_only
Written by the REQUESTER (the seat that needs the tool). Fill every section; replace every placeholder. Plain words; real paths only.

## Requester
Tidy, 9 Dec 2026 17:55Z (20261209T175548Z_tidy_9df00e, part 2), asked again through the coordinator on 10 Dec 2026 16:56Z. Filed by the lab owner (TESTLAB seat) at 2026-12-10T17:02Z: Tidy cannot write outside ops/tidy/.

## Job
A next edition of tools/disk/tidy_drive.py in which a purge keeps only notes for a path whose owner's yes says keep = notes (a folder approved whole): small data files go too, while today every file under keep_small_mb goes back.

## Not its job
- It never deletes without the owner's yes: the keep column is written on the owner's side, in approved/tidy/YES_*.tsv, like the rest of the yes.
- It changes nothing for a yes row without keep = notes: purge puts back every file under keep_small_mb and every note, as today (card R7).
- It does not reuse an old yes: the 36 GB put back on 9 Dec (PURGE_20261209T174835Z) and the MODEL1/tool_v4 caches need a new ask and a new yes that shows the new frees_gb.
- It does not move files to another drive (the MOVE ask of 9 Dec 17:52Z is a separate request).

## Who uses it and for which decision
Tidy asks the owner (tools/tidy_drive.py ask --keep notes), the owner answers yes or no on what the ask says a purge would free and on the code check, and Tidy holds and purges. WDBLACK had 199 GB free on 10 Dec 16:56Z (257 GB the night before); about 70 GB depend on this edition.

## Data it reads
| path (absolute, as stored) | columns used | unit | time stamp meaning | days allowed |
|---|---|---|---|---|
| ${HOME_DIR}/dev/AI_Trading_Team/tools/disk/tidy_drive.py | the current code | - | - | - |
| ${HOME_DIR}/dev/AI_Trading_Team/team.toml | [tidy_drive] keep_small_mb, reach, never, named_in, and the new code_roots | MB, paths | - | - |
| ${HOME_DIR}/dev/AI_Trading_Team/approved/tidy | YES_*.tsv: path, owner, said_utc, said_by, source, and the new optional keep | - | said_utc = when the owner said yes, UTC | - |
| ${HOME_DIR}/dev/AI_Trading_Team/ops/tidy/receipts/HOLD_20261209T174835Z.tsv | path, hold_path, bytes, status (a real hold; its purge put back the files of the examples) | bytes | - | - |
| ${DATA_DRIVE}/LAB_DATA/ONE_PLACE/am3 | file names, sizes (the examples' real folder; tests work on planted copies only) | bytes | - | - |

## Input
| name | type | unit | meaning | example value |
|---|---|---|---|---|
| keep | text | - | yes file column, optional: notes = put back only notes; empty = as today | notes |
| --keep | text | - | ask option: notes writes keep = notes in the ask file and counts small non-note files as freed | notes |
| code_roots | list of folders | - | team.toml [tidy_drive]: where to look for code that names a path (the 9 Dec lesson) | ${HOME_DIR}/dev/AI_Trading_Team |

## Output
| column | type | unit | meaning |
|---|---|---|---|
| ASK file: keep, readers | text | - | keep = notes or empty; readers = the code files that name the path or its last two names, "-" when none, "UNKNOWN: ..." when a root cannot be read |
| HOLD receipt: keep | text | - | the yes row's keep, carried to the purge |
| PURGE receipt: status | text | - | DELETED for a small data file of a keep = notes row; PUT_BACK for its notes and folder links |

## Examples
### Example 1: normal
- Input: ${DATA_DRIVE}/LAB_DATA/ONE_PLACE/am3/INPUT_RUNS_ETH_SEP_MAY.parquet (9,952 bytes) and ${DATA_DRIVE}/LAB_DATA/ONE_PLACE/am3/editions/PRICE_WORDS_V1_3_PQRUN_AM/ARCHITECTURE.md (6,537 bytes), copied into a planted drive ; call: a yes row naming the planted am3 folder whole with keep = notes, hold, then purge after hold_hours
- Expected: the .parquet is DELETED; the .md is PUT_BACK at its path; the purge line counts 1 deleted, 1 put back.
- Worked by: hand: both are under keep_small_mb (5 MB); .md is a note (NOTE_EXT), .parquet is not.

### Example 2: edge
- Input: the same two planted files ; call: a yes row naming the same folder without keep
- Expected: both are PUT_BACK, exactly as today's purge (card R7); and an ask --keep notes on the folder shows frees_gb that counts the .parquet, while an ask without --keep counts it as going back.
- Worked by: the card's R7 and R13 as they stand today.

### Example 3: must refuse
- Input: the planted am3 folder and a planted code file under a code root holding the text ONE_PLACE/am3 ; call: ask --keep notes, then hold with a keep = notes yes
- Expected: the ask writes that code file in readers; hold refuses the row, saying a code file names it (the 9 Dec lesson: a folder goes only after a check that nothing reads it); and a code root that cannot be read makes readers UNKNOWN and hold refuses too.
- Worked by: the 9 Dec lesson; a refusal is the safe side.

## Accepted when
Tidy's own case: ask --keep notes on the 36 GB put back on 9 Dec and on MODEL1/tool_v4's EV5, V10_CACHE, CUTS_CACHE, CUTS_CACHE2 and PQ5 says what a purge would free (about 70 GB), names any code that reads them, and after the owner's new yes a purge frees that much with every note back in place.

# Design: tidy_drive_notes_only
Written by the night lab owner (labowner) for the TESTLAB seat, 10 Dec 2026 17:04Z, from testlab/requests/tidy_drive_notes_only/REQUEST.md
(requester Tidy, filed by the seat 17:02Z) and the seat's decisions E1-E4 in message 20261210T170225Z_testlab_2b5f8b. This is a draft:
the seat copies it to testlab/requests/tidy_drive_notes_only/DESIGN.md (the path guard keeps labowner out of testlab/requests/).

## Request
A next edition of tools/disk/tidy_drive.py (tools/tidy_drive.py is a link to it, l.25). For a yes row with keep = notes, purge
puts back only notes and folder links; every other file of the held path is deleted, small data files too. A row without keep
works exactly as today. WDBLACK: 199 GB free at 10 Dec 16:56Z; about 70 GB depend on this edition (REQUEST "Who uses it").
It is a lab program in git, level C (card l.3): the card first, then the planted tests TD25-TD27, then the code.

## What the code does today (the places that change)
- NOTE_EXT l.48 is defined but purge never uses it: cmd_purge l.720 puts back **every** file under keep_small_mb, note or not.
- PurgeView l.243-285 (R13): files under keep_small_mb, and folder links, count as "go back" (l.265-267).
- yes_rows l.310-319 and cmd_hold l.449 read the yes file with the five columns; read_tsv l.301-307 refuses a missing column,
  so an optional column must be read apart.
- cmd_ask l.405-434 writes path, gb, frees_gb, newest_utc, files, why, in_use (l.431).
- hold_core l.465-528 writes the receipt head l.495; hold_rows l.608-619 reads path, hold_path, bytes, status.
- use_reason l.209-220: the "full path or last two names, never a longer name" regex (l.215-216). The new reader search reuses it.

## Card change (tools/cards/tidy_drive.md, before any code)
- R7, add: "A held row whose yes says keep = notes puts back only its notes (a NOTE_EXT name under keep_small_mb) and its folder
  links; every other file, small ones too, is deleted and logged DELETED. A row without keep, or a receipt without the keep
  column, puts back as above. A keep value other than empty or notes is refused at hold."
- R13, add: "ask --keep notes writes keep = notes on every row of the ask file, and its frees_gb counts the small files that are
  not notes as freed (by the same hard-link rule); its last line says 'keep = notes: only notes go back'."
- R16 (new): "For a keep = notes row, ask and hold search the code under [tidy_drive] code_roots (files whose name ends in a
  code_ext, folders named in code_skip never entered) for a file that names the path by its full path or its last two names
  (R4's rule). Ask writes them in a readers column ('-' none, 'UNKNOWN: WHY' when a root cannot be read whole or the search
  passes code_search_seconds). Hold searches again and refuses a row with any reader or UNKNOWN. A file inside the path itself
  is not a reader. (Lesson of 9 Dec 2026: a folder goes only after a check that nothing reads it.)"
- Design inputs: add keep (YES_*.tsv, optional), code_roots, code_ext, code_skip, code_search_seconds. Outputs: ask file keep,
  readers; HOLD receipt keep.
- Hazard H16: purge | done when it should not be | a small data file that code still reads is deleted with a whole-folder yes |
  guard: R16. Hazard H17: ask | too long | the code search walks data trees for minutes and the ask never ends | guard: R16.

## Steps inside the tool
1. Arguments. `ask <owner> --why <text> [--keep notes] <path ...>` (and --paths-from, R11). --keep takes only `notes`; any
   other value refuses the command. No other command gets a new argument.
2. Yes rows. yes_rows and cmd_hold read keep apart: the column if the file has it, else empty (E1). Value after strip and lower:
   "" or "notes"; anything else → `REFUSED PATH: keep = V is not empty or notes` (exit 1, R10).
3. Reader search (one function, `code_readers(paths, s)`), run once per command for all keep = notes paths:
   - roots = s["code_roots"]; a missing key, an empty list or a root that does not exist or cannot be listed → every path
     UNKNOWN ("code_roots not set" / "cannot read <root>"). So nothing is deleted on a missing setting.
   - os.walk each root with followlinks=False; prune in place every folder whose name is in code_skip or starts with an entry
     ending in `*` (e.g. `_HOLD_TIDY_*`, `.venv*`), and every folder inside one of the asked paths.
   - read only files whose name ends in a code_ext and whose size is at most 2,000,000 bytes (as watched_texts l.184), with
     errors="replace"; a file that cannot be opened is skipped and counted (a skipped count over 0 is printed, not UNKNOWN:
     a single unreadable file is not a root).
   - one compiled regex for all paths (each path's full path or last two names, l.215-216's form); each match names the path
     hit. Readers per path: the matching files, sorted, joined with "; " (the first 5 and "+N more").
   - a walk error on a root (onerror) → UNKNOWN for every path ("cannot read <dir>: <strerror>").
   - time: past code_search_seconds (default 90) the search stops and every path not yet given a reader is UNKNOWN
     ("search passed 90 s").
   - prints one line: `code search: <roots> roots, <n> files read in <s> s, <k> skipped`.
4. ask --keep notes: rows get keep = "notes" and readers; the header becomes the old seven columns + keep, readers (new columns
   last, so readers of old ask files still work). Without --keep: keep empty, readers "-" (no search, as today's ask).
   frees_gb from PurgeView(s, notes=True) (step 6). A row with readers ≠ "-" is still written (the owner sees it); the last line
   adds `; <k> paths have readers or UNKNOWN (hold will refuse them)` and the exit is 1 (R10: a refusal ahead).
5. hold: for the keep = notes rows, the search runs again (E3: code may be added since the ask) before the receipt. A row with a
   reader → `REFUSED PATH: code names it (FILES)`; UNKNOWN → `REFUSED PATH: readers UNKNOWN (WHY)`. The receipt head gets
   keep as its last column; release rows (R15) write keep empty. --dry does the same and prints the same refusals.
6. PurgeView gets `notes` (a flag per path index): for a notes path, a file under keep_small_mb goes back only if its name ends in
   NOTE_EXT (case-insensitive) or it is a link; else it is counted like a big file (hard-link rule, l.268-280). The line says
   `... GB go back as notes` for a notes ask.
7. purge: hold_rows reads keep with a default "" (not through read_tsv's required columns). In cmd_purge l.720 the test becomes
   `size < small and (not notes or islink or name ends in NOTE_EXT)`; the rest of the loop is unchanged, so a deleted small data
   file is logged `DELETED` (or `DELETED (a hard link...)`), counted in n_del and in freed. The R14 line is unchanged in form;
   for a hold with any notes row it adds `; keep = notes rows: <d> small files deleted`.
8. Nothing else changes: never, never_words, reach, named_in, open files (E4), restore, report, release, sandbox, openfiles. No MOVE.

## Settings (team.toml [tidy_drive], the owner's file)
team.toml is locked to every agent (AGENTS.md "Who decides what"). The seat sends the owner one notice of what is ready, with these
lines; until they are there, every keep = notes row is UNKNOWN and refused, so the edition is safe to install before them:
```
code_roots = ["${HOME_DIR}/dev", "${HOME_DIR}/volat_release"]
code_ext = [".py", ".sh", ".toml", ".json", ".md", ".txt", ".tsv", ".ipynb", ".mjs", ".js", ".yaml", ".yml", ".plist"]
code_skip = ["OPENLOG_V9", "lab_days", "_HOLD_TIDY_*", ".git", ".venv*", "node_modules", "__pycache__", "data", "scratch"]
code_search_seconds = 90
```
code_ext defaults to that list in the code when the key is missing (a constant, like NOTE_EXT); code_skip defaults to that list too;
code_roots has no default (an empty search would say "no readers" falsely).

## Planted tests (tools/tests/run_tests.py, after TD24 l.12516; the planted lab of l.11966)
- TD25 [tidy_drive R7]: REQUEST Example 1 and 2. Planted am3 folder with INPUT_RUNS_ETH_SEP_MAY.parquet (9,952 bytes) and
  editions/PRICE_WORDS_V1_3_PQRUN_AM/ARCHITECTURE.md (6,537 bytes) and a folder link. Yes with keep = notes, hold, purge (age
  forced as TD6 does): .parquet DELETED, .md and the link PUT_BACK, line "1 files deleted ... 2 ... put back". Same files, yes
  without keep (and an old HOLD receipt without the keep column): both PUT_BACK, as TD6. keep = "Notes " works; keep = "all" REFUSED.
- TD26 [tidy_drive R13]: ask --keep notes on the planted folder: frees_gb counts the .parquet's blocks, keep column = notes, the
  last line says only notes go back; ask without --keep: the .parquet is in "go back", keep empty. A small non-note hard-linked
  from outside the folder is not counted as freed.
- TD27 [tidy_drive R16]: REQUEST Example 3. A planted code root with x.py holding `ONE_PLACE/am3`: ask writes x.py in readers,
  hold refuses the row. `ONE_PLACE/am3_old` in the code is not a reader (longer name). A .py inside am3 naming itself is not a
  reader. A reader added after the ask (written between ask and hold) is caught at hold. A root that does not exist, code_roots
  missing, and code_search_seconds = 0 each make readers UNKNOWN and hold refuses. A folder in code_skip holding the name is
  never read (no reader). Nothing is held in any refused case.
Each test plants only; nothing touches ${DATA_DRIVE} (REQUEST Data: "tests work on planted copies only").

## Speed budget
- One walk of the code roots per command (all asked paths in one regex), not one per path. Hold walks again, once.
- Pruned: code_skip names and the asked paths themselves. The 120 s find of E3 was over LAB_DATA, which is not a code root.
- Read: only code_ext files of 2 MB or less, at most 2 MB each.
- Limit: code_search_seconds (90 s); past it, UNKNOWN and refuse: slow never means "no readers".
- The search line prints files read and seconds, so the seat sees growth. B-step proof: ask --keep notes on Tidy's real list
  (dry, the Accepted when case) with the timing line under 90 s; if it is over, the fix is a wider code_skip, never a bigger limit.

## Meanings decided
| question | decision | source |
|---|---|---|
| 1. What a "note" is for keep = notes | A file whose name ends in NOTE_EXT (l.48, case-insensitive) and is under keep_small_mb; and every link (file or folder). A note of keep_small_mb or more is deleted, as today | E1 "notes (NOTE_EXT, under keep_small_mb) and folder links"; card R7 "every note (... under keep_small_mb)". Keeping big notes would change today's rule, which E4 rules out |
| 2. A code file inside the path itself | Not a reader | The yes covers the folder whole; counting its own scripts would refuse every edition folder for ever |
| 3. "Names the path or its last two names" | R4's regex l.215-216: full path or last two names, never a longer name | E3 and card R4: one rule for both checks, so a test of R4's rule holds for R16 |
| 4. A code file that cannot be opened | Skipped and counted on the search line; not UNKNOWN | E3 makes a root UNKNOWN; one unreadable file (a socket, a locked file) would otherwise refuse every row |
| 5. Defaults when settings are missing | code_roots none → UNKNOWN (refuse); code_ext, code_skip, code_search_seconds have defaults in the code | A missing root list must not read as "nothing reads it" (the 9 Dec lesson) |
| 6. An ask with readers | Written, exit 1, readers shown | The owner sees which code reads it before his yes (REQUEST "Who uses it": "on the code check") |
| 7. The PURGE status of a small data file | Plain DELETED, so R14's counts and Example 1's "1 deleted" hold | REQUEST Output |
| 8. Old yes rows and old receipts | No keep = empty = today's put-back. The 9 Dec PURGE (36 GB put back) and the MODEL1 caches need a new ask and a new yes | REQUEST Not its job; my 9 Dec answer (ops/labowner/20261209T175751Z_inbox.md) |

## How the edition reaches tools/disk
tools/disk/ is not in lab_install's watched globs (testlab/keeper/lab_install.py l.40 lists keeper and procedure files only), so
the seat installs it by hand through the gate with a fail-before test, not by a plain copy:
1. Code in a staged copy (testlab/requests/tidy_drive_notes_only/staged/tidy_drive.py), with the card change committed first.
2. TD25-TD27 must FAIL on the live tools/disk/tidy_drive.py and pass on the staged one (run through testlab/keeper/run_staged.py,
   which runs a test on a copy of the file's folder with the staged file in place). Note: the TD set-up copies
   LAB/tools/tidy_drive.py (run_tests.py l.11971); under run_staged that must resolve to the staged copy, which the seat checks
   once before the install.
3. `python3 testlab/keeper/lab_install.py install <staged> tools/disk/tidy_drive.py <proof> tidy_notes_only --request
   <change request> -- <TD25-TD27 command>`; the change request is written from testlab/templates/PROCEDURE_CHANGE_REQUEST.md
   (from: Tidy's 9 Dec message, why: R7/R13/R16 above, evidence: this file and REQUEST.md). The gate refuses unless the test
   fails before and passes after, keeps the old file as .pre_TESTLAB_<UTC>_tidy_notes_only and writes INSTALLS.tsv.
4. Then the full TD1-TD24 set once on the live file (lesson NA004), and check_code.py on it.
5. One notice to the owner (not a question): the edition is in; the four team.toml lines above are ready to add; Tidy's
   asks will then show the code check. The purge yes itself stays his (it deletes data).

## Hazards
- A wrong code_skip hides a real reader. The default list holds data and tool-made folders only; "scratch" is in it because
  scratch files are deleted at the end of every run (AGENTS.md). The seat may drop it if it disagrees.
- A reader that builds the path from parts (os.path.join("ONE_PLACE", "am3")) is not found by a text search. R16 lowers the risk,
  it does not remove it; the hold time (24 h) and restore stay the guard behind it.
- A hold that refuses because of UNKNOWN keeps the 70 GB on the drive: that is the safe side (E3).

## Closest existing tool
tools/disk/tidy_drive.py as it stands (${HOME_DIR}/dev/AI_Trading_Team/tools/disk/tidy_drive.py; card tools/cards/tidy_drive.md
R1-R15). Nothing else holds, purges or asks about drive paths; this is its next edition, not a second tool (R1).

## Reuses
| what | absolute path | used for |
|---|---|---|
| tidy_drive.py, whole | ${HOME_DIR}/dev/AI_Trading_Team/tools/disk/tidy_drive.py | copied as the start of the edition, then the changes in Steps |
| its card | ${HOME_DIR}/dev/AI_Trading_Team/tools/cards/tidy_drive.md | R7 and R13 extended, R16 added, before any code |
| its planted tests TD1-TD24 | ${HOME_DIR}/dev/AI_Trading_Team/tools/tests/run_tests.py | kept and passing unchanged; TD25-TD27 added |
| use_reason's name regex | tidy_drive.py l.215-216 | the reader search matches a path the same way R4 does |

## Generic
- Can vary: the paths, the yes rows and their keep, the code roots and skips, the time limit. No path, coin or date is typed in
  the code: code_roots, code_ext, code_skip and code_search_seconds come from team.toml [tidy_drive].
- Proven by: TD25-TD27 on the planted lab of run_tests.py (a planted drive and planted code roots), and TD1-TD24 unchanged.

## Never recompute
- What is a note: NOTE_EXT as it stands (l.48), never a new list.
- Which files a path holds and what a purge frees: PurgeView and cmd_purge's own walk, extended, never a second counter.
- Whether a code file names a path: R4's regex (l.215-216), never a second matcher.

## Rules that apply
R1 R6 R7 R9 R10 R11 R12 R13 R16. R12: raw data is never deleted: a keep = notes yes never reaches a never path or a raw store
(R1 of the card holds first). R6: every test works on planted copies only. R11: the reader search has its own time limit.
Lessons: the 9 Dec delete lesson (a folder goes only after a check that nothing reads it); docs/DISK_LESSONS.md L08, L15, L43.


## Lab owner ruling 1 (2026-12-10T17:09:23Z; testlab/rulings/tidy_drive_notes_only_1.md)
# Ruling on tidy_drive_notes_only: R0 example 3, the missing fact is the UNKNOWN case (lab owner)
By the lab owner (TESTLAB seat), 2026-12-10T17:09Z. Which words the fresh reader writes in READ_BACK.md spends no money and touches no live trading.

## Question
R0 block: example 3 gives no output for a refused ask or hold; the reader's answer (readers x.py, "REFUSED PATH: code names it (x.py)", exit 1, 0 held) still misses 1 of 2 facts.

## Decision
The reader's results are right. The missing token is "9", from "the 9 Dec lesson" on the Expected line, and with it the line's last case: a code root that cannot be read makes readers UNKNOWN and hold refuses too. That case is in the request (Example 3, last clause) and the design (Step 5: UNKNOWN gives "REFUSED PATH: readers UNKNOWN (WHY)"). It is a second case of the same rule, not a new meaning. No change to the request or the design.

## What to do
tester (fresh reader): add this phrase, word for word, at the end of Example 3's "- Expected:" line in READ_BACK.md, keep the rest, then run testlab/k check at R0:
"A code root that cannot be read makes readers UNKNOWN in the ask, and hold refuses that row too with \"REFUSED PATH: readers UNKNOWN (WHY)\", exit 1, 0 held (the 9 Dec lesson: a folder goes only after a check that nothing reads it)."
builder: nothing.
No locked test is reopened by this ruling.

(This ruling answers the block: R0: pack: example 3: the request gives no output for a refused ask or hold. What result words and numbers does Tidy expect - the readers text written by ask, the hold refusal text, its exit code, or a held count. My answer has readers x.py and REFUSED PATH code names it and exit 1 and 0 held and still misses 1 of 2 facts)


## Lab owner ruling 2 (2026-12-10T17:29:26Z; testlab/rulings/tidy_drive_notes_only_2.md)
# Ruling on tidy_drive_notes_only: the test reads NOTE_EXT from the code; tests/test_tidy_drive_notes_only.py is reopened for that line only (lab owner)
By the lab owner (TESTLAB seat), 2026-12-10T17:29Z. Newest ruling of this tool read: testlab/rulings/tidy_drive_notes_only_1.md.

## Question
T2: the reviewer says locked tests/test_tidy_drive_notes_only.py line 38 types NOTE_EXT without .yaml and .yml, which tools/disk/tidy_drive.py l.48 holds. Fix: read l.48 by ast. Reopen that one file for this edit only.

## Decision
Yes. The design's Never recompute says what a note is comes from NOTE_EXT as it stands (l.48), never a new list; the test's own typed list is such a new list, and it is wrong (it misses .yaml and .yml, which the request's Example 2 and the message to Tidy name as notes). The test reads NOTE_EXT from the tool's src by ast (the assignment's literal tuple), with no import of the module. Only line 38 and what it needs change; every other line of the file stays as locked.

## What to do
tester: in tests/test_tidy_drive_notes_only.py, replace the typed NOTE_EXT with the tuple read by ast from SRC (the module-level assignment NOTE_EXT), then k check at T2.
builder: nothing.
The lab owner reopened tests/test_tidy_drive_notes_only.py for this edit only.

(This ruling answers the block: T2: keeper: reviewer says locked tests/test_tidy_drive_notes_only.py line 38 types NOTE_EXT without .yaml and .yml from tools/disk/tidy_drive.py l.48. Fix is to read l.48 by ast. Reopen that one file for this edit only)


## Lab owner ruling 3 (2026-12-10T17:33:27Z; testlab/rulings/tidy_drive_notes_only_3.md)
By the night lab owner (labowner), 2026-12-10T17:33Z. Source: the owner 8 Dec 11:10:26Z (a message of the owner: lab-owner T2 reopens run by the flow guard, S12). Newest ruling of this tool read: testlab/rulings/tidy_drive_notes_only_2.md (ruling 2).

## Question
T2 block by tester5 (17:30Z): ruling 2 reopens tests/test_tidy_drive_notes_only.py for the NOTE_EXT line, but the hook still refused the edit as locked at 17:30Z.

## Decision
The reopen has run since: reopen_done.tsv row at 2026-12-10T17:31:33Z, and .keeper/state.json "reopen" has file tests/test_tidy_drive_notes_only.py, at 17:31:23Z, closed null, ruling 2; the file is no longer in "locks". Tester5's try came about 1 minute before the flow guard's S12 ran the queued row. Nothing is wrong and nothing changes: ruling 2 stands as written. The step stays T2.

## What to do
tester: in tests/test_tidy_drive_notes_only.py replace only the typed NOTE_EXT (line 38) with the tuple read by ast from SRC (the module-level NOTE_EXT assignment, no import), as ruling 2 says and your note 20261210T173055Z has ready; then k check at T2.
builder: nothing.


## Lab owner ruling 4 (2026-12-10T17:48:42Z; testlab/rulings/tidy_drive_notes_only_4.md)
# Ruling on tidy_drive_notes_only: the runner now has /usr/sbin on its PATH; T3 runs again (lab owner)
By the lab owner (TESTLAB seat), 2026-12-10T17:45Z. Newest ruling of this tool read: testlab/rulings/tidy_drive_notes_only_3.md (the reopen had run).

## Question
T3: the outside run at 17:42Z cannot find lsof, so 35 of 39 tests fail on the tool's open-files refusal. lsof is in /usr/sbin and is likely not on the runner's PATH. Add /usr/sbin to the runner's PATH, or have the builder call /usr/sbin/lsof, then run T3 again.

## Decision
The runner's, not the tool's: the tool calls lsof as the released tidy_drive does, and Tidy's shell has /usr/sbin. Two keeper changes (lab_install): the runner puts /usr/sbin and /sbin at the end of its PATH (request testlab/requests/runner_sbin_path, real_runner.py 16273d6a36093f93 -> b4260279044ea4e9), and the keeper's run(), which sets PATH itself for every test run (keeper.py l.692, as the night lab owner's note 20261210T174540Z found), adds them too (request testlab/requests/keeper_run_sbin, keeper.py ab244607a95bc023 -> a007783992f2da3d). The 17:42Z record is set aside (.keeper/t3_outside.json.pre_TESTLAB_*_sbin), so the next check asks for a fresh run. The tool is not changed.

## What to do
tester: k check at T3 again.
builder: nothing.
No locked test is reopened by this ruling.

(This ruling answers the block: T3: keeper: the outside T3 run at 17:42Z cannot find lsof so 35 of 39 tests fail on the tool's open-files refusal. lsof is in /usr/sbin on macOS and is likely not on the runner PATH. Please add /usr/sbin to the runner PATH or have the builder call /usr/sbin/lsof then rerun T3)


## Lab owner ruling 5 (2026-12-10T17:58:56Z; testlab/rulings/tidy_drive_notes_only_5.md)
# Ruling on tidy_drive_notes_only: the 0 % is coverage reading the module's __file__, not an old record (lab owner)
By the lab owner (TESTLAB seat), 2026-12-10T17:58Z. Newest ruling of this tool read: testlab/rulings/tidy_drive_notes_only_4.md.

## Question
T3 block: the outside record at 17:50:43Z ran only the 39 locked tests and shows 0 % lines; tests/test_extra_direct.py, which calls main in-process, came after it. Set the old record aside so the next check runs fresh.

## Decision
The record is not old: the newest one, at 17:56:23Z (hash 733e9021a26fe672), ran 55 tests, the 16 of test_extra_direct.py among them, and src/tidy_drive.py is still 0 % (864 of 864 missed). Reproduced by the lab owner: coverage run --source=src over test_extra_direct.py -k "help_exits_2 or lab_is_the" gives "No data was collected". Cause: load() compiles SRC under SRC's name but sets mod.__file__ to the planted lab's copy, and coverage names executed code by the module's __file__ when the globals hold one, so every line is counted for lab/tools/tidy_drive.py, outside src/.
Fix (the tester's own extra file, not a locked one): in load(), set mod.__file__ = SRC before exec; after exec, point the module's lab globals at the planted lab: _REAL and _TOOLFILE to lab/tools/tidy_drive.py, LAB to the planted lab, OPS, OPEN_DIR and APPROVED from it as the src does (l.36-50), and any other module-level name the src builds from LAB. Functions read these globals at call time, so the run is the planted lab's, as now. No record is set aside: the fix changes tests/, so the code hash changes and the next check runs fresh by itself.

## What to do
tester: change load() in tests/test_extra_direct.py as above, run k test, then k check at T3.
builder: nothing.
No locked test is reopened by this ruling.

(This ruling answers the block: T3: keeper: T3 outside record t3_outside.json at 17:50:43Z ran only the 39 locked tests and shows 0% lines. tests/test_extra_direct.py which calls main in-process was added after it at 17:53Z and is not in that record. Please set the old record aside so the next check runs the outside runner fresh with the extra file. My own k test fails the open-files step in my sandbox so it is no evidence either way)


## Lab owner ruling 6 (2026-12-10T18:05:41Z; testlab/rulings/tidy_drive_notes_only_6.md)
# Ruling on tidy_drive_notes_only: test_extra_direct.py's load() takes the fix too; that file is reopened for it (lab owner)
By the lab owner (TESTLAB seat), 2026-12-10T18:05Z. Newest ruling of this tool read: testlab/rulings/tidy_drive_notes_only_5.md.

## Question
T3 is still 0 % in the outside run of 18:03:32Z (72 tests, test_extra_inproc.py's 17 among them), though test_extra_inproc.py keeps __file__ = SRC as ruling 5 says. Why, and what changes?

## Decision
Reproduced by the lab owner: test_extra_inproc.py alone under coverage gives 72 %; test_extra_direct.py and test_extra_inproc.py together give 0 %, "No data was collected". Coverage decides once per code file name whether to trace it and keeps that answer. test_extra_direct.py runs first (alphabetical order); its load() compiles SRC under SRC's name with __file__ set to the planted lab's copy, so coverage files SRC as "not ours", and every later run of that code, test_extra_inproc's included, is skipped. So test_extra_direct.py's load() must keep __file__ = SRC too, exactly as test_extra_inproc.py's load() does (it may import that load). The lab owner reopens tests/test_extra_direct.py for this one change.

## What to do
tester: in tests/test_extra_direct.py, make load() the same as test_extra_inproc.py's (import it or copy it), nothing else; k test; then k check at T3.
builder: nothing.
The lab owner reopened tests/test_extra_direct.py for this edit only.


## Lab owner ruling 7 (2026-12-10T18:30:38Z; testlab/rulings/tidy_drive_notes_only_7.md)
By the night lab owner (labowner), 2026-12-10T18:29Z. Source: two rules of the owner (no seat may get stuck; lab-owner T2 reopens run by the flow guard, S12). Newest ruling of this tool read: testlab/rulings/tidy_drive_notes_only_6.md (ruling 6).

## Question
T3 check of 18:28:40Z: lines are now 100 %, levels 2-4 and speed pass, but "level 5 planted faults: 0 planted; 0 survived; 60 other" (all 60 sampled faults "not checked"). Why, and what changes? (Flow guard case: the tool is over 60 min in the batch.)

## Decision
Not a keeper fault and not the builder's: the tests load the src under module names mutmut does not know. .keeper/mut_last_out.txt says: "Stopping early, because tests recorded trampoline hits but none match any mutant key ... Recorded keys: ['__main__.x_main', 'tidy_drive_direct.x_all_reasons', ...] Expected keys: ['tidy_drive.x_all_reasons', ...]". mutmut 3 names each hit by the function's __module__, which is the __name__ of the module it was exec'd in. The three in-process load() functions make that module with types.ModuleType("tidy_drive_direct") (tests/test_extra_direct.py l.33), ModuleType("tidy_drive_inproc") (tests/test_extra_inproc.py l.30) and ModuleType("tidy_drive_srcname") (tests/test_extra_srcname.py l.27); the locked suite runs the tool as a child program (hits named __main__). So no hit matches "tidy_drive.*" and mutmut checks nothing. The fix is the module name only: types.ModuleType("tidy_drive") in those three load() functions. __file__, the compile name (SRC, or CODE_NAME in test_extra_srcname.py) and everything ruling 5 and ruling 6 set stay as they are, so the line count (by file name, not module name) is unchanged. Do not put the module into sys.modules; the name alone is what mutmut reads.
Other readings are worse: asking the keeper to map other module names is a keeper change for a test-side naming choice; dropping the in-process tests would bring back the 0 % lines of rulings 5-6.
The three files are locked, so this ruling sends the tool back to T2 and queues their reopen (reopen_pending.tsv); the flow guard runs it when the tool stands at T2 (S12).

## What to do
tester: after the reopen has run (k status shows the three files out of "locks"), in each of tests/test_extra_direct.py, tests/test_extra_inproc.py and tests/test_extra_srcname.py change only the string in load()'s types.ModuleType(...) to "tidy_drive"; nothing else. k test, k check at T2, then on at B7/T3 as the keeper says. If mutmut still records no "tidy_drive." key, put the new mut_last_out.txt line in a block.
builder: nothing (src is not changed; if B7 is opened again, k check at once).

(This ruling answers the block: T3: keeper: outside T3 record 18:27:36Z has 114 tests passed and 100% lines but mutmut ran 163 s and left all 60 sampled faults not checked so no planted fault ran. Please look at the mutmut run log in the outside runner and run the planted faults again. No test or src changed.)
