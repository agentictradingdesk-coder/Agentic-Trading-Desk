# ARCHITECTURE: live_watch V1_2_6 (builder2, 2026-12-15; status: registered at B8, equal to src/lw_fast_v4.py)

## 1. Identity
| field | value |
|---|---|
| tool | live_watch (Live), test-lab name live_watch_v1_2_6 |
| version | V1_2_6: V1_2_5 (${HOME_DIR}/volat_release/Live/live_watch/LIVE_LIVE_WATCH_V1_2_5) with one change in the fast check |
| area | Live |
| owner seat | Scribe (the live layer's owner, ASK Who uses it); built in the test lab by builder2 |
| reviewers | tester2 (T1-T3), the keeper's V1 and X1 steps |
| status | built and tested in the test lab: T3 passed (receipt .keeper/t3_outside.json, 04:20:48Z), V1 passed 1.0 on both halves (receipt .keeper/v1_run.json, 04:24:57Z), X1 trial done (receipt .keeper/x1_trial_20261215T042623Z.json); B8 register |
| asked by | TESTLAB 2026-12-15T03:09Z, from the night lab owner's message 20261215T030720Z_labowner_818252 after the line outage of 15 Dec 02:15-02:20Z (ops/incidents/20261215_line_outage_0215.md) |
| related | live_watch V1_2_5 (lw_fast_v3.py is the base), the live exports it judges, the alarms of Tidy and the lab owner and the screens watch that read FAST lines |

## 2. Purpose and scope
### 2.1 The question it answers
Is each live file as full as it usually is? In the outage of 15 Dec the fast check wrote GREEN while live_inputs_main had 0 of 170 cells and live_layer_export 0 of 50 (FAST_20261215.tsv, 02:17:43Z). V1_2_6 judges the cell counts the check already writes, so such a minute shows AMBER at once and RED on the second line in a row.
### 2.2 What it does NOT do
| expected | done by |
|---|---|
| restart a service | the owning service's guard (RESTART_REQUEST file, unchanged from V1_2_5) |
| read any new live file | nothing: the counts are in the FAST lines already (ASK Not its job) |
| change the lag and age rules, the slow (hourly) checks | unchanged live_watch V1_2_5 parts |
| judge whether a strategy read the empty minutes | not asked (ASK Not its job) |
### 2.3 Users and how they use it
| user | how | what they read |
|---|---|---|
| Scribe | the LaunchAgent com.volat.live_watch_fast once a minute | OUT/FAST_YYYYMMDD.tsv, ALERTS.tsv, the board line |
| screens watch | reads the FAST lines | the level and why per live file |
| Tidy, lab owner | their alarms read the same lines | level words GREEN/AMBER/RED |
### 2.4 Done means
Replayed on ${HOME_DIR}/volat_store/live_watch/FAST_20261215.tsv (history from FAST_20261214.tsv), the outage lines (02:15-02:20Z, ops/incidents/20261215_line_outage_0215.md) give AMBER then RED and every other line keeps its stored level (ASK Accepted when, word for word; ruling 3, testlab/rulings/live_watch_v1_2_6_3.md): export AMBER at 02:15:41Z and RED from 02:16:42Z; live_inputs_main AMBER at 02:16:42Z and 02:17:43Z, RED at 02:18:43Z; the V1_2_5 tests still pass; one live run stays under its V1_2_5 time plus one second (ASK Accepted when, ASK Speed budget).

## 3. Requirements
### 3.1 Functional
| id | the tool must | test |
|---|---|---|
| F1 | take a file's usual fill as the median share N/M of its own lines in [now - 24 h, now), both day files, the judged line left out | tester2's T2 tests (usual on a cut of the two stored files; ruling 1 (a): 0.7857, 1.0000, 0.8731 at 00:00:27Z) |
| F2 | use usual 1.0 with fewer than 30 lines of history, and say so | T2 test (short history) |
| F3 | give AMBER when BOTH ratio = share/usual is under FILL_AMBER (0.90) AND share is under the file's normal low (1st percentile, nearest rank, of its non-zero shares in the same window; 1.0 with fewer than 30 non-zero shares) (ruling 3, 1) | T2 test (export's 15 Dec healthy lines keep their level; short-history case: ratio alone) |
| F4 | give RED when this line and the line before of the same file are both under 0.50 of this line's usual; the normal low plays no part in RED; the line before = the file's newest earlier line in the window, whatever it holds (ruling 3, 3) | T2 test (main 02:17:43Z AMBER, 02:18:43Z RED; a no-share line breaks a RED run) |
| F5 | write level = worst of lag/age and fill, why + "; fill N of M = x of usual y" | T2 test on the line text |
| F6 | keep lines with no cells count out of the usual, the normal low and the fill judgement; such a line still counts as "the line before" and, having no share, breaks a RED run (ruling 3, 3) | T2 test |
| F7 | replay a stored day to an out tsv, never writing OUT | T2 test_real_* on FAST_20261215.tsv |
| F8 | keep every V1_2_5 behaviour (lag, age, binary sidecars, alerts, notification, restart request) | the V1_2_5 tests |
| F9 | refuse a bad FILL_* setting with exit 2 before any line is written | T2 test |
### 3.2 Non-functional
| id | need | target | measured by |
|---|---|---|---|
| N1 | speed | one live run at most 1 s more than V1_2_5's (reads about 4 x 1,440 lines per day file, two files) | T3 timing, V1 |
| N2 | memory peak | under 50 MB (two day files of about 2 MB each held as parsed tuples) | V1 |
| N3 | disk written per run | the same as V1_2_5: one line per live file (about 300 bytes each) | the FAST file |
| N4 | cores | 1 | the code: no workers |
| N5 | same output every time | replay is byte-identical on a re-run | T2 re-run test |
| N6 | availability | a fill fault never stops the lag/age line (see 6.5) | T2 test |
| N7 | words | GREEN/AMBER/RED only, the same words V1_2_5 writes | T2 |
### 3.3 Constraints
Mac mini, Python 3 at testlab/.venv in the lab and the live env in service; numpy already imported by V1_2_5. Live path first: the check must stay under its current time per run and makes no restart of its own (ASK Rules that apply).
### 3.4 Owner laws that apply
Live feed and live layer first (ASK Rules that apply: "Live path first"); no live trading (ASK Accepted when: "no live trading"); the lab owner defines, the abilities implement (the owner, 8 Dec 2026 06:50Z).

## 4. Context
```
 live exports (sidecars, hour files)  -->  [ lw_fast_v4.py ]  -->  OUT/FAST_YYYYMMDD.tsv, STATE_FAST.json, ALERTS.tsv, board  -->  Scribe, screens watch, Tidy, lab owner
                       OUT/FAST_<day-1>.tsv + OUT/FAST_<day>.tsv  --^ (its own earlier lines: the history)
```
| neighbour | direction | what passes | contract | owner seat |
|---|---|---|---|---|
| live exports | in | as_of, known_at, cells | as V1_2_5 lw_fast_v3.py (unchanged) | Scribe |
| OUT/FAST_YYYYMMDD.tsv | in and out | one line per live file per minute | line form below (5.1) | Scribe |
| ALERTS.tsv, board, STATE_FAST.json | out | alerts on the new level | as V1_2_5 | Scribe |

## 5. Data
### 5.1 Inputs
| input | setting key | path | format | size | checked how | rebuild if missing |
|---|---|---|---|---|---|---|
| live exports | FAST (name, root, codes, lag amber, lag red) | as V1_2_5 | as V1_2_5 | as V1_2_5 | as V1_2_5 (RED "no export file") | none: live |
| FAST history | OUT | OUT/FAST_YYYYMMDD.tsv for each UTC day the window touches | text lines, tab | about 1.6 MB a day (4 files x 1,440 lines) | a missing day file = no history from it (short history, fixed 1.0) | none: the check writes it |
| settings | the env file argument | as V1_2_5 plus FILL_AMBER, FILL_RED, FILL_WINDOW_H, FILL_MIN_LINES, FILL_LOW_PCT (ruling 3) | key=value | under 1 KB | 6.5 | none |

A FAST line as stored (real row, FAST_20261215.tsv line 546):
```
2026-12-15T02:17:43Z	GREEN fast live_inputs_main: newest as_of 02:17:00Z: age 43 s, lag p50 2.4 s max 2.4 s, cells 0 of 170 (lag AMBER over 30 s, RED over 120 s; age + 60 s; binary) ${HOME_DIR}/volat_store/livelayer_shadow/export_inputs/day=20261215/export_02.r20261212T173151_71536.last.json
```
Field 1: time of the check, text YYYY-MM-DDTHH:MM:SSZ, UTC. Field 2: level padded to 5 ('%-5s'), the word fast, the live file name before ": ", the why text, a space and the path. N and M: the integers of the first "cells N of M" in field 2. A line without it (e.g. "RED   fast x: no export file this hour or the last /path") has no share.
### 5.2 Outputs
| output | where | format | fields | who reads it |
|---|---|---|---|---|
| FAST lines | OUT/FAST_YYYYMMDD.tsv (appended, as V1_2_5) | text, tab | time, then "level fast name: why path"; the why text (before the path, which stays last) ends "; fill N of M = x of usual y" or "; fill N of M = x of usual 1.000 (fixed: K lines of history, under FILL_MIN_LINES)" or "... of usual 1.000 (fixed: usual 0)" | Scribe, screens, Tidy, lab owner |
| STATE_FAST.json, ALERTS.tsv, board, notification, RESTART_REQUEST | OUT (as V1_2_5) | as V1_2_5 | as V1_2_5, on the new level | as V1_2_5 |
| replay lines | the out tsv argument (refused if it exists) | the same line form | the stored time, the re-judged level and why | tests, V1, Scribe |
Text lines, not parquet: ASK Who uses it says the alarms read these same lines, so their form stays (B5 output_row).
### 5.3 Time
All times UTC. now = the run clock (time.time()); replay: now = each stored line's time. History = the file's own lines with time t, now - FILL_WINDOW_H h <= t < now, so the line being judged and anything after it are never in its usual (ruling 1 (b)): no lookahead. A time text is turned to epoch seconds by integer day arithmetic (no new import). The day files read are those of every UTC day from gmtime(now - window) to gmtime(now).
### 5.4 Empty values and refusals
| case | word shown / written | never |
|---|---|---|
| no "cells N of M" or M = 0 | no fill text, level as V1_2_5 | a share of 0 |
| fewer than 30 lines of history | "of usual 1.000 (fixed: K lines of history, under FILL_MIN_LINES)" | a median of a few lines |
| usual 0 | "of usual 1.000 (fixed: usual 0)", and the normal low is 1.0 too (ruling 3, 2: fail-safe, never "not judged") | a division by zero |
| fewer than 30 non-zero shares in the window | normal low 1.0: the ratio rule alone decides (ruling 3, 1) | a percentile of a few lines |
| a day file missing | fewer history lines, as above | an error stopping the check |

## 6. Design
### 6.1 Layers
All in src/lw_fast_v4.py (the one file of src/), names as in the code:
| layer | holds | input | output | contract |
|---|---|---|---|---|
| L1 settings | settings(p) (V1_2_5), setting_number(s, key), fill_settings(s); class Refused | settings file | dict of text; cfg dict amber, red, window_s, min_lines, low_pct | a bad FILL_* raises Refused: exit 2 before any line |
| L2 readers | V1_2_5, unchanged in behaviour: tail_rows, newest_file, sidecars, level_of, judge_bin (keeps only names ending '.last.json', ruling 5), judge_text, judge. New: days_from_civil(y, m, d), to_epoch(text), parse_fast_line(line), read_fast_lines(out_dir, day), days_between(start_s, end_s) | paths from L1 | parse_fast_line: (t, stamp, level, rest, name, n, m), n and m None without "cells N of M", None for a line that does not parse | read only |
| L3 compute | share_of(n, m), history_index(lines), window_of(index, name, t, window_s), usual_fill(win, min_lines), normal_low(srt, usual_zero, low_pct, min_lines), fill_level(share, prev, usual, low, amber, red), worst(a, b), judge_fill(index, name, t, n, m, cfg) | L2 values | usual, ratio, level word, the "; fill ..." text | one definition each (6.3) |
| L4 writers | notify(s, a), load_state(out_dir), write_json(path, obj) (V1_2_5); live(argv): the V1_2_5 run plus fill, appends FAST, writes STATE_FAST.json, RESTART_REQUEST_<name>.json, ALERTS.tsv, BOARD; day_start(day), replay_line(p, index, cfg), replay(argv): writes only the out tsv, opened with mode 'x' | L3 | lines | append only; replay refuses an existing out file |
| L5 entry | main(argv): '--replay' first, else live; catches Refused | argv | exit 0 / 2 (other faults: a traceback, exit 1, 6.5) | refuses before output |
### 6.2 Components
```
lw_fast_v4.py
  main(argv) --live--> live: settings, fill_settings --> read_fast_lines for days_between(now - window, now) --> history_index
             --> per FAST item: judge (V1_2_5) --> judge_fill (window_of, usual_fill, normal_low, fill_level) --> worst
             --> load_state / write_json STATE_FAST.json, RESTART_REQUEST_<name>.json --> append FAST_<today>.tsv, ALERTS.tsv, BOARD, notify
             --replay--> replay: settings, fill_settings, day_start --> read_fast_lines for days_between(d0 - window, d0 - 1) + the day
             --> history_index --> replay_line for each stored line (judge_fill on the lines before it, by time) --> out tsv
```
### 6.3 The quantity register
| quantity | defined in | unit | inputs |
|---|---|---|---|
| share | share_of (N, M from parse_fast_line, or from judge's why in live) | share 0..1 | N, M of "cells N of M" (M > 0) |
| usual fill | usual_fill | share | shares of the window, FILL_MIN_LINES |
| ratio | judge_fill | share of usual | share / usual |
| normal low | normal_low | share | the non-zero shares of the same window sorted ascending (n of them), element floor(n * FILL_LOW_PCT / 100), 0-based; 1.0 when n < FILL_MIN_LINES or the usual is 0 (ruling 3, 1 and 2) |
| fill level | fill_level | word | AMBER: ratio < FILL_AMBER and share < normal low; RED: this ratio and the line before's share / this usual both < FILL_RED (normal low not used) |
| line level | worst | word | lag/age level, fill level |
### 6.4 Processes, threads and limits
One process, started once a minute by the LaunchAgent com.volat.live_watch_fast (unchanged), no threads; the osascript notification keeps its 10 s time-out (V1_2_5). Replay: one process, started by hand or a test.
### 6.5 Errors, refusals and exit codes
| situation | what the tool does | exit code / word | logged where |
|---|---|---|---|
| FILL_* present but not a number, FILL_RED > FILL_AMBER, a share outside (0, 1], FILL_WINDOW_H or FILL_MIN_LINES under 1, FILL_LOW_PCT under 0 or at or over 100 (its index floor(n * pct / 100) must fall inside the n shares) | refuses before any line, names the key | 2, stderr | the LaunchAgent log |
| live: not exactly one argument | refuses with the usage line | 2, stderr | the LaunchAgent log |
| replay: not three arguments, the settings file missing, no OUT in it, a day that is not a real YYYYMMDD date, the day's FAST file missing, the out file already there | refuses, names it ("refused: ..." on stderr) | 2, stderr | caller |
| replay: the out file's folder does not exist (found by the X1 trial, .keeper/x1_trial_20261215T042623Z.json) | not refused: open(out, 'x') raises, a Python traceback | 1, stderr | caller; make the folder first (14.3) |
| live: no OUT key in the settings, a FAST item without its five '|' parts, a lag setting that is not an integer | not refused (as V1_2_5): a Python traceback | 1, stderr | the LaunchAgent log |
| a FAST history file missing or unreadable, or a line that does not parse | that file gives no lines, that line is skipped; the check goes on | 0 | the why shows the fixed usual when history is short |
| done | lines written | 0 | FAST file |
### 6.6 Speed and memory design
The history files are read whole each run (about 1.6 MB a day file) and parsed once into tuples; the window is cut per file name; one numpy.median and one sort of the non-zero shares (for the normal low) per live file (about 1,440 values). No cache: the files grow by a few lines a minute. Measured at B7 against V1_2_5 on the stored files.
### 6.7 Same output every time
Replay goes through the stored lines in file order and writes the stored time stamps; no wall clock in its output; x and y formatted with fixed places (%.2f, %.3f).
### 6.8 Extension
A new live file is a new FAST item in the settings; it gets its own history by name. Thresholds and window are settings.

## 7. Interfaces
### 7.1 The one command
answers.toml command (B5), word for word:
python3 -B src/lw_fast_v4.py <settings env> (live, once a minute, as lw_fast_v3.py of LIVE_LIVE_WATCH_V1_2_5: the same settings file, plus FILL_AMBER, FILL_RED, FILL_WINDOW_H, FILL_MIN_LINES). Replay: python3 -B src/lw_fast_v4.py --replay <settings env> <day YYYYMMDD> <out tsv>: re-judges every stored line of OUT/FAST_<day>.tsv for fill (history from OUT/FAST_<day-1>.tsv and OUT/FAST_<day>.tsv by time stamp) and writes the re-judged lines to <out tsv>; the ask: "Replayed on FAST_20261215.tsv, the outage lines give AMBER then RED and every other line keeps its level".

Ruling 3 (testlab/rulings/live_watch_v1_2_6_3.md) adds one more key, FILL_LOW_PCT, read the same way as the other FILL_* keys (absent: 1); the command is unchanged.

| subcommand | does | arguments | writes | exit codes |
|---|---|---|---|---|
| (live) | judge every FAST item once | settings env | OUT files as V1_2_5 | 0 / 2 |
| --replay | re-judge a stored day for fill | settings env, day YYYYMMDD, out tsv (must not exist) | out tsv only | 0 / 2 |
### 7.2 Files and APIs other tools read
FAST lines: the V1_2_5 form, with the why text longer by "; fill ..." at its end; the level word in the same place. Readers that match "cells N of M" still find the first one. Announced by the CHANGELOG line of V1_2_6.
### 7.3 TOOL.json
N/A in the test lab: the release's TOOL.json is updated by the release seat; the commands are those of 7.1.

## 8. Implementation
### 8.1 Language, runtime and packages
| item | version | pinned where | licence |
|---|---|---|---|
| Python | 3 (testlab/.venv; live: the release's python) | settings | PSF |
| numpy | 2.4.6 (testlab/k libs, B3) | already used by V1_2_5 | BSD |
| standard library | glob, json, os, re, subprocess, sys, time (B4 list) | - | PSF |
### 8.2 Code rules
docs/CODING.md, pyright clean, run with -B, no machine path in code (OUT and every root from settings), functions small with docstrings.
### 8.3 Shared code and copies
| copy in the home | source | role | sha16 | patched |
|---|---|---|---|---|
| src/lw_fast_v4.py | ${HOME_DIR}/volat_release/Live/live_watch/LIVE_LIVE_WATCH_V1_2_5/code/lw_fast_v3.py | base, copied whole, fill added | not written down at B7 (missed); the B8 hook refuses a hash command, so the release seat takes it from the released V1_2_5 file, which never changes | yes: the fill judgement, the replay entry, ruling 5's two shape changes (load_state names 'STATE_FAST.json', judge_bin keeps only '.last.json') |

## 9. Where everything is placed
### 9.1 The home (testlab/tools/live_watch_v1_2_6)
```
live_watch_v1_2_6/
  ASK.md SCOPE.md ARCHITECTURE.md answers.toml decisions.toml
  src/lw_fast_v4.py        the code (B7), the one file of src/
  tests/                   tester2's tests (test_fill_planted.py, test_fill_real.py, test_extra_t3_direct.py, lw_world.py, lw_recount.py)
  judge/recount_real.py    tester2's V1 judge (answers.toml real_first, real_second)
  .keeper/                 the keeper's receipts (t3_outside.json, v1_run.json, x1_trial_20261215T042623Z.json, state.json)
```
### 9.2 Outside the home
| what | where |
|---|---|
| FAST lines, STATE_FAST.json, ALERTS.tsv | OUT of the settings (${HOME_DIR}/volat_store/live_watch) |
| caches | none |
| live service | LaunchAgent com.volat.live_watch_fast, repointed at release |
| replay output | the out tsv argument |

## 10. Settings
| key | meaning | example | required |
|---|---|---|---|
| OUT, FAST, NOTIFY, BOARD, RESTART_AFTER | as V1_2_5 | as V1_2_5 | as V1_2_5 |
| FILL_AMBER | share of usual under which a line is AMBER | 0.90 | no (0.90) |
| FILL_RED | share of usual under which two lines in a row are RED | 0.50 | no (0.50) |
| FILL_WINDOW_H | hours of history for the usual fill | 24 | no (24) |
| FILL_MIN_LINES | fewest lines with a share for a median usual, and fewest non-zero shares for a normal low | 30 | no (30) |
| FILL_LOW_PCT | percentile (nearest rank) of the window's non-zero shares taken as the file's normal low; AMBER needs the share under it too (ruling 3) | 1 | no (1) |
Read as text, nothing executed (V1_2_5 settings()).

## 11. Running it on the Mac
### 11.1 Runner job
N/A: a live check run by its LaunchAgent once a minute, not a runner job (V1_2_5).
### 11.2 Live services
com.volat.live_watch_fast (V1_2_5), switched in at the next restart with its own reason, or by Scribe's switch (ASK Accepted when). Way back: repoint to LIVE_LIVE_WATCH_V1_2_5.

## 12. Tests
### 12.1 Unit tests per layer
| layer | test file | planted data | checks | runs in |
|---|---|---|---|---|
| L1-L5 | tester2's tests/ (T2) | planted FAST lines in tmp, and the real stored day files | F1-F9 | testlab/k test |
### 12.2 Proof of meaning
Ruling 1 (a)'s figures, read by the lab owner from the stored files: usual 0.7857 (live_layer_export), 1.0000 (live_inputs_main), 0.8731 (live_inputs_coin), 0.9452 (live_inputs_ctxm) at 00:00:27Z; and ruling 3's replay: on 15 Dec no healthy line changes level; export AMBER at 02:15:41Z and RED from 02:16:42Z; live_inputs_main AMBER at 02:16:42Z and 02:17:43Z, RED at 02:18:43Z; on 14 Dec from 12:00Z no fill AMBER (ruling 4, testlab/rulings/live_watch_v1_2_6_4.md, which withdraws ruling 3's two 14 Dec export lines); coin never AMBER.
Proven at T3, receipt .keeper/t3_outside.json (04:20:48Z): test_real_15dec_outage_amber_then_red, test_real_14dec_afternoon_keeps_levels, test_real_recount_both_days, test_real_day_edge_first_line_uses_yesterday, test_real_replay_is_byte_identical all passed. Proven at V1, receipt .keeper/v1_run.json (04:24:57Z): real_first 1.0 and real_second 1.0 (every line of both halves at its expected level).
### 12.3 Guards
| guard | proves | how |
|---|---|---|
| paths | no machine path in code | keeper level 1 (R13) |
| type check | zero errors | pyright in testlab/k check |
| same output | replay re-run byte-identical | T2 |
| mutants | tests catch planted faults | keeper T3: 60 planted, 1 survived and named (lw_fast_v4.x_judge_bin__mutmut_25: which sidecar wins a tie at the same as_of_us, no tie rule; answers.toml survivor_reasons); proven at T3, receipt .keeper/t3_outside.json |
| lines run | every line of src/ run by a test | proven at T3: src/lw_fast_v4.py 352 statements, 100 %, receipt .keeper/t3_outside.json |
### 12.4 Change and refactor gate
ASK Accepted when: replayed on FAST_20261215.tsv, the outage lines (02:15-02:20Z) give AMBER then RED and every other line keeps its stored level and its why text up to "; fill" (ruling 3, 1).
### 12.5 Performance
Proven at T3, receipt .keeper/t3_outside.json: test_speed_live_run_within_one_second_of_v1_2_5 and test_speed_real_replay passed (125 tests in 12.1 s). Memory peak (N2) was not measured by any test.

## 13. Release and install
| step | command | where | proof |
|---|---|---|---|
| 1-7 | by the release seat after the lab's V1 and X1 | volat_release/Live/live_watch/LIVE_LIVE_WATCH_V1_2_6 | the keeper's receipts |
The test lab builds and tests; it does not release.

## 14. Operations
### 14.1 Watching it
The FAST lines themselves, ALERTS.tsv and the board (as V1_2_5).
### 14.2 Failure modes
| failure | how it is seen | what happens | what to do |
|---|---|---|---|
| a live file stops filling | AMBER, then RED on the second low line | ALERT after two RED minutes | Scribe looks at the service |
| history missing (new OUT) | "(fixed: K lines of history ...)" | fixed 1.0 for up to 30 minutes | nothing: it fills itself |
| bad FILL_* setting | exit 2, no line | the minute is missing in FAST | fix the settings |
### 14.3 Runbook
Live: as V1_2_5. Replay: python3 -B src/lw_fast_v4.py --replay SETTINGS.env 20261215 /tmp/replay.tsv. The out file must not exist and its folder must exist (a missing folder is a traceback, exit 1; 6.5). Rollback: repoint the LaunchAgent to V1_2_5.

## 15. Safety
Read-only on the live exports; writes only OUT files it wrote before (append) and the replay file; never deletes; no live trading; no restart of its own.

## 16. Documents of the tool
| file | holds |
|---|---|
| ASK.md | the request and the design (TESTLAB) |
| SCOPE.md | what it is and is not (B1) |
| ARCHITECTURE.md | this file |
| answers.toml | the contract (B5) |
| decisions.toml | every meaning with its source |

## 17. Decisions
| id | decision | options considered | why this one | consequence | owner ruling / date |
|---|---|---|---|---|---|
| D1 | usual = median share of the file's own last 24 h, both day files, judged line out | today only / with the judged line / fixed 90 % | ruling 1 (b): a few lines after 00:00Z would give false AMBERs; a fixed 90 % makes coin AMBER all day (ASK example 2) | reads two day files a run | ruling: testlab/rulings/live_watch_v1_2_6_1.md, 03:14Z 15 Dec |
| D2 | under 30 lines: usual 1.0 | median of few lines | DESIGN step 4, ruling 1 | after a new OUT, 30 minutes of fixed usual | ruling 1 |
| D3 | RED: this and the line before both under 0.50 of this line's usual; the line before = the file's newest earlier line in [now - 24 h, now), whatever it holds; a no-share line breaks the run; none in the window: no RED; the normal low plays no part | each against its own usual; skip no-share lines | ASK: "two lines in a row are under 50 % of it" (one usual, read as written); skipping would join lines not in a row | replay needs no stored usual | ruling: testlab/rulings/live_watch_v1_2_6_3.md (3) |
| D4 | strictly under for both bars | at or under | ASK: "under 90 %", "under 50 %" | 85 of 170 (0.50) is AMBER, not RED-low | the owner |
| D5 | no share: no fill judgement | count as 0 | B5 input answer: left out of history; such lines are RED by V1_2_5 already | no double reason | the owner |
| D6 | usual 0: fixed 1.0, written "(fixed: usual 0)", and the normal low is 1.0 too | divide by zero, "not judged" | the fixed fallback of ruling 1; an alarm's fail-safe: "not judged" would turn a 12 h+ outage GREEN | an always-empty file shows AMBER | ruling: testlab/rulings/live_watch_v1_2_6_3.md (2) |
| D7 | absent FILL_* keys take the ask's values (FILL_LOW_PCT: 1) | refuse | the V1_2_5 settings file runs unchanged at switch-in | no settings edit needed | ruling 1, ruling 3 |
| D8 | AMBER needs ratio < 0.90 AND share under the normal low (1st percentile, nearest rank, of the window's non-zero shares; 1.0 under 30 of them) | plain median (50 healthy export AMBERs a day); per-M usual (289 over two days); hand-set per-file FILL_AMBER; 5th percentile (22 false AMBERs in 15.5 h) | ASK Accepted when "every other line keeps its level" and example 2's refusal of a yardstick that marks a healthy file AMBER; zero shares left out so an outage does not silence AMBER for 24 h | coin, main, ctxm behave as the ASK says word for word; export gets a wider band | ruling: testlab/rulings/live_watch_v1_2_6_3.md (1) |
All with their source in decisions.toml.

## 18. Words used
| word | means |
|---|---|
| live file | one item of the FAST settings list (e.g. live_inputs_main) |
| line | one FAST line: one live file at one check time |
| share | N / M of "cells N of M" on a line (M > 0) |
| usual fill | median share of the file's own lines in the window before the line |
| ratio | share / usual fill |
| window | [now - FILL_WINDOW_H h, now), UTC |
| normal low | 1st percentile (FILL_LOW_PCT), nearest rank, of the file's non-zero shares in the window; 1.0 with fewer than 30 of them or a usual of 0 (ruling 3) |
| the line before | the newest earlier line of the same file in the window, whatever it holds; with no share it breaks a RED run (ruling 3) |

## 19. Risks, open questions, what to revisit
| item | kind | when it is decided | who |
|---|---|---|---|
| a long outage (over 12 h) pulls the median down and later low lines look usual | risk | after a month of lines | Scribe |
| live_layer_export's M switches 50/84/134 and its healthy share swings (0.57-0.90); handled by the normal low (ruling 3, D8); on 14 Dec from 12:00Z no fill AMBER (ruling 4); 4 export AMBERs before 12:00Z on 14 Dec (03:43:27Z, 04:29:51Z, 05:50:31Z, 06:45:00Z, tester2's count in ruling 4) fall in no V1 half | revisit | after a month of live lines | Scribe |
| reading two day files each minute adds time to the live run | risk, closed | proven at T3 within V1_2_5 + 1 s, receipt .keeper/t3_outside.json | builder2 |
| replay into a folder that does not exist ends in a traceback (exit 1), not a refusal (X1 trial) | open: code change for a next edition | the lab owner | labowner |

## 20. Release checklist
- [x] Every section filled or N/A with its reason; every fact with its source (B8)
- [x] F1-F9 and N1, N3-N7 have tests that passed: proven at T3, receipt .keeper/t3_outside.json (125 passed); N2 (memory) not measured
- [x] Guards of 12.3 pass: ruff and pyright 0 errors at B7 (.keeper/state.json); mutants: 59 of 60 caught, 1 named (proven at T3, receipt .keeper/t3_outside.json)
- [x] Proof of meaning: the outage replay and both halves EQUAL: proven at V1, receipt .keeper/v1_run.json (1.0, 1.0)
- [x] Performance within section 3.2 (speed): proven at T3, receipt .keeper/t3_outside.json
- [ ] Tests from the install: check, units, one real run
- [ ] Docs of section 16 up to date in this edition
- [ ] 2 reviews answered point by point
- [ ] RUN_PROOF.md and BASELINE.tsv written by the release seat
