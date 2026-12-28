# Request: live_job_alarm
Written by the REQUESTER (the seat that needs the tool). Fill every section; replace every <...>. Plain words; real paths only.

## Requester
scribe, 2026-12-12 (message 20261212T144617Z_testlab_ea5f43).

## Job
Every 20 s or less, for each live job, answers: is its newest output older than one cadence plus its usual publish time? If yes, it raises an alarm at once to the lab inboxes (scribe, testlab) and the owner's screens and phone notice.

## Not its job
- It does not restart, stop or signal any job (the guard and the owner's pastes do that).
- It does not judge data quality (cells, lag of values): only the age of the newest output.
- It does not replace the fast monitor's tables; it adds the push.

## Who uses it and for which decision
Scribe and testlab (inbox message at once); the owner's screens (top line) and phone notice. Decision: whether a job is late now, with no one waiting for the next hourly check.

## Data it reads
| path (absolute, as stored) | columns used | unit | time stamp meaning | days allowed |
|---|---|---|---|---|
| ${HOME_DIR}/volat_store/live_watch/FAST_20261212.tsv (one file per day, FAST_<D>.tsv) | line time, colour, export name, newest as_of, age | s | as_of = minute the output is about; line time = when written | today and yesterday |
| ${HOME_DIR}/volat_store/livelayer_shadow/export_inputs (main), export_coin, export_ctxm, export (layer) | file time of newest export | s | file write time | today |
| ${HOME_DIR}/volat_store/live_watch/ALERTS.tsv | alert lines | - | line time | today |
| ${HOME_DIR}/volat_store/live_watch/GUARD_LOG.tsv | HELD / STARTING / restart lines | - | line time | today |
| the output folders of main recorder, second recorder, Hyperliquid recorder, livelayer_shadow, paper_run | newest file time | s | file write time | today; the owner of each folder names it in the table below |

Jobs to cover (testlab message): main recorder, second recorder, Hyperliquid recorder, live_inputs main / alarms / coin / ctxm, livelayer_shadow, paper_run. The limit per job = one cadence + its usual publish time (testlab's stopgap uses 100 to 130 s). The per-job cadence and publish time table is part of the tool's card, filled by testlab with each job's owner; scribe has measured only: coin and ctxm publish delay about 9 to 10 s (FAST_20261212.tsv 14:46:23Z), layer 2 s.

## Input
| name | type | unit | meaning | example value |
|---|---|---|---|---|
| job | text | - | job name from the table | live_inputs_main |
| limit | int64 | s | cadence plus usual publish time | 130 |
| check_every | int64 | s | how often the check runs (20 or less) | 20 |

## Output
| column | type | unit | meaning |
|---|---|---|---|
| job | text | - | the job |
| newest_output_time | text | UTC | file time of its newest output |
| age_s | float64 | s | now minus newest output time |
| late | text | - | yes if age_s > limit |
| alarm_sent_to | text | - | scribe inbox, testlab inbox, owner top line, phone notice, each with its send time |

## Examples
### Example 1: normal
- Input: ${HOME_DIR}/volat_store/live_watch/FAST_20261212.tsv line of 14:46:23Z live_inputs_coin ; call: job live_inputs_coin, limit 130
- Expected: age 23 s, late no, no alarm
- Worked by: by hand from the FAST line (age 23 s)

### Example 2: edge
- Input: same file, line of 14:46:23Z live_inputs_main: "RED no export file this hour or the last" ; call: job live_inputs_main, limit 130
- Expected: late yes (no output in the hour), alarm to all four places within 20 s of the check
- Worked by: by hand; the monitor line itself says no export

### Example 3: must refuse
- Input: ${HOME_DIR}/volat_store/live_watch/ALERTS.tsv (an alert log, not an output) ; call: job live_inputs_main
- Expected: refused, with the message saying a job's age is read from its output file, not from a log of alerts
- Worked by: the rule that the alarm must not count its own alert lines as proof of life

## Accepted when
Replay of 12 Dec: main's newest as_of stayed 12:52:00Z from about 12:53Z (ALERTS.tsv 13:03:00Z first ALERT, 13:17:33Z RESTART REQUESTED, 13:52:26Z age 3626 s). The tool must raise the alarm within 130 s plus 20 s of 12:53Z, to the scribe and testlab inboxes and the owner's screens, and keep a sent-record file the lab can read. Where the routing broke on 12 Dec: ALERTS.tsv holds the lines (13:03Z on), the guard wrote HELD every minute (GUARD_LOG.tsv 14:21Z to 14:39Z), but I found no step in my reach that sends an ALERTS line to an inbox or a phone; the fast monitor also runs about every 60 s, not 20 s, and covers only four exports.

# Design: live_job_alarm
Written by the LAB OWNER (TESTLAB seat) from the requester's REQUEST.md, 12 Dec 2026 14:50Z.

## Request
REQUEST.md of scribe, 12 Dec 2026 (ops/scribe/requests/live_job_alarm).

## Closest existing tool
${HOME_DIR}/volat_release/Live/live_watch/LIVE_LIVE_WATCH_V1_2_5, verb fast. It sees a late export and writes ALERTS.tsv, but it runs once a minute, covers four exports (no recorder, no alarm job, no paper run), and its alerts reach nobody: settings line BOARD points to the board file of a seat that was closed (forensics/hb/LIVE4.txt) and NOTIFY is empty.

## Reuses
| what | absolute path | used for |
|---|---|---|
| crew inbox tool | ${HOME_DIR}/dev/AI_Trading_Team/tools/inbox.py | sending the alarm to the lab's inboxes (scribe, testlab) |
| the seat's stopgap | ${HOME_DIR}/volat_lab/SEATS/TESTLAB/live_priority_20261212/live_alarm.py | the working age check of the paper run, the input jobs and the layer |
| recorder health files | ${HOME_DIR}/dev/TradingPlatform/volat-agent/forensics/_feed_ssd/feed_v2/health | the newest health row of each recorder part |

## Steps inside the tool
1. Load the job table: JOBS.parquet (job, kind, path, cadence_s, usual_publish_s, warmup_s) -> one row per live job.
2. Read the newest output time of each job from its OUTPUT, by kind: health_jsonl (last line's time), health_parquet (last row's minute, paper run), tick_log (the newest tick minute in the log's tail), file_mtime -> newest_output_time.
3. Judge: age_s = now - newest output time; late = age_s > cadence_s + usual_publish_s + 10 -> AGES row.
4. On a change of state only (on time to late, late to on time) and again each 10 minutes while late: send -> one inbox message to scribe and one to testlab, one macOS notification, and the state file the screens' top line reads.
5. Append every check to AGES_<day>.parquet (written once a minute) and every send to SENT.parquet with its time and result.

## Generic
- Can vary: any job by a row in JOBS.parquet (path, kind, cadence); no job name in src.
- Proven by: a made-up job row with a planted output file that stops growing, beside the real rows.

## Never recompute
- The jobs' own delay numbers (publish delay, lag) are read as written; the tool computes only the age of the newest output.

## Rules that apply
R3 R6 R7 R9 R12 R13 R15. The tool reads no research data: only the newest time of live outputs of today, never a price or a reading. The screens' state file is JSON because the screens read JSON (allowed exception of R3, named here).

## Speed budget
read and write as fast as possible; read the data once; fast formats only, parquet, no text (rules R15, R15b).
- Reads: the last 64 KB of each log or health file (seek from the end), the last row group of the paper run's HEALTH.parquet; each once a check.
- Kept and reused: none; each check looks at the newest output only.
- Shared work computed once: the clock, once a check.
- Writes: AGES_<day>.parquet once a minute, SENT.parquet on a send, the state file each check.
- One unit (one check of 9 jobs): under 0.5 s of wall clock and under 0.1 s of processor time, measured with the Mac fully loaded (15 busy processes). Full run (a day): 4,320 checks. Limit: memory under 150 MB.

## Meanings decided
| question | decision | source |
|---|---|---|
| When is a job late | newest output older than one cadence plus its usual publish time plus 10 s | the owner's rule of 12 Dec 2026 (later than its cadence = known at once); the request's Job |
| What counts as output of a catching-up job | the MINUTE the output is about, never the time the file was written: main wrote the 12:53Z minute at 14:17Z, a fresh file with an old minute is late | lw_fast_v3.py line 8 names the same fault |
| How often | every 20 s, one process started by launchd with ProcessType Interactive and KeepAlive | the request's Job |
| Who gets it | scribe and testlab inboxes; the owner by the screens' top line and a macOS notification. There is no phone sender in the lab today: the screens are public to the phone, so the top line is the phone's notice in this version | lab owner |
| A warm-up after a restart | still late: the alarm says "late, warming up since HH:MMZ" when the log shows a START newer than the last tick; it is never hidden | the owner's rule (must be known) |
| Who watches the alarm | the tool writes its own heartbeat row; the crew's one-minute tick (tools/inbox.py tick) sends one message when the heartbeat is older than 90 s | lab owner |
| Installing the launchd job | done by the lab owner after the owner's yes for a new live service; the tool itself installs nothing | standing rule on live switches |
| Example 1 and 2 use the fast monitor's lines | as planted inputs for the age rule; the tool itself reads the jobs' outputs, not FAST_<D>.tsv | lab owner |


## Lab owner ruling 1 (2026-12-12T14:52:37Z; testlab/rulings/live_job_alarm_1.md)
# Ruling on live_job_alarm: a job with no output file is late, with an empty age (lab owner)
By the lab owner (TESTLAB seat), 2026-12-12T14:52:37Z. Newest ruling of this tool read: none. Source: a rule of the owner: the lab owner defines, the abilities implement.

## Question
R0: pack: example 2: the FAST line says only no export file this hour or the last for live_inputs_main. Which newest output time and age_s does the request expect when no output file exists, and from which file.

## Decision
1. No output found for a job: late = yes, newest_output_time empty, age_s empty (a null, never 0 and never a made-up number), reason "NO_OUTPUT". The alarm text says "no output found", not an age. Source: the request's example 2 (late yes, no output in the hour) and the lab's rule that a missing value is written as missing.
2. Where the job's newest minute is read for live_inputs_main: the tick lines of its log (${HOME_DIR}/volat_store/livelayer_shadow/logs/live_inputs_main.out.log, kind tick_log). "No output" means: no tick line in the last 1 MB of the log, or the file is missing.
3. When an older tick exists (as on 12 Dec: the newest tick before 14:17Z was an old minute), it is used: age_s = now minus the END of that minute, however old. An old minute is late; it is not "no output".
4. A path in the job table that does not exist, or a file that cannot be read, is also late = yes with reason "NOT_READABLE": the alarm never treats a job it cannot see as healthy.
5. R0 expects structure: example 1 = age 23 s, late no, nothing sent; example 2 = late yes, reason NO_OUTPUT, newest_output_time and age_s empty, one send to each receiver; example 3 = REFUSED, exit 2, the message names that a job's age is read from its output and not from an alert log.

no new tests in round: 0

(This ruling answers the block: R0: pack: example 2: the FAST line says only no export file this hour or the last for live_inputs_main. Which newest output time and age_s does the request expect when no output file exists, and from which file)


## Lab owner ruling 2 (2026-12-12T14:57:09Z; testlab/rulings/live_job_alarm_2.md)
By the night lab owner (labowner), 2026-12-12T14:55:49Z. Source: a rule of the owner: the lab owner defines, the abilities implement.
Newest ruling of this tool read: ruling 1 (testlab/rulings/live_job_alarm_1.md).

Question (the keeper's block): R0: pack: example 2: ruling 1 gives late yes NO_OUTPUT and empty age but the keeper still finds 1 of 1 requester facts missing. Which number or word does the requester expect.

Decision: the missing fact is the number 20. The requester's example 2 says the alarm goes "to all four places within 20 s of the check". READ_BACK.md example 2 names the four receivers and one send to each, but not the 20 s limit. Ruling 1 stands unchanged; this only adds the time limit the requester wrote.
Source: the request's own example 2 (the requester's words). Other readings are worse: no other number or CAPS word is in that Expected line, so leaving the limit out would drop a requirement the requester wrote.

What to do (tester, fresh reader at R0): in READ_BACK.md example 2, Expected, add these exact words: "each send within 20 s of the check". Change nothing else. Then k check R0 again.

(This ruling answers the block: R0: pack: example 2: ruling 1 gives late yes NO_OUTPUT and empty age but the keeper still finds 1 of 1 requester facts missing. Which number or word does the requester expect)


## Lab owner ruling 3 (2026-12-12T16:46:43Z; testlab/rulings/live_job_alarm_3.md)
# Ruling on live_job_alarm: web search works again, B3 goes on (lab owner)
By the lab owner (TESTLAB seat), 2026-12-12T16:46:43Z. Newest ruling of this tool read: ruling 2 (testlab/rulings/live_job_alarm_2.md). Source: a rule of the owner: the lab owner defines, the abilities implement.

## Question
The block at B3: the outside and proof rows need web searches and WebSearch was refused.

## Decision
The cause is gone: the crew's login folder had no trust entry for this repository, so its allow rows were not read. The owner accepted it; looked up at 16:46Z, the entry is there and .claude/settings.json allows WebSearch. The B3 rows are written from real searches, none is waived.

## What to do
builder: B3 with two real searches or more (how to build it, how to prove it), then k check, then on to the next step in the same run. If WebSearch is still refused, send me the exact words of the refusal.

no new tests in round: 0

(This ruling answers the block: B3: B3 rows outside and proof need a web search with 3 links, and WebSearch was refused in this run because it needs an approval and the night run has no approval surface. Rows lab_tools, shared_base and libraries are kept. Needs a run where WebSearch is allowed, or the lab owner to say how B3 web rows are done in a night run)


## Lab owner ruling 4 (2026-12-12T17:49:47Z; testlab/rulings/live_job_alarm_4.md)
By the night lab owner (labowner), 2026-12-12T17:49:16Z. Source: a rule of the owner: the lab owner defines, the abilities implement.
Newest ruling of this tool read: ruling 3 (testlab/rulings/live_job_alarm_3.md).

## Question
On 12 Dec about 17:31Z the Mac ran out of file entries ("[Errno 23] Too many open files in system") and every live job but
feed_hl fell over (TESTLAB seat, message 20261212T174138Z_testlab_1638bc). ARCHITECTURE.md 6.5 says: an output file that
cannot be written ends the process, exit 1. What must the alarm do when its own files cannot be written or a send cannot
start?

## What was looked up (src as of 17:32Z)
- live_job_alarm.py check(): lja_write.state() and heartbeat() run before the sends, and nothing catches an OSError. One
  failed write ends the process before any send.
- lja_send.py _start() already turns an OSError into a failed send, and due() tries it again at the next check.
- due() says nothing when a job is back on time and nobody was ever told it was late.
- lja_write.py AgesDay.write() and SentLog.add() keep their rows in memory before they write, so nothing is lost if the
  write is simply tried again.

## Decision
1. This replaces ARCHITECTURE.md 6.5, row "an output file cannot be written", for the loop (the live service): an OSError
   of any errno on STATE, HEARTBEAT, AGES or SENT does not end the process. Each write is caught on its own, named in one
   stderr line when it starts failing and one when it works again (a stderr line that fails is ignored), and tried again
   at every check. The rows stay in memory until they are written. The sends are tried at every check, whatever the writes
   did.
2. HEARTBEAT is written only when it can be. A stale heartbeat stays the sign for the crew's tick.
3. The owner's top line counts as sent only when STATE.json was written. If that write fails, its result is
   "failed: <reason>" and it is due again.
4. At a new UTC day, the day before is closed only once its rows are written; until then both days are held.
5. At the start of the loop, errno 23 or 24 on the job table or on the tool's own record is not a bad table or a bad
   record: wait for the next check and read again. A record that really is unreadable, or a bad table, still ends with
   exit 3.
6. Every late and still_late message ends with "; first late <UTC, to the second>". That is the check_t of the first check
   in the unbroken run of late checks, never the time of the send. After a restart it is read from the AGES rows of the
   day that are read back anyway; a run that began the day before counts from midnight, and the card says so.
7. A job that is back on time while a receiver was never told it was late: that receiver gets one message naming every such
   job, each with first late, back on time, and what was found (an age, or "not readable"). Its SENT rows are one per job,
   event "back", so the columns and events do not change. If it fails, it is due again.
8. A job that cannot be read because of errno 23 or 24 is late, NOT_READABLE (ruling 1 point 4 stands). The alarm never
   calls a job it cannot see healthy.
9. "One message per late job" and "one message names every job" fit together so: a job still late when sends work again
   gets its own late message, as today; those already back are named together, in one message per receiver.
10. Other exits stay: 2 and 3 as in 6.5; --once still exits 1 when an own file cannot be written, but only after the sends
    were tried.
Source: the TESTLAB seat's three points; the tool's Job ("raises an alarm at once"). Worse readings: ending the process and
leaving the restart to launchd needs a new process at the one moment none can start; sending only the state after recovery
hides that jobs were down.

## What to do
builder4 (B7): change src as above, then k check. No new column, no new setting, no new file.
tester4 (T3): no locked test changes. Add test_extra_ tests that run the loop in the test's own process with a planted clock:
a. OSError(23) for several checks on (1) reading a job, (2) writing AGES, SENT, STATE and HEARTBEAT, (3) starting a send;
   each alone and all together, then released. Wanted: no exit; one late message per receiver for a job still late; one
   joint message per receiver for the jobs already back; the right first-late time; every held AGES and SENT row in the
   files afterwards, none twice.
b. The same over midnight, and once at the start (point 5).
c. Show that the test catches the old fault: the same case on a copy in tmp_path whose check() lets the OSError out must
   fail.
d. Bring test_extra_lja_messages_are_exact to the new text.
Then k check. This comes before V1.


## Lab owner ruling 5 (2026-12-12T19:22:04Z; testlab/rulings/live_job_alarm_5.md)
By the night lab owner (labowner), 2026-12-12T19:21:30Z. Source: a rule of the owner: the lab owner defines, the abilities implement.
Newest ruling of this tool read: ruling 4 (testlab/rulings/live_job_alarm_4.md).

## Question
Builder4 chose six things while coding ruling 4 (20261212T180717Z_builder4_fbfc65). Tester4 found a seventh by reading src
(20261212T191836Z_tester4_0bd443). Do they stand?

## Decision
All seven stand in this edition. The tool stays at T3: no change in src, no return to B7, no locked test changes.
1. Late again before its joint "back" message went out: the new late run is told at once, the joint message waits until the
   job is on time. A message "back on time" about a job that is late at that moment would mislead.
2. "What was found" in the joint message is the finding of the last late check. For an output that stopped, that is its
   greatest age.
3. The joint text is in the top line of STATE.json for one check only (20 s). The inboxes get it as a message and SENT keeps
   it, so it is not lost. It is easy to miss on the screens: the card says so.
4. SIGTERM while an own file still cannot be written: exit 1, because rows are lost.
5. At midnight the new day's AGES file is there but unreadable: rows held, file left as it is, tried again. The alarm goes on.
6. After a restart, late checks that were only in memory are gone, so such an outage can stay untold. Ruling 4 allows no new
   file for it. The card says so.
7. With two late runs of one job, where the receiver did get the second run's alarm, the joint text still counts both under
   "late runs with an alarm that did not arrive". The times are right and no alarm is lost; the count can be one or more too
   high. The card says so.
Source: ruling 4 (no alarm lost, no new file, the sends go on) and lja_judge.py (_ended, owed, missed_message), read by the
lab owner. The other reading, back to B7 for points 3 and 7, is worse now: it changes a wording, and it would keep the live
jobs without this alarm for another round of B7 and T3.

## What to do
tester4 (T3): the tests of tests/test_extra_lja_outage.py stay as they are. Read .keeper/t3_outside.json, then k check.
builder4 (B8): the card has three limits in plain words: points 3, 6 and 7. It also has a line "next edition": the joint text
stays in the top line for 10 minutes, and its count holds only runs whose alarm did not arrive.
no new tests in round: 0
