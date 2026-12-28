# Scope: tidy_drive_release_keep

## Job
A next edition of tools/disk/tidy_drive.py in which "a release list may carry an optional third column keep, empty or notes" and "the value is passed into the release row instead of """, so keep = notes release rows go through R7 (only notes and links go back) and R16 (the code search refuses a path some code names) with no new code path (ASK.md, Job).

## Not its job
- No new keep value (no "none"): any value other than empty or notes refuses the row (ASK.md, Not its job).
- Never-list paths and KEEP rows still refuse first, as now (ASK.md, Not its job).
- Registering any seat's list in team.toml (ASK.md, Not its job).
- Changing any other rule of release, hold and purge (ASK.md, Design, Never recompute); no settings change (ASK.md, Design, Generic).

## Who calls it
Tidy, at its release step, through tools/disk/tidy_drive.py release on a seat's release list named in team.toml [[tidy_drive.release]], to decide whether a seat's released folder is freed whole (small data files too) or only its big files (ASK.md, Who uses it and for which decision; Data it reads).
