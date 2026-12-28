# live_watch (Live) V1.1.3: the hourly proof that the live side is independent and fresh

V1.2.5 (27 Nov 2026): when an hour has both a text file and binary sidecars (the hour a service switches to binary only), the newer minute wins (lw_fast_v3.judge).
V1.2.4 (27 Nov 2026): the minute check reads an export with no text file from the typed binary's sidecars (live_inputs V0_14_2: no text storage; code/lw_fast_v3.py).
V1.2.3 (27 Nov 2026): settings only: live_inputs coin, ctxm and flush back in SERVICES and FAST (keep every live metric); fdaoi and hs_trader stay out.
V1.2.2 (27 Nov 2026): settings only: the stopped services (fdaoi, hs_trader, live_inputs coin, ctxm, flush) are out of SERVICES and FAST.
V1.2.1 (27 Nov 2026): the fast check also raises a macOS notification for every ALERT / RECOVERED (NOTIFY=macos) and writes OUT/RESTART_REQUEST_<name>.json after RESTART_AFTER RED minutes, for the owning service's guard.

V1.2 (27 Nov 2026): a once-a-minute lag check beside the hourly report: `bash live_watch.sh fast <settings>` (LaunchAgent com.volat.live_watch_fast): per export, lag = known_at - as_of and the newest as_of's age; two RED minutes = an ALERT line in OUT/ALERTS.tsv and the BOARD file (hb/LIVE4.txt), RECOVERED when clear.

LIVE4 lane WATCH, 6-7 Nov 2026. Paper research only: nothing trades. Asked) and PLAN_LIVE_247_20261106 s5 (the watch row).

## What it does
One read-only run, one line per finding, the verdict first. Exit 0 GREEN, 1 AMBER, 2 RED (3 the watch failed).
1. Independence: for every live launchd service (SERVICES in the settings), running or not: every path of its launchd arguments,
   working directory, stdout and stderr paths and plist environment, and of the .json and .env settings files its arguments name; when
   it runs also of its command line, its process environment (path values only) and its open files at that moment (`lsof -b -w -Fn`).
   Each path is judged as written (made absolute, normalised, the macOS data-volume prefix taken off) and as real (links followed):
   it must be inside its own release folder, its tool's own launchd/ or rendered/ folder, a live store or the system. A shared temp
   folder and the ENV_NOTE values (HOME, SSH_AUTH_SOCK, FEED_DISKS of feed health) are said in a NOTE line. Anything else is RED with
   the path and where it was found. V1.1.3: a settings key that holds a tool's DENY list (DENY_KEYS: live_layer's outside_roots, the
   folders the layer refuses at start) is not a read: its paths are counted in one NOTE line, not judged; a lane's own output folder
   outside the live stores (OWN_OUTPUTS: the feed availability lane's ${DATA_DRIVE}/research/current/feed_avail, decision D-IN3)
   is GREEN for that lane only, that folder only. A path the service opens is always judged. Not seen: a file opened and closed between two runs, child processes (the sandbox smoke of each
   release proves those).
2. Freshness: each tool's newest output (live layer export rows and the Live cache, live_inputs exports, fdaoi TICK lines, the
   recorder's newest sealed hour, the news now.json files) against two bars. Stale: in the live layer export's last 10 minutes, any
   code that is not a band code with a stale value (a stale row whose value is a number) is AMBER, the codes named (the
   band values are the only values stale); stale rows without a value (empty rows the producers mark stale) are a NOTE with their reason.
3. The band table rule (LIVE4 decision): band_table_day (the data day the table was built) of yesterday is GREEN
   the day before only until 03:00Z, then RED; while the live layer does not print band_table_day=YYYYMMDD: NOTE NOT YET MEASURED.
4. Restarts: each service's pid and launchd runs against the previous run (its own STATE file), and its last exit.

## How to run it
```
bash live_watch.sh check settings/SETTINGS_MAC_MINI.env
bash live_watch.sh units settings/SETTINGS_MAC_MINI.env
bash live_watch.sh run   settings/SETTINGS_MAC_MINI.env
bash live_watch.sh read  settings/SETTINGS_MAC_MINI.env <run folder>
bash live_watch.sh submit settings/SETTINGS_MAC_MINI.env run <claim>
bash live_watch.sh release settings/SETTINGS_MAC_MINI.env LIVE_LIVE_WATCH_V1_1_3
```
On the Mac only (launchctl, lsof). A run judged again from its own outputs: `run <settings> --from-dir <OUT>/latest/RAW.txt --out <x>
--state <y> --now <UTC>` (a replay never writes the live OUT and STATE). Each run stays inside RUN_BUDGET_S (60 s).
As a service: the LaunchAgent com.volat.live_watch runs `live_watch.sh run` hourly at minute 5 from the exact release folder (its plist
and way back: ${HOME_DIR}/volat_release/Live/live_watch/launchd/); a new edition repoints the plist, it does not follow `current`.

## Inputs and outputs
Inputs: launchd, ps, lsof, the tails of the live stores (ARCHITECTURE.md 5.1). Outputs: OUT/latest/ (REPORT.txt, FINDINGS.tsv,
RAW.txt; replaced each run), OUT/HISTORY_<YYYYMM>.tsv (a line a run), OUT/changes/ (runs whose non-GREEN set changed) and the STATE file
(DATA_DICTIONARY.tsv). Every machine path and every allowed root: settings/SETTINGS_MAC_MINI.env.

## Files
TOOL_CARD.md (one page), TOOL.json (every command), REGISTER.tsv (how to add or change anything), DATA_DICTIONARY.tsv (every field),
ARCHITECTURE.md (the design, decisions, the hourly service), SCOPE.md, CHANGELOG.md.
