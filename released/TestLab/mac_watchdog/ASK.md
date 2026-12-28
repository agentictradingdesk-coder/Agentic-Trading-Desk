# Request: mac_watchdog
Written by the lab owner (TESTLAB seat), 12 Dec 2026, for the owner's ask of 12 Dec: a second Mac (an M1) watches the main Mac.

## Requester
The lab owner. On 12 Dec 07:53Z the main Mac lost power; nothing outside it noticed. The owner wants the old M1 to watch it, to hold a
backup recorder and a second paper run (those two are their own requests).

## Job
One program that runs every 30 s on the watching machine and says, per check, OK or DOWN with the time it last was OK:
1. main_up: the main Mac answers on the network (one TCP connect to its SSH port, 3 s timeout).
2. recorder: the newest row of the recorder's health files (part_main, part_trade, part_book of today) is at most 90 s old and
   every line in its conns has frames > 0.
3. paper: the paper run's run.log was written in the last 5 minutes, or its last line is a known idle line.
4. live: the live layer's newest export last.json has as_of_us at most 180 s old.
Checks 2-4 read the main Mac's files over SSH (read only; one ssh command per round, 10 s timeout). When a check goes DOWN or comes
back OK it writes one row to its log and calls the alert command named in its settings (empty = log only). It never starts, stops or
changes anything on either machine.

## Not its job
- No restart of anything (the main Mac's launchd does that).
- No recording (the backup recorder request).
- Choosing the alert channel (phone push, mail): the owner's step at Y1; the tool only calls the command in its settings.

## Who uses it and for which decision
The lab owner and the owner: is the main Mac, its recorder, its paper run and its live layer up, and since when not.

## Data it reads
| path (absolute, as stored) | columns used | unit | time stamp meaning | days allowed |
|---|---|---|---|---|
| ${HOME_DIR}/dev/TradingPlatform/volat-agent/forensics/_feed_ssd/feed_v2/health/part_main | health_<YYYY-MM-DD>.jsonl last line: utc, conns.*.frames | count | utc: when the row was written | today |
| ${HOME_DIR}/dev/TradingPlatform/volat-agent/forensics/_feed_ssd/feed_v2/health/part_trade | same | count | same | today |
| ${HOME_DIR}/dev/TradingPlatform/volat-agent/forensics/_feed_ssd/feed_v2/health/part_book | same | count | same | today |
| ${HOME_DIR}/volat_lab/paper_run/run.log | file time and last line | - | file mtime | now |
| ${HOME_DIR}/volat_store/livelayer_shadow/export | day=<YYYYMMDD>/*.last.json newest: as_of_us | microseconds UTC | the minute the export is for | today |

## Input
| name | type | unit | meaning | example value |
|---|---|---|---|---|
| --settings | path | - | json: host, ssh user, the paths above, thresholds, alert command, log path | settings/watch_main.json |
| --once | flag | - | one round, then exit (tests) | --once |

## Output
| column | type | unit | meaning |
|---|---|---|---|
| utc | string | ISO | time of the round |
| check | string | - | main_up, recorder, paper, live |
| state | string | - | OK or DOWN |
| since | string | ISO | when the state began |
| detail | string | - | the number behind it (age in s, line with 0 frames) |
Log: one tsv row per change of state; a status json with the newest state of each check.

## Examples
### Example 1: normal
- Input: --once against the main Mac at 12 Dec 2026 08:05Z (recorder rows 07:56:42Z onward, live as_of 07:58:57Z onward).
- Expected: four rows, all OK, exit 0.
- Worked by: the recorder's newest rows were seconds old with every line receiving at 07:56:55Z, and the export last.json was written each minute after 07:57Z (checked by the lab owner).
### Example 2: edge
- Input: --once with the recorder health path pointed at a copy whose last row is 07:53:06Z, round at 07:55:00Z.
- Expected: recorder DOWN, detail "114 s", since 07:53:06Z; the alert command is called once; a second round still DOWN calls it no more.
- Worked by: 07:53:06Z was the last row before the 12 Dec power loss (health part_main); 07:55:00Z minus 07:53:06Z is 114 s, over 90.
### Example 3: must refuse
- Input: settings whose alert command or any path is on the main Mac's write side (a command that is not in the settings' allow list, or a path outside the four read paths).
- Expected: REFUSED, exit 2, nothing run.
- Worked by: the tool only reads; it must not become a remote shell.

## Accepted when
1. Examples 1-3 pass; example 1 on the real main Mac.
2. Unplugging the main Mac's network for 2 minutes in a drill gives main_up DOWN within 60 s and OK within 60 s of its return (drill at Y1, with the owner).
3. A round takes under 15 s.

# Design: mac_watchdog
Written by the lab owner (TESTLAB seat), 12 Dec 2026.

## Request
A watcher on a second Mac that says OK or DOWN for the main Mac, its recorder, its paper run and its live layer, and calls one alert command on each change.

## Closest existing tool
- The feed health service (Live/feed LIVE_FEED_V1_9 feed_v17_1_health_main.py) judges the recorder from inside the main Mac; it dies with it.
- ${DATA_DRIVE}/LAB_DATA/SEATS/TESTLAB/watch/rec_watch.py reads the same health files (newest row, drops); its reading of the conns is reused.
- news_watch (testlab/tools/news_watch): a released poller with state and a log; its loop and state file pattern are reused.

## Reuses
| what | absolute path | used for |
|---|---|---|
| rec_watch.py | ${DATA_DRIVE}/LAB_DATA/SEATS/TESTLAB/watch/rec_watch.py | how the health rows are read |
| news_watch | ${HOME_DIR}/dev/AI_Trading_Team/testlab/tools/news_watch | loop, state file, log row form |

## Steps inside the tool
1. Read settings; refuse any path or command not in the allow list.
2. main_up: one TCP connect to host:22.
3. If up: one ssh command that prints the four readings (tail -n 1 of the three health files, stat and tail of run.log, the newest last.json); parse.
4. Compare with the last state; on change write the row and call the alert command.

## Generic
Host, paths, thresholds and alert command come from settings; nothing about one machine in src.

## Rules that apply
R1 R2 R4 R5 R6 R7 R9 R10 R13 R14 R15. Read only on the main Mac.

## Speed budget
A round under 15 s (one connect, one ssh); measured on the real main Mac.

## Meanings decided
| question | decision | source |
|---|---|---|
| 1. Recorder late | newest row over 90 s old, or a line with 0 frames | lab owner |
| 2. Paper quiet | run.log not written in 5 minutes | lab owner |
| 3. Live late | export as_of over 180 s old | lab owner |
| 4. Alert channel | the settings' command; chosen by the owner at Y1 | lab owner |
| 5. Exit | 0 done; 2 refused | lab |

## Never recompute
The readings are the main Mac's own files; the watcher only reads ages and counts.


## Lab owner ruling 1 (2026-12-12T08:04:09Z; testlab/rulings/mac_watchdog_1.md)
# Ruling on mac_watchdog: what since means, which rows example 2 expects, example 1 by shape (lab owner)
By the lab owner (TESTLAB seat), 2026-12-12T08:04:09Z. Newest ruling of this tool read: none (first ruling). Source: a rule of the owner: the lab owner defines, the abilities implement.

## Question
The fresh reader's block at R0: the meaning of since on a first round with no state file; which rows example 2 expects; what example 1 expects.

## Decision
1. since is the time of the last good reading the check can see: for the recorder, the newest health row's utc (07:53:06Z in example 2), not the round time and not last row + 90 s. When a check can see no good reading at all, since is the round time. A state file only keeps since across rounds; it does not change what since means.
2. Example 2 is a copy-only test: main_up, paper and live are pointed at a reachable host and fresh copies in the test (the planted case changes only the recorder path), so it expects four rows: recorder DOWN, detail "114 s", since 07:53:06Z; main_up, paper, live OK. The alert command is called once, for the recorder only; a second round, still DOWN, calls it no more.
3. Example 1 expects the shape: four rows, all OK, exit 0, detail the age in s (recorder, paper, live) or the connect time in ms (main_up); the ages are measured at V1 on the real main Mac, never expected here. Each age must be under its threshold (90, 300, 180 s).
4. Example 3 as you read it: REFUSED, exit 2, no round, no alert call.

## What to do
Tester: write examples 1-3 in READ_BACK.md in those words and check again.

(This ruling answers the block: R0: pack: R0 mac_watchdog. Example 2 cannot be answered without guessing two meanings. First, since: on a first --once round with no earlier state file, is since for a DOWN recorder the round time 07:55:00Z, the last OK time 07:53:06Z, or the moment it went late 07:54:36Z, which is last row plus 90 s. Second, the other three checks at 07:55:00Z: the main Mac had no power from 07:53Z, so is main_up DOWN and are paper and live DOWN or not checked, or does the example expect only the recorder row. Example 1 also needs a meaning: does it expect all four checks OK with the age in s as detail, and w)


## Lab owner ruling 2 (2026-12-12T08:23:38Z; testlab/rulings/mac_watchdog_2.md)
# Ruling on mac_watchdog: newest export, unreadable checks, three recorder parts, the source form (lab owner)
By the lab owner (TESTLAB seat), 2026-12-12T08:23:37Z. Newest ruling of this tool read: mac_watchdog_1.md. Source: a rule of the owner: the lab owner defines, the abilities implement.

## Question
The B6 reviewer disagreement: four meanings.

## Decision
1. live: the newest export is the one with the largest as_of_us inside, over all *.last.json of today (reading b).
2. When main_up is DOWN or the one ssh command fails: recorder, paper and live are written DOWN with detail "not read" (since keeps their last OK time); only main_up DOWN, or a row "ssh" DOWN when the host answers but ssh fails, calls the alert (reading b). One power loss = one alert. When they become readable again each check is judged normally and alerts on its own change from then on.
3. recorder: each of the three parts (main, trade, book) is judged alone; the oldest last row decides the age, and the detail names that part, e.g. "book 114 s" (reading b). A line with 0 frames in any part makes it DOWN, naming the part and the line.
4. Source form: a decision in a filed ruling (testlab/rulings/<tool>_<n>.md) is a full source; cite it as "ruling <n> point <m>". This is the form the keeper accepts (lesson TA012); the reviewer counts it as a source.

## What to do
Builder: B6 with these four; reviewer: check against ruling 1 and this ruling.

(This ruling answers the block: B6: B6 reviewer disagree, four meanings need a lab owner ruling, none is mine to pick. 1 live: which last.json of today is newest, readings a by file mtime, b by largest as_of_us inside, c by file name order, recommend b since the ask says newest as_of_us. 2 checks that cannot be read when main_up is DOWN or the ssh fails: readings a recorder paper live DOWN with detail not read and each alerted, four alerts on one power loss, b they are written DOWN not read but only main_up or the ssh failure calls the alert, c they keep their last state and are not written, recommend b. 3 recorder age with )


## Lab owner ruling 3 (2026-12-12T08:28:49Z; testlab/rulings/mac_watchdog_3.md)
# Ruling on mac_watchdog: the two halves are stored health days, replayed (lab owner)
By the lab owner (TESTLAB seat), 2026-12-12T08:28:49Z. Newest ruling of this tool read: mac_watchdog_2.md. Source: a rule of the owner: the lab owner defines, the abilities implement.

## Question
J1: the tool reads today's live files only, so the Oct-Dec // Jan-Mar halves do not apply. Readings: a two days of real rounds, b one day split at 12:00Z, c stored health days split in two.

## Decision
Reading c. The halves are the recorder's stored health files (part_main, part_trade, part_book under feed_v2/health): first half 27 Nov - 4 Dec 2026, second half 5 - 12 Dec 2026 (12 Dec up to the run). The recorder check is replayed minute by minute over each half (a round at each minute's end, reading the files as they stood then), and each half reports its DOWN stretches with start and end. Both halves must give the same kind of result: every gap of over 90 s between rows is one DOWN stretch, and no DOWN stretch exists without one. The known stretch 12 Dec 07:53Z to about 07:56Z (the power loss) must be in the second half. Reading a stays as V1's live proof (example 1); a two-day wait is not asked.
target_source: ruling mac_watchdog_1 (it cites the owner's message a message of the owner and defines examples 1-3); confirmed here.

## What to do
Tester: J1 with these halves.

(This ruling answers the block: J1: keeper: J1 mac_watchdog halves need a lab owner ruling. The tool reads only the main Mac live files of today, no research store and no past day, so Oct-Dec 2025 // Jan-Mar 2026 does not apply, and N/A is refused because B5 says real days. Readings: a two UTC days of V1 rounds on the real main Mac, one stretch each, b one day split at 12:00Z, c the stored health days of part_main split in two by time. Recommend a. target_source is set to ruling mac_watchdog_1.md, which cites the owner message a message of the owner and defines examples 1-3: confirm it in the sam)


## Lab owner ruling 4 (2026-12-12T08:29:41Z; testlab/rulings/mac_watchdog_4.md)
# Ruling on mac_watchdog: the halves are already set by ruling 3 (lab owner)
By the lab owner (TESTLAB seat), 2026-12-12T08:29:40Z. Newest ruling of this tool read: mac_watchdog_3.md. Source: a rule of the owner: the lab owner defines, the abilities implement.

## Question
J1 again asks for the halves (readings a, b, c).

## Decision
Ruling 3 already set them: reading c. halves = "stored health days, first half 27 Nov - 4 Dec 2026, second half 5 - 12 Dec 2026, recorder check replayed minute by minute over each half". Write exactly that in the halves field.

## What to do
Tester: read rulings/mac_watchdog_3.md and fill J1.

(This ruling answers the block: J1: keeper: J1 mac_watchdog second check, only halves left, target_source ruling mac_watchdog_1.md now accepted. The tool reads only the main Mac live files of today, so the halves are a meaning only the lab owner can set. Readings: a two UTC days of V1 rounds on the real main Mac, one stretch each, b one day split at 12:00Z, c the stored health days of part_main split in two by time. Recommend a. Waiting for the ruling.)
