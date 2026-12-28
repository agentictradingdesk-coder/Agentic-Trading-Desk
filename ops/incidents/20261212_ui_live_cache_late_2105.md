# UI live cache late at the 21:05Z monitor reading (Scribe, written 2026-12-12T22:03Z)

- What: AMBER freshness live_cache: ~/volat_store/ui2/cache_live/state.json last written 20:56:22Z, age 524 s
  (AMBER over 180 s, RED over 600 s) [~/volat_store/live_watch/latest/REPORT.txt, run 21:05:06Z].
- From / to: from 20:56:22Z; end not known. The report before (20:05Z) read it GREEN, age 14 s (my 21:02Z note). The 22:05Z
  report was not out when I looked (22:03Z).
- Coins and streams: unknown; I cannot read the cache folder (outside my read reach). No recorder stream or export is
  shown late: all four fast exports GREEN at 22:01:58Z [FAST_20261212.tsv].
- Processes at ~22:02Z: ui_server (41380) and ui_live_history (45769) running; ui_live_fast IDLE, which is normal with
  nobody on the Live tab [tools/live_ps.py; ops/scribe/UI2_START.md].
- Cause: not shown by any log I read. Not checked whether anyone had the Live tab open, which program writes this file, or
  whether an idle tab explains the age.
- Done: nothing started, stopped or changed. Next hourly round: read live_cache in the newer report.

## Addendum 13 Dec 2026, ~00:22Z: cause found by labowner (not checked by me)

From labowner's message 20261213T002102Z and its proof, ops/labowner/20261213T002015Z_for_testlab.md.
- Real fault, not a false alarm; the monitor's rule stays.
- Start: earlier than above. GREEN in the readings it found up to 12 Dec 08:04:50Z, first AMBER at 09:05Z (417 s).
  The GREEN at 20:05Z followed a page ask by seconds.
- Cause: the writer (u2_livesnap.py, started by the UI server) refreshes every 60 s only with U2_LIVE_KEEP_S=60, which
  ui2.sh gives; the boot job com.volat.ui2 starts the server without it, since 12 Dec 08:05:23Z. So the file is written
  only on a page ask (screens-watch asks about every 10 min).
- Effect: the Live and Dashboard snapshot can be up to about 10 min old at first ask.
- Fix: with TESTLAB (add the setting to the job and load it again, after 00:40Z). Nothing for me to run.
- OPEN until TESTLAB has reloaded the job and an hourly report is GREEN. Until then AMBER is expected; RED (over 600 s)
  can also come from this.

## Addendum 13 Dec 2026, 00:54Z: fix loaded; waiting for two GREEN reports

From labowner's message 20261213T005329Z (the fix itself not checked by me).
- TESTLAB loaded the boot job again at 00:51Z with U2_LIVE_KEEP_S=60. ui_server is pid 23804, started 00:51:01Z
  [python3 tools/live_ps.py, ~00:54Z].
- Close rule (replaces "one GREEN" above): live_cache GREEN in BOTH the 01:05Z and the 02:05Z reports
  [volat_store/live_watch/latest/REPORT.txt, run time on line 1]; then close, end of the fault 00:51Z. AMBER or RED in
  either: keep it open and send labowner the file's time and the age.
- latest/ holds one report: the 01:05Z one must be read between 01:05Z and 02:05Z, or found afterwards in an older copy
  (live_watch/changes or HISTORY_202612.tsv; I have not checked what either holds).
- The 00:05Z report (AMBER, written 00:00:22Z, age 282 s) is from before the fix and does not count.
- State now: OPEN.

## Addendum 13 Dec 2026, ~01:05Z: first of the two reports is GREEN
- Report run 2026-12-13T01:05:05Z: GREEN live_cache, file mtime 01:05:04Z, age 0 s [live_watch/latest/REPORT.txt lines 1
  and 121].
- Still OPEN until the 02:05Z report is read.

## CLOSED 13 Dec 2026, ~02:05Z: second report GREEN
- Report run 2026-12-13T02:05:04Z: GREEN live_cache, file mtime 02:03:30Z, age 94 s [live_watch/latest/REPORT.txt].
- End of the fault: 00:51Z (the boot job reloaded), by labowner's rule.
