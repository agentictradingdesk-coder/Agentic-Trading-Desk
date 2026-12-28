# SCOPE: hl_into_lab_days

## Job
After the nightly HL job of day D ends BUILT, the tool copies "that day's five HL parts (X1.HLFLOWX, X1.HLLIQX, X1.HLPOSM, X1.HLPOSX, X1.HLPX) from the live store's live_hl/days/day=<D> into lab_days day=<D> as their own parts, each with its index.json and rules_version" and, called with a list of days, does the "back-fill from 25 Oct" (Design, Request), so that 25 and 26 Oct, which "live_hl holds" (ruling 2), are copied as well as every day "27 Oct onward" (ASK.md, Job), writing one Parquet receipt row per part (ASK.md, Output; Design step 4).

## Not its job
- It does not build HL: "it copies parts the nightly HL job (HL_LIVE_DAY_V4, hl.sh run) already built" (ASK.md, Not its job). HL values "are copied, never recomputed" (Design, Never recompute).
- It never files an HL re-run, for any day: "The tool never files an HL re-run itself; Baker does" (ruling 1, decision 2). For 25 and 26 Oct ruling 2 says they "need no HL re-run (live_hl holds them)", so they are COPIED straight from live_hl like any other built day; the ask's older line about filing hl.sh run for them first no longer holds (ruling 2: "Where they differ from ruling 1 and READ_BACK.md, ruling 1 holds").
- It never copies a day whose source is not there: "A day whose last RESULT line is not BUILT, or whose live_hl folder is missing, gives exit 3 (source missing, a WAIT), names the day and writes nothing" (ruling 1, decision 2), and the other days of a back-fill go on (ASK.md, Example 2).
- It never touches any other part of a lab day: "it writes only the five HL part folders, and refuses if a write would land anywhere else" (ASK.md, Not its job).
- It never replaces an HL part already in lab_days. Which rule applies: the lab owner's decided meaning holds, a part already there is "skipped when equal; refused (exit 2) when different" (Design, Meanings decided 1, source lab owner), which narrows the ask's "such a day is refused, not replaced" (ASK.md, Not its job) to the case where the parts differ. Replacing a part is "old_day_part_swap's job" (ASK.md, Not its job). Example 3 (day 20261024, refused) fits this rule when its lab_days HL parts, written "by a different write.py (4b7329b4ffebfe0e)" (ASK.md, Example 3), differ from live_hl's; the tool does not decide that by the day's date but by comparing the parts.
- It never copies without first summing the five parts' bytes and checking them against the cap and the free-space floor: "Cap: 0.5 GB a day; free floor 150 GB on the target drive" (ruling 1, decision 3; ASK.md, Not its job, lesson L-495).
- It does not change "the BUILT_<D>.ok marker (131 parts) or the nightly build's steps" (ASK.md, Not its job).
- It does not run by hand: "it runs as a build job in the runner (a lane, a job file, a receipt), filed by the tick after the HL step, or by the keeper for the back-fill" (ASK.md, Not its job).

## Who calls it
- The runner, as a build job "filed by the tick after the HL step" for each new day, and "by the keeper for the back-fill" (ASK.md, Not its job).
- Its readers: "The lab owner's readers (lab_days readers that need HL" who "read HL from lab_days instead of live_hl", and "Baker reads each receipt in the morning duty to say whether day D's HL is in lab_days (COPIED) or not (REFUSED, with why)" (ASK.md, Who uses it and for which decision).
