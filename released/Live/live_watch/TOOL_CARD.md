# TOOL_CARD: live_watch (Live) V1.1.3

V1.2.5 (27 Nov 2026): when an hour has both a text file and binary sidecars (the hour a service switches to binary only), the newer minute wins (lw_fast_v3.judge).
V1.2.4 (27 Nov 2026): the minute check reads an export with no text file from the typed binary's sidecars (live_inputs V0_14_2: no text storage; code/lw_fast_v3.py).
V1.2.3 (27 Nov 2026): settings only: live_inputs coin, ctxm and flush back in SERVICES and FAST (keep every live metric); fdaoi and hs_trader stay out.
V1.2.2 (27 Nov 2026): settings only: the stopped services (fdaoi, hs_trader, live_inputs coin, ctxm, flush) are out of SERVICES and FAST.
V1.2.1 (27 Nov 2026): the fast check also raises a macOS notification for every ALERT / RECOVERED (NOTIFY=macos) and writes OUT/RESTART_REQUEST_<name>.json after RESTART_AFTER RED minutes, for the owning service's guard.

V1.2 (27 Nov 2026): a once-a-minute lag check beside the hourly report: `bash live_watch.sh fast <settings>` (LaunchAgent com.volat.live_watch_fast): per export, lag = known_at - as_of and the newest as_of's age; two RED minutes = an ALERT line in OUT/ALERTS.tsv and the BOARD file (hb/LIVE4.txt), RECOVERED when clear.

Edition: V1.1.3 (LIVE_LIVE_WATCH_V1_1_3: deny-list settings keys and a lane's own output folder are no longer counted as outside reads; V1.1.2 before it).

**Answers:** every hour, with one line per finding: is every live service, running or not, independent (each path of its launchd
arguments, working directory, log paths and plist environment, of the .json and .env settings files its arguments name, and when it
runs of its command line, process environment and open files, judged as written and as real, stays inside its own release folder, a
live store or the system; a tool's deny-list key (DENY_KEYS) is said with its count, not judged; a lane's own output folder
(OWN_OUTPUTS, with its decision) is GREEN for that lane only), is each tool's newest output fresh, are the band values the only stale values (stale rows with a number; empty stale rows said apart), is the live layer's band
table day on time, and did a service restart since the last run.
**Does not answer:** whether the values are right (each tool's own tests and `equal`); files a service opened and closed between two
runs, or its children's files (the sandbox smoke of LESSONS 11 proves that, before a release); the health of the recorder's streams
(feed health); its own absence (LIVE4 reads the HISTORY file).
**Runs as:** the LaunchAgent com.volat.live_watch, hourly at minute 5, from the exact release folder (plist and way back in
Live/live_watch/launchd/; a new edition repoints the plist); also by hand or as a runner job. Read only: launchctl list and print, ps, lsof, the tails
of the live stores. It never touches a service, launchd or a release folder.
**Read its output with:** `live_watch.sh read <settings> <OUT>/latest`: REPORT.txt, the verdict first (`LIVE_WATCH <UTC> RED|AMBER|GREEN`),
then the RED, AMBER, NOTE and GREEN lines; FINDINGS.tsv the same as a table (columns: DATA_DICTIONARY.tsv); HISTORY_<YYYYMM>.tsv a
line a run; changes/ the runs whose non-GREEN set changed.
**Levels:** GREEN fine; NOTE said, not judged (NOT YET MEASURED, temp folders, ENV_NOTE values, deny lists); AMBER look; RED bad. Exit: `run` 0 GREEN, 1 AMBER, 2 RED, 3 failed.
**Commands:** `bash live_watch.sh check|units|run|read|submit|release <settings> ...` (check, units, read, submit, release: 0 done, 2 refused, 3 failed; release writes RELEASE_<NAME>.json after units, never installs).
**The allowed roots, the services, the bars:** one file, `settings/SETTINGS_MAC_MINI.env` (every key: `settings/SETTINGS_EXAMPLE.env`).
**Add or change something:** `REGISTER.tsv` (one row per task: the files, the functions, the test, what never to do); every file and
field it writes: `DATA_DICTIONARY.tsv`; every subcommand exact: `TOOL.json`. The guard `tests/test_register_v1.py` (run through
`tests/test_register_lw_v1.py` by units) fails when any of them names a file, a function or a test that is not there.
