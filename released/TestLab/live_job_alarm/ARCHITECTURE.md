# ARCHITECTURE: live_job_alarm V0.1 (Builder 4, 2026-12-12; status: BUILT, brought in line with src at B8)

Sources used throughout: testlab/tools/live_job_alarm/ASK.md (scribe's request and the lab owner's design, 12 Dec 2026), lab owner
rulings 1 to 5 (testlab/rulings/live_job_alarm_1.md to live_job_alarm_5.md; ruling 4 is what happens when no file can be opened),
SCOPE.md (B1), the B3 look-up rows and the B5 contract (.keeper/state.json), decisions.toml (B6), tools/inbox.py (how a message is
sent), the stopgap ${HOME_DIR}/volat_lab/SEATS/TESTLAB/live_priority_20261212/live_alarm.py (the working age check).
The limits of this edition are in section 19.1: read them before relying on the top line or on a count.

## 1. Identity
| field | value |
|---|---|
| tool | live_job_alarm (testlab/tools/live_job_alarm) |
| version | V0.1 (first edition) |
| area | Live (operations: an alarm on the live jobs) |
| owner seat | Builder 4 (build), lab owner TESTLAB (design), scribe (request) |
| reviewers | the step keeper's independent reviewer at each step; tester4 (T steps) |
| status | built; T3, V1 and X1 passed on 12 Dec 2026 (.keeper/state.json runs); not installed as a live service by this tool |
| asked by | scribe, 12 Dec 2026 (message 20261212T144617Z_testlab_ea5f43), after main stopped at 12:52Z and the alert lines reached nobody (ASK.md Accepted when) |
| related | closest released tool: Live/live_watch LIVE_LIVE_WATCH_V1_2_5 verb fast (age of the newest minute, once a minute, four exports, no push); calls tools/inbox.py; its heartbeat is for the crew's one-minute tick |

## 2. Purpose and scope
### 2.1 The question it answers
For each live job, every 20 s: is its newest output older than one cadence plus its usual publish time plus 10 s? If yes, the lab's
inboxes and the owner's screens know within 20 s of the check. Today the late lines are written to a table that nobody is sent.
### 2.2 What it does NOT do
| expected thing | who does it instead |
|---|---|
| restart, stop or signal a job | the guard and the owner's pastes |
| judge data quality (cells, lag of values) | the fast monitor and the jobs' own health rows |
| replace FAST_YYYYMMDD.tsv | Live/live_watch verb fast goes on as it is |
| install its launchd job | the lab owner, after the owner's yes for a new live service |
| send to a phone | nobody today: the screens' top line is the phone's notice (ASK.md Meanings decided row 4) |
| watch itself | the crew's one-minute tick reads HEARTBEAT.parquet (ASK.md Meanings decided row 6) |
### 2.3 Users and how they use it
| user | how (runner job, page, chain, live service) | what they read |
|---|---|---|
| launchd on the lab's Mac | starts one process, checks every 20 s | exit code |
| scribe, testlab | inbox message on a change of state and each 10 minutes while late | the message; SENT.parquet |
| the owner | the screens' top line, the macOS notification | STATE.json (through the screens) |
| the crew's tick | reads the heartbeat each minute | HEARTBEAT.parquet |
| tester | --once with --now and planted files, and the real outputs | the four output files, the stand-in programs' calls |
### 2.4 Done means
Examples 1 to 3 pass as rulings 1 and 2 state them. Replay of 12 Dec 2026 with main's newest minute stuck at 12:52Z: late and sent
to each receiver within 130 s plus 20 s of 12:53Z (ASK.md Accepted when). One check of 9 jobs under 0.5 s of wall clock and 0.1 s of
processor time with the Mac loaded (ASK.md Speed budget).

## 3. Requirements
### 3.1 Functional
All the tests named here passed at T3 (120 of 120, .keeper/t3_outside.json). F16 to F19 come from ruling 4.
| id | the tool must | test |
|---|---|---|
| F1 | read the jobs from JOBS.parquet only; no job name, path, member or machine in src | test_known_src_names_no_job_member_or_machine, test_planted_made_up_job_that_stops_is_caught_beside_others |
| F2 | read the newest output time by kind: health_jsonl, health_parquet, tick_log, file_mtime (section 6.3) | test_known_each_kind_reads_its_own_output |
| F3 | take the minute the output is about, not the write time: a fresh file with an old minute is late | test_known_fresh_file_with_an_old_minute_is_late |
| F4 | late = age_s over cadence_s + usual_publish_s + 10 s; equal to the limit is on time | test_known_equal_to_the_limit_is_on_time |
| F5 | NO_OUTPUT and NOT_READABLE: late yes, newest_output_time and age_s null, never 0 | test_known_example_2_no_output_goes_to_all_four, test_planted_empty_outputs_are_no_output, test_planted_unreadable_outputs_are_late |
| F6 | send one message to each receiver on late, on back, and each 600 s while late; nothing in between | test_known_sends_on_change_and_each_ten_minutes |
| F7 | end each send within 20 s of its check; a send that hangs is cut and recorded failed | test_speed_hung_send_is_cut_within_20_s |
| F8 | keep a failed send as a row, and try it again at the next check | test_planted_failed_send_is_kept_and_tried_again |
| F9 | say "late, warming up since HH:MMZ" when a START line follows the last tick; the job stays late | test_known_warm_up_is_late_and_says_since |
| F10 | refuse an alert log, or a path inside OUT_DIR, as a job's output: exit 2 before any read of a job, send or write | test_planted_log_of_alarms_is_refused |
| F11 | exit 3 on a bad job table or --check-every above 20, naming it on stderr | test_planted_bad_job_tables_exit_3, test_planted_slow_clock_is_refused |
| F12 | write AGES_YYYYMMDD.parquet, SENT.parquet, HEARTBEAT.parquet and STATE.json as the B5 contract says | test_known_files_have_the_contract_columns |
| F13 | after a restart, go on from the record: no second "late" for a job already announced | test_known_sends_on_change_and_each_ten_minutes (each check is a new start), test_extra_lja_outage_at_the_start_waits |
| F14 | at midnight UTC read yesterday's dated file when today's is missing or empty | test_known_midnight_reads_the_file_of_the_day_before |
| F15 | on SIGTERM write the AGES rows it holds and end with exit 0 | test_known_loop_checks_until_stopped, test_extra_lja_loop_over_midnight_until_sigterm |
| F16 | in the loop, go on when an own file cannot be written: keep the rows, try again at every check, send all the same | test_extra_lja_outage_of_open_files, test_extra_lja_outage_with_the_real_limit_of_the_process |
| F17 | wait for the next check when no file can be opened at the start (errno 23 or 24) | test_extra_lja_outage_at_the_start_waits |
| F18 | end every late and still_late message with "; first late " and the time of the first check of the late run | test_extra_lja_outage_texts_with_the_first_late_time_are_exact |
| F19 | tell each receiver, in one joint message, of the late runs it was sent word of in vain, once the jobs are back on time | test_extra_lja_outage_of_open_files, test_extra_lja_outage_with_two_late_runs_of_one_job |
### 3.2 Non-functional
| id | need | target | measured by |
|---|---|---|---|
| N1 | speed of one check of 9 jobs, sends not counted | under 0.5 s wall clock, under 0.1 s processor time, with 15 busy processes | passed at T3, the best of five checks: test_speed_one_check_of_nine_real_jobs and test_speed_extra_lja_a_check_at_the_end_of_a_full_day. The tests do not set up the 15 busy processes |
| N2 | memory peak | under 150 MB (ASK.md Speed budget) | passed at T3 for one --once check: test_speed_memory_under_150_mb. A loop that runs for days was not measured |
| N3 | disk | 4,320 checks x 9 jobs = 38,880 AGES rows a day, the file replaced once a minute | bytes a day NOT measured: see 19 |
| N4 | cores | 1 | one process, no threads of its own |
| N5 | same output every time | the same files and the same --now give the same AGES rows; SENT differs only in sent_t and seconds | test_property_same_files_and_clock_give_the_same_rows |
| N6 | availability | launchd KeepAlive starts it again; it goes on from its record (F13), and lives through an outage of open files (F16, F17) | the tests of F13, F16 and F17 |
| N7 | bytes read per check | at most 64 KB per log or health file (and 1 MB more only when a tick_log holds no tick in 64 KB), one row group of one column | test_extra_lja_only_column_t_of_the_last_row_group_is_read, test_known_tail_of_a_log_is_one_megabyte; the bytes themselves are not counted |
### 3.3 Constraints
Runs on the lab's Mac beside the live feed, which comes first. Python: testlab/.venv/bin/python -B, pyarrow 25.0.0 (B3 look-up).
The outputs it reads are live files that other programs append to: it opens them read only and never locks them.
### 3.4 Owner laws that apply
- The owner, 12 Dec 2026: a job later than its cadence is known at once (ASK.md Meanings decided row 1).
- a rule of the owner: the lab owner defines, the abilities implement.
- Real data, always (testlab/keeper/RULES.md): the tests run on the real outputs too.
- Rules R3 R6 R7 R9 R12 R13 R15 R15b (ASK.md Rules that apply and Speed budget). STATE.json is the one named exception to R3.

## 4. Context
```
 live jobs' own outputs (health jsonl, HEALTH.parquet, logs)  --tail reads-->  [ live_job_alarm ]  -->  inbox messages, notification
 JOBS.parquet (lab owner)  --once at the start-->                                                  -->  OUT_DIR: AGES, SENT, HEARTBEAT, STATE.json
```
| neighbour | direction | what passes | contract | owner seat |
|---|---|---|---|---|
| JOBS.parquet | in | one row per live job | columns job, kind, path, cadence_s, usual_publish_s, warmup_s (ASK.md design step 1) | lab owner, with each job's owner |
| recorder health files | in | last whole line, key utc | json lines, about 9 KB a row (B5, real row) | the recorder |
| paper run HEALTH.parquet | in | column t of the last row | unix seconds (stopgap live_alarm.py line 10) | paper_run |
| live input logs | in | last tick line, START lines | "tick N rows ...", N in int64 microseconds UTC (real line, B5) | live_inputs |
| layer log | in | file write time | unix seconds | livelayer_shadow |
| tools/inbox.py | out | send SENDER RECEIVER SUBJECT --text BODY | exit 0 and an id on stdout when sent | the crew |
| notification program | out | a title and the text | exit 0 when shown (osascript in the live service) | macOS |
| the screens | out | STATE.json | section 5.2 | screens' seat |
| the crew's tick | out | HEARTBEAT.parquet | check_t, one row | lab owner |

## 5. Data
### 5.1 Inputs
| input | setting key | path | format, edition | size | checked how before start | rebuild if missing |
|---|---|---|---|---|---|---|
| job table | --jobs | given on the command line | parquet | about 9 rows | columns, types, no repeated job, known kinds: else exit 3 | the lab owner writes it; none was found at B5 |
| kind health_jsonl | path in the job's row | dated path, e.g. health_%Y-%m-%d.jsonl | json lines | last 64 KB read | refusal rule F10 only | none: missing is a late job, not an error |
| kind health_parquet | same | dated path, e.g. day=%Y%m%d/HEALTH.parquet | parquet | last row group, column t | same | same |
| kind tick_log | same | a log file | text as the job writes it | last 64 KB, or 1 MB when no tick is in it | same | same |
| kind file_mtime | same | any file | only its write time | 0 bytes read | same | same |
| own record | --out | OUT_DIR/SENT.parquet and today's AGES file | parquet | read once at the start | schema; unreadable: exit 3, so no history is overwritten; errno 23 or 24 in the loop: wait for the next check | missing: first start |
### 5.2 Outputs
All in OUT_DIR (--out), each written to a temporary name and renamed. Columns and types are the B5 contract, keys output_row and
receipt_fields; repeated here in short.
| output | where | format | fields | who reads it |
|---|---|---|---|---|
| AGES_YYYYMMDD.parquet | OUT_DIR | parquet, sorted by check_t then job | check_t, job, newest_output_time, age_s, limit_s, late, reason, warming_since, alarm_sent_to | the lab |
| SENT.parquet | OUT_DIR | parquet | check_t, job, event, receiver, sent_t, seconds, result, message | the lab; the tool at its next start |
| HEARTBEAT.parquet | OUT_DIR | parquet, one row | check_t | the crew's tick |
| STATE.json | OUT_DIR | json (named exception of R3) | check_t, top_line, one entry per job with the AGES values | the screens |
### 5.3 Time
All times UTC. The check time check_t is whole unix seconds, taken once a check (or --now). Newest output time: the END of the tick's
minute for tick_log (N / 1000000 + 60), the row's utc for health_jsonl, t as written for health_parquet, the write time for file_mtime.
age_s = check_t - newest output time, float64. A day is the UTC day of the check; a dated path falls back to the day before (F14).
No lookahead matters here: it judges the present and reads no price and no reading. With --now the files are still read as they are
on disk, so a replay needs planted copies cut at that moment; and sent_t is always the real clock, so in a replay it is far from
check_t, and "within 20 s" is read from the column seconds (a gap in these pages found by the trial at X1).
### 5.4 Empty values and refusals
| case | word shown / written | never |
|---|---|---|
| no output found | late yes, reason NO_OUTPUT, age_s and newest_output_time null, message "no output found" | an age of 0, a made-up age |
| the folder is missing, or the file cannot be opened or parsed | late yes, reason NOT_READABLE, both null, message "not readable" | an on-time job |
| nothing sent at this check | alarm_sent_to null | a blank text |
| a send failed, was cut or did not start | result "failed: exit N", "failed: timeout" or "failed: not started, REASON" | a row that counts as sent |
| STATE.json could not be written | the owner top line's result is "failed: REASON", and it is due again | a top line that counts as shown |
| an alert log as a job's output | REFUSED on stderr, exit 2 | a partial run |

## 6. Design
### 6.1 Layers (calls go down only; each layer one job)
| layer | holds | input | output | contract |
|---|---|---|---|---|
| L5 entry (src/live_job_alarm.py) | the command, the loop, one check (Alarm), what fails now (Trouble) | arguments | exit codes | the only place that reads check_t from the clock; refuses before any read of a job, send or write; catches each failed write on its own |
| L4 sends (src/lja_send.py) | starts the programs side by side, cuts them at the limit, stamps when each ended | the commands due | one Result per send | never raises for a failed send |
| L4 writers (src/lja_write.py) | the four files; reads SENT and AGES back at the start | rows | files | temporary name, then rename; a write that fails raises and loses no row |
| L3 judge (src/lja_judge.py) | age, late, reason, warming_since, the late runs (Book), which sends are due, the texts | readings, check_t, limits, past rows and sends | rows | no file, no clock |
| L2 readers (src/lja_read.py) | one function per kind | a path, check_t | a Reading (output time or none, reason, started) | read only; never raises for a bad file |
| L1 jobs (src/lja_jobs.py) | load and check the job table, the refusal rule | --jobs, --out | a list of Job | the only place the table's columns are named |
The entry calls each layer and passes values between them; L2 uses the type Job of L1; L3 uses L1 and L2 only (Job, limit_s,
Reading); the writers use the types of L3 only (Age, Sent); the sends use none.
### 6.2 Components
```
main --> _once (--once) or _loop
 _begin (both): lja_jobs.load --> lja_jobs.refuse_alert_logs --> OUT_DIR made --> Alarm: lja_write.SentLog and lja_write.AgesDay
            read the record back --> lja_judge.Book.replay (late runs, who was told what, runs told in vain)
 Alarm.check: lja_read.newest and lja_judge.judge per job --> Book.see --> lja_judge.top_line
            --> lja_write.state, lja_write.heartbeat --> Alarm._due: lja_judge.due and Book.owed (which sends)
            --> lja_send.send_all (inbox, notification)
            --> only when something was due: Book.note, SentLog.add, STATE.json again with the send times
            --> Alarm._keep: AGES rows held, SentLog.write, days that are over, and once a minute AgesDay.write
 _loop at SIGTERM: Alarm.close writes all that is still held
```
STATE.json is written before the programs are started, so the top line never waits for an inbox. Every write goes through
Alarm._try: a failed one is named in one stderr line when it starts to fail and in one when it works again, and is made again at
every check. A new day's AGES file that is there but unreadable is left as it is, and the rows stay held (ruling 5 point 5).
### 6.3 The quantity register (one definition each)
| quantity | defined in (function) | unit | inputs | card / catalog name |
|---|---|---|---|---|
| newest output time | lja_read.newest (one reader per kind) | unix s UTC | the job's output | newest_output_time |
| age | lja_judge.judge | s, float64 | check_t, newest output time | age_s |
| limit | lja_jobs.limit_s | s, int64 | cadence_s + usual_publish_s + 10 | limit_s |
| late, reason | lja_judge.judge | text | age, limit, Reading | late, reason |
| warming since | lja_judge.judge | unix s UTC | a START line after the last tick; the first check that saw it, kept from the job's AGES row before | warming_since |
| send due | lja_judge.due | event per receiver | late now, the receiver's last ok send of that job | event |
| first late | lja_judge.Book.see | unix s UTC | check_t of the first check in the unbroken run of late checks, never the time of a send | in message |
| missed runs | lja_judge.Book.owed | runs per receiver | late runs that ended while the receiver's sends failed, of jobs on time at this check | in message |
A START line is a line whose first word is "start" in any case (the main log's real line: "start, reading the parts of the last
hours"). Send due, per job and receiver: late and the last ok send is none or back: late. Late and the last ok send is at least 600 s
old: still_late. On time and the last ok send is late or still_late: back. Else nothing.
The joint message (ruling 4 point 7): a receiver with missed runs gets one text that names every such run with first late, back on
time, and what the last late check found (for an output that stopped, its greatest age). Its SENT rows are one per job, event back.
A job that is late again by then is told as late at once, and its missed run waits until it is on time (ruling 5 points 1 and 2).
### 6.4 Processes, threads and limits
One process, no threads. Each send is a child process in its own session with no shell; all sends of a check are started together and
polled; any still running 15 s after the check began is killed with its session and recorded "failed: timeout" (decisions.toml, send
time limit). The loop waits on a stop flag until the next mark of --check-every; a mark passed during a check is skipped, never made
up. SIGTERM sets the flag. Example: 9 jobs late at once with two members is 27 child processes (18 inbox calls, 9 notifications) and
36 SENT rows, because the 9 top line rows come from the one STATE.json. test_extra_lja_nine_late_jobs_reach_all_receivers_in_one_check
passed at T3 with stand-in programs; 27 real inbox calls on a loaded Mac were not timed.
### 6.5 Errors, refusals and exit codes
| situation | what the tool does | exit code / word | logged where |
|---|---|---|---|
| a job's path is an alert log or lies in OUT_DIR | refuses before any read of a job, send or write | 2 REFUSED | stderr |
| job table missing, unreadable, empty, a column missing or of another type, an empty value, seconds below 0, a job repeated, an unknown kind; --check-every above 20 or below 1; --now without --once | stops, names it | 3 | stderr |
| SENT.parquet or the day's AGES file there at the start but unreadable or with other columns | stops, names it, overwrites nothing | 3 | stderr |
| errno 23 or 24 (no open file left) on the job table or the record, at the start of the loop | waits for the next check and reads again; with --once it is exit 3 | - | stderr, one line |
| a job's output missing or unreadable | not an error: the job is late | 0 | AGES, SENT |
| a send fails | recorded, due again at the next check | 0 | SENT |
| an own file cannot be written, in the loop (ruling 4) | goes on: the rows stay in memory, the write is tried at every check, the sends go out all the same; while HEARTBEAT.parquet cannot be written it goes stale and the tick tells | none | stderr, one line when it starts and one when it works again |
| an own file still cannot be written at SIGTERM | ends; the rows still held are lost | 1 | stderr |
| an own file cannot be written with --once | the sends are tried first, then it ends | 1 | stderr |
| done | | 0 | |
### 6.6 Speed and memory design
No cache. Per check: one seek and one read of at most 64 KB per text file, one row group of one column for parquet, one stat for
file_mtime. Held in memory: the day's AGES rows (under 39,000 for 9 jobs), every SENT row so far, the late runs and the last ok send
per job and receiver. AGES is written once a minute, SENT after a check that sent something (and again at each check until that write
works), HEARTBEAT.parquet each check, STATE.json each check and once more when something was sent. The processor time of the sent programs is theirs and is
measured apart from N1.
### 6.7 Same output every time
Rows sorted by check_t then job; receivers in the order of --to, then owner top line, then macOS notification; one clock a check;
no random names. STATE.json is written with its keys in a fixed order.
### 6.8 Extension
A new job: a row in JOBS.parquet, no code. A new kind of output: one reader in lja_read.py and its name in the kinds table there. A
new member: --to.

## 7. Interfaces
### 7.1 The one command
| subcommand | does | arguments | writes | exit codes |
|---|---|---|---|---|
| none | checks every --check-every seconds until stopped | --jobs, --out, --inbox, --sender, --to (comma list), --notify, --check-every (1 to 20, default 20) | the four files | 0 / 1 / 2 / 3 |
| --once | one check, then ends | the same, and --now UNIX_S for a replay | the four files | 0 / 1 / 2 / 3 |
Command (B5 contract, word for word; exit 1 came later, with ruling 4, and is in 6.5):
```
testlab/.venv/bin/python -B testlab/tools/live_job_alarm/src/live_job_alarm.py --jobs JOBS.parquet --out OUT_DIR --inbox INBOX_PROGRAM --sender MEMBER --to MEMBER,MEMBER --notify NOTIFY_PROGRAM [--check-every 20] [--once] [--now UNIX_S]. Without --once it is one process that checks every --check-every seconds (int64 s, 20 by default, above 20 refused) until it is stopped; on SIGTERM it writes the AGES rows it still holds and ends. With --once it does one check and exits. --now (int64 unix s) sets the clock of a --once check, for a replay; without it the clock is read once a check. --inbox is called as "send SENDER RECEIVER SUBJECT --text BODY" once per receiver in --to; --notify is the program for the macOS notification (osascript in the live service), so tests give stand-in programs. No job name, path, member or machine is in src (design: Generic, R7, R13). Exit 0 check done, whatever the states; exit 2 REFUSED when a job's path is an alert log or lies in OUT_DIR, with the message that a job's age is read from its OUTPUT and not from an alert log, before any read of a job, any send and any write (Example 3, ruling 1 point 5); exit 3 when the job table is missing, unreadable, empty, lacks a column, repeats a job or has an unknown kind, or --check-every is above 20 (stderr names it)
```
--now is refused without --once (exit 3). The inbox program is called with the words send, sender, receiver, subject, --text, body; a
program whose name ends in .py is run by the same Python with -B. The notification program is called with two words, title and text;
when its name is osascript the same two are passed behind a fixed one-line script, as arguments and never as script text.
### 7.2 Files and APIs other tools read
SENT.parquet (the lab), HEARTBEAT.parquet (the tick), STATE.json (the screens), shapes in section 5.2 and the B5 contract. A change of
shape is a new edition, told to testlab and scribe by message.
### 7.3 TOOL.json
N/A: the test lab registers the tool at B8; the command is in section 7.1 and the exit codes are in section 6.5.

## 8. Implementation
### 8.1 Language, runtime and packages
| item | version | pinned where | licence |
|---|---|---|---|
| Python | the lab interpreter testlab/.venv/bin/python | testlab/.venv | PSF |
| pyarrow | 25.0.0 | testlab/.venv | Apache 2.0 |
| standard library: argparse, collections, contextlib, datetime, errno, itertools, json, os, pathlib, re, signal, subprocess, sys, threading (its Event only, for the wait), time, typing | with Python | - | PSF |
### 8.2 Code rules
docs/CODING.md, checked by the hook at each edit. No machine path, job name or member name in src. Every open inside a with. Parquet
is read with ParquetFile and named columns. Types checked by pyright. Small functions; docstrings say inputs, outputs, refusals.
### 8.3 Shared code and copies
N/A: nothing copied. testlab/base holds no function yet (B3). The age rule of live_alarm.py and the state-change rule of
live_watch verb fast are written again here, smaller; tools/inbox.py is run as a program, not imported.

## 9. Where everything is placed
### 9.1 The home (testlab/tools/live_job_alarm)
```
live_job_alarm/
  ASK.md READ_BACK.md SCOPE.md ARCHITECTURE.md answers.toml decisions.toml   the step files
  src/live_job_alarm.py   L5 the command, the loop, one check, what fails now
  src/lja_jobs.py         L1 the job table and the refusal rule
  src/lja_read.py         L2 one reader per kind
  src/lja_judge.py        L3 age, late, late runs, sends due, texts
  src/lja_send.py         L4 the child processes
  src/lja_write.py        L4 the four files
  tests/                  the tester's: test_live_job_alarm.py (T2), test_extra_lja.py and test_extra_lja_outage.py (T3)
  judge/recount_real.py   the tester's V1 judge on real days
  proof/                  ruling4_start.py, ruling4_outage.py: the builder's own trials of ruling 4 at B7
  receipts/               the keeper's receipts
```
### 9.2 Outside the home
| what | where |
|---|---|
| the four output files | --out; the live folder is chosen by the lab owner when the service is installed |
| JOBS.parquet | --jobs; written by the lab owner |
| caches | none |
| launchd job | installed by the lab owner after the owner's yes, not by this tool |

## 10. Settings
| key | meaning | example | required |
|---|---|---|---|
| --jobs | the job table | JOBS.parquet | yes |
| --out | the folder of the four files | OUT_DIR | yes |
| --inbox | the message program | tools/inbox.py | yes |
| --sender | the member the messages come from; must be in team.toml [inbox], or inbox.py refuses | testlab | yes |
| --to | the members to tell | scribe,testlab | yes |
| --notify | the notification program | osascript | yes |
| --check-every | seconds between checks, 1 to 20 | 20 | no |
| --once, --now | one check; its clock | 1797083700 | no |
Fixed in src as named constants, each with its source in decisions.toml: 10 s margin (lja_jobs.MARGIN_S), 600 s between repeats
(lja_judge.REPEAT_S), 15 s cut and 20 s longest step (live_job_alarm.CUT_S, MAX_EVERY_S), 64 KB and 1 MB tails (lja_read.TAIL,
SILENT_TAIL). AGES once a minute (live_job_alarm.WRITE_EVERY_S) is the design's step 5; errno 23 and 24 (NO_FILE_LEFT) is ruling 4
point 5. There is no settings file; a missing or unknown argument is refused by argparse with exit 2 and its usage text.

## 11. Running it on the Mac
### 11.1 Runner job
N/A: a live service, not a runner job.
### 11.2 Live services
One launchd job, ProcessType Interactive and KeepAlive (ASK.md Meanings decided row 3), installed by the lab owner after the owner's
yes. Way back: unload it; nothing else depends on it but the screens' top line and the tick's heartbeat check. Health:
HEARTBEAT.parquet at most 90 s old.

## 12. Tests
### 12.1 Unit tests per layer
| layer | test file | planted data | checks | runs in |
|---|---|---|---|---|
| L1 to L5 | tests/ (tester4, T2) | job tables, logs, health lines and HEALTH.parquet in the real shapes of receipts/real_sample_schema.parquet; stand-in inbox and notify programs that record their calls | F1 to F19 | testlab/k test |
Proven at T3, receipt receipts/receipts.parquet: 120 of 120 tests pass, every line of src is run by a test (515 of 515), and of a
random sample of 60 planted faults (from 1,136) none survived, 4 of them ended by a timeout (.keeper/t3_outside.json).
### 12.2 Proof of meaning
Example 1 by hand: 14:46:23Z - 14:46:00Z = 23 s, under 130 s, nothing sent. Replay by hand: main's last minute ends 12:53:00Z or
earlier, limit 130 s, so a check every 20 s finds it late by 12:55:30Z at the latest. A separate recount of the ages by the tester's
own code on the real outputs (R9).
V1, judge/recount_real.py: every row and every send equal to the recount, score 1.0 on 11 Dec 2026 and 1.0 on 12 Dec 2026 up to
19:00Z (.keeper/state.json runs, step V1), on copies of the real outputs cut at each check time; main was late all through its
standstill and all four receivers had been told by 12:55:30Z. Both send programs were stand-ins. V1 does not judge file_mtime, START
lines, the loop, a real inbox message or a real notification; the first three are covered by planted files at T2 and T3, the last two
by nothing yet.
### 12.3 Guards
| guard | proves | how |
|---|---|---|
| paths | no machine path, job or member name in src | a scan of src |
| direction | calls go down the layers only | the imports of each module against 6.1 |
| nothing unused | every function is used | coverage of src by the tests |
| one definition | each quantity defined once | 6.3 against the code |
| type check | zero errors | pyright through the coding hook |
| schemas | every output has its columns and types | a schema test on planted and real runs |
| same output | a re-run gives the same AGES rows | --once twice with the same --now and empty OUT_DIRs |
| read only | the jobs' outputs are unchanged by a check | size and write time before and after, on planted copies |
| mutants | the tests catch planted faults | the keeper's fault run at T3 |
### 12.4 Change and refactor gate
N/A: first edition, no older output to compare.
### 12.5 Performance
Four speed tests passed at T3: one check of 9 jobs on the real outputs against N1, sends apart; one check with a full day of 38,880
AGES rows held, the minute's write included, against N1; a send that hangs, cut within 20 s; the memory peak against N2. They give
pass or fail: the seconds and bytes themselves are not kept, and the size of a full day's file (N3) was not measured.

## 13. Release and install
The test lab's own steps: the tester's T3 and V1 and the fresh agent's trial X1 are done, B8 registers, then the lab owner's release. The template's seven volat_release
steps are N/A here: the lab owner releases a test lab tool, not this seat.

## 14. Operations
### 14.1 Watching it
The crew's one-minute tick reads HEARTBEAT.parquet and sends one message when it is older than 90 s (ASK.md Meanings decided row 6).
That check in the tick is the lab owner's to add: tools/inbox.py had none when it was read at B6 (12 Dec 2026); not read again at B8.
### 14.2 Failure modes
| failure | how it is seen | what happens | what to do |
|---|---|---|---|
| a live job stops | late, one message each, then every 10 minutes | the top line names it | the guard or the owner restarts the job |
| the inbox program fails | failed rows in SENT.parquet, one per check and receiver | tried again every check; the other receivers are told | mend the program or the member's name |
| the tool itself stops | the heartbeat is older than 90 s | the tick sends one message; launchd starts it again | read its stderr |
| OUT_DIR's disk full, or no open file left on the Mac | "failing" on stderr; the heartbeat goes stale and the tick sends one message | the loop goes on, holds its rows, sends all the same where a program can start, and writes everything when it works again | free the disk or the open files; do not restart the tool, the held rows would be lost |
| a wrong row in JOBS.parquet | the job is late with NOT_READABLE or NO_OUTPUT | never shown as on time | the lab owner mends the row and restarts the tool |
### 14.3 Runbook
- one check by hand: the command of 7.1 with --once and a scratch folder as --out, so the live record is not touched
- the service: the same without --once, under launchd
- what was sent: SENT.parquet; why: the AGES row of the same check_t and job
- a change of JOBS.parquet: restart the service, the table is read at the start only

## 15. Safety
It only reads the jobs' outputs and writes only in OUT_DIR. It signals no process but its own children. No shell is used, and job
texts go to the programs as arguments. A message names the job, never its path: tools/inbox.py copies any outside file whose absolute
path stands in a body into its attachments, up to 2 MB a file, so a path in each alarm would copy a live log each time. No secrets.

## 16. Documents of the tool
| file | holds |
|---|---|
| ASK.md | request, design and rulings |
| SCOPE.md | what it is and is not |
| ARCHITECTURE.md | this file |
| answers.toml | the contract (B5) |
| decisions.toml | the design decisions with their sources |
README.md, REQUIREMENTS.md, CHANGELOG.md, TOOL_CARD.md: N/A in the test lab; the keeper's step files hold them.

## 17. Decisions
D1 to D11 are the eleven of decisions.toml, with the same sources. D12 to D15 came after B6, with rulings 4 and 5.
| id | decision | options considered | why this one (trade-off) | consequence | owner ruling / date |
|---|---|---|---|---|---|
| D1 | late over cadence_s + usual_publish_s + 10 s; equal is on time | - | the design's words | the table's numbers decide how quick the alarm is | ASK.md Meanings decided row 1 |
| D2 | the minute the output is about; the last tick line of the log | write time; the largest tick | a catching-up job writes fresh files with old minutes; a job that walks old minutes again after a restart is behind, and the largest tick would hide it | a job catching up is late until it has caught up | ruling 1 point 3 |
| D3 | file missing from a folder that exists: NO_OUTPUT; folder missing or file unreadable: NOT_READABLE | one word for both | ruling 1 points 2 and 4 each name a missing path | both are late, only the word differs | ruling 1 points 1, 2, 4 |
| D4 | a dated path falls back to the day before | today only | at 00:00Z today's file does not exist yet | a job dead since yesterday shows its true age | ASK.md Data it reads |
| D5 | tails of 64 KB, then 1 MB for a tick_log with no tick | always 1 MB | the speed budget, and the ruling's 1 MB for NO_OUTPUT | a second read only for a silent log | ruling 1 point 2, ASK.md Speed budget |
| D6 | every 20 s, less allowed, more refused | - | the request | - | ASK.md Job |
| D7 | send on change and each 600 s while late; a failed send stays due | wait 600 s after a failure | a failed send reached nobody | a broken program gives a failed row each check | ASK.md design step 4 |
| D8 | cut at 15 s after the check began | no cut; 20 s | leaves 5 s to cut and write inside the 20 s | a slow program is recorded failed | ruling 2 |
| D9 | members of --to, top line, macOS notification | a phone sender | none exists in the lab | the top line is the phone's notice | ASK.md Meanings decided row 4 |
| D10 | a warm-up is late and says so; warmup_s is checked when the table is loaded and used for nothing else | a longer limit while warming up | never hidden | an alarm during each restart | ASK.md Meanings decided row 5 |
| D11 | an alert log or a file of OUT_DIR is refused, exit 2 | read it as late | the alarm must not take its own lines as proof of life | a job file with "alert" in its name cannot be watched | ASK.md Example 3, ruling 1 point 5 |
| D12 | a failed write of an own file does not end the loop | end and let launchd restart it | a restart needs a new process at the one moment none can start | rows live in memory until written | ruling 4 points 1 to 5 |
| D13 | every late text ends with the first late time | the time of the send | the receiver sees how long it lasted, also when the send came late | a run that began the day before counts from midnight after a restart | ruling 4 point 6 |
| D14 | one joint message for the late runs a receiver was not told of | silence, or one message per run | an outage must not stay hidden | section 19.1 | ruling 4 points 7 and 9, ruling 5 points 1 and 2 |
| D15 | exit 1 when rows are lost at SIGTERM; a broken file of the new day is left alone | exit 0; write over it | a loss is said, a record is never overwritten | - | ruling 5 points 4 and 5 |

## 18. Words used
| word | means |
|---|---|
| job | one live program, one row of JOBS.parquet |
| output | what the job writes as its work: never an alert log |
| check | one pass over all jobs at one check time |
| newest output time | the end of the minute the newest output is about, or the time the output itself carries |
| age | check time minus newest output time, in seconds |
| limit | cadence_s + usual_publish_s + 10 s |
| late | older than the limit, or no output, or not readable |
| receiver | a member's inbox, the owner's top line or the macOS notification |
| event | late, still_late or back |
| tail | the last bytes of a file, read from its end |

## 19. Risks, open questions, what to revisit
| item | kind | when it is decided | who |
|---|---|---|---|
| JOBS.parquet with the real cadences, publish times and paths was not found at B5: the tool can be built and tested without it, not run live | question | before the service starts | lab owner with each job's owner |
| whether t of the paper run's HEALTH.parquet is the start or the end of its minute is not known; it is used as written, so a start stamp must be covered by usual_publish_s in the job's row | question | when the row is written | lab owner, paper_run |
| the START line has no time, so "since" is the first check that saw it, up to 20 s late, and later when the tool itself was down | risk | accepted at B5 | lab owner |
| the first lines of the coin, ctxm and alarm logs show no START line, so a restart there may read as plain late | risk | V1 on a real restart | lab owner |
| a program that fails for a day gives up to 4,320 failed rows per job and receiver in SENT.parquet, and that file is one for all days, held in memory and written whole after each check that sends; its size was not measured | risk | after the first days live: its size and the heartbeat's age | lab owner, Builder 4 |
| the bytes of a day's AGES file, replaced 1,440 times a day, were not measured (N3) | question | on the first live day | lab owner, Builder 4 |
| a message wakes a member's run, and tools/inbox.py starts a member at most 4 times an hour unless team.toml exempts it: a message is in the inbox at once but may be read later | risk | when the service is installed | lab owner |
| the tick had no heartbeat check at B6 | question | before the service starts | lab owner |
### 19.1 Limits of this edition (rulings 4 and 5)
1. Easy to miss on the screens: the joint text "back on time, late runs with an alarm that did not arrive" is in the top line of
   STATE.json for one check only (20 s). It is not lost: the inboxes get it as a message and SENT.parquet keeps it.
2. An outage can stay untold after a restart: late checks that were only in memory, because AGES or SENT could not be written, are
   gone when the process ends.
3. The count can be too high: with two late runs of one job, where the receiver did get the alarm of the second run, the joint text
   still counts both under "late runs with an alarm that did not arrive", so the number can be one or more too high. The times are
   right and no alarm is lost.
4. After a restart, a late run that began the day before counts its first late time from midnight UTC (the first check of the day).
### 19.2 Next edition
The joint text stays in the top line for 10 minutes, and its count holds only runs whose alarm did not arrive (ruling 5).

## 20. Release checklist
- [x] Every section filled or N/A with its reason; every fact with its source
- [ ] Every functional and non-functional requirement has a test that passed: F1 to F19 have one; N3 (bytes a day) has none
- [ ] Guards of 12.3 all pass; mutants caught: 0 of the 60 sampled survived (T3); direction and one definition were read by hand at
  B8, no test checks them
- [x] Proof of meaning: examples 1 to 3 and the replay of 12 Dec equal to the hand count (T3)
- [ ] Performance: N1 and N2 pass at T3, N1 without the 15 busy processes; N3 not measured
- [x] Tests run on the real outputs (test_real_ 2 of 2 at T3; V1 on 11 and 12 Dec)
- [x] Documents of section 16 up to date: ARCHITECTURE.md in line with src at B8; SCOPE.md, answers.toml and decisions.toml are from
  before ruling 4 and do not name it
- [ ] Reviews answered point by point: the note of B6 on 27 and 36 rows is answered in 6.4, the others were not gone through at B8
- [ ] A real inbox message and a real notification sent once by the installed service
- [ ] The service's install by the lab owner, after the owner's yes
