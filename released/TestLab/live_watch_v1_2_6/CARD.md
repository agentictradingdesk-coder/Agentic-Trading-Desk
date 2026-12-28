# live_watch_v1_2_6: tool card (LIVE_WATCH_V1_2_6_V1_0)

## What it does
The same as live_watch V1_2_5 with one change: the fast check (code/lw_fast_v3.py) "also judges how full each live file is, from the cell counts it already writes ("cells N of M")", giving "AMBER when one line of a file is under 90 % of that file's usual fill" and "RED when two lines in a row are under 50 % of it" (ASK.md, Job).

## Command
`python3 -B src/lw_fast_v4.py <settings env> (live, once a minute, as lw_fast_v3.py of LIVE_LIVE_WATCH_V1_2_5: the same settings file, plus FILL_AMBER, FILL_RED, FILL_WINDOW_H, FILL_MIN_LINES). Replay: python3 -B src/lw_fast_v4.py --replay <settings env> <day YYYYMMDD> <out tsv>: re-judges every stored line of OUT/FAST_<day>.tsv for fill (history from OUT/FAST_<day-1>.tsv and OUT/FAST_<day>.tsv by time stamp) and writes the re-judged lines to <out tsv>; the ask: "Replayed on FAST_20261215.tsv, the outage lines give AMBER then RED and every other line keeps its level".`

## Inputs
Not parquet: the ask names the stored text lines (ASK Data it reads: ${HOME_DIR}/volat_store/live_watch/FAST_20261215.tsv). Live: the export sidecars and hour files lw_fast_v3.py already reads (unchanged), and OUT/FAST_<today>.tsv and OUT/FAST_<yesterday>.tsv, UTC days from the run clock. Each FAST line, as stored (real row: "2026-12-15T00:00:27Z<TAB>GREEN fast live_inputs_coin: newest as_of 00:00:00Z: age 28 s, lag p50 12.5 s max 12.5 s, cells 63595 of 73015 (lag AMBER over 90 s, RED over 300 s; age + 60 s; binary) ${HOME_DIR}/volat_store/livelayer_shadow/export_coin/day=20261215/export_00.r20261212T173150_71294.last.json"): field 1 time, text YYYY-MM-DDTHH:MM:SSZ UTC, the time of the check; field 2: level (GREEN/AMBER/RED, padded to 5), the word fast, the live file name before the colon, the why text with "cells N of M" (N, M int counts of cells), and the path. A line with no "cells N of M" (the "no row" and "no export file" REDs) gives no share and is left out of the history. Settings (key=value): FILL_AMBER float share (0.90), FILL_RED float share (0.50), FILL_WINDOW_H int hours (24), FILL_MIN_LINES int (30).

## Outputs
One line per live file per run, appended to OUT/FAST_<day>.tsv exactly as V1_2_5 writes it (time<TAB>level fast name: why path), where level is now the worst of the lag, age and fill levels, and the why text ends with "; fill N of M = x of usual y" (x = share/usual to 2 places, y = usual to 3 places, ruling 1 (a) "export fill 50 of 50 = 1.27 of usual 0.786"), or "of usual 1.000 (fixed: K lines of history, under FILL_MIN_LINES)". STATE_FAST.json, ALERTS.tsv, the board line, the notification and the restart request work as in V1_2_5 on the new level. Replay writes the same line form, one per stored line, to <out tsv>. Text lines, not parquet: the ask says the alarms of Tidy and the lab owner read these same lines (ASK Who uses it), so their form stays.  Key columns: time, name (the live file name): one line per live file per check time.. Receipt: none: a live monitor (V1_2_5 has no receipt), each FAST line is its own record; the why text names usual, share and the lines of history used..

## Limits
Real days: yes: any day, the newest FAST file and the one before it, read from OUT of the settings (${HOME_DIR}/volat_store/live_watch/FAST_<day>.tsv); history is the lines with time t, now - 24 h <= t < now, over both day files by time stamp (ruling 1 (b)).. Imports: glob,json,numpy,os,re,subprocess,sys,time. Mutation survivors: lw_fast_v4.x_judge_bin__mutmut_25 // lw_fast_v4.x_live__mutmut_67 lw_fast_v4.x_judge_bin__mutmut_25: changes only which sidecar wins when two sidecars hold the same code at the same as_of_us minute, the contract says newest minute per code and gives no tie rule, and the sidecars come in glob order which the OS does not fix, so neither choice is wrong and no test can pin it

## Tests
tests/ (pytest). Pass lines: {"tests": "every test passes", "coverage": "every line of src/ is run by a test (100%)", "planted_faults": "every planted fault is caught, or named with its reason", "speed": "the tester's speed test passes", "chance": "on shuffled input the judge sits at its chance line (when the tool has one)", "real_days": "the verdict on real days passes in both halves; a FAIL stays a FAIL"}. Judge: tests.

## How to change
A change is a new edition through the test lab's keeper and release_testlab.py; never edit an installed edition.

## Owner
the owner (asked 7 Dec 2026). Built by builder2, tested by tester2,
kept by the TESTLAB seat.
