# Card: test_done.py

- level: B
- level note: proposed by its builder on 6 Dec 2026; only the owner sets a level. A fault could put a folder that is not finished test output on a seat's release list, which Tidy then deletes within the hour without the 24-hour wait. Behind it stands tidy_drive (level C): its release step checks every row again (inside the seat's roots, not changed since the row, not on the never list, not named by a keep list, register or job, no file open), and raw data, the lab days, the recorder and the minute files are on the never list whatever a list says.

## Purpose
Let every member and seat clean up its own tests as soon as each test ends. The setting is one team.toml [[tidy_drive.release]] block per seat: the folders its tests write (roots) and its list of finished tests. When a test ends, the seat runs this one command on the test's folder; the row it writes is the seat's word that the folder is its own finished test output and not needed, and Tidy's hourly round deletes it (tidy_drive release, then purge, card tidy_drive.md R15). Nobody has to work out later what a folder was.

## Requirements
- R1: The tool shall, with SEAT PATH --why TEXT [--result FILE], append one row to the list of SEAT's block in team.toml [[tidy_drive.release]] (a seat with no block is refused): path, bytes (on disk), GB, test_id (the why), result_file (or -), time_utc (the clock at the call, YYYY-MM-DDTHH:MM:SSZ), note; the list gets its header when it is new. It writes nothing else.
- R2: The tool shall refuse (exit 2, nothing written) a path that is not a plain absolute path, does not exist, is a link or lies under one; lies outside the seat's roots or is a root itself; is the list or holds it; is outside Tidy's reach, on the never list or holds a never path; is named by a keep list, a register, a scheduled job or a runner job (tidy_drive's named_in and watch_files); or is on the list already and still there. A --result file must exist and lie outside the path: what the test leaves as its result is kept. An empty --why is refused.
- R3: The tool shall, with --dry, print the row it would write and write nothing.
- R4: The tool shall print, after writing, the row and what happens next: Tidy deletes it at its next hourly round, unless a file in it changes after the row's time (then Tidy refuses the row and the seat marks it again when the test is really done).

## Design
- inputs: team.toml [tidy_drive] (reach, never, never_words, named_in, watch_files, release); the path; the clock
- outputs: one row appended to the seat's list (its own file, named in its block)
- reads: the path's tree (sizes, links), the named_in and watch_files texts; writes: the seat's list only
- clock: the clock, or --now UTC in tests
- reuses: tools/tidy_drive.py (settings, reach_reason, never_reason, use_reason with no open-file view: Tidy checks open files when it holds, size_newest, release_regs, read_tsv)
- called by: each seat and member at the end of each test (its role file, its seat page); by hand: the owner
- not here: the delete itself (tools/tidy_drive.py release and purge, Tidy's hourly duty); a folder a seat leaves off its list is Tidy's hourly ask to that seat, and an ask unanswered for a day is on the owner's board (card board.md R12)

## Hazards
- H1: mark | done when it should not be | a folder outside the seat's own test folders, a root, raw data, the lab days or a folder a job or a keep list still names goes on a list, and is deleted within the hour | guard: R2
- H2: mark | done when it should not be | the result a test leaves (its PAGE, its receipt) is deleted with its scratch | guard: R2
- H3: mark | done when it should not be | a test still writing is marked, and the files it writes after are deleted | guard: R4
- H4: mark | not done when it should | a seat cannot mark its test (no command, a list in a format Tidy cannot read), so the folder waits until someone asks what it was | guard: R1
- H5: list | done when it should not be | the same folder marked twice, so Tidy holds it twice | guard: R2

## Review
