# ARCHITECTURE: Live/feed V1.9 (LIVE4, 31 Oct 2026; V1.9 LIVE4_FEEDNEWS 6 Nov 2026; status: DRAFT)

Made from ARCHITECTURE_TEMPLATE_V1 (~/volat_release/Templates/ARCHITECTURE_TEMPLATE_V1.md 87a291abad6aca53). The feed home runs five
services; V1.3 was the first of their refactor editions: the GATEKEEPER's code moved out of the copied tree into this home's own code/,
by layer, with the same behaviour (12.4). V1.4 does the same for the HEALTH service (prefix hc_; the two feed-wide format libraries
fd_pulse and fd_recvp99). V1.5 does it for the AVAILABILITY LANE (prefix av_; its released seal twin stays an exact copy in
tree/team/FEED/release_v17_3_2, the recorders' format). V1.6 does it for FEED-HL, the Hyperliquid recorder (prefix hl_; the signed
recorder library feed_v2_* stays an exact copy in tree/team/FEED/code, shared with FEED-A), and makes it the pattern of an exchange
recorder (6.8; docs/DESIGN_feed_V1_6_hl.md). V1.7 does it for FEED-A, the Binance recorder (prefix fa_; the signed library and the
hourly seal child stay exact in tree/), and makes ONE STREAM REGISTRY, code/fa_l0_streams.py, that health, the gate and render read and
the signed library's copies are proven equal to (guard S10; docs/DESIGN_feed_V1_7_fa.md). Every service now runs from code/. Where a
section is about one service only, it says so.
V1.9 (6 Nov 2026; plan PLAN_LIVE_247_20261106; live_watch runs J20270238 and J20270258) removes every OUTSIDE input
of the five services: the coin roster becomes a release table (settings/data/roster), the gatekeeper stops reading the old recorder's
journal, the lane's TMPDIR leaves the WDBLACK work folder; the lane's output folder stays (decision D-IN3, 5.5). Every input by kind: 5.5.


V1.10.1 (27 Nov 2026): the gatekeeper writes the recorder's real reading to RECORDER_HEALTH.txt (OK/WARN) and RECORDER_STATE.txt always reads RUN while RESEARCH_ALWAYS_RUN exists (owner 16:26Z: the recorder never holds a job; only RAM guards do); gk_l0_base.RECORDER_HEALTH, gk_l5_tick.tick_v4 / read_health; change gate equality_gate_v1.py --declared-v1_10_1.
## 1. Identity
| field | value |
|---|---|
| tool | feed (volat_release/Live/feed; GitHub Trading/Live/feed) |
| version | V1.7 (CHANGELOG.md; V1.7 = V1.6 + FEED-A by layer and the stream registry, behaviour EQUAL) |
| area | Live |
| owner seat | LIVE4 |
| reviewers | UI and STRATEGY (REVIEW ASK on the board; a same-output edition is reviewed after the ship, rule book V19 0.19) |
| status | DRAFT; RELEASE_LIVE_FEED_V1_6.json after `feed.sh release` |
| asked by | |
| related | feed_refill (reads FEED_ROOT marks, waits on the gate), live_layer (reads FEED_ROOT), every seat's batch jobs (labcore gate_wait reads BACKFILL_GATE.txt), LIVE4's checks (RECORDER_STATE.txt) |

## 2. Purpose and scope
### 2.1 The question it answers
Is the market data being recorded now, and may batch jobs run without hurting it? The five services record Binance USD-M futures
(FEED-A) and Hyperliquid (FEED-HL) into FEED_ROOT, judge both recorders each minute (health), decide RUN or PAUSE for research jobs
(gatekeeper) and write availability side files for research (availability lane).
### 2.2 What it does NOT do
| expected | done by |
|---|---|
| refill holes from Binance's daily files | feed_refill (its own home) |
| the live minute values | live_layer (its own home) |
| copy sealed days to the archive disks | DSK's tools |
| install or restart a service | the release job for a no-sudo service, with its way back (rule book V19 0.20 (5)); the owner for the recorder (sudo) |
| stop or kill a job | nobody: jobs wait on the gate themselves (labcore gate_wait) |
### 2.3 Users and how they use it
| user | how | what they read |
|---|---|---|
| every seat's batch jobs | labcore gate_wait before and between chunks | GATE_DIR/BACKFILL_GATE.txt (first line RUN or PAUSE) |
| LIVE4 | 5-minute checks (check5_v1.py), the board | RECORDER_STATE.txt, gate_log.tsv, gatekeeper.out.log, health |
| the owner | installs the plists; reads the board | INSTALL / WAY-BACK lines |
| research tools | read the recording | FEED_ROOT sealed hours, availability side files |
### 2.4 Done means
V1.5: the lane's change gate EQUAL old vs new on the planted scenario (6 runs: hours with twins, a role B part, late rows within the
day and across midnight, NO_LIVE_PARTS, a changed signed file, an hour without .ok, the load pause, the refusals) and on ONE REAL
HOUR (the 3 small streams; the only difference by design: written_utc, checked), the new side files EXACT by check_avail_exact_v1
(an independent recomputation from the raw parts); units PASS with ISOLATION OK from the install; the lane then runs from
LIVE_FEED_V1_5/code (its switch: a periodic LaunchAgent, the switch tool's --periodic check, reviewed before it is used).
V1.4: the health's change gate EQUAL old vs new on planted inputs, the recorders' health of 27-30 Oct and 3 hours of 30 Oct's RECV parts
(`feed.sh equal`, the only difference by design: the code identity in each RECV_P99 .ok, checked); units PASS with ISOLATION OK from the
install; one real cycle of V1.4 beside the live health; the service then runs from LIVE_FEED_V1_4/code with HEALTH_NOW.json moving.
V1.3: the gatekeeper's change gate EQUAL old vs new on planted inputs and on the recorder's health of 27-30 Oct (`feed.sh equal`);
units PASS with ISOLATION OK from the install; a real tick of the installed V1.3 gatekeeper on a copy of the gate folder gives the
live gatekeeper's state; the service then runs from LIVE_FEED_V1_3/code with no change seen in gate_log.tsv.

## 3. Requirements
### 3.1 Functional (the gatekeeper; the other services' requirements are their copied suites, 12.1)
| id | the gatekeeper must | test |
|---|---|---|
| F1 | PAUSE when one of the last 3 health rows stalls, or more than 15 of the last 30 rows have lag_red | test_feed_gatekeeper Rule |
| F2 | from PAUSE, RUN again only after 60 calm rows (no stall, no 30-row window above 15) | test_back_to_run_needs_a_calm_hour |
| F3 | not count bookTicker-only lag (lag_why naming only ignored streams) | LagIgnore |
| F4 | read the new feed's health first when fresh; the old journal only when it is stale; both stale = PAUSE | Feed2, test_both_health_files_stale_pause |
| F5 | count a feed_v2 stall: connection drops grown by 3 or more, a heavy stream at 0 frames/s, a stopped disk | Feed2 |
| F6 | V4 load gate: write lag p99 over 500 ms, receive lag rising 3 rows to over 500 ms, load over 20 with CPU idle under 30 pct = PAUSE; from PAUSE 5 calm minutes | test_gate_v4 (TEST2), test_ticks_v1 |
| F7 | RESEARCH_ALWAYS_RUN: the gate file always reads RUN; the real reading goes to RECORDER_STATE.txt | test_research_always_run_... |
| F8 | IGNORE_RECV_LAG: receive lag and drop stalls set aside for 12 h from the flag's mtime; never a stopped disk | test_ignore_recv_lag_* |
| F9 | write the gate only on a change, whole (a new file, then replace), and log each change in gate_log.tsv | test_change_written_whole_..., test_write_lag_pauses_once_... |
| F10 | keep the last 60 machine samples | test_load_with_little_idle_... |
| F11 | refuse to start without FEED_V2_HEALTH | equality scenario, entries |
| F12 | just after midnight, complete the hour with yesterday's last rows | test_yesterday_completes_the_hour |

The health must (V1.4; tests in tests/health/):
| id | the health must | test |
|---|---|---|
| H1 | every 5 s write HEALTH_NOW.json whole (processes, streams, clock, seal, disk, status), by atomic rename | test_green_and_file, test_disk_rows_in_a_cycle |
| H2 | judge PROCESS DOWN on the newest sign of life (5 s pulse or health row): 30/90 s, FEED-HL 90/180 s (one row a minute) | test_process_down, test_v17_1_2_health_hl_limits, test_default_process_limits |
| H3 | read a stale input as PROCESS DOWN, never STREAM DEAD (a stream is judged on its input's own time) | test_process_down, test_pulse_5s |
| H4 | STREAM DEAD by the one table: AMBER after 1 window, RED after 3; polls 2 and 4 periods; kline1m and forceOrder on frames | test_v16_health, test_v17_1_health_kline |
| H5 | LAG over 2 s AMBER, over 5 s RED, a 60 s dwell; never for kline1m, hl_ctx or polls | test_lag_meanings, test_lag_dwell_and_recovery |
| H6 | an alert enters after its dwell and ends after 60 s below it: START and END lines, the header once | test_dwell_and_recovery, test_alert_end_line_after_60s_clear |
| H7 | SEAL: the hour due at H+1:15, AMBER then, RED at H+1:30 | test_seal_late, test_seal_green_and_window |
| H8 | publish RECV_P99_<H> once from the recorders' parts when every started epoch has its part, else incomplete at H end + 30 s; AMBER for 1 late hour, RED for 3 | test_recv_p99_*, test_recv_p99_levels_count_late_hours |
| H9 | DISK under its floors (mac 200/150 GB, wdblack 100, seagate8 500), unreadable AMBER; MEMORY over 60/80 pct of the ceiling | test_disk_floors, test_memory_shares, test_memory_row_in_a_cycle |
| H10 | CLOCK from sntp at most once a minute: over 50 ms AMBER, over 250 ms RED; 5 and 30 min old AMBER and RED | test_e29_clock_boundaries |
| H11 | refuse to start without FEED_DISKS; refuse an out folder inside the feed root | equality scenario entries, test_out_dir_inside_root_refused |
### 3.2 Non-functional
| id | need | target | measured by |
|---|---|---|---|
| N1 | speed | one tick well under 1 s plus iostat's 1 s sample | 22 ms a tick on the 30 Oct health (LIVE4 workspace, 20 ticks); the ship job's real tick |
| N2 | memory peak | under 100 MB | 54 MB (the same run: Python, imports, an 8 MB tail read) |
| N3 | disk written | a few KB a day (the gate on a change, one log line a change, 60 samples) | gate folder sizes |
| N4 | cores | 1, once a minute | launchd StartInterval 60, --once |
| N5 | same output every time | the scenario run twice byte-identical | units gk_planted_run_twice_equal |
| N6 | availability | launchd starts it each minute; a failed tick leaves the gate as it was (19, R1) | plist; check5 "gatekeeper Ns ago" |
| N7 | health: same output every time | the planted scenario run twice byte-identical | units hc_planted_run_twice_equal |
| N8 | health: memory | under 100 MB | 79 MB peak for the whole scenario with one real day (LIVE4 workspace); the service's RSS in svc_look |
### 3.3 Constraints
The Mac mini (the recorder first: the gatekeeper exists to protect it); Python 3.11 of the Mac framework; iostat present; runner jobs
under 60 declared minutes, never in the serial queues for long work; no machine path in code (settings only).
### 3.4 Owner laws that apply
- (refactor, above). Behaviour changes are their own edition, on the owner's word.
- (the gate exists).
- The owner 23 Oct 20:09Z: the recorder cannot pause the research (RESEARCH_ALWAYS_RUN; yes 24 Oct 06:34Z).
- Never delete: twins and moved-aside folders; nothing deleted by a job.

## 4. Context
```
 FEED-A (Binance) --> FEED_ROOT/live, sealed/, marks/, health/health_<D>.jsonl --+--> health --> HEALTH_OUT
 FEED-HL (Hyperliquid) --> FEED_ROOT (hl)                                       +--> [ GATEKEEPER ] --> GATE_DIR: BACKFILL_GATE.txt,
 this Mac's load + CPU idle (iostat) --------------------------------------------^                      RECORDER_STATE.txt, gate_log.tsv
 GATE_DIR flags RESEARCH_ALWAYS_RUN, IGNORE_RECV_LAG ----------------------------^          --> every batch job (labcore gate_wait),
 FEED_ROOT sealed hours --> availability lane --> AVAIL_OUT                                     feed_refill, LIVE4's checks
```
| neighbour | direction | what passes | contract | owner seat |
|---|---|---|---|---|
| FEED-A health rows | in | one row a minute: streams.<s>.lag_ms.p99, write_lag_ms.p99, frames_s; conns.<c>.drops; disk_stopped; utc | feed_v2 health row (INTERFACE_FEED_V2) | LIVE4 |
| old recorder journal | in | feed_<D>.jsonl rows with lag_red, lag_why, stall_red | legacy; the folder is gone since FEED-A took over | - |
| GATE_DIR flags | in | the files' existence and mtime | RESEARCH_ALWAYS_RUN (owner), IGNORE_RECV_LAG (12 h) | the owner / LIVE4 |
| BACKFILL_GATE.txt, RECORDER_STATE.txt | out | first line RUN or PAUSE, then a comment with the time and reason | INTERFACE_FEED_V2 row 16 | LIVE4 |
| gate_log.tsv | out | utc, state, reason: one line a change (both files) | header utc/state/reason | LIVE4 |
| FEED-A pulse, RECV parts, seal markers | in (health) | PULSE_FEED-A.json every 5 s; RECV_EPOCH_<H>.<proc>.<epoch>.start and RECV_HIST_<H>...bin; sealed/day=<D>/SEALED_<H>.ok | fd_pulse, fd_recvp99 (the recorders write with their byte-equal copies, S08) | LIVE4 |
| HEALTH_NOW.json, alerts, RECV_P99 | out (health) | HEALTH_OUT: the state every 5 s; alerts_<D>.tsv; RECV_P99_<H>.tsv + .ok | RECV_P99 is read by BUILD's team/BUILD/build_v1/build_clock.py (it pins hour, tsv sha16 and committed_at_ns, not code_sha16) | LIVE4 |

## 5. Data
### 5.1 Inputs (the gatekeeper)
| input | setting key | path | format | size | checked how | rebuild |
|---|---|---|---|---|---|---|
| feed_v2 health | FEED_ROOT (FEED_V2_HEALTH = FEED_ROOT/health) | health/health_<YYYY-MM-DD>.jsonl | jsonl, a row a minute | about 20 MB a day, 15 KB a row; the tail read is 8 MB | stale over 300 s (file mtime) = not used | no: written by FEED-A |
| (gone in V1.9) old journal health | was JOURNAL_HEALTH (--health-dir) | feed_<D>.jsonl | jsonl | absent on the Mac since 30 Oct | the service passes no journal (tick(None, gate)); V3's entry and the planted scenarios still may | - |
| flags | GATE_DIR | RESEARCH_ALWAYS_RUN, IGNORE_RECV_LAG | existence, mtime | 0 | read each tick | - |
| machine | - | os.getloadavg(), iostat -c 2 -w 1 | numbers | - | idle None when unreadable (never guessed) | - |
Inputs of the health (V1.4): FEED_ROOT/health/health_<D>.jsonl and hl_health_<D>.jsonl (the newest line, a 400 KB tail, yesterday's
just after midnight), PULSE_FEED-A.json, the RECV epochs and parts, FEED_ROOT/sealed markers, the disks of FEED_DISKS plus mac = the
root (shutil.disk_usage), /usr/bin/sntp time.apple.com (at most once a minute), the recorder's settings json (root, health_dir,
ram_ceiling_mb). All read only.
### 5.2 Outputs
| output | where | format | who reads it |
|---|---|---|---|
| BACKFILL_GATE.txt | GATE_DIR | line 1 RUN or PAUSE; line 2 '# first line RUN or PAUSE. Written by feed_gatekeeper.py from the recorder health (INTERFACE_FEED_V2 row 16). <utc> <state>: <reason>' | every batch job |
| RECORDER_STATE.txt | GATE_DIR | the same format (written with RESEARCH_ALWAYS_RUN) | downloads, LIVE4's checks |
| gate_log.tsv | GATE_DIR | utc, state, reason | people, checks |
| gate_machine_v4.tsv | GATE_DIR | t, load1, idle_pct: the last 60 samples | the gatekeeper |
| gatekeeper.out.log, .err.log | GATE_DIR (the plist) | a line a tick; tracebacks | LIVE4 |
| HEALTH_NOW.json | HEALTH_OUT (--out) | json, whole every 5 s | LIVE4's checks, people |
| alerts_<D>.tsv | HEALTH_OUT | utc, alert, from, to, line (START/END) | LIVE4 |
| RECV_P99_<H>.tsv, .ok | HEALTH_OUT | per stream p99_ms, rows, complete; the .ok: sha16, parts, expected, missing, code_sha16 (V1.4: code_sha16 of code/, D2), committed_at_ns | BUILD's build_clock.py |
### 5.3 Time
UTC everywhere. A tick decides at `now` from rows already written (the newest health rows and samples); nothing later exists to read,
so no lookahead. A health file is fresh when its mtime is within 300 s of `now`; a row is calm-window when its utc is within 300 s.
"A day" is the UTC day of `now` (just after midnight, yesterday's tail completes the hour, F12).
### 5.4 Empty values and refusals
| case | written | never |
|---|---|---|
| no health rows | PAUSE 'no health rows' | RUN |
| the live recorder's health file stale or missing (V1.9: the service has no journal) | PAUSE 'recorder health stale or missing (health_<D>.jsonl)' | RUN |
| gate unreadable or garbage | read as PAUSE | RUN |
| CPU idle unreadable | idle_pct empty; the load rule needs an idle value | a guessed idle |
| FEED_V2_HEALTH unset | REFUSED at start, exit 1 | a default path |
| health: FEED_DISKS unset | REFUSED at start (hc_l1_settings) | a default disk list |
| health: no health row, no pulse | PROCESS DOWN RED (age None) | GREEN |
| health: a disk unreadable | its row AMBER, its number null | a guessed free space |
| health: an hour's part missing | RECV_P99 published at H end + 30 s marked incomplete (complete N, empty p99) | a p99 from part of the population |

### 5.5 Every input of every service, by kind (V1.9; Live/AGENTS.md section Independence: LIVE, RELEASE, OWN, OUTSIDE)
| service | input | kind | V1.8.2 (running) | V1.9 |
|---|---|---|---|---|
| FEED-A, FEED-HL | the coin roster (settings_prod.json roster_dir; feed_v2_main.roster_symbols at start, FEED-A again every guard tick) | RELEASE | OUTSIDE: the runner tree's knowledge/roster (research's ROSTER_RULE_V1 folder) | settings/data/roster/ROSTER_20261102.csv, copied once (DATA_MANIFEST.tsv, sha16 61a18d1c8d12bd1e); the newest list dated on or before today, so a missing week keeps last week's list; a new week's list is a new release |
| FEED-A, FEED-HL | the rendered settings json (RENDER_DIR/<stamp>/settings_prod.json), the keep-list (tree/.../KEEP_ADD_V1.csv) | RELEASE | the same | the same |
| FEED-A, FEED-HL | Binance, Deribit, Hyperliquid (internet) | LIVE | the same | the same |
| health | FEED_ROOT/health rows and pulse, sealed markers; the settings json (root, health_dir, ram_ceiling_mb; it does not read roster_dir); the disks | LIVE, RELEASE | the same (live_watch counted roster_dir because the json names it) | the same; the json's roster_dir is now the release table |
| gatekeeper | FEED_ROOT/health/health_<D>.jsonl (FEED_V2_HEALTH); GATE_DIR flags and machine file; load and CPU idle | LIVE, OWN | OUTSIDE: --health-dir _feed_ssd/journal_feed/health (the old recorder's folder, retired 30 Oct), read only as V3's fallback when FEED-A's file was stale or missing (a stat; the folder is absent, so the fallback always said PAUSE) | no --health-dir; FEED-A's health file is the one health read; stale or missing = PAUSE naming health_<D>.jsonl (the same state as before, the reason names the live file) |
| availability lane | FEED_ROOT sealed hours and live parts | LIVE | the same | the same |
| availability lane | AVAIL_OUT: its own AVAIL.tsv (which hours are done), _spill/, _tmp_* | OWN | ${DATA_DRIVE}/research/current/feed_avail | the same folder (D-IN3) |
| availability lane | TMPDIR | OWN (temp) | OUTSIDE: ${DATA_DRIVE}/judge_scratch/work_FEED/tmp (empty: the lane spills into AVAIL_OUT/_spill) | AVAIL_LOGS/tmp (_feed_ssd/feed_avail_logs/tmp, the lane's live folder); the switch job makes the folder |
D-IN3, the lane's output folder (evidence 6 Nov 2026): (1) the lane is its only writer: no released tool reads or writes it (grep of
~/volat_release for the folder: only a lessons row), no team code under team/*/code or */tools names it; (2) DSK's disk rules class it
RESEARCH_KEEP, never swept (DISK_RULES_V1 3; team/DSK/disk_manager/DM_wd_20261029T1038.tsv), so no one else changes it; (3) the lane
reads back only its own files there (av_l2_inputs: AVAIL.tsv of day=*; av_l5_process: _tmp_*, _spill), never a research file; (4) it
holds 21 GB, days 20261026 on, and research's readers name this path. A write into research's tree is not a live read of research; the
folder is the lane's OWN store at a path its readers know. Moving it would copy 21 GB or split the days and change every reader, for no
independence gained. Revisit if anything else ever writes there. live_watch should class AVAIL_OUT as the lane's OWN (asked of LIVE4).

## 6. Design
### 6.1 Layers (the gatekeeper's code/; calls go down only, guard S01)
| layer | module | holds | contract |
|---|---|---|---|
| L0 base | gk_l0_base.py | the numbers and file names (V3's and V4's, one definition each) | no imports of ours |
| L1 settings | gk_l1_settings.py | FEED2_HEALTH from FEED_V2_HEALTH (refuses when unset) | the only setting read |
| L2 inputs | gk_l2_inputs.py | read_last (the one tail reader), read_gate, cpu_idle, machine_sample, read_machine | read only |
| L3 rules | gk_l3_rules.py | find, gate_lag, old_view, feed2_view, decide (V3), _p99, write_max, recv_max, _t, decide_v4 (V4) | pure: rows, samples and a clock in, an answer out |
| L4 store | gk_l4_store.py | write_gate (whole, logged), add_machine (whole, the last 60) | the only writers |
| L5 tick | gk_l5_tick.py | tail_rows, feed2_rows, feed_rows, v3_decision, tick_v3, tick_v4 | one tick: read, decide, write on a change |
| L5 entries | feed_gatekeeper.py (V3), feed_gatekeeper_v4.py (V4: the service) | V1.2's public names, main | the plist and the tests load these names |

The health's layers (V1.4; the same direction rule):
| layer | module | holds | contract |
|---|---|---|---|
| L0 base | hc_l0_base.py | levels, RECOVERY_S, CYCLE_S, process limits, disk floors, memory shares, TAIL_BYTES, HL_CEILING_MB, code_sha16 | no imports of ours |
| L0 format | fd_pulse.py, fd_recvp99.py | the 5 s pulse and the RECV histogram formats (feed-wide; byte-equal to the recorders' copies, S08) | stdlib only |
| L1 settings | hc_l1_settings.py | DISKS from FEED_DISKS (refuses when unset) | the only setting read |
| L2 inputs | hc_l2_inputs.py | _utc_s, last_health_row, seal_level, measure_clock, disk_free_gb | read only |
| L3 table | hc_l3_table.py | THE one table: STREAMS, liveness, lag, clock, write lag levels, Tracker, reduce | pure |
| L3 rules | hc_l3_rules.py | process_level, disk_level, mem_level | pure |
| L4 store | hc_l4_store.py | write_alert, write_now | the only writers but fd_recvp99's RECV_P99 |
| L5 process | hc_l5_process.py | Health (cycle, _track, _recv_p99), run | one cycle: read, judge, write |
| L5 entry | feed_v17_1_health_main.py (the service; name kept) | build, main | the plist runs it |

The availability lane's layers (V1.5; the same direction rule; every definition moved verbatim from V1.4's feed_v17_3_avail.py but
main's options and refusals, now L1: tests/avail/verbatim_v1.py):
| layer | module | holds | contract |
|---|---|---|---|
| L0 base | av_l0_base.py | the seal twin S16 (feed_v16_seal, tree/) and its S0, B, R; AVAIL_COLS, AUTO_BACK_H 12, HEAD, file_sha16 | imports the twin only |
| L1 settings | av_l1_settings.py | parse (the options), refusal (out inside the root; neither --hours nor --auto), streams_of | the only setting read |
| L2 inputs | av_l2_inputs.py | signed_rows (the MANIFEST rows of a seal), keyset, done_pairs (what <out> lists) | read only |
| L3 rules | av_l3_rules.py | auto_hours (the last 12 sealed hours with a stream not listed) | reads only the .ok markers and done_pairs |
| L4 store | av_l4_store.py | write_avail (a side file, never over one: xb), append_index (AVAIL.tsv, the header once) | the only writers |
| L5 process | av_l5_process.py | avail_hour (one stream-hour: re-seal into a temporary folder, check, project, write, list) | one stream-hour |
| L5 entry | feed_v17_3_avail.py (the service; name kept) | RELEASE (the twin's folder), main (the run: options, refusals, hours, the load pause, FAILED goes on) | the plist runs it |
FEED-A's layers (V1.7; docs/DESIGN_feed_V1_7_fa.md section 2; every definition moved verbatim from tree/team/FEED/release_v17_2 but
the listed ones: tests/fa/verbatim_v1.py):
| layer | module | holds | contract |
|---|---|---|---|
| L0 registry | fa_l0_streams.py | THE STREAM REGISTRY: STREAM_ROWS (one Stream per stream), SERVICE_ROWS (one Service per plist), the functions that make every old table | stdlib, no imports of ours; read by health, the gate, render; its signed copies equal it (S10) |
| L0 base | fa_l0_base.py | the signed handles M, V, RS, B; PROCESS; the signed classes kept before the swaps; the refill and hook numbers; EVENT_COL (the registry's) | imports the signed library and the registry only |
| L1 settings | fa_l1_settings.py | FILL_CEIL_LO, FILL_CEIL_HI (--fill-ceil) | the twin's options |
| L2 inputs | fa_l2_inputs.py | offset_ns (wall between two monotonic reads) | the clocks |
| L3 rules | fa_l3_refill.py, fa_l3_router.py | LaneV172, AggFillV172, KlineFill, kline_weight; router_v16, reanchor | the REST lane twins; the hooked router and its anchor |
| L4 store | fa_l4_store.py | RecvHook, hour_label (RECV parts through fd_recvp99) | the hook's writer |
| L5 process | fa_l5_recorder.py | RecorderV17, RecorderV172, twin_main (V1.6's main) | the recorder twin over the signed Recorder |
| L5 entry | feed_v17_2_main.py (the service; name kept) | main -> twin_main | the plist runs it (root) |

### 6.2 Components
```
 launchd (every 60 s) -> python3 -B code/feed_gatekeeper_v4.py --health-dir JOURNAL_HEALTH --gate GATE_DIR/BACKFILL_GATE.txt --once
   main -> tick_v4 -> add_machine(machine_sample) ; read_gate x2 ; v3_decision -> feed2_rows/tail_rows -> read_last + views -> decide
                   -> feed_rows -> decide_v4 ; write_gate (RECORDER_STATE.txt, BACKFILL_GATE.txt) on a change
 launchd (KeepAlive) -> python3 -B code/feed_v17_1_health_main.py --settings <recorder settings json> --out HEALTH_OUT
   main -> build (code_sha16, DISKS, measure_clock) -> run: every 5 s Health.cycle -> last_health_row + read_pulse per source ->
           table levels via _track (write_alert on a change) ; clock ; seal_level ; disk_free_gb ; _recv_p99 (fd_recvp99) ; write_now
 launchd (every 900 s, RunAtLoad) -> python3 -B code/feed_v17_3_avail.py --root FEED_ROOT --out AVAIL_OUT --auto --streams ... --code-sha16 RELEASE_V1_7_3_2
   main -> parse, refusal -> auto_hours (SEALED_<H>.ok, done_pairs) -> per hour and stream: the load pause (over --max-load: PAUSE, 60 s)
           -> avail_hour: signed_rows -> NO_LIVE_PARTS | S16.seal_hour_v16 into <out>/_tmp_* -> sha16 vs MANIFEST -> keyset x2 -> write_avail
           -> append_index (AVAIL.tsv of each row's day); an exception: FAILED <stream> <hour>, the next one goes on
```
### 6.3 The quantity register (one definition each, guard S02)
| quantity | defined in | unit | inputs |
|---|---|---|---|
| old-row lag (as the gate counts it) | gk_l3_rules.gate_lag | bool | lag_red, lag_why, LAG_IGNORE |
| feed_v2 row lag and stall | gk_l3_rules.feed2_view | bool, bool | lag p99 vs LAG_BAR_MS (1,000 ms), drops growth vs STALL_DROPS (3), frames_s, disk_stopped |
| V3 state | gk_l3_rules.decide | RUN/PAUSE + reason | WINDOW 30, LAG_MAX 15, STALL_ROWS 3, CALM_ROWS 60 |
| heavy write lag, receive lag | gk_l3_rules.write_max, recv_max | ms | streams trade, aggTrade, depth (LAG_STREAMS) |
| V4 state | gk_l3_rules.decide_v4 | RUN/PAUSE + reason | WRITE_PAUSE_MS 500, WRITE_RUN_MS 300, LOAD_PAUSE 20, IDLE_PAUSE_PCT 30, LOAD_RUN 12, CALM_TICKS 5, RISE_ROWS 3, RISE_FLOOR_MS 500, CALM_S 300, STALE_S 300 |
| the gate's answer at `now` | gk_l5_tick.tick_v4 | RUN/PAUSE + reason | the above, the flags (IGNORE_MAX_S 12 h) |
| a stream's liveness, lag, clock level | hc_l3_table.liveness_level, lag_level, clock_level | GREEN/AMBER/RED | STREAMS (kind, window, proof), FORCE_FRAME_WINDOW_S 120 |
| an alert row's effective level | hc_l3_table.Tracker | level | dwell, RECOVERY_S 60 |
| the overall status | hc_l3_table.reduce | level | worst wins |
| process, disk, memory level | hc_l3_rules | level | PROC_AMBER_S 30, PROC_RED_S 90, PROC_LIMITS_S (FEED-HL 90/180), DISK_FLOORS_GB, MEM_AMBER 0.60, MEM_RED 0.80 |
| the code identity | hc_l0_base.code_sha16 | sha16 | code/*.py in name order (D2) |
| a key's first declaration (feed_known_ns) | the seal twin (tree/, feed_v16_seal + feed_v16_read.merge_key), projected by av_l5_process.avail_hour | ns | live parts of H-1, H, H+1, both roles, fsync lines |
| keys_signed, keys_avail, keys_missing, keys_extra | av_l5_process.avail_hour | keys | the signed sealed file vs the twin file (keyset) |
| the hours --auto works on | av_l3_rules.auto_hours | YYYYMMDDHH list | AUTO_BACK_H 12, SEALED_<H>.ok, done_pairs |
### 6.4 Processes, threads and limits
One process a minute (launchd StartInterval 60, RunAtLoad, --once), no threads. One child: iostat (10 s timeout; on failure idle is
None). A tick that raises ends the process with a traceback in gatekeeper.err.log; the next minute starts a new one (R1).
The health: one long process, one cycle every 5 s (run sleeps the rest of the 5 s), no threads; one child at most once a minute: sntp
(10 s timeout; None on failure).
### 6.5 Errors, refusals and exit codes
| situation | what happens | exit / word | logged |
|---|---|---|---|
| FEED_V2_HEALTH unset | refuses before reading anything | 1, 'REFUSED: FEED_V2_HEALTH is not set ...' | gatekeeper.err.log |
| bad arguments | argparse refuses | 2 | gatekeeper.err.log |
| health: FEED_DISKS unset | refuses at import | 1, 'REFUSED: FEED_DISKS is not set ...' | the health's err log |
| health: out folder inside the feed root | Health refuses | ValueError 'TEST: out_dir must be outside the feed root' | the health's err log |
| a tick done | the state and reason printed | 0 | gatekeeper.out.log; gate_log.tsv on a change |
| feed.sh: refused / a check or suite failed / done | | 2 / 3 / 0 | OUT ledger, RESULT.txt |
### 6.6 Speed and memory design
Tails only: read_last seeks back 2 MB (old journal) or 8 MB (feed_v2) and parses at most 61 rows; 22 ms and 54 MB a tick on real data (N1, N2).
The health reads a 400 KB tail of each health file and one pulse file a cycle (N8).
### 6.7 Same output every time
No randomness; times come from `now` (passed in by tests); temporary names hold the pid but are replaced, never left. The scenario
runs twice byte-identical (N5).
### 6.8 Extension
FEED-HL's layers (V1.6; docs/DESIGN_feed_V1_6_hl.md section 2): hl_l0_base (the signed handles, URLs, channels, limits and every file
and line name, once), hl_l1_settings (the keep-list path), hl_l2_inputs (listed_coins), hl_l3_coins (hl_name, the ONE name rule;
coin_set), hl_l3_router (HLRouter: frame -> rows; subscriptions), hl_l4_store (write_mark, append_health: the two formats other tools
read), hl_l5_recorder (HLRecorder, recorder_main), entry code/feed_v17_hl_main.py. A NEW EXCHANGE RECORDER is a copy of hl_ as xx_
that changes only the parts in DESIGN section 7 (URLs, channels and blocks, limits, names, listing, name rule, router, entry); the
signed writer, connection, block registration and hourly sealer are shared and never copied (REGISTER F06).
V1.7: every service is in code/ (gk_, hc_, av_, hl_, fa_: guard S05). A STREAM is one row of code/fa_l0_streams.py (docs/DESIGN_feed_V1_7_fa.md
7.1: then the signed edition's block, S10 names every copy); an EXCHANGE is a copy of hl_ plus its rows in STREAM_ROWS and its service row
in SERVICE_ROWS (7.2: the health's sources and render's plists take it); a format the recorders write stays one fd_ library (S08); a
service's entry keeps its file name, so its plist changes only the folder (12.4, 13).

## 7. Interfaces
### 7.1 The one command (feed.sh)
| subcommand | does | arguments | writes | exit |
|---|---|---|---|---|
| check | settings, python, data folders, fingerprints, path scan | <settings> | nothing | 0 / 3 |
| units | every suite (the copied ones, the gatekeeper's and the health's tests, guards S01-S08, 17 + 31 mutants, both scenarios twice) | <settings> | OUT run folder | 0 / 3 |
| equal | the change gates: the gatekeeper's and the health's, old edition vs code/, planted + 4 real days (+ 3 hours of RECV parts); verbatim vs a V1.0-V1.2 gatekeeper and a V1.0-V1.3 health | <settings> <old edition folder> | OUT run folder | 0 / 3 |
| render | settings json + 5 plists (every installed key) for this machine | <settings> | RENDER_DIR/<stamp> | 0 / 2 / 3 |
| read | a run folder's RESULT.txt | <settings> <run folder> | nothing | 0 |
| release | units (FORBID set), then RELEASE_<NAME>.json | <settings> <NAME> | the json | 0 / 3 |
| submit | units as a runner job | <settings> units <claim> | the job file | 0 / 2 |
### 7.2 Files other tools read
BACKFILL_GATE.txt and RECORDER_STATE.txt (5.2): unchanged by V1.3, byte for byte (12.4). gate_log.tsv: unchanged. HEALTH_NOW.json,
alerts and RECV_P99: unchanged by V1.4, byte for byte, but the code identity line of each RECV_P99 .ok (D2; BUILD does not pin it).
### 7.3 TOOL.json
N/A in V1.3: the agent card set is not made yet for the feed home (19, R4).

## 8. Implementation
### 8.1 Language, runtime and packages
| item | version | pinned where |
|---|---|---|
| Python | 3.11.3 (the Mac framework) | settings PYTHON |
| the gatekeeper, the health | the standard library only | - |
| numpy, pyarrow | 2.4.6, 25.0.0 (the recorder, HL, the lane; J20264059) | REQUIREMENTS.md |
| pytest | the Mac's (TEST2's tests, the structure guards) | REQUIREMENTS.md |
### 8.2 Code rules
No machine path in code (path scan, PATH_ALLOW.tsv 14 lines); every process -B; pyright 0 on code/ (docs/receipts/PYRIGHT_code.txt,
checked by S07 against code/'s sha16s: the Mac has no pyright, LIVE4's workspace runs it). Loads by path: none in code/ (S04); the
entries put their own folder on sys.path so a load by path finds the layers (TEST2's gate_iface_v4 loads feed_gatekeeper_v4.py by path).
Copies in tree/ keep theirs (release_v17_* insert their folder and ../code; check_avail_exact_v1 its home copy, PATCHES_V1.json).
### 8.3 Shared code and copies
tree/ holds exact copies (VENDOR.tsv: every row with its dev and home sha16; 4 patched copies, PATCHES_V1.json). V1.3 removed the
gatekeeper's 7 rows (feed_gatekeeper.py, feed_gatekeeper_v4.py, test_feed_gatekeeper.py, gate_v4_test2/*): its code and tests are this
home's own now. The dev tree's team/FEED keeps its own copy of the gatekeeper (other seats may read it); this home no longer follows it.
V1.4 removed the health's 16 rows (release_v17_1_1: 10 files; code_v17_1_test/feed_v17_1_health.py; code_v17_test/feed_v16_health_proc.py;
the 4 health tests of tests_v17) and its patch (PATCHES_V1.json: 3 left). fd_pulse.py and fd_recvp99.py are feed_v16_pulse.py and
feed_v16_recvp99.py byte for byte; S08 keeps them equal to the recorders' copies (release_v17_2, release_v17_1, code_v17_test).
V1.5 removed the lane's 3 rows (release_v17_3_2/feed_v17_3_avail.py, code_v17_3_test/feed_v17_3_avail.py, tests_v17/test_v17_3_avail.py:
moved to tests/avail, path lines only; V1.5.1: tests_v17/test_v17_3_1_read.py too, its fixture being that test); its seal twin and reader (release_v17_3_2/feed_v16_seal.py, feed_v16_read.py, check_avail_exact_v1.py)
and the research reader twin (code_v17_3_test/feed_v17_3_read.py) stay exact copies: the recorders' format, FEED-A's edition.

## 9. Where everything is placed
### 9.1 The home (dev tree: team/LIVE4/homes/feed)
```
feed/
  feed.sh                      the one command
  README.md SCOPE.md ARCHITECTURE.md REQUIREMENTS.md CHANGELOG.md TOOL_CHECKLIST.md
  RELEASE_LIVE_FEED_V1_5.json  (after release; older ones in .twins/)
  VENDOR_PLAN.tsv VENDOR.tsv PATCHES_V1.json PATH_ALLOW.tsv pytest.ini
  settings/                    SETTINGS_EXAMPLE.env, SETTINGS_MAC_MINI.env
  code/                        the gatekeeper by layer: gk_l0_base .. gk_l5_tick, feed_gatekeeper.py, feed_gatekeeper_v4.py;
                               the health by layer: hc_l0_base .. hc_l5_process, feed_v17_1_health_main.py; fd_pulse.py, fd_recvp99.py;
                               the availability lane by layer: av_l0_base .. av_l5_process, feed_v17_3_avail.py (V1.5);
                               FEED-HL by layer: hl_l0_base .. hl_l5_recorder, feed_v17_hl_main.py (V1.6);
                               FEED-A by layer: fa_l0_streams (THE STREAM REGISTRY), fa_l0_base .. fa_l5_recorder, feed_v17_2_main.py (V1.7)
  bin/                         render_v1.py (this home's), home kit: home_v1.py, path_scan_v1.py, isolation/sitecustomize.py
  tests/                       test_feed_home_v1.py, test_home_kit_v1.py, test_structure_v1.py (S01-S08)
  tests/gatekeeper/            test_feed_gatekeeper.py (V3), test_ticks_v1.py, gate_v4_test2/ (TEST2), run_mutants_gate_v1.py,
                               equality_scenario_v1.py, equality_gate_v1.py, verbatim_v1.py
  tests/health/                test_v16_health.py, test_v16_health_proc.py, test_v17_1_health_kline.py, test_v17_1_2_health_hl_limits.py
                               (moved, import lines only), test_health_gaps_v1.py (V1.4), run_mutants_health_v1.py, equality_scenario_v1.py,
                               equality_gate_v1.py, verbatim_v1.py
  tests/avail/                 test_v17_3_avail.py (moved, path lines only), test_avail_gaps_v1.py (V1.5), run_mutants_avail_v1.py,
                               equality_scenario_v1.py, equality_gate_v1.py (--real, --teeth), verbatim_v1.py
  tests/hl/                    test_feed_hl_v1.py (moved, import lines only), test_hl_gaps_v1.py (V1.6), run_mutants_hl_v1.py (and
                               --scenario), equality_scenario_v1.py (the REPLAY), equality_gate_v1.py (--teeth), hl_fake_ws_v1.py, verbatim_v1.py
  tests/fa/                    test_registry_v1.py (S10), test_fa_moved_v1.py (the tree suites run on code/), test_fa_gaps_v1.py (V1.7),
                               run_mutants_fa_v1.py (and --scenario), equality_scenario_v1.py (the REPLAY), equality_gate_v1.py (--teeth),
                               binance_fake_ws_v1.py, child_clock/sitecustomize.py (the seal child's planted clock), verbatim_v1.py
  docs/                        DESIGN_feed_V1_6_hl.md, DESIGN_feed_V1_7_fa.md; receipts/PYRIGHT_code.txt
  tree/team/FEED/...           exact copies: the recorder (code/, release_v17_2) and its signed library (code/feed_v2_*, FEED-HL's too),
                               release_v17_1 (FEED-A's entry feed_v17_main.py, feed_v16_*, settings/KEEP_ADD_V1.csv: FEED-HL's keep-list),
                               availability (release_v17_3_2), their tests (tests/, tests_v17/), launchd templates; tree/team/... others
  .twins/                      twins (nothing deleted)
```
### 9.2 Outside the home
| what | where |
|---|---|
| run folders, ledger | OUT (Mac: ${DATA_DRIVE}/judge_scratch/work_LIVE4/feed_home), one folder per run named to the second |
| the gate folder | GATE_DIR (Mac: _feed_ssd/feed_gate; the dev repo's team/FEED/stops is a link to it) |
| rendered plists and settings json | RENDER_DIR/<stamp> (Mac: ~/volat_release/Live/feed/rendered) |
| the installed plists | ~/Library/LaunchAgents (the recorder: /Library/LaunchDaemons); the way back in ~/volat_release/Live/feed/launchd/ |
| runner jobs | team/LIVE4/jobs/<claim>_judge_LIVE4_<name>.job.sh |

## 10. Settings
Every key in settings/SETTINGS_EXAMPLE.env (README.md has the table): PYTHON, FEED_ROOT, ROSTER_DIR, HEALTH_OUT,
GATE_DIR, AVAIL_OUT, AVAIL_TMP, AVAIL_LOGS, DISKS, LZ4_BIN, RENDER_DIR, OUT, FORBID, QUEUE, MAX_JOB_MIN. Read as text (KEY=VALUE),
unknown keys refused, nothing executed. V1.9: JOURNAL_HEALTH gone; ROSTER_DIR may be home-relative (feed.sh:HOME_REL_KEYS: a value
without a leading / is made <home>/<value>, so the installed release reads its own settings/data/roster). The gatekeeper reads one value: FEED_V2_HEALTH (= FEED_ROOT/health), put in its plist by render.
The health reads FEED_DISKS (= DISKS), put in its plist by render, and the recorder's settings json (--settings).

## 11. Running it on the Mac
### 11.1 Runner job
`feed.sh submit <settings> units <claim>` writes `<claim>_judge_LIVE4_feed_units.job.sh` with '# WRITES_MB: 200' and '# MEM_MB: 2000',
checking feed.sh's sha16 first; no git, sudo, rm, sleep, dd, timeout or alarm in its text (test J1).
### 11.2 Live services
Five plists (render). The gatekeeper: LaunchAgent com.volat.feed_gatekeeper, every 60 s, `--once`. V1.3 switches it alone: its new
plist is the INSTALLED one with every key kept and only the script path changed (LIVE_FEED_V1_2/tree/team/FEED/code/feed_gatekeeper_v4.py
-> LIVE_FEED_V1_3/code/feed_gatekeeper_v4.py), after a real tick from the install (12.2); the owner installs; the way back is the plist
installed before, kept in ~/volat_release/Live/feed/launchd/. ERRATUM (found 31 Oct 09:47Z, fixed in V1.4): V1.3 said the other four
run from LIVE_FEED_V1_2; svc_look J20265010 showed FEED-A, FEED-HL and avail from LIVE_FEED_V1_0 and health from LIVE_FEED_V1_2 (the
copies are the same bytes; only the folder differs).
V1.4 switches the health alone (LaunchAgent com.volat.feed_health_v17_1): its new plist is the INSTALLED one with ProgramArguments'
script and WorkingDirectory moved to LIVE_FEED_V1_4/code (render maps release_v17_1_1 to code/, test G1); the release job switches it
itself after the proofs (rule book V19 0.20 (5)), checks that HEALTH_NOW.json moves from the new code, and puts the installed_before
plist back by itself if not.
V1.5 switches the availability lane alone (LaunchAgent com.volat.feed_avail_v17_3_5, StartInterval 900, RunAtLoad): its new plist is
the INSTALLED one with ProgramArguments' script and WorkingDirectory moved to LIVE_FEED_V1_5/code (render maps release_v17_3_2 to code/,
test G1). It runs, works and exits, so its switch checks that the loaded job runs the new script and its first run exits 0 (the switch
tool's --periodic mode, reviewed before use). FEED-A (sudo) and FEED-HL keep their folders.
V1.6 switches FEED-HL alone (LaunchAgent com.volat.feed_hl_v17, KeepAlive): its new plist is the INSTALLED one with ProgramArguments'
script and WorkingDirectory moved to LIVE_FEED_V1_6/code (render maps release_v17_1/feed_v17_hl_main.py to code/ and sets its
WorkingDirectory, test G1). A recorder restart is a short gap in Hyperliquid data (marked by its marks file); the switch checks a pid
runs the new script and its health file moves. FEED-A (sudo) keeps its folder.
V1.7 switches FEED-A (LaunchDaemon com.volat.feed_v2_v17_2d18, root): its new plist is the INSTALLED one with ProgramArguments' script
moved to LIVE_FEED_V1_7/code/feed_v17_2_main.py and WorkingDirectory to LIVE_FEED_V1_7/code (render maps release_v17_2/feed_v17_2_main.py
to code/ and sets WORKDIR, test G1); every other argument as installed (record --settings <rendered json> --fill-ceil 1800). the owner runs
the install lines (a planned downtime opened first, then bootout, copy, bootstrap) in the switch window: a 5-10 s gap in Binance data,
named by the recorder itself (an EXIT mark and an exits_<D>.tsv line at the stop, DOWNTIME 'end planned' at the start); the way back is the
plist installed before. The health and the gatekeeper read the
stream registry from V1.7's code/ only after their own switches (their bytes changed, behaviour EQUAL); FEED-HL and the lane: same bytes.

## 12. Tests
### 12.1 Unit tests per layer (the gatekeeper)
| layer | test file | planted data | checks |
|---|---|---|---|
| L3 rules (V3) | tests/gatekeeper/test_feed_gatekeeper.py (LIVE4 22 Oct) | rows patterns, journal and feed_v2 files | 15 |
| L3 rules (V4) | tests/gatekeeper/gate_v4_test2/test_gate_v4.py (TEST2 23 Oct, written first) | feed_v2 rows, load samples | 16 |
| L2, L4, L5 ticks | tests/gatekeeper/test_ticks_v1.py (V1.3: the flags, RECORDER_STATE.txt, samples, 5 calm minutes, midnight) | health files, flags, samples | 10 |
| all | tests/test_structure_v1.py (S01-S08) | code/ text | 8 |
| health L3 table | tests/health/test_v16_health.py | levels, Tracker sequences | 7 |
| health L5 process | tests/health/test_v16_health_proc.py, test_v17_1_health_kline.py, test_v17_1_2_health_hl_limits.py | planted health rows, pulses, seals, RECV parts | 10 + 4 + 3 |
| health L0-L5 gaps | tests/health/test_health_gaps_v1.py (V1.4; passes on V1.3's copies too, HEALTH_V13_DIR) | disks, memory, seals, alerts, tail, RECV_P99 levels | 9 |
| lane: the side file | tests/avail/test_v17_3_avail.py (moved) | a record written and sealed by the signed code | 7 |
| lane L1-L5 gaps | tests/avail/test_avail_gaps_v1.py (V1.5) | --auto window, refusals, done, FAILED, load pause, edges, stores, late rows, across midnight, missing keys | 10 |
| the reader twin on the lane's side file | tests/avail/test_v17_3_1_read.py (moved V1.5.1; its fixture is test_v17_3_avail) | a side file with a repeated key | 2 + the fixture's 7 |
| FEED-HL: the recorder | tests/hl/test_feed_hl_v1.py (moved V1.6, import lines only) | rows, health, marks, refusals on a fake connection | 9 |
| FEED-HL L0-L5 gaps | tests/hl/test_hl_gaps_v1.py (V1.6) | listing, name rule, router cases, stores, recorder_main refusals | 24 |
| FEED-A: the moved code | tests/fa/test_fa_moved_v1.py (V1.7: the tree suites test_v17_2_refill, test_v16_recvhook, test_feed_v17_2_anchor run on code/fa_* through module views) | fake Binance REST, a fake clock, hook parts | 27 + 1 |
| FEED-A L0-L5 gaps | tests/fa/test_fa_gaps_v1.py (V1.7) | origin, options, build swaps, anchor, pulse loops, the twin recorder, fillers | 18 |
| the stream registry | tests/fa/test_registry_v1.py (V1.7, S10) | the signed modules and the tree copies as loaded | 6 (35 copies) |
The other services: their copied suites (tests_v17: 17 files; tests/test_feed_v2_*; anchor tests), unchanged.
### 12.2 Proof of meaning
The recorder's health of 27-30 Oct (sealed days) through V1.2's and V1.3's gatekeeper: decide_v4 at every minute and both ticks every
5th minute, EQUAL (`feed.sh equal`). Then one real tick of the installed V1.3 on a copy of today's gate folder, compared with the live
gatekeeper's state at that minute (the ship job).
### 12.3 Guards
| guard | proves | how |
|---|---|---|
| paths | no machine path outside settings | path_scan_v1.py (PATH_ALLOW.tsv) + isolation in every units run |
| direction | imports go down the layers | S01 (AST) and Serena references (MAP_feed.md) |
| one definition | each name defined once | S02 |
| nothing unused | every function referenced | S03 and Serena references |
| one import style | no load by path in code/ | S04 |
| names | the service prefix gk_, hc_, av_, hl_, fa_ (one module per name in a process) | S05 |
| moved aside | no live .py imports a module moved out of the home (V1.6) | S09 |
| one stream registry | every copy of a stream table (the signed library's, the RECV hook copies, the lane plist) equals code/fa_l0_streams.py; list(BLOCKS) = sealed_streams() (R13) | S10: tests/fa/test_registry_v1.py |
| type check | 0 errors | S07 (the receipt of this code/) |
| one format | fd_ libraries byte-equal to the recorders' copies | S08 |
| same output | a re-run byte-identical | gk_planted_run_twice_equal |
| isolation | nothing read from the dev tree or GitHub | ISOLATION OK (FORBID) |
| home unchanged | the release is what runs | home_v1.py check |
| mutants | the tests catch planted faults | run_mutants_gate_v1.py: 17 mutants on code/, all killed; run_mutants_health_v1.py: 31 on the health's code/, all killed; run_mutants_avail_v1.py: 21 on the lane's code/, all killed; run_mutants_hl_v1.py: 33; run_mutants_fa_v1.py: 42 on FEED-A's code/ (V1.7), all killed; controls green |
### 12.4 Change and refactor gate
`feed.sh equal <settings> <old edition>`: equality_scenario_v1.py through the old gatekeeper and code/ (planted rules 11,575 answers,
readers 47, 180 ticks across midnight with the flags, the entries' refusals, and the 4 real days), equality_gate_v1.py byte for byte;
verbatim_v1.py: every V1.2 definition moved as it was or listed with its reason and its differing lines (decide_v4: 2 typed lines;
tick_v4: 2 lines; the rest are splits).
The health (V1.4): tests/health/equality_scenario_v1.py through V1.3's release_v17_1_1 entry and code/ (the rules on grids around every
limit, 8,000 Tracker steps, the readers, 2,041 planted cycles across midnight and three hour ends, the entries' refusals, run(), and the
4 real days a cycle a minute with 30 Oct's RECV parts), tests/health/equality_gate_v1.py byte for byte but each RECV_P99 .ok's code
identity, which must be what each side's code gives; tests/health/verbatim_v1.py method by method (32 moved as they were, 23 listed:
docstrings, the typed PROC_LIMITS_S, cycle: 4 lines out and 5 in, _track: 1 line, build's identity, the moved alert and HEALTH_NOW writes).
Teeth: the scenario on 3 planted faults gives NOT EQUAL (LIVE4 workspace 31 Oct).
The lane (V1.5): tests/avail/equality_scenario_v1.py through V1.4's release_v17_3_2 entry and code/ (6 runs, 23 output files),
tests/avail/equality_gate_v1.py byte for byte (its --teeth: 9 planted cases); then one real hour (3 streams, `feed.sh equal`) with
--real (written_utc masked, still a UTC time, its suffix kept) and the new side files EXACT (check_avail_exact_v1.py);
tests/avail/verbatim_v1.py (12 moved as they were, 13 listed: docstrings, RELEASE, main's split into parse, refusal, streams_of,
file_sha16 = V1.4's sha16 renamed for S02).
FEED-A (V1.7): tests/fa/equality_scenario_v1.py, the REPLAY of the recorder's own entry (V1.6: tree/team/FEED/release_v17_2; V1.7:
code/) against a scripted Binance websocket of 9 connections and planted REST answers on one planted clock, its three loops moved by
granted turns, the hourly seal child a real process on the planted clock (13 runs: record across midnight with reconnects, gaps and
fills, the seal; downtime; restart; refusals); tests/fa/equality_gate_v1.py byte for byte but PID and MEMORY (each checked; --teeth 23);
the replay's teeth (run_mutants_fa_v1.py --scenario: 8 planted behaviour changes NOT EQUAL); tests/fa/verbatim_v1.py (48 as they were,
6 with named substitutions, 22 listed). The services that read the registry (health, the gate) are proven by their own scenarios.
### 12.5 Performance
22 ms and 54 MB a tick on the 30 Oct health (N1, N2); the units run's time in the ship job's receipt. The health: N8; the real
cycle's time and RSS in the ship job's receipt.

## 13. Release and install
V1.4 follows the rule book V19 0.20 (the owner's fast process): the release, a HELD install, ONE job from the install (tests, the
equal gates, the real cycle), then GitHub, then current, then the health's switch by the job with its own way back. The steps:
| step | command | where | proof |
|---|---|---|---|
| 1 change | edit the dev home (full twin first) | team/LIVE4/homes/feed | units |
| 2 edition | CHANGELOG, `feed.sh release <settings> LIVE_FEED_V1_3` | home | RELEASE json sha16 |
| 3 GitHub | old folder moved whole to homes/_twins/github, `home_v1.py publish` | Trading/Live/feed | check + units + RUN_PROOF.md there |
| 4 install | `home_v1.py publish ~/volat_release/Live/feed/LIVE_FEED_V1_3` | volat_release | check, units, equal vs LIVE_FEED_V1_2, a real tick |
| 5 switch | the gatekeeper's plist from the installed one, path changed; the owner installs | ~/Library/LaunchAgents | svc_look, gate_log.tsv |
| 6 current | current -> LIVE_FEED_V1_3 (current.prev_<stamp> kept) | volat_release/Live/feed | |
| 7 commit | the owner commits | GitHub | commit id |
Rollback: the way-back plist (the one installed before). Reviews: UI and STRATEGY.

## 14. Operations
### 14.1 Watching it
check5_v1.py every 5 minutes: GATE <state> since <time>, gatekeeper <N>s ago, gate changes; RED when RECORDER_STATE is not RUN.
### 14.2 Failure modes
| failure | how it is seen | what happens | what to do |
|---|---|---|---|
| FEED-A stops writing health | PAUSE 'stale or missing' | jobs wait | see FEED-A (its own runbook) |
| the gatekeeper fails each tick | 'gatekeeper Ns ago' grows; gatekeeper.err.log | the gate keeps its last state (R1) | read the traceback; the way back |
| iostat missing or slow | idle empty | the load rule cannot fire on idle | REQUIREMENTS.md |
| a flag left behind | the reason starts with the flag | IGNORE_RECV_LAG expires in 12 h; RESEARCH_ALWAYS_RUN never | the owner's word to remove it |
### 14.3 Runbook
A tick by hand: `FEED_V2_HEALTH=<FEED_ROOT>/health python3 -B code/feed_gatekeeper_v4.py --health-dir <JOURNAL_HEALTH> --gate <a COPY of
GATE_DIR>/BACKFILL_GATE.txt --once` (never the live gate folder by hand). Logs: GATE_DIR/gatekeeper.out.log, gate_log.tsv.

## 15. Safety
Nothing deleted (twins, moved-aside folders); volat_release and GitHub written only by the release steps; the live gate folder is
written only by the installed service; tests write only temporary folders and OUT; the recorder comes first (the gate never touches it).

## 16. Documents of the tool
| file | holds |
|---|---|
| README.md | what it is, the services, the one command, data and settings |
| SCOPE.md | in and out of scope |
| ARCHITECTURE.md | this file |
| REQUIREMENTS.md | the machine, Python and packages |
| CHANGELOG.md | one entry per edition |
| TOOL_CHECKLIST.md | section 20 with evidence |
| docs/receipts/PYRIGHT_code.txt | the type check of code/ (S07) |

## 17. Decisions
| id | decision | options | why | consequence | ruling |
|---|---|---|---|---|---|
| D-GK1 | V3's decision is one function (v3_decision) both ticks call | keep V1.2's swap of V3's read_gate and write_gate for one call | the swap patched another module's names at run time: invisible to Serena and pyright, unsafe if called twice at once | the same answer (V1.2 asked V3 as if the gate read RUN and dropped its write); tick_v4 differs from V1.2 by 2 lines | LIVE4, behaviour EQUAL (12.4) |
| D-GK2 | one tail reader (read_last) for the three readers | three copies of the same loop | one definition | tail_rows, feed2_rows, feed_rows compose it with the views | LIVE4 |
| D-GK3 | the entries keep their file names and V1.2's public names | rename the entries | the plist, readers and TEST2's iface stay as they are; tests change only path lines | the plist changes only the folder | LIVE4 |
| D-GK4 | the gatekeeper first, one service an edition | all five in one edition | lowest risk first (PROTOCOL_LIVE_V1 s9); one plist switch each | five editions; mixed install folders meanwhile | plan REFACTOR_20261031 |
| D-GK5 | pyright as a receipt checked by units (S07) | pyright on the Mac | the Mac has no pyright | the receipt is remade after each code change | UI review ask 1 (09:03:38Z) |
| D-GK6 | the module prefix gk_ | plain l0_base ... | python keeps one module per name in a process (news_feed's l0_base clashed) | template V2 rule R6 | UI agreed 09:03:38Z |
| D-GK7 | V1.2's behaviour kept where a defect is suspected (R1, R2) | fix now | behaviour changes are their own edition | listed in 19 | the owner's rule |
| D-HC1 | the health judges with ONE table (hc_l3_table), imported as H | V1.3's entry swapping HP.H = H1 at import | a run-time swap of another module's name is invisible to Serena and pyright; V1.6's table was dead in the service | tests pass a table by setting HP.H (the kline control) | LIVE4, behaviour EQUAL |
| D-HC2 | the code identity in RECV_P99 .ok = code_sha16 of code/ | the sha16 of RELEASE_V1_7_1_1.tsv beside the entry | that index was a stale pin list (it named feed_v16_health_proc 714edaf0, the live one is 5178622f) | the only byte that differs old vs new, checked by the gate | LIVE4; BUILD does not pin it |
| D-HC3 | the pulse and RECV formats are two feed-wide libraries fd_pulse, fd_recvp99, byte-equal to the recorders' copies | an hc_ copy each | the recorders write these files with their copies: one format, one definition | S08 until the recorders' editions | LIVE4 |
| D-HC4 | the entry keeps its file name feed_v17_1_health_main.py | rename | the plist changes only its folder | - | LIVE4 |
| D-HC5 | 9 gap tests added (they pass on V1.3's copies too) | mutants only | 1 of 31 mutants survived the moved tests (RECV_P99 RED at 2 late hours) | 31 of 31 killed | LIVE4 |
| D-HC6 | the release job switches the health and its way back | the owner's paste | rule book V19 0.20 (5), | the job checks HEALTH_NOW.json moves | the owner |
| D-FA1..9 | FEED-A's and the registry's decisions (the registry module fa_l0_streams; EVENT_COL from it; health, the gate and render read it; the --fill-ceil bounds named; the moved suites run through views; one file moved aside; 4 pyright ignore comments; the seal child's planted clock; SIGNED_LIB) | see docs/DESIGN_feed_V1_7_fa.md section 4 | R12-R14, S02, one definition | behaviour EQUAL (the replay; the other services' scenarios) | LIVE4 (helper), V1.7 |
| D-IN1 | the coin roster is a release table, settings/data/roster, ROSTER_DIR home-relative; it STAYS a release table (LIVE4 ruling on review R1 A2, 6 Nov ~22:30Z, after O2 for live_inputs: the roster as a release table) | a live roster publisher; keep the runner tree's folder; ship next weeks' lists ahead | (copy once); the same rule as live_inputs V0.13, live_layer V1.4 and news_class V1.4 (settings/data); the signed reader already keeps the newest list dated on or before today | a new week's list is a new release of EACH tool (feed, live layer, live_inputs, news_class), switched together; FEED-A then restarts once by the owner's root paste in the s6 window (never by itself: the release folder never changes, so its guard-tick re-read never fires); no tool reads knowledge/roster after its switch; until a new release, last week's list (85 coins) goes on | LIVE4_FEEDNEWS, V1.9; ruling LIVE4 |
| D-IN2 | the gatekeeper service takes no --health-dir; V3's journal fallback stays in the library for V3's entry and the scenarios | delete V3's fallback everywhere | the service must not read the old recorder's folder; the library's planted scenarios and TEST2's interface stay as they are (equal stays EQUAL) | the entry ticks tick(None, gate); a stale live file PAUSEs naming health_<D>.jsonl | LIVE4_FEEDNEWS, V1.9 |
| D-IN3 | the lane's output stays ${DATA_DRIVE}/research/current/feed_avail (its OWN store); its TMPDIR moves to AVAIL_LOGS/tmp | move the output to a live store | evidence in 5.5 | live_watch must class it OWN | LIVE4_FEEDNEWS, V1.9 |
| D-HL1..7 | FEED-HL's decisions (main -> recorder_main; literals named once in L0; the keep-list where V1.5 read it; marks and health lines in L4; STREAMS -> HL_STREAMS; the moved test imports hl_l5_recorder as H; FEED_SIGNED_CODE names the signed library only) | see docs/DESIGN_feed_V1_6_hl.md section 4 | S02, one definition, a new exchange edits one file | behaviour EQUAL (replay old vs new) | LIVE4 (helper), V1.6 |

## 18. Words used
| word | means |
|---|---|
| gate | BACKFILL_GATE.txt: its first line RUN or PAUSE, read by every batch job |
| recorder state | RECORDER_STATE.txt: the real reading while RESEARCH_ALWAYS_RUN holds the gate at RUN |
| tick | one run of the gatekeeper at `now`: read, decide, write on a change |
| V3, V4 | the backfill gate from the recorder's health (V3, 22 Oct) and the load gate over it (V4, 23 Oct) |
| heavy streams | trade, aggTrade, depth (LAG_STREAMS) |
| calm row | a health row with no stall and inside a 30-row window of at most 15 lag_red |
| entry | a module launchd or a test runs: feed_gatekeeper.py, feed_gatekeeper_v4.py |
| copy | a file in tree/ kept byte-equal to the dev tree (VENDOR.tsv) |

## 19. Risks, open questions, what to revisit
| item | kind | when | who |
|---|---|---|---|
| R1 a tick that raises leaves the gate as it was (it can stay RUN while the gatekeeper is down) | risk (V1.2 behaviour, kept) | an edition on the owner's word | LIVE4 |
| R2 read_machine leaves its file handle to the garbage collector | revisit (no effect seen) | with R1 | LIVE4 |
| R3 FEED-A is still a copy (the lane moved in V1.5, FEED-HL in V1.6) | DONE V1.7 (code/fa_*) | - | LIVE4 |
| R18 a FEED-A websocket frame whose data is not an object (a number, a string) kills the session: the signed _route calls B.unlisted on it before its try (AttributeError, errors_unknown, CONN_ERROR, RECONNECT; the frames after it in the chunk lost); V1.6 behaviour, kept; the replay pins it | risk | a signed edition, on the owner's word | LIVE4 |
| R19 a block a wrapper module registers at run time (the TEST build feed_v16_blocks_ratios) is never sealed: the seal child is the signed main; S10 reads the signed modules only | risk | with the signed edition of DESIGN_feed_V1_7_fa.md 3.4 (block() refuses a stream not in the registry) | LIVE4 |
| R15 a FEED-HL JSON frame that is not an object (a list) kills the session: HLRouter.route calls d.get on it, the connection drops and reconnects, and the frames after it in the same read are lost (V1.5 behaviour, kept; the replay pins it) | risk | a behaviour edition, on the owner's word | LIVE4 |
| R16 FEED-HL's stop during a live read can count one extra drop in its last health row (OSError 9; 3 of 5 VM runs): the replay stops during a held handshake instead; the Mac's twice-equal run is the proof | known nondeterminism | watch the Mac runs | LIVE4 |
| R17 FEED-HL's keep-list is read in tree/team/FEED/release_v17_1/settings (the same file as V1.5) | revisit | when release_v17_1 retires: settings/ (one line in hl_l1_settings) | LIVE4 |
| R6 fd_pulse and fd_recvp99 follow the recorders' copies (S08) | revisit | the FEED-A and FEED-HL editions | LIVE4 |
| R7 feed.sh runs its suites one by one; the rule book's 'tests 3 at a time' (V19 0.20 (3)) is not yet done | revisit | V1.6 (V1.5 kept to the lane for speed) | LIVE4 |
| R8 WRITE LAG never fires: hc_l3_table.write_lag_level is defined and tested, but no cycle calls it (declare_lag_p99_ms is written null), the same in V1.3 (feed_v16_health_proc line 158); found by Serena references 31 Oct | risk (V1.3 behaviour, kept) | its own edition, on the owner's word | LIVE4 |
| R9 the lane's avail_hour computes `parts` (the live parts of H-1, H, H+1) and never uses it (V1.4 behaviour, kept verbatim: it only lists folders) | revisit | a behaviour edition | LIVE4 |
| R10 the seal twin feed_v16_seal inserts its own folder at sys.path[0] when the path holds it in another spelling: a test could then import an OLD copy of a same-named module (found by the V1.5 mutants: the old feed_v17_3_avail.py beside the twin was imported). V1.5: the entry and the tests put abspath-normalised folders on the path, the scenario asserts the file it loaded, and the old copy left the home | done (V1.5) | - | LIVE4 |
| R11 the old health (V1.2) did not publish RECV_P99_2026103110 at 11:00Z (the V1.4 process wrote it at its start, 11:50:22Z), and hour 05 the same before the 06:54Z switch; V1.4 wrote hour 11 on time. Cause not found | open | watch the hourly .ok times | LIVE4 |
| R12 (V1.7: DONE in code/: one registry row; the signed copies proven equal by S10 until the signed edition reads it, DESIGN_feed_V1_7_fa.md 3.4) adding a Binance stream touches up to 15 tables in 7 files, with no single list: feed_v2_recv.py EXCH_TIME and SUFFIX, feed_v2_seal.py's own EXCH_TIME copy (tied only by a test), feed_v2_main.py's stream lists and the REST streams hard-coded, code/hc_l3_table.py STREAMS (a stream missing there is skipped without a word), code/gk_l0_base.py, the lane's --streams in its plist (REGISTER F01; the agent-files helper's notes, file:line) | plan: ONE stream registry the others read, behaviour equal | the FEED-A edition | LIVE4 |
| R13 (V1.7: sealed_streams() = list(BLOCKS), guarded by S10) the hourly seal seals only the signed blocks (feed_v2_main.py list(B.BLOCKS); SEALED_<H>.ok only when every block sealed; an EXCH_TIME row needed): a block added by a wrapper module is recorded but never sealed, so every new stream is a signed-code change | plan: with R12 | the FEED-A edition | LIVE4 |
| R14 (V1.7: DONE for health's sources, the gate's file, render's SERVICES and test_feed_home's count: SERVICE_ROWS) a new exchange is wired by hand in 4 places: health's sources (code/feed_v17_1_health_main.py build), the gate reads FEED-A's health file only (code/gk_l5_tick.py), render's fixed SERVICES of installed templates (bin/render_v1.py), tests/test_feed_home_v1.py's 5 plists | plan: FEED-HL V1.6 is built as the pattern of an exchange recorder; the 4 places become one table | V1.6 and the FEED-A edition | LIVE4 |
| R4 TOOL_CARD.md, TOOL.json, DATA_DICTIONARY.tsv not made | DONE V1.5.2 (with REGISTER.tsv and the guard tests/test_register_v1.py) | - | LIVE4 |
| R5 volat_release/Live/feed/current named LIVE_FEED_V1_0 | DONE 31 Oct 10:19Z: current -> LIVE_FEED_V1_3 (J20265035) | - | LIVE4 |

## 20. Release checklist
- [ ] Every section filled or N/A with its reason; every fact with its source
- [ ] Every requirement of 3.1 has a test that passed (units in the ship job)
- [ ] Guards of 12.3 all pass (S01-S08); 17 + 31 mutants killed
- [ ] Proof of meaning: the 4 real days EQUAL old vs new (both services); a real tick and a real health cycle from the install
- [ ] Performance within 3.2 (N1, N2)
- [ ] Tests from the install with the dev tree and GitHub forbidden: check, units, equal, ISOLATION OK
- [ ] Docs of section 16 up to date in this edition
- [ ] reviews by kind (rule book V19 0.19): a same-output edition, reviewed after the ship; answered point by point
- [ ] RUN_PROOF.md written; the same RELEASE sha16 in home, install and GitHub
