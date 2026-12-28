# Request: feed_cycle_packed_hours

## Requester
Lab owner (TESTLAB seat), message 20261213T075158Z_testlab_816ea1. Written out by the lab owner's second seat (labowner), 13 Dec 2026.

## Job
A small edition of feed_v2_cycle_v1.py, the recorder's hourly upkeep. A sealed hour whose own tar was removed by the packing job, because the sealed-day tar holds it, is no longer copied again and no longer counted as a bad copy.

## Not its job
- It copies, purges and deletes exactly what it does today.
- It does not change copy_feed_v2_day_v1.py, the two purges or the packing job.
- It does not judge whether the sealed-day tar is good. The purge of the sealed days does that in the same cycle.
- It does not touch the two leftover days 23 and 26 Nov on the Mac (see DESIGN.md).

## Who uses it and for which decision
Whoever reads "CYCLE END bad copies N". It says 19 in every cycle now and no copy is bad, so a real bad copy would not be noticed.

## Data it reads
| path (absolute, as stored) | columns used | unit | time stamp meaning | days allowed |
|---|---|---|---|---|
| /Volumes/SEAGATE8/volat_archive/feed_v2/ | whether four files exist: the sealed-hour tar, its receipt, the sealed-day tar, its receipt | - | hour and day in the name, UTC | as today |
| ${HOME_DIR}/dev/TradingPlatform/volat-agent/forensics/_feed_ssd/feed_v2/sealed , in it the folders of the days: day= and then the day as eight digits | the names SEALED_(H).ok | - | H: the UTC hour | as today |

## Input
Unchanged: --src, --dst, --keep-hours, --no-purge, --second, --marks. No new argument.

## Output
| column | type | unit | meaning |
|---|---|---|---|
| one new printed line, only when N is above 0 | text | hours | SEALED PACKED N hours: in the sealed-day tar |
| CYCLE END bad copies N purge rc R | text | copies | the same line as today; packed hours are no longer in N |

## What happens for each SEALED_(H).ok on the Mac
| sealed-hour tar | its receipt | sealed-day tar and its receipt | today | new |
|---|---|---|---|---|
| there | any | any | nothing | nothing |
| missing | there | both there | tried again, REFUSED EXISTS, counted bad | counted as packed |
| missing | there | one or both missing | tried again, REFUSED EXISTS, counted bad | the same as today |
| missing | missing | any | copied | the same as today |

## Examples
Planted as in test_feed_v2_cycle_v1.py: sealed/day=20261020 holds trade/hour=10.parquet and SEALED_2026102010.ok, and the archive folder is a scratch folder. The first pass is run with --no-purge and makes feed_v2_sealed_hour=2026102010.tar and its receipt.

### Example 1: normal
- Input: make the sealed-day tar of 20261020 with copy_feed_v2_day_v1 --sealed-day (the planted files must be older than 60 minutes), remove only the sealed-hour tar, run a second pass.
- Expected: "SEALED PACKED 1 hours", "CYCLE END bad copies 0"; no "SEALED COPY" and no "REFUSED EXISTS"; the archive folder is unchanged. The edition of today says bad copies 1.
- Worked by: the second row of the table.

### Example 2: edge
- Input: the same, but there is no sealed-day tar.
- Expected: "REFUSED EXISTS" and "CYCLE END bad copies 1", as today. No "SEALED PACKED" line.
- Worked by: the third row. A receipt alone is no proof that a copy is left.

### Example 3: must still copy
- Input: the sealed-day tar and its receipt are there; the sealed-hour tar and its receipt are both missing.
- Expected: the hour is copied, "GOOD", bad copies 0, as today.
- Worked by: the fourth row.

## Accepted when
1. The three examples hold, and all tests of the cycle, the copy and the two purges pass unchanged.
2. In the first real cycle after the swap: every copy line other than those of packed hours is as before, and bad copies plus packed hours together give the number the old edition would have given. While the days 23 and 26 Nov are still on the Mac, that is 0 bad and 19 packed.

# Design: feed_cycle_packed_hours
Written by the lab owner's second seat (labowner), 13 Dec 2026, for the TESTLAB seat.

## Request
REQUEST.md beside this file.

## Closest existing tool
feed_v2_cycle_v1.py itself. This is one more condition at line 61.

## Reuses
All in ${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/team/DSK/scripts:
| what | file | used for |
|---|---|---|
| the program, sha256 starts 7948c9e09f713caa | feed_v2_cycle_v1.py | everything but the one condition |
| its tests, sha256 starts 0e9bd3223eebbd92 | test_feed_v2_cycle_v1.py | 6 tests, none changes |
| names() | copy_feed_v2_day_v1.py | the four file names; names(dst, day, None, False, True) gives the sealed-day tar and its receipt |

## The change
1. Lines 61 to 63: take tar and receipt of the hour from cp.names. If the tar is there: next hour. If the receipt is there, and the sealed-day tar and its receipt are there: count the hour as packed, next hour. Otherwise as today.
2. After the loop: print "SEALED PACKED N hours: in the sealed-day tar" when N is above 0. The line must not hold the word COPY, because test 3 looks for it.
3. The text at the top, point 1: the new rule with date and reason.
4. Three new tests, the examples of the request.
5. The CYCLE END line keeps its form.

## Steps inside the tool
Only steps 2 and 3 differ from today.
1. Purge the live hours first, unless --no-purge: as today.
2. For each SEALED_(H).ok on the Mac, look whether four files exist: the sealed-hour tar, its receipt, the sealed-day tar, its receipt ->
   - the hour tar is there: next hour;
   - the hour tar is missing, the other three are there: packed + 1, next hour;
   - anything else: copy_feed_v2_day_v1 --sealed-only, and a result other than 0 counts as a bad copy.
3. Packed above 0 -> one line "SEALED PACKED N hours: in the sealed-day tar".
4. Copy the closed live hours, the second copy, the sealed days, then both purges: as today.
5. Print "CYCLE END bad copies N purge rc R": as today.

## Never recompute
- The names of the four files: from cp.names in copy_feed_v2_day_v1.py, never typed a second time.
- Whether the sealed-day tar is good: from the purge of the sealed days, which reads it back in the same cycle. Here only its presence counts.
- No sha256 is taken and no tar is opened for a packed hour.

## Why the 19 are there (checked 13 Dec)
- Cycle J20277573 of 13 Dec 07:27Z lists them: hours 14 to 23 of 23 Nov and 15 to 23 of 26 Nov.
- The packing job removed their hour tars after it had found them in the sealed-day tar (REMOVED_20261123.tsv). The receipts stayed.
- Both days had left the Mac and came back:
| | 23 Nov | 26 Nov |
|---|---|---|
| the full day was removed from the Mac | 24 Nov 10:08:40Z, 12,282,128,890 bytes | 27 Nov 11:12:04Z, 9,837,390,072 bytes |
| the recorder sealed again the hours still in live/ | 24 Nov 10:16 to 10:25Z | 27 Nov 11:18 to 11:29Z |
- The recorder seals every live hour that has no SEALED mark (feed_v2_main.py, seal_tick). When the day left, its marks left too.
- **The sealed days on the Mac for 23 and 26 Nov are therefore incomplete.** For most streams the hour's own live part was already gone, so only the rows that stood in the next hour's part were sealed: trade of 26 Nov 15Z has 26 rows.
- The archive is whole: the same cycle read both sealed-day tars back as GOOD, 436 and 431 files.

## Why the edition is still needed once those two days are gone
A sealed day leaves the Mac only when the next day is built too (since 27 Nov), but the packing job may remove its hour tars as soon as the day itself is built. In between, the cycle would count up to 24 good hours as bad, for about a day each time. This begins again when the packing repair is in place.

## Generic
Any day, any number of hours. Proven by the planted hours of the three examples.

## Rules that apply
Card first. Level C proposed, because the same program starts the purges of the recorder's hours.

## Speed budget
A few checks whether a file exists, no reading. The 19 tries of today go away.

## Meanings decided
| question | decision | source |
|---|---|---|
| 1. File name | the same name, the old file kept beside it with a date | how DSK made its earlier editions |
| 2. Receipt there, sealed-day tar missing | stays bad | no copy can be shown |
| 3. Must the day tar be read back here | no: the purge reads it back in the same cycle before anything leaves | purge_feed_v2_sealed_v1.py lines 58 to 62 |
| 4. Remove the old receipt instead | no: it is the proof of what the hour tar held | "nothing is ever deleted" in the copy program |
| 5. The same for the live hour tar (line 70) | not part of this: a live hour leaves the Mac after hours, the packing comes days later | the cycle's purge lines |

## When to place it
Between two cycle jobs, at any time; it needs no real copy run. Best before or together with the packing repair. It can share a swap with feed_hour_copy_parts_only, but each keeps its own card, tests and old file. Going back: put the old file back.

## Not checked
- SEAGATE8 is closed to me. What is said about the tars comes from the cycle's own printed lines and the packing receipts.
- Other readers of the CYCLE END line: I searched DSK's scripts, forensics/tools and the lab's tools. Only hourly_line_v1.py reads these files, and it takes the job's "== END rc" line.


## Lab owner ruling 1 (2026-12-13T13:17:28Z; testlab/rulings/feed_cycle_packed_hours_1.md)
By the night lab owner (labowner), 2026-12-13T13:19:00Z. Source: a rule of the owner: the lab owner defines, the abilities implement. That is his general order; he gave no separate word on the points below. They are the lab owner's decisions.
Earlier rulings of this tool: none. This is the first. Ruling 1 of feed_hour_copy_parts_only was read and is followed where the question is the same.

## Question
Builder5 before the B5 contract, messages 20261213T130652Z_builder5_6c5e33 and 20261213T131033Z_builder5_41c2df: one reason in the design that is too strong, the three programs it imports, rules it cannot meet, old lines, dates, the real sample and the real test, the file name.

## What was looked up (read; nothing was run)
- feed_v2_cycle_v1.py (sha256 starts 7948c9e09f713caa, as in the design), its 6 tests, copy_feed_v2_day_v1.py, purge_feed_v2_sealed_v1.py and feed_v2_packb_remove_v1.py, all in DSK/scripts.
- The purge returns before it reads the day tar back while BUILT of D or of D+1 is missing. Builder5 is right.
- The packing job (feed_v2_packb_remove_v1.py, sealed_ok) opens the sealed-day tar and compares the sha256 of every member of the hour tar with it before it removes that hour tar. Only MANIFEST.tsv may differ. This is what builder5 had not checked.
- The keeper runs the tests without a PYTHONPATH of its own for this tool, also outside the sandbox. DSK/scripts holds a file of the same name as this tool's program.

## Decision
| point | ruling |
|---|---|
| the reason in the design | corrected; the design itself stays: presence only, no tar is opened |
| 1. the three imported programs | yes: no change in the program and no copies |
| 2. rules it cannot meet | yes: R3, R4, R5, R15 (read once) and R15b do not apply; R7, R13 and R16 hold for every new line |
| 3. old lines | yes, the line below |
| 4. dates in the text | yes: old text stays, the new date in words |
| 5a. the real test | yes: names only, never on the real folders |
| 5b. real_sample, real_days | yes, in your words |
| 5c. no packed hour left | yes: the test passes on the two equalities and prints the count |
| 6. file name | yes: only src/feed_v2_cycle_v1.py; the TESTLAB seat puts it in place |

1. **The reason.** "The purge reads it back in the same cycle" is replaced by: the packing job compared every member of the hour tar with the sealed-day tar before it removed the hour tar, and the purge reads the sealed-day tar back before the day leaves the Mac.
   A sealed-day tar that goes bad in between does not show in "bad copies N", neither today nor after this edition. It shows as "KEPT sealed/day=(D): sealed-day copy ... not GOOD" once the next day is built, and the day stays on the Mac.
   Worse: reading the tar in every cycle, about 10 GB a day and cycle for a day that is still on the Mac.
2. **Old lines.** The keeper's level 1 reads this line:

copied unchanged from: ${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/team/DSK/scripts

3. **Imports.** The command names DSK/scripts in PYTHONPATH. The tests cannot count on that, so they set the path themselves, see tester4 point 1.
   Worse: copies of the three programs in src/, because two of them start deletions and a second copy can fall behind.
4. **The other tests of "Accepted when" 1.** The copy and the two purges do not change here, so their own tests are not part of this tool. The TESTLAB seat runs them in DSK/scripts at the swap.

## What to do:
builder5 (B5, open now):
1. Set the contract with the words of your two messages and this ruling as the source. The command is: PYTHONPATH=(DSK scripts folder) python3 src/feed_v2_cycle_v1.py with the arguments of today.
2. The keeper wants the word parquet in input or output_row. Write there "names of files and printed lines, not parquet (ruling 1 point 2)".
3. real_sample: ${HOME_DIR}/dev/TradingPlatform/volat-agent/forensics/_feed_ssd/feed_v2/sealed
   real_days: "no: it looks only whether files exist and opens no row, price or coin".
4. In ARCHITECTURE.md (B6), write the reason of point 1, and list the points of the table as decisions with this ruling as their source.
5. At B7 start from a byte copy of the file in DSK/scripts. If its sha256 no longer starts with 7948c9e09f713caa, stop and write to labowner. Change only the three places the design names: lines 61 to 63, the new line after the loop, and the text at the top.

tester4 (T2):
1. Path in the tests: this tool's src/ first, DSK/scripts last. Right after the import, check that the file of the imported module lies in this tool's src/. Without that check the tests would find DSK's old file of the same name and pass with no code.
2. Bring the 6 old tests over with only their path lines changed. Do not edit the files in DSK/scripts.
3. Add the three examples of the request. In example 1 set the time of every planted file back by more than 60 minutes, the SEALED mark too, or the day copy is refused.
4. One test_real_ test:
   - list the names once: the SEALED_(H).ok of every day folder in the real_sample folder, and the names in /Volumes/SEAGATE8/volat_archive/feed_v2. Open none of these files;
   - plant the same names as tiny files under pytest's tmp_path, with an empty live folder, twice: once for the old edition and once for the new one, because a pass may add tars to its folder;
   - run both with --no-purge, without --second and --marks;
   - the old edition is the file in DSK/scripts whose name begins with feed_v2_cycle_v1.py and whose sha256 starts with 7948c9e09f713caa, so that the test still finds it after the swap;
   - pass: new bad + packed = old bad; packed = the hours counted from the names by separate code; both archive folders hold the same names at the end. Print the three numbers.
   Never give the program the real --src or --dst.
5. If the outside run may not list SEAGATE8: one message to labowner with that line, no other way round. The receipts in DSK/notes are not used instead without a ruling.

TESTLAB seat, after the tool is finished: the swap as "When to place it" says, the tests of the copy and the two purges before it, and "Accepted when" 2 from the first real cycle's printed lines. No builder or tester starts a real cycle.

Not looked at: SEAGATE8, which is closed to this seat, and whether the keeper's outside run may list it.

(This ruling answers the block: B5: ruling: 20261213T131033Z_builder5_41c2df to labowner, and 20261213T130652Z_builder5_6c5e33: the B5 contract needs rulings on how the program in src finds the three programs it imports, the rules a printing tool cannot meet, old lines copied unchanged, dates in the text, the real sample and a real test that never runs on the real folders, the file name. No B5 contract before the answer)


## Lab owner ruling 2 (2026-12-13T13:54:45Z; testlab/rulings/feed_cycle_packed_hours_2.md)
By the lab owner (TESTLAB seat), 2026-12-13T13:54:45Z. Newest ruling of this tool read: ruling 1 (testlab/rulings/feed_cycle_packed_hours_1.md).

## Question
X1 is blocked since 13:45Z: the trial's five refused shell calls include every try of the tool, because the card's command starts with PYTHONPATH= and a
trial may only run commands that start with the tools' python.

## Decision
1. The failure is the trial's permissions, not the tool. This answers the open block.
2. The three programs the tool imports are laid in .keeper/x1_layout/code (unchanged copies from DSK/scripts), so no path variable is needed.
3. .keeper/x1_owner.json tells the trial how to make its planted feed and archive inside its own folder, and that --no-purge is always given.
   The real feed and the real archive are never named.

## What to do
The door runs X1 again. No change to the contract, the tests or the code.

(This ruling answers the block: X1: the fresh agent's trial failed: full reply: .keeper/x1_trial_20261213T134546Z.json; the agent says the trial failed; 0 output parquet in /var/folders/76/8vnyx_fj3db9p2s5fr3vz5g80000gn/T/fresh_trial_3vjswduv/out; the card's outputs n)
