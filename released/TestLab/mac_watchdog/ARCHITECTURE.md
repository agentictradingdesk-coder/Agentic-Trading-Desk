# ARCHITECTURE: mac_watchdog V0.1 (Builder 3, 2026-12-12; status: B8 register, equal to src/ as built at B7 and tested at T3)

Sources used throughout: testlab/tools/mac_watchdog/ASK.md (request and design, lab owner, 12 Dec 2026), lab owner ruling 1
(testlab/rulings/mac_watchdog_1.md, 2026-12-12T08:04:09Z), lab owner ruling 2 (testlab/rulings/mac_watchdog_2.md,
2026-12-12T08:23:37Z: newest export, unreadable checks, three recorder parts, source form), SCOPE.md (B1), answers.toml (B5 contract), decisions.toml (this step),
${DATA_DRIVE}/LAB_DATA/SEATS/TESTLAB/watch/rec_watch.py (how the health rows are read).

## 1. Identity
| field | value |
|---|---|
| tool | mac_watchdog (testlab/tools/mac_watchdog) |
| version | V0.1 (first edition) |
| area | Live (operations: a watcher of the main Mac) |
| owner seat | Builder 3 (build), lab owner TESTLAB (request) |
| reviewers | the step keeper's reviewer at each step; the tester (T steps); the owner's drill at Y1 (ASK.md Accepted when 2) |
| status | built (B7), tested by the tester (T3), registered (B8) |
| asked by | the owner, 12 Dec 2026, after the main Mac lost power at 07:53Z and nothing outside it noticed (ASK.md Requester) |
| related | reads the files of the feed health service (Live/feed LIVE_FEED_V1_9), the paper run and the live layer shadow export; pattern from news_watch (loop, state file, log row) |

## 2. Purpose and scope
### 2.1 The question it answers
Is the main Mac, its recorder, its paper run and its live layer up now, and since when not? Today the only judge of the recorder runs
inside the main Mac and dies with it (ASK.md Closest existing tool).
### 2.2 What it does NOT do
| expected thing | who does it instead |
|---|---|
| restart anything | the main Mac's launchd |
| record market data | the backup recorder request |
| a second paper run | its own request |
| choose the alert channel | the owner at Y1; this tool only calls the settings' command |
| recompute any reading | nobody: it reads ages and counts from the main Mac's own files |
### 2.3 Users and how they use it
| user | how | what they read |
|---|---|---|
| launchd on the watching M1 | starts it with --settings, one round every interval_s (30 s) | exit code |
| lab owner, owner | read its outputs | status json (newest state per check), tsv log (changes), alert command |
| tester | --once against the real main Mac and planted copies | stdout rows, status json, log, alert calls |
### 2.4 Done means
ASK.md Accepted when: examples 1-3 pass (example 1 on the real main Mac, by shape, ruling 1 point 3); in the Y1 drill main_up goes
DOWN within 60 s of a 2-minute network cut and OK within 60 s of its return; one round takes under 15 s.

## 3. Requirements
### 3.1 Functional
| id | the tool must | test |
|---|---|---|
| F1 | main_up: OK when one TCP connect to host:ssh_port succeeds within 3 s, detail the connect time in ms; else DOWN | T2 tests for main_up (names set by the tester) |
| F2 | recorder: each of today's part_main, part_trade, part_book health files is judged alone; the oldest of their last rows decides the age; OK when that age is at most 90 s and every line in every part's conns has frames > 0; detail names the part, e.g. "book 114 s", or the part and the line with 0 frames (ruling 2 point 3) | example 2 test (114 s, since 07:53:06Z) |
| F3 | paper: OK when run.log mtime is at most 300 s old, or its last line is one of the settings' idle lines; detail age in s | T2 paper tests |
| F4 | live: the newest export is the one with the largest as_of_us inside, over all day=YYYYMMDD/*.last.json of today (ruling 2 point 1); OK when that as_of_us is at most 180 s old; detail age in s | T2 live tests |
| F5 | since = time of the last good reading the check can see; the round time when none is seen; the state file keeps since across rounds (ruling 1 point 1) | example 2 test |
| F6 | on a change of state against the state file: one tsv log row and one alert call; a repeated DOWN calls nothing (ruling 1 point 2) | example 2 second round |
| F10 | when main_up is DOWN or the one ssh command fails: recorder, paper and live are written DOWN with detail "not read" in stdout and the status json, since kept from the state file; they log nothing and call no alert, and the state file keeps their last judged state; only main_up DOWN, or an "ssh" row DOWN (host answers, ssh fails), logs and alerts: one power loss = one alert. Once readable again each check is judged normally and alerts on its own change against its last judged state (ruling 2 point 2) | power-loss test: one alert over several rounds |
| F7 | refuse settings with an alert command not in the allow list or a read path outside the four read paths: exit 2, no connect, no ssh, no alert, nothing written (ruling 1 point 4) | example 3 test |
| F8 | --once: one round, four rows on stdout as tsv, exit 0 | example 1 test (test_real_*) |
| F9 | read only on the main Mac: one ssh command per round, built by the tool, never from settings text | refusal and command-shape tests |
### 3.2 Non-functional
| id | need | target | measured by |
|---|---|---|---|
| N1 | speed | a round under 15 s (3 s connect + 10 s ssh limits + local work) | the real --once test's wall time (B7, V1) |
| N2 | memory peak | under 50 MB (standard library only, reads four short texts) | not measured at B6; measured at V1 |
| N3 | disk written per run | status json and state json rewritten (under 2 KB each), one tsv row per change (under 200 B) | the files after a round |
| N4 | cores | 1 | one process, no threads |
| N5 | same output every time | the same readings and round time give the same rows | a test with planted readings and a fixed clock |
| N6 | availability | launchd restarts it; one hung round is cut by the 3 s and 10 s timeouts | the timeout tests |
| N7 | nothing about one machine in src | host, user, port, paths, thresholds, commands only in settings (ASK.md Generic, R7) | path scan of src at B7 |
### 3.3 Constraints
Runs on the old M1 (the watching Mac), not on the main Mac. Python: the lab interpreter testlab/.venv/bin/python with -B. Standard
library only (B3 look-up: no outside package needed). SSH key login to the main Mac is set up outside the tool (BatchMode, no
password prompt).
### 3.4 Owner laws that apply
- Read only on the main Mac; it never starts, stops or changes anything on either machine (ASK.md Job, 12 Dec 2026).
- a rule of the owner: the lab owner defines, the abilities implement.
- Real data, always (the owner 7 Dec 2026 21:03Z): example 1 runs on the real main Mac.
- Rules R1 R2 R4 R5 R6 R7 R9 R10 R13 R14 R15 (ASK.md Rules that apply).

## 4. Context
```
 main Mac (health jsonl, run.log, export last.json)  --one TCP connect + one ssh-->  [ mac_watchdog on M1 ]  -->  status json, tsv log, alert command  -->  lab owner, owner
```
| neighbour | direction | what passes | contract | owner seat |
|---|---|---|---|---|
| feed health files part_main, part_trade, part_book | in | last line: utc, conns.LINE.frames | json lines as the feed health service writes them | Live feed |
| paper run.log | in | mtime, last line | text file | paper |
| live layer shadow export | in | newest last.json: as_of_us | json, microseconds UTC | live layer |
| alert command | out | check state since detail as words | settings alert_command, must be in allow_list | owner at Y1 |
| status json, tsv log | out | rows of section 5.2 | answers.toml output_row | lab owner |

## 5. Data
### 5.1 Inputs
| input | setting key | path | format | size | checked how before start | rebuild if missing |
|---|---|---|---|---|---|---|
| recorder health | health_root | HEALTH_ROOT/part_main, part_trade, part_book / health_YYYY-MM-DD.jsonl (UTC day of the round) | json lines; last line only | one line, under 10 KB | path inside allow read paths, else exit 2 | none: missing today = recorder DOWN, detail names it |
| paper log | paper_log | ${HOME_DIR}/volat_lab/paper_run/run.log | text; mtime and last line | one line | same | none: missing = paper DOWN |
| live export | export_root | EXPORT_ROOT/day=YYYYMMDD/*.last.json, every file of today; the newest is the one with the largest as_of_us inside (ruling 2 point 1) | json; as_of_us | a few files, under 10 KB each | same | none: missing = live DOWN |
| settings | --settings | settings/watch_main.json | json | under 2 KB | every key known, every path and command checked | exit 3 when unreadable or a key missing |
| state file | state_path | from settings | json: check (main_up, recorder, paper, live, ssh) -> last judged state, since, last_ok | under 2 KB | missing = first round | none |
### 5.2 Outputs
| output | where | format | fields | who reads it |
|---|---|---|---|---|
| status json | status_path (settings), on the M1 | json, rewritten each round (temp file then replace) | utc, check, state, since, detail for the four checks | lab owner, owner |
| tsv log | log_path (settings) | tsv, header utc check state since detail, one row per change of state, appended; check is one of the four or "ssh" (ruling 2 point 2); a "not read" round writes no row | same five | lab owner, owner |
| state file | state_path (settings) | json | per check: state, since, last_ok | the next round |
| stdout (--once) | stdout | tsv, the four rows | same five | tester |
Not parquet: the ask's Output names a tsv log and a status json (answers.toml output_row, B5 passed).
### 5.3 Time
All times UTC. Round time = the watcher's clock at the start of the round, whole seconds, written ISO 8601 as YYYY-MM-DDTHH:MM:SSZ.
"Today" = the UTC day of the round time (health file name YYYY-MM-DD, export folder day=YYYYMMDD). Reading times: health row utc (ISO
text, or unix seconds if a number), run.log mtime (unix seconds), as_of_us integer-divided by 1000000. Age = floor(round time -
reading time) in whole seconds. OK when age is at most the threshold (90, 300, 180 s): "at most 90 s old" (ASK.md Job 2). No
lookahead: the watcher reads only what exists at the round.
### 5.4 Empty values and refusals
| case | word shown / written | never |
|---|---|---|
| main Mac not reachable | main_up DOWN, detail "no connect: REASON" (logged, alerted on change); recorder, paper, live DOWN, detail "not read", since kept, no log row, no alert (ruling 2 point 2) | an OK, a blank, four alerts |
| host answers, ssh fails or times out (10 s) | log row and alert "ssh DOWN" on change; recorder, paper, live DOWN, detail "not read", since kept, no log row, no alert (ruling 2 point 2) | an OK |
| today's health file or a part missing | recorder DOWN, detail "missing: part_X" | a zero age |
| no last.json in day=today | live DOWN, detail "missing: day=YYYYMMDD" | a zero age |
| a line with 0 frames in any part | recorder DOWN, detail names the part and the line, e.g. "trade LINE 0 frames" (ruling 2 point 3) | |
| settings with a command not allowed or a path outside the read paths | REFUSED on stderr, exit 2, nothing run or written | a partial round |

## 6. Design
### 6.1 Layers (calls go down only)
| layer | holds | input | output | contract |
|---|---|---|---|---|
| L1 settings (src/mw_settings.py) | load and check the settings json | --settings path | a frozen settings object | the only place a machine name, path or command exists; refusal (exit 2) and unreadable (exit 3) decided here before any connect |
| L2 readers (src/mw_probe.py, src/mw_remote.py) | the TCP connect; the one ssh command and its parse | L1 | connect result and ms; raw readings: per part last row, run.log mtime and last line, newest last.json text | read only; no judging |
| L3 judge (src/mw_judge.py) | one function per check | L2 readings, round time, state before | rows: check, state, since, detail | one definition per check (6.3) |
| L4 writers (src/mw_write.py) | state file, status json, tsv log, alert call | L3 rows, state before | files, alert calls | log and alert only on change; files replaced whole, log appended |
| L5 entry (src/mac_watchdog.py) | the one command | --settings, --once | rounds, exit codes | refuses before any output |
### 6.2 Components
```
mac_watchdog.main (L5) --> mw_settings.load (L1) --> then mac_watchdog.one_round once (--once) or mac_watchdog.loop
  one_round: mw_write.read_state (L4) --> mw_probe.connect (L2) --> mw_remote.read (L2, only if connect OK)
             --> mw_judge.judge_all (L3, four rows) and mw_judge.judge_ssh (L3, the ssh row or none)
             --> mw_write.apply (L4) --> tsv log and alert command on change, status json, state json
```
The entry imports every layer (it passes the state read by L4 down to L3); L3 imports the L2 result types and L1's
Settings only; L4 imports L3's Row and L1's Settings.

### 6.2.1 Every function of src/ (synced from the code at B8)
| file | layer | functions and types |
|---|---|---|
| src/mac_watchdog.py | L5 | one_round, stop, loop, main; STOP flag |
| src/mw_settings.py | L1 | read_doc, words, text, number, whole, inside, refuse_checks, load; Settings, SettingsError (exit 3), Refused (exit 2); REQUIRED, OPTIONAL |
| src/mw_probe.py | L2 | connect; Connect (ok, ms, reason) |
| src/mw_remote.py | L2 | part_file, export_dir, remote_command, ssh_argv, sections, parse, read; Readings (ok, reason, health, paper, exports) |
| src/mw_judge.py | L3 | iso, utc_seconds, since_for, make_row, judge_main_up, last_row, zero_lines, short, judge_recorder, judge_paper, first_value, as_of_seconds, judge_live, not_read, judge_ssh, judge_all; Row (utc, check, state, since, detail) |
| src/mw_write.py | L4 | read_state, changed, clean, replace_text, append_rows, call_alert, apply |
### 6.3 The quantity register
| quantity | defined in | unit | inputs | name |
|---|---|---|---|---|
| connect time | mw_probe.connect | ms | host, ssh_port, connect_timeout_s | main_up detail |
| recorder age | mw_judge.judge_recorder | s | oldest utc of the three parts' last rows (each part judged alone), round time; the detail names that part (ruling 2 point 3) | recorder detail |
| zero-frame lines | mw_judge.judge_recorder | part and line names | conns of the three last rows | recorder detail |
| newest export | mw_judge.judge_live (each file's as_of_us by mw_judge.as_of_seconds, the first as_of_us key depth first) | s (as_of_us integer-divided by 1000000) | largest as_of_us over today's *.last.json (ruling 2 point 1) | live age |
| health row time | mw_judge.utc_seconds (the row by mw_judge.last_row: the last line of tail -n 2 that is a json object with a utc) | s | utc as ISO 8601 text with a zone, or unix seconds | recorder age, since |
| ssh row | mw_judge.judge_ssh | OK or DOWN | the ssh result when the host answered; none when it did not | log row, alert call |
| alerting change | mw_write.changed | yes/no | judged state against the state file's last judged state; "not read" rows never change (ruling 2 point 2) | log row, alert call |
| paper age | mw_judge.judge_paper | s | run.log mtime, round time | paper detail |
| live age | mw_judge.judge_live | s | as_of_us, round time | live detail |
| since | mw_judge.since_for | ISO UTC | the good reading time, state before, round time | since |
### 6.4 Processes, threads and limits
One process, no threads. launchd on the M1 starts it; without --once it loops: one round, then sleeps until the next interval_s
mark. Limits per round: TCP connect 3 s (socket timeout), ssh 10 s (subprocess timeout, the child is killed on timeout), alert command
alert_timeout_s (settings, default 2 s so the round stays under 15 s; a timeout is logged in the detail of the log row, the round goes
on). Stopped by launchd (SIGTERM ends the loop between rounds).
### 6.5 Errors, refusals and exit codes
| situation | what the tool does | exit code / word | logged where |
|---|---|---|---|
| alert command not in allow_list, a read path outside read_paths (folder by folder, a text prefix is not inside), a host or user that is not a plain name, an unknown key, read_paths not absolute, health_parts not plain folder names, allow_list not a list of word lists | refuses before any connect, names it (mw_settings.refuse_checks) | 2, REFUSED | stderr |
| settings unreadable, not a json object, a needed key missing or of the wrong kind | stops, names the key | 3, SETTINGS | stderr |
| main Mac down, ssh fails, a file missing | not an error: those checks are DOWN | 0 | status json, tsv log on change |
| an alert command fails or times out | the round goes on | 0 | stderr |
| done | | 0 | |
### 6.6 Speed and memory design
No cache. One TCP connect and one ssh per round; the remote side prints the last two lines of each health part (tail -n 2, so a
row being written is not a false DOWN), run.log's fractional mtime (stat -f %Fm, BSD) and last line (tail -n 1), and every
day=YYYYMMDD/*.last.json (cat), in marked sections @@H0.., @@P, @@E (each file after @@F), @@END; a missing @@END means the ssh
failed ("output cut short"). A round moves under 40 KB. Nothing kept between rounds except the state file.
### 6.7 Same output every time
Rows in the fixed order main_up, recorder, paper, live; json written with sorted keys; ages are integers; the round time is the only
clock used, taken once per round and passed down (tests give it fixed).
### 6.8 Extension
A new check = one reader block in mw_remote (one more marked section in the remote command), one judge function in mw_judge, one name
in the check order, one threshold key in settings. Nothing else changes.

## 7. Interfaces
### 7.1 The one command
| subcommand | does | arguments | writes | exit codes |
|---|---|---|---|---|
| (none) | rounds every interval_s until stopped | --settings SETTINGS_JSON | status json, state json, tsv log on change | 0 / 2 / 3 |
| --once | one round, rows on stdout | --settings SETTINGS_JSON --once | same, plus stdout | 0 / 2 / 3 |
Command (answers.toml, word for word): testlab/.venv/bin/python -B testlab/tools/mac_watchdog/src/mac_watchdog.py --settings SETTINGS_JSON [--once]. Without --once it does one round every interval_s (30 s by default, from settings) until stopped (launchd on the watching Mac); with --once it does one round and exits. Every host, user, port, path, threshold, idle line, alert command, allow list, log path and state path comes from SETTINGS_JSON; nothing about one machine is in src (design: Generic, R7). Exit 0 when the round is done (whatever the states), exit 2 REFUSED when the settings name an alert command not in their allow list or a read path outside the four read paths (Example 3), before any connect, ssh or alert call; exit 3 when the settings file cannot be read or lacks a needed key (stderr names it)

As built: the ssh argv is ssh -o BatchMode=yes -o ConnectTimeout=CONNECT_TIMEOUT_S -p SSH_PORT SSH_USER@HOST REMOTE_COMMAND (the
remote command one word, mw_remote.ssh_argv). The alert argv is alert_command followed by five words: utc, check, state, since,
detail (mw_write.call_alert, no shell). The log order of a round is main_up, ssh, recorder, paper, live (mw_write.apply).
### 7.2 Files and APIs other tools read
The status json (an object with utc and checks: a list of four objects utc, check, state, since, detail) and the tsv log (header utc
check state since detail). Their shape is answers.toml output_row; a change is a new edition.
### 7.3 TOOL.json
N/A: the test lab registers the tool at B8 (testlab/k); the command and exit codes are in answers.toml and section 7.1.

## 8. Implementation
### 8.1 Language, runtime and packages
| item | version | pinned where | licence |
|---|---|---|---|
| Python | the lab interpreter testlab/.venv/bin/python | testlab/.venv | PSF |
| standard library: argparse, csv, dataclasses, datetime, json, math, os, pathlib, re, shlex, signal, socket, subprocess, sys, time, types | with Python | - | PSF |
| ssh (OpenSSH client of macOS) | as installed on the M1 | the system | BSD |
### 8.2 Code rules
docs/CODING.md (checked by the hook on every .py edit); no machine path in src; run with -B; pyright clean; ruff clean; small
functions named for what they return; docstrings say inputs, outputs, refusals; os.open only inside a with item; no bare while True
(the loop runs on a stop flag).
### 8.3 Shared code and copies
N/A: nothing copied. rec_watch.py's reading (last line of each part, conns as an object of line -> dict, non-dict values skipped) is
written again in mw_remote/mw_judge, not copied; news_watch's loop and state file pattern likewise.

## 9. Where everything is placed
### 9.1 The home (testlab/tools/mac_watchdog)
```
mac_watchdog/
  ASK.md SCOPE.md ARCHITECTURE.md answers.toml decisions.toml   the step files
  src/mac_watchdog.py   L5 entry
  src/mw_settings.py    L1
  src/mw_probe.py       L2 connect
  src/mw_remote.py      L2 the one ssh command and its parse
  src/mw_judge.py       L3
  src/mw_write.py       L4
  settings/             example settings (the tester's and V1's)
  tests/                the tester's (locked)
```
### 9.2 Outside the home
| what | where |
|---|---|
| status json, state json, tsv log | status_path, state_path, log_path from the settings (on the M1) |
| caches | none |
| live outputs | the same three files |
| launchd job | on the M1, written at Y1 (not by this tool) |

## 10. Settings
| key | meaning | example | required |
|---|---|---|---|
| host | the main Mac's name or address | main-mac.local | yes |
| ssh_user | the ssh login | owner | yes |
| ssh_port | the SSH port | 22 | yes |
| health_root | the health folder holding part_main, part_trade, part_book | ${HOME_DIR}/dev/TradingPlatform/volat-agent/forensics/_feed_ssd/feed_v2/health | yes |
| health_parts | the three part folders | ["part_main", "part_trade", "part_book"] | yes |
| paper_log | run.log | ${HOME_DIR}/volat_lab/paper_run/run.log | yes |
| export_root | the live export folder | ${HOME_DIR}/volat_store/livelayer_shadow/export | yes |
| read_paths | the allowed read paths (the four of ASK.md) | the three health parts, run.log, export root | yes |
| connect_timeout_s, ssh_timeout_s | 3, 10 | 3, 10 | yes |
| recorder_max_age_s, paper_max_age_s, live_max_age_s | 90, 300, 180 | 90, 300, 180 | yes |
| idle_lines | known idle last lines of run.log | ["idle: market closed"] | yes (may be empty) |
| alert_command | list of words; empty = log only | [] | yes |
| allow_list | allowed alert commands (each a list of words) | [] | yes |
| alert_timeout_s | limit of one alert call | 2 | no (default 2) |
| log_path, status_path, state_path | the three outputs on the M1 | ${HOME_DIR}/volat_lab/mac_watchdog/... | yes |
| interval_s | seconds between rounds | 30 | no (default 30) |
Unknown keys are refused (exit 2); the file is read as json, nothing executed. Every read path must equal or lie inside one of
read_paths; read_paths themselves must be the four of ASK.md's Data table or inside them.

## 11. Running it on the Mac
### 11.1 Runner job
N/A: not a runner job; it is a small watcher on the M1 started by launchd (ASK.md Who uses it). The tests run it with --once.
### 11.2 Live services
On the M1 a LaunchAgent (written at Y1 with the owner, not by this tool) starts it with --settings; launchd restarts it if it exits.
Health: the status json's utc is at most 2 x interval_s old. Logs: log_path and launchd's stderr file.

## 12. Tests
### 12.1 Unit tests per layer
| layer | test file | planted data | checks | runs in |
|---|---|---|---|---|
| L1-L5 | tests/ (the tester's, T2; locked) | copies of health rows (07:53:06Z), run.log, last.json; settings with a bad command or path | examples 1-3 and the F rows | testlab/k test |
### 12.2 Proof of meaning
Example 2 by hand: 07:55:00Z - 07:53:06Z = 114 s > 90 s, recorder DOWN, since 07:53:06Z (ASK.md example 2, ruling 1 point 2).
Example 1 on the real main Mac by shape (ruling 1 point 3).
### 12.3 Guards
| guard | proves | how |
|---|---|---|
| paths | no machine path in src | a scan of src for /Users and /Volumes at B7 |
| direction | calls go down the layers only | imports per module match 6.1 |
| nothing unused | every function is used | the tests' coverage of src |
| one definition | each quantity defined once | 6.3 against the code |
| type check | zero errors | pyright via the coding hook |
| same output | same readings and clock give the same rows | a fixed-clock test |
| read only | the remote command holds only echo, if/test, a for over the export folder, tail, stat and cat on the read paths (no ls) | a test of the built ssh argv |
### 12.4 Change and refactor gate
N/A: first edition, no older output to compare.
### 12.5 Performance
A real --once round timed in the test (under 15 s, ASK.md Accepted when 3).

## 13. Release and install
The test lab's own steps: B8 register (testlab/k), then the tester's T steps and the owner's Y1 drill. The template's seven
volat_release steps are N/A here: the lab owner releases a test lab tool, not this seat.

## 14. Operations
### 14.1 Watching it
The status json (its utc shows the watcher itself is alive), the tsv log of changes, and the alert command (chosen at Y1).
### 14.2 Failure modes
| failure | how it is seen | what happens | what to do |
|---|---|---|---|
| main Mac loses power | main_up DOWN, one alert | the others DOWN "not read", no alert (ruling 2 point 2) | the owner looks at the Mac |
| ssh key refused | "ssh" DOWN, one alert; recorder, paper, live DOWN "not read" while main_up OK | one alert | mend the key on the M1 |
| watcher stopped | status json utc old | no alerts | launchd restarts it |
| alert command hangs | cut at alert_timeout_s | round goes on | fix the command in settings |
### 14.3 Runbook
- one round: testlab/.venv/bin/python -B testlab/tools/mac_watchdog/src/mac_watchdog.py --settings settings/watch_main.json --once
- the loop: the same without --once (launchd)
- logs: read log_path and status_path

## 15. Safety
Read only on the main Mac: the ssh command is built by the tool from fixed words (echo, if/test, for, tail -n 2, tail -n 1, stat -f %Fm, cat) and the settings' paths,
each quoted with shlex.quote; no settings text is run as a command. host and ssh_user must be plain names (letters, digits, dot,
dash, underscore; not starting with a dash) so they cannot become ssh options. The alert command runs only when it is in allow_list,
without a shell. It deletes nothing; it writes only its three files on the M1. No secrets in settings (key login is the M1's ssh).

## 16. Documents of the tool
| file | holds |
|---|---|
| ASK.md | request, design, rulings (lab owner) |
| SCOPE.md | what it is and is not |
| ARCHITECTURE.md | this file |
| answers.toml | the contract (B5) |
| decisions.toml | the design decisions with their sources |
README.md, REQUIREMENTS.md, CHANGELOG.md, TOOL_CARD.md: N/A in the test lab; the keeper's step files hold them.

## 17. Decisions
| id | decision | options considered | why this one | consequence | owner ruling / date |
|---|---|---|---|---|---|
| D1 | main_up = one TCP connect to host:ssh_port, 3 s | ping / TCP connect | the ask's words; ping may be blocked | needs SSH listening | ASK.md Job 1 |
| D2 | recorder DOWN over 90 s or a line with 0 frames | - | the ask | - | ASK.md Meanings 1 |
| D3 | paper DOWN when run.log over 300 s old and the last line is not an idle line | - | the ask's Job 3 | idle lines kept in settings | ASK.md Meanings 2, Job 3 |
| D4 | live DOWN when as_of over 180 s old | - | the ask | - | ASK.md Meanings 3 |
| D5 | since = time of the last good reading seen, else round time; state file keeps it | round time / last OK / late moment | the ruling | - | ruling 1 point 1 |
| D6 | log row and alert only on a change; first round: DOWN is a change, OK is not | alert every round | the ask and ruling 1 point 2 | one alert per change | ruling 1 point 2 |
| D7 | refuse a command not allowed or a path outside the read paths: exit 2 | - | the ask's example 3 | settings checked before any connect | ruling 1 point 4 |
| D8 | when main_up is DOWN or ssh fails, recorder, paper, live are DOWN "not read", since kept; only main_up DOWN or an "ssh" row DOWN logs and alerts; the state file keeps the last judged state of the unread checks | all four alert / keep last state / DOWN "not read" with one alert | the lab owner's reading b | one power loss = one alert | ruling 2 point 2 |
| D11 | live: the newest export is the one with the largest as_of_us inside, over all today's *.last.json | by mtime / by name / by as_of_us | the lab owner's reading b: the reading itself, not the file clock | every today file is read (a few small files) | ruling 2 point 1 |
| D12 | recorder: each part judged alone, the oldest last row decides the age, the detail names the part | newest of three / oldest of three | the lab owner's reading b: a dead part is not hidden by a live one | one late part turns the recorder DOWN | ruling 2 point 3 |
| D9 | the day of the files is the UTC day of the round | local day | the files are named by UTC day (health_YYYY-MM-DD, day=YYYYMMDD) | at 00:00Z the new file may be empty for seconds | ASK.md Data it reads, days allowed: today |
| D10 | age at most the threshold is OK | under / at most | "at most 90 s old" | 90 s exactly is OK | ASK.md Job 2 |

## 18. Words used
| word | means |
|---|---|
| round | one pass over the four checks at one round time |
| round time | the watcher's UTC clock at the start of the round, whole seconds |
| check | one of main_up, recorder, paper, live |
| state | OK or DOWN |
| since | when the state began: the last good reading's time, kept by the state file (ruling 1 point 1) |
| detail | the number behind the state: age in s, connect time in ms, the line with 0 frames, or why not read |
| change | a judged state differing from the state file's last judged state for that check; a "not read" row is never a change (ruling 2 point 2) |
| ssh row | a log and alert row only: DOWN when the host answers but the one ssh command fails, OK when it works again (ruling 2 point 2) |
| read paths | the four paths of ASK.md's Data table: health (three parts), run.log, export root |
| line | one connection of the recorder, a key of conns |

## 19. Risks, open questions, what to revisit
| item | kind | when it is decided | who |
|---|---|---|---|
| DVOL lines close every 10 minutes (rec_watch.py note, 10 Dec): a row may show 0 frames for them and turn the recorder DOWN | risk | B7 on the real rows, or a ruling if it happens | lab owner |
| at 00:00Z the new day's health file and export folder may not exist for a few seconds: a short DOWN | risk | V1 on the real main Mac | lab owner |
| the "ssh" row is a log and alert row only, not a fifth row of stdout or the status json (answers.toml keeps four rows) | settled | the T2 tests read it so (test_known_ssh_failure_is_one_ssh_alert passed at T3) | lab owner |
| the loop mode (no --once) runs only in a test with one round then SIGTERM; the real ssh to a second Mac and BSD stat -f %Fm are untried outside this Mac | revisit | V1 / Y1 on the M1 | lab owner |
| SSH key login from the M1 must exist before V1 | question | Y1 | lab owner |

## 20. Release checklist
- [x] Every section filled or N/A with its reason; every fact with its source
- [x] Every functional requirement has a test that passed: proven at T3, receipt .keeper/t3_outside.json (86 of 86 passed, 2026-12-12T09:02:33Z)
- [x] Guards of 12.3: every line of src/ run by the tests (463 statements, 100 per cent): proven at T3, receipt .keeper/t3_outside.json
- [x] Proof of meaning: example 2 by hand (114 s, since 07:53:06Z) equal to the tool: proven at T3, receipt .keeper/t3_outside.json (test_known_example2_recorder_down_114_s_one_alert)
- [x] Performance: a planted round under 15 s: proven at T3, receipt .keeper/t3_outside.json (test_speed_planted_round_under_15_s); a round on the real M1 is for V1
- [x] Tests from the lab: test_real_once_on_the_real_stores and test_real_day_edge_reads_the_round_day: proven at T3, receipt .keeper/t3_outside.json
- [x] Planted faults: 57 of a fixed sample of 60 caught, 3 lived (mw_write.append_rows 2, mw_write.replace_text 1): measured at T3, receipt .keeper/t3_outside.json
- [x] Docs of section 16 up to date (B8)
- [x] Reviews answered point by point (B1-B7)
