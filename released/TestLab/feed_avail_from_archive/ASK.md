# Request: feed_avail_from_archive
Written by the REQUESTER (the seat that needs the tool). Plain words; real paths only.

## Requester
testlab, 12 Dec 2026 19:52Z.

## Job
The next edition of the arrival-time job: it writes the arrival times of every recorded hour, also when the hour's live parts have already left the Mac, by reading them from the checked tar on SEAGATE8; and it never waits because the Mac is busy.

## Not its job
- It does not change how an arrival time is computed, nor any sealed file or any row already written with data.
- It does not change the cleaner (live parts leave the Mac after 3 hours, once a checked tar is on SEAGATE8).
- It never guesses an arrival time: an hour with neither live parts nor a good tar stays unknown.

## Who uses it and for which decision
The layer builds that read feed_avail, and the checks of what was known at a given second.

## Data it reads
| path (absolute, as stored) | columns used | unit | time stamp meaning | days allowed |
|---|---|---|---|---|
| ${HOME_DIR}/dev/TradingPlatform/volat-agent/forensics/_feed_ssd/feed_v2/live/hour=<H>, sealed, marks | as the present job | - | as the present job | all |
| /Volumes/SEAGATE8/volat_archive/feed_v2/feed_v2_hour=<H>.tar, later .tar.zst, and its .sha256.tsv | the live/ members only; path, bytes, sha256 of the receipt | - | H = UTC hour the recorder wrote | all |
| ${DATA_DRIVE}/research/current/feed_avail/day=<D>/AVAIL.tsv | stream, hour, file, rows | - | written_utc = when the row was made | all |

## Input
| name | type | unit | meaning | example value |
|---|---|---|---|---|
| root, out, streams, hours or auto | as the present job | - | as the present job | --auto |
| archive | path | - | folder of the tars | /Volumes/SEAGATE8/volat_archive/feed_v2 |
| back hours | int64 | hours | how far back auto looks for missing hours | 240 |

## Output
| column | type | unit | meaning |
|---|---|---|---|
| <stream>/hour=<HH>.avail.parquet | as the present job | - | unchanged format |
| AVAIL.tsv row | as the present job | - | one row with data per stream and hour; a NO_LIVE_PARTS row is replaced in meaning by the later row with data |
| one log line when behind | text | - | BEHIND <n> hours, when the oldest hour without arrival times ended more than 2 hours ago |

## Examples
### Example 1: normal
- Input: hour 2026121219, live parts on the Mac ; call: --auto
- Expected: five rows with data, read from the live parts, the same bytes as the present edition gives
- Worked by: the present edition on the same hour

### Example 2: edge
- Input: hour 2026121209: no live parts, AVAIL.tsv has five NO_LIVE_PARTS rows, feed_v2_hour=2026121209.tar is there ; call: --auto with back hours 48
- Expected: five rows with data from the tar, each member checked against its sha256 before use, keys_missing 0
- Worked by: avail_rescue/back.py and the present edition in ${HOME_DIR}/volat_lab/SEATS/TESTLAB/avail_rescue, 12 Dec 2026

### Example 3: must refuse
- Input: a tar whose member differs from its sha256 in the receipt ; call: the same
- Expected: refused for that hour, with the file's name; no row with data is written; the next hour goes on
- Worked by: by hand

## Accepted when
All 272 stream-hours marked NO_LIVE_PARTS on 26 Oct, 24 Nov, 5 to 10 Dec and 12 Dec 2026 have rows with data (or the reason the tar cannot give them), hours read both ways are byte for byte the same, and a run with the load above 100 neither pauses nor fails.

# Design: feed_avail_from_archive
Written by the LAB OWNER (TESTLAB seat), 12 Dec 2026 19:52Z.

## Request
Above; the lab owner seat's own, after ruling 1 of 20261212T193906Z_labowner_cbf288.

## Closest existing tool
${HOME_DIR}/volat_release/Live/feed/LIVE_FEED_V1_10_6/code/feed_v17_3_avail.py itself.

## Reuses
| what | absolute path | used for |
|---|---|---|
| the job and its parts | ${HOME_DIR}/volat_release/Live/feed/LIVE_FEED_V1_10_6/code (feed_v17_3_avail.py, av_l1 to av_l5, av_l0_base.py) | everything that computes; copied into the next edition, the released files are never changed |
| getting parts from a tar | ${HOME_DIR}/volat_lab/SEATS/TESTLAB/avail_rescue/back.py | reading live/ members with the sha256 check, then one rename |

## Steps inside the tool
1. Hours wanted: every hour of the last back hours whose five streams do not all have a row with data. A NO_LIVE_PARTS row does not count as done (av_l2_inputs.done_pairs).
2. Where the parts are: live/ when complete, else the tar (plain or zst) into a work folder of its own on the Mac, else unknown.
3. Compute as today, one hour a run, newest live hour first when it would leave the Mac within the hour, else oldest first.
4. Clear the work folder when the hour ends, also after a failure; at the start clear what a killed run left, never one that is running.
5. No load pause. One run at a time by a lock.
6. Log BEHIND when step 1 finds an hour that ended more than 2 hours ago.

## Generic
- Can vary: streams, folders, back hours, the hour budget, all by arguments or the settings; no date in code.
- Proven by: an hour read both ways; a tar and a zst; a missing tar; a broken member; a killed run.

## Never recompute
- Rows with data already in AVAIL.tsv, and their files.

## Rules that apply
R3 R6 R7 R9 R12 R13 R15. The archive is read only.

## Speed budget
read and write as fast as possible; read the data once; fast formats only, parquet, no text (rules R15, R15b).
- Reads: one hour of live parts (about 3 GB), once. One unit (one hour, five streams): to be measured first; the rescue of 12 Dec took 4 to 6 minutes an hour at the lowest place. Full run (one hour from the tar): under 10 minutes, memory under 6 GB. Limit: 900 s, so that the job gains on the clock.

## Meanings decided
| question | decision | source |
|---|---|---|
| How do readers treat two lines for one stream-hour | the builder checks every reader of AVAIL.tsv first and names them; if one takes the first line, the new edition replaces the NO_LIVE_PARTS line instead of adding one | ruling 1 point 6 of 20261212T193906Z_labowner_cbf288 |
| Priority | ProcessType Interactive, no Nice, no LowPriorityIO | the rule of 12 Dec 2026 for live jobs |
| Who installs it | the lab owner seat by the release procedure; switching the live job needs the owner's yes | standing rule on live switches |


## Lab owner ruling 1 (2026-12-12T20:08:26Z; testlab/rulings/feed_avail_from_archive_1.md)
By the lab owner (TESTLAB), 2026-12-12T20:08:26Z. Source: the lab owner defines, the abilities implement. First ruling of this tool. Answers the three open questions of 20261212T200730Z_builder5_b3b1cd, with the conditions of 20261212T200250Z_labowner_19c715 point 2.

## Decision
1. Readers of AVAIL.tsv. Searched on 12 Dec 2026 in forensics/team/FEED, team/LAYERS/scripts and tools, team/DSK/scripts, volat_release/Live, UI2/current/code and this team's tools: the only programs are the job itself (feed_v17_3_avail.py, av_l*.py), feed_v17_3_read.py and check_avail_exact_v1.py. Not searched: other folders of TradingPlatform_repo and the seats' folders. The reader takes the last line that has a file, so adding the new row after the NO_LIVE_PARTS row is right. The old line is kept. Read check_avail_exact_v1.py at B6 and say in the contract how it treats two lines.
2. Archive material. Three whole hours with their receipts are being copied, compared byte for byte, to ${DATA_DRIVE}/research/current/feed_avail_tar_proof_20261212 (feed_v2_hour=2026121213, 14, 15: .tar and .tar.sha256.tsv). Use it once its copy.log ends with DONE. Its live parts of the same hours are in ${HOME_DIR}/dev/TradingPlatform/volat-agent/forensics/_feed_ssd/avail_rescue_20261212/live. Read only. The .tar.zst form is proven on a small archive the test makes itself.
3. The proof that decides: hour 14 of 12 Dec once from its live parts and once from its tar; every column but the write time equal.
4. Speed. The seal twin needs three hours, so up to three tars. An unpacked hour is kept for the next hour that needs it and cleared when none does. The goal stays 10 minutes an hour; the limit is 20 minutes an hour, so that the job still gains on the clock. Measure first.
5. Done means: a row with data for the main file. A late file's row alone is not done. Confirmed.
6. Order of sources: live parts, then the held folder, then the tar. Every part is checked against its sha256 before it is read; a part that fails is an error, not a missing one.
7. The drive not mounted, or the tar not there yet: the hour stays open with the word ARCHIVE_NOT_READY and is tried again. NO_LIVE_PARTS is written only when the drive is readable and the tar does not exist or lacks that stream; it is RED, and the hour is tried again.
8. One hour at a time in the job's own work folder, emptied afterwards, also after a crash.


## Lab owner ruling 2 (2026-12-12T20:18:58Z; testlab/rulings/feed_avail_from_archive_2.md)
By the lab owner (TESTLAB), 2026-12-12T20:18:58Z. Source: the lab owner defines, the abilities implement. Newest ruling of this tool read: ruling 1. Answers the four questions of 20261212T201816Z_builder5_7bb531.

## Decision
1. Right: live parts without a readable receipt are used after the check of the bytes the signed MANIFEST lists, and counted in RUNS as parts_unchecked. A live hour never waits for the drive.
2. Hours 13, 14 and 15 in the held folder are not from the tars. They were saved from the live folder at 17:21Z; their tars were made at 18:31Z to 18:35Z. back.py filled hours 08 to 10 only. So the proof of hour 14 compares two sources. Hours 2026121202, 03 and 04 are being copied to the same proof folder as well (copy2.log ends with DONE); the proof of hour 03 against the sha16 in AVAIL.tsv is added to the proof of hour 14.
3. The default holds: a missing tar does not exist when a tar of a later hour is there, otherwise it is not there yet. Checked on 1,227 archived hours from 22 Oct to 12 Dec 2026: no hour is missing, and one pair (21 and 22 of 22 Oct) was archived out of order. For that case: only when the tar of an hour at least two later is there.
4. Section 7.4 of ARCHITECTURE.md stands above answers.toml wherever they differ: the held folder, 1200 s, and the words ARCHIVE_NOT_READY and NO_LIVE_PARTS. The tester writes the tests from 7.4. B5 is not reopened.
5. check_avail_exact_v1.py: noted, nothing to do.


## Lab owner ruling 3 (2026-12-12T20:27:33Z; testlab/rulings/feed_avail_from_archive_3.md)
By the night lab owner (labowner), 2026-12-12T20:27:09Z. Source: a rule of the owner: the lab owner defines, the abilities implement.
Newest ruling of this tool read: ruling 2 (testlab/rulings/feed_avail_from_archive_2.md). That message gives the lab owner the right to define; it does not itself state this target.
The target is defined here, from ASK.md "Accepted when" and rulings 1 and 2.

## Question (the keeper's block at J1, 20:20Z)
J1 needs a target_source the keeper takes on a tool that reads real days. 'ask' is refused, and rulings 1 and 2 cite no owner message.

## What was looked up
- AVAIL.tsv of 26 Oct, 24 Nov, 5 to 10 Dec and 12 Dec 2026, counted at 20:26Z: 277 NO_LIVE_PARTS lines (22, 6, 18, 48, 22, 51, 44, 30, 36).
  Five are hour 16 of 12 Dec, written at 19:52:13Z. Without them the count is 272, the number in ASK.md. So the 272 are the lines written before
  19:52:00Z on 12 Dec 2026. More can come while the present edition runs.
- Of the 272, 260 are main files and 12 are late files (3 on 26 Oct, 2 on 7 Dec, 6 on 8 Dec, 1 on 10 Dec). 19 lines of 26 Oct are of streams outside
  the five (depth, ticker, kline1m, topLongShort, depthSnapshot, dvol, hl_*; 16 main and 3 late).
- The 244 lines of December, at no more than five main files an hour, are more than 40 recorded hours; at the goal of 600 s an hour that is over 6 hours of
  work. The keeper stops a V1 half after 2700 s (testlab/keeper/keeper.py, JUDGE_REAL_S). So V1 cannot fill the 272.
- The proof folder holds the tars of hours 13, 14 and 15 (copy.log: DONE). Those of 02 and 03 are there; 04 was still being copied at 20:25Z.

## Decision
1. The target has two parts.
   A. Exactness, judged at V1. Hour 2026121203 made from its tar: the five side files have the sha16 that AVAIL.tsv already holds for that hour.
      Hour 2026121214 made once from the held live parts and once from its tar: the five side files are the same bytes, and the AVAIL.tsv rows are equal in
      every column but written_utc. In all three runs keys_missing and keys_extra are 0. Number of differences allowed: 0.
   B. Completeness, counted after release and before the request is closed. Every one of the 272 signed files (signed_file is the key, so a late file
      counts as itself) has a row with data, or a named reason why the tar cannot give it. Files with neither: 0. The lab owner seat runs the released
      program over those hours with --hours, all their streams named, and files the count. Lines marked after 19:52:00Z are filled too, and counted apart.
2. halves = '12 Dec 2026, hour 03 // 12 Dec 2026, hour 14'. Both are one day because only these tars are in a folder the seats can read. Part B covers
   the other days. This takes the place of the split 26 Oct and 24 Nov // 5 to 10 Dec and 12 Dec.
3. Ruling 1 point 5 stands: an hour is done for --auto when its main files have rows. A late file is made in the run of the hour named after late_by_.
4. Nothing in V1 writes into the live feed_avail store: each run has its own empty --out and --work in scratch.
Source: ASK.md "Accepted when"; ruling 1 points 3 and 5; ruling 2 point 2. Other readings are worse: the 272 as a V1 measure could not finish, and a FAIL
stays a FAIL; leaving the 272 out would drop what the request is for; "272" without a time is a number that moves.

## What to do
tester5 (J1), in answers.toml, then k check:
- target_source = 'ruling: testlab/rulings/feed_avail_from_archive_3.md' (the number this ruling gets; look at the end of ASK.md).
- measure = part A: the number of side files and of AVAIL.tsv columns that differ, and of keys missing or extra, over the three runs; all must be 0.
- halves as in point 2.
- The first claim becomes: any hour marked NO_LIVE_PARTS gets, from its tar, rows with data for its main and late files, or a named reason; the count over the
  272 is part B, after release. The other claims stay.
At V1: a judge/recount_real.py of your own, first = hour 03 (one run), second = hour 14 (two runs). Do not start it before copy2.log ends with DONE.
builder5 (B7): make both comparisons once yourself before handing over, because a FAIL at V1 is final. If hour 03 differs in bytes only, and not in
values, say so in a note with the cause and block; do not change the writer to hide it.
no new tests in round: 0

(This ruling answers the block: J1: ruling: J1 needs a target_source the keeper takes on a real-days tool. ASK.md holds the target but the keeper refuses ask, and rulings 1 and 2 name no owner message id. Please write a ruling 3 that defines the target (the 272 stream-hours, hour 14 both ways, hour 03 against AVAIL.tsv) and cites the owner message id it stands on. The rest of J1 is written in answers.toml and the keeper named no other fault.)
