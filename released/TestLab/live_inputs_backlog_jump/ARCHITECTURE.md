# ARCHITECTURE: live_inputs_backlog_jump V0.1 (BUILDER7, 12 Dec 2026; status: built, at B8; the live_inputs edition is not released)

## 1. Identity
| field | value |
|---|---|
| tool | live_inputs_backlog_jump (testlab/tools/live_inputs_backlog_jump) |
| version | V0.1, first edition; its functions go into the live_inputs edition after LIVE_LIVE_INPUTS_V0_14_15 |
| area | test lab; the edition is Live/live_inputs, released by Scribe |
| owner seat | BUILDER7 |
| reviewers | the tester and the judge, as the keeper's steps name them |
| status | built, at B8 (register). The live_inputs edition waits for its release gate (12.4) |
| asked by | scribe, ASK.md Requester |
| related | ll_inputs_run_v5.py, ll_selffill_v2.py, ll_warm_v1.py of V0_14_15; the receipt tool |

## 2. Purpose and scope
### 2.1 The question it answers
When live_inputs is behind by more than N minutes: which minute is ticked now, which are marked not built live, and may this minute still be published.
### 2.2 What it does NOT do
Fill skipped minutes (the nightly build). Restart or install anything (Scribe, by the release procedure). Change a released file. Change a minute's values.
### 2.3 Users and how they use it
| user | how | what they read |
|---|---|---|
| the runner of the next edition | calls the functions of 6.1 at its start and at each turn | their return values |
| live layer and the screens | read the files | SKIPPED files: "not built live" instead of a late minute |
| the tester, the judge | the one command on a recorded day | JUMP file, receipt |
### 2.4 Done means
Replay of main, 12 Dec 2026, 12:53 to 14:17, N = 2: 12:53 to 14:16 not_built_live, 14:17 the first built_live, delay about 39.8 s (ruling 2). For the edition, not for this tool (rulings 3 and 4): on a stopped copy of the state folder the first 30 minutes published after a jump equal those of V0_14_15 on the same rows. That is the release gate, not run yet.

## 3. Requirements
### 3.1 Functional (tests are the tester's, T2)
| id | the tool must | test |
|---|---|---|
| F1 | keep the next minute due when behind by at most N x 60 s, exactly N x 60 s included | T2 |
| F2 | one microsecond more: pick the newest whole minute that has ended, skip every minute from the next due up to it | T2 |
| F3 | refuse to publish a minute later than N x 60 s, saying an old minute is never published as now | T2 |
| F4 | at a jump, take a minute only if its read pass started at or after its end plus the runner's wait | T2 |
| F5 | at a start, next due = one minute after the later of newest published and newest skipped | T2 |
| F6 | write one SKIPPED row per skipped minute, never two for one minute | T2 |
| F7 | replay recorded turns and write one JUMP row per minute decided; print the count of minutes no turn reached | T2 |
| F8 | load a slot up to slot_max_age_s old, and name a stop short only up to short_stop_s | T2 |
| F9 | work over midnight | T2 |
| F10 | refuse a bad call before any output (6.5) | T2 |
### 3.2 Non-functional
| id | need | target | measured by |
|---|---|---|---|
| N1 | speed of one turn | under 1 ms added | T2 timing |
| N2 | WARM start on a slot 30 minutes old | first tick of the newest minute under 120 s, Mac fully loaded | the release gate (12.4), not measured yet |
| N3 | memory | one day of TICKS rows, a few columns | T2 |
| N4 | disk | SKIPPED only when minutes are skipped; replay: JUMP file and receipt in the out folder | T2 |
| N5 | same output | same input, same JUMP rows | T2 |
| N6 | availability | no new process; the rule never blocks the loop | the release gate (12.4) |
### 3.3 Constraints
Mac mini, testlab/.venv, pyarrow 25.0.0. Nothing is installed.
### 3.4 Owner laws that apply
Rules R3, R6, R7, R9, R12, R13, R15, R15b; lessons CL01 to CL05, L-013, L-014, L-028, L-029 (set at B2).

## 4. Context
```
recorded TICKS day --> [replay] --> JUMP file, receipt
                          |
                  [the rule functions]
                          |
runner of the next edition (start, each turn) --> export, TICKS (in time only)
                                              --> SKIPPED files --> live layer, screens
```
| neighbour | direction | what passes | contract | owner seat |
|---|---|---|---|---|
| ll_store_v2 files | in | TICKS parquet | answers.toml input | Scribe |
| ll_selffill_v2 | called | newest published minute, us | last_published(out, D) | Scribe |
| ll_warm_v1 | extended | start kind, slots | class Warm | Scribe |
| receipt tool | called as its own command | one-row draft | its DRAFT_SCHEMA | the lab |

## 5. Data
### 5.1 Inputs
| input | key | format | checked before start |
|---|---|---|---|
| recorded day | --ticks-day | sealed TICKS hour files, columns c0 to c4, all text | folder is day=YYYYMMDD and holds one sealed TICKS file or more |
| window | --from, --to | minute, UTC | a minute of that day, from not after to |
| settings | --settings | parquet, one row per process: process text, n_minutes, slot_max_age_s, short_stop_s int64, read_parts text | exactly one row for --process |
### 5.2 Outputs
| output | where | fields |
|---|---|---|
| JUMP file | the out folder, name JUMP_process_YYYYMMDD.parquet | minute text, status text, publish_delay_s float64 |
| SKIPPED file | beside the export hour file, name SKIPPED_HH.parquet, live runner only | minute text, status text, skipped_at_us int64, why text |
| receipt | the out folder | answers.toml receipt_fields, and pass_line and pass_line_utc, which the receipt tool asks for |
### 5.3 Time
All clocks are int64 microseconds since 1970 UTC. A minute is named by its END. Publish delay = publish time minus minute END. The minute 00:00 sits in the folder of the day it names, as the runner stores it. No research day and no market table is read.
### 5.4 Empty values and refusals
| case | written | never |
|---|---|---|
| a skipped minute | publish_delay_s null | zero |
| a minute no recorded turn reached | no row, counted on stdout | a guessed status |
| a C1_fine row (5 s tick) | left out of the turns | counted as a minute |
| a bad call | one REFUSED line on stderr | a partial output |

## 6. Design
### 6.1 Layers
| layer | holds | contract |
|---|---|---|
| L1 settings | read_settings | one row of the settings file; no value typed in code |
| L2 readers, replay | file_names, read_turns | TICKS to turns (publish time, minute, time the rows were all read), in order of publish time |
| L2 readers, live runner | day_names, newest_published, newest_skipped, read_skipped | the newest minute published and the newest one marked, yesterday or today |
| L3 rule, pure | pick_minute, may_publish, read_is_whole, first_due | integers in, no clock read, no I/O |
| L3 replay | replay, recount, off_row | replay uses the rule functions; recount is a separate minute-by-minute count that calls none of them |
| names and log lines | stamp, minute_text, minute_us, jump_line, late_line | minutes to text and back; the JUMP and LATE lines |
| L4 writers | write_whole, write_skipped | write to a temporary name, then rename; write_whole also writes the JUMP file |
| L4 receipt | ancestors, find_receipt_tool, run_receipt | the lab's receipt tool, found above the code or the working folder, run as its own command |
| L5 entry | parse_args, window, checked_day, read_bytes, sha16, refuse, main | refuses before any output |
| edition | WarmTwoLimits, depth_limit_s (ll_warm_v2.py); new_text, main (build_runner.py) | 6.2 |
### 6.2 Components
| file in src/ | holds |
|---|---|
| src/live_inputs_backlog_jump.py | L1 to L5, the one command |
| src/ll_warm_v2.py | WarmTwoLimits, a subclass of ll_warm_v1.Warm: loads a slot up to slot_max_age_s, names the stop with short_stop_s; a depth_limit_s function: the larger of DEPTH_S + short_stop_s and slot_max_age_s |
| src/build_runner.py | run as: build_runner.py RELEASED_RUNNER NEW_FILE. Writes the edition's main runner as a new file from the released ll_inputs_run_v5.py by eight exact replacements (CHANGES); each old text must be found exactly once, else it refuses (exit 2, nothing written); the released file is only read, and a file already there is never written over |

The eight changes to the runner, by their names in build_runner.py (line numbers are those of the released file):
| change | what the new text does |
|---|---|
| IMPORTS | adds ll_warm_v2 and live_inputs_backlog_jump |
| WARM (line 66) | reads the settings row; makes WarmTwoLimits. Without the settings file the runner stops at its start (ruling 3 point 6) |
| DEPTH_SLOT (line 757) | depth_limit_s |
| TICK, START (self-fill: lines 989 to 996) | the tick lines move into one function, tick_lines, so a skipped and a published minute go through the same text. The start takes first_due. mark_skipped writes the SKIPPED rows; feed_skipped ticks the skipped minutes |
| FINE_TICK | an old 5 s moment is not published either |
| TURN (lines 1021 to 1039) | read everything waiting, ask the rule, mark the skipped minutes, read again if the pass was not whole, feed the skipped minutes, ask again |
| PUBLISH (lines 1071 to 1076) | may_publish before the export and TICKS; a late minute is marked, logged LATE, and the rule is asked again |

How skipped minutes are fed (ruling 3, points 1 and 2): oldest first, each with its own day step and trim, from the minute after the last one in the state (after a COLD start: after the newest one the start read), the old day's before the new day's. No export, TICKS or C1_fine line is written for them. LASTU moves after each.
### 6.3 The quantity register
| quantity | defined in | unit | inputs |
|---|---|---|---|
| behind | pick_minute | us | now minus END of the next minute due |
| minute to tick, minutes skipped | pick_minute | us | next due, now, N |
| in time | may_publish | bool | now minus minute END at most N x 60 s |
| read is whole | read_is_whole | bool | read pass start at or after minute END plus wait |
| next due at a start | first_due | us | newest published, newest skipped |
| rows all read at | read_turns | us | c4 minus the sum of c3 of the parts not in read_parts |
| publish_delay_s | replay | s | c4 minus minute END |
### 6.4 Processes, threads and limits
The rule runs inside the runner's own loop: no new process or thread. The replay is one process; the receipt tool is its one child.
### 6.5 Errors, refusals and exit codes
| situation | does | exit |
|---|---|---|
| replay equals the recount | paths and the count of unreached minutes on stdout | 0 |
| replay differs from the recount | rows and a FAIL receipt written | 1 |
| no settings row, no sealed TICKS file, bad window, out folder inside the live store | one REFUSED line, nothing written | 2 |
| an argument missing or unknown | the usage text of argparse, nothing written | 2 |
| an output cannot be written, or the receipt tool fails | REFUSED, says which | 3 |
| live: SKIPPED cannot be written | one log line; the loop goes on and tries those rows again at the next turn | none |
### 6.6 Speed and memory design
The rule is integer arithmetic on two numbers. The replay reads each TICKS file once, columns c0, c1, c3, c4 only. SKIPPED is written only at a jump or a refusal.
### 6.7 Same output every time
Turns sorted by publish time, then minute. JUMP rows sorted by minute. Fixed columns and types.
### 6.8 Extension
Another process: its settings row (n_minutes, limits, read_parts). Its runner calls the same functions.

## 7. Interfaces
### 7.1 The one command
The card's command, word for word from answers.toml:

testlab/.venv/bin/python -B testlab/tools/live_inputs_backlog_jump/src/live_inputs_backlog_jump.py --process <main, coin, ctxm or alarms> --ticks-day <absolute path of one day folder of that process export, day=YYYYMMDD> --from <first minute, UTC, YYYY-MM-DDTHH:MM> --to <last minute, same form> --settings <settings parquet> --out <folder>. It replays the recorded turns of the runner from --from to --to through the jump rule and writes which minutes the rule publishes and which it marks not_built_live. --from is the next minute due when the replay begins. The same file holds three functions the runner of the next edition, a new file made from ll_inputs_run_v5.py, also calls, so the replay and the live loop run one rule: (a) the rule, pure: next minute due, now, N -> minute to tick now, list of minutes skipped; (b) the publish check, asked once more just before publishing; (c) the writer of SKIPPED_<HH>.parquet. RULE: behind = now minus the END of the next minute due; more than N x 60 s: the newest whole minute that has ended is picked and every minute before it, from the next one due, is skipped; exactly N x 60 s is not behind. READ CONDITION, live runner, at a jump: it reads everything waiting (feed, hl, book, trades and liquidations, depth), asks the rule, and takes the picked minute only when the read pass that feeds it STARTED at or after that minute END plus the wait of the runner (its own wait_s argument); if not, it reads again and asks again. PUBLISH CHECK: now minus the minute END more than N x 60 s is refused, with a message saying that an old minute is never published as now (ask, Example 3); the minute is marked not_built_live, why = late at publish, it is written neither to the export nor to TICKS, and the rule is asked again. If no minute is ever in time, nothing is published and every minute is marked. The command never starts, stops or restarts a live job and never writes in the live store. A refused call exits 2 with one line on stderr and writes nothing: a process with no settings row, a day folder with no sealed TICKS file, a --from or --to that is no minute of that day or in the wrong order, an --out inside the live store

The runner also calls the read condition (read_is_whole), the start (first_due) and the readers of 6.1.
### 7.2 Files other tools read
SKIPPED (live layer, screens), JUMP and the receipt (tester, judge).
### 7.3 TOOL.json
N/A: the lab card holds the command.

## 8. Implementation
### 8.1 Language, runtime and packages
Python of testlab/.venv, pyarrow 25.0.0. Imports set at B4: os, time, pyarrow, pyarrow.parquet, ll_selffill_v2, ll_warm_v1; the code also uses the standard library's argparse, calendar, collections.abc, datetime, hashlib, re, subprocess, sys, tempfile and typing. ll_selffill_v2 is imported inside newest_published, so the replay runs without the edition's files.
### 8.2 Code rules
docs/CODING.md; every open in a with-statement; ParquetFile(...).read(columns=...); no coin name, date or machine path in code.
### 8.3 Shared code and copies
The shared base is empty. The edition's runner is made from the released one, never edited by hand. ll_warm_v1 and ll_selffill_v2 are used, not copied.

## 9. Where everything is placed
### 9.1 The home
testlab/tools/live_inputs_backlog_jump: ASK.md, SCOPE.md, ARCHITECTURE.md, answers.toml, decisions.toml, src/ (6.2), tests/, judge/recount_real.py (V1), receipts/.
### 9.2 Outside the home
The out folder the caller names. SKIPPED files only by the live runner, once Scribe has installed the edition.

## 10. Settings
The replay reads the file given with --settings. The edition's runner reads settings/data/JUMP_V1.parquet, which the TESTLAB seat makes (ruling 4); it is not made here.
| column | main | source |
|---|---|---|
| n_minutes | 2 | ruling 2 |
| slot_max_age_s | 7200 | ruling 2 |
| short_stop_s | 120 | ruling 2 |
| read_parts | feed,depth_feed | the parts ll_inputs_run_v5.py times around its reads (line 1076) |

## 11. Running it on the Mac
The replay is run by hand. The edition runs as the live_inputs services do today; its launch files carry ProcessType Interactive and LowPriorityIO false (ASK.md, Meanings decided). Release and restart are Scribe's.

## 12. Tests
### 12.1 Unit tests per layer
The rule on made-up clocks: behind by 0, 1, N, N+1 and 85 minutes, exactly N x 60 s, one microsecond more, over midnight.
### 12.2 Proof of meaning
| what | state |
|---|---|
| tests, line coverage, planted faults, speed of the rule | proven at T3, receipt receipts/receipts.parquet: every line of src/ run by a test; 60 faults planted, 59 caught, 1 named with its reason |
| choice of minutes, main, 12 Dec 2026, 12:53 to 14:17, N 2 | proven at V1, receipt receipts/REAL_FIRST.parquet: every check true |
| choice of minutes, main, 8 Dec 2026, 17:33 to 22:59, N 2 (ruling 5, in place of 3 Nov) | proven at V1, receipt receipts/REAL_SECOND.parquet: every check true |

V1 covers the choice of minutes from recorded times only. It does not cover the live delay and it does not cover the values: TICKS hold no second read pass (ruling 2 point 2, ruling 6). Both wait for the release gate (12.4).

Still open (ruling 6): the TESTLAB seat's comparison of 8 Dec, 17:33 to 18:15, with the lab owner's table of ruling 5. If one row differs, the tool goes back by a new ruling.
### 12.3 Guards
The live store is never written by the command; the released files keep their bytes.
### 12.4 Change gate
The release gate of the edition, run by the TESTLAB seat after B8 and before the release, on a stopped copy of the state folder (rulings 3 and 4). Not run yet; until it passes the edition is not released.
- D6: value, code, reason and flags of the first 30 minutes published after a jump equal those of V0_14_15 started from the same slot. One difference is allowed and listed: a 5 s or 30 s setting where the reference says BOOK_HOLE and the new edition has a value.
- N2: the WARM start under 120 s.
- It leaves D6.tsv and TIMES.tsv.
### 12.5 Performance
N1 by the speed tests of T3. N2 by the release gate, not measured yet.

## 13. Release and install
B8 registers the tool. The TESTLAB seat runs the release gate (12.4); Scribe reads its result, then releases the live_inputs edition by the release procedure and handles the restart of the live jobs.

## 14. Operations
### 14.1 Watching it
The runner's log line per jump: JUMP main: 12:53 to 13:55 not built live, newest minute ticked. One LATE line per minute refused at the publish check. The SKIPPED files.
### 14.2 Failure modes
Machine too slow for any minute to be in time: nothing published, every minute marked; the rule's right result (ruling 2).
### 14.3 Runbook
Many SKIPPED rows: look at the publish delay and the read times in the runner's log.

## 15. Safety
The command never starts or stops a live job and never writes in the live store. An old minute cannot reach the export or TICKS: may_publish stands before both.

## 16. Documents of the tool
ASK.md the ask, design and rulings; SCOPE.md scope; this file; answers.toml the contract; decisions.toml the decisions.

## 17. Decisions (each in decisions.toml)
Source of every row: ruling: testlab/rulings/live_inputs_backlog_jump_2.md
| id | what | value |
|---|---|---|
| D1 | N, the behind limit | 2 minutes for main, in the settings file; the examples of the request call the same rule with 3 |
| D2 | what behind by more than N minutes does | the newest whole minute that has ended is ticked, every minute between is skipped |
| D3 | how behind is measured | now minus the END of the next minute due; more than N x 60 s |
| D4 | what happens to a skipped minute | one not_built_live row, never published later as live; the nightly build has it |
| D5 | a tick more than N minutes late when it is about to be published | refused: marked not_built_live, not in the export nor TICKS, and the rule is asked again |
| D6 | the running state after a jump | the same as if the skipped minutes had been ticked: the first 30 published minutes equal those of V0_14_15 on the same rows |
| D7 | the oldest slot a WARM start may load after an unplanned stop | 7200 s, in the settings file, main slot and depth slot |
| D8 | the limit that names a stop short or unplanned | 120 s, in the settings file |
| D9 | when a minute may be picked at a jump | only when the read pass that feeds it started at or after its end plus the wait of the runner |
| D10 | the next minute due at a start | one minute after the later of the newest published and the newest skipped minute |

## 18. Words used
| word | means |
|---|---|
| minute | named by its END, UTC |
| turn | one pass of the runner's loop that ticks a minute |
| behind | now minus the END of the next minute due |
| jump | behind by more than N: the newest ended minute is picked, the others are skipped |
| read pass | one reading of everything waiting |
| wait | the runner's own argument: how long after a minute's end it starts to tick |
| slot | the saved state a WARM start loads |

## 19. Risks, open questions, what to revisit
| item | kind | when | who |
|---|---|---|---|
| Feeding only held tops, RETX minutes and the 5 s rows would have left holes in the state. Settled by ruling 3: every skipped minute goes through the runner's own tick lines. That the values then equal V0_14_15 (D6) is not shown yet | open | the release gate | TESTLAB seat |
| The WARM start may go over 120 s on a loaded Mac, as every skipped minute is ticked; then the case goes to the lab owner with the seconds per part (ruling 3 point 4) | open | the release gate | TESTLAB seat |
| The 8 Dec rows, 17:33 to 18:15, are not yet compared with the table of ruling 5 | open | after V1 | TESTLAB seat |
| D3 at a skipped minute can be a hole and D3.S17 has fewer points for 24 h, the same in both editions; skipped minutes are missing from the export files a later COLD start reads (ruling 3 point 3) | known limit | the edition's README | Scribe |
| The replay needs --from 12:53 for 12 Dec: main was already late at 12:50 to 12:52 (log lines 175508 to 175515), so a whole-day replay jumps earlier | known | T2 | tester |
| The clock of the gate: first tried without moving it, both editions started at the same moment on their own copies of one slot (ruling 4 point 3) | settled, not tried yet | the release gate | TESTLAB seat |
| Only main's runner is made here, as the request is for main; coin, ctxm and alarms can call the same functions, and their read_parts names are not looked up | open | next edition | Scribe |

## 20. Release checklist
N/A for the lab tool: the keeper's steps stand in for it. For the edition, Scribe's release procedure.
