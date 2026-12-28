# Scope: tidy_drive_readers_v1_1
Builder 7, 2026-12-12, from ASK.md (request and design by the lab owner, 12 Dec 2026).

## Job
A new version of the released tidy_drive_readers whose reader search does what the ask says, "leave out DSK's records" (ASK.md, Job), so that "a path named only there is not read by anyone" (ASK.md, Job), while "a program (.py, .sh), settings file or seat page naming the path still counts as a reader" (ASK.md, Job).

## Not its job
- "Deleting anything (Tidy's hold and the owner's word stay as they are)" (ASK.md, Not its job).
- "Changing any other rule of the reader search" (ASK.md, Not its job); "The rest of the search is unchanged" (ASK.md, Never recompute).
- Leaving out any DSK file outside the named record paths: "only the named record folders are left out", and "a path named in a DSK program (DSK/tools/*.py)" is still a reader (ASK.md, Example 3).
- Changing the output: "As now; the readers list no longer holds DSK record files" (ASK.md, Output).
- Holding the excluded record paths in code: "The excluded record paths are a list in settings, not code" (ASK.md, Generic).

## Who calls it
Tidy, to decide "whether a cleared path may be held (moved aside) to free space" (ASK.md, Who uses it and for which decision): its ask and its hold with keep = notes, which today refuse "33 of 46 cleared test-output paths" because DSK records were counted as readers (ASK.md, Requester).
