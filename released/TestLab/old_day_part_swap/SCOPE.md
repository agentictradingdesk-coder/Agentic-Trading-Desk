# SCOPE: old_day_part_swap

Every line below quotes or follows testlab/tools/old_day_part_swap/ASK.md (Baker's request, its design and Lab owner
ruling 1 at its end). Nothing here goes beyond the ask.

## Job
Swap one part of one old, already built day in the lab days, together with the parts of that day that read it, for the
same parts made in a test root, after a field-by-field compare file says the new parts change only what the repair meant
to change (ASK.md "## Job"), all or none, one day per call, writing one receipt row per named part (day, part, verdict
SWAPPED or REFUSED with the reason, aside, other_parts_same, index_json; ASK.md "## Output").

## Not its job
- It does not make the parts: the maker runs first into a test root (posx_late_days_v1.sh for X1.POSX, PRICE_V1_2 for
  PRICE), and the readers (for X1.POSX: PCT and BAND.X1.POSX) must be made into the same test root (ASK.md "Not its job").
- It does not judge the compare: it reads the compare file's line and refuses when the line or the part names do not fit
  (ASK.md "Not its job"). Whether the changes are what the repair meant is Baker's call before calling (design meaning 5).
- It never deletes the old parts: each old part is set aside beside the day, as the build sets aside a failed state
  (ASK.md "Not its job").
- It never swaps more than the named part and the parts of the same day that read it (all or none), of one day per call;
  never a day that is not built (BUILT_<D>.ok, or for a day with no marker every part folder with its index.json), or a
  day the tick is building now (ASK.md "Not its job"). It never writes a marker for a day that had none (design meaning 1).
- It does not run outside the build: it runs as a build job in the runner (a lane, a job file, a receipt), never by hand
  (ASK.md "Not its job").
- It never recomputes the new part, the compare's counts or the built state: the new part is copied byte for byte,
  index.json included (ASK.md design "Never recompute").
- It refuses, changing nothing in the lab days, in the cases the ask names: example 1 (b) on today's files, "PCT and
  BAND.X1.POSX not found under new_root"; example 1 (c), part X1.POSX alone, "dependents not in the call: PCT,
  BAND.X1.POSX"; example 2, a new_root that is a set-aside partial run (aside_partial_day_20251220_...); example 3, day
  20261207 part PRICE against COMPARE_ALL.txt, one refusal naming both faults: no line for 20261207, and the file covers
  X1.POSX, not PRICE (ASK.md examples and Lab owner ruling 1).

## Who calls it
Baker, in repair step "swapped" (BAKER_PROCEDURES P6), after the compare: item 2 (X1.POSX of 55 days, compare
${DATA_DRIVE}/judge_scratch/work_LAYERS/test_roots/posx_late_20261205/COMPARE_ALL.txt) and item 6 (PRICE of 7 Dec,
8 Dec and later lossy days). Baker decides from its receipt whether the item moves to "swapped", then "done" (ASK.md
"## Who uses it and for which decision"). It runs as one build job per call in the build runner (ASK.md design meaning 7).
