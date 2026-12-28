# CHANGELOG: Live/feed (newest first)

## V1.10.6 (4 Dec 2026, LIVE4)
- After V1.10.5 the availability lane still peaked at 8.4-11 GB on a bookTicker hour (pid 55014, 18:50Z): the re-seal twin read each live part
  through _stamped_batches, which takes R.follow_declared(..., finished=True), a list of every declared batch of the part (1.6 GB a
  bookTicker part), and the mimalloc pool kept freed blocks.
- av_l0_base.stamped_batches reads one declared batch at a time (same fsync lines, same R.read_declared_batches, same order and columns) and
  is installed as S16._stamped_batches for the lane only; the released twin (tree/) is unchanged. feed_v17_3_avail sets
  ARROW_DEFAULT_MEMORY_POOL=system before pyarrow is imported.
- tests/avail/test_streamparts_v1.py (S1-S4; fails on V1.10.5): planted parts equal the old reader's batches; a 330 MB part holds 8 MB of
  arrow memory at once (old 318 MB).

## V1.10.5 (4 Dec 2026, LIVE4; V1.10.4 held)
- The V1.10.4 code unchanged. The equal gate: av_scenario_old now runs the old edition unbounded too (FEED_AVAIL_MAX_HOURS=99, FEED_AVAIL_MAX_S=99999), as av_scenario_new; V1.10.3 has the hour budget, so release job 20276743 compared 1 hour against 5 and stopped. LIVE_FEED_V1_10_4 stays installed and held.

## V1.10.4 (4 Dec 2026, LIVE4)
- The availability lane (com.volat.feed_avail_v17_3_5) held 13 GB (16.6 GB resident) at 17:30Z on bookTicker 2026120415: av_l5_process
  built keyset(signed) and keyset(twin), two Python sets of (symbol, u) tuples, 15-28 M rows each, every hour, 15-25 min. av_l2_inputs.
  key_counts gives the same four numbers (keys signed, keys avail, missing, extra) on arrow columns: distinct rows by group_by (a null is its
  own value, as in a set: a flag column per key), differences by left anti joins; a key column that is not integer or string, or types that
  differ, falls back to the sets. Real hour bookTicker 2026120413: (21724722, 21724722, 0, 0) as AVAIL.tsv, 4.4 s, peak footprint 2.1 GB.
- Test tests/avail/test_keycounts_v1.py K1-K4 (fails on V1.10.3: K1).

## V1.10.3 (3 Dec 2026, LIVE4; = V1.10.2, held: its equal gate ran the old lane scenario with the budget binding (13 differences); feed.sh equal now runs the new lane with the budget not binding (FEED_AVAIL_MAX_HOURS 99, MAX_S 99999): 23 of 23 files identical. )
- Why: the availability lane (com.volat.feed_avail_v17_3_5, every 900 s) ran 73 min and held 16 GB: --auto took every pending sealed hour
  (3 of them, bookTicker ~40 M rows each) in one run and waited in its load pause without limit.
- Code: feed_v17_3_avail.py main only: one run does at most FEED_AVAIL_MAX_HOURS hours (default 1, the oldest pending) and starts no new
  stream-hour after FEED_AVAIL_MAX_S seconds (default 780), a load pause included; the rest is the next run's. 'BUDGET' lines say what was left.
  The seal twin and the side files are unchanged.
- Test: tests/avail/test_avail_budget_v1.py B1-B3 (fail on V1.10.1), 3 of 3 mutants killed; in feed.sh units.
- Service: the lane's LaunchAgent moves from LIVE_FEED_V1_9/code to this edition; the old agent com.volat.feed_avail_v17_3_3 (team/FEED
  release_v17_3_2, failing, exit 78) is booted out and its plist moved aside (remove the old copy).

## V1.10.1 (27 Nov 2026, LIVE4; via coordinator: the recorder gate keeps measuring and reporting the recorder's lag
but never holds a research, build or test job; only the RAM guards hold jobs)
- Why: RECORDER_STATE.txt read PAUSE from 14:21Z on 27 Nov (receive lag under research load); the build thread's data steps, mem guards and
  LIVE4's switch jobs wait on it, so the recorder's lag stopped the day's builds.
  the recorder's own lag is fixed by its redesign (separate thread), not by holding jobs.
- Code: gatekeeper only. code/gk_l0_base.py RECORDER_HEALTH ('RECORDER_HEALTH.txt'); code/gk_l5_tick.py tick_v4 with RESEARCH_ALWAYS_RUN:
  the real reading (same V3/V4 rules, same reason) goes to <GATE_DIR>/RECORDER_HEALTH.txt as OK or WARN, its 5 calm minutes follow it
  (read_health), and RECORDER_STATE.txt always reads RUN ('V4 jobs never held by the recorder (its health: RECORDER_HEALTH.txt)').
  BACKFILL_GATE.txt unchanged (RUN while the flag exists, as since 24 Oct). FEED-A, FEED-HL, health and lane code unchanged.
- Tests: tests/gatekeeper/test_ticks_v1.py: the RESEARCH_ALWAYS_RUN test now expects RECORDER_HEALTH WARN and RECORDER_STATE RUN, and a new
  test (a planted V1.10 PAUSE becomes RUN; health WARN until calm); both fail on V1.10's code (GK_CODE=LIVE_FEED_V1_10/code), pass here.
- Change gate: equality_gate_v1.py --declared-v1_10_1 maps the new output back (RECORDER_HEALTH -> RECORDER_STATE, OK/WARN -> RUN/PAUSE)
  and requires every new RECORDER_STATE.txt to read RUN: the 3-hour scenario vs V1.10, 45 of 45 files byte-identical after the mapping
  (plain byte compare: 4 files differ, exactly the declared ones).
- Readers: anything that wants the recorder's real state reads RECORDER_HEALTH.txt (OK/WARN); RECORDER_STATE.txt is for job gates (always RUN).
- Way back: point com.volat.feed_gatekeeper back at LIVE_FEED_V1_9/code/feed_gatekeeper_v4.py (its plist before the switch is kept).


## V1.10 (26 Nov 2026, LIVE4; D004, the owner via coordinator 16:33Z: everything the offer models read live; the faster Hyperliquid book)
- Why: Hyperliquid's websocket l2Book pushes only every ~12 s (tested 26 Nov 16:4xZ: a fresh connection, 5 coins, with and without nSigFigs:
  12.0-12.4 s); the research book (node l2Book files) is ~0.3 s old at a minute end. The info endpoint's l2Book answers a fresh book per call.
- Code: FEED-HL only. code/hl_l0_base.py BOOK_POLL_COINS (BTC ETH SOL HYPE ZEC), BOOK_POLL_LEAD_S 0.3, BOOK_POLL_TIMEOUT_S 2, BOOK_POLL_CONN 'HLREST';
  code/hl_l5_recorder.py HLRecorder._book_poller: one info l2Book call per coin, all at once (a fixed pool of 5 threads), BOOK_POLL_LEAD_S
  before each minute end, parsed by the signed hl_book block and written as hl_book rows with src 'rest', conn 'HLREST', req_sent_ns.
  10 weight a minute of Hyperliquid's 1,200. No new block, no seal change, FEED-A, health, gate and lane code unchanged.
- Smoke (26 Nov, a test root, 5 coins, 200 s): 30 rest rows, book age at the minute end 0.73-0.82 s with a 0.6 s lead (0.3 s now), no
  book time after the minute end; the websocket hl_book rows unchanged beside them.
- Switch: FEED-HL only (LaunchAgent, release job), way back the V1_9 plist.
## V1.9 (6 Nov 2026, LIVE4 lane FEEDNEWS; TEST, HELD until review; 14:11Z take what exists, copy once)
- Every input of the five services is LIVE, RELEASE or OWN (ARCHITECTURE.md 5.5); live_watch J20270238 and J20270258 named four OUTSIDE reads.
- The coin roster is a release table: settings/data/roster/ROSTER_20261102.csv, copied once from the runner tree's knowledge/roster
  (sha16 61a18d1c8d12bd1e, 85 coins: the list FEED-A and FEED-HL run on today), listed in settings/data/DATA_MANIFEST.tsv. ROSTER_DIR is
  home-relative (settings/data/roster); feed.sh makes it absolute (HOME_REL_KEYS), so the installed release reads its own copy. The
  signed reader (feed_v2_main.roster_symbols) takes the newest list dated on or before today: a missing week keeps last week's list; a
  new week is a new release (REGISTER F27). Same coins as now: no behaviour change while the week of 2 Nov runs.
- The gatekeeper service reads no folder of the old recorder: the entry takes no --health-dir (it named _feed_ssd/journal_feed/health,
  retired 30 Oct; read only as V3's fallback when FEED-A's health file was stale or missing, where it always said PAUSE since the folder
  is gone) and ticks tick(None, gate). A stale or missing FEED-A health file still PAUSEs; the reason now names health_<D>.jsonl instead
  of feed_<D>.jsonl (the only visible change). render drops the pair (DROP_ARGS); the settings key JOURNAL_HEALTH is gone. V3's
  fallback stays in the library for V3's entry and the planted scenarios (equal stays EQUAL).
- The lane's TMPDIR moves from ${DATA_DRIVE}/judge_scratch/work_FEED/tmp (a work folder, empty: the lane spills into AVAIL_OUT/_spill)
  to AVAIL_LOGS/tmp (_feed_ssd/feed_avail_logs/tmp, the lane's live folder). Its output folder stays (decision D-IN3, ARCHITECTURE 5.5).
- Tests first (fail on V1.8.3): tests/gatekeeper/test_ticks_v1.py V19NoJournal (4); tests/test_feed_home_v1.py R9, H1, D1, M2; 2 gate
  mutants (journal_without_folder, entry_passes_a_journal). REGISTER F27, F28; TOOL.json 1.9; pyright receipt remade (0 errors).
- Switch needs: FEED-A (root, the owner: INSTALL_FEED_A_V1_9.txt, WAYBACK_FEED_A_V1_9.txt), FEED-HL, health, gatekeeper, lane (release job,
  each with its way back): REVIEW_PACKAGE_V1_9.md.
- After review R1 (REVIEW_V1_9_R1.md e89d7c4d763da0ad, PASS WITH ASKS; one review, then release): A1 the gatekeeper with no
  journal decides on ONE read of FEED-A's file (a PAUSE at once when it is missing or stale; the first build could fall into V3's journal
  branch if FEED-A wrote the file between two reads), test V19NoJournal.test_no_journal_file_written_between_two_reads_still_pauses and
  mutants journal_without_folder, race_reads_twice; A6 M2 checks AVAIL_OUT by the installed lane's full --out path; A7 feed.sh check
  prints the roster in force today (the recorder's rule), the empty docs/switch folder left out; A2 ruling: the roster stays a release
  table, a new week is a new release of each tool, no tool reads knowledge/roster after its switch (ARCHITECTURE D-IN1, REGISTER F27).
  The switch texts (M1, M2) and the window checker live in team/LIVE4/notes/feednews_20261106/switch (not in the release).

- LIVE_FEED_V1_8_3 (2 Nov 2026, RELEASE): pages only, code byte-identical to LIVE_FEED_V1_8_2.
## V1.8.2 (1 Nov 2026, LIVE4 V72; TEST)
- V1.8.1 (J20265820) stopped at equal, as a new stream must: read by hand, the differences are the hl_bbo rows, 16 sealed streams and the bbo subscriptions. The release job now requires differences only in those named files and the lane EQUAL. Code as V1.8. LIVE_FEED_V1_8_1 stays HELD.

## V1.8.1 (1 Nov 2026, LIVE4 V72; TEST)
- V1.8 (J20265814) stopped at units: the pyright receipt and two register rows named the old state. LIVE_FEED_V1_8 stays HELD, never current. Code as V1.8. Receipt rerun with pyright 1.1.403 on the Mac.

## V1.8 (1 Nov 2026, LIVE4 V72; on the owner's yes, 16:43:59Z)
- FEED-HL records Hyperliquid's bbo as a new stream hl_bbo: its l2Book pushes every 5.4 s (J20265765), bbo about 0.13 s (J20265772); paper fills on replay need it. One registry row, one signed block, 4 subscriptions a coin. A side with no order is null. FEED-HL switches by job; the seal knows the stream only once FEED-A runs this edition (the owner's root paste).

## V1.7 (31 Oct 2026, LIVE4; TEST; FEED-A by the template, behaviour EQUAL; the ONE stream registry, R12-R14)
- FEED-A, the Binance futures recorder (com.volat.feed_v2_v17_2d18), left tree/team/FEED/release_v17_2 for code/ by layer: fa_l0_base,
  fa_l1_settings, fa_l2_inputs, fa_l3_refill, fa_l3_router, fa_l4_store, fa_l5_recorder; the entry code/feed_v17_2_main.py (name kept;
  V1.6's main is fa_l5_recorder.twin_main). Moved verbatim (tests/fa/verbatim_v1.py: 48 as they were, 6 with named substitutions, 22
  listed, 0 unexplained). The signed recorder library and the hourly seal child stay exact in tree/team/FEED/code; the pulse and RECV
  formats are code/fd_pulse.py and fd_recvp99.py (the same bytes FEED-A wrote with). Step 0 (MAP_FEED_A.md): only
  release_v17_2/feed_v17_2_main.py left the home (_moved_aside_V1_7, its VENDOR_PLAN row dropped); the other release_v17_2 files stay
  (the anchor suites load them; S08).
- THE STREAM REGISTRY code/fa_l0_streams.py (R12, R13, R14): one Stream row per stream (18) and one Service row per service (5); health's
  STREAMS and LAG_JUDGED, the gate's heavy and ignored streams and health file, the health's recorder sources, render's SERVICES and the
  lane's --streams READ it (the same values; twins .pre_HELPER_20261031T160951Z). The signed tables (feed_v2_recv, feed_v2_seal,
  feed_v2_main, feed_v2_read, the blocks; the RECV hook copies) are not edited: guard S10 (tests/fa/test_registry_v1.py) compares 35
  copies with it and fails on one difference; R13: sealed_streams() is list(BLOCKS), the list the seal child seals. What a signed
  edition changes to read it: docs/DESIGN_feed_V1_7_fa.md section 3.
- Proof: the moved suites run on code/ (tests/fa/test_fa_moved_v1.py: 28), 18 gap tests, 42 mutants all killed, the REPLAY (the entry
  against a scripted Binance websocket of 9 connections and planted REST answers on one planted clock, the seal child a real process on
  it; 13 runs) old (V1.6 release_v17_2) vs new EQUAL: 81 files, 75 byte-identical, 6 equal but PID and MEMORY (checked); twice EQUAL;
  gate teeth 23; replay teeth 8 of 8. The other services' scenarios old vs new EQUAL (gatekeeper 28/28, health 37 = 35 + 2 code identity,
  lane 23/23, FEED-HL 25 = 22 + 3 PID/MEMORY). pyright 0 on code/; S01-S09 and S10 green; the agent files guard green.
- Switches: FEED-A (root, -10 s gap): INSTALL_FEED_A_V1_7.txt and WAYBACK_FEED_A_V1_7.txt. Health and the gatekeeper read the
  registry now (their code bytes changed, behaviour EQUAL): each needs its own switch to run V1.7's code (MERGE_NOTES_V1_7.md); FEED-HL
  and the lane: same bytes. Built by a LIVE4 helper; merged by LIVE4.

## V1.6 (31 Oct 2026, LIVE4; TEST; FEED-HL by the template, behaviour EQUAL)
- FEED-HL, the Hyperliquid recorder, left tree/team/FEED/code/feed_hl_v1.py and release_v17_1/feed_v17_hl_main.py for code/ by layer
  (hl_l0_base .. hl_l5_recorder; the entry code/feed_v17_hl_main.py, name kept). The signed recorder library stays exact in
  tree/team/FEED/code; the keep-list is read where V1.5 read it. The 3 old files moved out of the home (homes/_twins), their VENDOR rows dropped.
- Tests in tests/hl/: the moved test (import lines only), 24 gap tests, 33 mutants (all killed), the REPLAY (the recorder's own entry
  against a scripted websocket and a planted listing on one planted clock: 5 coins, 3 channels, 8 malformed frames, an unknown coin,
  4 reconnect kinds, 9 health rows, 7 refusals) old vs new and twice, byte-equal but PID and MEMORY; its teeth (16 gate cases, 8 planted
  behaviour changes); verbatim (16 moved as they were, 6 with named substitutions, 24 listed). Guard S09: nothing moved aside is imported.
- A new exchange recorder is a copy of hl_ (ARCHITECTURE 6.8, docs/DESIGN_feed_V1_6_hl.md section 7; REGISTER F06 rewritten, F19-F23).
- Bug found, not fixed (R15): a JSON frame that is not an object drops the session. Built by a LIVE4 helper; merged by LIVE4.

## V1.5.2 (31 Oct 2026, LIVE4; TEST; docs and a guard, no code change)
- (the team's pattern: UI2's REGISTER.tsv and guard G15). New agent files: REGISTER.tsv (18 rows F01-F18: add a Binance stream
  an exchange, a health rule or a disk, a gate rule, a lane stream; read a sealed hour; why the gate paused; why health is AMBER ...),
  TOOL.json (paths by settings key, the 7 commands, the 5 services, 14 outputs), TOOL_CARD.md, DATA_DICTIONARY.tsv (92 fields, each
  meaning sourced to its module). The Live area's AGENTS.md and PLAYBOOK.md (in ~/volat_release/Live and GitHub Trading/Live,
  identical).
- tests/test_register_v1.py (guard R1-R7, its own teeth): every file, function and test those files name exists; TOOL.json's commands
  are feed.sh's, its version feed.sh's VERSION, each service's kind and root what its plist says; feed.sh units runs it
  (agent_files_guard; R7, the area pages, from the install in the release job). Made by a LIVE4 helper; it caught a stale test path
  and the version on its first run against V1.5.1.
- ARCHITECTURE.md R12-R14: what makes adding a stream or an exchange slow today (one stream touches up to 15 tables in 7 files; the
  seal knows only the signed blocks; an exchange is wired in by hand in 4 places): the plan is ONE stream registry, in the FEED-A
  edition (behaviour equal).

## V1.5.1 (31 Oct 2026, LIVE4; TEST)
- V1.5's release job J20265166 stopped at units (nothing after it moved; LIVE_FEED_V1_5 stays HELD, never current): tests_v17's
  test_v17_3_1_read.py imports test_v17_3_avail.py as its fixture (subclass) and V1.5 had moved that test to tests/avail. V1.5.1 moves
  test_v17_3_1_read.py there too (path lines only, and its one use of the lane's hash: V1.4's AV.sha16 is av_l0_base.file_sha16);
  feed.sh units runs it as av_test_v17_3_1_read; VENDOR_PLAN drops its row. Lesson: before moving a test, search who imports the TEST.
  Everything else is V1.5.

## V1.5 (31 Oct 2026, LIVE4; TEST; plan team/LIVE4/wip/REFACTOR_20261031/PLAN.md)
- The AVAILABILITY LANE by the template, behaviour EQUAL (the refactor). Its code left
  tree/team/FEED/release_v17_3_2/feed_v17_3_avail.py for this home's code/, by layer: av_l0_base, av_l1_settings, av_l2_inputs,
  av_l3_rules, av_l4_store, av_l5_process; the entry keeps its name (code/feed_v17_3_avail.py) and its main. The seal twin it uses
  (feed_v16_seal.py, feed_v16_read.py) stays an exact copy in tree/team/FEED/release_v17_3_2 (the recorders' format).
- Moved verbatim (tests/avail/verbatim_v1.py: 12 as they were, 13 listed, 0 unexplained): main's options and refusals are
  av_l1_settings' parse, refusal, streams_of (the same texts); V1.4's sha16 is file_sha16 (guard S02: fd_recvp99.sha16 hashes bytes).
- Behaviour EQUAL to V1.4: tests/avail/equality_scenario_v1.py (6 runs: twins, a role B part, late rows within the day and across
  midnight, NO_LIVE_PARTS, a changed signed file, an hour without .ok, the load pause, the refusals) and equality_gate_v1.py (23 files
  byte-identical; --teeth 9 planted cases; --real for a real hour: written_utc only); feed.sh equal adds one real hour of the 3 small
  streams and check_avail_exact_v1.py on the new side files.
- Tests: test_v17_3_avail.py moved from tests_v17 to tests/avail/ (path lines only); new test_avail_gaps_v1.py (10 tests); 21 mutants
  (run_mutants_avail_v1.py), all killed. FOUND by the mutants: the seal twin puts its own folder first on sys.path when the path holds it
  in another spelling, so a test imported the OLD lane beside it: the entry and the tests now put abspath-normalised folders on the path,
  the scenario asserts the file it loaded, and the old copy left the home (R10).
- render: the lane's plist runs code/feed_v17_3_avail.py with WorkingDirectory code/ (test G1); its --code-sha16 argument kept.
  VENDOR_PLAN: the lane's 3 rows left (moved to homes/_twins/feed/removed_V1_5_<stamp>); PATCHES_V1.json: the moved test's patch left
  with it (its FEED_TEST_SCRATCH line is now this home's own text): 2 patches left.
- pyright: code/ (gatekeeper + health + lane) 0 errors (docs/receipts/PYRIGHT_code.txt; extraPaths: the twin's folder and the signed code).
- Docs: ARCHITECTURE.md (the lane in every section it touches; R9-R11), README, SCOPE, TOOL_CHECKLIST, this entry.
- Install: the lane only, switched by a job with its own way back (a periodic LaunchAgent: the switch tool's --periodic check).

## V1.4 (31 Oct 2026, LIVE4; TEST; plan team/LIVE4/wip/REFACTOR_20261031/PLAN.md, feed_V1_4_wip/README_V1_4_WIP.md)
- The HEALTH service by the template, behaviour EQUAL (the refactor). Its code left
  tree/team/FEED/release_v17_1_1 for this home's code/, by layer: hc_l0_base, hc_l1_settings, hc_l2_inputs, hc_l3_table, hc_l3_rules,
  hc_l4_store, hc_l5_process; the entry keeps its name (feed_v17_1_health_main.py). The pulse and RECV formats are two feed-wide
  libraries, fd_pulse.py and fd_recvp99.py, byte for byte feed_v16_pulse.py and feed_v16_recvp99.py (guard S08 keeps them equal to the
  recorders' copies). Made by build_hc_v1_4.py from V1.3's files (verbatim slices; rebuilt byte-identical by LIVE4 V71).
- One table: no run-time `HP.H = H1` swap (D-HC1). The code identity in RECV_P99 .ok is code_sha16 of code/ (D2, D-HC2): the one byte
  old and new differ by, checked by the gate. Health.cycle: the disk read, the alert line and the HEALTH_NOW write call L2's and L4's
  functions; 2 asserts and 1 local typed for pyright.
- Behaviour EQUAL to V1.3 (feed.sh equal, tests/health/: equality_scenario_v1.py, equality_gate_v1.py, verbatim_v1.py: 32 moved as they
  were, 23 listed, 0 unexplained); planted faults in the scenario make the gate say NOT EQUAL.
- Tests: the 4 health tests moved from tests_v17 to tests/health/ (import lines only); new test_health_gaps_v1.py (9 tests, pass on
  V1.3's copies too); 31 mutants on the health's code/ (run_mutants_health_v1.py), all killed; S08; the scenario twice byte-identical.
- pyright: code/ (gatekeeper + health) 0 errors (docs/receipts/PYRIGHT_code.txt; V1.3's health had 5).
- render: the health's plist runs code/feed_v17_1_health_main.py with WorkingDirectory code/ (test G1). VENDOR_PLAN: the health's 16 rows
  left; PATCHES_V1.json: the DISKS patch left with its file (now hc_l1_settings.py, the same lines). 3 patches left.
- Docs: ARCHITECTURE.md (the health in every section; H1-H11, D-HC1..6, R6, R7), README, this entry. ERRATUM of V1.3: FEED-A, FEED-HL
  and avail run from LIVE_FEED_V1_0, not V1_2 (same bytes).
- Install: the health only, switched by the release job with its own way back (rule book V19 0.20 (5)).

## V1.3 (31 Oct 2026, LIVE4; TEST; plan team/LIVE4/wip/REFACTOR_20261031/PLAN.md)
- The gatekeeper first (one service an edition).
- The gatekeeper's code left tree/team/FEED/code (feed_gatekeeper.py V3, feed_gatekeeper_v4.py V4: copies) for this home's code/, by
  layer: gk_l0_base, gk_l1_settings, gk_l2_inputs, gk_l3_rules, gk_l4_store, gk_l5_tick; the entries keep their names and V1.2's public
  names (feed_gatekeeper.py, feed_gatekeeper_v4.py). V3's decision is one function both ticks call (v3_decision): V4 no longer swaps V3's
  read_gate and write_gate for a call. One tail reader (read_last). decide_v4: two lines typed for pyright, the same tests.
- Behaviour EQUAL to V1.2 (feed.sh equal: planted rules, readers, 180 ticks across midnight with the flags, the entries' refusals, and
  the recorder's health of 27-30 Oct); verbatim_v1.py lists every changed definition with its differing lines.
- Tests: V3's and TEST2's moved to tests/gatekeeper/ (path lines only); new test_ticks_v1.py (10: V4's tick, the flags, midnight);
  guards S01-S07 (tests/test_structure_v1.py); 17 mutants on code/ (run_mutants_gate_v1.py); the scenario twice byte-identical in units.
- pyright 3 -> 0 errors on the gatekeeper (docs/receipts/PYRIGHT_code.txt, checked by S07 against code/'s sha16s).
- render: the gatekeeper's plist runs code/feed_gatekeeper_v4.py (test G1). VENDOR_PLAN: the gatekeeper's 7 rows left; PATCHES_V1.json:
  its patch left with it (FEED_V2_HEALTH from the environment is gk_l1_settings.py, the same line).
- ARCHITECTURE.md rewritten from ARCHITECTURE_TEMPLATE_V1 (20 sections). Install scope: the gatekeeper only; the other four services
  stay on LIVE_FEED_V1_2 (unchanged copies).

## V1.2 (31 Oct 2026, LIVE4; TEST; plan team/LIVE4/wip/RELEASE_ONLY_20261031/PLAN.md)
- The gate folder
  (RECORDER_STATE.txt, BACKFILL_GATE.txt, the flags, gate_log.tsv, gate_machine_v4.tsv, the gatekeeper logs) moved out of the dev repo
  (team/FEED/stops) to the feed's data folder _feed_ssd/feed_gate, in one step (renamex_np RENAME_SWAP; test J20264695); the old
  name stays as a link to it, so every seat's reader keeps working. settings: GATE_DIR=.../_feed_ssd/feed_gate (was
  .../TradingPlatform_repo/.../team/FEED/stops). The gatekeeper's plist (--gate, logs) renders from it.
- test M1 in tests/test_feed_home_v1.py: the Mac settings name no path in the dev repo (FAILS on V1.1: GATE_DIR).
- Carries V1.1 unchanged (health PROCESS DOWN limits per process). Install scope: gatekeeper and health (health was waiting for
  its V1.1 install, sent 30 Oct 18:12Z; V1.2 replaces it). FEED-A, FEED-HL and avail stay on their release (no change for them).

## V1.1 (30 Oct 2026, LIVE4; TEST; plan team/LIVE4/wip/LIVE_V1_1_20261030/PLAN_V1_1.md)
- health: PROCESS DOWN limits per process (feed_v16_health_proc 714edaf0 -> 5178622f, dev twins .pre_LIVE4_20261030T174306Z): FEED-A
  keeps 30 s AMBER / 90 s RED (its 5 s pulse); FEED-HL 90 s / 180 s: it writes no pulse, only one health row a minute, so 30 s read
  AMBER for ever ('PROCESS DOWN/FEED-HL' AMBER since 27 Oct 07:40Z). New test tests_v17/test_v17_1_2_health_hl_limits.py (3 tests,
  all 3 FAIL on V1.0) in units.
- `submit units` wrote '# WRITES_200: 200' and '# 2000_200: 2000': the runner refuses a job without '# WRITES_MB: <integer>'. Now
  '# WRITES_MB: 200' and '# MEM_MB: 2000'; test J1 in tests/test_feed_home_v1.py (FAILS on V1.0's feed.sh).
- settings: RENDER_DIR=${HOME_DIR}/volat_release/Live/feed/rendered (V1.0 named ~/live_run, never made; the 30 Oct switch rendered
  with launchd/SETTINGS_MAC_MINI_RENDER.env instead).
- home kit V1.1 (STRATEGY: bin/home_v1.py d3301ab2, bin/path_scan_v1.py 86096d88, tests/test_home_kit_v1.py 997d6a73): twins in
  .twins/, one RELEASE json at the top (older ones in .twins/), install/current/github commands.

## V1.0 (30 Oct 2026, LIVE4; TEST)
- 13:10 Berlin: the three home scripts now come from the home kit (team/RESEARCH/tools/home_kit, same bytes as before) and its tests
  (tests/test_home_kit_v1.py, 28 checks) run in units; `submit` takes the job's claim number and files <claim>_judge_LIVE4_feed_*.job.sh,
  checking feed.sh's sha16 at the job's start; PATH_ALLOW names the kit test's 5 planted texts.
- After QUANT's review (11:24:07Z): FEED_V2_HEALTH and FEED_DISKS missing now REFUSE the start (DISKS=NONE watches none); `release`
  needs FORBID, UNITS PASS and ISOLATION OK; test_v17_3_avail's scratch is FEED_TEST_SCRATCH inside the run folder (patched).
- After the agent review (FAIL, 5 blockers): gate V4 tests run under pytest rooted in the home; labcore/jobgate.py copied (GATE patched
  to LABCORE_GATE); a suite whose log shows no test FAILS; test S4 gives DISKS; render keeps every key of the installed plists and
  writes to RENDER_DIR (stable, never a run folder); check fails a python without numpy/pyarrow/pytest; more variables unset; OUT must
  be absolute; TMPDIR in the run folder; submit files .part in IN and checks feed.sh's sha16 at the job's start; LZ4_BIN setting.

- First home. Copies (VENDOR.tsv) of the five services as installed on 30 Oct (J20264055: launchd plists and processes), found by
  their import closures with the production python (import_closure_v1.py, jobs 20264056-58) plus hand-found files.
- Recorder content = release_v17_2 (RELEASE_V1_7_2.tsv 2c3074a3: main 15c92388 with the re-anchor every health tick, anchor c8804c51).
- Patches (machine path -> setting): feed_gatekeeper.py FEED2_HEALTH -> env FEED_V2_HEALTH; feed_v17_1_health_main.py DISKS -> env
  FEED_DISKS; check_avail_exact_v1.py's sys.path -> this home's code folder; test_v17_3_avail.py SCRATCH -> FEED_TEST_SCRATCH;
  labcore/jobgate.py GATE -> LABCORE_GATE.
- Own code: feed.sh, bin/render_v1.py, tests/test_feed_home_v1.py.
