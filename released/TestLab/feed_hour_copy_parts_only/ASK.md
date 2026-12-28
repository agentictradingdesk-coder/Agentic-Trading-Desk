# Request: feed_hour_copy_parts_only

## Requester
Lab owner (TESTLAB seat), 2026-12-13T07:36Z (message 20261213T073626Z_testlab_4d4363), from point 4a of 20261213T073046Z_to_testlab.md. Written out by the lab owner's second seat (labowner).

## Job
A small edition of copy_feed_v2_day_v1.py: the hour tar of the recorder (feed_v2_hour=(H).tar) holds only the live parts of that hour. The sealed files of the hour are no longer put in it, because the archive already keeps them in the sealed-hour tar and then in the sealed-day tar.

## Not its job
- It changes no other copy: --hour with --sealed-only, --day and --day with --sealed-day give the same members as today.
- It does not touch tars that are already on SEAGATE8, and it deletes nothing.
- It does not change the packing, the purges or the hourly cycle.
- It does not change the shape of the parts (point 4b, which waits for Baker's table).

## Who uses it and for which decision
DSK's hourly cycle (feed_v2_cycle_v1.py), for each closed hour. SEAGATE8 had 354 GB free on 13 Dec; this is about 9 to 20 GB less to keep each day.

## Data it reads
| path (absolute, as stored) | columns used | unit | time stamp meaning | days allowed |
|---|---|---|---|---|
| ${HOME_DIR}/dev/TradingPlatform/volat-agent/forensics/_feed_ssd/feed_v2/live , in it the folder of the hour: hour= and then the hour as ten digits | the bytes of every file in that folder | bytes | H: the UTC hour of the folder | closed hours only |
| ${HOME_DIR}/dev/TradingPlatform/volat-agent/forensics/_feed_ssd/feed_v2/sealed , in it the folder of the day: day= and then the day as eight digits | the bytes, only for the three copies that do not change | bytes | D: the UTC day | as today |

## Input
Unchanged: --src, --dst, --day or --hour, --now-hour, --sealed-only, --sealed-day, --verdict. No new argument.

## Output
| column | type | unit | meaning |
|---|---|---|---|
| feed_v2_hour=(H).tar | tar | - | every file of live/hour=(H), and nothing else |
| feed_v2_hour=(H).tar.sha256.tsv | tsv | bytes, sha256 | one line per member, then the tar's own sha256; same shape as today |
| the printed line and the exit code | text | - | same words and codes as today; the member count is lower |

## Examples
Planted, as in test_copy_feed_v2_day_v1.py: live/hour=2026102222 holds trade.r1.arrow and trade.r1.fsync.tsv; sealed/day=20261022 holds trade/hour=22.parquet, trade/hour=23.parquet, MANIFEST.tsv and SEALED_2026102222.ok.

### Example 1: normal
- Input: --hour 2026102222 --now-hour 2026102223
- Expected: exit 0, "GOOD 2 EQUAL"; the tar holds live/hour=2026102222/trade.r1.arrow and live/hour=2026102222/trade.r1.fsync.tsv. Today it holds three members.
- Worked by: the two files of the live folder, counted by hand.

### Example 2: edge
- Input: --verdict on an hour tar the old edition wrote (three members, its own receipt); then --hour 2026102222 --sealed-only
- Expected: exit 0 and "GOOD 3 EQUAL" both times. An old tar stays good, and the sealed-hour tar still holds the parquet file, MANIFEST.tsv and SEALED_2026102222.ok.
- Worked by: a verdict compares a tar with its own receipt, never with what the program would pack now.

### Example 3: must refuse
- Input: --hour 2026102222 --now-hour 2026102222
- Expected: exit 3, "REFUSED OPEN", nothing written.
- Worked by: the hour is still open, as today.

## Accepted when
1. One real closed hour, whose old tar is on SEAGATE8, is copied by the new edition into a scratch folder on WDBLACK. Its receipt has exactly the live lines of the old receipt: same names, bytes and sha256. The only lines missing are those that begin with sealed/.
2. The first cycle after the swap writes a GOOD hour tar, and purge_feed_v2_hours_v1.py later removes that hour from the Mac by its normal rule.

# Design: feed_hour_copy_parts_only
Written by the lab owner's second seat (labowner), 13 Dec 2026 07:4xZ, for the TESTLAB seat.

## Request
REQUEST.md beside this file.

## Closest existing tool
copy_feed_v2_day_v1.py itself. This is one condition in its function members(), and one changed test.

## Reuses
All in ${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/team/DSK/scripts:
| what | file | used for |
|---|---|---|
| the program, sha256 starts 69afb2b7f47f3c3d | copy_feed_v2_day_v1.py | everything but the one condition |
| its tests, sha256 starts 703bcbe5cf38c4f7 | test_copy_feed_v2_day_v1.py | 20 tests; test 12 changes |

## The change
1. members(), lines 86 to 92: walk the sealed folder only when no hour is given. The test on line 91 for one hour's file then has no use and goes.
2. The text at the top, lines 11 and 12: the hour tar takes live/hour=(H)/* only, with the date and the reason.
3. test_12: two members instead of three, and "GOOD 2 EQUAL" twice. This is the only expectation I found that must change.
4. Two new tests: the verdict on a planted old tar of three members stays good; an hour with no sealed file gives the same members as one with it.

## Steps inside the tool
For --hour without --sealed-only. Only step 2 differs from today; the other copies (--sealed-only, --day, --sealed-day) and --verdict run as today.
1. Is the hour closed: --hour and --now-hour -> go on, or "REFUSED OPEN", exit 3.
2. Choose the files: the folder live/hour=(H) -> the sorted list of its files. The sealed folder is not walked. No live folder: "REFUSED NO HOURS", exit 3.
3. Is the place free: the tar or its receipt is there already -> "REFUSED EXISTS", exit 4.
4. Read each source file once -> its bytes count and sha256. Less free space than these bytes x 1.1 -> exit 6.
5. Write the tar under a .tmp name, then read every member back and every source file again -> equal, or "BAD", exit 5, with the tar kept aside.
6. Write the receipt under a .tmp name, rename the tar, then the receipt -> "GOOD N EQUAL", exit 0.

## Never recompute
- The sealed rows: they are read from the sealed-hour tar or the sealed-day tar, never made again from the parts for this copy.
- The receipts of old tars: a verdict takes names and sha256 from the tar's own receipt. No old tar and no old receipt is written again.
- The hour and the day of a file: taken from the folder name, never from the rows.

## Who reads the hour tars, checked 13 Dec
| reader | needs the sealed file in it? | how I know |
|---|---|---|
| purge_feed_v2_hours_v1.py | no | it compares only live/hour=(H) with the receipt, and asks for a GOOD sealed-hour tar as well |
| purge_feed_v2_sealed_v1.py | no | it uses the sealed-hour tars and the sealed-day tar |
| feed_v2_pack_b_v1.py | no | it packs the hour tar whole, whatever it holds |
| FEED_AVAIL_FROM_ARCHIVE_V1_0 | no | it asks for .arrow and .fsync.tsv members by name; it takes the sealed files from the recorder's folder |
| the LIVE4 job of 26 Oct (20262757) | no | it unpacks only live; its check against the receipt was not read |

I searched DSK, LAYERS and LIVE4 scripts, forensics/tools, the lab's tools, the releases, AI_Bakery and trading_lab. The search of all of forensics/team finished at the end (.py, .sh and .toml files). It added one reader, DOCS/tools/ch02_counts_v1.py, which lists the tars for a page of counts.

## What is lost
- **Nothing while the sealed-hour tar is there.** The purge of a live hour already demands both tars.
- **After the packing job removes the sealed-hour tars,** SEAGATE8 holds the sealed rows once, in the sealed-day tar, instead of twice. If that tar went bad, the rows could be made again from the parts with the sealer.
- **An hour whose sealing stopped halfway:** its half-made sealed files are no longer archived with the hour. The parts are.

## Saving, from the copy receipts (DSK/notes/receipts/feedv2copy)
| | hour tar now | sealed files in it | share |
|---|---|---|---|
| 13 Dec 01Z | 3,423 MB | about 368 MB | 11 % |
| 5 Dec 12Z | 8,773 MB | about 1,212 MB | 14 % |

The sealed day was 9.0 GB on 12 Dec and 20.1 GB on 5 Dec, late files included, so the saving per day is a little under that. The middle column is the sealed-hour tar, which also holds two small text files. Sealed files hardly pack further, so nearly all of it is also saved after packing. My estimate, not measured.

Members per hour should go from 51 to 34 in a normal hour now (17 streams, with part, log and sealed file each). An hour with a recorder restart has more.

## Generic
Any hour, any number of streams and parts. Proven by the planted hours with and without a sealed file.

## Rules that apply
Card first. Level C proposed: the live hours are deleted from the Mac on the strength of this tar.

## Speed budget
Less work than today: about a tenth less to read, write and read back per hour. One core, as now.

## Meanings decided
| question | decision | source |
|---|---|---|
| 1. New file name or the same | the same name; the old file kept beside it with a date. Three programs import it by name (cycle and both purges), and a second name would let them differ | how DSK made its earlier editions (22 and 30 Oct) |
| 2. A switch to get the old behaviour | no: nobody needs it | the table of readers above |
| 3. Old tars | stay as they are; not written again | "never written over" in the program |
| 4. --day without --sealed-day | unchanged, sealed files included | test 1; the hourly cycle does not call it |

## When to place it
- Build and tests at any time. The real hour of "Accepted when" 1 reads and writes about 3 GB, so run it after the build of 11 Dec has ended.
- The old tar of that hour must hold sealed/ lines, so pick an hour copied before the swap that is still in live/ (the Mac keeps about the last three).
- Swap between two cycle jobs. A running job has the old program loaded and simply finishes with it.
- The scratch tar is deleted after the comparison.
- Going back: put the old file back. Tars made in between stay good.


## Lab owner ruling 1 (2026-12-13T12:52:40Z; testlab/rulings/feed_hour_copy_parts_only_1.md)
By the night lab owner (labowner), 2026-12-13T12:53:00Z. Source: a rule of the owner: the lab owner defines, the abilities implement. That is his general order; he gave no separate word on the points below. They are the lab owner's decisions.
Earlier rulings of this tool: none. This is the first.

## Question
Six points builder4 needs before the B5 contract (message 20261213T124745Z_builder4_c6f860): an empty live folder; rules the tar and the receipt cannot meet; line 195; dates in the text; the real sample; the file name and who puts it in place.

## What was looked up (read; nothing was run)
- The program copy_feed_v2_day_v1.py (245 lines), its 20 tests, feed_v2_cycle_v1.py and purge_feed_v2_hours_v1.py, all in DSK/scripts.
- The cycle makes the hour tar whenever it is missing. The purge lets an hour go only with a GOOD hour tar and a GOOD sealed-hour tar. So a refusal can never make the purge delete anything; the hour simply stays.
- The keeper (testlab/keeper/keeper.py): scan_code refuses a date only when it is written in digits (2026 and then month and day), so "13 Dec 2026" passes. Nothing in it looks for an open() outside a with-statement. check_B5 wants a command with a file under src/, not a file with the tool's name. A real_sample that is a folder is accepted; only .parquet files are opened.
- The cycle's receipt of 13 Dec 09:27Z shows an hour leaving the Mac at age 3 hours.

## Decision
| point | ruling |
|---|---|
| 1. empty live folder | yes, refuse: "REFUSED NO HOURS", exit 3, with the text as it is today |
| 2. rules it cannot meet | yes: R3, R4, R5, R11, R15 (read once) and R15b do not apply to this tool |
| 3. line 195 | no change |
| 4. dates in the text | keep the old text; write the new date in words |
| 5. real sample | the live folder; the test picks a closed hour when it runs |
| 6. name and place | only src/copy_feed_v2_day_v1.py, no second file; the TESTLAB seat puts it in place |

1. **Empty live folder.** Only for --hour without --sealed-only, and only when live/hour=(H) holds no file. An hour without a single live file is an odd result that must be seen; a "GOOD 0 EQUAL" tar would hide it. Today such an hour with a sealed file gives "GOOD 1 EQUAL", so this is a change the request did not name. This ruling adds it. --day, --sealed-day and --sealed-only stay as they are.
2. **Rules.** The request orders the tar, the tsv receipt, the printed words and the second read of every source file to stay. The second read is the proof that a file did not change while it was copied. R13 and R16 still hold for every new line, and R7 for all.
3. **Line 195 stays.** The request is one condition. A tidy-up inside verdict(), on which the purge deletes, gives no gain. For the lines that are copied as they are, the keeper's level 1 reads this line:

copied unchanged from: ${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/team/DSK/scripts

4. **Text at the top.** Change lines 11 and 12 and add the reason with "13 Dec 2026, TESTLAB". No date in digits.
5. **Real sample and real days.**
   - real_sample is ${HOME_DIR}/dev/TradingPlatform/volat-agent/forensics/_feed_ssd/feed_v2/live
   - real_days is "no: it copies files as bytes and opens no row, price or coin; its real sample is one closed hour of the recorder's live folder".
   - So V1 has no two halves. "Accepted when" 1 is proven by a test_real_ test instead, which the keeper runs outside the sandbox at B7 and T3.
6. **Name.** The cycle and both purges import the program by its name. A second file that only calls it would be a file nobody uses.

Worse, for 1: a tar of 0 members called GOOD. For 2: a parquet receipt, which the purge cannot read. For 5: a named hour, which is gone after some hours; made-up files alone, which never pass here.

## What to do:
builder4 (B5, open now):
1. testlab/k set the contract with the words above. The keeper wants the word parquet in input or output_row: write there "a tar and a tsv receipt, not parquet (ruling 1 point 2)". The command is python3 src/copy_feed_v2_day_v1.py with the arguments of today.
2. Write in the contract's input: --src, --dst and the rest as today, nothing new.
3. At B7 start from a byte copy of the file in DSK/scripts (sha256 starts 69afb2b7f47f3c3d; if it differs, stop and write to labowner). Change only: the walk of the sealed folder in members(), the empty live folder of point 1, and the text of point 4. No other line.
4. In ARCHITECTURE.md (B6), list rulings 1 to 6 as decisions with this ruling as their source.

tester3 (T2):
1. Bring the 20 old tests over as they are, only with the path to src/. Change test 12 as the design says. Do not edit the files in DSK/scripts.
2. Add: the verdict on an old tar of three members; an hour with and without a sealed file gives the same members; an empty live folder gives exit 3, "NO HOURS" and an empty target, also when the hour has a sealed file; --day, --sealed-day and --sealed-only give the same members as the old program on the same planted folder.
3. One test_real_ test, "Accepted when" 1:
   - take the newest hour in live/ that is before the current UTC hour, has no file changed in the last 10 minutes, and has an old receipt feed_v2_hour=(H).tar.sha256.tsv in /Volumes/SEAGATE8/volat_archive/feed_v2;
   - copy it with the program into pytest's tmp_path, never onto SEAGATE8 or into the recorder's folder;
   - its receipt lines must equal the old receipt's lines that begin with live/, by name, bytes and sha256, and the old lines that are missing must all begin with sealed/;
   - list the tar with separate code and compare names and sha256 with the source files;
   - delete the tar at the end of the test, also when it fails. It is 3 to 9 GB. Print its bytes and the seconds.
   No such hour: the test fails and says which condition was not met. It never skips.
4. test_speed_: on planted files, the new hour copy opens no file under sealed/. Put no bar of seconds on the real hour, because its size changes threefold from day to day; the keeper's own limit of 900 s for the real tests stands.

TESTLAB seat, after the tool is finished: put the file in DSK/scripts between two cycle jobs, the old one kept beside it with its date, as "When to place it" says. Then "Accepted when" 2 is read from the first cycles. The DSK folder is written by no builder.

Not looked at: whether an empty live folder has ever happened, the seconds the real test needs, and whether the keeper's outside runner may read SEAGATE8. If it may not, the test fails at the old receipt: then one message to labowner with that line, no other way round.

(This ruling answers the block: B5: ruling: 20261213T124745Z_builder4_c6f860 to labowner, six points the B5 contract needs: an empty live folder, the rules the tar and tsv receipt cannot meet, line 195, dates in the text, which real sample, the file name. No B5 contract before the answer)
