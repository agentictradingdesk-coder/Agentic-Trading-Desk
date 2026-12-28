# Scope: tidy_drive_notes_only
Builder 5, 2026-12-10, from ASK.md (request by Tidy, design by the lab owner, ruling 1).

## Job
A next edition of tools/disk/tidy_drive.py in which a yes row with keep = notes makes purge put back only its notes (a NOTE_EXT name under keep_small_mb) and its links and delete every other file, small data files too, after ask and hold have checked under [tidy_drive] code_roots that no code file names the path (any reader or UNKNOWN refuses the row).

## Not its job
- It never deletes without the owner's yes: keep is read from the owner's approved/tidy/YES_*.tsv, never set by Tidy or the tool.
- A yes row without keep, and an old HOLD receipt without the keep column, work exactly as today (card R7: every file under keep_small_mb and every note goes back).
- It does not reuse an old yes: the 36 GB put back on 9 Dec (PURGE_20261209T174835Z) and the MODEL1/tool_v4 caches need a new ask and a new yes.
- It does not move files to another drive (the MOVE ask of 9 Dec 17:52Z is a separate request).
- It does not change never, never_words, reach, named_in, open files, restore, report, release, sandbox or openfiles.
- It does not write team.toml: code_roots, code_ext, code_skip and code_search_seconds are the owner's lines; without code_roots every keep = notes row is UNKNOWN and refused.
- It does not prove that nothing reads a path built from parts (os.path.join); the text search lowers that risk, the 24 h hold and restore stay the guard.
- Its tests never touch ${DATA_DRIVE}: planted copies only (card R6).

## Who calls it
Tidy: `tools/tidy_drive.py ask <owner> --why <text> --keep notes <path ...>` to show the owner what a purge would free and which code reads each path; then, after the owner's yes with keep = notes, `hold` and, after hold_hours, `purge`. The owner reads the ask file (frees_gb, keep, readers) for his yes. The lab owner (TESTLAB seat) installs the edition through testlab/keeper/lab_install.py.
