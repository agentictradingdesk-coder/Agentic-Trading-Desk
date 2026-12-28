# CHANGELOG: live_watch

## V1.2.5 (27 Nov 2026, LIVE4)
- lw_fast_v3.judge: the text file and the binary sidecars are both judged when both exist (the hour a service switches to binary only keeps a
  text file that stops growing); the newer minute wins. Without it the check would read the stopped text file and call a live export RED.
  Test B4 in tests/test_lw_fast_v3.py.

## V1.2.4 (27 Nov 2026, LIVE4; the owner: no text storage)
- code/lw_fast_v3.py (= v2 + judge_bin): an export with no text file in this hour or the last is judged from the sidecars live_inputs V0_14_2
  writes beside each Arrow part (export_HH.r<run>.last.json: per code its newest minute, rows, non-empty values, lag p50 and max); the same
  age, lag and cells; the line says "binary". `live_watch.sh fast` runs v3. Test tests/test_lw_fast_v3.py (B1-B3).

## V1.2.3 (27 Nov 2026, LIVE4; settings only, code byte-equal to V1.2.1)
- (via coordinator): keep every live metric live. live_inputs coin, ctxm and flush were restarted at 09:37Z, so they are back in
  SERVICES, and the coin and ctxm exports back in FAST (as V1.2.1). fdaoi and hs_trader (stopped) stay out of SERVICES.

## V1.2.2 (27 Nov 2026, LIVE4; settings only, code byte-equal to V1.2.1)
- (via coordinator): the old paper traders fdaoi and hs_trader are stopped, and live_inputs is slimmed: its coin, ctxm and flush
  processes are stopped (no model reads X1.CTC* / X1.CTX* or the flush rule). SERVICES drops com.volat.fdaoi, com.volat.live_inputs_coin,
  com.volat.live_inputs_ctxm, com.volat.live_inputs_flush; FAST drops the live_inputs_coin and live_inputs_ctxm exports. Without this the fast check
  would mark the two stopped exports RED and write ALERT lines to the board every 15 minutes (their restart request files are never acted on:
  the guard reads only RESTART_REQUEST_live_inputs_main.json).



## V1.2.1 (27 Nov 2026, LIVE4; coordinator 07:33Z: an alert must reach a person without an agent session; an auto-restart of live_inputs main)
- code/lw_fast_v2.py (= v1 + two things), used by `live_watch.sh fast`: NOTIFY=macos -> every ALERT / RECOVERED also a macOS notification
  (osascript, the user's session); RESTART_AFTER=<minutes> -> OUT/RESTART_REQUEST_<name>.json after that many RED minutes in a row (the
  monitor stays read-only: the owning service's guard acts on the file). Test tests/test_lw_fast_v2.py (F1-F4). New settings keys NOTIFY, RESTART_AFTER.
## V1.2 (27 Nov 2026, LIVE4; the owner via coordinator 07:16Z: improve the existing monitors so freshness and lag per input are checked every minute and alert fast)
- Why: on 26-27 Nov live_inputs main fell 2 h behind from ~21:35Z and stopped at 04:28Z; the hourly run judged exports by the newest KNOWN_AT
  (late rows kept it fresh), first went RED at 05:05Z, and its 21-22 chronic independence REDs hid the new one; nothing alerted.
- New: code/lw_fast_v1.py and `live_watch.sh fast`: every minute (LaunchAgent com.volat.live_watch_fast, launchd/com.volat.live_watch_fast.plist.template),
  per export of the FAST list: lag = known_at - as_of and age of the newest as_of, cells present; RED twice in a row = ALERT to OUT/ALERTS.tsv and
  the BOARD file, again every 15 min while RED, RECOVERED when clear. New settings keys FAST and BOARD. Test tests/test_lw_fast_v1.py (F1-F3).
- The hourly run is unchanged (its service stays on V1_1_3 until it is switched).
## V1.1.3 (7 Nov 2026, LIVE4 lane WATCH; release LIVE_LIVE_WATCH_V1_1_3)
Why: LIVE4 03:45Z 7 Nov, from the 03:05Z run (RED 111): two kinds of false RED. (1) com.volat.livelayer_shadow 11 RED, all from its
settings_shadow.json key outside_roots[0..10]: that key is the DENY list the layer refuses at start (ll_l1_inputs.py), not paths it
reads. (2) com.volat.feed_avail_v17_3_5 1 RED for its own --out ${DATA_DRIVE}/research/current/feed_avail, the lane's own output by
decision D-IN3 (Live/feed LIVE_FEED_V1_9 ARCHITECTURE 5.5). Real outside reads stay RED (live_inputs V0_12_7, feed V1_8_2 roster).
- DENY_KEYS=tool|key: a settings key of that tool holding its deny list; its paths are said in one NOTE line with their count, not
  judged (lw_l3_rules.deny_key; only that tool, only that key or key[i]). Mac: live_layer|outside_roots.
- OWN_OUTPUTS=labelpattern|/folder|decision: GREEN class OWN_OUTPUT for the labels of the pattern only, that folder and what is inside
  it only (classify_path now takes the label). Mac: com.volat.feed_avail_*|${DATA_DRIVE}/research/current/feed_avail|decision D-IN3.
- Tests first: TestV113FalseRed (7 tests) fail on the V1.1.2 code; one proves a real read under a deny root still REDs, one that the
  same key of another tool still REDs. 10 mutants added (79).
- Proof J20270530 (Mac, 04:39:54Z, two read-only live runs back to back): RED rows 109 -> 95, outside paths 101 -> 89; livelayer_shadow
  12 -> 0 (11 deny entries said), feed_avail 2 -> 0; live_inputs 4 x 23 and feed_v2 2 unchanged; 12 findings gone, 0 new.

## V1.1.2 (6 Nov 2026, LIVE4 lane WATCH; release LIVE_LIVE_WATCH_V1_1_2, installed and current J20270278, hourly LaunchAgent J20270334)
Why: review R3 (REVIEW_R3.md 4b012d326b82a7b8, PASS WITH ASKS on V1.1.1, which LIVE4 installed as released). Tests first: 3 fail on the
V1.1.1 code (receipts/r3_tests_first/); 2 mutants added (69).
- R3-A1: every URL inside a token is read first (URL_IN: it ends at a space, ',', ';' or a ':' that starts the next path) and taken
  out; the rest is cut at ':', ',', ';', so a path beside a URL in a list value is judged ('/a/lab_days:https://h/v1' gives /a/lab_days).
- R3-A2: the text glued to a one-letter flag is taken as written ('-Ifoo/usr/lib' is the relative foo/usr/lib under the working
  directory, no longer /usr/lib); '--' gives the text after the dashes when it holds a '/'; '-1/2' and '-W' give nothing (flag_path).

## V1.1.1 (6 Nov 2026, LIVE4 lane WATCH; release LIVE_LIVE_WATCH_V1_1_1, installed J20270273)
Why: LIVE4 20:1xZ (from the live layer lane): all 18 AMBER stale codes of the first V1.1 runs were empty rows (NaN) the producers mark
stale (THIN_FEED, TRADES_HOLE, as in research); no row with a number was stale. The stale rule now counts a stale VALUE only when the
value column is a number (lw_l2_readers.is_value); stale rows without a value are one NOTE, by code and reason (the setting column,
'no reason in the export' when empty). Tests first: 3 fail on the V1.1 code (receipts/staleval_tests_first/); 3 mutants added (67).
The V1.1 release json (bae86030144c6fc3, made at 20:06Z before this ask) moves to .twins/ by the kit; it was never installed.

## V1.1 (6 Nov 2026, LIVE4 lane WATCH; the fixes of review R1 HOLD, REVIEW_R1.md 05871d455c663e50; release HELD)
Why: R1 found outside paths reported GREEN or not judged (M1-M4), the owner's 'only values stale' rule not checked (M5), docs claiming
more than the code (M6), and 12 asks. LIVE4 decisions: band_table_day older than yesterday after 03:00Z is RED; the STATUS key is
band_table_day=YYYYMMDD. Tests first: the 54 new tests on the pre-R1 code: 23 fail (receipts/r1_tests_first/).
- M1 every path judged as written (absolute, normalised, firmlink prefix off) and as real (realpath); relative values joined to their base.
- M2 launchd arguments always judged with the command line; the settings files both name are read (live_inputs' SETTINGS_service.env).
- M3 periodic services judged from their plist when not running.
- M4 ENV_IGNORE removed: every env value judged (plist and process env, PATH entry by entry); ENV_NOTE values said in a NOTE line.
- M5 the stale rule (STALE, STALE_WINDOW_S, BAND_CODES); band rule: T-2 only before 03:00Z, then RED; an old STATUS line AMBER.
- M6 README, SCOPE, TOOL_CARD, ARCHITECTURE say exactly what is judged; SUMMARY says 'paths seen now'.
- A1 RELEASE_RE + RELEASE_*.json; A2 _feed_ssd narrowed to its live subfolders; A3 temp folders NOTE; A5 process env (ps -E, path pairs
  only); A6 a replay needs its own --out and --state; A7 RUN_BUDGET_S and lsof -b -w (J20270246: same names); A8 OUT/latest + HISTORY +
  changes/; A9 tests for NO_LSOF, SETTINGS_UNREADABLE, STATE_UNREADABLE, timeouts; A10 unwatched labels NOTE; A11 one level of .json/.env
  said in the docs; A12 settings path as argv in check, DAEMON_DIR in settings, NOTE when a release is not current, the absence check.
- 60 mutants killed.
- review R2 (REVIEW_R2.md 84da1ceafb3bf40c, PASS WITH ASKS), in the same edition; tests first (4 fail on the code before:
  receipts/r2_tests_first/): R2-A1 file: and scheme:/// URLs judged (only network URLs, scheme://host/..., skipped), a path glued to a
  flag (-I/a, -L~/x) judged; R2-A2 the real form from the text as written (os.path.realpath before normalising: '<link>/..' goes to the
  target's parent, a file not yet created under a link judged by its parent); R2-A3 ${HOME_DIR}/volat_store/live_watch in ALLOW_LIVE.
  64 mutants killed. Release: bin/lw_release_v1.py and the vendored kit bin/home_v1.py (VENDOR_PLAN.tsv, PATCHES_V1.json, VENDOR.tsv);
  `live_watch.sh release`.

## V1.0 (6 Nov 2026, LIVE4 lane WATCH; DRAFT, release HELD)
New tool. Why: ; 18:30Z band table rule; PLAN_LIVE_247_20261106 s5 (watch row).
- code by layer: lw_l1_settings, lw_l2_readers, lw_l3_rules, lw_l4_report, lw_l5_main; one settings file.
- tests first on planted outputs (40 tests), real outputs of J20270230 as fixtures; 32 mutants killed; the area agent-file guard (teeth 12 of 12).
- after the first real run J20270237: ENV_IGNORE (HOME of FEED-A and FEED_DISKS of health were read as outside paths: false readings);
  live_inputs exports without a header read by the export contract's column (was the file mtime).
- proof: J20270237 (Mac: check OK, 40 tests OK, 30 of 30 mutants then); J20270238 final bytes: check OK, UNITS PASS (40 tests, 32 of 32 mutants, guard 0 problems), one real run 0.27 s, 27.9 MB, exit 2 RED (REVIEW_PACKAGE_V1_0.md).
