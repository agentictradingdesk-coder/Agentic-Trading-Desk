# Scope: layer0_selftest_events
Written by the BUILDER, 2026-12-19 UTC, step B1, from ASK.md (Baker's request of 03:33Z, the night lab owner's design of about 04:05Z)
and lab owner ruling 1 of 04:25Z (testlab/rulings/layer0_selftest_events_1.md).

Details the design and the ruling fix:
- It is an edition of one file, run_day_v48.py of LAYER0_V1_2_4 (sha16 e5b6fbf3db3324a3), made by a small staging program. It is not a new
  test program. BASE_DIR, EDITION_DIR and wait_limit_s (int64, seconds, default 600) are arguments.
- Refused before any write: a place to change that is not found exactly once, an EDITION_DIR that is not empty, or one inside BASE_DIR.
- Edition 12 and the first edition 15 test: the stand-in engine writes a marker file right after it has read whether the day is sealed; the
  stand-in second pool ends only after it has seen that marker. The engine's own 60 s limit becomes wait_limit_s.
- Edition 17, GO: GO is written 2 s after the run has logged that the engine waits for GO there. The 2 s count from that event.
- Edition 18, day sealed: GO is written after the run has logged "the second pool ended rc 5 AFTER the seal", a line the gate logs only
  while it waits.
- Edition 18, day not sealed: no GO is written at all. The run gets wait_limit_s as its gate limit and must STOP by itself.
- When wait_limit_s runs out, the test FAILS and its line names the event that never came. Ruling 1, point 4: when the run has already ended
  without the awaited line, the helper may fail the test at once. While the run goes on, the full limit stands.
- Ruling 1, points 1 to 3 (Example 3): the planted wrong program is a staged copy whose gate starts the engine without waiting for GO in every
  run, with nothing else changed. The edition 17 GO test is among the failed ones, the SELFTEST line says FAIL and the code is 4. No count of
  failed tests is expected; the number is only printed.
- Lines 1 to 3926 of the base file stay byte for byte the same. In the new home only run_day_v48.py and its row in VENDOR.tsv change.
- The early stop test of edition 15 (under 25 s) stays as it is unless the planted 10 s delay fails it. Edition 17's "no GO in 3 s" stays.
- No heavy run from 07:00Z until that day's layer 0 log says SELFTEST PASS 117 of 117.

## Job
Copy a released layer 0 home into a new, empty folder with only the self-test part of its run_day file and that file's VENDOR.tsv row changed, so that the five self-tests of editions 12, 15, 17 and 18 each wait for the event they are about, up to wait_limit_s, and a slow Mac no longer fails them.

## Not its job
- It does not drop, skip or loosen a test: all 117 stay, and each of the five still fails on a wrong program planted for it.
- It does not change how layer 0 builds a day, nor the gate itself: only the tests and their stand-in programs change.
- It does not let a day be built after a failed self-test: the job still ends with code 4.
- It does not just make the fixed waits longer: a busier Mac would break those too.
- It does not write in the released home: BASE_DIR is read only.
- It does not release or install the edition, nor move the pins that name the layer 0 home: the TESTLAB seat does, between two builds.
- It does not build a real day, and it reads no stored day and no market data. The two job logs in the request are evidence only.

## Who calls it
The test lab runs the staging program once per edition: the tester to prove it, with planted delays and planted wrong programs, and the TESTLAB
seat to make the next release of layer 0. After the release, layer 0 itself runs the changed self-tests at the start of every build job. Baker,
the requester, who owns the day builds, reads their SELFTEST line to know whether the day may be built.
