# Card: tidy_drive.py

- level: C
- level note: proposed by its builder on 6 Dec 2026; only the owner sets a level. A fault could delete data that cannot be made again.

## Purpose
Tidy looks after the whole drives, not only the project. This tool
is the only way Tidy removes anything outside the project: it reads the drive trees the disk programs keep, writes the
asks to folder owners, and moves a folder only when its owner's yes is on file, first into a hold on the same drive,
gone for good only after the hold time. The worst a fault could do: delete raw market data, the lab days, code, a
backup, or a folder its owner still needs.

## Requirements
- R1: The tool shall refuse any path on the never list ([tidy_drive] never in team.toml), or inside one, or holding one, or whose name holds one of the never words, for ask, hold and purge alike.
- R2: The tool shall refuse a path outside the reach ([tidy_drive] reach), a path that does not exist, a link, and a path that is a drive's root or a home folder itself.
- R3: The tool shall hold a path only when a yes file written by the owner's side (approved/tidy/YES_*.tsv, a folder no agent can write) names that exact path, with the owner and the date of the yes.
- R4: The tool shall refuse to hold a path any running program has open (and hold nothing when it cannot see which are open), or that a scheduled job, a runner job, a keep list, a register or a seat's page names (named_in), by its full path or its last two names, never by a longer name that starts the same. Inside Tidy's sandbox lsof sees only Tidy's own programs, so a hold there uses lsof's view only when it is whole (at least half of this user's programs that ps lists), else a snapshot of python3 tools/tidy_drive.py openfiles (run outside the sandbox) no older than open_snapshot_seconds (120); with neither, nothing is held (6 Dec 2026: the drill's held-open folder was held).
- R5: hold shall move the path into DRIVE/_HOLD_TIDY_STAMP/ on the same drive (a rename, never a copy), keeping its full path below that folder, and write a receipt (path, bytes, newest file, owner, yes file) before it moves anything; a path that cannot move is FAILED in the receipt and the rest go on. A stamp that a receipt already has is never taken again: the hold waits for the next second (6 Dec 2026: two holds in one second in a test, the second receipt overwrote the first, so its paths could no longer be restored or purged).
- R6: restore shall put every path of a hold back where it was, and refuse when something is already there. Restore and purge act only on a receipt row whose hold path is exactly where hold puts it; a receipt changed by hand stops them. Receipts, asks, snapshots, checks and reports are written by the tool alone (the hooks refuse Tidy's hand).
- R7: purge shall touch only holds older than [tidy_drive] hold_hours, and in them put back every file under keep_small_mb and every note (.md, .txt, .json, .toml, .py, .sh, .tsv, .csv under keep_small_mb), then delete the rest, and write a receipt with the bytes freed: a file it cannot delete is FAILED and the rest go on, a hard-linked file is not counted as freed, and it ends with each drive's own free space and its local snapshots. A hold younger than hold_hours is purged only when approved/tidy/PURGE_NOW_YES_FILE.txt, written on the owner's side, names every yes file it used (the owner, 6 Dec 2026 08:03Z: the work drive filled faster than a 24 h hold could free it). Every file, put back or deleted, is logged and a failure never stops the purge; a read-only folder inside the hold (never one outside it) is made writable first; the receipt is written whatever happens, so no delete goes unrecorded (6 Dec 2026: a put-back into DSK's read-only day folder stopped the first purge before its receipt).
- R8: ask shall write ops/tidy/asks/ASK_OWNER_STAMP.tsv (path, GB, newest file, files, why Tidy thinks it can go), and refuse any path R1 or R2 refuses, so an owner is never asked about a never path.
- R9: report shall read the newest tree of each drive and one at least a day older, and write the growth by folder, with the owner from the folder ledger where it names one and UNKNOWN where it does not.
- R10: every command shall print a last line that says what it did, and exit non-zero when it refused anything.
- R11: check and ask shall take their paths from a file as well (--paths-from FILE: one absolute path a line, # lines and blank lines skipped, each path once) and check every one by the same rules as a typed path; a line that is not one absolute path, an unreadable file or a file with no path refuses the whole command, so nothing is asked from half a list (the owner, 6 Dec 2026: a yes on 2,355 tmp folders cannot be typed on one command line).
- R12: with more than 20 paths, check, ask, hold and restore shall print only the refused, failed and skipped lines (the first 20) and a last line, and write every per-path line to ops/tidy/checks/; check shall always write every answer to ops/tidy/checks/CHECK_STAMP.tsv and the paths it lets go to CHECK_STAMP_OK.txt, which ask --paths-from takes (6 Dec 2026: a check of 2,379 paths printed 178 KB, cut to 2 KB on Tidy's screen, so its refusals could not be seen).
- R13: ask and hold (with --dry too) shall say what a purge would free, beside the size on disk: the bytes of the files of keep_small_mb or more whose every hard link lies inside the paths asked or held, each file counted once; and how much stays under another name (a hard link from outside) and how much goes back (files under keep_small_mb). The ask file carries it per path (frees_gb), so the seat asked and the owner see the real gain before they say yes (6 Dec 2026: a hold of 17.7 GB freed 2.5 GB, because 13.7 GB were hard links to kept days and 1.6 GB small files).
- R14: purge shall print, for each hold it purges, how many files it deleted, deleted as hard links (and the GB that stay under their other names), put back (and their GB), made writable and failed, so nobody counts the receipt by hand (6 Dec 2026: the guard refused Tidy's own counts on its receipt, and its note could not split 1,387 lines).
- R15: release shall take a seat's own release list, registered by the owner in team.toml [[tidy_drive.release]] (seat, list, roots, the owner's words), as that seat's yes and as the owner's word to purge without the wait. A row is held only when its path lies inside one of the list's roots (never a root itself, never the list), still exists, has no file newer than the row's time, is not named in a named_in file (such as the seat's cache list), and passes every rule a yes path passes (R1, R2, R4); a row outside the roots or changed after its time is refused, a row already held once (the same path and time in a hold receipt) or already gone is skipped, so the files put back are never held again. The receipt names the list and the row's time.
- R16: for a keep = notes path, ask and hold shall search the code under code_roots and name as READER each file outside the path that holds its full path, a path below it or a relative path that gives it or a path that leads to it through a link, and as UNSURE each file that builds a path it cannot work out and that may be it; never for the last name alone. Data files under reader_skip_records and everything under code_skip_paths are left out. A search that was not whole is UNKNOWN. hold shall refuse a READER and UNKNOWN always, and an UNSURE reader unless the yes names the READERS file that showed it with the same line and sha16.
- R17: before any other rule, for check, ask, hold and purge alike, the tool shall read the list of what must stay (team.toml [tidy_drive] must_stay: a table whose first column holds a folder ending in "/", a file, or the start of a name) and refuse a path that is on it, lies inside a listed folder, holds something listed, or begins with a listed start, whoever said yes; a list that cannot be read refuses every path; what was held before it was listed stays in the hold and is never purged (24 December 2026: 1,032 files of such a folder were deleted under a yes).
- R18: a path directly under a never path shall go on to the other rules only when a row of [[tidy_drive.opened]] opens its exact name, with the owner's words and the id of the message in which they stand; a row without that id opens nothing, and such a row lifts no other rule, R17 least of all.

## Design
- inputs: team.toml [tidy_drive] (reach, never, never_words, trees, ledger, hold_hours, keep_small_mb, watch_files);
  the disk programs' trees (TSV: path, level, bytes, files, newest_utc, note); approved/tidy/YES_*.tsv (path, owner,
  said_utc, said_by, source); lsof; the scheduled jobs' files (watch_files); keep lists, registers, seat pages (named_in).
- outputs: ops/tidy/asks/, ops/tidy/receipts/ (HOLD_, RESTORE_, PURGE_), ops/tidy/drives/REPORT_STAMP.md; the hold
  folders on the drives.
- reads: the reach; writes: the reach (moves only), ops/tidy/.
- clock: now (UTC) for the hold's age; a tree's own stamp for the report.
- reuses: the disk programs' trees (released as disk_watch in the book), team.py.
- lessons: docs/DISK_LESSONS.md (what went wrong on a real lab's drives; each rule there names the requirement here).

## Hazards
- H1: hold | done when it should not be | a never path or an unasked folder deleted | guard: R1, R3
- H2: hold | done when it should not be | a folder still in use deleted | guard: R4
- H3: purge | too early or too late (before the owner could take a wrong yes back) | the owner cannot undo a wrong yes | guard: R7
- H4: purge | done when it should not be | reviews, drafts and small notes lost (27 Nov 2026) | guard: R7
- H5: hold | too long or too short (a copy instead of a rename) | the drive fills, or a half copy | guard: R5
- H6: ask | done when it should not be | an owner says yes to a never path by mistake | guard: R8
- H7: report | not done when it should | growth unseen for days (the real lab's disk keeper quiet 4-6 Dec 2026) | guard: R9, R10
- H8: hold | done when it should not be | a folder a register or another seat still names is deleted (DISK_LESSONS L08, L15) | guard: R4
- H9: purge | too long or too short | one failure stops the purge halfway, or the freed space is overstated (L04, L43) | guard: R7
- H10: ask | done when it should not be | a list file with a typo asks about part of a list, or about a path never meant | guard: R11
- H11: check | not done when it should | a refusal among thousands of lines is cut from Tidy's screen and never seen | guard: R12
- H12: ask | too long or too short | the owner says yes on a size a purge does not free (hard links, small files) | guard: R13
- H13: purge | not done when it should | nobody can tell what a purge did without counting its receipt by hand | guard: R14
- H14: release | done when it should not be | a seat's list names a path outside its own folders, the list itself, a path still written to or a cache another test reads; or the files put back are held again every hour | guard: R15
- H15: hold | done when it should not be (a second hold in the same second) | the second receipt overwrites the first, and that hold can never be restored | guard: R5
- H16: hold | done when it should not be | a real reader is missed and its data deleted | guard: R16, the hold time of R7
- H17: ask | too long or too short | a search that never ends, or one cut short that reads as "no reader" | guard: R16, code_search_seconds
- H18: purge | done when it should not be | a folder that had to stay is deleted because somebody said yes to the folder around it (24 December 2026, 1,032 files) | guard: R17

## Review
