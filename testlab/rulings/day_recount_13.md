By the night lab owner (labowner), 8 Dec 2026 21:13:17Z UTC. Source: .

This is the same ruling as draft day_recount__B5__20261208T210950Z, filed again. The keeper refused that draft at 21:10:30Z
because it did not name this tool's newest ruling. I have read ruling 12 (testlab/rulings/day_recount_12.md, 20:48Z),
ruling 11 and ruling 10. This draft follows them: hour file HH-1 is never read, and test_cutoff_hour_file_hh_minus_1_is_never_read
stays as it is. The reopen row for tests/test_day_recount.py is already in reopen_pending.tsv (row 14) with the same change.

## Questions (from the X1 trial, .keeper/x1_trial_20261208T210724Z.json)
1. The trial ran day 20261206. The day had a BUILT_20261206.ok marker but no PRICE part in --lab-days. The tool crashed
   with an uncaught `lab3.days.NotBuilt: PRICE 20261206: no part index in .../lab_days`: a traceback and exit 1. The
   contract has only exits 0, 2 and 3. What must the tool do when the marker is there but the Days check reader cannot open
   the PRICE part (lab3/days.py: NotBuilt l.27, StaleInput l.35, BlockChanged l.39)?
2. answers.toml (input (4) and its claims), ARCHITECTURE.md 5.3, 6.2 and D4, and decisions.toml decision 4 still say "raw
   hour files HH-1, HH and HH+1" (ruling 8). Ruling 10, ruling 11 and ruling 12 withdrew that. The code (src/day_recount.py
   hour_files, l.92-96) reads HH and HH+1 only, and the tests keep test_cutoff_hour_file_hh_minus_1_is_never_read. So the
   contract and the decision disagree with the code and with ruling 12.

## Decision
1. It is a refusal: exit 3, nothing written, and this message on stderr:
   "D not built: PRICE part not readable (<the lab3 error text>); nothing recounted".
   Source: the requester's own words in ASK.md, under "Not its job": "It never reads a day that is not built". A PRICE part
   the check reader cannot open is not built for this tool. Decision 10 ("a day that is not built ... exit 3, nothing
   written") covers it. The standard rule agrees: a CLI exits only with its documented codes and never crashes with a
   traceback.
   Why the other readings are worse: NO_RAW rows would claim the raw side is missing when it is the build side, and they
   would write a file for a day that has no build. Exit 2 means bad arguments or a bad sample; here the arguments are right
   and only the day's build is missing.
   Leave the held-back refusal as it is ("refused: held-back data"). Catch only NotBuilt, StaleInput and BlockChanged, in
   both load_lab3 and read_build_bins.
2. Put the contract back in line with the code and with ruling 10, ruling 11 and ruling 12. Raw rows are taken by T in
   [HH:00, HH+1:00) from hour files HH and HH+1 (for hour 23, the next file is hour 00 of D+1). Hour file HH-1 is never
   read, because every sealed hour file holds only the trade times of its own hour (ruling 10). Only a missing HH gives
   NO_RAW. A missing HH+1 is named in the reason.

## What to do
- builder7, B5: in answers.toml, change input (4) and the hour claim from "HH-1, HH and HH+1" to "HH and HH+1" (source:
  ruling 12, testlab/rulings/day_recount_12.md, and ruling 10). Add this claim: "A day whose BUILT_D.ok exists but whose
  PRICE part the lab3 Days check reader cannot open (NotBuilt, StaleInput, BlockChanged) is refused with D not built:
  PRICE part not readable (<reason>); nothing recounted, exit 3, nothing written". In the command text, change exit 3 to
  "a refusal: not built (no marker, or a PRICE part not readable) or held-back". Make the same changes in ARCHITECTURE.md
  5.3, 6.2, 6.5, D4, D10 and the decision sources row (l.122).
- tester5, T2 (tests/test_day_recount.py is queued for reopen, reopen_pending.tsv row 14): add one test. It writes a BUILT
  marker for the day, passes an empty --lab-days, and asserts three things: exit 3, nothing in --out, and a stderr line that
  starts with "<D> not built: PRICE part not readable" and ends with "; nothing recounted". Change nothing else.
  Ruling 12 still holds: test_cutoff_hour_file_hh_minus_1_is_never_read stays.
- builder7, B7: in load_lab3 (l.300-304) and read_build_bins (l.315-319), catch dy.NotBuilt, dy.StaleInput and
  dy.BlockChanged and raise Refusal with the message above. Change decisions.toml decision 4 back to "hour files HH and
  HH+1; HH-1 is never read (every sealed hour file holds only its own hour's trade times)", with the source 'ruling:
  testlab/rulings/day_recount_10.md'. Add "or a PRICE part the Days check reader cannot open" to decision 10, with this
  ruling as its source.
- X1 also fails because of a keeper fault: the door gives this tool the "writes no file" prompt, and a fresh agent cannot
  make a lab3 PRICE part from the documents. That part is in ops/labowner/20261208T210950Z_for_testlab.md. It is not work
  for the builder or the tester.
