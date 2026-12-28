#!/usr/bin/env python3
"""day_build_v59.py: THE ONE DAY BUILD, edition 59 (TREE, 20 Oct 2026, kanban Y2 W1; ARCH 14 rev 22, 22a): the year HOME's edition 58
(L0_y52f11 day_build_v58.py f5cf9febb298c89e, LAYERS W1 item 1, LAB1 14:46:39Z ruling (2)) with exactly this change: in run() and in
run15 (the pool member), after the writer is set, DB2_DIRECT=1 calls l0b_direct_v1.install(W1) (team/YEARBUILD; paths from
DB2_DIRECT_PATHS): the member writes BASE.<G> + TAIL.<G> into the day's stage (l0b_write_v3), and v2's text only for the groups other
members read (KEEP_TEXT); a forced root still forces the l0b root of its manifests. Unset: edition 58 exactly. The close on a direct day
is the next change (LAYERS, W2). Installed into the home by its own installer (make_home_l0_v4), never edited in place.
Below: edition 58's text. day_build_v58.py: THE ONE DAY BUILD, edition 58 (E1R for the JUDGE, 7 Oct 2026; FOR E1R 18:33:44Z, THE CHAIN'S NEW DAYS). PAPER F258.
Edition 57 (code/day_build_v57.py a60958ac10d51412) with exactly this change:
  (L) A NEW DAY: a version <D>_<tag> of a day whose first folder volat_l0b/<D> holds no SEAL_<D>.tsv (never built, or an unsealed folder)
      builds every member in force and reuses nothing (a NOTE line says so); edition 27's plan stopped there ('is not sealed: the day
      command builds it'). With DB2_FROM (a named version to reuse from) the stop stays.
  EDITION_OF_COMMAND 58, and the builder's name in the view, list, record, table and orphan texts. Nothing else of edition 57 changes.
Edition 57's text: day_build_v57.py: THE ONE DAY BUILD, edition 57 (E1R for the JUDGE, 7 Oct 2026; FOR ALL 17:53:49Z (1), A PREP MEMBER'S TEST POOL). PAPER F258.
Edition 56 (code/day_build_v56.py d61114e8a089d13c) with exactly this change:
  (J) A PREP MEMBER'S TEST POOL: 'pool <D> --test <t> --only <P,...>' keeps a member of kind prep when --only names it (edition 25's test
      mode dropped every prep member, so PREP_SHAPE and the PREP_LVF_* rows had no 1-member test pool on the builder in force); without
      --only, or a prep not named there, as edition 56.
  EDITION_OF_COMMAND 57, and the builder's name in the view, list, record, table and orphan texts. Nothing else of edition 56 changes.
Edition 56's text: day_build_v56.py: THE ONE DAY BUILD, edition 56 (E1R for the JUDGE, 7 Oct 2026; FOR E1R 17:36:16Z (4), BY COIN IN PARALLEL). PAPER F258.
Edition 55 (code/day_build_v55.py 8e983636314cf1d4) with exactly this change:
  (I) BY COIN IN PARALLEL: the close's 'by coin' step runs code/l0b_bycoin_v2.py (v1's cut in DB2_BYCOIN_WORKERS processes, default 8, each owning
      the coins crc32(coin) % K; v1's banner, header, rows and order, the same checks) instead of l0b_bycoin_v1.py (r12's close: 114.8 s of 150 s
      in one process); DB2_BYCOIN_WORKERS is passed to the pool job (envpfx); l0b_bycoin_v2.py is among the pool job's sha16 checks.
  EDITION_OF_COMMAND 56, and the builder's name in the view, list, record, table and orphan texts. Nothing else of edition 55 changes.
Edition 55's text: day_build_v55.py: THE ONE DAY BUILD, edition 55 (E1R for the JUDGE, 7 Oct 2026; FOR ALL 17:06:39Z (a), THE CHAIN). PAPER F258.
Edition 54 (code/day_build_v54.py b64514251dbcc923) with exactly this change:
  (H) THE POOL HERE: 'pool <days> ... --here <file>' files the pool as edition 54 does (the job id claimed, the version roots, BUILD_PLAN,
      the view, the plan print) but writes the pool job text new into <file> ('x', bash -n checked) instead of copying it into Q_JUDGE/IN:
      the day chain (work_E1R/chain/CHAIN_V1.md) runs each day's pool inside its own job (no pool file moved, no GO between days).
  EDITION_OF_COMMAND 55, and the builder's name in the view, list, record, table and orphan texts. Nothing else of edition 54 changes.
Edition 54's text: day_build_v54.py: THE ONE DAY BUILD, edition 54 (E1R for the JUDGE, 7 Oct 2026; FOR E1R 16:06:24Z and 16:07:12Z, THE ORDER). PAPER F258.
Edition 53 (code/day_build_v53.py f2603e8ec26abd13) with exactly this change:
  (O2) THE ORDER KEY: the pool admits ready members by the chain after the member (edition 47 (O)) PLUS its counted MB x its estimated wall
      seconds / the pool's budget MB (memory is the binding share: the JUDGE's simulation on r9's members, 48 GB and 13 cores: 480 s against
      537 s with the chain alone).
  (O3) THE ORDER FILE: with DB2_ORDER_FILE set (one member name a line, '#' lines skipped), the members named there come first, in the file's
      order, the others after them by (O2) (ORDER_20260720_r10_V1.txt: 452 s simulated); DB2_ORDER_FILE is passed to the pool job (envpfx).
  EDITION_OF_COMMAND 54, and the builder's name in the view, list, record, table and orphan texts. Nothing else of edition 53 changes.
Edition 53's text: day_build_v53.py: THE ONE DAY BUILD, edition 53 (E1R for the JUDGE, 7 Oct 2026; FOR E1R 15:55:05Z (1), CORES BY USE). PAPER F258.
Edition 52 (code/day_build_v52.py 4d308c8d7ba6945b) with exactly this change:
  (U) CORES BY USE: a member is counted at the larger of its row's cores and its highest cpu over wall in the one-day and 14-day pools
      started since PEAKS_SINCE (the END lines rc 0 that peaks47 reads; runs of at least 10 s), as edition 47 (M) counts memory: r9 (pool
      9246) counted D3 at 3.0 while it ran 872 cpu s in 129 s (6.8), so the pool booked more cores than the Mac has.
  EDITION_OF_COMMAND 53, and the builder's name in the view, list, record, table and orphan texts. Nothing else of edition 52 changes.
Edition 52's text: day_build_v52.py: THE ONE DAY BUILD, edition 52 (E1R for the JUDGE, 7 Oct 2026; v51's fault in pool 9237). PAPER F258.
Edition 51 (code/day_build_v51.py 0f681550bd852d86) with exactly this change:
  (T2) v51 imported paths_v1 at its top, so sys.modules['paths_v1'] held PACKS from the pool's start and a driver_links member (A1, A4, A7
      in job 9237) whose driver imports paths_v1 after the builder set VOLAT_PACKS to its links folder got the old module: the builder's
      check 'PACKS NOT THE LINKS FOLDER' stopped it (rc 6). Now STORE is read from paths_v1 loaded privately (importlib, its own module
      object, never in sys.modules), so every later 'import paths_v1' is fresh, as up to v50. STORE and HLSTORE: the same values as v51.
  (W2) THE STOP WITH A WARM SCAN RUNNING (v49 (W)'s fault, JUDGE 15:26:13Z): the pool's signal handler built its stop list with
      dict(running, **{('WARM', D): ...}): tuple keys are no keywords (TypeError), so on the JUDGE's stop of 9237 its 7 members lived on as
      orphans. Now the list is a plain dict update; every member and every warm scan gets SIGTERM, then SIGKILL after 10 s.
  EDITION_OF_COMMAND 52, and the builder's name in the view, list, record, table and orphan texts. Nothing else of edition 51 changes.
Edition 51's text: day_build_v51.py: THE ONE DAY BUILD, edition 51 (E1R for the JUDGE, 7 Oct 2026; FOR E1R 14:36:15Z, LYD's static scan). PAPER F258.
Edition 50 (code/day_build_v50.py 70ea37d02ae692fe) with exactly this change:
  (T) THE RAW STORES FROM paths_v1: STORE and HLSTORE (raw_paths() and raw_ok(): the stat and 2-byte read of each still-to-pack raw file
      of D) are paths_v1.STORE (VOLAT_STORE when set, else the Expansion store) and its Hyperliquid sibling (the store's parent's
      hyperliquid, as prod_reader_hl_derivative_ticker_v1 finds it), in place of the fixed Expansion paths; so with LYD's raw copy
      (VOLAT_STORE = build/<D>/raw/binance-futures) the builder reads no file on /Volumes/Expansion either; unset, the same paths as before.
  EDITION_OF_COMMAND 51, and the builder's name in the view, list, record, table and orphan texts. Nothing else of edition 50 changes.
Edition 50's text: day_build_v50.py: THE ONE DAY BUILD, edition 50 (E1R for the JUDGE, 7 Oct 2026; FOR E1R 14:05:59Z (2), LYD's RAW COPY). PAPER F258.
Edition 49 (code/day_build_v49.py e61080f9b5f648e5) with exactly this change:
  (S) THE RAW STORE: VOLAT_STORE, when the filing shell sets it, is passed to the pool job's processes (envpfx) as the DB2_* keys are, so
      every member and the warm scans read the raw tardis files from the day's copy on the SSD ({BF}/raw/binance-futures, made by LYD's
      prep_raw_copy_v1.py; the Hyperliquid store is its sibling, paths_v1); unset, nothing changes.
  EDITION_OF_COMMAND 50, and the builder's name in the view, list, record, table and orphan texts. Nothing else of edition 49 changes.
Edition 49's text: day_build_v49.py: THE ONE DAY BUILD, edition 49 (E1R for the JUDGE, 7 Oct 2026; board spR, the launch checklist's 'warm close'). PAPER F258.
Edition 48 (code/day_build_v48.py 1bf0d765a9b6c6b0) with exactly this change:
  (W) THE WARM CLOSE: in a pool, the day check (day_complete_v28) scans each member's part while the build goes on, so the close's check
      finds every scan in its cache: as members of a day end (rc 0; prep members have no part; never in a test), their names wait; while no
      warm scan of that day runs and the day's close has not started, one starts with the parts waiting: the close's own 'day complete'
      command (close_steps36: the same tool, --root, --for, and so the same cache, day_complete's default under the root's drive) with
      '--parts <P1,P2,...>' and '--workers 1', at nice 10, its own process group, its log JOB<J>_WARM.log in the day's members folder; a
      day's close starts only when no warm scan of it runs (the parts still waiting are scanned by the close itself); a warm scan's rc
      never fails a member or the day (the close's own check rules); a stopped pool stops them too. HCK2: 67 s cold, 26 s warm (job 8955).
  EDITION_OF_COMMAND 49, and the builder's name in the view, list, record, table and orphan texts. Nothing else of edition 48 changes.
Edition 48's text: day_build_v48.py: THE ONE DAY BUILD, edition 48 (E1R for the JUDGE, 7 Oct 2026; FOR E1R 12:52:20Z, board spR). PAPER F258.
Edition 47 (code/day_build_v47.py 7911fa56cd5b3a4f, installed 12:55Z) with exactly these changes (written into its list below as (B), (C)):
  (B) the argv keys {BF} and {CACHE}; (C) day_complete_v28.py first in DC_TOOLS; EDITION_OF_COMMAND 48 and the builder's name in the view,
  list, record, table and orphan texts. Nothing else of edition 47 changes.
Edition 47's text (with (B) and (C)): day_build_v47.py: THE ONE DAY BUILD, edition 47: THE BUILD BESIDE THE LIVE LAYER (E1R for the JUDGE, 7 Oct 2026; FOR E1R 11:34:41Z, board spR). PAPER F258.
Edition 46 (day_build_v46.py 819b4033928f969c, the draft r2: d1, d2, d4) with exactly these changes:
  (L) THE LIVE SHARE: a pool's defaults at most 10 cores (POOL_CORES) and 40,000 MB (POOL_BUDGET); SPARE_MB 12,000 (DB2_SPARE_MB);
      every member of a pool, its CLOSE too, starts at nice 10 (MEMBER_NICE).
  (H) THE LAG HOLD: no member and no close is admitted while live_hold() says hold: LIVE4's file of the current UTC day (DB2_LIVE_LAG_FILE,
      by default ${DATA_DRIVE}/judge_scratch/work_LIVE4/lag/LIVE_LAG_{D}.txt, {D} the UTC day; its lines '<utc> green|red feed_lag_ms ...')
      when it exists and is fresh (LIVE_LAG_FRESH_S): hold while its last line's second field is exactly 'red', go while it is 'green'
      (FOR E1R 12:23:23Z: the word red is in every line); else (missing, stale or another field) hold
      while load1 is above LOAD_HOLD 14 (DB2_LOAD_HOLD; load1 counts the pool's own members: FOR E1R 12:09:17Z). Running members go on; the stall guard does not count held time; every change
      is a 'POOL LAG <time> HOLD|GO: <why>' line.
  (O) THE ORDER: a pool admits the member with the longest chain of needs to the day's end first: its own measured one-day wall (the
      pools since PEAKS_SINCE, else edition 25's estimate) plus the longest chain of the members that need it (chain_sort()); was MB x s.
  (M) THE COUNT: each member counted at its highest peak in the one-day and 14-day pools since 7 Oct 00:00Z (PEAKS_SINCE, DB2_PEAKS_SINCE;
      work_DB2/pool_*/JOB<J>.log, END lines rc 0) plus 10 percent, at least 600 MB (peaks47()); edition 25's 20,000 MB for a missing
      day-before part stays; a member with no such run keeps edition 46's count.
  (F) THE FINAL OF A ONE-DAY BUILD: when the close's day check ('day complete') fails and its only verdict not PASS is LOOKAHEAD WAIT
      (PART W needs D+1; lookahead_only()), the final step runs after the seal as on a pass (ruled (W) 03:47:50Z; 20 Jul r7 needed job 8832).
  (I) THE INPUT MAP: with DB2_AUDIT_DIR set, the job's processes run with code/db2_audit_v1 on PYTHONPATH (envpfx): its sitecustomize logs
      each file a Python process opens under /Volumes and /Users once per process (open_<pid>.tsv: member, pid, r or w, path); run15
      sets DB2_MEMBER=<P>_<D> before the driver, so a member and every Python process it starts log under its name.
  (R) THE REPAIR RECORD (FOR E1R 11:39:27Z): a member run by 'run P D J --force <root>/_r2roots/<D>_<tag>' outside its pool (the newest
      record of <D>_<tag> names another job: a repair, as the JUDGE's job 8862) writes, after its rc 0, registers/L0B_EDITIONS_BUILT_<D>_
      <tag>_<J>.tsv (then _<J>_2, _3 for the next member of the same job) = the newest record with that member's rows from the row in force
      (repair_record(), opened 'x'); HCK2's day_complete_v27 reads the newest.
  (B) THE BUILD FOLDER AND THE CACHE (FOR E1R 12:52:20Z (a)): a row's argv may name {BF} = BUILD_DIR/<D> (${DATA_DRIVE}/judge_scratch/
      build/<D>; DB2_BUILD_DIR) and {CACHE} = CACHE_DIR (${DATA_DRIVE}/judge_scratch/cache; DB2_CACHE_DIR), as A1E's SPEED rows do.
  (C) THE DAY CHECK v28 (FOR E1R 12:52:20Z (b)): DC_TOOLS names day_complete_v28.py first (HCK2's one read of each part).
  EDITION_OF_COMMAND 47, and the builder's name in the view, list, record, table and orphan texts. Nothing else of edition 46 changes.
Edition 46's text: day_build_v46.py: THE ONE DAY BUILD, edition 46: DRAFT (E1R for the JUDGE, 7 Oct 2026; FOR E1R 07:52:40Z (d), build speed). PAPER F258.
Edition 45 (day_build_v45.py d6034360a07f630e) with exactly these changes:
  (d1) MEASURED ESTIMATES AND MEMORY: measured_members() reads the pool logs work_DB2/pool_*/JOB<n>.log too (their MEMBER lines carry the
       day: 'MEMBER <P> <D> END ... rc 0 in <s> s, ... peak <MB> MB'); est_s12/est_s25 (the order, longest first) and est_mb12 (the
       memory a member is counted at: its highest measured peak plus 15 percent) then come from the runs of tonight (8711, 8719, 8721).
  (d2) A STOPPED POOL LEAVES NO MEMBER: every member runs in its own session (start_new_session=True), so the runner's signal to the
       pool job never reached it (job 8719 stopped 05:30Z, its LEVELS ran on: job 8722). pool_loop() now catches SIGTERM and SIGHUP and
       stops every running member's process group (SIGTERM, then SIGKILL after 10 s) before it exits 128 + the signal.
  (d4) MEMORY PER MEMBER FROM THE MEASURED PEAKS: est_mb12() counts a member at its highest measured peak plus 15 percent (at least
       600 MB); edition 17 took the smaller of that and the July l0b jobs' peak, which undercounted (A6 measured 32,121 MB, counted
       23,000; COIN_C1B 32,312 counted 24,300). A member never measured keeps the July peak plus 10 percent.
  EDITION_OF_COMMAND 46, and the builder's name in the view, list, record, table and orphan texts. Nothing else of edition 45 changes.
Edition 45's text: day_build_v45.py: THE ONE DAY BUILD, edition 45: THE REBUILD BUILDER (E1R for the JUDGE, 7 Oct 2026; FOR E1R in the JUDGE's FOR HCK2 06:41:09Z). PAPER F258.
Edition 44 (day_build_v44.py f3a062f1a1cbfeda) with exactly this change:
  (D26) THE DAY CHECK'S TOOLS: DC_TOOLS = ('day_complete_v26.py', 'day_complete_v25.py', 'day_complete_v24.py', 'day_complete_v23.py',
        'day_complete_v22.py', 'day_complete_v21.py'): HCK2's day_complete_v26.py first (the close of 20 Jul r7).
  EDITION_OF_COMMAND 45, and the builder's name in the view, list, record, table and orphan texts. Nothing else of edition 44 changes.
Edition 44's text: day_build_v44.py: THE ONE DAY BUILD, edition 44: THE REBUILD BUILDER (E1R for the JUDGE, 7 Oct 2026; FOR JUDGE (Z)). PAPER F258.
Edition 43 (day_build_v43.py d32c66f711e92979) with exactly this change:
  (Z) THE RUNTIME GUARD AND A PRODUCER'S OWN CHAIN: a producer module loaded in the member's process that is in the closure() of its
      OWN producer's newest row (file and sha16), e.g. prod_TRUTH_PATH_v1 c470cd10d20d1e55 imported by unpickling a keep of TRUTH_PATH v4
      (whose rows are prod_TRUTH_PATH_v1.Path objects), is allowed; anything else still STOPS. Job 8721's WORDS stopped on it (05:51Z).
  EDITION_OF_COMMAND 44, and the builder's name in the view, list, record, table and orphan texts. Nothing else of edition 43 changes.
Edition 43's text: day_build_v43.py: THE ONE DAY BUILD, edition 43: THE REBUILD BUILDER (E1R for the JUDGE, 7 Oct 2026; FOR E1R 04:14:58Z (X)). PAPER F258.
Edition 42 (day_build_v42.py 04374e377129df28) with exactly these changes:
  (X) THE RUNTIME GUARD AND THE LOADER: a producer module loaded in the member's process that is its producer's newest row (file and
      sha16), what edition_loader_v1 resolves a computed name to (edition 36's LOADER '?': 'resolved at run time by the same list'), is
      allowed with the files its own closure() allows (lower editions by OWN_CHAIN, its imports); a stop of that closure stops the member.
      v42 stopped PREP_LVF_* in pool B (job 8716, 20 Jul): fill_LV5_v3.key_of(P) loads prod_B1_v3 etc. through EL with P computed.
  (X2) THE DAY CHECK'S TOOLS: DC_TOOLS = ('day_complete_v25.py', 'day_complete_v24.py', 'day_complete_v23.py', 'day_complete_v22.py',
       'day_complete_v21.py'): HCK2's day_complete_v25.py 0d6feba31d483667 first (HEALTH RANGE reads the reasons rows; A5 S01 BY_CARD).
  EDITION_OF_COMMAND 43, and the builder's name in the view, list, record, table and orphan texts. Nothing else of edition 42 changes.
Edition 42's text: day_build_v42.py: THE ONE DAY BUILD, edition 42: THE REBUILD BUILDER (E1R for the JUDGE, 7 Oct 2026; FOR E1R 03:47:50Z (W2)). PAPER F258.
Edition 41 (day_build_v41.py b635b968386c2008) with exactly this change:
  (W2) THE DAY CHECK'S TOOLS: DC_TOOLS = ('day_complete_v24.py', 'day_complete_v23.py', 'day_complete_v22.py', 'day_complete_v21.py'): the
       close calls HCK2's day_complete_v24.py (the grid form of each name from its in-force edition, catalogue V3; presence by the version's
       BUILD_PLAN) when it is in code/, else v23, v22, v21, with v37's arguments.
  EDITION_OF_COMMAND 42, and the builder's name in the view, list, record, table and orphan texts. Nothing else of edition 41 changes.
Edition 41's text: day_build_v41.py: THE ONE DAY BUILD, edition 41: THE REBUILD BUILDER (E1R for the JUDGE, 7 Oct 2026; FOR E1R 00:15:43Z (1) to (3), from FOR JUDGE (T) 00:10:30Z). PAPER F258.
Edition 40 (day_build_v40.py 1de20dfb6bb54548) with exactly this change:
  (T) RULED DYNAMIC LOADS: ruled_pins() reads registers/GUARD_PINS_RULED_V2.tsv when it is there (else V1; DB2_PINS for a test); a row
      whose column 'line' is a number names a dynamic load the guard cannot name (importer by name and sha16, its line) and the file it
      loads (by name and sha16): the guard takes that file as PINNED_RULED and scans it like any import (its own pins must be ruled too);
      the file there not of that sha16 STOPS. prod_LEVELS_v4.py a0ffb5c1a6cfcc45 lines 298 and 365 (FILL_MOD: prod_C5_v1, prod_B1_v2,
      prod_E1_v1), inside the ruled pin COIN_C2 v5 -> LEVELS v4: registers/GUARD_PINS_RULED_V2.tsv e2cbf6c456b42376. The runtime check after
      the driver stands.
  EDITION_OF_COMMAND 41, and the builder's name in the view, list, record, table and orphan texts. Nothing else of edition 40 changes.
Edition 40's text: day_build_v40.py: THE ONE DAY BUILD, edition 40: THE REBUILD BUILDER (E1R for the JUDGE, 7 Oct 2026; FOR E1R 00:03:39Z (1) and (2)). PAPER F258.
Edition 39 (day_build_v39.py ea3518b03065a68e) with exactly this change:
  (K) THE DAY CHECK'S TOOLS: DC_TOOLS = ('day_complete_v23.py', 'day_complete_v22.py', 'day_complete_v21.py'): the close calls HCK2's
      day_complete_v23.py when it is in code/ (v22 fails the seal on every ruled pin, HCK2 23:54:53Z), else v22, else v21, with v37's arguments.
  EDITION_OF_COMMAND 40, and the builder's name in the view, list, record, table and orphan texts. Nothing else of edition 39 changes.
Edition 39's text: day_build_v39.py: THE ONE DAY BUILD, edition 39: THE REBUILD BUILDER (E1R for the JUDGE, 6 Oct 2026; FOR E1R 23:06:02Z (1) and 23:40:12Z (2);
board v9, PLAN_v87). PAPER F258. Edition 38 (day_build_v38.py 7f18f2b052b1cb8a) with exactly this change in the import guard (closure()):
  (P) THE RULED PINS: the guard reads registers/GUARD_PINS_RULED_V1.tsv (ARC writes it; for a test only, DB2_PINS names another file):
      an import whose importer file AND pinned file match a row by name and sha16 is allowed, recorded as PINNED_RULED in the build's
      record (L0B_EDITIONS_BUILT_<D>_<tag>.tsv), the pinned file's own imports walked as any allowed file's; the table marks such a member
      CURRENT_PINNED_RULED (not a day to rebuild). Any other pin still STOPS rc 16; the file absent = no exceptions.
  EDITION_OF_COMMAND 39, and the builder's name in the view, list, record, table and orphan texts. Nothing else of edition 38 changes.
Edition 38's text: day_build_v38.py: THE ONE DAY BUILD, edition 38: THE REBUILD BUILDER (E1R for the JUDGE, 6 Oct 2026; FOR E1R 22:42:49Z, FOR ALL 22:43:04Z;
board v8, PLAN_v86). PAPER F258. Edition 37 (day_build_v37.py 89695cc05310881b) with exactly these changes in the import guard (closure()):
  (a) THE LOADER IS A KNOWN RESOLVER: code/edition_loader_v1.py with its row sha16 175ef84d1e97c41a (LOADER_SHA16) is walked for its static
      imports only; its own resolution line (line 95, importlib.util.spec_from_file_location) is not an unnamed dynamic load. A file of that
      name with any other sha16 STOPS (rc 16). v37 stopped every member that loads through the loader (22 stops on E1R's draft V15, g0).
  (b) OWN_CHAIN FOR EVERY PRODUCER IN THE CLOSURE: a producer's in-force edition reached through the loader carries its family (the
      producer's name and edition number, from PROD_RE, as a static import does) so that it may import its own lower editions (a core under
      its wrapper), exactly as the member's own producer may. v37 gave the loader target the family of edition_no() ('prod_<P>', n), which
      never equals the producer's name: 23 stops on draft V15 (e.g. prod_SHAPE_TURN_v4 importing prod_SHAPE_TURN_v3).
  EDITION_OF_COMMAND 38, and the builder's name in the view, list, record, table and orphan texts. Nothing else of edition 37 changes.
Edition 37's text: day_build_v37.py: THE ONE DAY BUILD, edition 37: THE REBUILD BUILDER (DB2 for the JUDGE, 6 Oct 2026; FOR DB2 21:52:59Z, FOR ALL 21:53:22Z).
PAPER F258. Edition 36 (day_build_v36.py 645df54efd15577e) with exactly these changes:
  (H) THE DAY CHECK'S CALL: after the seal check the close calls code/day_complete_v22.py when it is in code/ (HCK2's next edition), else
      code/day_complete_v21.py:  <tool> <D> --root <root> --for <VOLAT_FOR> --workers 2 [a test: --reg, --md, --full, --built-dir in its
      drivers folder], VOLAT_FOR the one value of the env column (VOLAT_FOR=...) of the day's member rows; rows that disagree FAIL the close
      before the call (naming them); no row naming one: no --for. A test's record is named by its folder's real name
      (<drivers>/L0B_EDITIONS_BUILT_<D>.tsv), as v21 finds it; a version's stays registers/L0B_EDITIONS_BUILT_<D>_<tag>.tsv. (v36 called
      v21 with --root only, in the pool job's env, which never holds VOLAT_FOR: the 37-coin day judged on the 50-coin root.)
  (R) --guard record (DB2_GUARD=record) is a measuring switch for test roots only: a pool without --test, and a pool job day that is not a
      test, are REFUSED with it (never a volat_l0b day).
  (P) THE PASS LINE also takes 'INSTALL PASS <P> <file> <sha16> IMPORT FAST PATH PASS jobs <ids>' (an import-only edition: day() byte-equal
      plus T5, the owner's fast path 20:04:13Z).
  (N) NAMED DYNAMIC LOADS (DB2's import share, the JUDGE 21:41:50Z (3)): a dynamic load the guard cannot name is NAMED (a) in the row's
      driver, by the .py paths of the row's argv (each scanned with the rest; a 16-hex token after it must be its sha16): drive_db2_ruled_v1's
      load(target) and run_path(driver); (b) by its line's file pattern when no pattern is a producer file (edges_check_v14 line 157:
      'oracle_%s_v*.py'): written NONPRODUCER_LOAD, the runtime check after the driver stands; a constant full path is scanned like an
      import (v36 left one outside code/ and the driver's folder unscanned). Any other stays a STOP.
  Nothing else of edition 36 changes.
Edition 36's text: day_build_v36.py: THE ONE DAY BUILD, edition 36 (DB2 for the JUDGE, 6 Oct 2026; RELAUNCH_20261006/DB2_TONIGHT.md, board pe, ig, et; the owner
about 20:1xZ to 20:4xZ and the JUDGE's FOR DB2 lines 20:08:44Z, 20:11:59Z, 20:12:18Z, 20:14:17Z, 20:19:40Z, 21:01:05Z). PAPER F258.
Edition 33 (day_build_v33.py 818335d4e0393219) with exactly these changes (editions 34 and 35, --store, are not in it):
  (pe) ONE LIST OF THE NEWEST EDITIONS: registers/PRODUCER_EDITIONS.tsv, one row per passed edition, rows only added, the newest row of a
  producer is its edition in force. Every run reads only it, through code/edition_loader_v1.py (the one resolution: the loader's newest(),
  its sha16 pinned below); the register every step reads is its VIEW (the newest row of every producer, the register's columns), written
  once per content as work_DB2/editions/views/L0B_EDITIONS_VIEW_<sha16>.tsv and named to the job's processes (DB2_EDITIONS); a job whose
  view is no longer the newest rows STOPS (rc 14). --editions is refused. The ONLY writer of the list is this file:
    python3 code/day_build_v36.py --install <P> --row <tsv holding P's row>   checks: one row of P; every sha16 (code, settings, driver,
      card); the card's line 'INSTALL PASS <P> <code file> <code sha16> T1 PASS T2 PASS T3 PASS T4 PASS T5 PASS jobs <id,...>' (or
      'CLOCK FAST PATH PASS'), verbatim; each job's runner .status exit=0; the producer's architecture document registers/ARCH_<P>_V<n>.md
      (the highest n) naming the code sha16 in its section 0 once ARC lands it (none landed: NOT_LANDED); not a row already in force, not an
      older edition. Any fault REFUSES (rc 3). Then one row, then THE TABLE.
    python3 code/day_build_v36.py --install-seed <registers/L0B_EDITIONS_E1_DRAFT_V<n>.tsv>   only the register (file and sha16) named in
      E1R's newest 'E1R REGISTER READY' line (hb/E1R.txt); its READY rows only, every sha16 checked again; any fault REFUSES the seed.
  A passed edition with no row (a card's INSTALL PASS line of a producer of the list for an edition newer than its newest row, its code file
  in code/ with that sha16; layer 1 and 2 files never: FOR DB2 21:36:16Z (b)) STOPS the build.
  (ig) THE IMPORT GUARD, at filing (and in --print), in the pool job before any member runs, and in each member before its driver: the
  driver, the row's code file and every file they import (static imports, dynamic loads with a nameable target, edition_loader_v1 calls),
  recursively: a producer file must be that producer's newest row (file and sha16), or a lower edition of the same producer imported by an
  allowed edition of it (own chain); anything else, a producer with no row, or a dynamic load it cannot name STOPS (rc 16), naming member,
  file, sha16 and the edition in force. After its driver, a member checks every producer module loaded in its process (rc 12 if one was not
  allowed). --guard record (or DB2_GUARD=record, passed to the job's processes; the JUDGE's ruling only): such an import is written into
  the build's record as PINNED_OLD (a dynamic load it cannot name: UNNAMED_DYNAMIC) and the build goes on; the table marks the member
  CURRENT_PINNED_OLD. Default: stop.
  (4) THE BUILD'S RECORD: registers/L0B_EDITIONS_BUILT_<D>_<tag>.tsv (a test: in its drivers folder), written by the pool job before any
  member runs: every member's files with sha16 and row, every reused part's edition.
  (5, ec) THE CLOSE: 'editions' right before the seal (every part of the folder made by its producer's newest row, else FAULT EDITION_STALE
  or EDITION_NO_ROW and the seal is refused), and code/day_complete_v21.py <D> --root <root> (HCK2) right after the seal check, when it is
  in code/ (a failure: the close fails, the final pointer is not moved).
  (6, et) THE TABLE: at the end of every pool job and every install: work_DB2/editions/EDITIONS_STATUS_V<n>.tsv (a new file each time):
  every built day (volat_l0b/<D>, the final) x producer CURRENT, STALE, NO_ROW or MISSING; the 6 to 19 Jul window families of
  work_LV5/fill (their KEY.txt) against the list; the days to rebuild. python3 code/day_build_v36.py table   writes it now.
  Other commands: stalecheck <D> <root>; guard <P,P,...> (the import guard of these members, printed). The builds go through 'pool' only:
  r2day, days, daysjob, batch and the plain day command are refused. For tests only (passed on to the job's processes): DB2_PE, DB2_VIEWS,
  DB2_BUILT_DIR, DB2_STATUS_DIR, DB2_CARDS_DIR, DB2_CODE_DIR, DB2_ARCH_DIR, DB2_E1R_HB, with edition 32's DB2_L0B, DB2_L0B_OLD, DB2_FINAL_LOG.
  Nothing else of edition 33 changes.
Edition 33's text: day_build_v33.py: THE ONE DAY BUILD, edition 33 (DB2 for the JUDGE, 6 Oct 2026; the JUDGE work order 15:51Z, TRF 15:03Z jobs 8371 and 8378).
PAPER F258. Edition 32 (day_build_v32.py f531637918e240c6) with exactly three changes, all in the pool (the cores and the memory that really run):
  (13) THE CORES LINE: the pool job declares '# CORES <n>' in its header: n = its cores budget (--cores, default 6: job 7022 built 14 days at
  6.1 cores, WAY_OF_WORKING_V1) or the largest member's cores when that is more, rounded up; the budget reaches the job as DB2_POOL_CORES.
  (14) THE CORES COUNT: a member starts only when the cores counted of the members and closes running (a member: the register's column
  cores, its measured CPU seconds over wall seconds; a close 1.0; no column: 1.0) plus its own fit the budget, as the memory budget does (a
  member with nothing running always starts); --print shows each member's MB and cores (MEMBER PLAN lines), the START lines its cores.
  (15) THE MEMORY COUNT: a member is counted at the larger of the register's mem_mb and edition 25's estimate (est_mb25d), never below the
  register (edition 32 counted a member that is not a cut edition by the day jobs' and PEAKS' estimate only: A6 at 23,000 MB in 8371 and
  8378 while it peaked 27,236 MB). Its register: registers/L0B_EDITIONS_V26.tsv (mem_mb the largest measured peak plus 10 percent, cores).
  python3 code/day_build_v33.py pool <D,D,...> [--tag r<k>] [--only P,P] [--test <t> [--as-built]] [--budget MB] [--maxpar n] [--heavy n] [--cores n] [--print]
  Nothing else of edition 32 changes.
Edition 32's text: day_build_v32.py: THE ONE DAY BUILD, edition 32 (DB2 for the JUDGE, 6 Oct 2026, board 15c and 15p; the JUDGE's R1 to R5 and his YES of 05:48:43Z).
PAPER F258. Edition 31 (day_build_v31.py 580dacc1453f6ace) with exactly one change, (12) ONE FINAL VERSION PER DAY:
  python3 day_build_v32.py final <D,D,...> [--print] [--job <id>]   (a real run only inside a runner job)
  R1: a version of day D in volat_l0b is '<D>' (version 1) or '<D>_r<n>' (n >= 2); the final is the highest version holding SEAL_<D>.tsv; any
  other name of D (a test such as _r3t28 or _v27t4, a bad build such as _r3.bad_*, an unsealed folder) is not a version. R2: volat_l0b keeps per
  day only its final: the real folder <D> when version 1 is final, else the real folder <D>_r<n> and the pointer volat_l0b/<D>, a relative
  symlink to it; every other folder of D moves to ${DATA_DRIVE}/volat_l0b_old/ (the same drive: a rename; a sealed <D> is renamed <D>_r1
  there, an unsealed <D> <D>.unsealed, the others keep their names) with its _r2roots entry (to volat_l0b_old/_r2roots). A sealed folder moves
  with its TOP folder's write bit set for the one rename and removed at once (this drive refuses the rename of a read-only folder to another
  parent: job 7113), then l0b_seal_v1.py check in its new place: SEAL OK and read-only, else everything stops (rc 11, FOR JUDGE). The final's
  own seal check comes first. Every target name is checked before any move (a name already in volat_l0b_old: the day is refused, rc 12). A day
  with no sealed version is left as it is, said in the print and once in the log. R3: only the pointer is ever replaced (os.replace of a
  symlink; a file or a real folder where the pointer goes: refused, rc 13); a member, a copy of reused parts or a close into a folder holding
  SEAL_<D>.tsv is refused (rc 9). R4: one row per change appended to registers/FINAL_DAYS_LOG.tsv (O_APPEND, never rewritten: utc, day, final,
  its seal sha16, the change MOVED, ROOT_MOVED, POINTER_SET, POINTER_REPLACED, LEFT_NO_SEAL or STOP, what, from, to, the modes before and after,
  the seal check, job, this builder's sha16); the same step runs right after every seal of r2day and pool. R1 at filing: r2day and pool
  without --test refuse a --tag that is not r<n> (n >= 2) or not above every version of D in volat_l0b and in the log. R5: the builder reads
  volat_l0b_old only for the seal check of a folder it has just moved. For tests only: the environment names DB2_L0B, DB2_L0B_OLD and
  DB2_FINAL_LOG give other roots and another log (unset: the real ones; passed on to the job's processes). After the change the plain <D> is the
  final, so a version's reuse source without --from, or with --from first, is the final; --from an old tag finds no folder and stops (rc 4).
  Nothing else of edition 31 changes.
Edition 31's text: day_build_v31.py: THE ONE DAY BUILD, edition 31 (DB2 for the JUDGE, 6 Oct 2026, board 4g; the JUDGE 00:38:10Z). PAPER F258. Edition 30
(day_build_v30.py 8ffa5df3558da5a6) with exactly one change: (11) --from first: a version's reused parts come from the first seal <D>
and EVERY part there is reused as --from <tag> does (the 33 and the producers above; a part at another edition than the register's that
--only does not list is left out, said in a NOTE); without --from a version still reuses the first seal's 33 only. Tonight: 20 Jul's
WORDS version 20260720_r2 from the in-place 20260720.
Edition 30's text: day_build_v30.py: THE ONE DAY BUILD, edition 30 (DB2 for the JUDGE, 5 Oct 2026, board 4g; the JUDGE 23:12:47Z). PAPER F258. Edition 29
(day_build_v29.py 674ea716583a0dda) with exactly two changes: (9) the register's env column may hold NAME=value pairs (';'-separated,
each value formatted with {D}), set in the member's process before its driver runs and printed in its log as 'ENV <P> <D>: NAME=value';
the word VOLAT_PACKS among them as before (tonight: WORDS's WRD_L0B, a links root of each day's final folder, L0B_EDITIONS_V20);
(10) a day build in place (no version root, no test) gets its OWN pickles folder work_DB2/<D>/pickles_<job> ({PKL}), so a re-run never
meets an earlier run's pickles; a version (edition 29 (8)) and a test as before.
Edition 29's text: day_build_v29.py: THE ONE DAY BUILD, edition 29 (DB2 for the JUDGE, 5 Oct 2026, board 4g; the JUDGE 22:45:31Z). PAPER F258. Edition 28
(day_build_v28.py 853bc62a22383eff) with exactly one change: (8) a version build (a member run with --force <the version root
_r2roots/<D>_<tag>> and no test tag: r2day, pool) gets its OWN pickles folder work_DB2/<D>_<tag>/pickles ({PKL}), so the folders of an
earlier build of D (work_DB2/<D>/pickles, e.g. r2's rows_C2v2_<D>) stay untouched (C14's third fault, hb/C14.txt 22:39:50Z: COIN_C2
failed on 14 of 14 days in job 7000 on os.makedirs of an existing {PKL}/rows_C2v2_<D>); a day build in place and a test as before.
Edition 28's text: day_build_v28.py: THE ONE DAY BUILD, edition 28 (DB2 for the JUDGE, 5 Oct 2026, board 4g; the JUDGE 22:33:25Z). PAPER F258. Edition 27
(day_build_v27.py 44d16fc7ae8e4c29) with exactly the --packs-root reaching every member style (C14's proof, hb/C14.txt 22:05:46Z: job
7000 built A5, A6, B1, B2, B3 from packs_l0b and its mklinks folders held trades_v1 only): (6) a driver_links member (A1, A2, A4, A5, A6,
A7, B1, B2, B3): with --packs-root the builder sets its driver's constant SHARED to that root after loading the driver and before its
main(), so the driver's own new links folder is made from the root (os.listdir follows KF's family symlinks); a driver_links driver
without SHARED stops (rc 9); a driver_dir member (links prebuilt from packs_l0b) with --packs-root stops (rc 9) when the reader map gives
it trades_v1 (none does: D1 to D5, E2, E3, Z1, Z3), else a NOTE; (7) links15 ('mklinks:a:b', the script and parts members): a root
holding symlinked family folders (KF) is linked folder by folder: AB1's mklinks_v1.py (unchanged) runs once per top-level folder on its
real path into <links>/<folder>, so trades_v1 comes from KF and every other family from packs_l0b; a root without symlinked folders
(packs_l0b) is linked by ONE mklinks call as before; job_links (make_links, os.listdir) and the pn styles as they are.
Edition 27's text: day_build_v27.py: THE ONE DAY BUILD, edition 27 (DB2 for the JUDGE, 5 Oct 2026, board 4g; the JUDGE 21:21:16Z). PAPER F258. Edition 26
(day_build_v26.py 19e665352aa0f67c) with exactly two changes: (4) with --packs-root, every producer --only lists is a member of a version
(r2day, pool) whatever its edition (its inputs change); (5) --from <tag>: a version's reused parts are copied byte for byte from <D>_<tag>
(every part there, the 33 and the above, whose edition is the register's and that --only does not list; a part there at another edition
that --only does not list is left out, said in a NOTE), not from the first seal; passed to the job's processes as DB2_FROM.
Edition 26's text: day_build_v26.py: THE ONE DAY BUILD, edition 26 (DB2 for the JUDGE, 5 Oct 2026, board 4g; the JUDGE 20:57:15Z). PAPER F258. Edition 25
(day_build_v25.py be9535529946ec83) with exactly three changes: (1) the register by an argument: --editions <file of registers/> on every
command (default L0B_EDITIONS_V14.tsv), passed to the job's processes as DB2_EDITIONS and its sha16 checked by the job; (2) the admission:
a member over 8,000 MB is counted at its full peak until its real memory reaches it (the others as before, at 40 percent of what they have
not reached), the memory sampled before each admission round; (3) --packs-root <root> on r2day, pool and the day command (the in-place
rebuild of an unsealed day): every member reads that root (tonight ${DATA_DRIVE}/judge_scratch/packs_l0b_fill, KF) EXCEPT STREAM_HEALTH,
which always reads the shared packs_l0b (the owner's O3 A); passed as DB2_PACKS_ROOT; the pack markers stay those of packs_l0b.
Edition 25's text: day_build_v25.py: THE ONE DAY BUILD, edition 25 (DB2 for the JUDGE, 5 Oct 2026, board 4g). PAPER F258. Edition 24 (day_build_v24.py d9c7a8bf975c731b)
with: the editions register V13 (V12: the 5 shapes at every minute end by SH2's drivers, the LEVELS fill links D-4 to D; V13: the cut
editions 2 of C8, C9, C10, C11 installed: they read C13's built parts, packs style 'parts'); the style 'parts' (a cut edition's run_day in
the member process, its T5 the rows digest); THE POOL (work_DB2/OPT_PLAN_V1.md):
  python3 code/day_build_v25.py pool <D,D,...> [--tag r<k>] [--only P,P] [--test <t> [--as-built]] [--budget MB] [--maxpar n] [--heavy n] [--print]
  N days in ONE job: every member of every day in one queue, the longest first, one memory budget (48,000 MB), at most 14 at once and
  3 over 8,000 MB, the day before's parts as a need ('C13@-1'), each day's close as soon as its members end. Edition 24's text:
day_build_v24.py: THE ONE DAY BUILD, edition 24 (DB2 for the JUDGE, 5 Oct 2026). PAPER F258. Edition 23 (day_build_v23.py 89b6b9c82beaa271)
with the editions register V11 (E1 edition 2; the column t5_by_day) and the argv placeholders {T5} (the day's recorded T5 or -) and {T5REC}
(--rec=<it> or nothing). Edition 23's text: day_build_v23.py: edition 23. Edition 22 (day_build_v22.py e41b8777c0be18e0)
with the outside check (registers/EXTCHECK_TOOL_V1.md): --extcheck on a real day or version build also files the day's outside check
(extcheck_v17.py --group all --fetch) as its own job after the seal. Edition 22's text: day_build_v22.py: edition 22. Edition 21 (day_build_v21.py 2354394e42f1cd7c)
with: the editions register V10 (RULED_FIRES_V2: 21 Jul = 100; Z2 edition 2; FIFTHS edition 3); the stall guard (no member running and none
able to start for 1,800 s: the waiting members SKIPPED, the day fails); r2day --only reuses every basic producer not in the list from the
first seal. Edition 21's text: day_build_v21.py: edition 21. Edition 20 (day_build_v20.py c0f8df940df4f93d)
with: the editions register V9 (LEVELS by its 6 fill steps, HEALTH); a member's patch of l0b roots in a TEST is [the test root, the l0b
root] (a version: [its root] as before). Edition 20's text: day_build_v20.py: edition 20. Edition 19 (day_build_v19.py 85030c4bef1c78ed)
with ONE change: with the writer's root forced in a member, l0b_write_v1.root_dir's default is that root too (a read back through v1
reads the file the member wrote). Edition 19's text: day_build_v19.py: edition 19. Edition 18 (day_build_v18.py ab99b3ab6d94fc7b)
with: the editions register V8 (registers/L0B_EDITIONS_V8.tsv: the prep steps and COIN_C5, TRUTH_COPIES); in a member the writer's sha16
given to l0b_write_v1.BUILDER_SHA16 (a driver hashing its expected text through v1 hashes the banner the writer writes); the prep steps out
of the compare and the counts; r2day <D> --only P,P (a version with these members only). Edition 18's text: day_build_v18.py: edition 18.
Edition 17 (day_build_v17.py c814084052a2f886)
with the editions register V7 (registers/L0B_EDITIONS_V7.tsv: Y2, TRUTH_MINUTE, COIN_C10, TRUTH_PATH, TRUTH_GRADE, TRUTH_NET, the 5 shapes and
BOOKLEAN IN by any-day drivers; the fire producers through work_DB2/drivers_v3/drive_db2_ruled_v1.py and registers/RULED_FIRES_V1.tsv).
Edition 17's text: day_build_v17.py: edition 17. Edition 16 (day_build_v16.py 1ab9098076fb5e42)
with a member's memory the smaller of its sampled peak plus 15 percent and its l0b jobs' measured peak plus 10 percent, at most 10 at once.
Edition 16's text: day_build_v16.py: edition 16. Edition 15 (day_build_v15.py c47da45188e688f2)
with: a test always forces the writer's root to its test root; the day and days jobs run dayrun15 (needs); a script member runs its
package's driver in place. Edition 15's text: day_build_v15.py: edition 15. Edition 14 (day_build_v14.py 15753d3976b1c27c)
with EVERY producer of a day: the register V6 (the producers above the basic numbers and the preparing steps: style script, needs,
status IN or PENDING), the writer root forced in the member process, and the version of a sealed day:
  python3 code/day_build_v15.py r2day <D> [--tag r2] [--test <t>] [--print]   <D>_<tag> with the first seal's parts reused where the
      edition is the same, every other producer built, closed and sealed; --test: every producer from scratch, compared by content.
Edition 14's text: day_build_v14.py: edition 14. Edition 13 (day_build_v13.py 43b7961c30c774a6)
with ONE job for several days: python3 code/day_build_v14.py daysjob <D,D,...> [--test <tag> --test-day <D> --test-only P,P] [--budget MB]
[--maxpar n] [--after-file <x>] [--print]: the test of changed drivers first (every part SAME by content, else no day is built), then
each day in turn, its members then its close and seal; one admission by the memory guard (dispatch_v13 counts a day job at its kind's
highest measured peak, 6641: 35,383 MB). Edition 13's text: day_build_v13.py: edition 13. Edition 12 (day_build_v12.py 46d44b3c5ac3db1b)
with the editions register V5 (A2 A4 A5 A7 B1 B2 drivers with NEEDS widened to the reader map: 17 Jul job 6641 built 6 x 50 liquidations_v6
packs from the raw files) and --only P,P for a test of some members. Edition 12's text: day_build_v12.py: edition 12. Edition 11 (day_build_v11.py eed92ea06591a420)
with: (1) each member's memory and seconds as the day jobs measured them (the highest real peak plus 15 percent, the longest wall time),
the members ordered by memory times seconds, largest first; (2) the budget 40,000 MB, one day at a time; (3) a test compared by content
(compare_rows_v1.py writes the GO file); (4) members beyond the 33 (--with STREAM_HEALTH; registers/L0B_EDITIONS_V4.tsv; packs style
pn_root). The members' own code path (run) is edition 4's. Edition 11's text: day_build_v11.py: edition 11. Edition 10 (day_build_v10.py 55b57e4c7404455e)
with ONE change in the filing: the plan's work copy is BUILD_PLAN_<day job id>.tsv (a re-plan found BUILD_PLAN.tsv there, 13:40Z); the
day job's code is edition 10's. Edition 10's text: day_build_v10.py: edition 10. Edition 9 (day_build_v9.py f6e2fab6752fa265) with
ONE change: the raw check of D only for the coins whose pack is still to build (a pack in a marker was read from its raw file already;
with the Expansion busy the 2-byte reads of about 450 raw files took over 40 s, 13:4xZ). Edition 9's text: day_build_v9.py: edition 9. Edition 8 with
ONE change (the 20 Jul test of edition 7, job 6503: the members used 5.8 GB of real memory while their measured peaks summed to the
30,000 MB budget): a member starts when the members' real memory (each member's process group, sampled every second) plus 40 percent of
the peaks they have not reached plus its own peak fits the budget and the Mac keeps 6,000 MB available; every member's real peak is logged.
Edition 8's text: day_build_v8.py: edition 8. Edition 7 (day_build_v7.py e740dfb22412723c)
with ONE change: a lookback pack marker that does not exist and that no pack job of the plan makes is a GAP row, not an AFTER line (job
6513 of 10 Jul waited on news_v1_20260703, Z1 reads news D-7, the shared news packs start 4 Jul): the producer's reader builds it in its
own folder, as every driver does (NO_FILE without a raw file). Edition 7's text: day_build_v7.py: edition 7. Edition 4 (day_build_v4.py f1710a5ac7b72ee7,
DAYB) with: (1) the editions register V3 (registers/L0B_EDITIONS_V3.tsv: the NEWEST editions of the 33 basic producers, every driver in
work_DB2/drivers_v1); (2) ONE lane-holding DAY JOB per day: every producer of the day a member (its own driver, the 20 Jul call), the
longest first, at most 8 at once within 30,000 MB of measured peaks, then the close in the same job (assemble, by coin, seal, seal check);
(3) no PRIORITY line (the JUDGE, 5 Oct 12:4xZ); (4) work folder work_DB2, heartbeat hb/DB2.txt; (5) a sealed day is refused (ruling b).
  python3 code/day_build_v7.py <D> [--print] [--after-file <path>]   the day job of D (and the pack jobs of any missing reader-day)
  python3 code/day_build_v7.py <D> --test <tag> [--print]   all 33 again into work_DB2/drivers_<tag>/r2_l0b, sealed there, compared with
      the built day; every part SAME writes work_DB2/GO_DB2_<tag>
  python3 code/day_build_v7.py days <D,D,...> [--chains 2] [--after-file <path>] [--print]   several days, at most <chains> at once
  python3 code/day_build_v7.py dayrun <D> <job> <P:mb,...> <at once> <MB> [--test <tag>]   (inside the day job)
Edition 4's text follows. day_build_v4.py: THE ONE DAY BUILD, edition 4 (DAYB for the JUDGE, 5 Oct 2026). PAPER F258. Edition 3 (day_build_v3.py 876439fb64877569)
with ONE change: the editions register V2 (MEM_MB = the peaks measured on 21 Jul plus 10 percent; the dispatcher's memory guard and the
heavy slots read MEM_MB). As edition 3: the build of edition 2 (day_build_v2.py
62439365d3e6dcba: edition 1 plus the light producers in one lane-holding batch job) and a TEST MODE, --scratch <tag>: the whole day again
into scratch roots (packs: work_DAYB/scratch_<tag>/packs; parts: work_DAYB/drivers_<tag>/r2_l0b, the 20 Jul drivers' own second-run root;
the drivers copied there byte for byte), as tests (no PRIORITY line, names without _l0b_), then every part compared with the sealed day
(text_sha16). Why: the owner's gate GO_MORE_DAYS (GATES_v3.tsv 09:41Z) holds every day after 21 Jul, so an edition is measured on 21 Jul again.
  python3 code/day_build_v4.py <D> --scratch <tag> [--print]   the test build of D into the scratch roots
  python3 code/day_build_v4.py compare <D> <l0b root>   every part of the scratch day against the sealed day
.
  python3 code/day_build_v2.py <D> [--print]   the plan: checks every sha16, the raw files of D and every lookback pack the 33 producers
      read, claims the job ids, writes every job from one template, files them (cp -n into Q_JUDGE/IN), prints the plan and writes it
      as ${DATA_DRIVE}/volat_l0b/<D>/BUILD_PLAN.tsv. --print: the same checks and the plan, nothing claimed, written or filed.
  python3 code/day_build_v2.py pack <reader> <d> <workers> <D>   (inside a job) one reader-day through PK's builder (pk_build_v1.one,
      the reader's own pack()), the coins producer day D reads on d (pk_build_v4.NEED2) that no marker holds yet; its marker DONE/<r>_<d>
      (or the next _v<k>); then GO_<D> and GO2_<D> when D's inputs are complete.
  python3 code/day_build_v2.py run <P> <D> <job> [--root <dir>]   (inside a job) producer P of day D by its 20 Jul driver (the copy
      named in the editions register), the 20 Jul call, written through l0b_write_v2.py.
  python3 code/day_build_v2.py batch <D> <job> <P:mb,P:mb,...> <at once> <MB>   (inside a job) the batch's members, each as 'run'
  python3 code/day_build_v2.py twice <D> <P,P,...>   files the second builds into work_DAYB/<D>/r2_l0b (after the seal)
Design: judge1_20260906/work/_judge_scratch/DAY_BUILD_DESIGN_V1.md. Registers: L0B_EDITIONS_V1.tsv, L0B_READER_MAP_V1.tsv."""
import csv, datetime, glob, gzip, hashlib, os, re, subprocess, sys, time

EDITION_OF_COMMAND = 58; SPLIT = os.environ.get('DB2_SPLIT') or ''; DONE_DIR = os.environ.get('DB2_DONE_DIR') or ''; DONE_DIR and os.makedirs(DONE_DIR, exist_ok=True); done_mark = lambda k, rc: ((lambda f: (f.write('%s\t%s\t%d\t%.3f\n' % (k[0], k[1], rc, time.time())), f.close()))(open(os.path.join(DONE_DIR, '.tmp_DONE_%s_%s' % k), 'w')), os.replace(os.path.join(DONE_DIR, '.tmp_DONE_%s_%s' % k), os.path.join(DONE_DIR, 'DONE_%s_%s' % k))); BARRIER = set(x for x in (os.environ.get('DB2_BARRIER') or '').split(',') if x); MARK = os.environ.get('DB2_BARRIER_MARK') or ''; HOLD = dict(x.split(':', 1) for x in (os.environ.get('DB2_HOLD') or '').split(',') if ':' in x); mark_up = lambda P, last: last if time.time() - last < 10.0 else ((lambda f: (f.write('%s\t%.3f\n' % (P, time.time())), f.close()))(open(MARK + '.tmp', 'w')), os.replace(MARK + '.tmp', MARK), time.time())[-1]; mark_down = lambda: MARK and os.path.exists(MARK) and os.replace(MARK, MARK + '.ended_%d' % int(time.time() * 1000)); FP_ON = os.environ.get('DB2_FOOTPRINT') in ('1', SPLIT or '1'); FP = __import__('pool_fp_v1') if FP_ON else None; EXT = set(x for x in (os.environ.get('DB2_EXT_MEMBERS') or '').split(',') if x); MARK_ONLY = set(x for x in (os.environ.get('DB2_MARK_ONLY') or '').split(',') if x); MARK_READ = os.environ.get('DB2_MARK_READ') or ''; EARLY = os.environ.get('DB2_EARLY_FILE') or ''; EARLY_CORES = float(os.environ.get('DB2_EARLY_CORES') or 0); EARLY_MB = int(os.environ.get('DB2_EARLY_MB') or 0); EARLY_UNTIL = float(os.environ.get('DB2_EARLY_UNTIL_S') or 0); EARLY_SMALL = int(os.environ.get('DB2_EARLY_SMALL_MB') or 0); PE1 = __import__('pool_early_v1') if (EXT or MARK_ONLY or MARK_READ or EARLY) else None   # L0_v4x (S), LAYERS 11 Oct 2026: DB2_SPLIT=first, a split's first pool (layer 0's members): no close; =second, its second pool (layer 0.5's day-build members): the record appended, the close over both pools' parts; L0_v5a (D): DB2_DONE_DIR, a DONE marker per member ended rc 0, written whole (temp, then renamed); L0_v5b (B) DB2_BARRIER, (M) DB2_BARRIER_MARK, (H) DB2_HOLD: their names made here, before this comment; L0_v5e (F) DB2_FOOTPRINT: FP_ON and FP made here, before this comment; L0_v5f (F2): DB2_FOOTPRINT=second: the split's second pool alone; L0_v5g (X0) EXT, MARK_ONLY, MARK_READ, EARLY, EARLY_CORES, EARLY_MB, PE1 made here, before this comment; L0_v5h (X7); L0_v5i (X8)
MAC = os.path.isdir('${DATA_DRIVE}') and os.path.isdir('${HOME_DIR}')
HM = os.path.expanduser('~/mnt')


def M(p):
    """a path of this machine as the Mac names it"""
    if MAC:
        return p
    return (p.replace(HM + '/WDBLACK', '${DATA_DRIVE}').replace(HM + '/Expansion', '/Volumes/Expansion')
            .replace(HM + '/dev', '${HOME_DIR}/dev'))


def _l0shim():
    """layer0 V1.0 (PATCHES_V1): the home's shim (bin/l0_shim_v1.py, L0_SHIM): dev-tree paths of the pinned copies read as this home's copies"""
    s = os.environ.get('L0_SHIM')
    if s:
        exec(compile(open(s).read(), s, 'exec'), globals())


_l0shim()
if '_l0m' not in globals():
    def _l0m(v):
        return v
_L0BOOT = ("import os, sys, runpy; sys.argv = sys.argv[1:]; sys.path[0] = os.path.dirname(os.path.abspath(sys.argv[0])); "
           "os.environ['PYTHONPATH'] = os.path.join(os.path.dirname(os.environ['L0_SHIM']), 'l0site') + os.pathsep + os.environ.get('PYTHONPATH', ''); "
           "exec(compile(open(os.environ['L0_SHIM']).read(), os.environ['L0_SHIM'], 'exec')); runpy.run_path(sys.argv[0], run_name='__main__')")


def L(p):
    """a Mac path as this machine sees it"""
    if MAC:
        return p
    return (p.replace('${DATA_DRIVE}', HM + '/WDBLACK').replace('/Volumes/Expansion', HM + '/Expansion')
            .replace('${HOME_DIR}/dev', HM + '/dev'))


CODE = os.environ['L0_FX'] + '/testbed/value_audit/code/L0_y52f11/value_audit/code'
REG = os.environ['L0_FX'] + '/testbed/value_audit/code/L0_y52f11/value_audit/registers'
FOR = os.environ['L0_FOR']
RUNNER = FOR + '/orch1_20260817/runner'
PACKS = '${DATA_DRIVE}/volat_year_20250910/packs'
PACKS_ROOT = os.environ.get('DB2_PACKS_ROOT') or ''                     # edition 26 (3): the members' packs root (KF tonight)
FROM_TAG = os.environ.get('DB2_FROM') or ''                             # edition 27 (5): the version a new version reuses


def from_dir(D):
    """edition 27 (5): the folder a version of D copies its reused parts from: <D>_<FROM_TAG> with --from, else the first seal"""
    return L(L0B) + '/' + ('%s_%s' % (D, FROM_TAG) if (FROM_TAG and FROM_TAG != 'first') else D)   # edition 31 (11): --from first


def member_packs(P):
    """edition 26 (3): the packs root member P reads: --packs-root when given, except STREAM_HEALTH (always packs_l0b)"""
    return L(PACKS_ROOT) if (PACKS_ROOT and P != 'STREAM_HEALTH') else L(PACKS)


def audit_pfx():
    """edition 47 (I): with DB2_AUDIT_DIR set, the audit folder and code/db2_audit_v1 first on PYTHONPATH (its sitecustomize), no bytecode written"""
    a = os.environ.get('DB2_AUDIT_DIR')
    if not a:
        return ''
    return 'DB2_AUDIT_DIR=%s PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=%s${PYTHONPATH:+:$PYTHONPATH} ' % (a, AUDIT_SITE)


def envpfx():
    """edition 26: the job's environment for its processes: the register and the packs root"""
    return 'DB2_EDITIONS=%s ' % EDITIONS + (('DB2_PACKS_ROOT=%s ' % PACKS_ROOT) if PACKS_ROOT else '') + (('DB2_FROM=%s ' % FROM_TAG) if FROM_TAG else '') + ''.join('%s=%s ' % (k, os.environ[k]) for k in ('DB2_L0B', 'DB2_L0B_OLD', 'DB2_FINAL_LOG', 'DB2_PE', 'DB2_VIEWS', 'DB2_BUILT_DIR', 'DB2_STATUS_DIR', 'DB2_CARDS_DIR', 'DB2_CODE_DIR', 'DB2_ARCH_DIR', 'DB2_E1R_HB', 'DB2_GUARD', 'DB2_SPARE_MB', 'DB2_LIVE_LAG_FILE', 'DB2_LOAD_HOLD', 'DB2_PEAKS_SINCE', 'DB2_AUDIT_PREFIXES', 'VOLAT_STORE', 'DB2_ORDER_FILE', 'DB2_BYCOIN_WORKERS') if os.environ.get(k)) + audit_pfx()   # edition 50 (S): VOLAT_STORE   # edition 32: the test roots; edition 47 (L) (H) (M) (I)
L0B = os.environ.get('DB2_L0B') or '${DATA_DRIVE}/volat_l0b'          # edition 32 (12): the l0b root (DB2_L0B only in a test)
L0B_OLD = os.environ.get('DB2_L0B_OLD') or '${DATA_DRIVE}/volat_l0b_old'   # edition 32 (12): where the older versions wait
WORK = '${DATA_DRIVE}/judge_scratch/work_DB2'
WORK_PK = '${DATA_DRIVE}/judge_scratch/work_PK'
HB = os.environ['L0_BOARDS'] + '/DB2.txt'
def _paths52():                                                                # edition 52 (T2): paths_v1 loaded privately, never in sys.modules
    import importlib.util
    _s = importlib.util.spec_from_file_location('_paths_v1_for_store_52', importlib.util.find_spec('paths_v1').origin)   # found on sys.path, not imported
    _m = importlib.util.module_from_spec(_s); _s.loader.exec_module(_m)
    return _m
_PT51 = _paths52()                                                              # edition 51 (T) / 52 (T2): the raw stores from paths_v1
STORE = _PT51.STORE or '/Volumes/Expansion/volat_archive/pulled_20260910_eramap/tardis/binance-futures'   # edition 51 (T): VOLAT_STORE, else Expansion
HLSTORE = os.path.join(os.path.dirname(STORE), 'hyperliquid')                    # edition 51 (T): its sibling, as the HL reader finds it
PY = '/Library/Frameworks/Python.framework/Versions/3.11/bin/python3'
EDITIONS = os.environ.get('DB2_EDITIONS') or ''   # edition 36 (pe): the VIEW of PRODUCER_EDITIONS (a full path), made by pe_view(); was   # edition 26 (1): the register by an argument
READER_MAP = REG + '/L0B_READER_MAP_V1.tsv'
FINAL_LOG = os.environ.get('DB2_FINAL_LOG') or REG + '/FINAL_DAYS_LOG.tsv'      # edition 32 (12): R4's log
P33 = 'A1 A2 A4 A5 A6 A7 B1 B2 B3 C1 C2 C3 C4 C5 C6 C7 C8 C9 C10 C11 C12 C13 D1 D2 D3 D4 D5 E1 E2 E3 Z1 Z2 Z3'.split()
RDIR = {'trades_v1': 'trades_v1', 'liquidations_v6': 'reader_v6', 'liquidations_v7': 'reader_v7', 'derivative_ticker_v2': 'derivative_ticker_v2',
        'hl_derivative_ticker_v1': 'hl_derivative_ticker_v1', 'book_ticker_v2': 'book_ticker_v2', 'quotes_v2': 'quotes_v2',
        'book_snapshot_25_v1': 'book_snapshot_25_v1', 'news_v1': 'news_v1'}
DIRR = {v: k for k, v in RDIR.items()}
# the packs of D: (reader, workers, MEM_MB = PEAKS_20261005 peak per worker x workers + 10 percent, declared minutes, WRITES_MB), in feed order
PACK_PLAN = [('book_ticker_v2', 6, 17700, 5, 1500), ('book_snapshot_25_v1', 8, 14100, 6, 2000), ('quotes_v2', 4, 4700, 3, 400),
             ('trades_v1', 6, 9700, 3, 300), ('derivative_ticker_v2', 6, 2400, 3, 100), ('liquidations_v6', 6, 3500, 3, 50),
             ('liquidations_v7', 6, 4300, 3, 50), ('hl_derivative_ticker_v1', 6, 1300, 3, 50), ('news_v1', 1, 600, 3, 20)]
RAW = {'trades_v1': ['trades'], 'liquidations_v6': ['liquidations', 'trades'], 'liquidations_v7': ['liquidations', 'trades'],
       'derivative_ticker_v2': ['derivative_ticker'], 'book_ticker_v2': ['book_ticker'], 'quotes_v2': ['quotes'],
       'book_snapshot_25_v1': ['book_snapshot_25'], 'hl_derivative_ticker_v1': ['hl'], 'news_v1': ['news']}


def sha16(p):
    with open(p, 'rb') as f:
        return hashlib.sha256(f.read()).hexdigest()[:16]


def shift(D, k):
    return (datetime.date(int(D[:4]), int(D[4:6]), int(D[6:])) + datetime.timedelta(days=k)).strftime('%Y%m%d')


def ymd(D):
    return '%s-%s-%s' % (D[:4], D[4:6], D[6:])


def utc():
    return datetime.datetime.now(datetime.timezone.utc).strftime('%a %b %d %H:%M:%S UTC %Y')


def hb(line):
    with open(L(HB), 'a') as f:
        f.write('%s %s\n' % (utc(), line))


def table(path):
    rows = [l.rstrip('\n').split('\t') for l in open(L(path)) if l.strip() and not l.startswith('#')]
    return [dict(zip(rows[0], r)) for r in rows[1:]]


def editions():
    return {r['producer']: {k: _l0m(v) for k, v in r.items()} for r in table(EDITIONS)}


def reader_map():
    out = {}
    for r in table(READER_MAP):
        out.setdefault(r['producer'], []).append((r['reader'], int(r['first_back']), int(r['last_back'])))
    return out


def pk_modules(D):
    """PK's builder, imported read only (no bytecode written into work_PK), with the producer days set to [D]"""
    sys.dont_write_bytecode = True
    for p in (L(WORK_PK), L(CODE)):
        if p not in sys.path:
            sys.path.insert(0, p)
    import pk_build_v1 as K
    import pk_build_v4 as K4
    K.PDAYS[:] = [D]
    K.HB = L(HB); K4.HB = L(HB)
    return K, K4


def marker_paths(reader, d, root=None):
    base = (root or L(PACKS)) + '/DONE/%s_%s' % (reader, d)
    return [p for p in [base] + sorted(glob.glob(base + '_v[0-9]*'), key=lambda x: int(x.rsplit('_v', 1)[1])) if os.path.exists(p)]


def marker_syms(p):
    out = set()
    for l in open(p):
        x = l.rstrip('\n').split('\t')
        if len(x) >= 3 and not l.startswith('#') and x[0] != 'coin' and x[2] != 'IN_V1_MARKER':
            out.add(x[1])
    return out


def have_syms(reader, d, root=None):
    s = set()
    for p in marker_paths(reader, d, root):
        s |= marker_syms(p)
    if reader == 'news_v1' and marker_paths(reader, d, root):
        s.add('NEWSUSDT')
    return s


def next_marker(reader, d, root=None):
    base = (root or L(PACKS)) + '/DONE/%s_%s' % (reader, d)
    if not os.path.exists(base):
        return base
    k = 2
    while os.path.exists('%s_v%d' % (base, k)):
        k += 1
    return '%s_v%d' % (base, k)


def pack(reader, d, workers, D, root=None):
    """one reader-day through PK's builder: the coins of d that producer day D reads and no marker holds; a new marker"""
    K, K4 = pk_modules(D)
    import paths_v1 as PT
    t0 = time.time(); mod = K.READERS[reader][0]; msha = sha16(os.path.join(L(CODE), mod + '.py'))
    rp = root or L(PACKS)
    want = K4.coins2(reader, d, PT.FOR); have = have_syms(reader, d, rp)
    todo = [(c, s) for c, s in want if s not in have]
    mk = next_marker(reader, d, rp)
    print('DAYB PACK %s %s for day %s: %d coins wanted, %d in markers, %d to build, %d workers, marker %s, module %s %s' % (
        reader, d, D, len(want), len(want) - len(todo), len(todo), workers, mk, mod, msha), flush=True)
    if not todo:
        print('nothing to build', flush=True); return 0

    def size(s):
        st = K.STREAM.get(reader)
        p = '%s/%s_%s_%s.csv.gz' % (PT.STORE, st, s, ymd(d)) if st else ''
        return os.path.getsize(p) if p and os.path.exists(p) else 0
    todo.sort(key=lambda cs: -size(cs[1]))
    jobs = [(reader, d, rp, c, s, False) for c, s in todo]
    res = []
    pr = lambda r: print('\t'.join(str(x) for x in (r[0], r[1], r[2], r[4], r[5], ';'.join(r[3]), r[6])), flush=True)
    if workers > 1 and len(jobs) > 1:
        from multiprocessing import Pool
        with Pool(min(workers, len(jobs))) as p:
            for r in p.imap_unordered(K.one, jobs, chunksize=1):
                res.append(r); pr(r)
    else:
        for j in jobs:
            r = K.one(j); res.append(r); pr(r)
    secs = round(time.time() - t0, 1); bad = [r for r in res if r[2] == 'FAILED']
    n = sum(len([p for p in r[3] if p.endswith('.npz')]) for r in res); b = sum(r[4] for r in res)
    nop = [r[0] for r in res if not r[3]]
    print('DAYB PACK %s %s: %d packs, %d bytes, %d coins built, %d without a pack (%s), %d failed, %.1f s' % (reader, d, n, b, len(res),
          len(nop), ','.join(nop), len(bad), secs), flush=True)
    if bad:
        hb('%s %s FAIL %d of %d coins: %s' % (reader, d, len(bad), len(res), '; '.join('%s %s' % (r[0], r[6][:120]) for r in bad[:3])))
        return 3
    os.makedirs(os.path.dirname(mk), exist_ok=True)
    with open(mk, 'x') as f:
        f.write('# DAYB marker %s %s: %d packs built now, %d bytes, %d coins built now (%d without a pack, the reader says why), %d coins in '
                'all for producer day %s (%d in earlier markers); %.1f s with %d workers; module %s %s; built by day_build_v1.py through '
                'pk_build_v1.one (the reader\'s own pack()); root %s; written %s\n' % (reader, d, n, b, len(res), len(nop), len(want), D,
                len(want) - len(todo), secs, workers, mod, msha, rp, utc()))
        f.write('coin\tsymbol\tstatus\tbytes\tseconds\tpacks\n')
        for r in sorted(res):
            f.write('%s\t%s\t%s\t%d\t%.1f\t%s\n' % (r[0], r[1], r[2], r[4], r[5], ';'.join(r[3])))
    hb('%s %s PASS packed %d packs %.1f MB (%s; %d coins, %d without a pack: %s; %.0f s, %d workers)' % (reader, d, n, b / 1e6,
       os.path.basename(mk), len(res), len(nop), ','.join(nop) or '-', secs, workers))
    try:
        if not root:
            K.go_check(L(PACKS), [D]); K4.go2_check(L(PACKS), PT.FOR)
    except Exception as e:
        print('GO check: %s' % e, flush=True)
    return 0


def make_links(lk, D, spec, src_root=None):
    """one symlink per shared pack file <rdir>/<sub>/<day>.npz of each 'rdir:offset' of spec (the 20 Jul job's own link loops)"""
    os.makedirs(lk)
    n = 0
    for it in [x for x in spec.split(';') if x and x != '-']:
        rdir, off = it.split(':'); day = shift(D, int(off)); src = (src_root or L(PACKS)) + '/' + rdir
        for sub in sorted(os.listdir(src)) if os.path.isdir(src) else []:
            f = os.path.join(src, sub, day + '.npz')
            if os.path.exists(f):
                os.makedirs(os.path.join(lk, rdir, sub), exist_ok=True)
                os.symlink(f, os.path.join(lk, rdir, sub, day + '.npz')); n += 1
    return n


def run(P, D, J, root=None, drivers=None, wtag=''):
    """producer P of day D by its 20 Jul driver's copy, the 20 Jul call, the writer edition 2"""
    ed = editions()[P]; rm = reader_map().get(P, [])
    W = L(WORK) + '/' + D + wtag; drv = L(ed['driver']); style = ed['packs_style']; r2 = '_r2' if root else ''
    if drivers:
        drv = os.path.join(L(drivers), os.path.basename(drv))
    if sha16(drv) != ed['driver_sha16']:
        print('DRIVER sha16 %s is not the register\'s %s' % (sha16(drv), ed['driver_sha16']), flush=True); return 8
    os.makedirs(W, exist_ok=True)
    links = []; pn = ''
    if style in ('job_links', 'pn_links'):
        lk = '%s/links_%s_%s%s' % (W, P, J, r2); n = make_links(lk, D, ed['job_links'])
        os.environ['VOLAT_PACKS'] = lk; links.append(lk); pn = lk if style == 'pn_links' else ''
        print('LINKS %s %s: %d pack links in %s' % (P, D, n, lk), flush=True)
    elif style == 'pn_root':
        pn = '%s/pn_%s_%s%s' % (W, P, J, r2); os.makedirs(pn); os.environ['VOLAT_PACKS'] = L(PACKS); links.append(pn)
    elif style == 'pn':
        pn = '%s/pn_%s_%s%s' % (W, P, J, r2); os.makedirs(pn); os.environ['VOLAT_PACKS'] = L(PACKS); links.append(pn)
    elif style == 'driver_dir':
        lk = os.path.join(os.path.dirname(drv).replace(os.path.join(os.environ['L0_HOME'], 'drivers'), os.environ['L0_SCRATCH']), 'packs_%s_%s%s' % (P, D, r2)); os.environ['VOLAT_PACKS'] = lk; links.append(lk)   # L0_v3: a driver_dir member's links stay on the WDBLACK (L0_HOME)
    else:
        lk = L(WORK) + '/links/packs_%s_%s_%s' % (J, P, D); os.environ['VOLAT_PACKS'] = lk; links.append(lk)
    argv = ed['argv'].format(D=D, J=J, PN=pn, ROOT=M(root) if root else L0B).split()
    if root and style != 'pn_root':
        argv += {'driver_links': ['--root', root], 'driver_dir': ['--r2']}.get(style, ['--root=' + root])
    markers = []
    for reader, a, b in rm:
        for k in range(a, b + 1):
            markers += marker_paths(reader, shift(D, k))
    st = L(REG) + '/' + ed['settings'] if ed['settings'] != '-' else '-'
    for p in (L(CODE), os.path.dirname(drv)):
        if p not in sys.path:
            sys.path.insert(0, p)
    import importlib.util
    import l0b_write_v1 as W1
    import l0b_write_v2 as W2
    W2.configure(job=J, driver=drv, command=os.path.abspath(__file__), settings=st, markers=markers, links=links)
    W1.write_day_file = W2.write_day_file
    if os.environ.get('DB2_DIRECT') == '1':                                   # edition 59 (TREE, Y2 W1): the one format, no text day
        for p in os.environ.get('DB2_DIRECT_PATHS', '').split(os.pathsep):
            if p and p not in sys.path:
                sys.path.insert(0, p)
        import l0b_direct_v1 as DX
        f3 = DX.install(W1)
    name = os.path.splitext(os.path.basename(drv))[0]
    spec = importlib.util.spec_from_file_location(name, drv); mod = importlib.util.module_from_spec(spec); sys.modules[name] = mod
    spec.loader.exec_module(mod)
    sys.argv = [drv] + argv
    print('DAYB RUN %s %s job %s: driver %s %s, style %s, argv %s, VOLAT_PACKS %s, %d markers, writer l0b_write_v2.py %s' % (
        P, D, J, drv, ed['driver_sha16'], style, ' '.join(argv), os.environ['VOLAT_PACKS'], len(markers), W2.BUILDER_SHA16), flush=True)
    t0 = time.time(); rc = 0
    try:
        mod.main()
    except SystemExit as e:
        rc = e.code if isinstance(e.code, int) else (0 if e.code is None else 1)
    mf = os.path.join(root or L(L0B), D, 'parts', P + '.manifest.tsv') if not (root and style == 'driver_dir') else \
        os.path.join(os.path.dirname(drv).replace(os.path.join(os.environ['L0_HOME'], 'drivers'), os.environ['L0_SCRATCH']), 'r2_l0b', D, 'parts', P + '.manifest.tsv')   # L0_v3: data on the WDBLACK (L0_HOME)
    v = {}
    if os.path.exists(mf):
        x = open(mf).read().splitlines(); v = dict(zip(x[0].split('\t'), x[1].split('\t')))
    ok = rc == 0 and v.get('verdict') in ('NO_T5', 'EQUAL')
    hb('%s %s %s %s in %.1f s (job %s, day() %s s, text_sha16 %s, rc %s)' % (P, D, ('PASS built' if ok else 'FAIL') + (' r2' if root else ''),
       v.get('verdict', 'no manifest'), time.time() - t0, J, v.get('seconds', '?'), v.get('text_sha16', '?'), rc))
    return rc if rc else (0 if ok else 5)


# EDITION 2 (DAYB, 5 Oct 2026, from the 21 Jul speed table: the largest wait on the critical path was a lane: C5 waited 302 s for one,
# behind 29 producers, while the CPU was 30 to 67 percent idle in the first 4 minutes): the light producers (each under 4,100 MB
# measured on 21 Jul, read only the small early packs) run in ONE lane-holding job, up to MAXPAR at once inside it, each started as soon
# as its own pack markers exist and the batch's memory (21 Jul measured peaks plus 10 percent) allows, longest first.
BATCHES = [('L', 'A1 A2 A4 A5 A7 B1 B2 B3 E1 E2 E3 Z1 Z2 Z3'.split(), 8, 24000)]
PEAKS_FILE = '${DATA_DRIVE}/judge_scratch/board/PEAKS_20261005.tsv'


def measured_mb(P):
    """the highest measured peak of P's l0b jobs of July days in PEAKS (MB), else the register's mem_mb"""
    best = 0
    try:
        for l in open(L(PEAKS_FILE)):
            t = l.rstrip('\n').split('\t')
            if len(t) >= 6 and re.search(r'_l0b_%s_2026\d{4}$' % P, t[1]) and t[3].isdigit() and int(t[3]) >= 50 and t[5].isdigit() and int(t[5]) > 0:
                best = max(best, int(t[3]))
    except OSError:
        pass
    return int(round(best * 1.1 / 100.0)) * 100 if best else int(editions()[P]['mem_mb'])


def batch(D, J, spec, maxpar, budget, root=None, drivers=None, packs_root=None, wtag=''):
    """(inside a job) the members of spec 'P:mb,P:mb' run as 'run P D J' subprocesses, each when its markers exist and the memory allows"""
    eds = editions(); rmap = reader_map(); W = L(WORK) + '/' + D + wtag; me = os.path.abspath(__file__)
    mem = dict((x.split(':')[0], int(x.split(':')[1])) for x in spec.split(','))
    order = sorted(mem, key=lambda P: -float(eds[P]['seconds_20jul'] or 0))
    need = {P: sorted({(packs_root or L(PACKS)) + '/DONE/%s_%s' % (r, D) for r, a, b in rmap[P] if a <= 0 <= b}) for P in order}
    extra = (['--root', root, '--drivers', drivers] if root else []) + (['--wtag', wtag] if wtag else [])
    running = {}; rcs = {}; t00 = time.time()
    print('DAYB BATCH %s job %s: %d members %s, at most %d at once, %d MB' % (D, J, len(order), ' '.join(order), maxpar, budget), flush=True)
    while order or running:
        for P in list(running):
            p, t0, m, fh = running[P]
            if p.poll() is not None:
                fh.close(); rcs[P] = p.returncode; del running[P]
                print('MEMBER %s END %s rc %d in %.1f s' % (P, datetime.datetime.now(datetime.timezone.utc).strftime('%H:%M:%S'), p.returncode, time.time() - t0), flush=True)
        for P in list(order):
            if len(running) >= maxpar:
                break
            if not all(os.path.exists(x) for x in need[P]):
                continue
            if running and sum(v[2] for v in running.values()) + mem[P] > budget:
                continue
            fh = open('%s/JOB%s_%s.log' % (W, J, P), 'a')
            p = subprocess.Popen([sys.executable, me, 'run', P, D, str(J)] + extra, stdout=fh, stderr=subprocess.STDOUT)
            running[P] = (p, time.time(), mem[P], fh); order.remove(P)
            print('MEMBER %s START %s (%d MB, %d running)' % (P, datetime.datetime.now(datetime.timezone.utc).strftime('%H:%M:%S'), mem[P], len(running)), flush=True)
        time.sleep(0.5)
    bad = [P for P, r in rcs.items() if r != 0]
    print('DAYB BATCH %s job %s: %d members in %.1f s, %d failed %s' % (D, J, len(rcs), time.time() - t00, len(bad), ' '.join(bad)), flush=True)
    return 0 if not bad else 5


TPL = '''# JOB {name}
# WRITES new files only: {writes}; the log {W}/JOB{J}.log; lines appended to {HB}
# QUEUE Q_JUDGE (declared minutes: {mins})
# WRITES_MB: {wmb}
# MEM_MB: {mem}
# DRIVE: READS {drive}
{prio}{after}# DB2 (the JUDGE lane), 5 Oct 2026: the one day build of {D}, edition {E} (code/day_build_v{E}.py {csha}): {what}. PAPER F258.
set -u; set +x
J={J}; D={D}; W={W}; L=$W/JOB$J.log; T00=$(date +%s)
PY={PY}
log(){{ echo "[$(date -u +%Y-%m-%dT%H:%M:%SZ)] $*" >> "$L"; }}
log "JOB $J START (pid $$)"
C={CODE}
cd $C || exit 7
ck(){{ test "$(shasum -a 256 "$1" | cut -c1-16)" = "$2" || {{ log "sha16 FAIL $1"; exit 8; }}; }}
{checks}
log "sha16 checks passed"
mkdir -p $W; export PYTHONDONTWRITEBYTECODE=1 VOLAT_PACKS={PACKS}
{cmd}
log "JOB $J DONE rc $r in $(( $(date +%s)-T00 )) s"; exit $r
'''


POOL_TPL = TPL.replace('# MEM_MB: {mem}\n', '# MEM_MB: {mem}\n# CORES {cores}\n', 1)                # edition 33 (13): the pool's header
assert '# CORES {cores}' in POOL_TPL


def raw_paths(reader, sym, d):
    b = sym[:-4]
    if reader == 'hl_derivative_ticker_v1':
        hn = 'k' + b[4:] if b.startswith('1000') else b
        return [L(HLSTORE) + '/derivative_ticker_%s_%s.csv.gz' % (hn, ymd(d))]
    if reader == 'news_v1':
        return [os.path.dirname(L(FOR)) + '/volat_archive/pulled_20260807/gdelt_raw/gdelt_gkg_filtered_%s.csv' % d]
    st = {'liquidations_v6': ['liquidations', 'trades'], 'liquidations_v7': ['liquidations', 'trades']}.get(reader, RAW[reader])
    return [L(STORE) + '/%s_%s_%s.csv.gz' % (s, sym, ymd(d)) for s in st]


def raw_ok(p, now):
    if not os.path.exists(p):
        return 'missing'
    st = os.stat(p)
    if st.st_size == 0:
        return 'empty'
    if p.endswith('.gz'):
        with open(p, 'rb') as f:
            if f.read(2) != b'\x1f\x8b':
                return 'not gzip'
    if now - st.st_mtime < 600:
        return 'written under 10 minutes ago'
    return ''


def plan(D, do_file, scratch=None):
    t0 = time.time(); now = time.time(); eds = editions(); rmap = reader_map(); E = EDITION_OF_COMMAND
    me = os.path.abspath(__file__); csha = sha16(me); W = WORK + '/' + D; rows = []; bad = []
    SP = SDRV = SR = None; wtag = ''; nm = 'l0b'
    if scratch:
        wtag = '_' + scratch; W = WORK + '/' + D + wtag; SP = WORK + '/scratch_%s/packs' % scratch; SDRV = WORK + '/drivers_%s' % scratch
        SR = SDRV + '/r2_l0b'; nm = 'dayb%d' % E
        if do_file:
            os.makedirs(L(SDRV), exist_ok=True); os.makedirs(L(SP) + '/DONE', exist_ok=True)
            for P in P33:
                src = L(eds[P]['driver']); dst = L(SDRV) + '/' + os.path.basename(src)
                if not os.path.exists(dst):
                    subprocess.run(['cp', '-n', src, dst])
                if sha16(dst) != eds[P]['driver_sha16']:
                    print('DRIVER COPY %s is not %s' % (dst, eds[P]['driver_sha16'])); return 2
    for P in P33:
        e = eds[P]
        for f, s in [(L(CODE) + '/' + e['edition'], e['edition_sha16']), (L(e['driver']), e['driver_sha16'])] + \
                [((L(CODE) + '/' + x.split('=')[0]) if not x.startswith('/') else L(x.split('=')[0]), x.split('=')[1]) for x in e['sha16_checks_20jul'].split(',') if x]:
            if not os.path.exists(f) or sha16(f) != s:
                bad.append('%s: %s is not %s' % (P, f, s))
    if bad:
        print('SHA16 CHECK FAILED:\n  ' + '\n  '.join(bad)); return 2
    built = [] if scratch else [P for P in P33 if os.path.exists(L(L0B) + '/%s/parts/%s.manifest.tsv' % (D, P))]
    K, K4 = pk_modules(D)
    import paths_v1 as PT
    gaps = []; packjobs = []
    for reader, w, mem, mins, wmb in PACK_PLAN:
        for d in sorted(K.days_for(reader, [D]), reverse=True):
            want = K4.coins2(reader, d, PT.FOR); have = have_syms(reader, d)
            todo = [s for c, s in want if s not in have]
            if scratch and d == D:
                packjobs.append((reader, d, w, mem, mins, wmb, SP + '/DONE/%s_%s' % (reader, d), len(want), len(want))); todo = []
            if d == D:
                for s in todo:                                  # edition 10: only the coins still to pack
                    for p in raw_paths(reader, s, d):
                        why = raw_ok(p, now)
                        if why:
                            gaps.append((reader, s, d, M(p), why))
            if todo:
                packjobs.append((reader, d, w, mem, mins, wmb, next_marker(reader, d), len(todo), len(want)))
    newm = {(r, d): mk for r, d, w, mem, mins, wmb, mk, nt, nw in packjobs}
    prods = sorted([P for P in P33 if P not in built], key=lambda P: -float(eds[P]['seconds_20jul'] or 0))
    after = {}
    for P in prods:
        a = []
        for reader, f, b in rmap[P]:
            for k in range(f, b + 1):
                d = shift(D, k)
                if (reader, d) in newm:
                    a.append(newm[(reader, d)])
                elif not marker_paths(reader, d):
                    a.append(L(PACKS) + '/DONE/%s_%s' % (reader, d))
        after[P] = sorted(set(a))
    bjobs = []; bmem = {}
    for tag, members, maxpar, budget in BATCHES:
        ms = [P for P in members if P in prods]
        if ms:
            bjobs.append((tag, ms, maxpar, budget)); bmem.update({P: measured_mb(P) for P in ms})
    batched = {P for b in bjobs for P in b[1]}
    prods = [P for P in prods if P not in batched]
    n = len(packjobs) + len(bjobs) + len(prods) + 1
    ids = list(range(900000, 900000 + n))
    if do_file:
        out = subprocess.run([sys.executable, 'tools/job_alloc.py', 'claim', 'JUDGE', str(n)], cwd=L(FOR), capture_output=True, text=True)
        ids = [int(x) for x in re.findall(r'^\s*(\d+)\s*$', out.stdout, re.M)]
        if len(ids) != n:
            print('CLAIM FAILED: %r %r' % (out.stdout[-300:], out.stderr[-300:])); return 3
    jobs = []; i = 0
    for reader, d, w, mem, mins, wmb, mk, nt, nw in packjobs:
        J = ids[i]; i += 1; name = ('%d_judge_' + ('dayb%d_' % E if scratch else '') + 'packs_%s_%s') % (J, reader, d)
        checks = ['ck %s/day_build_v%d.py %s' % (CODE, E, csha), 'ck %s/pk_build_v1.py %s' % (WORK_PK, sha16(L(WORK_PK) + '/pk_build_v1.py')),
                  'ck %s/pk_build_v4.py %s' % (WORK_PK, sha16(L(WORK_PK) + '/pk_build_v4.py')),
                  'ck prod_reader_%s.py %s' % (reader, sha16(L(CODE) + '/prod_reader_%s.py' % reader)), 'ck paths_v1.py %s' % sha16(L(CODE) + '/paths_v1.py')]
        jobs.append(dict(kind='pack', J=J, name=name, what='%s %s' % (reader, d), mem=mem, mins=mins, wmb=wmb, w=w, after=[], checks=checks,
                         writes='the packs of %s for %s under %s/%s/ (the reader\'s own layout), the marker %s, GO_%s and GO2_%s when complete' % (
                             reader, d, PACKS, RDIR[reader], mk.replace(L(PACKS), PACKS), D, D),
                         drive='the Tardis raw files of %s of %s on /Volumes/Expansion, read only; the rosters' % (reader, d),
                         cmd='$PY day_build_v%d.py pack %s %s %d $D%s >> "$L" 2>&1; r=$?' % (E, reader, d, w, (' --packs-root ' + SP) if (scratch and d == D) else ''),
                         note='%d of %d coins to build' % (nt, nw)))
    for tag, ms, maxpar, budget in bjobs:
        J = ids[i]; i += 1; name = ('%d_judge_' + (nm + '_batch_' if scratch else 'l0bbatch_') + '%s_%s') % (J, tag, D)
        checks = ['ck %s/day_build_v%d.py %s' % (CODE, E, csha), 'ck l0b_write_v2.py %s' % sha16(L(CODE) + '/l0b_write_v2.py'),
                  'ck %s %s' % (EDITIONS, sha16(L(EDITIONS))),
                  'ck ../registers/%s %s' % (os.path.basename(READER_MAP), sha16(L(READER_MAP)))]
        for P in ms:
            for c in ['ck %s %s' % ((SDRV + '/' + os.path.basename(eds[P]['driver'])) if scratch else eds[P]['driver'], eds[P]['driver_sha16'])] + ['ck %s %s' % tuple(x.split('=')) for x in eds[P]['sha16_checks_20jul'].split(',') if x]:
                if c not in checks:
                    checks.append(c)
        spec = ','.join('%s:%d' % (P, bmem[P]) for P in ms)
        jobs.append(dict(kind='batch', J=J, name=name, what='batch %s: %s' % (tag, ' '.join(ms)), mem=budget, mins=10, wmb=300 * len(ms), w=maxpar,
                         after=sorted({a for P in ms for a in after[P]}), checks=checks,
                         writes='links or packs folders of its members in %s and work_DAYB/links; for each member P %s/%s/<P>.tsv.gz, parts/<P>.manifest.tsv and parts/<P>.inputs.tsv through code/l0b_write_v2.py; the members logs %s/JOB<job>_<P>.log' % (W, L0B, D, W),
                         drive='the shared packs on the WDBLACK through links, read only; the Tardis files of the days they read on /Volumes/Expansion only for a pack missing there and for the readers checks, read only',
                         cmd='$PY day_build_v%d.py batch $D $J %s %d %d%s >> "$L" 2>&1; r=$?' % (E, spec, maxpar, budget,
                             (' --root %s --drivers %s --packs-root %s --wtag %s' % (SR, SDRV, SP, wtag)) if scratch else ''),
                         note='members (MB: 21 Jul measured peak plus 10 percent): %s' % spec))
    for P in prods:
        e = eds[P]; J = ids[i]; i += 1; name = ('%d_judge_' + nm + '_%s_%s') % (J, P, D)
        checks = ['ck %s/day_build_v%d.py %s' % (CODE, E, csha), 'ck l0b_write_v2.py %s' % sha16(L(CODE) + '/l0b_write_v2.py'),
                  'ck %s %s' % (EDITIONS, sha16(L(EDITIONS))),
                  'ck ../registers/%s %s' % (os.path.basename(READER_MAP), sha16(L(READER_MAP))), 'ck %s %s' % ((SDRV + '/' + os.path.basename(e['driver'])) if scratch else e['driver'], e['driver_sha16'])]
        checks += ['ck %s %s' % tuple(x.split('=')) for x in e['sha16_checks_20jul'].split(',') if x]
        jobs.append(dict(kind='producer', J=J, name=name, what='%s (%s %s)' % (P, e['edition'], e['edition_sha16']), mem=int(e['mem_mb']),
                         mins=max(3, int(e['minutes_20jul'])), wmb=300, w='', after=after[P], checks=checks,
                         writes='a links or packs folder of the job in %s; %s/%s/%s.tsv.gz, parts/%s.manifest.tsv and parts/%s.inputs.tsv through code/l0b_write_v2.py' % (W, L0B, D, P, P, P),
                         drive='the shared packs on the WDBLACK through links, read only; the Tardis files of the days it reads on /Volumes/Expansion only for a pack missing there, read only',
                         cmd='$PY day_build_v%d.py run %s $D $J%s >> "$L" 2>&1; r=$?' % (E, P, (' --root %s --drivers %s --wtag %s' % (SR, SDRV, wtag)) if scratch else ''), note='20 Jul day() %s s; driver %s' % (e['seconds_20jul'], os.path.basename(e['driver']))))
    J = ids[i]; name = ('%d_judge_' + nm + '_close_%s') % (J, D)
    checks = ['ck %s/day_build_v%d.py %s' % (CODE, E, csha), 'ck l0b_write_v1.py %s' % sha16(L(CODE) + '/l0b_write_v1.py'),
              'ck l0b_bycoin_v1.py %s' % sha16(L(CODE) + '/l0b_bycoin_v1.py'), 'ck l0b_seal_v1.py %s' % sha16(L(CODE) + '/l0b_seal_v1.py')]
    cmd = ('$PY l0b_write_v1.py assemble $D >> "$L" 2>&1 || { r=$?; log "assemble rc $r"; exit 3; }\n'
           '$PY l0b_bycoin_v1.py $D %s >> "$L" 2>&1 || { r=$?; log "bycoin rc $r"; exit 4; }\n'
           '$PY l0b_seal_v1.py $D --plan %s/$D/BUILD_PLAN.tsv --editions %s --command %s/day_build_v%d.py >> "$L" 2>&1 || { r=$?; log "seal rc $r"; exit 5; }\n'
           '$PY l0b_seal_v1.py check $D >> "$L" 2>&1; r=$?\n'
           'echo "$(date -u) built $D $(tail -1 $L) (job $J, close rc $r)" >> %s') % (L0B, L0B, EDITIONS, CODE, E, HB)
    if scratch:
        cmd = ('$PY -c "import l0b_write_v1 as W; W.assemble(\'$D\', root=\'%s\')" >> "$L" 2>&1 || { r=$?; log "assemble rc $r"; exit 3; }\n'
               '$PY l0b_bycoin_v1.py $D %s >> "$L" 2>&1 || { r=$?; log "bycoin rc $r"; exit 4; }\n'
               '$PY l0b_seal_v1.py $D --root %s --plan %s/$D/BUILD_PLAN.tsv --editions %s --command %s/day_build_v%d.py >> "$L" 2>&1 || { r=$?; log "seal rc $r"; exit 5; }\n'
               '$PY l0b_seal_v1.py check $D --root %s >> "$L" 2>&1; r=$?\n'
               '$PY day_build_v%d.py compare $D %s >> "$L" 2>&1') % (SR, SR, SR, SR, EDITIONS, CODE, E, SR, E, SR)
        checks.append('ck day_build_v%d.py %s' % (E, csha))
    jobs.append(dict(kind='close', J=J, name=name, what='assemble, by coin, seal, seal check', mem=1000, mins=3, wmb=500, w='',
                     after=(['job ^%d_' % j['J'] for j in jobs if j['kind'] in ('producer', 'batch')] if scratch else ['l0b %s ALL' % D]), test=bool(scratch), checks=checks, writes='%s/%s/MANIFEST_%s.tsv, by_coin/, SEAL_%s.tsv; the day folder made read-only' % (L0B, D, D, D),
                     drive='nothing on /Volumes/Expansion', cmd=cmd, note='after the 33'))
    for j in jobs:
        j['test'] = bool(scratch)
    return D, jobs, gaps, built, do_file, t0, csha, W, SR


def write_jobs(D, jobs, gaps, built, do_file, t0, csha, W, SR=None):
    E = EDITION_OF_COMMAND; wl = L(W); filed = []
    if do_file:
        os.makedirs(wl, exist_ok=True)
    for j in jobs:
        aft = ''.join('# AFTER: %s\n' % (c if c.split()[0] in ('l0b', 'job', 'hb') else 'file ' + c.replace(L(PACKS), PACKS)) for c in j['after'])
        prio = ''                                                     # edition 7: never a PRIORITY line
        txt = TPL.format(name=j['name'], writes=j['writes'], W=W, J=j['J'], HB=HB, mins=j['mins'], wmb=j['wmb'], mem=j['mem'], drive=j['drive'],
                         prio=prio, after=aft, D=D, E=E, csha=csha, what=j['kind'] + ' ' + j['what'], PY=PY, CODE=CODE,
                         checks='\n'.join(j['checks']), PACKS=PACKS, cmd=j['cmd'])
        if len(txt[:txt.index('set -u')]) > 3900:
            raise SystemExit('the header of %s is over 3,900 characters' % j['name'])
        j['text'] = txt
        if do_file:
            tmp = '%s/%s.job.sh.tmp' % (wl, j['name'])
            with open(tmp, 'x') as f:
                f.write(txt)
            if subprocess.run(['bash', '-n', tmp]).returncode != 0:
                raise SystemExit('bash -n failed: %s' % tmp)
    if do_file:
        for j in jobs:
            dst = L(RUNNER) + '/Q_JUDGE/IN/%s.job.sh' % j['name']
            r = subprocess.run(['cp', '-n', '%s/%s.job.sh.tmp' % (wl, j['name']), dst])
            j['filed'] = datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ') if r.returncode == 0 and os.path.exists(dst) else 'NOT FILED'
            filed.append(j['name'])
            hb('%s filed %s' % (j['what'].split(' (')[0], j['name']))
    cols = ['job_id', 'job', 'kind', 'what', 'priority', 'mem_mb', 'workers', 'declared_minutes', 'after', 'filed_utc', 'note']
    lines = ['\t'.join(cols)]
    for j in jobs:
        lines.append('\t'.join(str(x) for x in (j['J'], j['name'], j['kind'], j['what'], 2, j['mem'], j['w'], j['mins'],
                     ';'.join(j['after']).replace(L(PACKS), PACKS) or '-', j.get('filed', '-'), j['note'])))
    for g in gaps:
        lines.append('\t'.join(['-', '-', 'gap', '%s %s %s' % g[:3], '-', '-', '-', '-', '-', '-', '%s: %s' % (g[4], g[3])]))
    for P in built:
        lines.append('\t'.join(['-', '-', 'built', P, '-', '-', '-', '-', '-', '-', 'built already: never built twice']))
    head = '# BUILD_PLAN %s: day_build_v%d.py %s; editions %s %s; reader map %s %s; %d jobs (%d packs, %d batches, %d producers alone, %d day jobs with the close inside); %d gaps; %d built already; planned %s in %.1f s\n' % (
        D, E, csha, os.path.basename(EDITIONS), sha16(L(EDITIONS)), os.path.basename(READER_MAP), sha16(L(READER_MAP)), len(jobs),
        sum(1 for j in jobs if j['kind'] == 'pack'), sum(1 for j in jobs if j['kind'] == 'batch'), sum(1 for j in jobs if j['kind'] == 'producer'), sum(1 for j in jobs if j['kind'] == 'day'), len(gaps), len(built), utc(), time.time() - t0)
    text = head + '\n'.join(lines) + '\n'
    print(text)
    if do_file:
        with open(wl + '/BUILD_PLAN_%s.tsv' % jobs[-1]['J'], 'x') as f:
            f.write(text)
        pr = L(SR) if SR else L(L0B)
        os.makedirs(pr + '/' + D, exist_ok=True)
        with open(pr + '/%s/BUILD_PLAN.tsv' % D, 'x') as f:
            f.write(text)
        hb('PLAN %s%s: %d jobs filed (%d gaps, %d built already), BUILD_PLAN.tsv %s' % (D, (' TEST into ' + SR) if SR else '', len(filed), len(gaps), len(built), sha16(pr + '/%s/BUILD_PLAN.tsv' % D)))
    return 0


def twice(D, ps):
    """the second builds (tests, priority 2: no PRIORITY line) into work_DAYB/<D>/r2_l0b, after the seal"""
    eds = editions(); E = EDITION_OF_COMMAND; me = os.path.abspath(__file__); csha = sha16(me); W = WORK + '/' + D
    out = subprocess.run([sys.executable, 'tools/job_alloc.py', 'claim', 'JUDGE', str(len(ps))], cwd=L(FOR), capture_output=True, text=True)
    ids = [int(x) for x in re.findall(r'^\s*(\d+)\s*$', out.stdout, re.M)]
    if len(ids) != len(ps):
        print('CLAIM FAILED', out.stdout[-300:], out.stderr[-300:]); return 3
    jobs = []
    for J, P in zip(ids, ps):
        e = eds[P]
        checks = ['ck %s/day_build_v%d.py %s' % (CODE, E, csha), 'ck l0b_write_v2.py %s' % sha16(L(CODE) + '/l0b_write_v2.py'),
                  'ck %s %s' % (EDITIONS, sha16(L(EDITIONS))), 'ck %s %s' % (e['driver'], e['driver_sha16'])]
        checks += ['ck %s %s' % tuple(x.split('=')) for x in e['sha16_checks_20jul'].split(',') if x]
        jobs.append(dict(kind='twice', J=J, name='%d_judge_l0btwice_%s_%s' % (J, P, D), what='%s second build into %s/r2_l0b' % (P, W), mem=int(e['mem_mb']),
                         mins=max(3, int(e['minutes_20jul'])), wmb=300, w='', after=['%s/%s/SEAL_%s.tsv' % (L0B, D, D)], checks=checks, test=True,
                         writes='%s/r2_l0b/%s/ (the writer root of the second build) or the driver\'s own r2_l0b in work_DAYB/drivers_v1' % (W, D),
                         drive='the shared packs through links, read only', cmd='$PY day_build_v%d.py run %s $D $J --root %s/r2_l0b >> "$L" 2>&1; r=$?' % (E, P, W),
                         note='same bytes test'))
    wl = L(W)
    for j in jobs:
        aft = ''.join('# AFTER: file %s\n' % c for c in j['after'])
        txt = TPL.format(name=j['name'], writes=j['writes'], W=W, J=j['J'], HB=HB, mins=j['mins'], wmb=j['wmb'], mem=j['mem'], drive=j['drive'],
                         prio='', after=aft, D=D, E=E, csha=csha, what=j['what'], PY=PY, CODE=CODE, checks='\n'.join(j['checks']), PACKS=PACKS, cmd=j['cmd'])
        tmp = '%s/%s.job.sh.tmp' % (wl, j['name'])
        with open(tmp, 'x') as f:
            f.write(txt)
        if subprocess.run(['bash', '-n', tmp]).returncode != 0:
            raise SystemExit('bash -n failed: %s' % tmp)
        subprocess.run(['cp', '-n', tmp, L(RUNNER) + '/Q_JUDGE/IN/%s.job.sh' % j['name']])
        hb('%s filed %s' % (j['what'], j['name'])); print('filed', j['name'])
    return 0


def compare(D, root):
    """every part of D under root against the sealed day's part (text_sha16, rows)"""
    same = diff = 0; out = []
    for P in P33:
        v = []
        for r in (L(L0B), root):
            mf = os.path.join(r, D, 'parts', P + '.manifest.tsv')
            if os.path.exists(mf):
                x = open(mf).read().splitlines(); v.append(dict(zip(x[0].split('\t'), x[1].split('\t'))))
            else:
                v.append({})
        ok = v[0].get('text_sha16') and v[0].get('text_sha16') == v[1].get('text_sha16') and v[0].get('rows') == v[1].get('rows')
        same += bool(ok); diff += not ok
        out.append('%s %s sealed %s rows %s; test %s rows %s' % (P, 'SAME' if ok else 'DIFFERENT', v[0].get('text_sha16'), v[0].get('rows'), v[1].get('text_sha16'), v[1].get('rows')))
    print('\n'.join(out)); print('COMPARE %s: %d SAME, %d DIFFERENT of 33 (test root %s)' % (D, same, diff, root))
    hb('%s COMPARE test build %s: %d of 33 parts SAME text_sha16 as the sealed day, %d DIFFERENT' % (D, root, same, diff))
    return 0 if diff == 0 else 1


# EDITION 7 (DB2 for the JUDGE, 5 Oct 2026): ONE lane-holding job per day (kind 'day'): every producer of the day a member (each 'run P D J',
# its newest edition's driver from the editions register V3, the 20 Jul call), the longest first, at most DAY_MAXPAR at once within the day's
# memory budget (each member's measured July peak plus 10 percent), each started when its pack markers of D exist; then the close in the
# same job (assemble, by coin, seal, seal check). One lane, one heavy slot, no wait between the producers and the close. No PRIORITY line.
# Measured per member: wall seconds and CPU seconds (os.wait4 of the member: the member and its pool workers).
# A test (--test <tag>): the same day job into the test root work_DB2/drivers_<tag>/r2_l0b (the drivers copied there byte for byte), the
# shared packs read only, then the compare with the built day; 33 of 33 SAME writes work_DB2/GO_DB2_<tag> (the real days wait on it).
DAY_MAXPAR = 10
DAY_BUDGET = 40000
SPEED2 = FOR + '/judge1_20260906/work/_judge_scratch/DAY_BUILD_SPEED_V2.tsv'


ALPHA = 0.4
SPARE_MB = int(os.environ.get('DB2_SPARE_MB') or 12000)                # edition 47 (L): was 6000
STALL_S = 1800                                                         # edition 22: the stall guard


def group_rss():
    """MB of resident memory per process group (ps -A -o pgid=,rss=: the group id and the resident KB of each process, nothing else)"""
    out = {}
    try:
        t = subprocess.run(['ps', '-A', '-o', 'pgid=,rss='], capture_output=True, text=True, timeout=10).stdout
    except Exception:
        return out
    for l in t.splitlines():
        x = l.split()
        if len(x) == 2 and x[0].isdigit() and x[1].isdigit():
            out[int(x[0])] = out.get(int(x[0]), 0) + int(x[1]) // 1024
    return out


def mac_avail_mb():
    """the Mac's available memory as the dispatcher counts it (vm_stat: free, inactive, speculative, purgeable pages); None elsewhere"""
    try:
        t = subprocess.run(['vm_stat'], capture_output=True, text=True, timeout=10).stdout
    except Exception:
        return None
    m = re.search(r'page size of (\d+) bytes', t); ps = int(m.group(1)) if m else 4096; pages = {}
    for l in t.splitlines():
        x = re.match(r'^(Pages [a-z ]+):\s+(\d+)\.', l)
        if x:
            pages[x.group(1)] = int(x.group(2))
    return sum(pages.get(k, 0) for k in ('Pages free', 'Pages inactive', 'Pages speculative', 'Pages purgeable')) * ps // 2 ** 20


def hms():
    return datetime.datetime.now(datetime.timezone.utc).strftime('%H:%M:%S')


def est_seconds(P, eds):
    """the longest measured day() of P's register edition on the built July days (their manifests), else the register's 20 Jul seconds"""
    best = float(eds[P]['seconds_20jul'] or 0)
    for d in ('20260720', '20260721'):
        mf = L(L0B) + '/%s/parts/%s.manifest.tsv' % (d, P)
        if os.path.exists(mf):
            x = open(mf).read().splitlines(); v = dict(zip(x[0].split('\t'), x[1].split('\t')))
            if v.get('edition') == eds[P]['edition'] and re.match(r'^[0-9]+(\.[0-9]+)?$', v.get('seconds') or ''):
                best = max(best, float(v['seconds']))
    return best


def close_steps(D, test, root, me, members=P33):
    pyx = sys.executable
    if not test:
        return [('assemble', [pyx, 'l0b_write_v1.py', 'assemble', D]), ('by coin', [pyx, 'l0b_bycoin_v3.py', D, '--workers', BYCOIN_WORKERS]),   # L0_v5c (C)
                ('seal', [pyx, 'l0b_seal_v1.py', D, '--plan', L(L0B) + '/%s/BUILD_PLAN.tsv' % D, '--editions', L(EDITIONS), '--command', me]),
                ('seal check', [pyx, 'l0b_seal_v1.py', 'check', D])]
    return [('assemble', [pyx, '-c', "import l0b_write_v1 as W; W.assemble('%s', root='%s')" % (D, root)]), ('by coin', [pyx, 'l0b_bycoin_v3.py', D, root, '--workers', BYCOIN_WORKERS]),   # L0_v5c (C)
            ('seal', [pyx, 'l0b_seal_v1.py', D, '--root', root, '--plan', root + '/%s/BUILD_PLAN.tsv' % D, '--editions', L(EDITIONS), '--command', me]),
            ('seal check', [pyx, 'l0b_seal_v1.py', 'check', D, '--root', root]), ('compare', [pyx, 'compare_rows_v1.py', D, L(L0B), root, ','.join(members), '--go', L(WORK) + '/GO_DB2_%s' % test, '--workers', '8'])]


def dayrun(D, J, spec, maxpar, budget, test=None):
    """(inside a job) every member of spec 'P:mb,...' as 'run P D J', then the close in this job"""
    eds = editions(); rmap = reader_map(); me = os.path.abspath(__file__)
    wtag = ('_' + test) if test else ''; W = L(WORK) + '/' + D + wtag
    drivers = (L(WORK) + '/drivers_%s' % test) if test else None; root = (drivers + '/r2_l0b') if test else None
    mem = dict((x.split(':')[0], int(x.split(':')[1])) for x in spec.split(','))
    order = [x.split(':')[0] for x in spec.split(',')]                   # edition 12: the plan's order
    need = {P: sorted({L(PACKS) + '/DONE/%s_%s' % (r, D) for r, a, b in rmap.get(P, []) if a <= 0 <= b}) for P in order}
    extra = (['--root', root, '--drivers', drivers] if test else []) + (['--wtag', wtag] if wtag else [])
    os.makedirs(W, exist_ok=True)
    running = {}; res = {}; t00 = time.time(); peak_in_use = 0; rss = {}; pk = {}; last = 0.0; avail = None; most_real = 0
    print('DB2 DAY %s job %s: %d members, longest first: %s; at most %d at once, %d MB (edition 9: each member\'s real memory, sampled, plus %.0f percent of the peak it has not reached); test %s' % (
        D, J, len(order), ' '.join(order), maxpar, budget, 100 * ALPHA, test or '-'), flush=True)
    while order or running:
        if time.time() - last >= 1.0:
            rss = group_rss(); avail = mac_avail_mb(); last = time.time()
            for P, v in running.items():
                pk[P] = max(pk.get(P, 0), rss.get(v[0].pid, 0))
            most_real = max(most_real, sum(rss.get(v[0].pid, 0) for v in running.values()))
        for P in list(running):
            p, t0, m, fh = running[P]
            pid, st, ru = os.wait4(p.pid, os.WNOHANG)
            if pid == 0:
                continue
            fh.close(); rc = os.waitstatus_to_exitcode(st); p.returncode = rc; del running[P]
            res[P] = (rc, t0, time.time(), ru.ru_utime + ru.ru_stime)
            print('MEMBER %s END %s rc %d in %.1f s, cpu %.1f s, %d running, peak %d MB' % (P, hms(), rc, time.time() - t0, res[P][3], len(running), pk.get(P, 0)), flush=True)
        for P in list(order):
            if len(running) >= maxpar:
                break
            if not all(os.path.exists(x) for x in need[P]):
                continue
            real = sum(rss.get(v[0].pid, 0) for v in running.values())
            owed = sum(max(0, v[2] - rss.get(v[0].pid, 0)) for v in running.values())
            if running and real + ALPHA * owed + mem[P] > budget:
                continue
            if running and avail is not None and avail - mem[P] < SPARE_MB:
                continue
            fh = open('%s/JOB%s_%s.log' % (W, J, P), 'a')
            p = subprocess.Popen([sys.executable, me, 'run', P, D, str(J)] + extra, stdout=fh, stderr=subprocess.STDOUT, start_new_session=True)
            running[P] = (p, time.time(), mem[P], fh); order.remove(P); use = sum(v[2] for v in running.values()); peak_in_use = max(peak_in_use, use)
            print('MEMBER %s START %s (%d MB, %d running, %d MB in use)' % (P, hms(), mem[P], len(running), use), flush=True)
            print('MEMORY %s at the start of %s: real %d MB, owed %d MB, machine available %s MB' % (hms(), P, real, owed, avail), flush=True)
        time.sleep(0.5)
    print('DB2 DAY %s job %s: the most real memory of the members at once %d MB' % (D, J, most_real), flush=True)
    bad = sorted(P for P, r in res.items() if r[0] != 0)
    secs = time.time() - t00; cpu = sum(r[3] for r in res.values())
    print('DB2 DAY %s job %s: %d members in %.1f s, cpu %.0f s (%.1f cores on average), %d failed %s; most MB in use %d' % (
        D, J, len(res), secs, cpu, cpu / max(secs, 1.0), len(bad), ' '.join(bad), peak_in_use), flush=True)
    hb('%s %s producers: %d of %d PASS in %.1f s (cpu %.0f s, %.1f cores), job %s%s' % (D, ('TEST ' + test) if test else 'day', len(res) - len(bad),
       len(res), secs, cpu, cpu / max(secs, 1.0), J, (', FAILED ' + ' '.join(bad)) if bad else ''))
    if bad:
        return 5
    for name, cmd in close_steps(D, test, root, me, [x.split(':')[0] for x in spec.split(',')]):
        t1 = time.time(); sys.stdout.flush()
        r = subprocess.run(cmd, cwd=L(CODE), stdout=sys.stdout, stderr=subprocess.STDOUT)
        print('CLOSE %s %s rc %d in %.1f s' % (D, name, r.returncode, time.time() - t1), flush=True)
        if r.returncode != 0:
            hb('%s %sclose FAIL at %s rc %d (job %s)' % (D, ('TEST %s ' % test) if test else '', name, r.returncode, J)); return 6
    tot = time.time() - t00
    if test:
        go = L(WORK) + '/GO_DB2_%s' % test
        hb('%s TEST %s PASS: %d of %d parts SAME, sealed and checked in the test root, %.1f s (job %s); %s written' % (D, test, len(res), len(res), tot, J, os.path.basename(go)))
    else:
        hb('built %s SEALED: %d producers, assemble, by coin, seal, seal check OK; %.1f s from the first member to the seal check (job %s)' % (D, len(res), tot, J))
    return 0


def measured_members():
    """{P: (the longest wall seconds, the highest real peak MB)} from every MEMBER END line (rc 0) of the day job logs of editions 9 and
    later in work_DB2 (each member's process group sampled every second)"""
    out = {}
    for p in glob.glob(L(WORK) + '/2026*/JOB[0-9]*.log') + glob.glob(L(WORK) + '/pool_*/JOB[0-9]*.log'):   # edition 46 (d1): the pool logs too
        if not re.search(r'/JOB\d+\.log$', p):
            continue
        try:
            for l in open(p, errors='replace'):
                x = re.match(r'MEMBER (\S+) (?:\d{8} )?END \S+ rc 0 in ([0-9.]+) s, cpu [0-9.]+ s, \d+ running, peak (\d+) MB', l)
                if x:
                    s, pk = float(x.group(2)), int(x.group(3)); a, b = out.get(x.group(1), (0.0, 0))
                    out[x.group(1)] = (max(a, s), max(b, pk))
        except OSError:
            pass
    return out


def est_mb12(P, meas):
    """the highest real peak the day jobs measured for P plus 15 percent (at least 600 MB), else the July l0b jobs' peak plus 10 percent"""
    if P in meas and meas[P][1] > 0:
        return max(600, int(round(meas[P][1] * 1.15 / 100.0)) * 100)                      # edition 46 (d4): the measured peak, never capped by July's
    return measured_mb(P)


def est_s12(P, eds, meas):
    """the longest wall seconds the day jobs measured for P, else the longest day() of its manifests"""
    return meas[P][0] if P in meas else est_seconds(P, eds)


def plan7(D, do_file, test=None, after_extra=(), maxpar=DAY_MAXPAR, budget=DAY_BUDGET, extra_members=(), only=()):
    """the day job of D (edition 7): edition 4's checks and graph (every sha16, the raw files of D, every lookback marker), the pack jobs of
    any missing reader-day as edition 4 files them, then ONE day job for every producer of D not built (a test: all 33 into the test root)"""
    if not test and os.path.exists(L(L0B) + '/%s/SEAL_%s.tsv' % (D, D)):
        print('%s is SEALED: a new build of it goes into a new sealed version folder (ruling b), not through this command' % D); return 4
    r = plan(D, False, None)
    if isinstance(r, int):
        return r
    _, jobs, gaps, built, _, t0, csha, W0, _ = r
    eds = editions(); E = EDITION_OF_COMMAND
    packs = [j for j in jobs if j['kind'] == 'pack']
    after = sorted({a for j in jobs if j['kind'] in ('batch', 'producer') for a in j['after']})
    pk_days = {tuple(j['what'].split()[:2]) for j in packs}; keep = []                 # edition 8: a lookback no pack job makes is a GAP
    for a in after:
        m = re.match(r'^.*/DONE/(.+)_(\d{8})$', a)
        if m and not os.path.exists(L(a)) and (m.group(1), m.group(2)) not in pk_days:
            gaps.append((m.group(1), 'ALL', m.group(2), a, 'lookback pack missing in the shared packs and no pack job makes it: the producer reader builds it in its own folder (NO_FILE without a raw file)'))
        else:
            keep.append(a)
    after = keep + list(after_extra)
    PS = list(P33) + [x for x in extra_members if x not in P33]
    built = built + [P for P in PS if P not in P33 and os.path.exists(L(L0B) + '/%s/parts/%s.manifest.tsv' % (D, P))]
    members = (list(only) if only else list(PS)) if test else [P for P in PS if P not in built]
    if not members:
        print('%s: every producer is built; nothing to file' % D); return 0
    wtag = ('_' + test) if test else ''; W = WORK + '/' + D + wtag
    SDRV = (WORK + '/drivers_%s' % test) if test else None; SR = (SDRV + '/r2_l0b') if test else None
    if test and do_file:
        os.makedirs(L(SDRV), exist_ok=True)
        for P in [x for x in PS if eds[x]['packs_style'] != 'script']:
            src = L(eds[P]['driver']); dst = L(SDRV) + '/' + os.path.basename(src)
            if not os.path.exists(dst):
                subprocess.run(['cp', '-n', src, dst])
            if sha16(dst) != eds[P]['driver_sha16']:
                print('DRIVER COPY %s is not %s' % (dst, eds[P]['driver_sha16'])); return 2
    n = len(packs) + 1; ids = list(range(900000, 900000 + n))
    if do_file:
        out = subprocess.run([sys.executable, 'tools/job_alloc.py', 'claim', 'JUDGE', str(n)], cwd=L(FOR), capture_output=True, text=True)
        ids = [int(x) for x in re.findall(r'^\s*(\d+)\s*$', out.stdout, re.M)]
        if len(ids) != n:
            print('CLAIM FAILED: %r %r' % (out.stdout[-300:], out.stderr[-300:])); return 3
    for j, J in zip(packs, ids):
        j['name'] = j['name'].replace(str(j['J']), str(J), 1); j['J'] = J
    J = ids[-1]
    meas = measured_members()
    bm = {P: est_mb12(P, meas) for P in members}
    order = sorted(members, key=lambda P: -(bm[P] * est_s12(P, eds, meas)))
    spec = ','.join('%s:%d' % (P, bm[P]) for P in order)
    checks = ['ck %s/day_build_v%d.py %s' % (CODE, E, csha)]
    for f in ('l0b_write_v1.py', 'l0b_write_v2.py', 'l0b_bycoin_v1.py', 'l0b_seal_v1.py'):
        checks.append('ck %s %s' % (f, sha16(L(CODE) + '/' + f)))
    checks += ['ck %s %s' % (EDITIONS, sha16(L(EDITIONS))), 'ck ../registers/%s %s' % (os.path.basename(READER_MAP), sha16(L(READER_MAP)))]
    for P in order:
        for c in ['ck %s %s' % ((SDRV + '/' + os.path.basename(eds[P]['driver'])) if (test and eds[P]['packs_style'] != 'script') else eds[P]['driver'], eds[P]['driver_sha16'])] + \
                ['ck %s %s' % tuple(x.split('=')) for x in eds[P]['sha16_checks_20jul'].split(',') if x]:
            if c not in checks:
                checks.append(c)
    rt = SR if test else L0B
    writes = ('for each of its %d producers P: %s/%s/<P>.tsv.gz, parts/<P>.manifest.tsv and parts/<P>.inputs.tsv through code/l0b_write_v2.py; then '
              '%s/%s/MANIFEST_%s.tsv, by_coin/ and SEAL_%s.tsv (the day folder made read-only)%s; its members links and packs folders in %s, '
              '%s/links and %s/packs_<P>_%s; the members logs %s/JOB%d_<P>.log') % (len(members), rt, D, rt, D, D, D,
              ('; ' + WORK + '/GO_DB2_' + test + ' when every part is SAME') if test else '', W, WORK, SDRV or (WORK + '/drivers_v1'), D, W, J)
    name = ('%d_judge_db2test_day_%s' % (J, D)) if test else ('%d_judge_l0bday_%s' % (J, D))
    job = dict(kind='day', J=J, name=name, what='day %s: %d producers then the close%s' % (D, len(members), (' (TEST %s into %s)' % (test, SR)) if test else ''),
               mem=budget, mins=15, wmb=800, w=maxpar, after=after, checks=checks, writes=writes, test=bool(test),
               drive='the shared packs on the WDBLACK through links, read only; the Tardis files of the days its producers read on /Volumes/Expansion only for a pack missing there and the readers checks, read only',
               cmd=envpfx() + '$PY day_build_v%d.py dayrun $D $J %s %d %d%s >> "$L" 2>&1; r=$?' % (E, spec, maxpar, budget, (' --test ' + test) if test else ''),
               note='members, longest first (MB: measured July peak plus 10 percent): %s' % spec)
    return D, packs + [job], gaps, built, do_file, t0, csha, W, SR


def days7(ds, chains, after_file, do_file, maxpar=DAY_MAXPAR, budget=DAY_BUDGET):
    """the day jobs of several days in <chains> chains: the first day of each chain waits on after_file (if given), each next day on the job
    before it in its chain (AFTER: job ^<id>_), so at most <chains> days build at once"""
    last = [None] * chains
    for i, D in enumerate(ds):
        k = i % chains; extra = ['job ^%d_' % last[k]] if last[k] else ([after_file] if after_file else [])
        r = plan7(D, do_file, None, extra, maxpar, budget)
        if isinstance(r, int):
            if r == 0:
                continue
            print('PLAN %s stopped: rc %d' % (D, r)); return r
        write_jobs(*r)
        last[k] = r[1][-1]['J']
    return 0


# EDITION 14 (DB2, 5 Oct 2026 14:4xZ): ONE job for several days ('days' kind, daysrun): first the test of the changed drivers (if any:
# its members into the test root, compared by content, every part SAME or the job stops before any day), then each day in turn (its
# members, then its close and seal), the days in the order given (consecutive days share their lookback packs in the cache). Why: the
# memory guard of dispatch_v13 counts a day job at the highest measured peak of its kind (6641: 35,383 MB), so a day job waited for
# 41 GB counted free while smaller jobs went first (6668 and 6669 waited 20 min with the lanes idle); a days job is admitted once.
# Its name holds '_l0bday_<D>' for every day, so the re-cut never files a close job for any of them (dispatch_v13 point g).


def days_name(J, ds, test=None):
    return '%d_judge_' % J + ('db2test_%s_' % test if test else '') + '_'.join('l0bday_%s' % D for D in ds)


def plan_days14(ds, do_file, after_extra=(), maxpar=DAY_MAXPAR, budget=DAY_BUDGET, test=None, test_day=None, test_only=()):
    eds = editions(); E = EDITION_OF_COMMAND; meas = measured_members(); items = []; gaps_all = []; after = set(after_extra); checks = []
    csha = sha16(os.path.abspath(__file__)); t0 = time.time()
    checks.append('ck %s/day_build_v%d.py %s' % (CODE, E, csha))
    for f in ('l0b_write_v1.py', 'l0b_write_v2.py', 'l0b_bycoin_v1.py', 'l0b_seal_v1.py', 'compare_rows_v1.py'):
        checks.append('ck %s %s' % (f, sha16(L(CODE) + '/' + f)))
    checks += ['ck %s %s' % (EDITIONS, sha16(L(EDITIONS))), 'ck ../registers/%s %s' % (os.path.basename(READER_MAP), sha16(L(READER_MAP)))]
    allm = set()
    for D in ds:
        if os.path.exists(L(L0B) + '/%s/SEAL_%s.tsv' % (D, D)):
            print('%s is SEALED: left out (ruling b)' % D); continue
        r = plan(D, False, None)
        if isinstance(r, int):
            return r
        _, jobs, gaps, built, _, _, _, _, _ = r
        if any(j['kind'] == 'pack' for j in jobs):
            print('%s needs pack jobs first: not in a days job' % D); return 7
        for j in jobs:
            if j['kind'] in ('batch', 'producer'):
                for a in j['after']:
                    m = re.match(r'^.*/DONE/(.+)_(\d{8})$', a)
                    if m and not os.path.exists(L(a)):
                        gaps.append((m.group(1), 'ALL', m.group(2), a, 'lookback pack missing in the shared packs: the producer reader builds it in its own folder'))
                    else:
                        after.add(a)
        members = [P for P in P33 if P not in built]
        if not members:
            continue
        order = sorted(members, key=lambda P: -(est_mb12(P, meas) * est_s12(P, eds, meas)))
        items.append((D, ','.join('%s:%d' % (P, est_mb12(P, meas)) for P in order))); allm |= set(members); gaps_all += [(D,) + g for g in gaps]
    tests = []
    if test:
        SDRV = WORK + '/drivers_%s' % test
        if do_file:
            os.makedirs(L(SDRV), exist_ok=True)
            for P in test_only:
                src = L(eds[P]['driver']); dst = L(SDRV) + '/' + os.path.basename(src)
                if not os.path.exists(dst):
                    subprocess.run(['cp', '-n', src, dst])
                if sha16(dst) != eds[P]['driver_sha16']:
                    print('DRIVER COPY %s is not %s' % (dst, eds[P]['driver_sha16'])); return 2
        tests.append((test_day, test, ','.join('%s:%d' % (P, est_mb12(P, meas)) for P in test_only))); allm |= set(test_only)
    for P in sorted(allm):
        for c in ['ck %s %s' % (eds[P]['driver'], eds[P]['driver_sha16'])] + ['ck %s %s' % tuple(x.split('=')) for x in eds[P]['sha16_checks_20jul'].split(',') if x]:
            if c not in checks:
                checks.append(c)
        if test and P in test_only:
            c = 'ck %s/drivers_%s/%s %s' % (WORK, test, os.path.basename(eds[P]['driver']), eds[P]['driver_sha16'])
            if c not in checks:
                checks.append(c)
    return items, tests, sorted(after), checks, gaps_all, csha, t0


def file_days14(ds, do_file, after_extra=(), maxpar=DAY_MAXPAR, budget=DAY_BUDGET, test=None, test_day=None, test_only=()):
    r = plan_days14(ds, do_file, after_extra, maxpar, budget, test, test_day, test_only)
    if isinstance(r, int):
        return r
    items, tests, after, checks, gaps, csha, t0 = r
    if not items:
        print('nothing to build'); return 0
    J = 900000
    if do_file:
        out = subprocess.run([sys.executable, 'tools/job_alloc.py', 'claim', 'JUDGE', '1'], cwd=L(FOR), capture_output=True, text=True)
        x = re.findall(r'^\s*(\d+)\s*$', out.stdout, re.M)
        if len(x) != 1:
            print('CLAIM FAILED: %r' % out.stdout[-300:]); return 3
        J = int(x[0])
    dsx = [D for D, s in items]; name = days_name(J, dsx); E = EDITION_OF_COMMAND; W = WORK + '/' + dsx[0]
    arg = ' '.join('%s=%s' % (D, s) for D, s in items)
    targ = ' '.join('--test %s=%s=%s' % (D, t, s) for D, t, s in tests)
    cmd = envpfx() + '$PY day_build_v%d.py daysrun $J %d %d %s %s >> "$L" 2>&1; r=$?' % (E, maxpar, budget, targ, arg)
    writes = ('for each day D of %s: %s/<D>/<P>.tsv.gz, parts/<P>.manifest.tsv and parts/<P>.inputs.tsv of its producers through code/l0b_write_v2.py, then '
              'MANIFEST_<D>.tsv, by_coin/ and SEAL_<D>.tsv (the day folder made read-only); %s; the members links and packs folders in %s/<D>, %s/links '
              'and %s/drivers_v1, drivers_v2/packs_<P>_<D>; the members logs %s/<D>/JOB%d_<P>.log') % (
              ' '.join(dsx), L0B, ('first the TEST %s of %s into %s/drivers_%s/r2_l0b and %s/GO_DB2_%s' % (tests[0][1], tests[0][0], WORK, tests[0][1], WORK, tests[0][1])) if tests else 'no test',
              WORK, WORK, WORK, WORK, J)
    job = dict(kind='days', J=J, name=name, what='days %s (%d days%s), each: its producers then its close' % (' '.join(dsx), len(dsx), (', first the test %s' % tests[0][1]) if tests else ''),
               mem=budget, mins=12 * len(dsx) + (5 if tests else 0), wmb=800 * len(dsx), w=maxpar, after=after, checks=checks, writes=writes, test=False,
               drive='the shared packs on the WDBLACK through links, read only; the Tardis files of the days its producers read on /Volumes/Expansion only for a pack missing there and the readers checks, read only',
               cmd=cmd, note='days and members (MB: measured peak plus 15 percent): ' + '; '.join('%s %d members' % (D, len(s.split(','))) for D, s in items))
    aft = ''.join('# AFTER: %s\n' % (c if c.split()[0] in ('l0b', 'job', 'hb') else 'file ' + c.replace(L(PACKS), PACKS)) for c in job['after'])
    txt = TPL.format(name=job['name'], writes=job['writes'], W=W, J=J, HB=HB, mins=job['mins'], wmb=job['wmb'], mem=job['mem'], drive=job['drive'],
                     prio='', after=aft, D=dsx[0], E=E, csha=csha, what=job['what'], PY=PY, CODE=CODE, checks='\n'.join(job['checks']), PACKS=PACKS, cmd=job['cmd'])
    if len(txt[:txt.index('set -u')]) > 3900:
        raise SystemExit('the header of %s is over 3,900 characters' % name)
    plan_text = ('# BUILD_PLAN %s: day_build_v%d.py %s; editions %s %s; reader map %s %s; ONE days job %s for %d days (%s)%s; %d gaps; planned %s in %.1f s\n'
                 'job_id\tjob\tkind\tday\tpriority\tmem_mb\tworkers\tdeclared_minutes\tafter\tmembers\n') % (
                 ' '.join(dsx), E, csha, os.path.basename(EDITIONS), sha16(L(EDITIONS)), os.path.basename(READER_MAP), sha16(L(READER_MAP)), name, len(dsx), ' '.join(dsx),
                 (', first the test %s of %s' % (tests[0][1], tests[0][0])) if tests else '', len(gaps), utc(), time.time() - t0)
    plan_text += ''.join('%d\t%s\tday\t%s\t2\t%d\t%d\t%d\t%s\t%s\n' % (J, name, D, budget, maxpar, job['mins'], ';'.join(after).replace(L(PACKS), PACKS) or '-', s) for D, s in items)
    plan_text += ''.join('-\t-\tgap\t%s\t-\t-\t-\t-\t-\t%s %s %s: %s\n' % (g[0], g[1], g[2], g[3], g[5]) for g in gaps)
    print(plan_text)
    if not do_file:
        return 0
    wl = L(W); os.makedirs(wl, exist_ok=True)
    tmp = '%s/%s.job.sh.tmp' % (wl, name)
    with open(tmp, 'x') as f:
        f.write(txt)
    if subprocess.run(['bash', '-n', tmp]).returncode != 0:
        raise SystemExit('bash -n failed: %s' % tmp)
    for D, s in items:
        os.makedirs(L(WORK) + '/' + D, exist_ok=True)
        with open(L(WORK) + '/%s/BUILD_PLAN_%d.tsv' % (D, J), 'x') as f:
            f.write(plan_text)
        os.makedirs(L(L0B) + '/' + D, exist_ok=True)
        with open(L(L0B) + '/%s/BUILD_PLAN.tsv' % D, 'x') as f:
            f.write(plan_text)
    for D, t, s in tests:
        os.makedirs(L(WORK) + '/drivers_%s/r2_l0b/%s' % (t, D), exist_ok=True)
        with open(L(WORK) + '/drivers_%s/r2_l0b/%s/BUILD_PLAN.tsv' % (t, D), 'x') as f:
            f.write(plan_text)
    subprocess.run(['cp', '-n', tmp, L(RUNNER) + '/Q_JUDGE/IN/%s.job.sh' % name])
    hb('days %s filed %s (%d days, the test %s first; BUILD_PLAN.tsv %s in each day folder)' % (' '.join(dsx), name, len(dsx), tests[0][1] if tests else '-', sha16(L(L0B) + '/%s/BUILD_PLAN.tsv' % dsx[0])))
    return 0


def daysrun(J, maxpar, budget, args):
    """(inside a days job) the test first (every part SAME by content or stop), then each day: dayrun (its members and its close)"""
    tests = []; days = []; i = 0
    while i < len(args):
        if args[i] == '--test':
            D, t, s = args[i + 1].split('=', 2); tests.append((D, t, s)); i += 2
        else:
            D, s = args[i].split('=', 1); days.append((D, s)); i += 1
    for D, t, s in tests:
        rc = dayrun15(D, J, s, maxpar, budget, t)
        if rc != 0 or not os.path.exists(L(WORK) + '/GO_DB2_%s' % t):
            hb('days job %s STOPPED: the test %s of %s rc %d (no day built)' % (J, t, D, rc)); return 9
    bad = []
    for D, s in days:
        rc = dayrun15(D, J, s, maxpar, budget)
        if rc != 0:
            bad.append(D)
    hb('days job %s DONE: %d of %d days built and sealed%s' % (J, len(days) - len(bad), len(days), (', FAILED ' + ' '.join(bad)) if bad else ''))
    return 0 if not bad else 5


# EDITION 15 (DB2, 5 Oct 2026 15:xxZ): EVERY producer of a day. (1) The register V6 holds the producers above the basic numbers (kind
# above, style script: the package's own driver run as a script through runpy in the member process, its links made from a spec, its argv
# from placeholders) and the preparing steps (kind prep: rows another member reads), each with needs (members that must end rc 0 first;
# ALL = every other member; hb:<TAG>:<text> = a heartbeat line) and a status (IN, or PENDING <package>: not built). (2) force: the writer's
# root forced in the member process (l0b_write_v1.write_day_file replaced by l0b_write_v2's with root=<force>), so a version folder
# volat_l0b/<D>_<tag> is written through its root volat_l0b/_r2roots/<D>_<tag> (its one entry <D> a link to ../../<D>_<tag>), whatever
# the driver passes. (3) r2day <D>: a sealed day again into <D>_<tag>, the first seal's parts reused where the edition is the same,
# every other producer built, the close, the seal, the folder made read-only; --test <t>: the whole day again from scratch into a test
# root, compared by content with the version folder.
MKLINKS = os.environ['L0_FX'] + '/testbed/value_audit/code/L0_y52f11/drivers/work_AB1/mklinks_v1.py'


def links15(spec, D, lk, src_root=None):
    """a member's links folder: 'mklinks:a:b' (every pack file of packs_l0b of D+a to D+b, AB1's mklinks_v1.py), 'empty' (a new folder:
    the readers build their packs there), '-' (none)"""
    if spec in ('-', '', None):
        return None
    os.makedirs(os.path.dirname(lk), exist_ok=True)
    if spec == 'empty':
        os.makedirs(lk); return lk
    k, a, b = spec.split(':')
    src = src_root or L(PACKS); ents = sorted(os.listdir(src))
    if not any(os.path.islink(os.path.join(src, e)) for e in ents):
        r = subprocess.run([sys.executable, L(MKLINKS), src, lk, shift(D, int(a)), shift(D, int(b))], capture_output=True, text=True)
        print('LINKS15 %s: %s %s' % (lk, spec, (r.stdout or r.stderr).strip()[-200:]), flush=True)
        if r.returncode != 0:
            raise SystemExit('LINKS FAIL %s' % lk)
        return lk
    os.makedirs(lk)                                                    # edition 28 (7): a root with symlinked families, folder by folder
    for e in ents:
        p = os.path.join(src, e)
        if not os.path.isdir(p):
            if re.match(r'\d{8}', e):
                raise SystemExit('LINKS FAIL %s: a day file at the top of %s' % (lk, src))
            continue
        r = subprocess.run([sys.executable, L(MKLINKS), os.path.realpath(p), os.path.join(lk, e), shift(D, int(a)), shift(D, int(b))], capture_output=True, text=True)
        print('LINKS15 %s/%s: %s from %s: %s' % (lk, e, spec, os.path.realpath(p), (r.stdout or r.stderr).strip()[-160:]), flush=True)
        if r.returncode != 0:
            raise SystemExit('LINKS FAIL %s/%s' % (lk, e))
    return lk


def needs15(order, eds):
    out = {}
    for P in order:
        nd = (eds[P].get('needs') or '-').strip()
        if nd in ('-', ''):
            out[P] = []
        elif nd == 'ALL':
            out[P] = [Q for Q in order if Q != P and (eds[Q].get('needs') or '-').strip() != 'ALL']
        else:
            out[P] = [x for x in nd.split(',') if x and (x.startswith('hb:') or x in order)]
    return out


def needs_state(P, nd, res, order, running):
    """'ok', 'wait' or 'fail' for member P"""
    for x in nd.get(P, []):
        if x.startswith('hb:'):
            tag, text = x[3:].split(':', 1)
            try:
                if text not in open(L(os.path.dirname(HB)) + '/%s.txt' % tag).read():
                    return 'wait'
            except OSError:
                return 'wait'
        elif x in res:
            if res[x][0] != 0:
                return 'fail'
        else:
            return 'wait'
    return 'ok'


def run15(P, D, J, root=None, drivers=None, wtag='', force=None):
    """(inside a member process) producer P of day D: edition 4's run() for the basic styles and the style 'script'; with force the writer's
    root is forced in this process and no root argument is passed; a prep member (kind prep) passes on rc 0 alone"""
    os.environ['DB2_MEMBER'] = '%s_%s' % (P, D)                                         # edition 47 (I): the input map's name
    ed = editions()[P]; rm = reader_map().get(P, []); kind = (ed.get('kind') or 'basic').strip()
    W = L(WORK) + '/' + D + wtag; drv = L(ed['driver']); style = ed['packs_style']; r2 = '_r2' if (root or force) else ''
    if False and drivers and style not in ('script', 'parts'):   # L0_v1: a test runs every driver from its home path, never a copy in drivers_<test>
        drv = os.path.join(L(drivers), os.path.basename(drv))
    if sha16(drv) != ed['driver_sha16']:
        print('DRIVER sha16 %s is not the register\'s %s' % (sha16(drv), ed['driver_sha16']), flush=True); return 8
    _nw = pe_newest(); _kn = known_producers(_nw); _st, _rc, _al = closure(P, ed, _nw, _kn, drv)        # edition 36 (ig): before the driver
    if _st:
        for x in _st:
            print(x, flush=True)
        hb('%s %s IMPORT GUARD STOP (job %s): %s' % (P, D, J, '; '.join(_st)[:600])); return 16
    print('IMPORT GUARD %s %s: %d files, %s' % (P, D, len(_rc), ', '.join('%s %s' % (r[0], os.path.basename(r[1])) for r in _rc if r[0] != 'HELPER')), flush=True)
    os.makedirs(W, exist_ok=True); wr = force or root
    g = sealed_refusal(os.path.join(wr or L(L0B), D), D, 'member %s' % P)   # edition 32 (R3)
    if g:
        return g
    links = []; pn = ''; pk = ''
    if style in ('job_links', 'pn_links'):
        lk = '%s/links_%s_%s%s' % (W, P, J, r2); n = make_links(lk, D, ed['job_links'], member_packs(P))
        os.environ['VOLAT_PACKS'] = lk; links.append(lk); pn = lk if style == 'pn_links' else ''
        print('LINKS %s %s: %d pack links in %s' % (P, D, n, lk), flush=True)
    elif style in ('pn_root', 'pn'):
        pn = '%s/pn_%s_%s%s' % (W, P, J, r2); os.makedirs(pn); os.environ['VOLAT_PACKS'] = member_packs(P); links.append(pn)
    elif style == 'driver_dir':
        lk = os.path.join(os.path.dirname(drv).replace(os.path.join(os.environ['L0_HOME'], 'drivers'), os.environ['L0_SCRATCH']), 'packs_%s_%s%s' % (P, D, r2)); os.environ['VOLAT_PACKS'] = lk; links.append(lk)   # L0_v3: a driver_dir member's links stay on the WDBLACK (L0_HOME)
        if PACKS_ROOT and member_packs(P) != L(PACKS):                  # edition 28 (6): its links are prebuilt from packs_l0b
            if any(x[0] == 'trades_v1' for x in rm):
                print('STOP %s %s: a driver_dir member reads trades_v1 but its links are prebuilt from packs_l0b, not %s' % (P, D, member_packs(P)), flush=True); return 9
            print('NOTE %s %s: driver_dir, its prebuilt links of packs_l0b (its readers %s, no trades_v1: the same files on %s)' % (P, D, ','.join(sorted({x[0] for x in rm})), member_packs(P)), flush=True)
    elif style in ('script', 'parts'):
        pk = links15(ed['job_links'], D, '%s/links_%s_%s%s' % (W, P, J, r2), member_packs(P)) or ''
        if 'VOLAT_PACKS' in [x.strip() for x in (ed.get('env') or '-').split(';')] and pk:     # edition 30 (9): the word among pairs
            os.environ['VOLAT_PACKS'] = pk
        if pk:
            links.append(pk)
    else:
        lk = L(WORK) + '/links/packs_%s_%s_%s' % (J, P, D); os.environ['VOLAT_PACKS'] = lk; links.append(lk)
    PKL = (L(WORK) + '/' + os.path.basename(os.path.normpath(force)) + '/pickles') if (force and not wtag) else (W + '/pickles')   # edition 29 (8)
    if not (root or force or wtag):
        PKL = W + '/pickles_%s' % J                                    # edition 30 (10): an in-place build's own pickles folder
    for kv in [x for x in (ed.get('env') or '-').split(';') if '=' in x]:            # edition 30 (9): the register's NAME=value pairs
        k, v = kv.split('=', 1); os.environ[k.strip()] = v.strip().format(D=D)
        print('ENV %s %s: %s=%s' % (P, D, k.strip(), os.environ[k.strip()]), flush=True)
    os.makedirs(PKL, exist_ok=True); MW = '%s/%s_%s%s' % (W, P, J, r2)
    t5d = dict(x.split('=', 1) for x in (ed.get('t5_by_day') or '-').split(';') if '=' in x)   # edition 24: the day's recorded T5
    fmt = dict(D=D, J=J, PN=pn, ROOT=M(wr) if wr else L0B, DM1=shift(D, -1), DP1=shift(D, 1), PK=pk, PKL=PKL, W=MW, EMPTY='\x01',
               BF=L(BUILD_DIR) + '/' + D, CACHE=L(CACHE_DIR),                                  # edition 47 (B): the build folder, the cache
               T5=t5d.get(D, '-'), T5REC=('--rec=' + t5d[D]) if D in t5d else '')
    argv = [('' if x == '\x01' else x) for x in ed['argv'].format(**fmt).split()]
    if root and not force and style not in ('pn_root', 'script', 'parts'):
        argv += {'driver_links': ['--root', root], 'driver_dir': ['--r2']}.get(style, ['--root=' + root])
    markers = []
    for reader, a, b in rm:
        for k in range(a, b + 1):
            markers += marker_paths(reader, shift(D, k))
    st = L(REG) + '/' + ed['settings'] if ed['settings'] not in ('-', '') else '-'
    for p in (L(CODE), os.path.dirname(drv)):
        if p not in sys.path:
            sys.path.insert(0, p)
    import importlib.util
    import l0b_write_v1 as W1
    import l0b_write_v2 as W2
    W2.configure(job=J, driver=drv, command=os.path.abspath(__file__), settings=st, markers=markers, links=links)
    if force:
        f2 = W2.write_day_file

        def forced(*a, **k):
            k['root'] = force
            return f2(*a, **k)
        W1.write_day_file = forced
        r0 = W1.root_dir
        W1.root_dir = lambda root=None: r0(root or force)             # edition 20: a read back through v1 reads the forced root
    else:
        W1.write_day_file = W2.write_day_file
    if os.environ.get('DB2_DIRECT') == '1':                                   # edition 59 (TREE, Y2 W1): the one format, no text day
        for p in os.environ.get('DB2_DIRECT_PATHS', '').split(os.pathsep):
            if p and p not in sys.path:
                sys.path.insert(0, p)
        import l0b_direct_v1 as DX
        f3 = DX.install(W1)
        if force:                                                             # the forced l0b root of the manifests, as v2's
            W1.write_day_file = lambda *a, **k: f3(*a, **dict(k, root=force))
    W1.BUILDER_SHA16 = W2.BUILDER_SHA16                    # edition 19: the banner's builder is the writer that writes the file
    pt = (ed.get('patch') or '-').strip()
    if pt not in ('-', '') and wr:
        pv = [wr] + ([L(L0B)] if root else [])                       # edition 21: a test reads the built day after its own root
        pm, pa = pt.rsplit('.', 1); setattr(__import__(pm), pa, pv); print('PATCH %s = %s' % (pt, pv), flush=True)
    sys.argv = [drv] + argv
    print('DAYB RUN %s %s job %s: driver %s %s, style %s, argv %s, VOLAT_PACKS %s, %d markers, writer l0b_write_v2.py %s, forced root %s; register %s %s; packs root %s' % (
        P, D, J, drv, ed['driver_sha16'], style, ' '.join(argv), os.environ.get('VOLAT_PACKS'), len(markers), W2.BUILDER_SHA16, force or '-', os.path.basename(EDITIONS), sha16(L(EDITIONS)), member_packs(P)), flush=True)
    t0 = time.time(); rc = 0
    try:
        if style == 'parts':
            rc = member_parts(P, D, J, ed, drv, argv, wr, None if force else root, t5d)
        elif style == 'script':
            import runpy
            runpy.run_path(drv, run_name='__main__')
        else:
            name = os.path.splitext(os.path.basename(drv))[0]
            spec = importlib.util.spec_from_file_location(name, drv); mod = importlib.util.module_from_spec(spec); sys.modules[name] = mod
            spec.loader.exec_module(mod)
            if style == 'driver_links' and PACKS_ROOT:                    # edition 28 (6): the links folder from the --packs-root
                if not hasattr(mod, 'SHARED'):
                    print('STOP %s %s: a driver_links driver without SHARED cannot take %s' % (P, D, member_packs(P)), flush=True); raise SystemExit(9)
                mod.SHARED = member_packs(P)
                print('PACKS ROOT %s %s: the driver constant SHARED set to %s before its main(): its links folder is made from it' % (P, D, mod.SHARED), flush=True)
            mod.main()
    except SystemExit as e:
        rc = e.code if isinstance(e.code, int) else (0 if e.code is None else 1)
    _bad = runtime_guard(P, _al, _kn)                                                    # edition 36 (ig): after the driver
    for x in _bad:
        print(x, flush=True)
    if _bad:
        hb('%s %s IMPORT GUARD RUNTIME STOP (job %s): %s' % (P, D, J, '; '.join(_bad)[:600])); rc = rc or 12
    if kind == 'prep':
        hb('%s %s %s in %.1f s (job %s, a step others read, rc %s)' % (P, D, 'PASS prepared' if rc == 0 else 'FAIL', time.time() - t0, J, rc))
        if rc == 0 and force and not root:
            repair_record(P, D, J, force, editions())                                    # edition 47 (R)
        return rc
    mf = os.path.join(wr or L(L0B), D, 'parts', P + '.manifest.tsv') if not (root and not force and style == 'driver_dir') else \
        os.path.join(os.path.dirname(drv).replace(os.path.join(os.environ['L0_HOME'], 'drivers'), os.environ['L0_SCRATCH']), 'r2_l0b', D, 'parts', P + '.manifest.tsv')   # L0_v3: data on the WDBLACK (L0_HOME)
    v = {}
    if os.path.exists(mf):
        x = open(mf).read().splitlines(); v = dict(zip(x[0].split('\t'), x[1].split('\t')))
    ok = rc == 0 and v.get('verdict') in ('NO_T5', 'EQUAL') and v.get('edition') == ed['edition']
    hb('%s %s %s %s in %.1f s (job %s, day() %s s, text_sha16 %s, rc %s)' % (P, D, ('PASS built' if ok else 'FAIL') + ((' into ' + wr) if wr else ''),
       v.get('verdict', 'no manifest'), time.time() - t0, J, v.get('seconds', '?'), v.get('text_sha16', '?'), rc))
    if ok and not rc and force and not root:
        repair_record(P, D, J, force, editions())                                        # edition 47 (R)
    return rc if rc else (0 if ok else 5)


def dayrun15(D, J, spec, maxpar, budget, test=None, force=None, r2real=None, cmp_root=None):
    """(inside a job) every member of spec 'P:mb,...' as 'run P D J', then the close in this job"""
    if os.environ.get('DB2_DIRECT') == '1':                                   # PATCH 5 (LAYERS, Y2 W2): the pool close only
        print('STOP: DB2_DIRECT=1 (a direct day) closes only through the pool (closeday): dayrun15 refused', flush=True); return 16
    eds = editions(); rmap = reader_map(); me = os.path.abspath(__file__)
    wtag = ('_' + test) if test else ''; W = L(WORK) + '/' + D + wtag
    drivers = (L(WORK) + '/drivers_%s' % test) if test else None; root = (drivers + '/r2_l0b') if test else None
    if test and not force:
        force = root                                                  # edition 16: a test writes only into its test root
    mem = dict((x.split(':')[0], int(x.split(':')[1])) for x in spec.split(','))
    order = [x.split(':')[0] for x in spec.split(',')]                   # edition 12: the plan's order
    need = {P: sorted({L(PACKS) + '/DONE/%s_%s' % (r, D) for r, a, b in rmap.get(P, []) if a <= 0 <= b}) for P in order}
    extra = (['--root', root, '--drivers', drivers] if test else []) + (['--wtag', wtag] if wtag else []) + (['--force', force] if force else [])
    nd = needs15(order, eds)
    os.makedirs(W, exist_ok=True)
    running = {}; res = {}; t00 = time.time(); peak_in_use = 0; rss = {}; pk = {}; last = 0.0; avail = None; most_real = 0; stall0 = None
    print('DB2 DAY %s job %s: %d members, longest first: %s; at most %d at once, %d MB (edition 9: each member\'s real memory, sampled, plus %.0f percent of the peak it has not reached); test %s' % (
        D, J, len(order), ' '.join(order), maxpar, budget, 100 * ALPHA, test or '-'), flush=True)
    while order or running:
        if time.time() - last >= 1.0:
            rss = group_rss(); avail = mac_avail_mb(); last = time.time()
            for P, v in running.items():
                pk[P] = max(pk.get(P, 0), rss.get(v[0].pid, 0))
            most_real = max(most_real, sum(rss.get(v[0].pid, 0) for v in running.values()))
        for P in list(running):
            p, t0, m, fh = running[P]
            pid, st, ru = os.wait4(p.pid, os.WNOHANG)
            if pid == 0:
                continue
            fh.close(); rc = os.waitstatus_to_exitcode(st); p.returncode = rc; del running[P]
            res[P] = (rc, t0, time.time(), ru.ru_utime + ru.ru_stime)
            print('MEMBER %s END %s rc %d in %.1f s, cpu %.1f s, %d running, peak %d MB' % (P, hms(), rc, time.time() - t0, res[P][3], len(running), pk.get(P, 0)), flush=True)
        for P in list(order):
            if len(running) >= maxpar:
                break
            if not all(os.path.exists(x) for x in need[P]):
                continue
            s15 = needs_state(P, nd, res, order, running)
            if s15 == 'wait':
                continue
            if s15 == 'fail':
                order.remove(P); res[P] = (97, time.time(), time.time(), 0.0)
                print('MEMBER %s SKIPPED %s: a member it needs failed' % (P, hms()), flush=True); continue
            real = sum(rss.get(v[0].pid, 0) for v in running.values())
            owed = sum(max(0, v[2] - rss.get(v[0].pid, 0)) for v in running.values() if v[2] <= POOL_HEAVY_MB)
            owed_h = sum(max(0, v[2] - rss.get(v[0].pid, 0)) for v in running.values() if v[2] > POOL_HEAVY_MB)   # edition 26 (2): heavy at the full peak
            if running and real + ALPHA * owed + owed_h + mem[P] > budget:
                continue
            if running and avail is not None and avail - mem[P] < SPARE_MB:
                continue
            fh = open('%s/JOB%s_%s.log' % (W, J, P), 'a')
            p = subprocess.Popen([sys.executable, me, 'run', P, D, str(J)] + extra, stdout=fh, stderr=subprocess.STDOUT, start_new_session=True)
            running[P] = (p, time.time(), mem[P], fh); order.remove(P); use = sum(v[2] for v in running.values()); peak_in_use = max(peak_in_use, use)
            rss[p.pid] = 0
            print('MEMBER %s START %s (%d MB, %d running, %d MB in use)' % (P, hms(), mem[P], len(running), use), flush=True)
            print('MEMORY %s at the start of %s: real %d MB, owed %d MB, machine available %s MB' % (hms(), P, real, owed, avail), flush=True)
        if order and not running:                                     # edition 22: the stall guard
            stall0 = stall0 or time.time()
            if time.time() - stall0 > STALL_S:
                for P in list(order):
                    order.remove(P); res[P] = (96, time.time(), time.time(), 0.0)
                    print('MEMBER %s SKIPPED %s: nothing ran and its needs were not met for %d s: %s' % (P, hms(), STALL_S, nd.get(P) or need.get(P)), flush=True)
        else:
            stall0 = None
        time.sleep(0.5)
    print('DB2 DAY %s job %s: the most real memory of the members at once %d MB' % (D, J, most_real), flush=True)
    bad = sorted(P for P, r in res.items() if r[0] != 0)
    secs = time.time() - t00; cpu = sum(r[3] for r in res.values())
    print('DB2 DAY %s job %s: %d members in %.1f s, cpu %.0f s (%.1f cores on average), %d failed %s; most MB in use %d' % (
        D, J, len(res), secs, cpu, cpu / max(secs, 1.0), len(bad), ' '.join(bad), peak_in_use), flush=True)
    hb('%s %s producers: %d of %d PASS in %.1f s (cpu %.0f s, %.1f cores), job %s%s' % (D, ('TEST ' + test) if test else 'day', len(res) - len(bad),
       len(res), secs, cpu, cpu / max(secs, 1.0), J, (', FAILED ' + ' '.join(bad)) if bad else ''))
    if bad:
        return 5
    if sealed_refusal(r2real or os.path.join(force or L(L0B), D), D, 'the close'):   # edition 32 (R3)
        return 9
    for name, cmd in close_steps15(D, test, root, me, [x.split(':')[0] for x in spec.split(',') if (eds[x.split(':')[0]].get('kind') or 'basic').strip() != 'prep'],
                                   force, r2real, cmp_root):
        t1 = time.time(); sys.stdout.flush()
        r = subprocess.run(cmd, cwd=L(CODE), stdout=sys.stdout, stderr=subprocess.STDOUT)
        print('CLOSE %s %s rc %d in %.1f s' % (D, name, r.returncode, time.time() - t1), flush=True)
        if r.returncode != 0:
            hb('%s %sclose FAIL at %s rc %d (job %s)' % (D, ('TEST %s ' % test) if test else '', name, r.returncode, J)); return 6
    if force and r2real and not test:                                  # edition 32 (12): R1 to R4 right after the seal
        rf = final_days([D], True, str(J))
        if rf:
            hb('%s FINAL step after the seal FAILED rc %d (job %s): FOR JUDGE' % (D, rf, J)); return rf
    tot = time.time() - t00
    if test:
        go = L(WORK) + '/GO_DB2_%s' % test
        npt = sum(1 for P in res if (eds[P].get('kind') or 'basic').strip() != 'prep')
        hb('%s TEST %s PASS: %d of %d parts SAME (and %d prep steps rc 0), sealed and checked in the test root, %.1f s (job %s); %s written' % (
           D, test, npt, npt, len(res) - npt, tot, J, os.path.basename(go)))
    else:
        npt = sum(1 for P in res if (eds[P].get('kind') or 'basic').strip() != 'prep')
        hb('built %s SEALED: %d producers (and %d prep steps), assemble, by coin, seal, seal check OK; %.1f s from the first member to the seal check (job %s)' % (
           D, npt, len(res) - npt, tot, J))
    return 0

def close_steps15(D, test, root, me, members, force=None, r2real=None, cmp_root=None):
    """the close: a normal day and a test as edition 12; a version folder (force, r2real): assemble, by coin, seal through its root, the real
    folder made read-only, the seal checked; a test of a version: compared by content with cmp_root (the version's root)"""
    pyx = sys.executable
    if not force or test:
        st = close_steps(D, test, root if test else None, me, members)
        if test and cmp_root:
            st = [x for x in st if x[0] != 'compare'] + [('compare', [pyx, 'compare_rows_v1.py', D, cmp_root, root, ','.join(members), '--go', L(WORK) + '/GO_DB2_%s' % test, '--workers', '8'])]
        return st
    return [('assemble', [pyx, '-c', "import l0b_write_v1 as W; W.assemble('%s', root='%s')" % (D, force)]), ('by coin', [pyx, 'l0b_bycoin_v3.py', D, force, '--workers', BYCOIN_WORKERS]),   # L0_v5c (C)
            ('seal', [pyx, 'l0b_seal_v1.py', D, '--root', force, '--plan', force + '/%s/BUILD_PLAN.tsv' % D, '--editions', L(EDITIONS), '--command', me]),
            ('read-only', ['chmod', '-R', 'a-w', r2real]), ('seal check', [pyx, 'l0b_seal_v1.py', 'check', D, '--root', force])]


def r2_paths(D, tag):
    return L(L0B) + '/%s_%s' % (D, tag), L(L0B) + '/_r2roots/%s_%s' % (D, tag)


def plan_r2(D, tag, do_file, test=None, maxpar=DAY_MAXPAR, budget=DAY_BUDGET, only=()):
    """the members and the reused parts of the version folder <D>_<tag> of a sealed day D (test: every producer, from scratch)"""
    eds = editions(); meas = measured_members(); first = from_dir(D)                 # edition 27 (5): --from
    if not os.path.exists(first + '/SEAL_%s.tsv' % D):
        if FROM_TAG:
            print('%s is not sealed: the day command builds it' % first); return 4
        print('NOTE %s: no sealed first folder (%s): every member in force is built, nothing reused (edition 58 (L))' % (D, first)); first = None
    reuse = []; members = []; pending = []
    for P, e in eds.items():
        stt = (e.get('status') or 'IN').strip()
        if stt != 'IN':
            pending.append('%s (%s)' % (P, stt)); continue
        if (P in P33 or FROM_TAG) and not test and first:                 # edition 58 (L): no first, no reuse
            mf = first + '/parts/%s.manifest.tsv' % P
            if os.path.exists(mf):
                x = open(mf).read().splitlines(); v = dict(zip(x[0].split('\t'), x[1].split('\t')))
                same = v.get('edition') == e['edition'] and v.get('edition_sha16') == e['edition_sha16']
                forced = bool(PACKS_ROOT and only and P in only)                     # edition 27 (4): its packs change
                if FROM_TAG and only and P not in only and not same:
                    print('NOTE %s %s left out: its part in %s is %s, the register %s, and --only does not list it' % (D, P, os.path.basename(first), v.get('edition'), e['edition'])); continue
                if (same and not forced) or (only and P not in only):   # edition 22
                    reuse.append(P); continue
        members.append(P)
    if only:                                                          # edition 19: --only
        members = [P for P in members if P in only]
    order = sorted(members, key=lambda P: -(est_mb12(P, meas) * est_s12(P, eds, meas)))
    spec = ','.join('%s:%d' % (P, est_mb12(P, meas)) for P in order)
    return dict(D=D, tag=tag, test=test, reuse=reuse, members=order, spec=spec, pending=pending)


def file_r2(D, tag, do_file, test=None, maxpar=DAY_MAXPAR, budget=DAY_BUDGET, only=()):
    p = plan_r2(D, tag, do_file, test, maxpar, budget, only)
    if isinstance(p, int):
        return p
    eds = editions(); E = EDITION_OF_COMMAND; csha = sha16(os.path.abspath(__file__)); real, root = r2_paths(D, tag)
    checks = ['ck %s/day_build_v%d.py %s' % (CODE, E, csha)]
    for f in ('l0b_write_v1.py', 'l0b_write_v2.py', 'l0b_bycoin_v1.py', 'l0b_seal_v1.py', 'compare_rows_v1.py'):
        checks.append('ck %s %s' % (f, sha16(L(CODE) + '/' + f)))
    checks += ['ck %s %s' % (EDITIONS, sha16(L(EDITIONS))), 'ck ../registers/%s %s' % (os.path.basename(READER_MAP), sha16(L(READER_MAP))),
               'ck %s 1d24be757bd7cde8' % MKLINKS]
    SDRV = (WORK + '/drivers_%s' % test) if test else None
    for P in p['members']:
        dv = (SDRV + '/' + os.path.basename(eds[P]['driver'])) if (test and eds[P]['packs_style'] != 'script') else eds[P]['driver']
        for c in ['ck %s %s' % (dv, eds[P]['driver_sha16'])] + ['ck %s %s' % tuple(x.split('=')) for x in eds[P]['sha16_checks_20jul'].split(',') if x]:
            if c not in checks:
                checks.append(c)
    J = 900000
    if do_file:
        out = subprocess.run([sys.executable, 'tools/job_alloc.py', 'claim', 'JUDGE', '1'], cwd=L(FOR), capture_output=True, text=True)
        x = re.findall(r'^\s*(\d+)\s*$', out.stdout, re.M)
        if len(x) != 1:
            print('CLAIM FAILED'); return 3
        J = int(x[0])
    name = ('%d_judge_db2test_%s_r2day_%s' % (J, test, D)) if test else ('%d_judge_l0bday_%s_%s' % (J, D, tag))
    W = WORK + '/%s_%s' % (D, test or tag)
    cmd = envpfx() + '$PY day_build_v%d.py r2run %s %d %s %d %d %s %s%s >> "$L" 2>&1; r=$?' % (E, D, J, tag, maxpar, budget, p['spec'], ','.join(p['reuse']) or '-', (' --test ' + test) if test else '')
    tr = (SDRV + '/r2_l0b') if test else root
    writes = ('%s: the version folder %s (new) through its root %s (new, its entry %s a link to ../../%s_%s): the %d reused parts copied byte for byte from %s/%s, then %s/<P>.tsv.gz, parts/<P>.manifest.tsv and parts/<P>.inputs.tsv of the %d members through code/l0b_write_v2.py, MANIFEST_%s.tsv, by_coin/, SEAL_%s.tsv, the folder made read-only; the members links, packs and pickles in %s' % (
              'TEST' if test else 'REAL', tr if test else real, root, D, D, tag, len(p['reuse']), L0B, D, (tr + '/' + D) if test else real, len(p['members']), D, D, W))
    if test:
        writes = 'TEST %s: every producer of %s from scratch into %s/%s, sealed there, compared by content with %s/%s; %s/GO_DB2_%s; the members folders in %s' % (test, D, tr, D, root, D, WORK, test, W)
    what = 'version %s_%s of the sealed %s: %d members, %d parts reused; pending: %s' % (D, tag, D, len(p['members']), len(p['reuse']), '; '.join(p['pending']) or 'none')
    job = dict(J=J, name=name, writes=writes, mins=25, wmb=1500, mem=budget, what=what, checks=checks, cmd=cmd,
               drive='the shared packs on the WDBLACK through links, read only; the Tardis files on /Volumes/Expansion only for a pack missing there (22 Jul for the fires whose window passes 24:00), read only')
    txt = TPL.format(name=name, writes=writes, W=W, J=J, HB=HB, mins=job['mins'], wmb=job['wmb'], mem=budget, drive=job['drive'], prio='', after='',
                     D=D, E=E, csha=csha, what=what, PY=PY, CODE=CODE, checks='\n'.join(checks), PACKS=PACKS, cmd=cmd)
    if len(txt[:txt.index('set -u')]) > 3900:
        raise SystemExit('the header of %s is over 3,900 characters' % name)
    plan_text = ('# BUILD_PLAN %s version %s: day_build_v%d.py %s; editions %s %s; job %s; %d members, %d reused, pending %s; planned %s\n'
                 'job_id\tjob\tkind\tday\tmem_mb\tworkers\tmembers\treused\n%d\t%s\tr2day\t%s\t%d\t%d\t%s\t%s\n') % (
                 D, test or tag, E, csha, os.path.basename(EDITIONS), sha16(L(EDITIONS)), name, len(p['members']), len(p['reuse']), '; '.join(p['pending']) or 'none', utc(),
                 J, name, D, budget, maxpar, p['spec'], ','.join(p['reuse']) or '-')
    print(plan_text)
    if not do_file:
        return 0
    os.makedirs(L(W), exist_ok=True)
    if test:
        os.makedirs(L(SDRV) + '/r2_l0b/' + D, exist_ok=True)
        for P in [x for x in p['members'] if eds[x]['packs_style'] != 'script']:
            src = L(eds[P]['driver']); dst = L(SDRV) + '/' + os.path.basename(src)
            if not os.path.exists(dst):
                subprocess.run(['cp', '-n', src, dst])
            if sha16(dst) != eds[P]['driver_sha16']:
                print('DRIVER COPY %s is not %s' % (dst, eds[P]['driver_sha16'])); return 2
        with open(L(SDRV) + '/r2_l0b/%s/BUILD_PLAN.tsv' % D, 'x') as f:
            f.write(plan_text)
    else:
        os.makedirs(real); os.makedirs(root)
        os.symlink('../../%s_%s' % (D, tag), root + '/' + D)
        with open(real + '/BUILD_PLAN.tsv', 'x') as f:
            f.write(plan_text)
    with open(L(W) + '/BUILD_PLAN_%d.tsv' % J, 'x') as f:
        f.write(plan_text)
    tmp = '%s/%s.job.sh.tmp' % (L(W), name)
    with open(tmp, 'x') as f:
        f.write(txt)
    if subprocess.run(['bash', '-n', tmp]).returncode != 0:
        raise SystemExit('bash -n failed: %s' % tmp)
    subprocess.run(['cp', '-n', tmp, L(RUNNER) + '/Q_JUDGE/IN/%s.job.sh' % name])
    hb('%s filed %s: %s' % (('TEST %s of the version %s_%s' % (test, D, tag)) if test else ('version %s_%s' % (D, tag)), name, what))
    return 0


def r2run(D, J, tag, maxpar, budget, spec, reuse, test=None):
    """(inside the job) the reused parts copied, the members built with the writer's root forced, the close; a test: every member from
    scratch into the test root, compared by content with the version folder"""
    real, root = r2_paths(D, tag); first = from_dir(D)                                # edition 27 (5)
    if not test:
        if sealed_refusal(real, D, 'the copy of reused parts'):   # edition 32 (R3)
            return 9
        n = 0
        for P in [x for x in reuse.split(',') if x and x != '-']:
            for rel in ('%s.tsv.gz' % P, 'parts/%s.manifest.tsv' % P, 'parts/%s.inputs.tsv' % P):
                if os.path.exists(first + '/' + rel):
                    os.makedirs(os.path.dirname(real + '/' + rel), exist_ok=True)
                    r = subprocess.run(['cp', '-n', first + '/' + rel, real + '/' + rel])
                    n += r.returncode == 0
        hb('version %s_%s: %d files of %d reused parts copied from %s (job %s)' % (D, tag, n, len([x for x in reuse.split(',') if x and x != '-']), os.path.basename(first), J))
        return dayrun15(D, J, spec, maxpar, budget, None, force=root, r2real=real)
    return dayrun15(D, J, spec, maxpar, budget, test, force=L(WORK) + '/drivers_%s/r2_l0b' % test, cmp_root=root)


EXT_TOOL = ('extcheck_v17.py', '67294d15c322275e', 'extcheck_fetch_v1.py', '933e321976e63a25')
EXT_TPL = '''# JOB {name}
# WRITES new files only: the outside files the fetch lacks in ${DATA_DRIVE}/judge_scratch/extcheck/{D}/ (EXT's folder, each fetched once) and {D1}'s candles there; the register and its summary in {REGDIR}; the log {W}/JOB{J}.log; one line appended to {HB}
# QUEUE Q_JUDGE (declared minutes: 45)
# WRITES_MB: 2000
# MEM_MB: 14000
# DRIVE: READS the day's newest version folder and coin view in ${DATA_DRIVE}/volat_l0b; the Tardis files of {D} on /Volumes/Expansion for group 3, read only; the network for the outside records
# AFTER: file {SEAL}
# DB2 (the JUDGE lane), 5 Oct 2026: the outside check of {D} (registers/EXTCHECK_TOOL_V1.md) after its seal, filed by code/day_build_v{E}.py {csha} --extcheck. PAPER F258.
set -u; set +x
J={J}; D={D}; W={W}; L=$W/JOB$J.log; T00=$(date +%s)
PY={PY}
log(){{ echo "[$(date -u +%Y-%m-%dT%H:%M:%SZ)] $*" >> "$L"; }}
log "JOB $J START (pid $$)"
cd {CODE} || exit 7
test "$(shasum -a 256 {T1} | cut -c1-16)" = {H1} || {{ log "sha16 FAIL {T1}"; exit 8; }}
test "$(shasum -a 256 {T2} | cut -c1-16)" = {H2} || {{ log "sha16 FAIL {T2}"; exit 8; }}
test -e {SEAL} || {{ log "no seal {SEAL}"; exit 9; }}
log "sha16 checks passed; the seal is there"
mkdir -p {REGDIR}
$PY {T1} $D --group all --fetch --tag DB2_$J --regdir {REGDIR} --workers 4 >> "$L" 2>&1; r=$?
S=$(ls {REGDIR}/*SUMMARY* 2>/dev/null | head -1)
echo "$(date -u) EXTCHECK $D (job $J, {T1} {H1}) after the seal {SEAL}: rc $r; register in {REGDIR}; summary $S: $(tail -n 4 "$S" 2>/dev/null | tr '\\n\\t' '  ' | cut -c1-500)" >> {HB}
log "JOB $J DONE rc $r in $(( $(date +%s)-T00 )) s"; exit $r
'''


def file_extcheck(D, seal, tag):
    """edition 23: the outside check of a built day as its own job after the seal"""
    out = subprocess.run([sys.executable, 'tools/job_alloc.py', 'claim', 'JUDGE', '1'], cwd=L(FOR), capture_output=True, text=True)
    x = re.findall(r'^\s*(\d+)\s*$', out.stdout, re.M)
    if len(x) != 1:
        print('CLAIM FAILED (extcheck)'); return 3
    J = int(x[0]); name = '%d_judge_db2_extcheck_%s_%s' % (J, D, tag); W = WORK + '/%s_%s' % (D, tag); regdir = W + '/extcheck_%d' % J
    txt = EXT_TPL.format(name=name, D=D, D1=shift(D, -1), REGDIR=regdir, W=W, J=J, HB=HB, SEAL=seal, E=EDITION_OF_COMMAND, csha=sha16(os.path.abspath(__file__)),
                         PY=PY, CODE=CODE, T1=EXT_TOOL[0], H1=EXT_TOOL[1], T2=EXT_TOOL[2], H2=EXT_TOOL[3])
    for f, h in ((EXT_TOOL[0], EXT_TOOL[1]), (EXT_TOOL[2], EXT_TOOL[3])):
        if sha16(L(CODE) + '/' + f) != h:
            print('EXTCHECK TOOL %s is not %s' % (f, h)); return 2
    os.makedirs(L(W), exist_ok=True); tmp = '%s/%s.job.sh.tmp' % (L(W), name)
    with open(tmp, 'x') as f:
        f.write(txt)
    if subprocess.run(['bash', '-n', tmp]).returncode != 0:
        raise SystemExit('bash -n failed: %s' % tmp)
    subprocess.run(['cp', '-n', tmp, L(RUNNER) + '/Q_JUDGE/IN/%s.job.sh' % name])
    hb('EXTCHECK %s filed %s (after %s)' % (D, name, seal))
    return 0


# EDITION 25 (DB2 for the JUDGE, 5 Oct 2026, board 4g):
# (1) the style 'parts': a cut edition (it reads its inputs' built parts instead of computing them again; byte for byte the same rows,
#     the JUDGE 19:59:58Z) runs in the member process: its run_day(D, **argv) with '@<P>:<k>' resolved to P's part of the day D+k, the T5
#     its rows digest (the prover's digest(out, '')), written through the writer the member forces (l0b_write_v2, the test or version root);
# (2) THE POOL: every member of N days in ONE job, one queue, one memory budget, the longest first, at most POOL_HEAVY_MAX members over
#     POOL_HEAVY_MB at once, the day before's parts as a need ('<P>@-1' in the register's needs), each day's close started as soon as that
#     day's members end. work_DB2/OPT_PLAN_V1.md is the design.
POOL_BUDGET = 40000                                                     # edition 47 (L): the live share (was 48000)
POOL_MAXPAR = 14
POOL_HEAVY_MB = 8000
POOL_HEAVY_MAX = 3
CLOSE_MB = 600
POOL_CORES = 10                                                         # edition 47 (L): the live share (edition 33 (13): was 6)
BUILD_DIR = os.environ.get('DB2_BUILD_DIR') or '${DATA_DRIVE}/judge_scratch/build'   # edition 47 (B): {BF} = BUILD_DIR/<D>
CACHE_DIR = os.environ.get('DB2_CACHE_DIR') or '${DATA_DRIVE}/judge_scratch/cache'   # edition 47 (B): {CACHE}
WARM_ON = True                                                          # edition 49 (W): the warm close in a pool
BYCOIN_WORKERS = os.environ.get('DB2_BYCOIN_WORKERS') or '8'                # edition 56 (I): the by coin cut's processes
WARM_WORKERS = '1'                                                      # edition 49 (W): the warm scan's workers
MEMBER_NICE = 10                                                        # edition 47 (L): every member and close of a pool at nice 10
AUDIT_SITE = os.environ.get('DB2_AUDIT_SITE') or CODE + '/db2_audit_v1'  # edition 47 (I): the sitecustomize folder
LIVE_LAG_FILE = os.environ.get('DB2_LIVE_LAG_FILE') or '${DATA_DRIVE}/judge_scratch/work_LIVE4/lag/LIVE_LAG_{D}.txt'   # edition 47 (H): LIVE4's file, {D} the UTC day
LIVE_LAG_FRESH_S = 120                                                  # edition 47 (H): an older file holds by load1 instead
LOAD_HOLD = float(os.environ.get('DB2_LOAD_HOLD') or 14)                # edition 47 (H): until the file: load1 above this holds (14: the pool's own 10 + the live 3)
PEAKS_SINCE = os.environ.get('DB2_PEAKS_SINCE') or '2026-10-07T00:00:00Z'   # edition 47 (M) (O): the pools counted


def _nice():
    """edition 47 (L): a member's first act, before its Python starts: its priority set to MEMBER_NICE (never lowered: a higher one stays)"""
    try:
        os.setpriority(os.PRIO_PROCESS, 0, max(MEMBER_NICE, os.getpriority(os.PRIO_PROCESS, 0)))
    except OSError:
        pass


def live_hold():
    """edition 47 (H): (hold, why): LIVE4's lag file of the current UTC day when there and fresh: hold when its last line's second field is
    'red', go when 'green'; else (no file named, missing, stale, another field) load1 above LOAD_HOLD holds"""
    why = 'no lag file named'
    if LIVE_LAG_FILE:
        f = L(LIVE_LAG_FILE.replace('{D}', datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%d')))
        try:
            age = time.time() - os.path.getmtime(f)
            last = [l for l in open(f, errors='replace').read().splitlines() if l.strip()][-1:]
            w = last[0].split() if last else []
            if age <= LIVE_LAG_FRESH_S and len(w) >= 2 and w[1] in ('red', 'green'):
                return w[1] == 'red', 'lag file %s: %s' % (os.path.basename(f), last[0][:100])
            why = ('lag file %s %.0f s old' % (os.path.basename(f), age)) if age > LIVE_LAG_FRESH_S else 'lag file %s: no green or red in its last line' % os.path.basename(f)
        except (OSError, IndexError):
            why = 'lag file %s not readable' % os.path.basename(f)
    try:
        l1 = os.getloadavg()[0]
    except OSError:
        return False, why + ', no load1'
    return l1 > LOAD_HOLD, '%s, load1 %.1f %s %g' % (why, l1, 'above' if l1 > LOAD_HOLD else 'at or below', LOAD_HOLD)
CLOSE_CORES = 1.0                                                       # edition 33 (14): a close counts 1 core
POOL_CORES_RUN = float(os.environ.get('DB2_POOL_CORES') or 0)          # edition 33 (14): inside the pool job (0: no cores count)
CORE_OF = {}                                                            # edition 33 (14): {member: its cores}, set by poolrun


def part_path(spec, D, wr):
    """'@<P>:<k>' -> the built part of P of the day D+k: the member's own root first (this build's day), then the newest version folder
    of that day holding P's part, then the sealed day; a part counts only with its manifest part beside it"""
    Q, k = spec[1:].split(':'); d = shift(D, int(k)); cands = []
    if wr:
        cands.append(os.path.join(wr, d, Q + '.tsv.gz'))
    vers = [p for p in glob.glob(L(L0B) + '/%s_r*' % d) if re.search(r'_r\d+$', p)]
    vers.sort(key=lambda p: -int(p.rsplit('_r', 1)[1]))
    cands += [os.path.join(v, Q + '.tsv.gz') for v in vers] + [os.path.join(L(L0B), d, Q + '.tsv.gz')]
    for c in cands:
        if os.path.exists(c) and os.path.exists(os.path.join(os.path.dirname(c), 'parts', Q + '.manifest.tsv')):
            return c
    return None


def member_parts(P, D, J, ed, drv, argv, wr, root_arg, t5d):
    """(inside the member process) the cut edition drv: run_day(D, **kw), T5 = the rows digest, the writer as forced by run15"""
    import importlib.util
    kw = {}; dg = None
    for a in argv:
        k, v = a.split('=', 1)
        if k == 'digest':
            dg = v; continue
        kw[k] = part_path(v, D, wr) if v.startswith('@') else (int(v) if v.isdigit() else (None if v in ('', '-') else v))
    name = os.path.splitext(os.path.basename(drv))[0]
    spec = importlib.util.spec_from_file_location(name, drv); E = importlib.util.module_from_spec(spec); sys.modules[name] = E
    spec.loader.exec_module(E)
    PV = __import__(dg)
    print('PARTS %s %s job %s: edition %s %s, prover %s, %s' % (P, D, J, drv, sha16(drv), dg, ' '.join('%s=%s' % x for x in sorted(kw.items()))), flush=True)
    t0 = time.time(); out, man, facts = E.run_day(D, **kw); s = time.time() - t0
    h = PV.digest(out, '')
    print('PARTS %s %s: %s; %.1f s; rows digest %s; recorded %s; manifest %r' % (P, D, facts, s, h, t5d.get(D, '-'), man[:400]), flush=True)
    import l0b_write_v1 as W1
    info = W1.write_day_file(D, P, drv, out, seconds=round(s, 1), t5_hash=h, t5_recorded=t5d.get(D), root=root_arg)
    print(info, flush=True)
    return 0


def est_mb25(P, eds, meas):
    """a cut edition: its register mem_mb (its own measured peak plus a margin); else edition 12's estimate"""
    if (eds[P].get('packs_style') or '').strip() == 'parts':
        return int(eds[P]['mem_mb'])
    return est_mb12(P, meas)


def est_mb25d(P, D, eds, meas, days):
    """edition 25: a cut edition whose day-before part is neither built nor in this pool computes that day's input (jobs 6843, 6858: 18,706 to
    19,048 MB): counted at 20,000 MB then"""
    m = est_mb25(P, eds, meas)
    if (eds[P].get('packs_style') or '').strip() == 'parts':
        for x in eds[P]['argv'].split():
            v = x.split('=', 1)[1] if '=' in x else ''
            if v.startswith('@') and shift(D, int(v.split(':')[1])) not in days and part_path(v, D, None) is None:
                return max(m, 20000)
    return m


def est_s25(P, eds, meas):
    if (eds[P].get('packs_style') or '').strip() == 'parts':
        return float(eds[P]['seconds_20jul'] or 0)
    return est_s12(P, eds, meas)


def member_cores(P, eds):
    """edition 33 (14): the member's cores, the register's column cores (its measured CPU seconds over wall seconds), else 1.0; edition 53
    (U): at least its highest cpu over wall in the pools since PEAKS_SINCE (peaks47's 4th field)"""
    try:
        c = max(0.1, float((eds.get(P) or {}).get('cores') or 1.0))
    except ValueError:
        c = 1.0
    pk = peaks47().get(P)                                                        # edition 53 (U)
    return max(c, pk[3]) if pk and len(pk) > 3 else c


def mem33(P, D, eds, meas, days):
    """edition 33 (15): the larger of the register's mem_mb and edition 25's estimate; edition 47 (M): a member run in the pools since
    PEAKS_SINCE is counted at its highest peak there plus 10 percent (edition 25's 20,000 MB for a missing day-before part stays)"""
    pk = peaks47().get(P)
    if pk:
        m = max(600, int(round(pk[0] * 1.10 / 100.0)) * 100)
        return max(m, 20000) if est_mb25d(P, D, eds, meas, days) >= 20000 > est_mb25(P, eds, meas) else m
    return max(int(eds[P]['mem_mb']), est_mb25d(P, D, eds, meas, days))


_PEAKS47 = None


def peaks47():
    """edition 47 (M) (O): {P: (the highest peak MB, the longest wall s, the member-days, edition 53 (U): the highest cpu/wall of runs of
    at least 10 s)} from the END lines (rc 0) of the one-day and
    14-day pools started at or after PEAKS_SINCE (work_DB2/pool_*/JOB<J>.log: '[<utc>] JOB <J> START', 'DB2 POOL job <J>: <n> days')"""
    global _PEAKS47
    if _PEAKS47 is not None:
        return _PEAKS47
    out = {}
    for pl in sorted(glob.glob(L(WORK) + '/pool_*/JOB[0-9]*.log')):
        x = re.search(r'/pool_\w+?_(\d+)/JOB(\d+)\.log$', pl)
        if not x or x.group(1) != x.group(2):
            continue
        try:
            t = open(pl, errors='replace').read()
        except OSError:
            continue
        s = re.search(r'^\[(\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ)\] JOB %s START' % x.group(1), t, re.M)
        n = re.search(r'^DB2 POOL job %s: (\d+) days ' % x.group(1), t, re.M)
        if not s or not n or s.group(1) < PEAKS_SINCE or int(n.group(1)) not in (1, 14):
            continue
        for y in re.finditer(r'^MEMBER (\S+) (\d{8}) END \S+ rc 0 in ([0-9.]+) s, cpu ([0-9.]+) s, \d+ running, peak (\d+) MB', t, re.M):
            P, s_, cpu, pk = y.group(1), float(y.group(3)), float(y.group(4)), int(y.group(5))   # edition 53 (U): and the cpu
            if P == 'CLOSE':
                continue
            a, b, c, u = out.get(P, (0, 0.0, 0, 0.0))
            out[P] = (max(a, pk), max(b, s_), c + 1, max(u, round(cpu / s_, 1)) if s_ >= 10.0 else u)   # edition 53 (U): cores by use
    _PEAKS47 = out
    return out


ORDER_FILE54 = os.environ.get('DB2_ORDER_FILE') or ''                         # edition 54 (O3)


def order_key54(order, ch, mem, est, budget):
    """edition 54 (O2): {k: the chain after k (edition 47 (O)) + k's counted MB x its estimated wall s / the pool's budget MB}"""
    return dict((k, ch[k] + mem[k] * est[k] / float(max(int(budget), 1))) for k in order)


def order_file54():
    """edition 54 (O3): {member: its rank} from DB2_ORDER_FILE (one name a line; '#' lines and blank lines skipped); {} when unset"""
    if not ORDER_FILE54:
        return {}
    names = [l.strip() for l in open(L(ORDER_FILE54)) if l.strip() and not l.lstrip().startswith('#')]
    return dict((P, i) for i, P in reversed(list(enumerate(names))))


def chain_sort(order, est, nd, cross, days):
    """edition 47 (O): the members by the longest chain of needs to the day's end, longest first: chain(k) = est[k] + the longest chain(u)
    of the members u that need k; ties by the day, then the name; returns {k: chain}"""
    users = {}
    for k in order:
        for q in nd.get(k, []) + cross.get(k, []):
            users.setdefault(q, []).append(k)
    ch = {}
    def c(k, seen=()):
        if k not in ch:
            if k in seen:
                raise SystemExit('chain_sort: a loop of needs at %s %s' % k)
            ch[k] = est[k] + max([c(u, seen + (k,)) for u in users.get(k, []) if u in est] or [0.0])
        return ch[k]
    for k in order:
        c(k)
    order.sort(key=lambda k: (-ch[k], days.index(k[1]), k[0]))
    return ch


def lookahead_only(D, text):
    """edition 47 (F): True when the day check's text of D says PASS for every check but LOOKAHEAD, which says WAIT, and SEAL WAIT"""
    pairs = []
    for l in text.splitlines():
        if l.startswith('DAY %s: ' % D):
            pairs += re.findall(r'\b([A-Z][A-Z0-9_]*) ([A-Z]+) \(', l)
    bad = [p for p in pairs if p[1] != 'PASS']
    return (len(pairs) >= 3 and bad == [('LOOKAHEAD', 'WAIT')] and re.search(r'^\S* ?SEAL WAIT\s*$', text, re.M) is not None
            and re.search(r'\b(FAIL|STOP|ERROR|Traceback)\b', text) is None)


def pool_ctx(x):
    """one day of a pool job: 'D|tag|test|spec|reuse' -> its context (edition 16's roots: a test writes only into its test root)"""
    D, tag, test, spec, reuse = x.split('|'); test = None if test == '-' else test
    real, vroot = r2_paths(D, tag)
    if test:
        drivers = L(WORK) + '/drivers_%s' % test; root = drivers + '/r2_l0b'
        return dict(D=D, tag=tag, test=test, spec=spec, reuse=reuse, force=root, root=root, drivers=drivers, r2real=None, cmp_root=vroot,
                    extra=['--root', root, '--drivers', drivers, '--wtag', '_' + test, '--force', root], W=L(WORK) + '/%s_%s' % (D, test))
    return dict(D=D, tag=tag, test=None, spec=spec, reuse=reuse, force=vroot, root=None, drivers=None, r2real=real, cmp_root=None,
                extra=['--force', vroot], W=L(WORK) + '/%s_%s' % (D, tag))


def closeday(J, x):
    """(a pool's close process) the close of one day of the pool: edition 15's close steps, the test compared with its version folder"""
    c = pool_ctx(x); eds = editions(); me = os.path.abspath(__file__); D = c['D']; t0 = time.time()
    members = [y.split(':')[0] for y in c['spec'].split(',') if (eds[y.split(':')[0]].get('kind') or 'basic').strip() != 'prep']
    if c['reuse'] not in ('-', ''):
        members = sorted(set(members) | set(c['reuse'].split(',')))
    if sealed_refusal(c['r2real'] or os.path.join(c['force'] or L(L0B), D), D, 'the close'):   # edition 32 (R3)
        return 9
    st = close_steps36(D, ('%s_%s' % (c['test'], D)) if c['test'] else None, c['root'], me, members, c['force'], c['r2real'], c['cmp_root'])   # edition 36 (5)
    dx = os.environ.get('DB2_DIRECT') == '1'                                     # PATCH 5 (LAYERS, Y2 W2): a direct day's close (the year chain closes each day as a test)
    if dx:
        for p in os.environ.get('DB2_DIRECT_PATHS', '').split(os.pathsep):
            if p and p not in sys.path:
                sys.path.insert(0, p)
        import l0_close_direct_v1 as CDX
        import l0b_write_v3 as W3X
        dday = os.path.join(c['force'] or L(L0B), D)                               # the version folder the seal seals
        dmem = [P for P in members if W3X.direct_group(P, os.environ['DB2_METRICS'])]   # only the one-format groups (TREE 15:36:10Z)
        st = CDX.direct_steps(D, dday, os.environ['DB2_STAGE'], os.environ['DB2_LAB_DAYS'], dmem, st)   # 'parts index' before the seal
    waitw = False
    for name, cmd in st:
        t1 = time.time(); sys.stdout.flush()
        if name == 'day complete' and not c['test']:                                  # edition 47 (F): its text is read
            r = subprocess.run(cmd, cwd=L(CODE), stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, errors='replace'); sys.stdout.write(r.stdout)
        else:
            r = subprocess.run(cmd, cwd=L(CODE), stdout=sys.stdout, stderr=subprocess.STDOUT)
        print('CLOSE %s %s rc %d in %.1f s' % (D, name, r.returncode, time.time() - t1), flush=True)
        if r.returncode != 0 and name == 'day complete' and not c['test'] and lookahead_only(D, r.stdout):
            waitw = True
            print('CLOSE %s day complete: the only verdict not PASS is LOOKAHEAD WAIT (PART W needs D+1): the final step runs (edition 47 (F), ruled (W) 03:47:50Z)' % D, flush=True)
            continue
        if r.returncode != 0:
            hb('POOL %s %sclose FAIL at %s rc %d (job %s)' % (D, ('TEST %s ' % c['test']) if c['test'] else '', name, r.returncode, J)); return 6
    if not c['test']:                                                 # edition 32 (12): R1 to R4 right after the seal
        rf = final_days([D], True, str(J))
        if rf:
            hb('POOL %s FINAL step after the seal FAILED rc %d (job %s): FOR JUDGE' % (D, rf, J)); return rf
    hb('POOL %s %s: closed (%s) in %.1f s (job %s)' % (D, ('TEST %s, %d parts compared by content with %s: SAME' % (c['test'], len(members), c['cmp_root'])) if c['test'] else
       ('version %s_%s SEALED%s' % (D, c['tag'], ', FINAL with LOOKAHEAD WAIT: the day check again after D+1' if waitw else '')), ', '.join(n for n, _ in st), time.time() - t0, J))
    return 0


def poolrun(J, budget, maxpar, heavy, xs):
    """(inside the pool job) every member of every day: one queue, one budget, the longest first; each day's close when its members end"""
    eds = editions(); rmap = reader_map(); me = os.path.abspath(__file__); meas = measured_members()
    CORE_OF.clear(); CORE_OF.update((P, member_cores(P, eds)) for P in eds)            # edition 33 (14)
    ctx = [pool_ctx(x) for x in xs]; days = [c['D'] for c in ctx]; byday = dict((c['D'], c) for c in ctx)
    gst, grec = [], {}                                                                   # edition 36 (pe, ig, 4): before any member runs
    if GUARD == 'record' and any(not c['test'] for c in ctx):                            # edition 37 (R)
        print('STOP: DB2_GUARD=record on a day that is not a test (the JUDGE 21:41:50Z)', flush=True); return 16
    for c in ctx:
        st, recs = preflight([y.split(':')[0] for y in c['spec'].split(',')], eds); gst += st; grec[c['D']] = recs
    if gst:
        for x in sorted(set(gst)):
            print(x, flush=True)
        hb('POOL job %s STOPPED before any member (edition 36): %d stops: %s' % (J, len(set(gst)), '; '.join(sorted(set(gst)))[:700])); return 16
    for c in ctx:
        write_built(c, [y.split(':')[0] for y in c['spec'].split(',')], grec[c['D']], eds, J)
    for c in ctx:
        os.makedirs(c['W'], exist_ok=True)
        if not c['test'] and c['reuse'] not in ('-', ''):
            if sealed_refusal(c['r2real'], c['D'], 'the copy of reused parts'):   # edition 32 (R3)
                return 9
            first = from_dir(c['D']); n = 0                                        # edition 27 (5)
            for P in c['reuse'].split(','):
                for rel in ('%s.tsv.gz' % P, 'parts/%s.manifest.tsv' % P, 'parts/%s.inputs.tsv' % P):
                    if os.path.exists(first + '/' + rel):
                        os.makedirs(os.path.dirname(c['r2real'] + '/' + rel), exist_ok=True)
                        n += subprocess.run(['cp', '-n', first + '/' + rel, c['r2real'] + '/' + rel]).returncode == 0
            hb('POOL version %s_%s: %d files of %d reused parts copied from %s (job %s)' % (c['D'], c['tag'], n, len(c['reuse'].split(',')), os.path.basename(first), J))
    mem, est, order, nd, cross, need = {}, {}, [], {}, {}, {}
    for c in ctx:
        D = c['D']; ps = [y.split(':')[0] for y in c['spec'].split(',')]
        n15 = needs15(ps, eds)
        for y in c['spec'].split(','):
            P, mb = y.split(':'); k = (P, D); mem[k] = int(mb); est[k] = (peaks47().get(P) or (0, 0.0))[1] or est_s25(P, eds, meas); order.append(k)   # edition 47 (O)
            nd[k] = [(x, D) for x in n15.get(P, [])]
            cross[k] = [(x.split('@')[0], shift(D, int(x.split('@')[1]))) for x in (eds[P].get('needs') or '-').split(',') if '@' in x]
            cross[k] = [q for q in cross[k] if q[1] in byday and q[0] in [y.split(':')[0] for y in byday[q[1]]['spec'].split(',')]]
            need[k] = sorted({L(PACKS) + '/DONE/%s_%s' % (r, D) for r, a, b in rmap.get(P, []) if a <= 0 <= b}) + ([os.path.join(DONE_DIR, 'DONE_%s_%s' % (q, D)) for q in PE1.ext_needs(P, eds, EXT)] if (EXT and DONE_DIR) else [])   # L0_v5g (X1): the first pool's members it needs, by their DONE markers
    ch = chain_sort(order, est, nd, cross, days)                                        # edition 47 (O): the longest chain first
    o2 = order_key54(order, ch, mem, est, budget)                                       # edition 54 (O2)
    order.sort(key=lambda k: (-o2[k], days.index(k[1]), k[0]))
    of = order_file54()                                                                 # edition 54 (O3)
    if of:
        order.sort(key=lambda k: (0, of[k[0]], days.index(k[1]), '') if k[0] in of else (1, -o2[k], days.index(k[1]), k[0]))
    print('POOL ORDER (edition 54 (O2)%s): %s' % ((' and (O3), the order file %s, %d names' % (ORDER_FILE54, len(of))) if of else ', the chain + MB x s / budget',
          ', '.join('%s %s %.0f' % (k[0], k[1], o2[k]) for k in order[:12])), flush=True)
    left = dict((D, set(k for k in order if k[1] == D)) for D in days); closed = {}
    print('DB2 POOL job %s: %d days %s, %d members, the longest first; at most %d at once, %d MB, at most %d over %d MB; at most %g cores (edition 33; 0: no cores count)' % (
        J, len(days), ' '.join(days), len(order), maxpar, budget, heavy, POOL_HEAVY_MB, POOL_CORES_RUN), flush=True)
    r = pool_loop(J, budget, maxpar, heavy, ctx, byday, days, mem, est, order, nd, cross, need, left, closed, me)
    status_table('pool job %s rc %s' % (J, r))                                           # edition 36 (6)
    return r


def stop_members(running, why, wait_s=10.0):
    """edition 46 (d2): SIGTERM to every running member's process group (its own session), SIGKILL to any still there after wait_s; the count"""
    import signal
    ps = [v[0] for v in list(running.values())]
    for p in ps:
        try:
            os.killpg(p.pid, signal.SIGTERM)
        except OSError:
            pass
    t = time.time()
    while time.time() - t < wait_s and any(p.poll() is None for p in ps):
        time.sleep(0.2)
    k = 0
    for p in ps:
        if p.poll() is None:
            k += 1
            try:
                os.killpg(p.pid, signal.SIGKILL)
            except OSError:
                pass
    print('MEMBERS STOPPED (%s): %d process groups sent SIGTERM, %d needed SIGKILL' % (why, len(ps), k), flush=True)
    return len(ps)


def warm_cmd(D, c, me):
    """edition 49 (W): the close's 'day complete' command of day D (close_steps36, as closeday builds it) with --workers WARM_WORKERS, or
    None (a test day, no day check tool, or the members disagree on VOLAT_FOR)"""
    if c['test']:
        return None
    eds = editions()
    members = [y.split(':')[0] for y in c['spec'].split(',') if (eds[y.split(':')[0]].get('kind') or 'basic').strip() != 'prep']
    if c['reuse'] not in ('-', ''):
        members = sorted(set(members) | set(c['reuse'].split(',')))
    st = dict(close_steps36(D, None, c['root'], me, members, c['force'], c['r2real'], c['cmp_root']))
    cmd = list(st.get('day complete') or [])
    if len(cmd) < 2 or cmd[1] == '-c' or '--workers' not in cmd:
        return None
    cmd[cmd.index('--workers') + 1] = WARM_WORKERS
    return cmd


def pool_loop(J, budget, maxpar, heavy, ctx, byday, days, mem, est, order, nd, cross, need, left, closed, me):
    running = {}; res = {}; t00 = time.time(); rss = {}; pk = {}; last = 0.0; avail = None; most_real = 0; stall0 = None; peak_use = 0; least = None
    held = None; _bar = [False]; _mark = [0.0]; _mko = [False]                                           # edition 47 (H); L0_v5b (B), (M); L0_v5g (X)
    warm = {}; wpend = {D: [] for D in days}; wcmd = {}                                  # edition 49 (W)
    for D in days:
        try:
            wcmd[D] = warm_cmd(D, byday[D], me) if WARM_ON else None
        except Exception as e:
            wcmd[D] = None; print('WARM %s: none (%r)' % (D, e), flush=True)
        if wcmd[D] is None:
            print('WARM %s: no warm close (a test, or no day check command)' % D, flush=True)
    import signal                                                                        # edition 46 (d2): a stopped pool leaves no member
    def _stop(sig, frm):
        _all = dict(running); _all.update((('WARM', D), v) for D, v in warm.items())          # edition 52 (W2): tuple keys, no ** (TypeError)
        stop_members(_all, 'pool job %s got signal %d' % (J, sig)); hb('POOL job %s STOPPED by signal %d: its %d members stopped with it' % (J, sig, len(running)))
        raise SystemExit(128 + sig)
    signal.signal(signal.SIGTERM, _stop); signal.signal(signal.SIGHUP, _stop)
    while order or running or warm:
        if time.time() - last >= 1.0:
            rss = group_rss(); avail = mac_avail_mb(); last = time.time()
            h, why = live_hold()                                                         # edition 47 (H): the lag hold
            if h != held:
                print('POOL LAG %s %s: %s' % (hms(), 'HOLD' if h else 'GO', why), flush=True); held = h
            least = avail if least is None or (avail is not None and avail < least) else least
            for k, v in running.items():
                pk[k] = max(pk.get(k, 0), rss.get(v[0].pid, 0))
            most_real = max(most_real, sum(rss.get(v[0].pid, 0) for v in running.values()))
        for k in list(running):
            p, t0, m, fh = running[k]
            pid, st, ru = os.wait4(p.pid, os.WNOHANG)
            if pid == 0:
                continue
            fh.close(); rc = os.waitstatus_to_exitcode(st); del running[k]
            res[k] = (rc, t0, time.time(), ru.ru_utime + ru.ru_stime)
            print('MEMBER %s %s END %s rc %d in %.1f s, cpu %.1f s, %d running, peak %d MB' % (k[0], k[1], hms(), rc, time.time() - t0, res[k][3], len(running), pk.get(k, 0)), flush=True); (DONE_DIR and rc == 0 and k[0] != 'CLOSE') and done_mark(k, rc)   # L0_v5a (D)
            if k[0] == 'CLOSE':
                closed[k[1]] = rc
            elif rc == 0 and wcmd.get(k[1]) and k[0] in [y.split(':')[0] for y in byday[k[1]]['spec'].split(',')] and \
                    (editions().get(k[0], {}).get('kind') or 'basic').strip() != 'prep':
                wpend[k[1]].append(k[0])                                                 # edition 49 (W): its part waits for a warm scan
        for D in list(warm):                                                             # edition 49 (W): a warm scan ended
            wp, wt0, wps, wfh = warm[D]
            if wp.poll() is None:
                continue
            wfh.close(); del warm[D]
            print('WARM %s END %s rc %s in %.1f s: %d parts (%s)' % (D, hms(), wp.returncode, time.time() - wt0, len(wps), ','.join(wps)), flush=True)
        for D in days:                                                                   # edition 49 (W): a warm scan starts
            if held or not wpend.get(D) or D in warm or D in closed or ('CLOSE', D) in running or not wcmd.get(D):
                continue
            wps = wpend[D]; wpend[D] = []
            wfh = open('%s/JOB%s_WARM.log' % (byday[D]['W'], J), 'a')
            wp = subprocess.Popen(wcmd[D] + ['--parts', ','.join(wps)], stdout=wfh, stderr=subprocess.STDOUT, start_new_session=True, cwd=L(CODE), preexec_fn=_nice)
            warm[D] = (wp, time.time(), wps, wfh); print('WARM %s START %s: %d parts (%s)' % (D, hms(), len(wps), ','.join(wps)), flush=True)
        for D in days:                                                        # a day whose members all ended: its close, now
            if held or D in closed or ('CLOSE', D) in running or left[D] or any(k[1] == D for k in running) or D in warm or (EXT and DONE_DIR and not all(os.path.exists(os.path.join(DONE_DIR, 'DONE_%s_%s' % (q, D))) for q in EXT)):   # edition 47 (H); 49 (W); L0_v5g (X2): the close waits for every first-pool member's DONE marker
                continue
            bad = sorted(k[0] for k in res if k[1] == D and k[0] != 'CLOSE' and res[k][0] != 0)
            if bad or SPLIT == 'first':                                       # L0_v4x (S): a split's first pool leaves the close to its second pool
                closed[D] = 5 if bad else 0; (hb('POOL %s FAIL: members %s (job %s); no close' % (D, ' '.join(bad), J)) if bad else print('CLOSE %s LEFT TO THE SECOND POOL %s (L0_v4x (S), DB2_SPLIT=first): every member ended rc 0' % (D, hms()), flush=True)); continue
            fh = open('%s/JOB%s_CLOSE.log' % (byday[D]['W'], J), 'a'); c = byday[D]
            x = '|'.join([D, c['tag'], c['test'] or '-', c['spec'], c['reuse']])
            p = subprocess.Popen([sys.executable, me, 'closeday', str(J), x], stdout=fh, stderr=subprocess.STDOUT, start_new_session=True, cwd=L(CODE), preexec_fn=_nice)
            running[('CLOSE', D)] = (p, time.time(), CLOSE_MB, fh); print('CLOSE %s START %s' % (D, hms()), flush=True)
        for k in list(order):
            if len(running) >= maxpar or held or _bar[0] or (MARK_READ and PE1.fresh(MARK_READ)):                       # edition 47 (H): no admission while held; L0_v5b (B): none after a ready barred member waiting for memory; L0_v5g (X); L0_v5h (X7): the early deadline; L0_v5i (X8): the deadline moved to line 2347
                break
            P, D = k
            if not all(os.path.exists(x) for x in need[k]) or (EARLY_UNTIL and EARLY and PE1.exists(EARLY) and time.time() - t00 > EARLY_UNTIL and mem[k] > EARLY_SMALL):   # L0_v5i (X8): after the early deadline only members of at most DB2_EARLY_SMALL_MB
                continue
            deps = nd[k] + cross[k]
            if any(q in res and res[q][0] != 0 for q in deps):
                order.remove(k); left[D].discard(k); res[k] = (97, time.time(), time.time(), 0.0)
                print('MEMBER %s %s SKIPPED %s: a member it needs failed' % (P, D, hms()), flush=True); continue
            if any(q not in res for q in deps) or (P in HOLD and any(q[0] == HOLD[P] for q in order)):   # L0_v5b (H): held while its Q waits in the order
                continue
            real = sum(rss.get(v[0].pid, 0) for v in running.values()); owed = sum(max(0, v[2] - rss.get(v[0].pid, 0)) for v in running.values() if v[2] <= POOL_HEAVY_MB)
            owed_h = sum(max(0, v[2] - rss.get(v[0].pid, 0)) for v in running.values() if v[2] > POOL_HEAVY_MB)   # edition 26 (2): heavy at the full peak
            if running and real + ALPHA * owed + owed_h + mem[k] > ((EARLY_MB or budget) if (EARLY and PE1.exists(EARLY)) else budget):   # L0_v5g (X4): the early budget while the first pool runs
                _bar[0] = P in BARRIER and P; continue                          # L0_v5b (B): the budget
            if running and ((avail is not None and avail - mem[k] < SPARE_MB) or (FP_ON and FP.over(mem[k], sum(v[2] for v in running.values() if time.time() - v[1] < 60), P) is not None)):   # L0_v5e (F): the runner jobs' footprint, as ARCH's engine
                _bar[0] = P in BARRIER and P; _mko[0] = _mko[0] or (P in MARK_ONLY and P); continue                          # L0_v5b (B): the Mac's free memory; L0_v5g (X)
            if mem[k] > POOL_HEAVY_MB and sum(1 for v in running.values() if v[2] > POOL_HEAVY_MB) >= heavy:
                _bar[0] = P in BARRIER and P; continue                          # L0_v5b (B): the heavy count
            ccount = sum((CLOSE_CORES if q[0] == 'CLOSE' else CORE_OF.get(q[0], 1.0)) for q in running)   # edition 33 (14): the cores count
            if (_cc := ((EARLY_CORES or POOL_CORES_RUN) if (EARLY and PE1.exists(EARLY)) else POOL_CORES_RUN)) and running and ccount + CORE_OF.get(P, 1.0) > _cc + 1e-9:   # L0_v5g (X5): the early cores while the first pool runs
                continue
            c = byday[D]; fh = open('%s/JOB%s_%s.log' % (c['W'], J, P), 'a')
            p = subprocess.Popen([sys.executable, me, 'run', P, D, str(J)] + c['extra'], stdout=fh, stderr=subprocess.STDOUT, start_new_session=True, preexec_fn=_nice)
            running[k] = (p, time.time(), mem[k], fh); order.remove(k); left[D].discard(k)
            use = sum(v[2] for v in running.values()); peak_use = max(peak_use, use)
            print('MEMBER %s %s START %s (%d MB, est %.0f s, %d running, %d MB counted, real %d MB, available %s MB) cores %.1f, %.1f counted of %g' % (
                P, D, hms(), mem[k], est[k], len(running), use, real, avail, CORE_OF.get(P, 1.0), ccount + CORE_OF.get(P, 1.0), POOL_CORES_RUN), flush=True)
        if order and not running and not held:                               # edition 22's stall guard (edition 47 (H): not while held)
            stall0 = stall0 or time.time()
            if time.time() - stall0 > STALL_S:
                for k in list(order):
                    order.remove(k); left[k[1]].discard(k); res[k] = (96, time.time(), time.time(), 0.0)
                    print('MEMBER %s %s SKIPPED %s: nothing ran and its needs were not met for %d s' % (k[0], k[1], hms(), STALL_S), flush=True)
        else:
            stall0 = None
        time.sleep(0.5); _mark[0] = ((mark_up(_bar[0] or _mko[0], _mark[0]) if (_bar[0] or _mko[0]) else ((mark_down() and 0.0) or 0.0)) if MARK else 0.0); _bar[0] = False; _mko[0] = False   # L0_v5b (B), (M): each pass anew; the mark up while a barred member waits, aside when not; L0_v5g (X)
    _mark[0] = (MARK and mark_down() and 0.0) or 0.0; secs = time.time() - t00; cpu = sum(r[3] for k, r in res.items() if k[0] != 'CLOSE')   # L0_v5b (M): aside at the pool's end
    ok = [D for D in days if closed.get(D) == 0]; bad = sorted('%s %s' % k for k, r in res.items() if r[0] != 0)
    hb('POOL job %s: %d days (%s), %d members, %d of %d days %s, wall %.1f s, cpu %.0f s (%.1f cores), the most real memory of the members at once %d MB, the most counted %d MB, the Mac\'s least available %s MB%s' % (   # L0_v4x (S)
        J, len(days), ' '.join(days), sum(1 for k in res if k[0] != 'CLOSE'), len(ok), len(days), 'ended OK, the close after the second pool (L0_v4x (S): the split\'s first pool)' if SPLIT == 'first' else 'closed OK', secs, cpu, cpu / max(secs, 1.0), most_real, peak_use, least,
        ('; FAILED ' + ', '.join(bad)) if bad else ''))
    return 0 if len(ok) == len(days) else 5


def newest_folder(D):
    """the newest version folder of D (<D>_r<k>, the highest k, sealed), else the sealed day"""
    vers = [p for p in glob.glob(L(L0B) + '/%s_r*' % D) if re.search(r'_r\d+$', p) and os.path.exists(p + '/SEAL_%s.tsv' % D)]
    vers.sort(key=lambda p: -int(p.rsplit('_r', 1)[1]))
    return vers[0] if vers else L(L0B) + '/' + D


def file_pool(days, tag, do_file, test=None, only=(), as_built=False, budget=POOL_BUDGET, maxpar=POOL_MAXPAR, heavy=POOL_HEAVY_MAX, cores=POOL_CORES, here=None):
    """ONE pool job for the days: versions <D>_<tag> (members and reused parts as r2day, --only as edition 19), or a test (every IN
    member from scratch into work_DB2/drivers_<test>/r2_l0b; --as-built: only the members whose part the day's newest folder holds with
    the register's edition, or with the edition a cut replaces)"""
    eds = editions(); meas = measured_members(); E = EDITION_OF_COMMAND; csha = sha16(os.path.abspath(__file__)); xs = []; plans = []; notes = []
    for D in days:
        if test:
            ref = newest_folder(D); ms = []
            for P, e in eds.items():
                if (e.get('status') or 'IN').strip() != 'IN' or (only and P not in only) or ((e.get('kind') or '').strip() == 'prep' and not (only and P in only)):   # edition 57 (J)
                    continue
                if as_built:
                    mf = ref + '/parts/%s.manifest.tsv' % P
                    if not os.path.exists(mf):
                        continue
                    x = open(mf).read().splitlines(); v = dict(zip(x[0].split('\t'), x[1].split('\t')))
                    cut = (e.get('packs_style') or '').strip() == 'parts' and v.get('edition') in (e.get('note') or '')
                    if v.get('edition') != e['edition'] and not cut:
                        notes.append('%s %s left out: the built part is %s, the register %s' % (D, P, v.get('edition'), e['edition'])); continue
                ms.append(P)
            order = sorted(ms, key=lambda P: -(est_mb25(P, eds, meas) * est_s25(P, eds, meas)))
            p = dict(D=D, reuse=[], members=order, spec=','.join('%s:%d' % (P, mem33(P, D, eds, meas, days)) for P in order), ref=ref)
        else:
            p = plan_r2(D, tag, do_file, None, POOL_MAXPAR, budget, only)
            if isinstance(p, int):
                return p
            p['spec'] = ','.join('%s:%d' % (P, mem33(P, D, eds, meas, days)) for P in p['members'])
        plans.append(p); xs.append('|'.join([D, tag, test or '-', p['spec'], ','.join(p['reuse']) or '-']))
    checks = ['ck %s/day_build_v%d.py %s' % (CODE, E, csha)]
    for f in ('l0b_write_v1.py', 'l0b_write_v2.py', 'l0b_bycoin_v1.py', 'l0b_bycoin_v2.py', 'l0b_bycoin_v3.py', 'l0b_seal_v1.py', 'compare_rows_v1.py', 'edition_loader_v1.py'):   # edition 36: the loader; 56 (I); L0_v5c (C)
        checks.append('ck %s %s' % (f, sha16(L(CODE) + '/' + f)))
    checks += ['ck %s %s' % (EDITIONS, sha16(L(EDITIONS))), 'ck ../registers/%s %s' % (os.path.basename(READER_MAP), sha16(L(READER_MAP))),
               'ck %s 1d24be757bd7cde8' % MKLINKS]
    gs = []                                                                              # edition 36 (pe, ig): at filing and in --print
    for p in plans:
        st, recs = preflight(p['members'], eds); gs += st
        print('IMPORT GUARD %s: %d members, %d stops; %s' % (p['D'], len(p['members']), len(st), ', '.join('%s %d' % (P, len(recs.get(P, []))) for P in p['members'])), flush=True)
    if gs:
        for x in sorted(set(gs)):
            print(x, flush=True)
        print('STOP: nothing filed (edition 36: %d stops of the import guard or of a passed edition with no row)' % len(set(gs)), flush=True); return 16
    SDRV = (WORK + '/drivers_%s' % test) if test else None
    for p in plans:
        for P in p['members']:
            st = eds[P]['packs_style']
            dv = (SDRV + '/' + os.path.basename(eds[P]['driver'])) if (test and st not in ('script', 'parts')) else eds[P]['driver']
            for c in ['ck %s %s' % (dv, eds[P]['driver_sha16'])] + ['ck %s %s' % tuple(x.split('=')) for x in eds[P]['sha16_checks_20jul'].split(',') if x]:
                if c not in checks:
                    checks.append(c)
    return file_pool2(days, tag, do_file, test, plans, xs, notes, checks, budget, maxpar, heavy, E, csha, eds, SDRV, cores, here)


def file_pool2(days, tag, do_file, test, plans, xs, notes, checks, budget, maxpar, heavy, E, csha, eds, SDRV, cores=POOL_CORES, here=None):
    J = 900000
    if do_file:
        out = subprocess.run([sys.executable, 'tools/job_alloc.py', 'claim', 'JUDGE', '1'], cwd=L(FOR), capture_output=True, text=True)
        x = re.findall(r'^\s*(\d+)\s*$', out.stdout, re.M)
        if len(x) != 1:
            print('CLAIM FAILED'); return 3
        J = int(x[0])
    name = '%d_judge_l0bpool_%s_%s_%s' % (J, days[0], days[-1], test or tag)
    W = WORK + '/pool_%s_%d' % (test or tag, J)
    mc = max([member_cores(P, eds) for p in plans for P in p['members']] or [1.0]); ncores = int(-(-max(float(cores), mc) // 1))   # edition 33 (13)
    cmd = envpfx() + 'DB2_POOL_CORES=%g ' % float(cores) + '$PY day_build_v%d.py poolrun %d %d %d %d %s >> "$L" 2>&1; r=$?' % (E, J, budget, maxpar, heavy, ' '.join("'%s'" % x for x in xs))
    nm = sum(len(p['members']) for p in plans)
    if test:
        writes = 'TEST %s: %d members of %s from scratch into %s/r2_l0b/<D>, each day sealed there and compared by content with its newest folder; %s/GO_DB2_%s_<D>; the members folders %s/<D>_%s' % (
            test, nm, ', '.join(days), SDRV, WORK, test, WORK, test)
    else:
        writes = 'REAL: the version folders %s through their roots %s/_r2roots/<D>_%s (new): the reused parts copied byte for byte from the first seal, the members through code/l0b_write_v2.py, MANIFEST, by_coin/, SEAL, read-only; the members folders %s/<D>_%s' % (
            ', '.join('%s/%s_%s' % (L0B, D, tag) for D in days), L0B, tag, WORK, tag)
    what = 'THE POOL (edition 25, board 4g): %d days in one job, %d members, the longest first, %d MB, %g cores (edition 33: CORES %d), at most %d at once and %d over %d MB; %s' % (
        len(days), nm, budget, float(cores), ncores, maxpar, heavy, POOL_HEAVY_MB, '; '.join('%s %d members%s' % (p['D'], len(p['members']), (', %d reused' % len(p['reuse'])) if p['reuse'] else '') for p in plans))
    txt = POOL_TPL.format(cores=ncores, name=name, writes=writes, W=W, J=J, HB=HB, mins=max(30, 12 * len(days)), wmb=1500 * len(days), mem=budget,
                     drive='the shared packs on the WDBLACK through links, read only; the Tardis files on /Volumes/Expansion only for a pack missing there, read only',
                     prio='', after='', D='-'.join(days), E=E, csha=csha, what=what, PY=PY, CODE=CODE, checks='\n'.join(checks), PACKS=PACKS, cmd=cmd)
    if len(txt[:txt.index('set -u')]) > 3900:
        raise SystemExit('the header of %s is over 3,900 characters' % name)
    for n in notes:
        print('NOTE ' + n)
    meas = measured_members()                                         # edition 33 (13) to (15): each member's MB and cores
    for p in plans:
        for y in p['spec'].split(','):
            P, mb = y.split(':')
            print('MEMBER PLAN %s %s: %s MB (register %s, edition 25 estimate %d), %.1f cores (%s)' % (p['D'], P, mb, eds[P]['mem_mb'], est_mb25d(P, p['D'], eds, meas, days),
                  member_cores(P, eds), (eds[P].get('cores_source') or 'no cores column: 1.0')[:100]))
    print('POOL CORES %d: the budget %g, the largest member %.1f' % (ncores, float(cores), mc))
    print(txt[:txt.index('set -u')]); print('CMD ' + cmd[:1500])
    if not do_file:
        return 0
    os.makedirs(L(W), exist_ok=True)
    for p in plans:
        D = p['D']
        plan_text = ('# BUILD_PLAN %s pool %s: day_build_v%d.py %s; editions %s %s; job %s; %d members, %d reused; planned %s\n'
                     'job_id\tjob\tkind\tday\tmem_mb\tworkers\tmembers\treused\n%d\t%s\tpool\t%s\t%d\t%d\t%s\t%s\n') % (
                     D, test or tag, E, csha, os.path.basename(EDITIONS), sha16(L(EDITIONS)), name, len(p['members']), len(p['reuse']), utc(),
                     J, name, D, budget, maxpar, p['spec'], ','.join(p['reuse']) or '-')
        if test:
            os.makedirs(L(SDRV) + '/r2_l0b/' + D, exist_ok=True)
            for P in [x for x in p['members'] if eds[x]['packs_style'] not in ('script', 'parts')]:
                src = L(eds[P]['driver']); dst = L(SDRV) + '/' + os.path.basename(src)
                if not os.path.exists(dst):
                    subprocess.run(['cp', '-n', src, dst])
                if sha16(dst) != eds[P]['driver_sha16']:
                    print('DRIVER COPY %s is not %s' % (dst, eds[P]['driver_sha16'])); return 2
            with open(L(SDRV) + '/r2_l0b/%s/BUILD_PLAN.tsv' % D, 'x') as f:
                f.write(plan_text)
        else:
            real, root = r2_paths(D, tag); os.makedirs(real); os.makedirs(root)
            os.symlink('../../%s_%s' % (D, tag), root + '/' + D)
            with open(real + '/BUILD_PLAN.tsv', 'x') as f:
                f.write(plan_text)
        with open(L(W) + '/BUILD_PLAN_%s_%d.tsv' % (D, J), 'x') as f:
            f.write(plan_text)
    tmp = '%s/%s.job.sh.tmp' % (L(W), name)
    with open(tmp, 'x') as f:
        f.write(txt)
    if subprocess.run(['bash', '-n', tmp]).returncode != 0:
        raise SystemExit('bash -n failed: %s' % tmp)
    if here:                                                          # edition 55 (H): the pool here, for a chain job
        with open(L(here), 'x') as f:
            f.write(txt)
        if subprocess.run(['bash', '-n', L(here)]).returncode != 0:
            raise SystemExit('bash -n failed: %s' % here)
        print('POOL HERE %s: %s (%s)' % (name, here, sha16(L(here))), flush=True)
        hb('POOL written here %s into %s: %s' % (name, here, what))
        return 0
    subprocess.run(['cp', '-n', tmp, L(RUNNER) + '/Q_JUDGE/IN/%s.job.sh' % name])
    hb('POOL filed %s: %s' % (name, what))
    return 0


# ---- edition 32 (12): ONE FINAL VERSION PER DAY (board 15c and 15p; the JUDGE's R1 to R5 and his YES of 05:48:43Z) ----
LOG_COLS = ['utc', 'day', 'final', 'final_seal_sha16', 'change', 'what', 'from', 'to', 'mode_before', 'mode_after', 'seal_check', 'job', 'builder']


def day_names(D):
    """every entry of the l0b root that belongs to day D: '<D>' and every name that starts with '<D>_' or '<D>.'"""
    return sorted(n for n in os.listdir(L(L0B)) if n == D or n.startswith(D + '_') or n.startswith(D + '.'))


def is_sealed(p, D):
    """a real folder (not a link) that holds SEAL_<D>.tsv"""
    return os.path.isdir(p) and not os.path.islink(p) and os.path.isfile(os.path.join(p, 'SEAL_%s.tsv' % D))


def version_no(D, name):
    """R1: '<D>' is version 1 and '<D>_r<n>' version n (n >= 2); every other name is not a version (None)"""
    if name == D:
        return 1
    m = re.match(r'^%s_r([1-9][0-9]*)$' % D, name)
    return int(m.group(1)) if (m and int(m.group(1)) >= 2) else None


def log_rows(D):
    """the rows of the log for day D (none when the log does not exist yet)"""
    out = []
    try:
        for line in open(L(FINAL_LOG)):
            t = line.rstrip('\n').split('\t')
            if len(t) == len(LOG_COLS) and t[1] == D:
                out.append(dict(zip(LOG_COLS, t)))
    except FileNotFoundError:
        pass
    return out


def tag_refusal(days, tag):
    """R1 at filing: a version tag is r<n> (n >= 2) and above every version of each day, in the l0b root and in the log"""
    m = re.match(r'^r([1-9][0-9]*)$', tag or '')
    if not m or int(m.group(1)) < 2:
        return 'REFUSED (R1): --tag %s is not a version name r<n> (n >= 2); a test is built with --test into work_DB2, never in volat_l0b' % tag
    n = int(m.group(1))
    for D in days:
        seen = [version_no(D, x) or 0 for x in day_names(D) if not os.path.islink(os.path.join(L(L0B), x))]
        seen += [version_no(D, r['what']) or 0 for r in log_rows(D) if r['change'] == 'MOVED']
        hi = max(seen + [0])
        if n <= hi:
            return 'REFUSED (R1): %s_%s is not above the highest version r%d of %s (volat_l0b and %s)' % (D, tag, hi, D, os.path.basename(FINAL_LOG))
    return None


def sealed_refusal(folder, D, what):
    """R3: a write into a folder that holds SEAL_<D>.tsv is refused (rc 9)"""
    if os.path.isfile(os.path.join(folder, 'SEAL_%s.tsv' % D)):
        print('R3 REFUSED %s: %s holds SEAL_%s.tsv; a sealed folder never changes' % (what, M(folder), D), flush=True)
        return 9
    return 0


def log_row(**k):
    """R4: one row per change appended to the log with O_APPEND (its header once, by O_EXCL); the log is never rewritten"""
    p = L(FINAL_LOG)
    if not os.path.exists(p):
        try:
            fd = os.open(p, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o644)
            os.write(fd, ('# FINAL_DAYS_LOG (board 15c, PAPER F258): one row per change of volat_l0b, written only by day_build_v32.py final and the '
                          'same step after every seal of r2day and pool; appended, never rewritten\n' + '\t'.join(LOG_COLS) + '\n').encode())
            os.close(fd)
        except FileExistsError:
            pass
    k.setdefault('utc', datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'))
    k.setdefault('builder', 'day_build_v%d.py %s' % (EDITION_OF_COMMAND, sha16(os.path.abspath(__file__))))
    fd = os.open(p, os.O_WRONLY | os.O_APPEND)
    os.write(fd, ('\t'.join(str(k.get(c, '') if k.get(c, '') != '' else '-').replace('\t', ' ').replace('\n', ' ') for c in LOG_COLS) + '\n').encode())
    os.close(fd)


def seal_check(D, folder, tag):
    """l0b_seal_v1.py check of a sealed folder, through a check root in work_DB2 whose entry <D> links to it: (ok, its first line)"""
    base = L(WORK) + '/final_checkroots'
    os.makedirs(base, exist_ok=True)
    k = 0
    while True:
        cr = '%s/%s_%s_%d' % (base, tag, os.path.basename(folder), k)
        try:
            os.makedirs(cr)
            break
        except FileExistsError:
            k += 1
    os.symlink(folder, os.path.join(cr, D))
    r = subprocess.run([sys.executable, 'l0b_seal_v1.py', 'check', D, '--root', cr], cwd=L(CODE), capture_output=True, text=True)
    line = ((r.stdout or '').strip().splitlines() or ['no output: rc %d %s' % (r.returncode, (r.stderr or '')[-200:])])[0]
    return (r.returncode == 0 and line.startswith('SEAL OK') and 'read-only: yes' in line), line


def final_plan(D):
    """R1 to R3 for day D, nothing done: the final, its seal sha16, the moves, the pointer and every refusal"""
    root = L(L0B); old = L(L0B_OLD); names = day_names(D); ptr = os.path.join(root, D)
    vers = sorted((version_no(D, n), n) for n in names if version_no(D, n) and is_sealed(os.path.join(root, n), D))
    p = dict(D=D, names=names, final=None, seal='', moves=[], pointer=None, refuse=[])
    if not vers:
        return p
    fin = vers[-1][1]
    p['final'] = fin; p['seal'] = sha16(os.path.join(root, fin, 'SEAL_%s.tsv' % D))
    for n in names:
        q = os.path.join(root, n)
        if n == fin or (n == D and os.path.islink(q)):
            continue
        if os.path.islink(q) or not os.path.isdir(q):
            p['refuse'].append('%s is not a folder (R3: only the pointer %s may be a link; nothing of this day is moved)' % (n, D)); continue
        sealed = is_sealed(q, D)
        new = (D + '_r1' if sealed else D + '.unsealed') if n == D else n
        rt = os.path.join(root, '_r2roots', n)
        mv = dict(name=n, new=new, sealed=sealed, root=rt if os.path.lexists(rt) else None)
        for t in [os.path.join(old, new)] + ([os.path.join(old, '_r2roots', n)] if mv['root'] else []):
            if os.path.lexists(t):
                p['refuse'].append('%s exists already, so %s is not moved (no name is ever written over)' % (M(t), n))
        p['moves'].append(mv)
    p['moves'].sort(key=lambda x: (x['name'] == D, x['name']))
    if fin != D:
        if os.path.islink(ptr):
            cur = os.readlink(ptr)
            p['pointer'] = None if cur == fin else ('replace', cur, fin)
        elif os.path.isdir(ptr):
            p['pointer'] = ('create when the real folder leaves', D, fin)
        elif os.path.lexists(ptr):
            p['refuse'].append('%s is a file: the pointer never replaces a file (R3)' % D)
        else:
            p['pointer'] = ('create', '-', fin)
    return p


def final_days(days, do, job='-'):
    """R1 to R4 on each day in turn (do False: the plan only); the first refusal or failed check stops everything (FOR JUDGE)"""
    import stat
    root = L(L0B); old = L(L0B_OLD); real = os.path.normpath(root) == os.path.normpath(L('${DATA_DRIVE}/volat_l0b'))
    for D in days:
        if not (len(D) == 8 and D.isdigit()):
            print('FINAL %s: not a day' % D); return 2
        p = final_plan(D)
        if p['final'] is None:
            what = ','.join(p['names']) or '-'
            print('FINAL %s: no sealed version, left as it is (%s)' % (D, what), flush=True)
            rs = log_rows(D)
            if do and not (rs and rs[-1]['change'] == 'LEFT_NO_SEAL' and rs[-1]['what'] == what):
                log_row(day=D, final='-', final_seal_sha16='-', change='LEFT_NO_SEAL', what=what, job=job)
            continue
        fin = p['final']; base = dict(day=D, final=fin, final_seal_sha16=p['seal'], job=job)
        print('FINAL %s: the final is %s (SEAL %s); %d to move; pointer %s' % (D, fin, p['seal'], len(p['moves']), ' '.join(p['pointer']) if p['pointer'] else 'unchanged'), flush=True)
        for mv in p['moves']:
            print('  MOVE %s -> %s/%s (%s)%s' % (mv['name'], M(old), mv['new'], 'sealed: its top folder write bit for the one rename, then the seal check' if mv['sealed'] else 'not sealed',
                  ('; its root _r2roots/%s -> %s/_r2roots/%s' % (mv['name'], M(old), mv['name'])) if mv['root'] else ''), flush=True)
        for x in p['refuse']:
            print('  REFUSED ' + x, flush=True)
        if not do:
            continue
        if p['refuse']:
            log_row(change='STOP', what='; '.join(p['refuse'])[:900], **base)
            print('FOR JUDGE: FINAL %s refused before any move: %s' % (D, '; '.join(p['refuse'])), flush=True)
            return 12 if any('exists already' in x for x in p['refuse']) else 13
        ok, line = seal_check(D, os.path.join(root, fin), 'final_%s' % job)
        if not ok:
            log_row(change='STOP', what='the seal check of the final: ' + line[:500], **base)
            print('FOR JUDGE: FINAL %s: the final %s fails its seal check: %s' % (D, fin, line), flush=True); return 11
        os.makedirs(old + '/_r2roots', exist_ok=True); n_mv = 0
        if p['pointer'] and p['pointer'][0] in ('create', 'replace'):
            ptr = os.path.join(root, D)
            if os.path.lexists(ptr) and not os.path.islink(ptr):
                log_row(change='STOP', what='%s is not a link: the pointer never replaces it (R3)' % D, **base)
                print('FOR JUDGE: FINAL %s: %s is not a link, not replaced (R3)' % (D, M(ptr)), flush=True); return 13
            tmp = os.path.join(root, '%s.pointer_tmp_%d' % (D, os.getpid())); os.symlink(fin, tmp); os.replace(tmp, ptr)
            log_row(change='POINTER_SET' if p['pointer'][0] == 'create' else 'POINTER_REPLACED', what=D, **dict(base, **{'from': p['pointer'][1], 'to': fin}))
        for mv in p['moves']:
            src = os.path.join(root, mv['name']); dst = os.path.join(old, mv['new']); tmp = None
            if mv['name'] == D:
                tmp = os.path.join(root, '%s.pointer_tmp_%d' % (D, os.getpid())); os.symlink(fin, tmp)
            m0 = os.stat(src).st_mode
            try:
                if mv['sealed']:
                    os.chmod(src, m0 | stat.S_IWUSR)
                os.rename(src, dst)
            except OSError as e:
                if mv['sealed'] and os.path.isdir(src):
                    os.chmod(src, m0)
                log_row(change='STOP', what=mv['name'], mode_before=oct(m0 & 0o7777), seal_check='the rename failed: %s' % e, **dict(base, **{'from': M(src), 'to': M(dst)}))
                print('FOR JUDGE: FINAL %s: the rename of %s failed: %s' % (D, mv['name'], e), flush=True); return 14
            if mv['sealed']:
                os.chmod(dst, m0)
            m1 = os.stat(dst).st_mode
            if tmp:
                os.replace(tmp, os.path.join(root, D))
                log_row(change='POINTER_SET', what=D, **dict(base, **{'from': 'the real folder %s (moved)' % D, 'to': fin}))
            sc = '-'; ok = True
            if mv['sealed']:
                ok, sc = seal_check(D, dst, 'moved_%s' % job)
            log_row(change='MOVED', what=mv['name'], mode_before=oct(m0 & 0o7777), mode_after=oct(m1 & 0o7777), seal_check=sc[:300], **dict(base, **{'from': M(src), 'to': M(dst)}))
            n_mv += 1
            if not ok or (m1 & 0o7777) != (m0 & 0o7777):
                log_row(change='STOP', what='after the move of %s: %s; mode %s then %s' % (mv['name'], sc[:400], oct(m0 & 0o7777), oct(m1 & 0o7777)), **base)
                print('FOR JUDGE: FINAL %s: %s moved to %s, but its seal check or mode fails: %s; mode %s then %s' % (D, mv['name'], M(dst), sc, oct(m0 & 0o7777), oct(m1 & 0o7777)), flush=True); return 11
            if mv['root']:
                rd = os.path.join(old, '_r2roots', mv['name']); os.rename(mv['root'], rd)
                log_row(change='ROOT_MOVED', what='_r2roots/' + mv['name'], **dict(base, **{'from': M(mv['root']), 'to': M(rd)}))
        left = day_names(D); want = sorted([fin] + ([D] if fin != D else []))
        good = sorted(left) == want and (fin == D or os.readlink(os.path.join(root, D)) == fin)
        print('FINAL %s %s: volat_l0b holds %s' % (D, 'OK' if good else 'NOT AS PLANNED', ', '.join(left)), flush=True)
        if real:
            hb('FINAL %s %s: the final %s (SEAL %s); %d folders moved to volat_l0b_old; %s (job %s)' % (D, 'OK' if good else 'NOT AS PLANNED', fin, p['seal'], n_mv,
               ('pointer %s -> %s' % (D, fin)) if fin != D else 'no pointer (version 1 is final)', job))
        if not good:
            return 15
    return 0


def opt(a, k, n=None):
    return a[a.index(k) + 1] if k in a else n


def main33():
    a = sys.argv[1:]
    global EDITIONS, PACKS_ROOT, FROM_TAG                             # edition 26 (1) and (3), 27 (5): set here, passed on to every process
    if '--from' in a:
        FROM_TAG = opt(a, '--from'); os.environ['DB2_FROM'] = FROM_TAG
    if '--editions' in a:
        EDITIONS = REG + '/' + os.path.basename(opt(a, '--editions')); os.environ['DB2_EDITIONS'] = os.path.basename(EDITIONS)
        if not os.path.exists(L(EDITIONS)):
            print('no register %s' % EDITIONS); return 2
    if '--packs-root' in a and a[0] != 'pack':
        PACKS_ROOT = opt(a, '--packs-root'); os.environ['DB2_PACKS_ROOT'] = PACKS_ROOT
        if not os.path.isdir(L(PACKS_ROOT)):
            print('no packs root %s' % PACKS_ROOT); return 2
    if len(a) >= 2 and a[0] == 'final':                                 # edition 32 (12)
        return final_days(a[1].split(','), '--print' not in a, opt(a, '--job', '-'))
    if len(a) >= 2 and a[0] in ('r2day', 'pool') and not opt(a, '--test'):   # edition 32 (R1): a version tag only
        why = tag_refusal(a[1].split(','), opt(a, '--tag', 'r2'))
        if why:
            print(why); return 2
    if len(a) >= 2 and a[0] == 'pool':                                  # edition 25
        return file_pool(a[1].split(','), opt(a, '--tag', 'r2'), '--print' not in a, opt(a, '--test'), [x for x in (opt(a, '--only', '') or '').split(',') if x],
                         '--as-built' in a, int(opt(a, '--budget', str(POOL_BUDGET))), int(opt(a, '--maxpar', str(POOL_MAXPAR))), int(opt(a, '--heavy', str(POOL_HEAVY_MAX))),
                         float(opt(a, '--cores', str(POOL_CORES))), opt(a, '--here'))
    if len(a) >= 6 and a[0] == 'poolrun':
        return poolrun(a[1], int(a[2]), int(a[3]), int(a[4]), a[5:])
    if len(a) == 3 and a[0] == 'closeday':
        return closeday(a[1], a[2])
    if len(a) >= 5 and a[0] == 'pack':
        return pack(a[1], a[2], int(a[3]), a[4], opt(a, '--packs-root'))
    if len(a) >= 4 and a[0] == 'run':
        return run15(a[1], a[2], a[3], opt(a, '--root'), opt(a, '--drivers'), opt(a, '--wtag', ''), opt(a, '--force'))
    if len(a) >= 8 and a[0] == 'r2run':
        return r2run(a[1], a[2], a[3], int(a[4]), int(a[5]), a[6], a[7], opt(a, '--test'))
    if len(a) >= 2 and a[0] == 'r2day':
        rr = file_r2(a[1], opt(a, '--tag', 'r2'), '--print' not in a, opt(a, '--test'), int(opt(a, '--maxpar', str(DAY_MAXPAR))), int(opt(a, '--budget', str(DAY_BUDGET))),
                       [x for x in (opt(a, '--only', '') or '').split(',') if x])
        if rr == 0 and '--extcheck' in a and '--print' not in a and not opt(a, '--test'):
            return file_extcheck(a[1], L0B + '/%s_%s/SEAL_%s.tsv' % (a[1], opt(a, '--tag', 'r2'), a[1]), opt(a, '--tag', 'r2'))
        return rr
    if len(a) >= 6 and a[0] == 'batch':
        return batch(a[1], a[2], a[3], int(a[4]), int(a[5]), opt(a, '--root'), opt(a, '--drivers'), opt(a, '--packs-root'), opt(a, '--wtag', ''))
    if len(a) == 3 and a[0] == 'compare':
        return compare(a[1], L(a[2]))
    if len(a) == 3 and a[0] == 'twice':
        return twice(a[1], a[2].split(','))
    if len(a) >= 4 and a[0] == 'daysrun':
        return daysrun(a[1], int(a[2]), int(a[3]), a[4:])
    if len(a) >= 2 and a[0] == 'daysjob':
        return file_days14(a[1].split(','), '--print' not in a, [x for x in [opt(a, '--after-file')] if x], int(opt(a, '--maxpar', str(DAY_MAXPAR))),
                           int(opt(a, '--budget', str(DAY_BUDGET))), opt(a, '--test'), opt(a, '--test-day'), [x for x in (opt(a, '--test-only', '') or '').split(',') if x])
    if len(a) >= 6 and a[0] == 'dayrun':
        return dayrun15(a[1], a[2], a[3], int(a[4]), int(a[5]), opt(a, '--test'))
    if len(a) >= 2 and a[0] == 'days':
        return days7(a[1].split(','), int(opt(a, '--chains', '2')), opt(a, '--after-file'), '--print' not in a)
    if a and len(a[0]) == 8 and a[0].isdigit() and '--scratch' not in a:
        r = plan7(a[0], '--print' not in a, opt(a, '--test'), [x for x in [opt(a, '--after-file')] if x], extra_members=[x for x in (opt(a, '--with', '') or '').split(',') if x], only=[x for x in (opt(a, '--only', '') or '').split(',') if x])
        if isinstance(r, int):
            return r
        rr = write_jobs(*r)
        if rr == 0 and '--extcheck' in a and '--print' not in a and not opt(a, '--test'):
            return file_extcheck(a[0], L0B + '/%s/SEAL_%s.tsv' % (a[0], a[0]), 'day')
        return rr
    if a and len(a[0]) == 8 and a[0].isdigit():
        r = plan(a[0], '--print' not in a, opt(a, '--scratch'))
        return r if isinstance(r, int) else write_jobs(*r)
    print(__doc__); return 2


# ======================= edition 36 (pe, ig, et): DB2 for the JUDGE, 6 Oct 2026 (DB2_TONIGHT.md; FOR DB2 20:08:44Z to 21:01:05Z) =======================
import ast, fcntl
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import edition_loader_v1 as EL
LOADER_SHA16 = '175ef84d1e97c41a'
if sha16(EL.__file__) != LOADER_SHA16:
    print('STOP edition_loader_v1.py %s is not %s' % (sha16(EL.__file__), LOADER_SHA16)); raise SystemExit(8)
PE = os.environ.get('DB2_PE') or REG + '/PRODUCER_EDITIONS.tsv'                         # (pe) the one list of the newest editions
PE_INSTALL_COLS = ['install_no', 'installed_utc', 'install_kind', 'pass_record', 'arch_doc', 'arch_sha16', 'installer_sha16']
PE_REG_COLS = ['producer', 'edition', 'edition_sha16', 'settings', 'settings_sha16', 'driver_20jul', 'driver_20jul_sha16', 'job_20jul', 'driver',
               'driver_sha16', 'driver_change', 'packs_style', 'argv', 'job_links', 'mem_mb', 'mem_source', 'minutes_20jul', 'seconds_20jul',
               'sha16_checks_20jul', 'note', 'kind', 'needs', 'env', 'patch', 'status', 't5_by_day', 'cores', 'cores_source', 'card', 'card_sha16',
               'e1_state', 'e1_waits']
PE_COLS = PE_INSTALL_COLS + PE_REG_COLS
PASS_RE = re.compile(r'^INSTALL PASS (\S+) (\S+) ([0-9a-f]{16}) (T1 PASS T2 PASS T3 PASS T4 PASS T5 PASS|CLOCK FAST PATH PASS|IMPORT FAST PATH PASS) jobs ([0-9]+(?:,[0-9]+)*)$')
PROD_RE = re.compile(r'^prod_(.+)_v(\d+)\.py$')
LOADER = 'edition_loader_v1'
DC_TOOL = 'day_complete_v21.py'                                                          # (5) HCK2's day check, called after each seal
DC_TOOLS = ('day_complete_y52_v2.py', 'day_complete_y52_v1.py', 'day_complete_v28.py', 'day_complete_v26.py', 'day_complete_v25.py', 'day_complete_v24.py', 'day_complete_v23.py', 'day_complete_v22.py', 'day_complete_v21.py')   # edition 47 (C): v28 first; edition 45: v26 first (FOR E1R in FOR HCK2 06:41:09Z)   # PATCH 5 (LAYERS): day_complete_y52_v2 first (the 20 Jul check fix: 15459, 15464; LAB4 PASS)
GUARD = os.environ.get('DB2_GUARD') or 'stop'                                          # (ig) stop (default) or record (the JUDGE's ruling)
LV5_FILL = '${DATA_DRIVE}/judge_scratch/work_LV5/fill'                                 # FOR DB2 20:22:31Z: the 6 to 19 Jul window


def TPFX():
    """a heartbeat line of a test list says so"""
    return ('TEST (DB2_PE %s, not the real list) ' % PE) if os.environ.get('DB2_PE') else ''


def envd(k, d):
    return os.environ.get(k) or d


def code_dir():
    return envd('DB2_CODE_DIR', CODE)


def cards_dir():
    return envd('DB2_CARDS_DIR', REG)


def arch_dir():
    return envd('DB2_ARCH_DIR', REG)


def built_dir():
    return envd('DB2_BUILT_DIR', REG)


def status_dir():
    return envd('DB2_STATUS_DIR', WORK + '/editions')


def views_dir():
    return envd('DB2_VIEWS', WORK + '/editions/views')


def e1r_hb():
    return envd('DB2_E1R_HB', os.environ['L0_BOARDS'] + '/E1R.txt')


def pe_rows():
    """(pe) the list's rows, read by the loader (the one resolution)"""
    return EL.rows(L(PE)) if os.path.exists(L(PE)) else []


def pe_newest():
    """(pe) {producer: its newest row}: the loader's newest(), the same resolution every producer import goes through"""
    return {P: {k: _l0m(v) for k, v in r.items()} for P, r in (EL.newest(L(PE)) if os.path.exists(L(PE)) else {}).items()}


def view_text():
    """(pe) the view: the newest row of every producer, the register's columns; the register every step of the build reads"""
    rows = sorted(pe_newest().values(), key=lambda r: int(r['install_no']))
    head = '# VIEW of %s %s made by day_build_v58 (edition 36 (pe)): the newest row of every producer (%d), never edited, made again on every run\n' % (
        PE, sha16(L(PE)) if os.path.exists(L(PE)) else 'none', len(rows))
    return head + '\t'.join(PE_COLS) + '\n' + ''.join('\t'.join(r.get(c, '-') for c in PE_COLS) + '\n' for r in rows)


def pe_view():
    """(pe) EDITIONS = the view of PRODUCER_EDITIONS; inside a job the view named at filing must still be the newest rows, else STOP 14"""
    global EDITIONS
    t = view_text().encode(); h = hashlib.sha256(t).hexdigest()[:16]
    if EDITIONS:
        if not os.path.exists(L(EDITIONS)) or open(L(EDITIONS), 'rb').read() != t:
            print('STOP PRODUCER_EDITIONS CHANGED: the view %s named when the job was filed is not the newest rows of %s now (view %s): file the build again' % (
                EDITIONS, PE, h), flush=True)
            raise SystemExit(14)
        return EDITIONS
    p = views_dir() + '/L0B_EDITIONS_VIEW_%s.tsv' % h
    if os.path.exists(L(p)):
        if open(L(p), 'rb').read() != t:
            print('STOP the view %s exists with other bytes' % p, flush=True); raise SystemExit(14)
    else:
        os.makedirs(L(views_dir()), exist_ok=True)
        with open(L(p), 'xb') as f:
            f.write(t)
    EDITIONS = p; os.environ['DB2_EDITIONS'] = p
    return p


def edition_no(e):
    m = re.search(r'^(.*)_v(\d+)\.py$', e or '')
    return (m.group(1), int(m.group(2))) if m else (e, 0)


def card_pass(card, P, e, s):
    """the INSTALL PASS line of the card (verbatim, the standard form of FOR DB2 21:01:05Z (2)) for P's code file and sha16: its job ids"""
    jobs = None
    for line in open(card, errors='replace'):
        m = PASS_RE.match(line.strip())
        if m and m.group(1) == P and m.group(2) == e and m.group(3) == s:
            jobs = m.group(5).split(',')
    return jobs


def job_status(j):
    """the runner's .status of job j: 'exit=<n>' of its one status file, or why not"""
    fs = glob.glob(L(RUNNER) + '/Q_*/logs/%s_*.status' % j)
    if len(fs) != 1:
        return 'no single status file (%d)' % len(fs)
    d = dict(l.rstrip('\n').split('=', 1) for l in open(fs[0]) if '=' in l)
    return 'exit=%s' % d.get('exit', '?')


def arch_check(P, s):
    """the producer's architecture document (ARC: registers/ARCH_<P>_V<n>.md, the highest n): its section 0 must name the edition sha16;
    none landed yet: NOT_LANDED (the rebuild does not wait for the documents, 20:19:40Z); landed and not naming it: refused (None)"""
    ds = [(int(re.search(r'_V(\d+)\.md$', p).group(1)), p) for p in glob.glob(L(arch_dir()) + '/ARCH_%s_V*.md' % P) if re.search(r'_V(\d+)\.md$', p)]
    if not ds:
        return ('NOT_LANDED', '-')
    p = max(ds)[1]; sec0 = []
    for line in open(p, errors='replace'):
        if re.match(r'^#{1,4}\s*(section\s*|part\s*)?1\b', line, re.I):
            break
        sec0.append(line)
    return (os.path.basename(p), sha16(p)) if s in ''.join(sec0) else None


def row_check(r):
    """every sha16 of a row: code, settings, driver, card; [] when all hold"""
    bad = []
    for what, f, s in (('code', code_dir() + '/' + r.get('edition', '-'), r.get('edition_sha16')), ('settings', REG + '/' + r.get('settings', '-'), r.get('settings_sha16')),
                       ('driver', r.get('driver', '-'), r.get('driver_sha16')), ('card', cards_dir() + '/' + r.get('card', '-'), r.get('card_sha16'))):
        if os.path.basename(f) in ('-', '') or f in ('-', ''):
            if what in ('code', 'driver'):
                bad.append('%s: the row names none' % what)
            continue
        if not os.path.exists(L(f)):
            bad.append('%s: no file %s' % (what, f))
        elif sha16(L(f)) != s:
            bad.append('%s: %s is %s, the row %s' % (what, f, sha16(L(f)), s))
    return bad


def clean(v):
    return (v if v not in (None, '') else '-').replace('\t', ' ').replace('\n', ' ')


def append_pe(rows, kind, record):
    """THE ONLY WRITER of PRODUCER_EDITIONS: rows only added (O_APPEND, under a lock), the header written once when the file is new"""
    p = L(PE); new = not os.path.exists(p); me = sha16(os.path.abspath(__file__)); out = []
    fd = os.open(p, os.O_WRONLY | os.O_APPEND | ((os.O_CREAT | os.O_EXCL) if new else 0), 0o644)
    with os.fdopen(fd, 'a') as f:
        fcntl.flock(f.fileno(), fcntl.LOCK_EX)
        n = len(pe_rows()) if not new else 0
        if new:
            f.write('# PRODUCER_EDITIONS (PAPER F258): one row per passed edition, rows only added; the newest row of a producer is its edition in force. '
                    'Written ONLY by code/day_build_v58.py --install and --install-seed (the owner and the JUDGE, 6 Oct 2026 20:19:40Z and 21:01:05Z).\n')
            f.write('\t'.join(PE_COLS) + '\n')
        for r, rec, arch in rows:
            n += 1
            x = dict(r); x.update(install_no=str(n), installed_utc=datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'),
                                  install_kind=kind, pass_record=rec, arch_doc=arch[0], arch_sha16=arch[1], installer_sha16=me)
            f.write('\t'.join(clean(x.get(c)) for c in PE_COLS) + '\n'); out.append((x['producer'], n))
        f.flush(); fcntl.flock(f.fileno(), fcntl.LOCK_UN)
    return out


def same_row(a, b):
    return a is not None and all((a.get(c) or '-') == (b.get(c) or '-') for c in PE_REG_COLS if c not in ('e1_state', 'e1_waits', 'note', 'mem_source', 'cores_source'))


def install(P, rowfile):
    """--install <P> --row <tsv>: the checks of FOR DB2 20:19:40Z and 21:01:05Z (2), then one row added; any fault REFUSES (rc 3)"""
    rs = [r for r in table(rowfile) if r.get('producer') == P]
    if len(rs) != 1:
        print('REFUSED %s: %d rows of it in %s (one needed)' % (P, len(rs), rowfile)); return 3
    r = rs[0]; bad = ['a column the list has not: %s' % c for c in r if c not in PE_REG_COLS] + row_check(r)
    jobs = None
    if (r.get('card') or '-') in ('-', ''):
        bad.append('no card')
    elif os.path.exists(L(cards_dir() + '/' + r['card'])):
        jobs = card_pass(L(cards_dir() + '/' + r['card']), P, r.get('edition'), r.get('edition_sha16'))
        if not jobs:
            bad.append('no line "INSTALL PASS %s %s %s T1 PASS T2 PASS T3 PASS T4 PASS T5 PASS (or CLOCK FAST PATH PASS) jobs <ids>" in %s' % (P, r.get('edition'), r.get('edition_sha16'), r['card']))
    for j in jobs or []:
        st = job_status(j)
        if st != 'exit=0':
            bad.append('job %s: %s' % (j, st))
    arch = arch_check(P, r.get('edition_sha16', ''))
    if arch is None:
        bad.append('the architecture document of %s does not name %s in its section 0' % (P, r.get('edition_sha16')))
    cur = pe_newest().get(P)
    if same_row(cur, r):
        bad.append('already in force (row %s)' % cur['install_no'])
    elif cur and edition_no(cur['edition'])[0] == edition_no(r['edition'])[0] and edition_no(r['edition'])[1] < edition_no(cur['edition'])[1]:
        bad.append('%s is older than the edition in force %s' % (r['edition'], cur['edition']))
    if bad:
        for b in bad:
            print('REFUSED %s: %s' % (P, b))
        hb(TPFX() + 'DB2 v36 --install %s REFUSED: %s' % (P, '; '.join(bad)[:900])); return 3
    rec = 'INSTALL PASS %s %s %s jobs %s; card %s %s' % (P, r['edition'], r['edition_sha16'], ','.join(jobs), r['card'], r['card_sha16'])
    got = append_pe([(r, rec, arch)], 'INSTALL', rec)
    print('INSTALLED %s: row %d of %s (%s); %s' % (P, got[0][1], PE, sha16(L(PE)), rec))
    hb(TPFX() + 'DB2 v36 --install %s: row %d of %s, PRODUCER_EDITIONS %s (%s)' % (P, got[0][1], PE, sha16(L(PE)), rec))
    status_table('--install %s' % P)
    return 0


def install_seed(regfile):
    """--install-seed <E1R register>: only the register named (file and sha16) in E1R's newest 'E1R REGISTER READY' line; READY rows only,
    every sha16 checked again; a row equal to the one in force is not added again; any fault REFUSES the whole seed (rc 3)"""
    ready = [l.rstrip('\n') for l in open(L(e1r_hb()), errors='replace') if 'E1R REGISTER READY' in l]
    b = os.path.basename(regfile); s = sha16(L(regfile)) if os.path.exists(L(regfile)) else 'none'
    if not ready:
        print('REFUSED the seed: no "E1R REGISTER READY" line in %s' % e1r_hb()); return 3
    if b not in ready[-1] or s not in ready[-1]:
        print('REFUSED the seed: %s %s is not the register of E1R\'s newest READY line: %s' % (b, s, ready[-1][:400])); return 3
    rows = table(regfile); ok = [r for r in rows if (r.get('e1_state') or '').strip() == 'READY']
    left = ['%s %s' % (r.get('producer'), r.get('e1_state')) for r in rows if r not in ok]
    bad = ['%s: %s' % (r['producer'], x) for r in ok for x in row_check(r)]
    bad += ['%s: a column the list has not: %s' % (r['producer'], c) for r in ok[:1] for c in r if c not in PE_REG_COLS]
    archs = {}
    for r in ok:
        archs[r['producer']] = arch_check(r['producer'], r.get('edition_sha16', ''))
        if archs[r['producer']] is None:
            bad.append('%s: its architecture document does not name %s in its section 0' % (r['producer'], r.get('edition_sha16')))
    if bad:
        for x in bad:
            print('REFUSED the seed: %s' % x)
        hb(TPFX() + 'DB2 v36 --install-seed %s %s REFUSED: %s' % (b, s, '; '.join(bad)[:900])); return 3
    cur = pe_newest(); add = [r for r in ok if not same_row(cur.get(r['producer']), r)]
    rec = 'SEED %s %s READY (E1R: %s)' % (b, s, ready[-1][:30])
    got = append_pe([(r, rec, archs[r['producer']]) for r in add], 'SEED', rec)
    print('SEEDED %d rows from %s %s (%d READY, %d already in force, not READY: %s); PRODUCER_EDITIONS %s %s' % (
        len(got), b, s, len(ok), len(ok) - len(add), ', '.join(left) or 'none', PE, sha16(L(PE)) if os.path.exists(L(PE)) else 'none'))
    hb(TPFX() + 'DB2 v36 --install-seed %s %s: %d rows added (%d READY; not READY: %s); PRODUCER_EDITIONS %s' % (
        b, s, len(got), len(ok), ', '.join(left) or 'none', sha16(L(PE)) if os.path.exists(L(PE)) else 'none'))
    status_table('--install-seed %s' % b)
    return 0


def orphans():
    """(pe) a passed edition with no row: a card's INSTALL PASS line of a producer that has a row (the day build's members; layer 1 and 2
    files never stop a day build, FOR DB2 21:36:16Z (b)) for an edition NEWER than its newest row, whose code file is in code/ with that sha16"""
    have = {(r['producer'], r['edition'], r['edition_sha16']) for r in pe_rows()}; out = []; nw = pe_newest()   # FOR DB2 21:36:16Z (b): the members only
    for c in sorted(glob.glob(L(cards_dir()) + '/CARD_*.md')):
        for line in open(c, errors='replace'):
            m = PASS_RE.match(line.strip())
            if not m:
                continue
            P, e, s = m.group(1), m.group(2), m.group(3); f = L(code_dir()) + '/' + e
            if P not in nw or edition_no(e)[0] != edition_no(nw[P]['edition'])[0] or edition_no(e)[1] <= edition_no(nw[P]['edition'])[1]:
                continue                                                                 # a producer of no row (layer 1, 2), or not newer
            if os.path.exists(f) and sha16(f) == s and (P, e, s) not in have:
                out.append('PASSED EDITION WITH NO ROW: %s %s %s (%s): install it (day_build_v58 --install %s --row <its row>) or the build stays stopped' % (P, e, s, os.path.basename(c), P))
    return sorted(set(out))


_AST = {}


def scan(f):
    """(ig) the imports of one python file: static names, named dynamic loads, loader calls, and dynamic loads it cannot name"""
    if f in _AST:
        return _AST[f]
    try:
        tree = ast.parse(open(f, errors='replace').read(), filename=f)
    except SyntaxError as e:
        _AST[f] = ([], [], [], ['SYNTAX %s line %s' % (os.path.basename(f), e.lineno)]); return _AST[f]
    st, dyn, ld, unn = [], [], [], []
    alias = {LOADER}; fn = set()
    for n in ast.walk(tree):
        if isinstance(n, ast.Import):
            for a in n.names:
                st.append(a.name)
                if a.name == LOADER and a.asname:
                    alias.add(a.asname)
        elif isinstance(n, ast.ImportFrom) and n.level == 0 and n.module:
            st.append(n.module)
            if n.module == LOADER:
                fn.update(a.asname or a.name for a in n.names)
            for a in n.names:
                st.append(a.name)                                   # 'from pkg import prod_X_vN' (a name that is a file is resolved)
    for n in ast.walk(tree):
        if not isinstance(n, ast.Call):
            continue
        name = ast.unparse(n.func) if hasattr(ast, 'unparse') else ''
        if (isinstance(n.func, ast.Attribute) and isinstance(n.func.value, ast.Name) and n.func.value.id in alias and n.func.attr in ('load', 'path', 'resolve')) or \
           (isinstance(n.func, ast.Name) and n.func.id in fn):
            a0 = n.args[0] if n.args else None
            ld.append(a0.value if isinstance(a0, ast.Constant) and isinstance(a0.value, str) else None)
            continue
        if name.split('.')[-1] in ('import_module', '__import__', 'spec_from_file_location', 'run_path', 'run_module', 'SourceFileLoader', 'load_source'):
            cs = [x.value for a in list(n.args) + [k.value for k in n.keywords] for x in ast.walk(a) if isinstance(x, ast.Constant) and isinstance(x.value, str)]
            allc = all(isinstance(a, ast.Constant) for a in list(n.args) + [k.value for k in n.keywords])
            dyn.append((name, [os.path.splitext(os.path.basename(c))[0] for c in cs if re.match(r'^[\w./-]+$', c)], allc, n.lineno))
    src = open(f, errors='replace').read().splitlines()                                  # edition 37 (N): the line's file patterns
    for k, d in enumerate(dyn):
        line = src[d[3] - 1] if 0 < d[3] <= len(src) else ''
        pats = [x for x in re.findall(r"'([^']*)'|\"([^\"]*)\"", line) for x in x if x and ('.py' in x or '_v*' in x or '_v%' in x)]
        dyn[k] = d + (pats,)
    _AST[f] = (st, dyn, ld, unn)
    return _AST[f]


def ruled_pins():
    """edition 39 (P): {(importer file, importer sha16, pinned file, pinned sha16)} of registers/GUARD_PINS_RULED_V1.tsv (DB2_PINS for a test);
    the file absent = no exceptions. Edition 41 (T): registers/GUARD_PINS_RULED_V2.tsv when it is there (else V1); a row whose column 'line'
    is a number is a RULED DYNAMIC LOAD: that line of the importer (by name and sha16) loads the pinned file (by name and sha16)"""
    global RDYN
    p = os.environ.get('DB2_PINS') or next((REG + '/GUARD_PINS_RULED_V%d.tsv' % k for k in (2, 1) if os.path.exists(L(REG + '/GUARD_PINS_RULED_V%d.tsv' % k))), REG + '/GUARD_PINS_RULED_V1.tsv')
    RDYN = {}
    if not os.path.exists(L(p)):
        return set()
    rows = table(p)
    for r in rows:
        if (r.get('line') or '-').strip().isdigit():
            RDYN.setdefault((r['importer_file'], r['importer_sha16'], int(r['line'])), []).append((r['pinned_file'], r['pinned_sha16']))
    return {(r['importer_file'], r['importer_sha16'], r['pinned_file'], r['pinned_sha16']) for r in rows}


PINS = None
RDYN = None                                                                              # edition 41 (T): the ruled dynamic loads


def known_producers(nw):
    """the names that are producers: every row of the list and every card registers/CARD_<X>_V<n>.md"""
    return set(nw) | {m.group(1) for m in (re.match(r'^CARD_(.+)_V\d+\.md$', os.path.basename(p)) for p in glob.glob(L(cards_dir()) + '/CARD_*_V*.md')) if m}


def closure(P, ed, nw, known, drv=None):
    """(ig) THE IMPORT GUARD of member P: the driver, the row's code file and every file they import (static, a named dynamic load, the
    loader), recursively. Allowed: the row's own files; a producer file that is that producer's NEWEST row (file and sha16); a lower edition
    of the same producer imported by an allowed edition of it, or by the member whose row's edition is of that producer (OWN_CHAIN, FOR DB2
    21:01:05Z (3)). A STOP: any other producer file, a producer with no row, a code file whose sha16 is not its row's, a dynamic load whose
    target cannot be named. Returns (stops, records [(role, file, sha16, producer, note)], allowed {realpath: sha16})."""
    drv = L(drv or ed['driver']); stops, recs, allowed = [], [], {}
    e = (ed.get('edition') or '-').strip(); root_fam = None; todo = []; seen = set()
    if not os.path.exists(drv):
        return (['STOP %s: no driver %s' % (P, drv)], recs, allowed)
    recs.append(('DRIVER', drv, sha16(drv), P, 'the row\'s driver')); todo.append((drv, None))
    if e not in ('-', ''):
        cf = L(CODE) + '/' + e
        if not os.path.exists(cf) or sha16(cf) != ed['edition_sha16']:
            stops.append('STOP %s: the row\'s code file %s is %s, the row %s' % (P, cf, sha16(cf) if os.path.exists(cf) else 'missing', ed['edition_sha16']))
        else:
            m = PROD_RE.match(e); root_fam = (m.group(1), int(m.group(2))) if m else None
            recs.append(('CODE', cf, ed['edition_sha16'], P, 'the row\'s code file')); allowed[os.path.realpath(cf)] = ed['edition_sha16']; todo.append((cf, root_fam))
    dirs = [L(CODE), os.path.dirname(drv)]

    def res(name, here):
        top = name.split('.')[0]
        for d in [os.path.dirname(here)] + dirs:
            f = os.path.join(d, top + '.py')
            if os.path.exists(f):
                return f
        return None

    def classify(f, parent, here, how):
        b = os.path.basename(f); m = PROD_RE.match(b); rp = os.path.realpath(f)
        if not (m and m.group(1) in known):
            if rp not in seen:
                recs.append(('HELPER', f, sha16(f), '-', '%s from %s' % (how, os.path.basename(here)))); todo.append((f, None))
            return
        X, k = m.group(1), int(m.group(2)); s = sha16(f); r = nw.get(X); role = None
        if rp in allowed and allowed[rp] == s:
            return
        if r is not None and b == r['edition'] and s == r['edition_sha16']:
            role = 'IMPORT_NEWEST'
        elif (parent and parent[0] == X and k < parent[1]) or (root_fam and root_fam[0] == X and k < root_fam[1]):
            role = 'OWN_CHAIN'
        global PINS
        if PINS is None:
            PINS = ruled_pins()
        if role is None and (os.path.basename(here), sha16(here), b, s) in PINS:
            role = 'PINNED_RULED'                                                        # edition 39 (P): a ruled pin, by name and sha16
        if role is None and GUARD == 'record':
            role = 'PINNED_OLD'                                                          # DB2_GUARD=record: written, not stopped
        if role is None:
            stops.append('STOP %s: %s imports %s %s (%s) of producer %s; in force: %s' % (P, os.path.basename(here), b, s, how, X,
                         ('%s %s (row %s)' % (r['edition'], r['edition_sha16'], r['install_no'])) if r else 'NO ROW'))
            return
        recs.append((role, f, s, X, '%s from %s' % (how, os.path.basename(here)))); allowed[rp] = s; todo.append((f, (X, k)))

    while todo:
        f, fam = todo.pop(0); rp = os.path.realpath(f)
        if rp in seen:
            continue
        seen.add(rp); st, dyn, ld, unn = scan(f)
        if os.path.basename(f) == LOADER + '.py':                                       # edition 38 (a): the loader is a known resolver
            if sha16(f) != LOADER_SHA16:
                stops.append('STOP %s: %s is %s, not the loader %s' % (P, f, sha16(f), LOADER_SHA16)); continue
            recs.append(('LOADER_FILE', f, LOADER_SHA16, '-', 'the one resolver: its resolution line is not an unnamed dynamic load')); dyn = []
        stops += ['STOP %s: %s' % (P, u) for u in unn]
        for name in st:
            g = res(name, f)
            if g and os.path.realpath(g) != rp:
                classify(g, fam, f, 'import')
        for name, cands, allc, ln, pats in dyn:
            gs = [g for g in (res(c, f) for c in cands) if g]
            gs += [L(x) for x in pats if os.path.isabs(x) and x.endswith('.py') and os.path.exists(L(x)) and L(x) not in gs]   # edition 37 (N): a constant full path
            av = [x for x in (ed.get('argv') or '').split() if x.endswith('.py')] if rp == os.path.realpath(drv) else []
            if not gs and not allc and av:                                               # edition 37 (N): named by the row's argv
                if ('ARGV', rp) not in seen:
                    seen.add(('ARGV', rp)); toks = (ed.get('argv') or '').split()
                    for x in av:
                        g = L(x) if os.path.isabs(x) else next((y for y in (L(CODE) + '/' + x, os.path.dirname(drv) + '/' + x) if os.path.exists(y)), x); i = toks.index(x)
                        want = toks[i + 1] if i + 1 < len(toks) and re.fullmatch(r'[0-9a-f]{16}', toks[i + 1]) else None
                        if not os.path.exists(g) or (want and sha16(g) != want):
                            stops.append('STOP %s: the row\'s argv names %s (%s), not that file' % (P, x, want)); continue
                        classify(g, fam, f, '%s line %d, named by the row\'s argv' % (name, ln))
                continue
            if not gs and not allc and pats and not any(os.path.basename(x).startswith('prod_') for x in pats):
                recs.append(('NONPRODUCER_LOAD', f, sha16(f), '-', '%s line %d loads %s (no producer file; the runtime check stands)' % (name, ln, ', '.join(pats))))
                continue
            global PINS
            if PINS is None:
                PINS = ruled_pins()
            rdl = RDYN.get((os.path.basename(f), sha16(f), ln)) if not gs and not allc else None
            if rdl:                                                                      # edition 41 (T): a ruled dynamic load
                for b2, s2 in rdl:
                    g = res(b2[:-3] if b2.endswith('.py') else b2, f)
                    if not g or sha16(g) != s2:
                        stops.append('STOP %s: the ruled dynamic load %s line %d names %s %s, not the file there (%s)' % (P, os.path.basename(f), ln, b2, s2, sha16(g) if g else 'missing')); continue
                    classify(g, fam, f, '%s line %d, a ruled dynamic load' % (name, ln))
                continue
            if gs:
                for g in gs:
                    classify(g, fam, f, '%s line %d' % (name, ln))
            elif not allc and GUARD == 'record':
                recs.append(('UNNAMED_DYNAMIC', f, sha16(f), '?', '%s line %d: a dynamic load it cannot name (DB2_GUARD=record)' % (name, ln)))
            elif not allc:
                stops.append('STOP %s: a dynamic load it cannot name: %s in %s line %d' % (P, name, os.path.basename(f), ln))
        for X in ld:
            if X is None:
                recs.append(('LOADER', f, sha16(f), '?', 'a loader call with a computed name: resolved at run time by the same list'))
            elif X not in nw:
                stops.append('STOP %s: %s loads %s through the loader: NO ROW' % (P, os.path.basename(f), X))
            else:
                g = L(CODE) + '/' + nw[X]['edition']; recs.append(('LOADER', g, nw[X]['edition_sha16'], X, 'edition_loader_v1 from %s' % os.path.basename(f)))
                if os.path.exists(g) and sha16(g) == nw[X]['edition_sha16']:
                    mX = PROD_RE.match(nw[X]['edition'])                                # edition 38 (b): the family as a static import gives it
                    allowed[os.path.realpath(g)] = nw[X]['edition_sha16']; todo.append((g, (mX.group(1), int(mX.group(2))) if mX else edition_no(nw[X]['edition'])))
                else:
                    stops.append('STOP %s: the loader target %s is not its row\'s sha16' % (P, g))
    return (stops, recs, allowed)


def runtime_guard(P, allowed, known):
    """(ig) after the member's driver: every producer module loaded in this process is one the guard allowed (file and sha16).
    Edition 43 (X): a loaded producer module that is its producer's NEWEST ROW (file and sha16: what a loader call with a computed name,
    recorded LOADER '?', resolves to through the same list) is allowed, with the files its own guard closure allows (its lower editions by
    OWN_CHAIN, its imports); a stop of that closure stops the member."""
    bad = []; nw = None; done = set(); grown = True; chains = {}
    while grown:                                                                         # edition 43 (X): the newest rows the loader resolved
        grown = False
        for name, m in list(sys.modules.items()):
            f = getattr(m, '__file__', None) or ''
            mm = PROD_RE.match(os.path.basename(f))
            if not (mm and mm.group(1) in known and os.path.exists(f)):
                continue
            rp = os.path.realpath(f); s = sha16(f)
            if allowed.get(rp) == s or rp in done:
                continue
            nw = pe_newest() if nw is None else nw; X = mm.group(1); r = nw.get(X)
            if r is not None and os.path.basename(f) == r['edition'] and s == r['edition_sha16']:
                done.add(rp); st, rc_, al = closure(X, r, nw, known, f)
                bad += ['%s (the closure of %s, loaded through the loader)' % (x, os.path.basename(f)) for x in st]
                allowed.update(al); allowed[rp] = s; grown = True
                print('RUNTIME LOADER %s: %s %s is the newest row of %s: allowed with its closure (%d files)' % (P, os.path.basename(f), s, X, len(rc_)), flush=True)
            elif r is not None and X not in chains:                                      # edition 44 (Z): a file of its own producer's in-force chain
                cf = L(CODE) + '/' + r['edition']
                chains[X] = closure(X, r, nw, known, cf)[2] if os.path.exists(cf) and sha16(cf) == r['edition_sha16'] else {}
                if chains[X].get(rp) == s:
                    done.add(rp); allowed[rp] = s; grown = True
                    print('RUNTIME CHAIN %s: %s %s is in the chain of %s in force (%s): allowed' % (P, os.path.basename(f), s, X, r['edition']), flush=True)
            elif r is not None and chains.get(X, {}).get(rp) == s:
                done.add(rp); allowed[rp] = s; grown = True
                print('RUNTIME CHAIN %s: %s %s is in the chain of %s in force (%s): allowed' % (P, os.path.basename(f), s, X, r['edition']), flush=True)
    for name, m in list(sys.modules.items()):
        f = getattr(m, '__file__', None) or ''
        mm = PROD_RE.match(os.path.basename(f))
        if mm and mm.group(1) in known and os.path.exists(f):
            rp = os.path.realpath(f)
            if allowed.get(rp) != sha16(f) and GUARD == 'record':
                print('PINNED_OLD RUNTIME %s: module %s from %s %s (DB2_GUARD=record: written, not stopped)' % (P, name, f, sha16(f)), flush=True)
            elif allowed.get(rp) != sha16(f):
                bad.append('STOP %s RUNTIME: module %s from %s %s was loaded and the guard did not allow it' % (P, name, f, sha16(f)))
    return bad


def preflight(members, eds, drvs=None):
    """(pe, ig) before any member runs: no passed edition without a row; every member's import closure allowed. Returns (stops, {P: recs})"""
    nw = pe_newest(); known = known_producers(nw); stops = orphans(); recs = {}
    for P in members:
        if P not in eds:
            stops.append('STOP %s: no row in %s' % (P, PE)); continue
        st, rc_, al = closure(P, eds[P], nw, known, (drvs or {}).get(P))
        stops += st; recs[P] = rc_
    return (sorted(set(stops), key=stops.index), recs)


BUILT_COLS = ['day', 'version', 'producer', 'role', 'file', 'sha16', 'of_producer', 'row', 'note']


def repair_record(P, D, J, force, eds):
    """edition 47 (R): after a member's rc 0 under --force outside its pool: the newest record of <D>_<tag> with P's rows from the row in
    force, as a new file L0B_EDITIONS_BUILT_<D>_<tag>_<J>.tsv (or _<J>_<k>); nothing when the newest record is this job's own (a pool)"""
    x = re.match(r'^%s_(\w+)$' % D, os.path.basename(os.path.normpath(force or '')))
    if not x:
        return None
    tag = x.group(1); d = L(built_dir())
    cand = [p for p in glob.glob('%s/L0B_EDITIONS_BUILT_%s_%s*.tsv' % (d, D, tag)) if re.search(r'_%s_%s(_\d+){0,2}\.tsv$' % (D, re.escape(tag)), p)]
    if not cand:
        print('REPAIR RECORD %s %s: no record of %s_%s in %s: none written' % (P, D, D, tag, M(d)), flush=True); return None
    base = max(cand, key=lambda p: (os.path.getmtime(p), p))
    lines = open(base).read().splitlines()
    y = re.search(r'\(job (\S+?),', lines[0]) if lines else None
    if y and y.group(1) == str(J) and 'REPAIR of' not in lines[0]:
        return None                                                                   # the pool's own member: its pool wrote the record
    e = eds[P]; st, recs = preflight([P], eds)
    if st:
        print('REPAIR RECORD %s %s: the guard stops %s: none written' % (P, D, '; '.join(st)[:300]), flush=True); return None
    keep = [l for l in lines[2:] if l.split('\t')[2:3] != [P]]
    new = [[D, tag, P, role, M(f), s, X, e.get('install_no', '-'), note] for role, f, s, X, note in recs.get(P, [])]
    if (e.get('settings') or '-') not in ('-', ''):
        new.append([D, tag, P, 'SETTINGS', REG + '/' + e['settings'], e['settings_sha16'], P, e.get('install_no', '-'), 'the row\'s settings'])
    if (e.get('card') or '-') not in ('-', ''):
        new.append([D, tag, P, 'CARD', REG + '/' + e['card'], e['card_sha16'], P, e.get('install_no', '-'), 'the row\'s card'])
    head = '# BUILT %s %s by code/day_build_v58.py %s (job %s, %s; import guard %s): REPAIR of %s (%s): %s from row %s; PRODUCER_EDITIONS %s %s\n' % (
        D, tag, sha16(os.path.abspath(__file__)), J, utc(), GUARD, os.path.basename(base), sha16(base), P, e.get('install_no', '-'), PE,
        sha16(L(PE)) if os.path.exists(L(PE)) else 'none')
    k = 1
    while True:
        p = '%s/L0B_EDITIONS_BUILT_%s_%s_%s%s.tsv' % (d, D, tag, J, '' if k == 1 else '_%d' % k)
        try:
            with open(p, 'x') as f:
                f.write(head + '\t'.join(BUILT_COLS) + '\n' + ''.join(l + '\n' for l in keep) + ''.join('\t'.join(clean(str(z)) for z in r) + '\n' for r in new))
            break
        except FileExistsError:
            k += 1
    print('REPAIR RECORD %s %s: %s (%d rows: %d kept of %s, %d of %s from row %s) %s' % (P, D, os.path.basename(p), len(keep) + len(new), len(keep),
          os.path.basename(base), len(new), P, e.get('install_no', '-'), sha16(p)), flush=True)
    return p


def write_built(c, members, recs, eds, J):
    """(4) the editions the build uses, written as the day's record: registers/L0B_EDITIONS_BUILT_<D>_<tag>.tsv (a test: in its drivers folder)"""
    D = c['D']; tag = c['test'] or c['tag']; d = L(c['drivers']) if c['test'] else L(built_dir())
    p = ('%s/L0B_EDITIONS_BUILT_%s.tsv' % (d, D)) if c['test'] else ('%s/L0B_EDITIONS_BUILT_%s_%s.tsv' % (d, D, tag)); out = []   # edition 37 (H)
    for P in members:
        e = eds[P]
        for role, f, s, X, note in recs.get(P, []):
            out.append([D, tag, P, role, M(f), s, X, e.get('install_no', '-'), note])
        if (e.get('settings') or '-') not in ('-', ''):
            out.append([D, tag, P, 'SETTINGS', REG + '/' + e['settings'], e['settings_sha16'], P, e.get('install_no', '-'), 'the row\'s settings'])
        if (e.get('card') or '-') not in ('-', ''):
            out.append([D, tag, P, 'CARD', REG + '/' + e['card'], e['card_sha16'], P, e.get('install_no', '-'), 'the row\'s card'])
    reuse = [] if (SPLIT == 'second' and c['test']) else [x for x in (c['reuse'] or '-').split(',') if x not in ('-', '')]   # L0_v4x (S): a split's second pool: the earlier parts are its first pool's, whose rows the record holds
    first = from_dir(D)
    for P in reuse:
        mf = first + '/parts/%s.manifest.tsv' % P; v = {}
        if os.path.exists(mf):
            x = open(mf).read().splitlines(); v = dict(zip(x[0].split('\t'), x[1].split('\t')))
        out.append([D, tag, P, 'REUSED', M(first) + '/%s.tsv.gz' % P, v.get('edition_sha16', '?'), P, eds.get(P, {}).get('install_no', '-'),
                    'part reused from %s: %s' % (os.path.basename(first), v.get('edition', '?'))])
    dc = L(CODE) + '/' + next((x for x in DC_TOOLS if os.path.exists(L(CODE) + '/' + x)), DC_TOOL)   # edition 37 (H)
    head = '# BUILT %s %s by code/day_build_v58.py %s (job %s, %s; import guard %s); PRODUCER_EDITIONS %s %s; view %s %s; %s %s\n' % (
        D, tag, sha16(os.path.abspath(__file__)), J, utc(), GUARD, PE, sha16(L(PE)) if os.path.exists(L(PE)) else 'none', EDITIONS, sha16(L(EDITIONS)),
        os.path.basename(dc), sha16(dc) if os.path.exists(dc) else 'ABSENT')
    os.makedirs(d, exist_ok=True)
    with open(p, 'a' if (SPLIT == 'second' and c['test'] and os.path.exists(p)) else 'x') as f:   # L0_v4x (S): a split's second pool appends to its first pool's record
        f.write((head if f.mode == 'a' else head + '\t'.join(BUILT_COLS) + '\n') + ''.join('\t'.join(clean(str(y)) for y in r) + '\n' for r in out))   # L0_v4x (S): appended, its head line and rows, not the header again
    print('BUILT RECORD %s %s: %d rows (%d members, %d reused) %s' % (D, tag, len(out), len(members), len(reuse), sha16(p)), flush=True)
    return p


def manifest(mf):
    x = open(mf).read().split('\n', 2)
    return dict(zip(x[0].split('\t'), x[1].split('\t'))) if len(x) > 1 else {}


def stalecheck(D, root):
    """(5, ec) before the seal: every part of <root>/<D> made by its producer's newest row (edition and sha16), else FAULT, rc 3"""
    nw = pe_newest(); folder = L(root) + '/' + D; faults = []; n = 0
    for mf in sorted(glob.glob(folder + '/parts/*.manifest.tsv')):
        P = os.path.basename(mf)[:-len('.manifest.tsv')]; v = manifest(mf); r = nw.get(P); n += 1
        if r is None:
            faults.append('FAULT EDITION_NO_ROW %s %s %s' % (P, v.get('edition'), v.get('edition_sha16')))
        elif (v.get('edition'), v.get('edition_sha16')) != (r['edition'], r['edition_sha16']):
            faults.append('FAULT EDITION_STALE %s %s %s %s %s' % (P, v.get('edition'), v.get('edition_sha16'), r['edition'], r['edition_sha16']))
    for x in faults:
        print(x, flush=True)
    print('EDITIONS %s %s: %d parts, %d made by the newest row, %d faults (PRODUCER_EDITIONS %s)%s' % (
        D, folder, n, n - len(faults), len(faults), sha16(L(PE)) if os.path.exists(L(PE)) else 'none', ': THE SEAL IS REFUSED' if faults or not n else ''), flush=True)
    return 3 if (faults or not n) else 0


def close_steps36(D, test, root, me, members, force=None, r2real=None, cmp_root=None):
    """edition 15's close steps with (ec) 'editions' right before the seal and (5) day_complete_v21 right after the seal check"""
    pyx = sys.executable; st = close_steps15(D, test, root, me, members, force, r2real, cmp_root); fr = force or root or L(L0B)
    names = [n for n, _ in st]; i = names.index('seal'); st.insert(i, ('editions', [pyx, me, 'stalecheck', D, M(fr)]))
    j = [n for n, _ in st].index('seal check') + 1
    fors = {}                                                                            # edition 37 (H): the members' VOLAT_FOR
    eds = editions(); dct = next((x for x in DC_TOOLS if os.path.exists(L(CODE) + '/' + x)), None)
    for P in members:
        v = [kv.split('=', 1)[1].strip().format(D=D) for kv in (eds.get(P, {}).get('env') or '-').split(';') if kv.strip().startswith('VOLAT_FOR=')]
        fors.setdefault(v[0] if v else '-', []).append(P)
    if len(fors) > 1:
        st.insert(j, ('day complete', [pyx, '-c', "import sys; print('THE MEMBERS DISAGREE ON VOLAT_FOR: %s'); sys.exit(9)" % '; '.join('%s: %s' % (k, ','.join(v)) for k, v in sorted(fors.items()))]))
    elif dct:
        tx = []
        if test:                                                                         # a test's day check writes in its drivers folder
            dd = os.path.dirname(os.path.normpath(L(fr)))
            for k in ('reg', 'md', 'full'):
                os.makedirs(dd + '/v21_' + k, exist_ok=True); tx += ['--' + k, M(dd + '/v21_' + k)]
            tx += ['--built-dir', M(dd)]
        st.insert(j, ('day complete', [pyx] + (['-c', _L0BOOT] if os.environ.get('L0_SHIM') else []) + [dct, D, '--root', M(fr)] + (['--for', list(fors)[0]] if fors and list(fors)[0] != '-' else []) + ['--workers', os.environ.get('DB2_DC_WORKERS') or '2'] + tx))   # L0_v5d (W2)
    else:
        st.insert(j, ('day complete', [pyx, '-c', "print('%s is not in code/ yet (HCK2): the editions step before the seal is the edition check of this close')" % DC_TOOL]))
    return st


STATUS_COLS = ['what', 'day', 'final', 'sealed', 'producer', 'built_edition', 'built_sha16', 'in_force_edition', 'in_force_sha16', 'row', 'state']


def status_table(why):
    """(6, et) THE TABLE, at the end of every run and every install: every built day (volat_l0b/<D>, the final) x producer CURRENT, STALE,
    NO_ROW or MISSING; the 6 to 19 Jul window families of work_LV5/fill against the list (WINDOW); the days to rebuild. A new file each time:
    <status dir>/EDITIONS_STATUS_V<n>.tsv (n one above the highest there)."""
    nw = pe_newest(); known = known_producers(nw); l0b = L(L0B); out = []; days = {}
    want = sorted(P for P, r in nw.items() if (r.get('kind') or '').strip() != 'prep' and (r.get('status') or 'IN').strip() == 'IN')
    for D in sorted(n for n in os.listdir(l0b) if re.fullmatch(r'\d{8}', n)):
        fo = l0b + '/' + D; fin = os.path.basename(os.path.realpath(fo)); sealed = 'SEALED' if os.path.exists(fo + '/SEAL_%s.tsv' % D) else 'NOT_SEALED'
        parts = {os.path.basename(p)[:-len('.manifest.tsv')]: p for p in glob.glob(fo + '/parts/*.manifest.tsv')}
        cnt = {}; pinned = set(); ruled = set(); bt = fin[len(D) + 1:] if fin.startswith(D + '_') else 'r1'
        bf = L(built_dir()) + '/L0B_EDITIONS_BUILT_%s_%s.tsv' % (D, bt)
        if os.path.exists(bf):
            pinned = {r['producer'] for r in table(M(bf)) if r.get('role') in ('PINNED_OLD', 'UNNAMED_DYNAMIC')}
            ruled = {r['producer'] for r in table(M(bf)) if r.get('role') == 'PINNED_RULED'}   # edition 39 (P)
        for P in sorted(set(parts) | set(want)):
            v = manifest(parts[P]) if P in parts else {}; r = nw.get(P)
            if P not in parts:
                stt = 'MISSING'
            elif r is None:
                stt = 'NO_ROW'
            else:
                stt = 'CURRENT' if (v.get('edition'), v.get('edition_sha16')) == (r['edition'], r['edition_sha16']) else 'STALE'
                stt = 'CURRENT_PINNED_OLD' if (stt == 'CURRENT' and P in pinned) else stt
                stt = 'CURRENT_PINNED_RULED' if (stt == 'CURRENT' and P in ruled) else stt   # edition 39 (P)
            cnt[stt] = cnt.get(stt, 0) + 1
            out.append(['DAY', D, fin, sealed, P, v.get('edition', '-'), v.get('edition_sha16', '-'), r['edition'] if r else '-', r['edition_sha16'] if r else '-',
                        r['install_no'] if r else '-', stt])
        days[D] = (fin, sealed, cnt)
    win = {}
    if os.path.isdir(L(LV5_FILL)):
        for fam in sorted(os.listdir(L(LV5_FILL))):
            kf = L(LV5_FILL) + '/' + fam + '/KEY.txt'
            if not os.path.exists(kf):
                continue
            for line in open(kf):
                b, _, s = line.strip().partition('@'); m = PROD_RE.match(b)
                if not (m and m.group(1) in known):
                    continue
                X = m.group(1); r = nw.get(X)
                stt = 'NO_ROW' if r is None else ('CURRENT' if (b, s) == (r['edition'], r['edition_sha16']) else 'STALE')
                win.setdefault(fam, []).append(stt)
                out.append(['WINDOW', '6-19Jul', M(L(LV5_FILL)) + '/' + fam, '-', X, b, s, r['edition'] if r else '-', r['edition_sha16'] if r else '-',
                            r['install_no'] if r else '-', stt])
    reb = [D for D, (f, s, c) in days.items() if c.get('STALE') or c.get('NO_ROW') or c.get('MISSING') or c.get('CURRENT_PINNED_OLD') or s != 'SEALED']
    wc = sum(1 for v in win.values() if all(x == 'CURRENT' for x in v)); ws = len(win) - wc
    d = L(status_dir()); os.makedirs(d, exist_ok=True)
    ns = [int(m.group(1)) for m in (re.match(r'^EDITIONS_STATUS_V(\d+)\.tsv$', x) for x in os.listdir(d)) if m]
    n = max(ns or [0]) + 1
    head = ['# EDITIONS STATUS V%d (code/day_build_v58.py %s, %s, after: %s; PAPER F258): every built day x producer against PRODUCER_EDITIONS %s %s (%d rows, %d producers in force)' % (
        n, sha16(os.path.abspath(__file__)), utc(), why, PE, sha16(L(PE)) if os.path.exists(L(PE)) else 'none', len(pe_rows()), len(nw))]
    head += ['# DAY %s %s %s: %s' % (D, f, s, ', '.join('%s %d' % kv for kv in sorted(c.items()))) for D, (f, s, c) in sorted(days.items())]
    head += ['# WINDOW work_LV5/fill (6 to 19 Jul): %d families, %d CURRENT, %d STALE: %s' % (len(win), wc, ws, ', '.join('%s %s' % (k, 'CURRENT' if all(x == 'CURRENT' for x in v) else 'STALE') for k, v in sorted(win.items())))]
    head += ['# DAYS TO REBUILD (any STALE, NO_ROW, MISSING or CURRENT_PINNED_OLD part, or no seal): %s' % (' '.join(reb) or 'none')]
    while True:
        p = d + '/EDITIONS_STATUS_V%d.tsv' % n
        try:
            with open(p, 'x') as f:
                f.write('\n'.join(head).replace('V%d (' % n, 'V%d (' % n, 1) + '\n' + '\t'.join(STATUS_COLS) + '\n' + ''.join('\t'.join(clean(str(y)) for y in r) + '\n' for r in out))
            break
        except FileExistsError:
            n += 1; head[0] = re.sub(r'STATUS V\d+', 'STATUS V%d' % n, head[0])
    tot = {}
    for D, (f, s, c) in days.items():
        for k, v in c.items():
            tot[k] = tot.get(k, 0) + v
    line = 'EDITIONS TABLE %s %s: %d days (%s); window %d families, %d CURRENT, %d STALE; days to rebuild: %s' % (
        M(p), sha16(p), len(days), ', '.join('%s %d' % kv for kv in sorted(tot.items())), len(win), wc, ws, ' '.join(reb) or 'none')
    print(line, flush=True); hb(TPFX() + 'DB2 v36 ' + line + ' (after %s)' % why)
    return p


LEGACY = ('r2day', 'batch', 'twice', 'daysrun', 'daysjob', 'dayrun', 'days', 'r2run')


def main():
    """edition 36: the list's commands, the refusals, the view; then edition 33's commands"""
    a = sys.argv[1:]
    if '--editions' in a:
        print('REFUSED: edition 36 reads only %s through its view; --editions is not taken' % PE); return 2
    if a and (a[0] in LEGACY or (len(a[0]) == 8 and a[0].isdigit())):
        print('REFUSED: edition 36 builds through "pool" only (%s is not taken)' % a[0]); return 2
    global GUARD
    if '--guard' in a:                                                                   # (ig) the JUDGE's ruling: stop (default) or record
        GUARD = opt(a, '--guard'); os.environ['DB2_GUARD'] = GUARD
    if GUARD not in ('stop', 'record'):
        print('REFUSED: --guard is stop or record, not %s' % GUARD); return 2
    if GUARD == 'record' and a[:1] == ['pool'] and not opt(a, '--test'):                   # edition 37 (R): record in a test only
        print('REFUSED: --guard record is a measuring switch for test roots only (the JUDGE 21:41:50Z), never a volat_l0b day'); return 2
    if a[:1] == ['--install'] and len(a) >= 2 and opt(a, '--row'):
        return install(a[1], opt(a, '--row'))
    if a[:1] == ['--install-seed'] and len(a) >= 2:
        return install_seed(a[1])
    pe_view()
    if a[:1] == ['table']:
        status_table('the table command'); return 0
    if a[:1] == ['stalecheck'] and len(a) >= 3:
        return stalecheck(a[1], a[2])
    if a[:1] == ['guard'] and len(a) >= 2:
        eds = editions(); ms = a[1].split(',') if a[1] != 'all' else sorted(eds)
        st, recs = preflight(ms, eds)
        for P in ms:
            print('GUARD %s: %d files: %s' % (P, len(recs.get(P, [])), '; '.join('%s %s %s' % (r[0], os.path.basename(r[1]), r[2]) for r in recs.get(P, []) if r[0] != 'HELPER')))
        for x in st:
            print(x)
        print('IMPORT GUARD %d members: %d stops (view %s)' % (len(ms), len(st), EDITIONS)); return 16 if st else 0
    return main33()


if __name__ == '__main__':
    sys.exit(main())
