# REVIEW_V1_4_R1: Live/news_class V1.4 (remove the OUTSIDE roster read)

VERDICT: PASS WITH ASKS. 1 must-fix (before the switch, inside job A), 5 asks. The change itself is right: the service reads no OUTSIDE folder any more.

Reviewer: LIVE4_REVIEW (independent, did not write it), 6 Nov 2026 ~22:00Z. Skills loaded: engineering:code-review, engineering:architecture, engineering:debug.
Read: REVIEW_PACKAGE_V1_4.md; the dev home; diff -rq against LIVE_NEWS_CLASS_V1_3_1 (current); job J20270280 (job script in Q_V17/DONE, log, every receipt);
live_watch run_20270258 RUN.txt; installed plist launchd/LIVE_NEWS_CLASS_V1_2.plist; PROTOCOL_LIVE_V1.md 1A; AGENTS.md Independence.

## Defects

1. MUST-FIX (before the switch, in job A): the sandbox smoke does not make every OUTSIDE folder unreadable, as rule 2 asks.
   - Evidence: SANDBOX_PROFILE.txt denies only the dev repo, the runner tree's knowledge/, WDBLACK work_FEED and work_ARCH, WDBLACK research, volat_store/lab_days.
   - Still readable: the rest of the runner tree (team/, testbed/, orch1_*/), the rest of ${HOME_DIR}/dev (venvs), every other WDBLACK work folder
     (work_LIVE5, work_TEST1: named in code defaults), /Volumes/Expansion and SEAGATE8 (paths_v1.py STORE default, reader link translation),
     other tools' release folders.
   - The job header ("every OUTSIDE folder unreadable") and package 3 ("the WDBLACK work folders ... unreadable") claim more than the profile does.
   - Package 5 job A lists install, units, equal, render, but no sandbox smoke. PROTOCOL 1A: "The proof: the sandbox smoke of rule 2, in job A".
   - Fix: in job A, run the service entry (1 minute, test root) and the render from the INSTALLED LIVE_NEWS_CLASS_V1_4 folder. Use a deny-by-default profile:
     deny ${HOME_DIR}/dev, /Volumes, ${HOME_DIR}/volat_store, ${HOME_DIR}/volat_release. Then allow back only _feed_ssd, the V1_4 folder,
     volat_store/news_class_v1, the python framework and the smoke's own root. Prove the profile bites first, then fix the two claims.

2. ASK: the release's own tests still depend on an OUTSIDE folder.
   - Evidence: SETTINGS_MAC_MINI.env TEST_ROSTER_DIR = the runner tree's knowledge/roster. units, equal and check need it (news_class.sh lines 81, 109, 144, 149).
   - The service does not read it. But job A's "units and equal from the install" would fail if research moves or edits that folder.
   - It is small (57 ROSTER_*.csv, 1.1 MB). Copy it once into the release (for example tests/fixtures/roster plus a manifest with sha16),
     as the 14:11Z law says, and point TEST_ROSTER_DIR there. Then the release proves itself with nothing outside.

3. ASK: no unit test for the rule "a missing week keeps last week's list".
   - Code reading confirms the rule: news_class_run_v1.main roster_for_day picks the newest roster dated on or before D, else the first.
     With only ROSTER_20261102.csv, every day after it gets that list, and now.json roster_day stays 20261102.
   - But no test covers it. roster_for_day is nested in main(). The scenario and kit tests use their own copies, and D1 checks only the reader.
   - Add one fixture case: a folder with only 20261102, D = 20261109 and 20261116, expect the 2 Nov list.

4. ASK: the render does not prove "the exact folder, never current" through a symlink.
   - Evidence: news_class.sh uses pwd -P, which resolves the real folder, so a render via current/news_class.sh names LIVE_NEWS_CLASS_V1_4. That part is right.
   - But H1 compares against os.path.abspath, which keeps a symlink. So H1 would FAIL if run through current, and nothing asserts "no 'current' in the plist".
   - Add one case: render via a symlink to the home, and assert --rosters, the code path and WorkingDirectory are the real folder.
   - Also: a home-relative value with '..' (ROSTER_DIR=../../x) is accepted and can leave the home. Refuse '..' in HOME_REL_KEYS values.

5. ASK: release hygiene.
   - home_v1.py release_files skips only __pycache__, .git and .pytest_cache. So RELEASE_LIVE_NEWS_CLASS_V1_4.json would carry .twins/ (17 backups,
     including a settings twin naming the old OUTSIDE roster), REVIEW_PACKAGE_V1_4.md and this review.
   - V1_3_1 shipped 89 files and no .twins. None of these files are read, but keep the release clean: move them out or skip them, as V1_3_1 did.
   - M3's label prints ROSTER_DIR where it says "TEST_ROSTER_DIR" (TF_home_on_dev.txt: "TEST_ROSTER_DIR settings/data/roster"). Print the right value.

6. ASK (after the switch): LIVE_SYSTEM_FLOW.md row 42 still says "RED X2: --rosters = the runner tree's knowledge/roster".
   - Update it to RELEASE settings/data/roster when the switch lands, with live_watch's 0 OUTSIDE receipt.

## Checks, with evidence

(1) No OUTSIDE read is left in the service: TRUE.
- Plist: the smoke render (SMOKE_plist.txt) gives --rosters = <copy>/settings/data/roster.
  Diffed key by key against the installed V1_2 plist: the same 12 keys and values, apart from ProgramArguments[2] (code), [8] (rosters) and WorkingDirectory.
- Rendered settings: ROSTER_DIR=settings/data/roster. news_class.sh line 35 makes it $HOME_DIR/... with HOME_DIR = pwd -P (line 15).
- Code defaults: --rosters is required=True (no default). code/ and tree/ are byte-identical to V1_3_1 (diff -rq: no file under them differs).
  The reader's paths_v1 FOR and STORE defaults are not used, because --for-root and packs (<root>/packs) are passed. That is unchanged code.
- FOR_ROOT holds plain files (MACROCAL_V3/V4.csv), no links (checked).
- Missing week: see defect 3. The code is right, but untested.
- live_watch run_20270258: news_class has "42 paths seen now, 1 outside", and that one is the knowledge/roster cmdline. V1.4 removes it.

(2) The roster copy is exact: TRUE.
- sha256 of the source runner-tree knowledge/roster/ROSTER_20261102.csv equals the copy (61a18d1c8d12bd1e...), and cmp says identical.
- 85 data rows plus a header; the manifest says 85.
- Its rows are byte-equal to ROSTER_20261026.csv (diff without # lines: equal), as its header and package 4 say.
- DATA_MANIFEST.tsv names the file, sha16, rows, source and copied_utc. REGISTER NC21 says how a new week is added.

(3) Tests first, mutants, EQUAL, sandbox: TRUE, apart from defect 1.
- Tests first: TF_home_on_V1_3_1.txt FAILs H1, D1 and M3 (D1 with FileNotFoundError). TF_home_on_dev.txt is 0 failing.
- Mutants: no_home_rel is KILLED by H1, roster_outside by M3, table_edited by D1 (MUT_*.txt). Each patch was asserted as applied once.
- EQUAL 1799/1799 means what the package says: the same scenario, with the same TEST_ROSTER_DIR history rosters, through byte-identical code.
  So it proves the code path unchanged, not the roster change. The roster change is proven by D1, by the smoke's now.json roster_day 20261102,
  and by the 2 Nov rows equal to the 26 Oct rows (same coins). The roster_sha change is named in package 4.
- Sandbox: "bites" was proven first, and the service entry ran rc 0 (rows 5,776). The profile is partial (defect 1).

(4) Render and switch: TRUE.
- The plist names the rendering home's real folder (pwd -P), never `current`, once rendered from the installed V1_4.
- Only the code paths and the roster path change (key-by-key diff above).
- render_v1.py changed its docstring only (diff). The way back (the V1_2 plist) is written first.

(5) Docs: TRUE AND PLAIN.
- ARCHITECTURE 5.1, 5.5, 10 and D8, CHANGELOG, README, TOOL_CARD, REGISTER NC21 and TOOL.json match the code.
- No em dash or en dash in any changed file, the package, the settings or the manifest (grep).
- The only overclaim is the sandbox one (defect 1).
- All 13 sha16 in package 2 recomputed: all match.
