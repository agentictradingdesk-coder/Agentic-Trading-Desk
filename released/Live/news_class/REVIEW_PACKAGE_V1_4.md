# REVIEW_PACKAGE_V1_4: Live/news_class V1.4 (LIVE4 lane FEEDNEWS, 6 Nov 2026; HELD: not released, not installed, no service touched)

Verdict asked: PASS or HOLD for release of LIVE_NEWS_CLASS_V1_4 and the switch of com.volat.news_class.

## 1. What and why
- Owner words: ; 14:11Z take what exists, copy once, never rebuild; 18:33Z factor so no refactor is needed later.
- Finding: live_watch J20270238 and J20270258 (receipts team/LIVE4/homes/live_watch/receipts/run_20270258/RUN.txt): RED
  "com.volat.news_class: dev_tree ... ${HOME_DIR}/dev/TradingPlatform/volat-agent/forensics/knowledge/roster (cmdline)", the service's
  one OUTSIDE read. Verified in the installed plist volat_release/Live/news_class/launchd/LIVE_NEWS_CLASS_V1_2.plist: --rosters names it.
- Change: the service's rosters are a release table, settings/data/roster/ROSTER_20261102.csv, copied once (sha16 61a18d1c8d12bd1e,
  85 coins), listed in settings/data/DATA_MANIFEST.tsv. ROSTER_DIR=settings/data/roster is home-relative: news_class.sh (HOME_REL_KEYS)
  makes it the rendering home's folder, so the plist rendered from the install names LIVE_NEWS_CLASS_V1_4/settings/data/roster. New key
  TEST_ROSTER_DIR: the history rosters the copied tests and the change gate read (never the service). Code: none changed (code/, tree/
  byte-identical to V1.3.1). A missing week keeps last week's list (news_class_run_v1.main roster_for_day: the newest dated on or before
  the day); a new week's list is a new release (REGISTER NC21). Same rule as live_inputs V0.13, live_layer V1.4 and feed V1.9.
- Inputs by kind after the change: ARCHITECTURE.md 5.5 (LIVE news_v1; RELEASE rosters, rules, coin table, reader copies; OWN CLASS_ROOT
  and the calendar copy in volat_store/news_class_v1/for_root).

## 2. Files (dev home team/LIVE4/homes/news_class; sha16 = first 16 hex of sha256; V1_3_1 -> V1_4)
| file | V1_3_1 | V1_4 |
|---|---|---|
| news_class.sh | 22edbff57e021bdf | b6f45c8619c77f5b |
| bin/render_v1.py (docstring only) | cc22ada764edeaca | 3e5dfeeea02e4099 |
| settings/SETTINGS_MAC_MINI.env | 1814e4cdfc606c25 | 80057453629035d7 |
| settings/SETTINGS_EXAMPLE.env | 669facfc0ec664f4 | a9d9d63b3e1a6f22 |
| settings/data/roster/ROSTER_20261102.csv | new | 61a18d1c8d12bd1e |
| settings/data/DATA_MANIFEST.tsv | new | d3cefe900825fbb9 |
| tests/test_news_class_home_v1.py | 05ee0bf0a2ee24ba | 8f8ed00998f6ed5b |
| ARCHITECTURE.md (5.1, 5.5 new, 10, D8) | fb7d2090f3edc599 | 83584deffea045a4 |
| CHANGELOG.md | 3127ce40d8ddb36a | 1f6dfee7d5f06474 |
| REGISTER.tsv (NC21) | dd36a721ef7c7de8 | d18f581d4a8fa2b5 |
| TOOL.json (V1.4) | 1d5f93cbf88cde30 | 980406df295d293b |
| TOOL_CARD.md | 0e408c4e810df1a3 | 6c3dd56ddc879d46 |
| README.md | c15b8afa30f0e3e4 | 3e13bb87d29108bd |
Twins: .twins/*.pre_LIVE4FN_20261106T*; the V1.3 release json moved to .twins (the home check needs the newest json to be the next one).

## 3. Tests and receipts (runner job J20270280, Q_V17; receipts team/LIVE4/notes/feednews_20261106/J20270280/)
- Tests first: the new tests on a copy of LIVE_NEWS_CLASS_V1_3_1 FAIL: H1, D1, M3 (TF_home_on_V1_3_1.txt); on the dev home TESTS PASS.
- Mutants (each on a copy of the dev home): no_home_rel KILLED by H1; roster_outside KILLED by M3; table_edited KILLED by D1.
- units: UNITS PASS, ISOLATION OK (UNITS_RESULT.txt; 16 suites rc 0, TEST1's 37 mutants as before).
- equal vs V1_3_1: EQUAL PASS, 1,799 files byte-identical (the scenario reads TEST_ROSTER_DIR, the same history rosters as before).
- agent files guard with the Live area: AGENT FILES OK, 0 problems, teeth 16 of 16.
- Sandboxed smoke, round 1 (CORRECTED after review R1: the profile was partial. It denied only the dev repo, the runner tree's
  knowledge, the WDBLACK work folders work_FEED and work_ARCH, WDBLACK research and volat_store lab_days; the rest of the runner tree,
  other WDBLACK work folders, SEAGATE8 and other releases stayed readable. The job header's "every OUTSIDE folder unreadable" was more
  than the profile did. The deny-by-default smoke from the INSTALLED folder is in job A, section 7): render from a copy outside the dev tree, --rosters = the copy's settings/data/roster; the
  service entry news_class_run_v1.py ran 1 minute COLD into a test root: rc 0, rows 5,776, items 5,755; its now.json roster_day 20261102.

## 4. Named difference against the running service (V1_2, pid 33776)
The running service read its rosters once at its start (before 2 Nov 07:33Z, when ROSTER_20261102.csv landed), so its now.json says
roster_day 20261026 (J20270280 RESULT.txt). V1.4 starts on the 2 Nov table. The two files hold the same rows (the 2 Nov file is last
week's 85 coins carried forward, its header says so), so the coins found are the same; every new row's roster_sha changes from the
20261026 file's sha16 to 61a18d1c8d12bd1e, as it would have at any restart since 2 Nov.

## 5. Switch needs (LIVE4 after review; never 23:50-00:40Z)
- com.volat.news_class is a LaunchAgent: job A installs V1_4 HELD (home_v1.py publish), proves units and equal from the install,
  renders the plist from the install (news_class.sh render: --rosters LIVE_NEWS_CLASS_V1_4/settings/data/roster), runs the sandbox smoke
  of PROTOCOL 1A rule 2 from the install (CORRECTED after review R1: round 1 listed no smoke for job A; section 7); job B switches it with
  switch_service_v1.py (the way back = the plist installed now, LIVE_NEWS_CLASS_V1_2, written first and used by itself on a failure).
- The restart is COLD (the service's mode): the last 48 h of feed rows are taken as seen, nothing classed twice; a gap of seconds.
- First hour: the pid runs LIVE_NEWS_CLASS_V1_4/code/news_class_run_v1.py; now.json moves and says roster_day 20261102; live_watch shows
  0 OUTSIDE for the label. `current` moves to V1_4 in job A ( order: job A ends with the GitHub copy and current forward
  the service's plist names the exact folder, so current does not change what runs).

## 6. Open, for LIVE4
- Who places next week's list: research makes ROSTER_<monday>.csv in the runner tree's knowledge/roster; a live edition copies it
  (plan finding F7). Until then the 2 Nov list goes on (the agreed rule).
- The macro calendar (volat_store/news_class_v1/for_root, a plain copy made 23 Oct) is the classifier's own store (OWN); a release table
  would be the cleaner home: with the calendar's next edition.

## 7. After review R1 (REVIEW_V1_4_R1.md 550daecfc469edcb, PASS WITH ASKS: one review, then release)
- Ask 2 done: the 57 history rosters copied once into tests/fixtures/roster (MANIFEST_ROSTER.tsv, each sha16; byte-equal to the runner
  tree's files, cmp), TEST_ROSTER_DIR=tests/fixtures/roster (home-relative). The release proves itself with nothing outside it.
- Ask 3 done: the roster in force on a day is ONE function, code/nc_l2_inputs.py:roster_in_force (the service's roster_for_day,
  now.json's roster_day and history_run_v1 each had their own copy); same answers (equal: 1,799 files, 1,261 byte-identical, 538 equal
  but the code identity, now 146444713630d211, 0 different). Test W1: a folder with only 20261102 gives 20261102 for 20261108, 20261109,
  20261116 and 20261101; the 57-week folder gives the Monday its own list and later days the last list.
- Ask 4 ('..' only) done: a home-relative value with '..' is refused (news_class.sh load_settings), test H2.
- Ask 5 done: .twins and tests/.benchmarks moved to team/LIVE4/homes/_twins/news_class_V1_4 (nothing deleted); the review files moved
  aside during the release job; RELEASE_LIVE_NEWS_CLASS_V1_4.json carries 149 files (V1_3_1's 89 + 57 test rosters + the table and its
  manifest), none under a dot folder, no review file, no .pre_ twin. M3 now prints ROSTER_DIR and TEST_ROSTER_DIR.
- Must-fix 1: in job A (below).
- Proof, release job J20270294 (receipts team/LIVE4/notes/feednews_20261106/J20270294): tests first on V1_3_1 FAIL H1, D1, M3, W1, H2;
  dev TESTS PASS; mutants no_home_rel (H1), dotdot_allowed (H2), roster_outside (M3), table_edited (D1) KILLED; week_strict survived
  the first W1 (no case on a Monday that has an earlier list), W1 got the two Monday cases before the release step, and the mutant is
  KILLED on the final bytes (MUT_week_strict_local_*.txt in the notes folder); guard with the Live area OK; equal PASS; release: units
  UNITS PASS, ISOLATION OK, RELEASE_LIVE_NEWS_CLASS_V1_4.json sha16 1f672c7e31d81cc3. pyright 1.1.414 on code/: 0 errors.
- Jobs written for LIVE4 to file (not filed by this lane):
  - job A: team/LIVE4/notes/feednews_20261106/jobs_news_class/job_a_install_nc_v1_4_20270297.sh: HELD install of exactly the json's
    files (sha16 checked, no extra), units and equal from the install (dev repo and GitHub unreadable), render from the install and the
    plist check (only the code path, --rosters and WorkingDirectory move; no current, knowledge or dev repo in it), the new and way-back
    plists with WAYBACK_LINES.txt, then must-fix 1: a deny-by-default read profile (allowed back: metadata, /System, /usr, /bin,
    the python framework, /private/var, /private/tmp, /dev, the install, _feed_ssd, volat_store/news_class_v1, the test root), proven to
    bite on knowledge/roster, an older release and WDBLACK research; the sandboxed render and the service entry 1 minute from the install,
    rc 0 and now.json roster_day 20261102 with tool_sha 146444713630d211 required; then RUN_PROOF.md, the GitHub copy (the owner commits),
    current forward in volat_release and GitHub (relative links, old ones kept).
  - job B: team/LIVE4/notes/feednews_20261106/jobs_news_class/job_b_switch_nc_v1_4_20270298.sh: refuses without job A's PASS; checks the
    install against the json, the plists against job A's sha16s, the switch tool's sha16 and its tests on the Mac; waits for minute 20-40,
    never 23:50-00:40Z; switch_service_v1.py V1.3 with the backup (way back) before the bootout and --watch now.json; a 10-minute start
    watch (more than 2 restarts, a Traceback, now.json stale or not roster_day 20261102 and tool_sha 146444713630d211 = the way back at
    once, no window); the first hour and midnight counted by LIVE4.
- Open (not asked): tests/test_fast_path_v1.py still reads a WDBLACK work_ARCH roster by Mac path (a test input, never the service).
