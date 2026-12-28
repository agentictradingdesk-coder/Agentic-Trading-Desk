# Scope: release_name_8digits
Written by BUILDER4, 2026-12-19 UTC, step B1, from ASK.md (baker's request of 11:00Z, the night lab owner's design of about 11:15Z)
and lab owner ruling 1 of 12:50Z (testlab/rulings/release_name_8digits_1.md).

Details the design and the ruling fix:
- The file changed is run_day_v48.py of LAYER0_V1_2_4 (sha16 e5b6fbf3db3324a3 in the design), the one that runs. The request names
  run_day_v49.py, which was never released.
- One line of behaviour changes: line 2732, the run name that release_paths() accepts. It is `y`, a job number of exactly 5 or exactly 8
  digits, and the 6-digit day. Any other length gives an empty list; test runs with 9-digit numbers in work_DB2 must stay.
- The other checks of release_paths() stay: the name's last six digits must be the day D, and a link is never followed.
- release_day() and release_sweep() stay as they are, line 2777 included: the sweep goes on seeing 5-digit names only (design, meaning 3).
- The program's own test, selftest_cut20(), is extended with 8-digit names.
- Example 1: 3 folders removed for y20274663261218. Example 2: 3 folders removed for y12345251021, as before the change: 5-digit job numbers
  still work (ruling 1). Example 3: an empty list and nothing removed, because the name is not that day's.
- Anything that removes folders is tested on planted trees only. The real work_DB2 is only listed, through release_paths(), never through
  release_day() (design, meaning 5). It holds folder names, no market data, so R12 is set aside for those names only (meaning 6).

## Job
Make layer 0 remove a published day's check cache and packs-link folders again when the job number in the run name has 8 digits, as it still does when it has 5.

## Not its job
- It removes nothing new: only the folders release_paths() already names, and only for a published (PASS) day.
- It never removes the published files, the test day, the pickles, raw data, or anything behind a link.
- It does not clean days that are already built: the sweep at the start of a run is not widened. Older days go through Tidy, with a yes file
  for each list.
- It does not guess a run name from folder names: it takes the name the job passes.
- It is not a second cleaner, and it changes nothing in how a day is built, checked or published.
- It does not edit the release folder of LAYER0_V1_2_4, which is read only.
- It does not make or install the next layer 0 release, move fingerprints, or change the dev copies of run_day_v48.py and run_day_v49.py:
  the TESTLAB seat does.
- It does not prove the first real night: baker checks that night's RELEASE line after the install, and the release does not wait for it.

## Who calls it
The nightly layer 0 job calls it once, right after it publishes a day, and writes the number of folders removed and the GiB held only there in
the log's RELEASE line. Nobody decides on that answer: the lab owner reads the space it frees, and baker, the requester, reads the line of the
first night after the install.
