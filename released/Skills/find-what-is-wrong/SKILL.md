---
name: find-what-is-wrong
description: Takes a model apart after a scored run and ends in a ranked list of what to change next - a fix to the model, a reading to add in a named form and timeframe, data to get, or nothing because it is out of reach or not beyond luck. Use after every scored try or model run, when a result is worse or better than expected, when someone asks why a model fails, what it is blind to or what to add next, or says "autopsy", even if the request only says "how did it go" or "what next".
---
# The autopsy of a model

An autopsy turns a result into the next decision: a score says how good the model is, the autopsy says why, and what to try next.
It is finished when FINDINGS.tsv passes the check (step 6). Two commands do the counting; you read, judge and name the mechanism.
The commands are written out in full so that they run as they stand in any shell.

## Required (every autopsy)
1. **Put the model's decisions in one file**, DECISIONS.parquet, one row per case: case, row (its row in the store matrix), watch, coin, ts, month, day (UTC date),
   unit_pct, side, said (the model's chance that its side is right), came (1 or 0), w, acted (1 it acts, 0 it waits). Add a `slice:<name>` column for anything
   KNOWN AT THE DECISION that you want to cut by. Anything known only afterwards goes in a `hind:<name>` column. Why: a cut built from the future looks like a
   cause and is not one.
2. **Build the evidence** (about a minute for 170,000 cases and 3,900 readings). Take the months from the task or from the model: the earlier ones propose
   (--discover), the later ones confirm (--confirm), written like 2025-12,2026-01. Both must be months in which the model is past its warm-up; the command warns
   when one is not.
   `/Library/Frameworks/Python.framework/Versions/3.11/bin/python3 -B ${DATA_DRIVE}/LAB_DATA/ONE_PLACE/code/autopsy_decisions_v0_2.py DECISIONS.parquet --store X.npy --names NAMES.json --out evidence --discover <earlier months> --confirm <later months> --inputs MODEL_INPUTS.txt`
   Read `evidence/SUMMARY.md` from top to bottom: the heads, the slices, the edge of the line, the model's own inputs, the nearest misses, the cases to read.
3. **Read the cases by eye, blind first.**
   `/Library/Frameworks/Python.framework/Versions/3.11/bin/python3 -B ${DATA_DRIVE}/LAB_DATA/ONE_PLACE/code/autopsy_sheets_v0_1.py evidence`
   draws BLIND sheets (what was known at the decision) and AFTER sheets. The cases are the surest wrong acts, matched right ones, the most doubted waits that
   came, and THE EDGE: acts just above the line and waits just below it. Write one line per case from the BLIND sheets (what you see, your call). Only then open
   CASES_KEY.tsv and the AFTER sheets. Name the kinds you saw.
4. **Write every kind as a rule a program can count** (rule words below). A kind seen on the sheets counts only when the count shows it in both sets of months.
5. **Write FINDINGS.tsv** where the task asks for it (or in the evidence folder), starting from `evidence/FINDINGS_TEMPLATE.tsv`. Columns: id, finding, kind,
   cases, rule, count_all, size_points, mechanism, second_prediction, next_try, note. The findings to act on come first, the largest size first; the rows of
   size 0 follow in any order. Leave count_all empty: the check fills it.
6. **Run the check and fix every FAIL:**
   `/Library/Frameworks/Python.framework/Versions/3.11/bin/python3 -B ${DATA_DRIVE}/LAB_DATA/ONE_PLACE/code/autopsy_check_v0_2.py FINDINGS.tsv --evidence evidence --fill`
   It counts each rule again on all cases, writes that count into count_all (--fill) and into CHECKED.tsv, and says what does not hold.

## The kinds
- `uses_wrongly`: the reading is already in the model and the failure is in HOW it is used. The evidence says so: a head with "ordering weak or reversed
  there", or a line READ THE WRONG WAY ROUND. The fix changes the model, not the data.
- `holds_not_read`: a head that the model does not read, also when it tells how sure to be and not which way to go. The next try adds it.
- `not_held`: the cases point at something the store does not hold. Say what, and where it could come from.
- `out_of_reach`: nothing known at the decision shows it (only an AFTERWARDS ONLY line does), or nothing is beyond luck. One row, rule `all cases`, with what
  the run could have seen.
- `lead`: it looked like something, was counted, and is not beyond luck. Keep it, so that nobody finds it again and calls it new. Its size is 0, and its
  next_try is the try that would test it.
- `works`: where the model works, so that a fix does not break it. At least one row.

## Reading the evidence
- **Heads, not counts.** One cause shows as hundreds of readings. The command takes the strongest confirmed thing out and scores everything again; report each
  HEAD once, with its size from HEADS.tsv (points of right side won at the same number of acts by the simplest refit; a real fix may win more). A head that
  works over its whole range is still written as one rule for its worst part; say the rest in the finding.
- **Only a head is a finding from the scan.** The scan scores thousands of readings and cuts. One of them that it did not confirm is a lead, however good its
  own count looks. A kind you formed from reading the cases is a rule of two terms or more, and it must show in both sets of months.
- **Luck is counted by day.** Cases of one day move together, across coins and watches. Every count says how many days it rests on. Under 20 days, or one day
  that holds a third of the cases, makes a lead.
- **A slice fails against what the model SAID there**, not against the overall. "A shadow" fails only because a head sits inside it: at most a lead, to look
  at again once the head is in the model.
- **The edge.** EDGE_BANDS.tsv shows said against came just below and just above the line between acting and waiting, as the model stands and with the heads
  taken out. A step that stays means the line is in the wrong place, not that a reading is missing.
- "What this run could have seen" is its limit. Anything smaller is CAN'T TELL, not absent. Lines marked AFTERWARDS ONLY are never causes.
- mechanism = one sentence on who trades or what is forced (for a fault inside the model, or made-up outcomes: what the model does wrongly);
  second_prediction = another thing that mechanism predicts, counted. cases = sheet ids that show it, or the word `slice` for a count.
  finding and count_all stay under 600 characters, the other cells under 400. Anything about the process goes in `note`.
- **Rule words.** Terms joined by AND. A term is `slice:<name> == <value>`, `coin == <value>` (also `!=`), or `<what> <op> <number>` with <what> one of
  `rank(COLUMN)` (its place from 0 to 100 among the coin's cases), `z(COLUMN)` (the coin's own scale: cut at its 0.5 and 99.5 percentiles, minus the coin's mean,
  over the coin's spread), `side*z(COLUMN)`, `abs(z(COLUMN))`, `empty(COLUMN)` (1 when empty), `COLUMN` (as stored). `side == 1` or `side == -1` is a term too. Column names are in
  NAMES.json under `names`. The nearest misses in SUMMARY.md come with their rule.

## If
- After a quick try, or the same model with one input changed: steps 2, 5 and 6 only.
- Nothing is confirmed and no slice fails: the result is ONE out_of_reach row and one works row (the template has both), and leads if any. Do not search
  further for something to report.
- The outcomes are made up or are not price outcomes, or no prices are held for the cases: skip step 3, write `slice` in cases and say so in `note`. The
  kinds then come from the evidence alone.
- Fewer than 1,000 acts or fewer than 60 days: write "thin" in count_all; everything is a lead.
- No model yet, only a rule or a base rate: that is a study, not an autopsy. Use the study checklist: `round.py lines study`.
- The table of readings is not attached to the model's cases yet: build that one table first, once, and use it for every autopsy.

## Reference, opened only when needed
- Every part of the table an autopsy may look at: `round.py lines study`, line G1.
