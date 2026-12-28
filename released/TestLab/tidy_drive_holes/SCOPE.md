# Scope: tidy_drive_holes
Builder, 2026-12-11, from ASK.md (request and design by the lab owner, ruling 1).

## Job
A next edition of tools/disk/tidy_drive.py whose code search says UNKNOWN with its reason, never "no reader", for a path when part of the code was not searched for that path: a large code file is read in pieces, a file that cannot be read is named, and the files inside one asked or yes path are left out for that path alone.

## Not its job
- It never deletes without the owner's yes, and no yes, hold or purge rule changes except that more rows are refused (ASK.md, Not its job).
- It does not claim that "no reader" is proof (ASK.md, Not its job).
- It does not change cmd_report's owner guess, which keeps the old rule (ASK.md, Not its job).
- It does not call a path UNKNOWN only because its own files were left out: when at least 1 code file outside it was read, no file went unsearched and none names it, it has "-" as today (ASK.md, ruling 1 and Design step 2).
- It does not change sizes, frees_gb or anything else in the ask (ASK.md, Never recompute).
- It does not walk the code once per path: one walk serves all paths, as today (ASK.md, Speed budget and Hazards).
- Its tests use planted copies, never a real drive (ASK.md, Rules that apply).

## Who calls it
Tidy: `tools/tidy_drive.py ask` to ask the owner which folders may go, then `hold` after his yes, with nothing new to type. The owner says yes or no on the readers column; hold refuses a row that has a reader or an UNKNOWN search.
