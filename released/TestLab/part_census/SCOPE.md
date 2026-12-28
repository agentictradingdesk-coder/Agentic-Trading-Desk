# Scope: part_census

## Job
For a built day D, say in one parquet row per part whether the size and row count of each of its parts are within the usual spread of the same part over the built days before D (window, default 7), reading only the parts D's BUILT marker names (ask, "Job"; ruling 1 for the spread and the statuses).

## Not its job
- It does not list the lab days or a day's folder: the part names come only from the day's BUILT_D.ok marker, and each part is opened by name (ask, "Not its job").
- It does not read a part's values (that is the recount, request day_recount), and does not rebuild, swap, move or delete a part (ask).
- It does not read set-aside states (build_day_v1/D.aside_*): only the day as built now (ask).
- It does not judge an off-spread part as wrong: it names it, Baker investigates (P5) (ask).
- It does not run for a day with no BUILT marker: it refuses with "D not built: no BUILT_D.ok; parts are read only for a built day, by the names in its marker" (ask, Example 3).
- It does not choose the spread rule, the window or the statuses. Spread: below the window's minimum or above its maximum (ruling 1 point 1). Statuses: NO_FILE, NEW_PART, OFF_SPREAD, IN_SPREAD in that order, and GONE_PART for a window part missing from D (ruling 1 point 1). SHA_DIFFERS for a part whose index sha16 differs from its marker's (design, "Meanings decided" and step 5; the ask's output says index_sha16 "must equal the marker's"); ruling 1 does not name it, so it is kept from the design, and where it sits in ruling 1's order is the lab owner's to say, not this tool's.

## Who calls it
The procedure keeper at P3 Q2 (daily 09:30Z once D is built), and Baker. Decision, in the ask's words: "a part named off-spread opens a case to Baker; none named is a written fact 'parts in spread' in the morning check" (ask, "Who uses it and for which decision"). What Baker does with a NO_FILE, NEW_PART, GONE_PART or SHA_DIFFERS row is Baker's procedure, not this tool's.
