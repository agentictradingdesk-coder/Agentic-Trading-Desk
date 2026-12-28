# ARCHITECTURE: live_watch V1.1.3 (LIVE4 lane WATCH, 6-7 Nov 2026; status: V1.1.2 installed, current and run hourly by the LaunchAgent; V1.1.3 = deny-list keys and own outputs are not outside reads)

V1.1 = V1.0 plus the fixes of REVIEW_R1.md (05871d455c663e50): M1-M6 and A1-A12 (the fixes table: REVIEW_PACKAGE_V1_0.md).

Built to Templates/ARCHITECTURE_TEMPLATE_V1.md. Every fact names its source (a file, a job, an owner quote).

## 1. Identity
| field | value |
|---|---|
| tool | live_watch (volat_release/Live/live_watch) |
| version | V1.1.3 (CHANGELOG.md) |
| area | Live |
| owner seat | LIVE4 (lane WATCH builds; LIVE4 judges) |
| reviewers | one independent reviewer that did not build it, plus the REVIEW ASK line to STRATEGY and GPT (PLAN_LIVE_247_20261106 s6) |
| status | released: V1.1.1 (J20270273), V1.1.2 (J20270278, current; LaunchAgent J20270334); V1.1.3 by LIVE4's release job A and job B |
| asked by | ; 18:30Z band table rule; PLAN_LIVE_247_20261106 s5 row "watch (new)" |
| related | reads every live service (feed, live_layer, live_inputs, fdaoi, news_feed, news_class); its open-file reader moves to Live/live_kit lk_l5_guard (section 17 D2) |

## 2. Purpose and scope
### 2.1 The question it answers
Every hour, one line per finding: is every live service, running or not, still independent (it reads and writes only its own
release folder, a live store and the system), is each tool's newest output fresh, are the band values the only stale values, is the
live layer's band table day on time, and did a service restart.
### 2.1b What is judged, exactly (review R1 M6)
| service state | judged every run | not judged |
|---|---|---|
| running (a pid) | launchd arguments, working directory, stdout and stderr paths, program, plist environment; the process command line (ps -ww); the process environment (ps -E, path values only); open files at that moment (lsof -b -w -Fn); every path written in a .json or .env settings file the arguments or command line name (one level: a settings file named inside a settings file is judged as a path, not opened; .tsv, .csv, .yaml settings are not opened) | files opened and closed between two runs; child processes (seal, checkpoint children) |
| not running (periodic) | the same launchd facts and named settings files | open files and process environment (NOTE NOT_MEASURED) |
| every path | as written (made absolute against the process working directory, or the settings file's folder for a settings value; '~/' expanded; os.path.normpath; the FIRMLINK prefix taken off) and as real (os.path.realpath of the text as written, before normalising: links followed component by component, a file not yet created judged by its existing parent's real path; R2-A2); RED when either form is outside | |
| URLs and flags | the path of a file: URL (file:///a, file://host/a) and of scheme:////a or scheme:///a (sqlite, duckdb), also inside a list value beside other paths (R2-A1, R3-A1); the text glued to a one-letter flag, as written (-I/a, -L~/x, -Ifoo/usr/lib relative under the working directory; R3-A2) | network URLs (scheme://host/...: http, https, ws, postgres, ...); '-1/2', '-W' |
| environment values | every value, plist and process, PATH entries one by one, TMPDIR included | ENV_NOTE values (HOME, SSH_AUTH_SOCK of all, FEED_DISKS of feed health): listed in a NOTE line, not judged |
| deny lists and own outputs (V1.1.3) | a path a service opens, always; a lane's own output folder (OWN_OUTPUTS) is GREEN for the labels of its pattern only, that folder and what is inside it only (D15) | the paths under a DENY_KEYS key of that tool (live_layer outside_roots: the folders it refuses at start): counted in the SAID NOTE line, not judged (D14) |
### 2.2 What it does NOT do
| expected | done by |
|---|---|
| prove a tool never reads outside, between two runs | the smoke with every outside folder unreadable (sandbox-exec, LESSONS_LIVE4_V1 lesson 11), before each release |
| report its own absence | the LaunchAgent's own launchd state and LIVE4's check: no HISTORY line for 75 min = the watch is down (section 14.1) |
| judge values | each tool's units and `equal` |
| watch stream health | feed health (com.volat.feed_health_*) |
| restart or fix anything | nobody automatically; LIVE4 on the owner's word (PROTOCOL_LIVE_V1 s3) |
### 2.3 Users
| user | how | reads |
|---|---|---|
| LIVE4 | the hourly LaunchAgent run (s11.2) | REPORT.txt; a board line per RED/AMBER |
| the owner | the board line | the verdict line and the RED lines |
| reviewers | RAW/ of a run, `run --from-dir` | FINDINGS.tsv |
### 2.4 Done means
One run under the RUN_BUDGET_S (60 s) and 100 MB on the Mac (V1.0 measured 0.27 s, 27.9 MB; V1.1: REVIEW_PACKAGE); every service of
SERVICES judged, running or not (section 2.1b); every RED path listed with its source; exit 0/1/2 = GREEN/AMBER/RED; the same report
from the same RAW.txt (`run --from-dir`, with its own --out and --state).

## 3. Requirements
### 3.1 Functional
| id | the tool must | test |
|---|---|---|
| F1 | find every live launchd service from `launchctl list` (gui) and /Library/LaunchDaemons + `launchctl print system/` (FEED-A) by the SERVICES patterns; a pattern with no loaded label is RED NOT LOADED | TestL5Runs.test_not_loaded_red_and_refused_settings, mutant 31 |
| F2 | judge every path of section 2.1b, running or not, each as written and as real | TestL5Runs.test_whole_run_on_planted_machine_and_restart, TestR1Paths; mutants (tests/run_mutants_v1.py, R1 rows) |
| F3 | class a path GREEN only when inside its own release folder (RELEASE_RE name holding a RELEASE_*.json), its tool's own settings folders (launchd/, rendered/), a named live store or the system; NOTE in a shared temp folder; else RED with the reason | TestL3Classify, TestR1Paths |
| F3b | the stale rule: in the last STALE_WINDOW_S of each STALE export, a code that is not a BAND_CODES code with a stale VALUE (a stale row whose value is a number) is AMBER (codes named); band codes NOTE; stale rows without a value (empty rows the producers mark stale: THIN_FEED, TRADES_HOLE) NOTE by code and reason (LIVE4 20:1xZ) | TestR1Stale, TestL5Runs |
| F4 | freshness of each FRESH source: newest export row known_at (tsv_dir), a file's mtime, the last fdaoi TICK line, the end of the newest sealed hour; GREEN up to amber_s, AMBER up to red_s, else RED | TestL3Rules.test_freshness_bars, test_fdaoi_tick_gap_three_minutes, mutants 7-8, 23-24 |
| F5 | the band table rule (LIVE4 R1 decision): band_table_day (the data day the table was built) T-1 GREEN; T-2 GREEN only before 03:00Z, RED from 03:00Z; older or today RED; no table day: NOTE NOT YET MEASURED; a STATUS line older than BAND_STATUS_MAX_S AMBER | TestL3Rules.test_band_rule_0300z, test_band_rule_not_measured_no_status_and_old_status |
| F6 | restarts: pid and launchd runs against the previous run (its own STATE file); no pid for a KeepAlive service RED; a last exit other than 0 AMBER when first seen | TestL3Rules.test_restart, TestL5Runs (second run), mutants 14-16 |
| F7 | exit 0 GREEN, 1 AMBER, 2 RED; 3 when the watch fails; refused settings exit 2 with REFUSED; a replay without its own --out and --state refused | TestL3Rules.test_loaded_and_exit_code, TestL5Runs, TestR1Branches |
| F9 | a run budget (RUN_BUDGET_S): commands get at most what is left; services not reached are named (AMBER WATCH_SLOW) | TestR1Branches.test_run_budget, test_command_timeout_and_spent_budget |
| F10 | labels with WATCH_PREFIX matching no SERVICES pattern: NOTE; a release other than the tool's current: NOTE | TestR1Paths.test_env_noted_release_note_unwatched |
| F8 | read only: no write outside OUT and STATE; no command other than launchctl list/print, ps, lsof | code review (lw_l2_readers.LiveSource is the only caller of subprocess) |
### 3.2 Non-functional
| id | need | target | measured by |
|---|---|---|---|
| N1 | speed | under RUN_BUDGET_S (60 s) a run | V1.0 J20270238: 0.27 s; V1.1 J20270258: 0.68 s real (0.60 s inside) |
| N2 | memory peak | under 100 MB | V1.0 J20270238: 27.9 MB; V1.1 J20270258: 59.7 MB max RSS (the stale window) |
| N3 | disk | OUT/latest replaced each run (about 1.5 MB); HISTORY one line a run (about 2 MB a year); changes/ only when the non-GREEN set changes | TestL4Report |
| N4 | cores | 1, standard library only, every command with a time limit (CMD_TIMEOUT_S) inside the run budget (RUN_BUDGET_S); lsof -b (no blocking stat on a sleeping drive; J20270246: the same names as plain lsof on all 12 pids) | code, J20270246 |
| N5 | same output | the same RAW gives the same findings (`--from-dir`, `--now`) | TestL5Runs |
| N6 | never disturbs a service | read-only commands; tails of files (256 KB), the stale window read backwards (at most 128 MB, about 10 MB today), never a whole export | code, lw_l2_readers.tail_lines, stale_counts |
### 3.3 Constraints
The Mac mini; runner queue Q_FAST (jobs under 2 declared minutes); Python 3.11 framework (tests also pass on 3.10). The live feed and
live layer come first: the watch reads tails only and runs at nice 0 for under a second.
### 3.4 Owner laws that apply
- Live 24/7, fully independent; history only to load state. D202611061410_b4e8: FULLY INDEPENDENT.
- (PROTOCOL_LIVE_V1 s11).
- One definition and one computation per quantity (22 Sep); nothing deleted; no machine path outside settings; no em dashes.

## 4. Context
```
 launchctl list / print, DAEMON_DIR ---------------\
 ps -ww -o command= / ps -E (env path values) ------+--> [ live_watch ] --> OUT/latest/ REPORT.txt FINDINGS.tsv RAW.txt
 lsof -b -w -n -P -p <pid> -Fn ---------------------+         |   ^        --> OUT/HISTORY_<YYYYMM>.tsv, OUT/changes/ (when changed)
 settings files named by arguments / command line --+         |   |        --> STATE (pids, runs, non-GREEN key)
 tails: exports (newest row, stale window), fdaoi logs, SEALED_<H>.ok, now.json, Live cache, shadow.out.log  +-- STATE of the last run
```
| neighbour | direction | what passes | contract | owner |
|---|---|---|---|---|
| launchd | in | labels, pid, runs, last exit, arguments, working directory, log paths, environment | `launchctl print` text (one-tab lines) | macOS |
| live layer | in | export_<HH>.tsv rows (newest known_at; stale bit per code), STATUS lines (band_table_day=YYYYMMDD from V1_4) | header code coin as_of_us known_at_us value stale side setting (contract_version 1) | LIVE4 |
| live_inputs | in | export_inputs, export_coin, export_ctxm, export_flush hourly files | the same 8 columns, no header line | LIVE4 |
| fdaoi | in | fdaoi_log_<HH>.tsv TICK lines | `<ISO>\tTICK\t...`, written only on second :00 | LIVE4 |
| feed | in | SEALED_<YYYYMMDDHH>.ok | feed/REGISTER.tsv F12 | LIVE4 |
| news_feed, news_class | in | health/now.json, state/now.json | mtime | LIVE4 |
| UI2 | in | ui2/cache_live/state.json | mtime (PROTOCOL_LIVE_V1 s7: under 3 min) | UI |
| LIVE4 board | out | one line per run with RED/AMBER | s11.2 | LIVE4 |

## 5. Data
### 5.1 Inputs
| input | setting key | path | checked how | if missing |
|---|---|---|---|---|
| the services | SERVICES | launchd | pattern match | RED NOT LOADED |
| the allowed roots | LIVE_AREA, OWN_SETTINGS_DIRS, ALLOW_LIVE, ALLOW_SYSTEM | settings only | L1 refuses relative roots | refused (exit 2) |
| freshness sources | FRESH | export folders, logs, sealed folder, now.json | tail read | RED NO_OUTPUT |
| band table day | BAND_LOG, BAND_RE | shadow.out.log, last STATUS line | regex with one group | AMBER NO_STATUS / NOTE NOT YET MEASURED |
| stale rows | STALE, STALE_WINDOW_S, BAND_CODES | export folders, read backwards | the export contract's stale column | NOTE NO_ROWS |
| previous run | STATE | json | json load | first run (no restart judged) / AMBER STATE_UNREADABLE |
### 5.2 Outputs
| output | where | format | fields | read by |
|---|---|---|---|---|
| REPORT.txt, FINDINGS.tsv, RAW.txt | OUT/latest/ (replaced each run) | text, tsv, sections | verdict line then one line per finding; FIELDS (7); the command outputs judged (process env: path pairs only) | LIVE4, the owner, a re-run |
| HISTORY_<YYYYMM>.tsv | OUT | tsv, appended | utc, verdict, counts, non-GREEN sha16, kept folder | LIVE4's hourly check |
| changes/live_watch_<stamp>/ | OUT | the three files | kept when the AMBER/RED set changed | reviewers |
| STATE | settings STATE | json | services {label: pid, runs, last_exit}, key | the next run |
### 5.3 Time
UTC throughout. 'now' is the run's clock (or `--now` for a re-run). Ages are now minus: the newest known_at_us of the newest export
file's last complete rows; a file's mtime; the last TICK line's ISO time; the end of the newest sealed hour (hour start + 3600 s). The
day folders read: today, then yesterday (lw_l3_rules.days_back). The STATUS line has no date: today's clock time, yesterday's when that
would be after now (status_s). No look-ahead question: the watch reads the past only.
### 5.4 Empty values and refusals
| case | written | never |
|---|---|---|
| no output file | RED NO_OUTPUT with the folder | a GREEN |
| an hourly export holding its header only (export_flush) | the file's mtime, note 'header only' | a missing row read as fresh |
| a path in a shared temp folder, an ENV_NOTE value | NOTE (said, not judged), one line per service | dropped silently |
| an export without a header line (live_inputs) | the contract's column 4 (known_at_us), note 'no header' | a guess of another column |
| no band table day in STATUS | NOTE NOT YET MEASURED | GREEN or RED |
| a periodic service not running now | NOTE (open files not measured this run) | a RED |

## 6. Design
### 6.1 Layers (calls go down only)
| layer | module | holds | input | output | contract (test) |
|---|---|---|---|---|---|
| L1 settings | code/lw_l1_settings.py | the one settings file, its loader and refusals | settings path | Settings | TestL1Settings |
| L2 readers | code/lw_l2_readers.py | parsers of launchctl list/print, ps, ps -E, lsof -Fn, command lines, settings files; path_forms (as written, as real); LiveSource (runs the commands within the budget), DirSource (a folder or RAW.txt); tails and the stale window of the live stores | text, folders | values with their source | TestL2Readers, TestR1Paths, TestR1Stale |
| L3 rules | code/lw_l3_rules.py | classify_path, independence (worst form), tool_release, release_note, unwatched, freshness, stale_rule, band_rule, restart, loaded, watch_slow, nongreen_key, exit_code; time helpers | values, now | findings | TestL3Classify, TestL3Rules, TestR1* |
| L4 report | code/lw_l4_report.py | OUT/latest, HISTORY, changes/, STATE (written whole, tmp + os.replace) | findings | files | TestL4Report |
| L5 entry | code/lw_l5_main.py | one run: services (running or not), freshness, stale, band, report; budget; exit code | arguments | exit 0-3 | TestL5Runs, TestR1Branches |
| command | live_watch.sh | check, units, run, read, submit | settings | | guard R5 |
### 6.2 Components
```
live_watch.sh run --> lw_l5_main.run --> L1.load
                                     --> L2.LiveSource (launchctl, ps, ps -E, lsof -b; budget) | L2.DirSource (--from-dir RAW.txt)
                                     --> per service: L2.parse_print, cmdline_paths, parse_environ, parse_lsof, settings_paths,
                                         path_forms --> L3.restart, L3.independence, L3.release_note; L3.unwatched
                                     --> per STALE: L2.stale_counts --> L3.stale_rule
                                     --> per FRESH: L2.newest_known_at | newest_tick | newest_sealed | file_mtime --> L3.freshness
                                     --> L2.last_status --> L3.band_rule
                                     --> L4.write_run, L4.write_state --> exit L3.exit_code
```
### 6.3 The quantity register
| quantity | defined in | unit |
|---|---|---|
| the class and level of a path | lw_l3_rules.classify_path | GREEN/RED + class |
| a service's release | lw_l3_rules.tool_release | release folder name |
| age of an output | lw_l3_rules.freshness (now - newest) | s |
| end of a sealed hour | lw_l3_rules.sealed_end_s | s |
| band table level | lw_l3_rules.band_rule | level |
| a path's forms | lw_l2_readers.path_forms | absolute paths |
| stale codes | lw_l3_rules.stale_rule (counts: lw_l2_readers.stale_counts) | rows |
| restart | lw_l3_rules.restart | level |
| run verdict | lw_l3_rules.exit_code | 0/1/2 |
### 6.4 Processes
One process, about 1 s. Each command has the CMD_TIMEOUT_S limit and never more than what is left of RUN_BUDGET_S; a command that fails,
times out or is not run (budget spent) reads as empty text and the finding says so (NO_LSOF, NOT LOADED, WATCH_SLOW naming the services
not judged). No thread, no child left behind.
### 6.5 Exit codes
| situation | exit | logged |
|---|---|---|
| GREEN (NOTE counts as GREEN) | 0 | REPORT.txt line 1 |
| AMBER | 1 | same |
| RED | 2 | same |
| settings refused | 2 | 'LIVE_WATCH REFUSED' |
| the watch failed (an exception) | 3 | 'LIVE_WATCH FAILED' with the traceback; never a silent GREEN |
### 6.6 Speed and memory
Tails only (64-256 KB a file); the stale window read backwards in 4 MB chunks until a row older than the window (60 s slack), at most
128 MB. lsof output of the biggest service (live_inputs_ctxm, 12k lines) parsed in memory: 26.8 MB peak (V1.0).
### 6.7 Same output every time
Findings in a fixed order (SERVICES order, labels sorted, FRESH order); the report groups by level. `--from-dir <RAW.txt> --now <utc>
--out <x> --state <y>` judges the same outputs again (realpath forms depend on the machine: a replay elsewhere sees the written forms).
### 6.8 Extension
A service, a store, a bar: one settings entry (REGISTER LW01-LW04). A new freshness kind: REGISTER LW05.

## 7. Interfaces
### 7.1 The one command
| subcommand | does | writes | exit |
|---|---|---|---|
| check | settings, commands, code fingerprints | nothing | 0/2/3 |
| units | unit tests, mutants, agent-file guard | OUT/live_watch_units_<stamp>/ | 0/2/3 |
| run | one watch run (`--from-dir` with its own --out and --state for a re-run) | OUT/latest/, OUT/HISTORY_<YYYYMM>.tsv, OUT/changes/, STATE | 0/1/2/3 |
| read | prints a REPORT.txt | nothing | 0/2 |
| submit | files `run` as a runner job | QUEUE/IN/<claim>_judge_LIVE4_live_watch_run.job.sh | 0/2 |
### 7.2 Files other tools read
REPORT.txt and FINDINGS.tsv (DATA_DICTIONARY.tsv). A column change is a new edition.
### 7.3 TOOL.json
Every subcommand, its arguments, writes and exit codes; kept equal to live_watch.sh by tests/test_register_v1.py (through
tests/test_register_lw_v1.py, which adds exit 1 to the allowed set for `run`'s AMBER: the only difference to the area guard).

## 8. Implementation
### 8.1 Runtime
Python 3.11 (/Library/Frameworks/Python.framework/Versions/3.11/bin/python3, settings PYTHON); standard library only.
### 8.2 Code rules
No machine path in code (all in settings/); run with -B; one function per rule; docstrings say inputs, outputs, refusals.
### 8.3 Shared code and copies
| copy in the home | source | role | sha16 |
|---|---|---|---|
| tests/test_register_v1.py | volat_release/Live/news_feed/LIVE_NEWS_FEED_V1_3_1/tests/test_register_v1.py | area agent-file guard, unchanged | VENDOR.tsv |
The open-file reader (lw_l2_readers.parse_lsof, LiveSource.lsof) is the watch's own in V1.0 and V1.1: Live/live_kit had no code when this lane
started (18:37Z); lk_l5_guard appeared at 18:49Z in the kit's dev home, not released. It MOVES TO THE KIT (section 17 D2, REGISTER LW09).

## 9. Where everything is placed
### 9.1 The home (dev tree: team/LIVE4/homes/live_watch)
```
live_watch/
  live_watch.sh                       the one command
  README.md SCOPE.md ARCHITECTURE.md CHANGELOG.md TOOL_CARD.md TOOL.json REGISTER.tsv DATA_DICTIONARY.tsv VENDOR.tsv
  REVIEW_PACKAGE_V1_0.md              the review package of V1.0 (not part of a release)
  settings/  SETTINGS_EXAMPLE.env SETTINGS_MAC_MINI.env
  code/      lw_l1_settings.py lw_l2_readers.py lw_l3_rules.py lw_l4_report.py lw_l5_main.py
  tests/     test_lw_v1.py run_mutants_v1.py test_register_v1.py (vendored) test_register_lw_v1.py fixtures/real_20270230/
  jobs/ receipts/ .twins/ .work_vm/   dev only: runner job texts, their receipts, twins, VM work folders (not released)
```
### 9.2 Outside the home
| what | where |
|---|---|
| latest, history, changes | OUT (Mac: ${HOME_DIR}/volat_store/live_watch, LIVE4 19:46Z 6 Nov) |
| state | STATE (Mac: ${HOME_DIR}/volat_store/live_watch/STATE_LIVE_WATCH.json) |
| runner jobs | QUEUE (Q_FAST) |

## 10. Settings
settings/SETTINGS_EXAMPLE.env documents every key: PYTHON OUT STATE QUEUE LIVE_AREA RELEASE_ROOT RELEASE_RE OWN_SETTINGS_DIRS ALLOW_LIVE
ALLOW_SYSTEM TEMP_ROOTS FIRMLINK NAMED_ROOTS ENV_NOTE WATCH_PREFIX DAEMON_DIR SERVICES FRESH STALE STALE_WINDOW_S BAND_CODES BAND_LOG BAND_RE
BAND_DUE_H BAND_STATUS_MAX_S CMD_TIMEOUT_S RUN_BUDGET_S DENY_KEYS OWN_OUTPUTS (V1.1.3). Unknown keys refused (the V1.0 keys ENV_IGNORE, BAND_AMBER_H, BAND_RED_H too);
read as text, nothing executed. THE ALLOWED ROOTS ARE IN THIS FILE ONLY (the code holds no machine path).
Mac values (settings/SETTINGS_MAC_MINI.env): live stores ${HOME_DIR}/volat_store/livelayer_shadow, lab_days_live, news_class_v1, and of
the recorder's FEED_ROOT folder _feed_ssd only its live subfolders feed_v2, feed_v2_health, feed_gate, feed_avail_logs (the lane's logs),
news_v1, news_class_v1 (R1 A2: the rest of _feed_ssd, old benches and leftovers, is RED FEED_SSD_OTHER); system /, the python framework,
/System, /usr, /bin, /sbin, /dev, /private/var/db, /private/etc, /etc, /Library/Preferences; temp (NOTE) /private/tmp, /tmp,
/private/var/folders, /var/folders; FIRMLINK /System/Volumes/Data; own settings folders launchd/ and rendered/; BAND_CODES empty (the
live layer exports no band row today; LIVE4 names them with the LL lane, V1_4); DENY_KEYS live_layer|outside_roots; OWN_OUTPUTS
com.volat.feed_avail_*|${DATA_DRIVE}/research/current/feed_avail|decision D-IN3 (Live/feed LIVE_FEED_V1_9 ARCHITECTURE 5.5).

## 11. Running it on the Mac
### 11.1 Runner job (today)
`bash live_watch.sh submit <settings> run <claim>` writes the job (header: QUEUE Q_FAST, declared minutes 2, WRITES_MB 5, MEM_MB 200,
CORES 1) and files it with cp + mv -n. J20270237, J20270238 (V1.0) and the V1.1 job of REVIEW_PACKAGE ran check, units and one run.
### 11.2 Every hour: the LaunchAgent (option B; installed by J20270334)
| option | how | for | against |
|---|---|---|---|
| A. a runner job that files its successor | the job runs `live_watch.sh run`, appends one board line (verdict + RED/AMBER count), then claims the next number and files the next job with a NOT-BEFORE stamp of the next HH:05Z (the runner's own pattern for live_inputs) | no launchd change; stops by not filing; same route as every LIVE4 job | the runner is a single point (if Q_FAST stalls the watch stalls; the board shows the gap); needs a not-before mechanism in the runner or one job a minute that exits at once (wasteful) |
| B. a LaunchAgent com.volat.live_watch | StartCalendarInterval Minute 5, ProgramArguments the RELEASED live_watch.sh run with the Mac settings, runs from its release folder like every live service | exact hour, independent of the runner, watched by itself (its own label in SERVICES, periodic) | a new launchd service: installed by a job B with its way back, on the owner's word (PROTOCOL_LIVE_V1 s3) |
Chosen: B. The plist (Live/live_watch/launchd/com.volat.live_watch.plist) names the EXACT release folder, never current: a new edition
is switched by a job B (bootout, the plist written with plistlib from the installed one with the new folder, bootstrap, kickstart, the
first report checked; way back = the old plist, kept beside it). A (one job by hand) stays possible.
The watch cannot report its own absence (R1 A12). Outside check: (1) the LaunchAgent is itself in SERVICES (periodic: its last exit is
judged by the next run); (2) LIVE4's own 10-minute board check reads OUT/HISTORY_<YYYYMM>.tsv and posts 'live_watch silent' when its
last line is older than 75 min (or the board keeper does, when LIVE4 is away).

## 12. Tests
### 12.1 Unit tests (tests/test_lw_v1.py, 65 tests with R2, R3, the release scope and V1.1.3, about 2 s)
| layer | class | planted data | checks |
|---|---|---|---|
| L1 | TestL1Settings | settings files | every refusal (old V1.0 keys too), the Mac file loads, label patterns |
| L2 | TestL2Readers | real J20270230 outputs; planted exports, fdaoi logs, sealed folders, logs | parsers, tails, newest values |
| L3 | TestL3Classify, TestL3Rules | paths, ages, STATUS lines | every path class (live subfolders of _feed_ssd, temp NOTE), bars at their edges, the band rule at 02:59:59 and 03:00:00Z, an old STATUS line, restarts |
| L4 | TestL4Report | findings | latest replaced, HISTORY appended, changes kept only when the non-GREEN set changes, RAW.txt round trip, state |
| L5 | TestL5Runs | a planted Mac: '..', a link out of a live store, the firmlink prefix, a relative settings value and command-line piece, a URL, a wrapper plist through current and the settings file it names, a periodic service's plist (research --out, judge TMPDIR), plist and process env (PATH with a dev bin, HOME NOTE, FEED_DISKS NOTE for one label), stale rows outside and inside the band codes, an unwatched label, a release other than current | the whole report; second, third and fourth runs: RESTARTED, kept, not kept |
| V1.1.3 | TestV113FalseRed | the real settings_shadow.json of 7 Nov (tests/fixtures/real_20261107), the Mac settings, a planted Mac with a deny list in two tools and the gate's own --out | 11 deny entries not judged and 0 RED left in the real file; a real open under a deny root and the same key of another tool stay RED; own output for that lane and folder only; the outside counts drop by exactly 3 and 1; bad entries refused |
| R1 | TestR1Paths, TestR1Stale, TestR1Branches | the review's 6 rows with the Mac settings; links; backwards reading; NO_LSOF, SETTINGS_UNREADABLE, STATE_UNREADABLE, a command timeout, a spent budget, the replay guard | |
Tests first: the 54 tests of V1.1 run on the pre-R1 code: 23 fail (receipts/r1_tests_first/NEW_TESTS_ON_PRE_R1_CODE.txt).
### 12.2 Proof of meaning
The real run J20270237 names the outside reads PLAN_LIVE_247_20261106 F1 found by reading the settings (roster_csv in the dev tree,
a1_roster_dir in a WDBLACK work folder, the band root lab_days) plus ones the plan did not list (section 19).
### 12.3 Guards
| guard | proves | how |
|---|---|---|
| mutants | the tests catch planted faults | tests/run_mutants_v1.py: 79 of 79 killed (V1.1.3) |
| agent files | REGISTER, TOOL.json, TOOL_CARD, DATA_DICTIONARY true | tests/test_register_lw_v1.py: teeth 12 of 12 |
| read only | no write but OUT and STATE | code: lw_l4_report is the only writer; LiveSource the only command runner |
### 12.4 Change gate
A later edition runs the old and new code on the same RAW folder (`--from-dir`, `--now`): the findings equal or each difference named.

## 13. Release and install
The release is made in the dev home by `live_watch.sh release <settings> LIVE_LIVE_WATCH_V1_1_3` (units first; then bin/lw_release_v1.py:
the vendored home kit bin/home_v1.py, unchanged, with RELEASE_SCOPE = the tool's files only: the top files except REVIEW_*.md, and
code/, tests/, settings/, bin/; jobs/, receipts/, .twins/ and .work_vm/ are dev-only and never released).
Skill volat-release: release json, HELD install in ${HOME_DIR}/volat_release/Live/live_watch/LIVE_LIVE_WATCH_<edition>/, one job from the
install (check, units, one run), GitHub same bytes, then current, the INDEX (release_index_v1.py), filed by LIVE4 (job A). The
LaunchAgent is repointed to the new folder by job B (11.2).

## 14. Operations
### 14.1 Watching it
Each run's REPORT.txt line 1; HISTORY_<YYYYMM>.tsv a line per run; the LaunchAgent's logs in OUT/logs/.
### 14.2 Failure modes
| failure | seen as | what to do |
|---|---|---|
| a command missing | `check` COMMAND MISSING | fix PATH in the job or plist |
| lsof refused (a root process) | AMBER NO_LSOF | FEED-A runs as user today (J20270230: lsof of pid 77879 read 397 lines) |
| the state file broken | AMBER STATE_UNREADABLE | the next run writes a new one |
| the watch raises | exit 3, LIVE_WATCH FAILED + traceback | read the traceback; RAW/ holds the inputs |
### 14.3 Runbook
`bash live_watch.sh run settings/SETTINGS_MAC_MINI.env`; re-judge: `bash live_watch.sh run <settings> --from-dir <OUT>/latest/RAW.txt
--out <a scratch folder> --state <a scratch file> --now <utc>` (a replay is refused without its own --out and --state);
read: `bash live_watch.sh read <settings> <OUT>/latest`.

## 15. Safety
Read only: launchctl list/print, ps, lsof, file tails. Never a kill, a bootout, a write into a release or a store other than OUT and
STATE. Nothing deleted.

## 16. Documents
README.md, SCOPE.md, this file, CHANGELOG.md, TOOL_CARD.md, TOOL.json, REGISTER.tsv, DATA_DICTIONARY.tsv; REVIEW_PACKAGE_V1_0.md.

## 17. Decisions
| id | decision | options | why | consequence |
|---|---|---|---|---|
| D1 | read the settings files a command line names, and the plist environment, besides lsof | lsof only (task text) / lsof + command line + settings + env | the live layer's outside reads (rosters, lab_days) are opened at start or per day and closed: lsof alone showed the live layer GREEN (J20270230 replay) | the outside ROOTS a service is configured with are seen every hour; a read with no configured root is still only seen by the sandbox smoke |
| D2 | own open-file reader in V1.0, moving to Live/live_kit lk_l5_guard | vendor lk_l5_guard / own | lk_l5_guard did not exist at the lane start (18:37Z); it appeared 18:49Z, unreleased | one edition to adopt the kit's audit when released (REGISTER LW09); the kit's classes are coarser (OUTSIDE only): the move keeps this tool's named reasons |
| D3 | a tool's own launchd/ and rendered/ folders are allowed (GREEN OWN_SETTINGS) | RED (not in the release folder) / allowed | they hold the plist's settings, written by the tool's own install (PROTOCOL_LIVE_V1 s11); every service has one | what those settings NAME is still judged (D1) |
| D4 | V1.0 ENV_IGNORE replaced (R1 M4): every environment value is judged (plist and process, PATH entry by entry, TMPDIR); ENV_NOTE labelpattern\|KEY values are SAID in a NOTE line (HOME, SSH_AUTH_SOCK of every service; FEED_DISKS of feed health only) | drop keys by name (V1.0) / judge all / say some | V1.0 hid feed_avail's TMPDIR in a judge work folder (R1 M4) | nothing is dropped; a NOTE line per service |
| D7 | each path judged as written and as real; the worst form counts (R1 M1) | text only (V1.0) | '..', a link, the /System/Volumes/Data prefix or a relative value made outside paths GREEN | a replay on another machine sees only written forms |
| D8 | a service without a pid is judged from its plist (R1 M3) | skip (V1.0) | feed_avail's plist writes into ${DATA_DRIVE}/research | its open files stay unmeasured (NOTE) |
| D9 | band_table_day = the data day the table was built; T-2 only before 03:00Z, then RED (LIVE4, R1 decision from and PLAN s1.4) | 3 h AMBER (V1.0) | 'stale at most until 03:00Z' | the LL lane prints band_table_day=YYYYMMDD in V1_4 |
| D10 | the stale rule counts stale values (stale rows with a number; empty stale rows said apart, LIVE4 20:1xZ) per code over the last 10 minutes (R1 M5) | newest row only (V1.0) | the owner: the band values are 'the only values stale' | about 10 MB read backwards each run |
| D11 | URLs: file: and scheme:/// paths judged, network URLs skipped, a URL read out of a list value before the list is cut (R3-A1); flag values judged as written (R2-A1, R3-A2) | skip every URL (V1.1 before R2) | a sqlite:////.../lab_days path gave no path at all | a token with '/' that is not a path (a date 2026/11/06) is judged as a relative path: fails closed (RED) |
| D12 | the real form from the text as written, always (R2-A2) | realpath of the normalised text, only when it exists | '<link>/..' and a new file under a link | one realpath per path (about 6000 for the biggest service) |
| D13 | release scope: the tool's files only, through the vendored kit (bin/lw_release_v1.py) | the kit alone (it would release jobs/, receipts/, .work_vm/) / move dev-only folders out (outside this lane's folder) | the dev-only folders stay where the lane may write | the kit's install and publish read the json as for any home |
| D5 | `run` exits 1 for AMBER | the area convention 0/2/3 / the watch spec 0/1/2 | the owner's spec for this tool; refused settings exit 2 and say REFUSED | the area guard is run through a wrapper that adds 1 (8.3) |
| D14 | a tool's deny-list key is said, not judged (V1.1.3; LIVE4 03:45Z 7 Nov) | judge every settings string (V1.1.2) / skip the key for all tools / DENY_KEYS tool\|key | live_layer's outside_roots is the list the layer refuses at start (ll_l1_inputs.py ROOT_KEYS, verdict): 11 false RED at 03:05Z | only that tool and key; the count stays visible in the SAID NOTE; a path the service opens is judged as always |
| D15 | a lane's own output folder outside the live stores is GREEN by label (V1.1.3) | add it to ALLOW_LIVE (every service) / OWN_OUTPUTS labelpattern\|folder\|decision | the feed availability lane's --out is its OWN store by decision D-IN3 (Live/feed LIVE_FEED_V1_9 ARCHITECTURE 5.5); ALLOW_LIVE would allow it for every service | another lane naming that folder is still RED; the parent folder is still RED |
| D6 | live_inputs exports without a header: column 4 by the export contract | the file's mtime / the contract column | the newest ROW age was asked; the files carry the live layer's 8 columns without their header | if live_inputs changes its columns, the note 'no header' and the age show it |

## 18. Words used
| word | means |
|---|---|
| live store | a folder only live tools write (ALLOW_LIVE) |
| own release folder | LIVE_AREA/<tool>/<RELEASE>, the folder of the service's main script |
| outside | any path a service reads or names that is not allowed |
| NOTE | said, not judged |

## 19. Risks and open questions
| item | kind | when | who |
|---|---|---|---|
| a file opened and closed between two runs is not seen | risk | always (lsof is a moment) | the sandbox smoke per release (LESSONS 11) |
| the feed (3 services) reads its roster from the dev tree (settings_prod.json roster_dir): not in the plan's list | finding | now | LIVE4 |
| news_class reads knowledge/roster in the dev tree (command line) | finding | now | LIVE4 |
| the live layer's band table day is not printed in STATUS (NOT YET MEASURED) | question | live_layer V1_4 | LL lane: print band_table_day=YYYYMMDD |
| children of a service (seal, checkpoint) are not audited, only the main pid | risk | V1.2 | lane WATCH |
| settings files are opened one level deep, .json and .env only (2.1b) | limit | V1.2 if a tool needs it | lane WATCH |
| which export codes are band values (BAND_CODES empty today) | question | live_layer V1_4 | LL lane with LIVE4 |
| where OUT and STATE live on the Mac | answered | LIVE4 19:46Z 6 Nov: ${HOME_DIR}/volat_store/live_watch | LIVE4 |

## 20. Release checklist
- [x] sections filled; facts with sources
- [x] every F requirement has a test that passed (V1.1: VM 54 tests; Mac job in REVIEW_PACKAGE_V1_0.md)
- [x] mutants all caught (V1.1.3: 79 of 79), agent-file guard 0 problems, teeth 12 of 12
- [x] real run measured (J20270237: 0.33 s, 26.8 MB)
- [ ] review answered
- [ ] HELD install, tests from the install, RUN_PROOF.md, GitHub
