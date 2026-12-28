# Scope: tidy_drive_receipts
Builder 5, 2026-12-19, from ASK.md (request and design by the lab owner, 13 and 19 Dec 2026, and ruling 1).

## Job
"The next edition of tools/disk/tidy_drive.py, which writes each purge receipt small from the start, and writes a hold receipt twice instead of once per moved path" (ASK.md, Job), with one new command, pack-receipts, which "makes the old plain PURGE files small" (ASK.md, Input).

## Not its job
- Changing what may be held, purged or put back: "yes files, never words, links, open files, jobs, the code search and the 24 h hold stay" (ASK.md, Not its job).
- Dropping or summing up lines: "every delete, put back, failure and folder made writable keeps its own line" (ASK.md, Not its job); no count per folder instead of a line per file (ASK.md, Meanings decided, 2).
- Changing the other receipts: "HOLD, RESTORE and REFUSED receipts keep their names, columns and plain TSV form" (ASK.md, Not its job).
- Touching "the snapshots in ops/tidy/open" (ASK.md, Not its job).
- Changing the columns of old PURGE files when packing them (ASK.md, Steps, 7), or replacing a receipt by one with other content: that stamp is REFUSED, the other stamps go on, and the run ends with exit code 1 (ASK.md, ruling 1).
- Changing the code search: that is the part of tidy_drive_paths, which was never installed; this edition starts from the live file (ASK.md, Closest existing tool).
- Installing itself, or packing the real old receipts: the install is the seat's, through the gate, and then Tidy runs pack-receipts (ASK.md, Install).

## Who calls it
Tidy, "at every purge" (ASK.md, Who uses it and for which decision), and at hold and restore with the same arguments as today; and Tidy once after the install for pack-receipts. Whoever asks later whether a path was purged reads that "only from its PURGE receipt" (ASK.md, Who uses it and for which decision).
