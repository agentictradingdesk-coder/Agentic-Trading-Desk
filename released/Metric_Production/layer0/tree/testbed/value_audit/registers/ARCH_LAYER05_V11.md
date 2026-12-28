# ARCH_LAYER05_V11: layer 0.5, the fire layer: inputs, outputs, implementation, tests, the schedule, THE BUILD, AND LAYER 1 ON IT (edition 11)

Edition 11 (ARCH, 9 Oct 2026 22:4xZ, PAPER F258) = edition 10 (809539b67b0fddff, kept, unchanged below) with ONE new section, L, at the end: the night of
9 to 10 Oct: layer 1 fed by layer 0.5's fires (the owner's order), the gate before layer 1 (the layer 0.5 gate check, the emptiness gate and
its classes, the feeder), layers 2, 4 and 5 on it, the checks of single fires, and the numbers to 22:4xZ (the final ones: team/ARCH/STATE_ARCH.md
and the morning summary). Edition 10's text follows.


Edition 10 (ARCH, 9 Oct 2026 19:3xZ, PAPER F258) = edition 9 (f3852031d4f7d43b, kept, unchanged below) with ONE new section, K: the night of 9 Oct
(18:2xZ to 19:3xZ): A6's roots under the build's cut, the engine's 'one' fixed and the 24 sealed days redone part by part, COIN_C2's cache,
the new check findings. Where K and J differ, K is in force.

## K0. One page for the owner (19:3xZ)
- NO DAY HAS FAILED TO BUILD. 21 Jul-17 Aug sealed (20 Jul last, apart); 'EDGE' = sealed with listed findings, each read in the files.
- A6 AND COIN_C1B (EC17): their day roots (A6D_v1) had been made under the old cut (delays V3); from 14 Aug the chain reads A6D_v2
  (made under V4): 0 rows different from layer 0. The 24 days sealed before (21 Jul-13 Aug) get those two parts again, nothing else.
- THE REDO TOOL (EC18): the engine's 'one' copied a remade part's own check file and stopped; fixed (v64_arch), unit and test day PASS.
  The redo runs one day at a time, each checked before the next (21 and 22 Jul done: 0 different).
- COIN_C2 (EC16): the cache it reads covered 16 days; a fill runs beside the build at the lowest priority, then a test day, then it joins.
- NEW FINDINGS, understood: WORDS' news word from 7 Aug (layer 0 empty 'STAMP_MISSING', ours a value: a rule for BED and the owner);
  14 Aug LEVELS stale at one fire (layer 0's own flag).

## K1. The night, in order (UTC; every run a runner job)
18:51Z 10622 soft-stopped (STOP_CHAIN) after test day 10631 PASS; 10623-10625 withdrawn. 18:51Z test 10636 of 'one' FAIL (EC18).
18:58Z 10622 ends (18 days, all EDGE); 10632 (V12, V13P) starts at 14 Aug. 19:05Z unit 10640 ALL PASS; 19:11Z test 10641 PASS.
19:12Z patch 10642: 21 Jul redone right, then stopped by its own check line (EC19). 19:19Z template V2; 10643 from 22 Jul.
19:18Z new types classified in hb (EC20, EC21). 18:40Z-on: the cache fill 10637 (6 of 78 days at 19:25Z).

## K2. The register, the template, the engine (amends J2 and I9)
Register V13P 1932e5117ad151c1 (chain) and V13Q 9ccbf555d496509d (20 Jul): a6d= on work_ARCH/roots/A6D_v2 in A6 and COIN_C1B only.
Template BUILD79_JOB_V12 fe6ec120356a5ecf. The chain's engine stays l05_day_v63_arch 5d9c5f791b5ab4e1; the redo uses l05_day_v64_arch
9115d81a9d2bab73 (= v63_arch + one_keeps()). The redo template work_ARCH/jobs_v13a/PATCH13A_JOB_V2.sh.tmpl dd68b2ae495fbb50 (tag v13a).

## K3. How a sealed day is redone part by part (the owner's modular rule)
'one <P1,P2> <D> <D> <tag>' makes <D>_<tag>: the named parts made again in the members' environment of the chain, every other file
copied and checked against the old SEAL (HEALTH CARRIED), sealed, the pointer moved; the old version kept. The redo job checks each
day before the next (rc 0, sealed, pointer, the remade parts' T6 0, the other parts' fire-check lines unchanged, CARRIED PASS) and stops
at the first failed day. Measured: about 220 s a day for A6 and COIN_C1B together (--k 5), plus about 80 s of checks.

## K4. What the data showed (EDGE_CASES_L05_V6: EC16-EC21)
EC16 COIN_C2's cache key (the lever: fill, test day, join). EC17 A6's roots under the old cut. EC18 'one' copied a part's own check.
EC19 the redo job's own check line. EC20 WORDS' NEWS word from 7 Aug: layer 0 STAMP_MISSING, ours a value (Z2 equal; T1 0).
EC21 14 Aug LEVELS stale at one fire (TAO 22:56:38Z): layer 0's own A1 flag on BTC.

## K5. Open (none stops the build)
EC20's rule (BED, the owner); EC15's rule; the gate line for a root's cut (an engine edition after the build); KNOWN_FAILS_V2 once the
redo is done (A6 and COIN_C1B out); the edges list V3 with the redo's notes; the feed restart at 00:00Z (the owner's yes not given).

## K6. Files of this section (sha16)
work_ARCH: code/l05_day_v64_arch.py 9115d81a9d2bab73; registers/L05_MEMBERS_V13P_ARCH 1932e5117ad151c1, V13Q 9ccbf555d496509d; roots/A6D_v2;
BUILD79_JOB_V12.sh.tmpl fe6ec120356a5ecf; jobs_v12/ (10632-10635); jobs_v13a/PATCH13A_JOB_V1 99ffa854e9030ee1 (kept), V2 dd68b2ae495fbb50;
build_v13a/RESULTS_V13A.tsv; levels_ro_v13 (staging). team/ARCH/tools: test_build_v12_v1 363c89515b05e0a8, test_l05_one_v64_v1
7f9fd59560faf20a, fill_levels_cache_v1 44c487f0848bebba, diag_coinc2_v1 584f8e89e132d101. team/ARCH: EDGE_CASES_L05_V6 7fa1c7b59a932e90,
STATE_ARCH. knowledge/CODING_CANON_V5 5ad804763f3900ca. registers/DAY_BUILD_PROCESS_V21 (2.000).

Edition 9 (ARCH, 9 Oct 2026 18:0xZ, PAPER F258) = edition 8 (fa25238a69f478ff, kept, unchanged below) with ONE new section, J: the evening
of 9 Oct (16:3xZ to 18:0xZ): why four days stopped and what fixed it, the JUDGE's two new rules, the one list of what is not OK, the source
holes and fills the checks found, and the build's numbers so far. Where J and I differ, J is in force (I5's schedule, I8's checks, I9's jobs).

## J0. One page for the owner (18:0xZ)
- THE BUILD RUNS: days 21 Jul to 30 Jul sealed (20 Jul last, apart); 31 Jul, 1 and 2 Aug running; a new day starts about every 4 to 5
  minutes with 3 days overlapping (each day 520 to 590 s on the fresh days 29-30 Jul).
- WHAT STOPPED IT (EC12): WORDS reads 18 parts of the day; the schedule made it wait for 15 (A1R, not A1; no Z1, Z2). Under the old start
  order WORDS always started last, so it passed by luck; the faster order (V13J) started WORDS 4 minutes into the day, before A1: rc 1 in
  2 s on 24-27 Jul ('the version lacks A1.tsv.gz'). Blamed first on WORDS v4: wrong (v3 failed the same way). FIXED by schedule V9.
- TWO NEW RULES (the JUDGE): a new edition of anything joins a build only after its unit AND one day through the engine in a TEST root;
  every not-OK verdict line goes into ONE list with its cause read in the files (EDGES_EXPLAINED_V2.tsv), its OPEN count posted daily.
- WHAT THE CHECKS FOUND (none a fault of layer 0.5): Tardis' own holes (28 Jul 04-09Z BTC book: 07Z had 2,099 rows against about
  90,000 an hour) give empty values with their reasons; layer 0 fills Tardis' trade holes from Binance's own daily files, so the raw
  checker (Tardis only) sees a different high or low there; off-roster fires have no coin rows by design; MOVE's step series (S40-S44,
  one row per 30 s step) appears from 29 Jul. OPEN: A6 and COIN_C1B differ slightly from layer 0 at minute ends (lead: the liquidation
  delay of layer 0.5's view in A6's day roots; a proof job when the Mac is free).

## J1. The evening, in order (UTC; every run a runner job)
- 17:00 10611 (template V10: F2 counts this job's days only; register V13J; WORDS v3; spot_raw_v4) resumed 24 and 25 Jul (WORDS only): rc 0,
  verdicts EDGE (24 Jul: one spot difference, EC11) and OK. 26 and 27 Jul (fresh) failed WORDS (rc 1, 2 s), as 24-25 Jul had on v4.
- 17:1x the cause found in the logs: in every failure WORDS started before A1 had started; A1.tsv.gz of 26 Jul written 17:07:42Z, WORDS
  stopped 17:07:36Z; bed_words_v10's read list (AT_PRODS, FIRE_IN, MOD_PRODS, SIDE) against the schedule: A1, Z1, Z2 missing.
- 17:14:52 soft stop (STOP_CHAIN_10611); 10612-10614 withdrawn. Made: L05_SCHEDULE_V9 a88aed15a2c36bbe (WORDS waits A1, Z1, Z2),
  registers V13N e007122193f5b3d0 / V13O c8d100e88489d738 (= V13J / V13K with est_s A1 68, Z1 66, Z2 70: wall + WORDS' 64 s),
  BUILD79_JOB_V11 488b1ca452a40466, tools/make_build79_job_v1.py c6cb78e74325ef33, tools/test_build_v11_v1.py 3cbbef0d5beb5847.
- 17:19 10615 units ALL PASS (T1 WORDS' reads from its code all waited, V8 the negative control missing exactly A1, Z1, Z2; T2 no cycle; T3
  registers; T4 template; T5 every ck line of the 4 job files).
- 17:20 MY MISS: 10616 filed and started before I read the JUDGE's 17:15:31Z rule (a test day first); STOP_CHAIN_10616 at once, only
  26 Jul's WORDS-only resume ran (rc 0, EDGE); 10617-10619 withdrawn.
- 17:23-17:31 10620, THE TEST DAY (27 Jul, 282 fires, TEST root work_ARCH/test_l05/home_10620): PASS: engine rc 0 in 435 s; WORDS rc 0
  after 163 s, started 17:28:03Z after A1 ended 17:26:10Z; 52 parts byte-equal to the chain's 27 Jul; verdict EDGE, understood.
- 17:33 refiled from the first day not sealed: 10622, 10623, 10624 (V11, chain), 10625 (20 Jul alone, V13O). 27 and 28 Jul resumed WORDS
  only (114 s, 36 s); 29 Jul the first fresh day on V9: WORDS waited for A1 and passed (523 s, 205 fires); 30 Jul 585 s, 166 fires.

## J2. The schedule in force (L05_SCHEDULE_V9; amends I5)
- As I5, with WORDS waiting MOVE, A1R, A1, A4, B1, C1, C2, C4, C5, C6, C7, C10, D3, E1, Y2, Y3, Z1, Z2, SIDE, LEVELS: every part its code
  opens (bed_words_v10 and v14 alike), checked by test_build_v11_v1 T1 from the code itself, never typed by hand.
- The start order (est_s of V13N) = each part's wall + the longest chain waiting on it, now with A1 -> WORDS: A1 starts 2-3 minutes into
  the day, as soon as A1R ends.

## J3. The checks of every built day (amends I8)
- Unchanged in the build: fire_check_v3, spot_raw_v4, day_verdict_v2 (no check edition changes inside the running build: the JUDGE's rule).
- BESIDE, after each day: team/ARCH/tools/edges_explained_v4.py 0f09565e06d8fcf6 appends the day's not-OK lines to
  work_ARCH/build_v13/EDGES_EXPLAINED_V2.tsv with the cause read in the files: stale rows read back (EMPTY with a reason, or a stale
  VALUE), each C13 spot difference re-read from layer 0's trade pack with and without its filled rows, the fire's status, a series keyed
  by its own flags, whether layer 0 has the part at all. 21-30 Jul: 142 lines, EXPLAINED 32, KNOWN 92 (KNOWN_FAILS_V1 with a cause, the
  owner to rule), OPEN 18 (A6 and COIN_C1B T6 only).
- Next check editions (each with its unit and a test day before it joins any build): spot_raw_v5 (fills, off-roster fires, empty by the
  card's rule), day_verdict_v3 (an empty-with-reason stale row is not a new failure), KNOWN_FAILS_V2 (MOVE's step series and no layer 0 MOVE).

## J4. What the data showed (EDGE_CASES_L05_V4: EC11-EC15)
- EC11 FILLS: Tardis' trade files have holes at violent moments; layer 0's packs fill them from Binance's daily trade files (stamp + the
  day's typical delay 127.7 ms as arrival). 24 Jul ETH: 7,423 trades filled in 1.25 s, the 60 s high 1905.25 from fills vs 1903.98 in
  Tardis; 27 Jul BCH, 29 Jul AVAX, 30 Jul ETH alike. Live: a hole the recorder drops is not filled before a fire.
- EC13 STALE IS NOT WRONG: every stale row of 24-30 Jul is an EMPTY value with its named reason (BOOK_HOLE, TOP_HOLE, TRADES_HOLE,
  THIN_FEED, STALE_VALUE, ALL_COINS_EMPTY); no stale value is ever shown.
- EC14 OFF-ROSTER FIRES: FIRES marks them; the producers write MARKET and BTC rows only; the raw checker picked one (NO_OURS).
- EC15 A SOURCE HOLE TRAVELS: 28 Jul's BTC book hole empties WORDS' MKT-7D and MKT-14D at every fire to 4 and 11 Aug (29 Jul: all 205
  fires): BED's rule, the owner's call.
- MOVE from 29 Jul: S40-S44 step series (16-42 steps a fire), 0 true doubles; layer 0 has no MOVE part (T6 'not in layer 0').

## J5. Open (none stops the build)
- A6 and COIN_C1B T6 (OPEN): ARCH's proof job (A6D roots without L05_SLOW, A6 of one day, T6 against layer 0) when the Mac is free.
- EC15's rule (the owner, through BED); KNOWN_FAILS_V1's rulings (the owner); WORDS v4 (6 workers) back only through a test day.
- The feed (the owner's second task): feed_proof_v2 08ab11f65358b904 built and unit-tested; first hour against Tardis done (7 Oct
  15-16Z: trades complete, liquidations equal, one 14 s BTC quote hole, OI too slow on e2); the 00:00Z e3 restart waits for the owner's yes.
- The UI (the owner's third task): team/ARCH/UI_L05_FIRES_V1.md, a proposal.

## J6. Files of this section (sha16)
work_ARCH: L05_SCHEDULE_V9.tsv a88aed15a2c36bbe; registers/L05_MEMBERS_V13N_ARCH e007122193f5b3d0, V13O c8d100e88489d738 (V13J
3687d69dbbf719d0, V13K e9a1d8e04e401e1e, V13L bc69bc626048ffd7, V13M e8b008fff1e29067 kept); BUILD79_JOB_V9 27cb0edf02d31d70, V10
de7ca90a777ede19, V11 488b1ca452a40466; jobs_v11/ (10616-10619, 10622-10625); build_v13/EDGES_EXPLAINED_V2.tsv, EDGES_NOTES_V1.tsv;
test_l05/home_10620; feed/RESTART_FEED_E3_V2.sh.tmpl 83624341d08e8056. team/ARCH/tools: make_build79_job_v1 c6cb78e74325ef33,
test_build_v11_v1 3cbbef0d5beb5847, edges_explained_v1-v4 (v4 0f09565e06d8fcf6), feed_proof_v1 dae001f07bb72351 and v2
08ab11f65358b904 (tests 1c098bd3b680718b, 0670a65ba20ae4fe), spot_raw_v4 d78359b5ae6a1962, day_verdict_v2 fc07938679c8f3e0.
team/ARCH: EDGE_CASES_L05_V4 9c9ab7071878c78f, UI_L05_FIRES_V1 3590f8ccfac9bfc2, STATE_ARCH. knowledge/CODING_CANON_V4 a95da881e27b5b69.


Edition 8 (ARCH, 9 Oct 2026 16:3xZ, PAPER F258; ARCH in charge by the owner's word, 14:2xZ) = edition 7 (ARCH_LAYER05_V7.md c9565eef8ca0d2e4, kept, unchanged below
section I) with ONE new section, I: what the day of 9 Oct changed, measured: the speed, the data handling, every producer's form and why,
the schedule, the machine, the cut and the delays, the checks, and the 79-day build. Where edition 7 and section I differ, section I is in force.

## I0. One page for the owner (16:3xZ)
- LAYER 0.5 = every producer's own value at each fire, at ONE moment: e = floor(t - 3.631 s) (the worst-case arrival, p99 2.631 s, plus
  the recorder's 1 s flush). Liquidations are a slow stream with their own delay, 2.306 s (registers/L05_DELAYS_V4.tsv, a parameter).
  Decisions after the fire use layer 0's closed minutes (0 to 59 s after); another moment = one producer recomputed for it.
- SPEED: the night of 8 to 9 Oct a day took over 2 hours and was stopped; on 9 Oct 13:19Z 51 of 53 parts ran in 197 s; with WORDS'
  reading moved to the day's start and two days overlapped, a day costs about 4 minutes (10573: 473 s for two days; 10576: 261 s alone).
  Every part's rows stayed IDENTICAL to the reference day (T7, 21 Jul): producers did not change, only how often they read and compute.
- HOW: read every input once a day, compute every shared value once a day, then each fire only picks its second (sections I3, I4);
  13 cores and all the RAM, every part sized by its measured cores and memory (I5, I6).
- CHECKED: every built day gets the fire check (nothing known after the cut; the right moment; complete against layer 0; stamps; every
  minute-end row equal to layer 0's) and 24 fires against the raw Tardis files by a separate plain reader (I8).
- THE 79 DAYS: running since 16:27Z (job 10589 and its follow-ups; 20 Jul apart, job 10593); every day checked; edge cases logged in
  team/ARCH/EDGE_CASES_L05_V1.md (I9).

## I1. The day, in order (UTC; every run a runner job)
| when | what | numbers |
|---|---|---|
| night 8-9 Oct | the proof day (21 Jul) on the coin-pass engine | 7,578 s, stopped with 31 of 41 parts: each at(e) rebuilt the coin's day |
| morning | T7 (REPLAY 10446): the first pass of 46 parts on 21 Jul, sealed: the REFERENCE every later run is compared to | home_10446 |
| 10:17-10:48 | L05's 79-day build on engine v55 (10471-10478) stopped); then every job but live and DSK stopped | - |
| 11:00-12:50 | the ONCE forms, part by part, each proven IDENTICAL to T7 (ARCH_LAYER05_ONCE_V3, DEPS_L05_V2) | C6 277 s -> 65 s; C1 284 -> 23; E1 254 -> 7; C4 526 -> 27 |
| 12:53-13:12 | the first timed days, stopped at 180 s: 17, 23, 28 of 53 parts | cores oversubscribed: 11 parts x 6-8 workers on 13 cores |
| 13:19 | 10552: slots per part (L05_SLOTS), 13 cores | 51 of 53 in 197 s, 45 EQUAL to T7 |
| 13:37 | 10558: LEVELS and WORDS in (their keys and inputs fixed) | 52 of 53 in 213 s; WORDS alone 130 s at the end |
| 13:58 | 10565: two days overlapped (the second starts at the first's tail) | 269 s a day, 45 EQUAL each |
| 14:1x | 10573: WORDS' layer 0 reading moved to the day's start (bed_words_arch_v3 pre) | 473 s for two days = 236 s a day, all 53 parts |
| 14:56 | 10576: the delays V4 (liquidations 7,731 -> 2,306 ms) | 261 s; 10 parts changed (the liquidation readers), 24-fire raw check 240 of 240 EQUAL |
| 15:13 | 10577: the cut one second closer (test only) | 10.9 % of values changed; fifths: 27.6 % of 1-5 s windows, 3.9 % of 1 h+ |
| 15:3x | the owner: one moment per fire, 3.6 s, the delay a parameter, decisions after the fire on layer 0's minutes | - |
| 16:07 | the 79-day build (10583); stopped on day 1 (two edge cases, EDGE_CASES_L05_V1 EC1, EC2) | - |
| 16:22 | refiled from 21 Jul (10589, 10590, 10591); 20 Jul apart with MOVE v4 (10593) | - |

## I2. What was wrong
- W1 PER-FIRE RECOMPUTATION: at(e) once per fire, each call re-reading 2-3 days of packs and rebuilding 24 h of per-second state.
- W2 EVERY PART ITS OWN READ: the same coin-days decoded by every part again.
- W3 RE-VERIFYING UNCHANGED INPUTS: every pack open re-hashed its raw Tardis file on the Expansion (C4: 43 of 71 s).
- W4 DAY CONSTANTS PER FIRE: C6's floors (124 files) read at every fire.
- W5 ONE VALUE COMPUTED BY MANY: Y1.day inside COIN_C5 and again inside Y2; WORDS recomputed BTC's C10.
- W6 READING BY NAME ALONE: a fire's coin and BTC share names; WORDS took BTC's row for the coin at 27 of 100 fires.
- W7 SIZING AND SCHEDULING: parts admitted by memory only, each forking 4-8 workers: 60-90 runnable processes on 13 cores; a slow path
  (STREAM_HEALTH on MEMO) left in the register; runs left going far past their budget; "every part under 90 s" said from parts timed
  alone (in the engine: C10 125 s, COIN_C1B 141 s, A1R 117 s, WORDS 130 s).

## I3. The data handling now
- THE SANDBOX: a build reads the shared packs only through two clone sandboxes made at its start (cp -c: no bytes; the fill's trades and
  packs_l0b's readers, tickers, book ticker, quotes, snapshots, 28 days before the first day to 1 after the last, plus every file the
  register's layer 0 link folders name), each source's size and mtime listed and verified unchanged at the end (l05_sandbox_v6).
- LAYER 0 PINNED: each day reads layer 0 through its own pin (runs/<D>_<tag>/l0pin: D and D-1 by their sealed versions).
- FINGERPRINTS ONCE: a raw file's sha16 is kept by (path, size, mtime_ns) in L05_SRC_CACHE (src_cache_v2 in every part process); for the
  79 days it is made ONCE ahead by srccache_prefill_v1 (job 10581: 82 days x 74 files, about 25 s a day, its unit first).
- DAY PRODUCTS ONCE (made once a day, or once before the build, read by every part that needs them):
  A1R (A1.day of D-1 and D and A1._run, D-1's taken from the day before's build), C13.day's roots (C13D_v1: 19 Jul to 6 Oct; 2-6 Oct by
  ARCH 10580), A6's day roots (A6D_v1, 6 Jul to 6 Oct), Y1 once a day (y1once), TOPS (C4.top per stream, coin and day over D-2..D),
  C6's floors once.
- READ EARLY, COMPUTE LATE: WORDS' layer 0 reading (40-55 s) runs at the day's start beside the other parts; WORDS at the end loads it.
- KEYS BY ROOT (checked per day before the day starts): layer 0's root of each day is its BUILD_PLAN -> editions view -> VOLAT_FOR:
  root_phase1 for 20 Jul-24 Sep, root_phase1r for 25 Sep-6 Oct (work_ARCH/DAYS79_V1.tsv). The stores keyed by it: WORDS' A1mkt keeps
  (d8ea5279624ed04e / 14439eabd6137e4d), C13.day's roots (9be94f01162276ee / 6e943b29e7b09dac), LEVELS' read-only A1 inputs
  (f8f4704f58ab1c52 / d0b2b4d15056952a); LEVELS' fills by the BASENAME of DB2_PACKS_ROOT (a folder named packs_l0b_fill).
- WORDS' FIRE MAPS: inputs_WORDS_v8.lv7 reads WRD_SD/work_LV5/FIRES_LEVELS_<D>.tsv; BED's 79 maps (10484) are copied into the build's
  keeps clone and checked by sha16 (LV7MAPS_V1).
- PINS: every module by sha16 in the register; the delays file pinned for the whole build (L05_DELAYS_PIN), never "the newest".

## I4. Every producer: its form, what changed, why (seconds and peaks: 21 Jul, 100 fires, inside the engine beside the others, 10576)
| part | form now (the register's serve) | what changed and why | s | peak MB |
|---|---|---|---|---|
| A1R | ROOT: A1.day of D-1 and D, A1._run once per coin and group | A1's day was rebuilt inside every A-part at every fire (W1, W5); now once a day, D-1 from yesterday | 144 | - |
| A1, A2, A4, A5 | PASS run forms on the A1 root | the producer's own multi-point call once over every fire's points | 2-47 | 470-1,140 |
| A6 | PASS on A6's day roots (A6D_v1), 4 workers | its chain inputs once a day before the build (W4) | 97 | 450 |
| A7 | SLOW_DAY on A4's A1 days from the root | its day once in layer 0.5's view | 58 | 994 |
| B1, B2, B3 | PASS run (B1 with its market memo) | once over all fires | 4-44 | 1,210-1,310 |
| BOOKLEAN | LAYERS' fires form | the book read once | 17 | 3,815 |
| C1, C2, C5 | C1's _run ONCE over all fires' points (C2, C5 read it: Q=C1) | C1 284 s -> 23 s; C2 292 -> 24 (W1) | 27-35 | 4,200-4,250 |
| C3 | BED's c3line: each coin's packs once | per coin job, not per fire | 27 | 3,034 |
| C4 | ARCH fork;k=2 over TOPS | C4.top built once per (stream, coin, day) in forked workers (W1, W2) | 39 | 709 |
| C6 | ARCH fork;k=4;floors=c6;c6once=1 | TOPS + its floors once a day (W4) + its coin-free at() once per second | 41 | 664 |
| C7, C12 | LAYERS' coinjob and samples forms | once over the day | 27-41 | 4,200-4,290 |
| C8 | ARCH c13_once | C13's points once | 8 | 88 |
| C9, C11 | unit c13_points | C13's points once | 15-31 | 960-1,800 |
| C10 | ARCH forkat;k=4 (LAYERS' serve, at() in 4 workers) | 133 s of WORDS' recompute removed (W5) | 115 | 3,909 |
| C13 | PASS run | once | 15 | 2,124 |
| COIN_C1, COIN_C3 | LAYERS' inputs form on C13.day's day roots | C13.day once a day (60 -> 13 s, 99 -> 34 s) | 15-39 | 3,830-3,960 |
| COIN_C1B | LAYERS' chain form on A6D and C13D roots | both day products | 121 | 648 |
| COIN_C2 | LAYERS' coinc2 on the A1 root | 20 s alone | 27 | 4,084 |
| COIN_C5, Y2 | ARCH y1once (give=pair / rows), k=3 | Y1.day once a day for both (191 s and 163 s -> 2 and 67) (W5) | 2-67 | 96-112 |
| COIN_C10 | LAYERS' batch form | once | 94 | 5,610 |
| D1, D4 | PASS run | once | 27-29 | 2,140-2,190 |
| D2, D3 | L05 onepass | 57 -> 29 s, 104 -> 48 s | 33-48 | 2,165-4,124 |
| D5 | inputs: D2's and D3's rows of D-1 (layer 0) and D (this day's parts) | reads, never recomputes | 4 | 114 |
| E1, Z3 | BED's e1run: E1's _run ONCE over all fires' points; Z3 on E1's rows | 254 s -> 7 s; Z3 inside it | 23 | 2,550-2,590 |
| E2, E3 | PASS run | once | 2-5 | 300-650 |
| NAUTILUS | chain | once | 37 | 1,111 |
| SHAPE_* (5) | REPLAY's shape part on the A1 root and the A1 part | waits A1R and A1 | 2 each | 660-750 |
| STREAM_HEALTH | PASS row (LAYERS' points form) | its MEMO path was the day's long pole (over 15 minutes in a test): removed | 55 | 4,533 |
| LEVELS | BED's levels form (bed_levels_v8), A1 under layer 0's key | its fill key and roots fixed (10558) | 8 | 898 |
| MOVE | AS_GIVEN prod_MOVE_v3 (as_of = e); v4 for 20 Jul | v2 stamped as_of = t (after the cut): fixed (BED 10569); v4: a prior day without SIDE = no prior day (EC2) | 16 | 5,037 |
| WORDS | AS_GIVEN bed_words_v10 through bed_words_arch_v3 (+ the pre at the day's start, fast strftime in the forked member) | 130 s at the end -> about 40 s; read by (name, subject) (W6) | 44 | 807 |
| Z1, Z2, Y3 | MEMO (their own at(e), seconds) | unchanged | 2 | 55-81 |
| SIDE | COPY_FIRE (layer 0's fire rows) | unchanged | 2 | - |
Register in force: work_ARCH/registers/L05_MEMBERS_V13H_ARCH.tsv eae2f5e64f61e324 (54 rows: 53 parts + the A1 root); V13I 5f632e09892811cb
for 20 Jul only (MOVE v4). The editions: work_BED/l05/PRODUCER_EDITIONS_VIEW_TO_328.tsv 83f2cbbd725fb7a4. NO producer's own code changed
for speed; every form was proven by every row against T7 (EQUAL) before it entered the register.

## I5. The schedule (work_ARCH/L05_SCHEDULE_V8.tsv 0fcb30e7714a5693; the engine's --schedule)
- WAVE 0: A1R (the A1 root). WAVE 1: every part that reads no other part of the day. WAVE 2: D5 (D2, D3), SHAPE_* (A1R, A1), A7.
  WAVE 3: LEVELS (waits A1R, A2, A4, B1, C4, C5, C6, D2, D3, D4, E1, E3, Y3), then WORDS (waits MOVE, A1R, A4, B1, C1, C2, C4, C5, C6, C7,
  C10, D3, E1, Y2, Y3, SIDE, LEVELS).
- WITHIN A WAVE the engine starts the largest first that fits (slots and memory, I6).
- THE TAIL AND THE NEXT DAY: a day is "in its tail" when all its parts have started and at most 3 still run (usually WORDS); the next day
  starts then. At most 3 days at once, of which only one outside its tail (BUILD79_JOB_V5).

## I6. The machine: cores, memory, disk
- THE OWNER'S RULE: while days build, only the feed recorder and the day builds run: 13 cores and all the RAM for the build.
- CORES: the engine runs K = 13 slots; a part takes as many slots as the workers it forks (L05_SLOTS: A1R 1, COIN_C5 3, Y2 1, C6 4, C4 2,
  C10 4, A6 4, C8 2; others 1); a part starts only when its slots fit (l05_day_v62_arch's pick). Day workers 4 (A6, COIN_C1B).
- MEMORY: the engine admits a part only when the jobs' footprint + the parts started in the last 60 s (at their declared MB) + its own
  fit under min(60,000, 65,536 - the rest of the Mac - 5,000) = about 44 GB; the swap must not grow. Each part's declared MB = its
  measured peak x 1.1 to 1.3 (/usr/bin/time -l, the PART_PEAK lines). Nothing kills a part over its declared MB; only its cap_s (3,600 s).
- DISK: about 0.4 GB a day (home 140 MB, runs 285 MB at 100 fires); the gate stops under 300 GB free (511 GB at 16:13Z).
- MACOS: forked workers (never spawn); workers are module-level functions; a pure-Python strftime in forked children; nothing loaded in the
  engine parent that the members must see cut (the Y1D preload leaked an uncut view: removed, L05_DAYPROD_PRELOAD empty).
- JOBS: the watchdog kills a job at 4 h; the build is a chain of jobs, each starting a day only while elapsed + 1.5 x its longest day <
  3 h 40 min; the next job of the same lines resumes from the first day not sealed.

## I7. The cut and the delays (the owner, 15:0xZ to 15:3xZ)
- d = p99(local receive - exchange stamp) + 1 s (the recorder writes each file every second) per stream (LIVE4's compute_delays_v4,
  6 Oct): the largest FAST d is book_snapshot_25's 3,631 ms -> e = floor(t - 3.631 s); a SLOW stream's row is used when its arrival
  max(received, time + d_slow - d_fast) <= e. Liquidations: 2,306 ms (V4; was 7,731 in V3). Computation time is NOT in d.
- ONE MOMENT per fire in layer 0.5. A strategy deciding after the fire uses layer 0's next closed minute (0 to 59 s after). Another moment
  (e.g. liquidations at 5 s) = that producer recomputed for that moment, not a second layer.
- HOW MUCH ONE SECOND MOVES (10577 against 10576, tools/delta_v1 and fifths_v1): 10.9 % of values change; their fifth changes for 27.6 %
  of 1-5 s windows, 7.2 % at 30 s, 5.8 % at 60-120 s, 4.9 % at 5-30 min, 3.9 % at 1 h and over. Short windows (5 s to 30 s) are delay
  sensitive and need their own live path; the test bed marks them.

## I8. The checks of every built day
- fire_check_v3 (READ ONLY): T1 nothing after e (as_of and known_at <= e); T2 the right moment (as_of = e, or STEP_AGE_S exact); T3 how old
  (median, max, stale rows); T4 complete against layer 0 (coin, BTC, MARKET; missing, extra, double); T5 the 8 stamps and the header; T6 every
  minute-end row the same value, known_at, stale and reason as layer 0's.
- spot_raw_v2: 24 fires spread over the day, A1 S01-S06 (liquidations over 5, 30, 60 s) and C13 S01/S02/S03/S05 rebuilt from the raw
  Tardis files by a separate plain reader: EQUAL / EQUAL_R0 / EMPTY_OK / DIFFERENT / NO_RAW.
- day_verdict_v2 against work_ARCH/KNOWN_FAILS_V1.tsv: OK (only known failing tests), EDGE (logged, the build goes on), STOP (a value
  known after the cut, or a check that did not run: no new day starts and the next jobs hold).
- Beside: extcheck_v15 (layer 0 against outside sources: Binance candles, funding, metrics, Hyperliquid), delta_v1, fifths_v1.

## I9. The 79-day build
- THE JOBS (Q_V2): 10589, 10590, 10591 = work_ARCH/BUILD79_JOB_V5.sh.tmpl 017253b7e656af9b over DAYS_CHAIN_V1 (21 Jul-6 Oct, 78 days);
  10593 = the same lines for 20 Jul alone (DAYS_0720_V1, register V13I). Engine work_ARCH/code/l05_day_v63_arch.py 5d9c5f791b5ab4e1:
  'day <D> v13 --members <register> --schedule L05_SCHEDULE_V8.tsv@0fcb30e7714a5693 --editions PRODUCER_EDITIONS_VIEW_TO_328.tsv@83f2cbbd725fb7a4
  --only <54 parts> --k 13 --day-workers 4 --mem-mb 60000 --check 0'.
- OUTPUT: ${DATA_DRIVE}/volat_l05/<D>_v13 (sealed) and the pointer <D>; runs work_ARCH/runs_v13/<D>_v13; per day
  work_ARCH/build_v13/days/<D>_j<job>/ and one row in build_v13/RESULTS.tsv; edge cases build_v13/EDGES.txt and team/ARCH/EDGE_CASES_L05_V1.md.
- MADE BEFORE: C13.day's roots of 2-6 Oct (10580), the source cache (10581), MOVE v4 proven (10592).

## I10. Open (each needs the owner's ruling or a seat's work; none stops the build)
- KNOWN FAILING TESTS (KNOWN_FAILS_V1): A6 and COIN_C1B minute-end rows differ from layer 0 (21 Jul: 2,060 and 743); COIN_C5's 18
  '.positions_off' names never given by at() and its BTC rows; LEVELS' fire rows under MARKET and BTC at off-roster fires; SHAPE_* without
  BTC's A1.S01 rows; SIDE without '.replay_off'; WORDS' edition 18 rows against layer 0's edition 13 names.
- STAMPS: E1 and Y3 rows stamped fresh with old values (up to 7.9 h and 15 h).
- MOVE: empty on 20-28 Jul (the engine rows hold sigma and h, not the gates) and no engine file on 26-28 Sep (BED's audit V13).
- EXTCHECK on 21 Jul: 709 rows unexplained (E3 S01 566, E1 S01 93, trade ids 50).
- The engine: a forked member's STOP text is lost (EC3, REPLAY).
- WORDS' 79 fire maps into the shared keeps store (the JUDGE's word).

## I11. Files of this edition (sha16)
work_ARCH/code/l05_day_v63_arch.py 5d9c5f791b5ab4e1; registers L05_MEMBERS_V13H_ARCH eae2f5e64f61e324, V13I 5f632e09892811cb;
L05_SCHEDULE_V8 0fcb30e7714a5693; testbed/value_audit/registers/L05_DELAYS_V4.tsv 50ffbd34eddb5320; BUILD79_JOB_V5.sh.tmpl
017253b7e656af9b; DAYS79_V1 9f6144f078e389c7, DAYS_CHAIN_V1 dde71ad04c4435a1, DAYS_0720_V1 3c9f31e310648fff; KNOWN_FAILS_V1
a88c3be78ad31509; LV7MAPS_V1 83d898024fceb1d7; team/ARCH/tools: arch_pass_once_v7 a681f9d9b637b839, top_shared_v2 a96ff1a47cf19df8,
bed_words_arch_v3 74d2a8d0f59c3f10, fire_check_v3 75b4d13bb6a0f06d, spot_raw_v2 b0ae98c6bca46b4a, day_verdict_v2 fc07938679c8f3e0,
srccache_prefill_v1 4dd735b0e9d03219, delta_v1 0f028ca814b55334, fifths_v1 823a2fdebc39df29; work_BED/prod_MOVE_v3 afb18291b9d2aee0,
prod_MOVE_v4 d7495390e9672d3b (tests test_MOVE_v4 c96420d534800e65, test_MOVE_v4_real 152ba7d7c391f665); team/ARCH ARCH_LAYER05_ONCE_V4,
DEPS_L05_V3, EDGE_CASES_L05_V1; knowledge/CODING_CANON_V3.

## Edition 7, unchanged

# ARCH_LAYER05_V7: layer 0.5, the fire layer: inputs, outputs, implementation, tests, THE SCHEDULE (edition 7)

Edition 7 = edition 6 (registers/ARCH_LAYER05_V6.md 18f5ea9625e45d42, kept) with ONE change: H3, the build's budget without the live driver (POOL_CAP_V9). The schedule's data is now work_ARCH/L05_SCHEDULE_V3.tsv (or newer); the day engine l05_day_v44.

ARCH for the JUDGE and the owner, 9 Oct 2026 06:2xZ, PAPER F258. Edition 6 = edition 5 (registers/ARCH_LAYER05_V5.md 8909a0e67c10200b, kept) with ONE new section, H. THE SCHEDULE (the JUDGE 06:02:59Z, the owner's words in it), whose data is work_ARCH/L05_SCHEDULE_V<n>.tsv, the one file the day engine reads its order and memory from. Since edition 5 (read with section H): the parts are 53 (the JUDGE 05:55:44Z; L05_MEMBERS_V11's 41 and its 12 SKIP); the day engine is l05_day_v42 097b02cb00f0eba8 (REPLAY; ARCH's YES on the regression condition); the editions are pinned by a view (PRODUCER_EDITIONS_VIEW_TO_328 83f2cbbd725fb7a4). Edition 5's text follows unchanged, then section H.

## Edition 5's header
L05 for the JUDGE, 8 Oct 2026, PAPER F258. Edition 5 = edition 4 (registers/ARCH_LAYER05_V4.md 74bc371b900fad08, kept) with the JUDGE's 15:12:58Z: (A) the fixes it named (MOVE = DESIGN_MOVE_V4 179c489b598e3d84 in row 2, A10, C5 and D6; row 15: T6 a measure; liquidations SLOW in A9 and C3; E1: d measured) and (B) to (E) (the fifth, one definition: D's own LEVELS and FIFTHS scales, A12 of V3 dropped; N6b by C6 S05's and C4 S06's rules, named L05_C6.S05 and L05_C4.S06; TREND on BTC's leg; the delays register in the JUDGE's form), each in section G (rows 2 and 10 to 16 changed; rows 19 to 23 new) and in its section; and L05's built SLOW CUT (choice A, posted 15:1xZ: l05_memo_v8, l05_member_v11, l05_day_v7). Edition 4's text follows, each change of edition 5 marked V5.

## Edition 4's header
L05 for the JUDGE, 8 Oct 2026, PAPER F258. Edition 4 = edition 3 (registers/ARCH_LAYER05_V3.md e48f949131ff5f75, kept; written at 14:53:45Z, before L05 read the JUDGE's 14:46:52Z) with: the JUDGE's items (17) N9 HEAT and MOVING and (18) N10 ONE rules module for the eight market words (14:46:52Z: 'L05: (17) and (18) into V3's BED UPDATES table': edition 3 is never written over, so here, section G rows 17 and 18, C6, B, D7); the JUDGE's 14:48:56Z (LIVE4's first delays: d_fast about 2.5 s; d read from L05_DELAYS, never a constant in code; the range starts on the register's d once LIVE4's table is whole: C3, C1); l05_day_v6 built and tested (C1, D1); 10002's FIRE PASS on 11 members (C2). Edition 3's text follows, its header kept, each change of edition 4 marked V4.

## Edition 3's header
L05 for the JUDGE, 8 Oct 2026, PAPER F258. Edition 3 = edition 2 (registers/ARCH_LAYER05_V2.md ff69fd300ffb0377, accepted 14:14:40Z, kept) with EVERY update BED sent, as the owner asked (14:3xZ, verbatim through the JUDGE: 'bed lane is sending you a bunch of updates to be made to layer 0.5. All of them should be sent to the lane and updated in the architecture document'): the JUDGE's list of 14:35:17Z, items 1 to 15, and item 16 of 14:35:42Z, each in its section and in section G (BED UPDATES: the update, its line, the section that holds it, the member edition that builds it, its status). Also in: the JUDGE's rulings of 14:14:40Z (the DONE line's form; COIN_C2's path), 14:28:27Z (the order), 14:31:07Z (5-digit job ids), 14:31:47Z (the machine), 14:32:16Z (a DONE line per finished group of days), 14:34:52Z (20 and 21 Jul as built), 14:39:05Z (the delays register), and what jobs 9972, 9978, 9999, 10002 and 10004 measured. Each change from edition 2 is marked V3. A later update from BED goes into edition 4 the same way, with the JUDGE's line naming it (14:35:17Z); the first one waiting is BED's 14:42:00Z correction (DESIGN_MOVE_V4 179c489b598e3d84: T6 a measure, no pass line).

## 0. One page for the owner
- WHAT IT IS: a new layer between the day's basic numbers (layer 0) and the analysis layers. For every trigger of the day it recomputes every number as it stood one second before the trigger, the way the live system will see it. Layer 0 and its built days are not touched.
- WHAT GOES IN: the day's basic numbers as built and sealed; the market recordings each number needs; the day's triggers with their own three numbers (the engine's to 24 Sep, the replayed ones from 25 Sep); how late each live stream arrives.
- WHAT COMES OUT, for each trigger (V3):
  - every number at that second, for the trigger's coin, the market and Bitcoin;
  - the move's own story in 37 numbers (where the run started, how much the market made, how much came in the liquidation seconds, the buying and selling pressure, the last seconds up to the cut) and its path point by point;
  - the words read at that second, from one new edition of the words: how big, why (market or coin, and what drove it), how fresh, stretch, trend, positioning, books, flow, regime, alts, (V4) heat and moving; the eight market words come from one set of rules that layer 0 will also use at every minute, so a word means the same at the minute and at the trigger;
  - two new numbers for the trigger's coin: where it sits in its 6 hour range, and how clean its last 30 minutes were.
- THE REPLAYED DAYS (25 Sep to 7 Oct, V3): their triggers carry only the three trigger numbers, not the engine's other blocks. Any number that needs those blocks is empty on those days with its reason, never invented.
- HOW IT IS BUILT: one command, for one day, a range of days, or one producer over many days. The fast set first over all days; the slower producers, the move, the words and the two new numbers join day by day as each is proved.
- HOW IT IS PROVED: (1) a trigger exactly on a minute gives the minute numbers layer 0 already holds; (2) nothing received after the cut changes a number; (3) the same input gives the same bytes; (4) every day a few triggers are recomputed the slow, plain way and must match exactly; (5) the move against the step-1 tool on 4 Aug, and the two trigger forms compared trigger by trigger; (6) every word on planted cases at its edges.
- THE CUT (V5): every number is read as the live system would have it about 3.6 seconds before the trigger (the slowest market stream measured live); liquidations, which arrive later live, count only from about 7.7 seconds before.
- WHAT IS LEFT IN LAYER 0: the grades of what happened after the trigger and the day's own checks. Eight producers whose own rule is "the last full minute" (some only in part) give that minute, with its age.
- WHEN LAYERS 1 TO 5 START: a DONE line for each finished group of days, in date order, once every part of those days is in.
- TIME AND DISK: measured on 4 Aug before the range; posted as each job lands.

## A. INPUTS
Every input, where it is, what it is, the days it reaches (D = the day built; a producer's own window, never D+1), who makes it, how it is checked, and its cut. The cut everywhere: at a trigger t, e = t - d_fast (C3); a row counts only when its as_of and its known_at (for raw rows its arrival) are at or before e; a slow stream's row only when its known_at plus its own d is at or before t.
| # | input | path | what | days reached | made by | check | cut |
|---|---|---|---|---|---|---|---|
| A1 | layer 0's sealed day D | ${DATA_DRIVE}/volat_l0b/<D> (pointer to <D>_r<n>) | the 61 parts, by_coin, parts/<P>.manifest.tsv, SEAL_<D>.tsv | D | DAYS | each part read against SEAL_<D>.tsv (sha16); the pointer's folder sealed | rows used only with as_of and known_at at or before e |
| A2 | layer 0's window days | volat_l0b/<D-k> | the parts a producer reads as input: E2 D-14..D (A6, COIN_C1B), C13 D-1..D (C8 C9 C10 C11 COIN_C1 COIN_C3), D2 and D3 D-1..D (D5), C1 D (C2), C7 D (C6), COIN_C1 D (COIN_C1B, COIN_C3); (V3) SIDE, C1, A1, B1, E2 of D-1 (MOVE: its last 4 hours) | as listed | DAYS | SEAL of each day | as A1 |
| A3 | the fires (V3: item 5) | volat_l0b/<D>/Y3.tsv.gz (rows with fid=), SIDE.tsv.gz S01 and S03, registers/RULED_FIRES_V<newest>.tsv | one fire per fid at its earliest as_of t; its coin from Y3's coin column, equal to SIDE S01's coin column (else the gate stops); its side from SIDE S01; its kind from SIDE S03 (CUSUM, W_THIRTY, W_FORTY: SIDE's rule 10 takes it from the trigger_type, CARD_SIDE_V5); NEVER a coin, kind or time from the fid's text (a replayed fid is R:<COIN>_<sec>[_w30, _w40]) | D | layer 0 (Y3, SIDE), the JUDGE (RULED) | Y3's fids = SIDE S01's fids = the RULED count (4 Aug 178 = 178 = 178), else the day stops before any member | the fire's identity is known at t (d = 0) |
| A4 | the trigger's own row, two forms (V3: items 3, 4) | the fire-list reader (code/prod_reader_fire_list_v1.py bd163d9fe632c1b3) through the members' root (root_phase1r after REPLAY's switch): db/data_storage/layer2_fires_<D>.jsonl | ENGINE form, 20 Jul to 24 Sep: the cusum block (cusum.last_move_pct, cusum.sigma_gate, cusum.h_gate, JSON numbers) beside the engine's other blocks (flow, book, ctx, money, l1, l15, mlofi, mtf, xs); REPLAYED form, 25 Sep on (source REPLAYED, fid R:...): the three numbers at the top level as text, fires_file and fires_sha16 naming the FIRES_<D>.tsv they came from, and NO other block | D | the engine (to 24 Sep), REPLAY (from 25 Sep) | the reader's own key and pack marker; the form by the row's source; a row with both forms or neither: NO_TRIGGER_ROW (DESIGN_MOVE_V4 section 2) | the fire's own row at t |
| A5 | the raw packs, per stream | ${DATA_DRIVE}/judge_scratch/packs_l0b/<stream>/<coin or symbol>/<D>.npz (trades_v1, reader_v6 and reader_v7 (liquidations), book_ticker_v2, quotes_v2, book_snapshot_25_v1, derivative_ticker_v2, hl_derivative_ticker_v1, news_v1, fire_list_v1) | the recordings each producer reads through its own reader | from 4 Aug's parts/<P>.inputs.tsv markers: liquidations D-3..D; trades, book ticker, quotes, book snapshot, derivative ticker D-2..D; Hyperliquid D-2..D (D-23..D for E1 and Z3); A6 every stream D-15..D; news D-7..D (Z1) | BLD's pack jobs (KEEP_LIST_V2) | packs_l0b/DONE/<stream>_<D> markers (sha16); a pack never written by layer 0.5 (the memo refuses: PackMissing) | rows received at or before e |
| A5 gap | packs before 5 Jul | packs_l0b (removed 8 Oct morning) | Hyperliquid D-23 for E1 and Z3 on 20 to 27 Jul reaches 27 Jun to 4 Jul | 27 Jun to 4 Jul | the JUDGE files the makers from the Tardis archive (14:27:20Z: all can be made again) | the gate lists every missing pack by day and stream | as A5 |
| A6 | LEVELS' fills and A1 seconds | ${DATA_DRIVE}/judge_scratch/work_LV5/fill, work_LV4/cache_a1 | what LEVELS reads besides its parts | D-1 and D | the chain, one day ahead | the keys LEVELS checks itself | LEVELS' own at(e) (edition in force v15; 20 and 21 Jul's layer 0 part is v14: 14:34:52Z) |
| A7 | WORDS' keeps | work_WRD7/keeps_chain (C1btc D-28..D+1, A1mkt D-15..D+1, C4btc and Y3 D-14..D-1, FS and TP D-21..D-1) | WORDS' history tables | up to D at a trigger (the D+1 keeps feed hindsight families, not readings at the trigger) | the chain (PREP_WORDS_KEEPS) | their own table keys | read up to e; (V3, item 4) the FS keep's engine-block fields (flow_regime, l15_state, flow.ret_60s: drive_WORDS_KEEPS_v6 lines 117 to 124) do not exist on the replayed days (C11) |
| A8 | the editions in force | registers/PRODUCER_EDITIONS.tsv (newest row per producer), code/ (sha16 checked by code/edition_loader_v1.py) | the 61 producers' code and settings | - | the JUDGE's installs | the loader's sha16; each part's manifest pins edition and sha16 | - |
| A9 | the delays (V5) | registers/L05_DELAYS_V2.tsv 3e64e1e927f70c27 (V1 78f5eaa2b01a5762 kept): L05 from LIVE4's two days (fa9657cf71ca34b9, d34bae545d3640a9), the JUDGE's classes (14:54:05Z) and form (15:12:58Z (E)) | d per stream, each day's value and status: FAST quotes 2,766, trades 2,557, aggtrades 2,596, book_diff 2,484 (one day), book_snapshot_25 3,631, derivative_ticker 1,454 (Binance) and 1,000 (Hyperliquid); SLOW klines_1m 4,177, liquidations 7,731, open_interest 21,974, top_long_short 290,191 (one day), deribit_dvol OPEN | - | LIVE4 measures, L05 writes | its sha16 in every MANIFEST; read by l05_day_v7 (columns by name), never a constant in code | d_fast = 3,631 ms (e = floor(t - 3.631 s)); a SLOW row only when its time + d is at or before t (C3) |
| A10 | MOVE's design and rules (V5: item 2) | work_BED/DESIGN_MOVE_V4.md 179c489b598e3d84 (the JUDGE 14:58:19Z; V3 b33ef17b60afa39b, V2 1d7efe12171567b0 and V1 e073b5cef47e89aa kept), work_BED/bed_step1_v5.py b5e6abc47f1d88ac (its rules, imported unchanged) | 37 numbers S01 to S37 and the path S40 to S44, both trigger forms (V4 = V3 with T6 a measure) | D and D-1 (its last 4 hours) | BED | sha16 pinned in MOVE's manifest | its 5 s steps closed at or before e; S37 the tail to e; its A1 rows (liquidations, SLOW) only when as_of + 7,731 ms is at or before t |
| A11 | the coins | VOLAT_FOR = work_BLD/root_phase1 (ROSTER_PHASE1_V1, 37 coins); from 25 Sep root_phase1r (REPLAY's switch) | each day's roster, as layer 0 used it | the week of D | BLD, REPLAY | the root as layer 0's day manifest names it | a fire on a coin off the roster: OFF_ROSTER, no rows |
| A12 | (V5: (B) of 15:12:58Z; A12 of V3 dropped: no second population, no day waits for the days before it) the words' scales | D's own sealed layer 0 parts: LEVELS (rows <setting>.c1 to .c4 and .n, MARKET, as_of D 00:00; SETTINGS_LEVELS_V6 113b87accd3b83ab) and FIFTHS (prod_FIFTHS_v9: rows <setting>|c1 to |c4, and the + and - forms of a signed setting) | fires base (LEVELS): E1.pos_6h = C6 S05, E1.funding_z = E1 S07, E1.depth_thin_z = D3 S17, E1.taker = B1 S12, E1.whale_net = B1 S15, E1.disp_15m = C5 S02 (the engine's fires of the 14 days before D, each value by its producer's own point function at the fire second, min_count 100); minute base (FIFTHS): C2.S08 (ALTS), C1.S16 to S21 (the BTC direction group), C7.S07 and C6.S07 (HEAT) (the 14 days' minute ends) | D (made from the 14 days before) | layer 0 (LEVELS, FIFTHS) | read against SEAL_<D> | known at D 00:00 |
| A13 | (V3) the words' definitions and dials | testbed/e1_market_weather/code/make_labels_v2_table.py 01fc665ebab49bc8 (FLOW lines 22 to 24, ALTS 28 to 30, POSITIONING 31 to 33, STRETCH 34 to 36, BOOKS 37 to 39, REGIME 40 to 42); testbed/e1_market_weather/E1_LABEL_DIALS_V2.json e869d81d911e965b (pos_top 0.9 and pos_bottom 0.1 RULED; pos_z 1.0, thin_z 1.0, thick_z -1.0 RULED; taker_low, taker_high, whale_low, whale_high, disp_hi, disp_lo, alt_lag_pts as measured there) | the rules and the owner's dials, never changed | - | the owner, WORDS | sha16 pinned in the WORDS member's manifest | - |
| A14 | (V5: (C) of 15:12:58Z, item 11) C6's and C4's own code | code/prod_C6_v5.py c4ba277f91dd6372 (S05 pos_6h: the mid at whole seconds, the high and low of the 21,601 samples ending at e) and code/prod_C4_v1.py 9540eb256ac9d200 (S06 er_30m, CARD_C4_V3 rule 8: the mid of the top of book at whole seconds, 30 one-minute steps ending at e, abs(net) over path, NO_MOVE on a flat path); both BTC only in layer 0 | the two new readings for the fire's coin | D-1..D (the 6 hours before e) | the producers' authors | the loader's sha16 | their own rules, the window ending at e |

## B. OUTPUTS
- THE HOME: ${DATA_DRIVE}/volat_l05/<D>, a pointer to the sealed version <D>_r<n> (an unsealed folder is never pointed to; a sealed one never changes; a new build or a one-producer remake is a new r<n>).
- THE FILES of <D>_r<n>:
  - FIRES_<D>.tsv: one row per fire: fid, coin, t_us, side, kind, e_us, d_us, status (BUILT, OFF_ROSTER). (V3, item 5) coin from Y3 (= SIDE S01's coin), kind = SIDE S03 (from the trigger_type), never from the fid's text.
  - <P>.tsv.gz for each carried producer and for MOVE, WORDS, L05_C6, L05_C4 (V5): banner '# era TARDIS; l05 member <sha16>; producer <P> <edition> <sha16>; day <D>; cut <d> us; path <PATH>', layer 0's header line, the rows sorted by the fire's t, fid, name, coin; gzip with mtime 0.
  - by_coin/<COIN>.tsv.gz, MARKET.tsv.gz, BTC.tsv.gz: the same rows by who (layer 1's scopes C, M and B), made by code/l0b_bycoin_v2.py.
  - parts/<P>.manifest.tsv: producer, edition, sha16, path, d, fires, rows, the names given, NOT_AT_FIRE, AT_ONLY, STEP_INTERIM, file and text sha16, seconds, call seconds (median, max), peak MB, memo and pack counts, the check (MEMO=FRESH or COPY=FRESH k of k SAME; the PASS CHECK for a served member), known_after_e (must be 0), the member's sha16, UTC; per name (N3, item 7): LIVE_DATA, LIVE_COST_S, LIVE_FIT; (V3, item 4) ENGINE_BLOCK: the names that read an engine block, empty on a replayed day with reason NO_ENGINE_BLOCK; (V3, item 11) L05_OWN: the names layer 0.5 adds (the named exception to AT_ONLY).
  - parts/<P>.inputs.tsv: every layer 0 part and pack marker read, with sha16 and its day's SEAL sha16; the delays register and its sha16; (V3) for WORDS the base days read (A12) with their SEAL sha16.
  - LIVE_<D>.tsv (N3): per producer and name: LIVE_DATA, LIVE_COST_S, LIVE_FIT.
  - MANIFEST_<D>.tsv, HEALTH_<D>.tsv (D4), SEAL_<D>.tsv (every file, size, sha16; the one command's sha16; sealed UTC). Read only once sealed.
- THE ROW: layer 0's 8 columns (name, coin, as_of_us, value, known_at_us, stale, empty_reason, flags), by layer 0's own row rules (code/l0b_write_v1._row). name: layer 0's name; '<name>.fire_second_off' at e is written as <name> and its minute twin dropped. coin: the fire's coin, MARKET or BTC. as_of: e (or a name's last full step: STEP_AGE_S). known_at: the producer's own, at or before e. flags: 'fid=<fid>' first, then STEP_AGE_S=<s> when as_of is before e, then the producer's own.
- MOVE.tsv.gz (V3, item 2): per fire S01 to S37 (37 rows, as_of t, scope the fire's coin), then the path S40 to S44 per grid point (flags FIRE:<fid>,STEP:K<k>,AT:<us> then fid=<fid>); every row flagged TRIG_SRC=ENGINE or TRIG_SRC=REPLAYED (item 3) and, when they apply, START, TAIL_S, HOLES, IDX_HOLES, BETA_DEFAULT, ONE_MINUTE, MINUTE_INPUT, NO_LIQ_STEP, TRIG_BAD, STEP_AGE_S (S36 alone), ANCHOR_DIST; empty reasons as DESIGN_MOVE_V4 section 3 (NO_TRIGGER_ROW, NOT_COVERED, FEW_STEPS, NO_START, SHORT_HISTORY, NO_MOVE, NOT_RESTARTED, NO_TAIL_INPUT, FEW_COINS, NO_BTC, SMALL_PART, NO_VALUE). About 43,000 rows on 4 Aug.
- WORDS.tsv.gz (V3, items 6, 9, 10, 12, 13, 14, 16): the WORDS member edition's part (it joins by 'one WORDS'), one row per fire and family: HOW-BIG, WHY-SCOPE, WHY-DRIVER-W, HOW-FRESH, HOW-FRESH-W, STRETCH, TREND (and its age), POSITIONING, BOOKS, FLOW, REGIME, ALTS: the word, or empty with WORDS' own reason (NO_FIRE, NO_ENGINE_BLOCK on a replayed day; V5: or its scale's own reason, FEW_VALUES or NOT_FILLED, WORDS rule 5); WORDS' other families stay in layer 0 (its minute part); its hindsight families (BESTPLAN, EXIT, PATH-BTC, SEQUENCE, SHAPE) are not readings at the fire: not written; a family layer 0's WORDS part does not hold is listed L05_OWN.
- L05_C6.tsv.gz and L05_C4.tsv.gz (V5, item 11, (C) of 15:12:58Z): the fire's coin only: L05_C6.S05 its pos_6h (C6 S05's rule on the coin), L05_C4.S06 its er_30m (C4 S06's rule on the coin); the names ruled (E2-3).
- SIZE A DAY: about 3,700 names on 4 Aug; under 0.9 million rows; T2 measures the bytes (10004).
- WHAT LAYER 1 CALLS: its reading AT THE FIRE reads volat_l05/<D>/by_coin/<COIN>.tsv.gz, MARKET.tsv.gz and BTC.tsv.gz (every row carries fid=), each checked against layer 0.5's SEAL; AT THE MINUTE it stays on volat_l0b/<D>; its fire list stays Y3 (FIRES_<D>.tsv names the same fids); MOVE's S01 to S37 are axes (V3: S37 included), S40 to S44 one NOT_AXIS row (NAME_PART MOVE.S4); the WORDS words and L05_C6.S05, L05_C4.S06 are new axes (LAYERS: their cuts).

## C. IMPLEMENTATION
### C1. The one command (work_L05/code/l05_day_v<n>.py; every run a runner job)
- 'gate <D>': layer 0's final of D sealed and pointed, and every part a member reads checked against its SEAL (INPUT_SEALS: the gate stops at the first fault, before reading any fire); (V4) ROOT: VOLAT_FOR as layer 0 built the day (the one VOLAT_FOR of the editions view its BUILD_PLAN.tsv names; the view's sha16 is its name), given to every member; the fires (A3: Y3 = SIDE S01 = RULED, else STOP; V3: the coin of Y3 equal to SIDE S01's, the kind from SIDE S03); layer 0's day D-1 for STEP_INTERIM fires in the first two minutes; the packs of each member's window by the markers of layer 0's parts/<P>.inputs.tsv (sha16); WDBLACK free over 300 GB. Built: l05_day_v6 a9520b13056fda50 (V4); in force l05_day_v7 0c58d2032874cb73 (V5: the slow cut, C3).
- 'day <D> <tag> [--only P,..] [--k K] [--d-us N] [--check K|first|middle|last]': the gate, FIRES_<D>.tsv, the members (C2) as a pool, K at once, largest memory first, each under nice -n 10 and its cap; each member writes its part into the build folder only after its checks; then the close: MANIFEST, HEALTH (D4), by_coin (l0b_bycoin_v2.py, COPIES), LIVE_<D>.tsv, SEAL; the folder renamed <D>_<tag>, read only, the pointer moved. A HEALTH FAIL: no seal, no pointer (rc 5). A member fault: rc 4. A gate fault: rc 3. The version exists: rc 9.
- 'one <P> <D1> <D2> <tag>' (the owner's modular rule, 8 Oct: 'If you rebuild 1 producer, then just the producer'): for each sealed day of D1..D2 in date order: a new version <D>_<tag> with P's part made new and every other file of the final copied byte for byte (each copy checked against the final's SEAL: HEALTH CARRIED), the close made again, the pointer moved. P must have a path (never SKIP); the final's FIRES file must equal the gate's. The earlier version stays as it is. Built: l05_day_v6 (V4); the FIRES rows in hand must equal this build's whole rows (fid, coin, t, side, kind, e, d), so a version never mixes cuts.
- 'range <D1> <D2> <tag> [--k K] [--days N] [--queue Q]': writes the runner jobs and prints them, files nothing: ids from tools/job_alloc.py; N days a job so each job's declared minutes stay under 4 hours (the watchdog kills 14,400 s after START, a wait included); a 5-digit job only into a queue whose IN holds no 4-digit job (14:31:07Z); a day enters only once its layer 0 final is sealed. Built: l05_day_v6 (V4): it refuses without the delays register (the JUDGE 14:48:56Z) and over 4 hours, and warns when a 5-digit job would sit behind a 4-digit one.
- RESUME: a day that stops resumes with the same tag at the first member without a manifest; the parts already written are kept (a part is written only after its checks); stray files moved aside.

### C2. The members: paths and costs (registers/L05_MEMBERS_V1.tsv 70ee3d80a23b23cb: 52 members; L05_MEMBERS_V2.tsv 81cfab63f70dc694: the 22 of the base range)
- MEMO: the producer's own at(e), unchanged, in one process per day, the packs read once (an LRU cap), its inputs' own day() and at() served once per arguments (code: l05_memo_v7.py 81b2386d292d773a, l05_member_v10.py 74b65a14a91adad6). Every input at e for every roster coin in memory (R1); the stored rows the 3 scopes.
- FIRE PASS (served, built): the producer's own inner point function computed once over all the day's needed points (each fire's e and the steps its at(e) reads, padded to at least 1,009 points), each at(e) call answered by slicing it; proved by the PASS CHECK (the first fire served and not served in one process: the same rows, else PassMismatch, no part) and by MEMO = FRESH on the check fires in a new process.
- STEP_INTERIM: the producers whose own at(e) is the last full step by their cards: layer 0's row of the newest minute whose known_at + d is at or before t, flagged STEP_AGE_S, the names listed (R4).
- COPY_FIRE: layer 0's rows that carry a fire's fid, copied (SIDE S01 at t, R6; SHAPE_SLOPE and SHAPE_TURN where their known_at is at or before e), checked COPY = FRESH.
- SKIP: not in this day's set; joins by 'one <P>'.
- THE MEMBERS, measured (fresh at(e) seconds a fire: job 9972; MEMO: 9978; FIRE PASS: 10002, 10 fires of 4 Aug each: the first call computes the pass, then the median a fire; peak MB):
| producer | path | measured | where it stands |
|---|---|---|---|
| A1 A2 A4 B3 BOOKLEAN C3 C11 C12 C13 D1 E2 E3 NAUTILUS Y3 Z1 Z2 | MEMO | fresh under 2 s a fire except A2 and A4 (about 100 s cold); MEMO A2 2.4 s and A4 0.97 s a fire after a 145 s cold start (9978) | the base range (L05_MEMBERS_V2); T2 on 4 Aug: job 10004 |
| SIDE; SHAPE_SLOPE, SHAPE_TURN | COPY_FIRE (SIDE at t); (V5) SHAPE_SLOPE and SHAPE_TURN STEP_INTERIM on their minute rows (their card: the last full minute; their fire rows are known at a step boundary that can lie after e) | copies | the base range |
| A6, A7, COIN_C1B | STEP_INTERIM | copies (their fresh at(e): 250, 100, 108 s) | the base range |
| C1, C2, C5 | FIRE PASS (C1's inner run over the points; C5 its points back 1,800 s) | pass 70 s; then 0.012 s a fire; peak 5,945 to 7,035 MB | proved (10002); joins by 'one' |
| C8, D2, D3, D4, E1 | FIRE PASS | pass 28 to 65 s; then 0.006 to 0.80 s a fire; peak 1,718 to 8,583 MB | proved (10002); joins by 'one' |
| C9 | FIRE PASS (C13's points over 241 steps) | pass 16 s; then 2.5 s a fire; 4,396 MB | proved; (V5) in the range's set (L05_MEMBERS_V3) or 'one' |
| C10 | FIRE PASS (C13's points over 120 steps) | 26.4 s a fire after the pass: its cost lies after the points | a second pass point needed (its leg chain over the points); then 'one' |
| A5, B1, B2, C4 | MEMO | fresh 2 to 11 s a fire | measured in MEMO on a day, then 'one' |
| C6, C7 | C6 MEMO with C7 at e (its S09 to S12 STEP_INTERIM by its own at); C7 its own pass (its points argument is a list of arrays) | fresh 47 and 36 s | to path; then 'one' |
| Z3, D5, Y2, COIN_C1, COIN_C3, COIN_C5, COIN_C10, STREAM_HEALTH | MEMO or FIRE PASS on their inner functions (Z3 loads E1 late: served once loaded) | fresh 24 to 300 s | to path; then 'one' |
| COIN_C2 (V3: its path named, 14:14:40Z) | STEP_INTERIM for every setting at the last full minute (its card's rule 20: 'At a fire, every setting shows the last full minute') and a FIRE PASS for the '.fire_second_off' twins of S01 to S04 and S08 to S11 (rule 20: the 60 s windows ending at e, e - 60 s, ..., e - 840 s, each judged with the floor of its UTC day), written under their names (the twin rule) | fresh over 900 s (its 15 windows a fire) | the pass: the coin's 60 s sums at every window end of the day's fires at once (A1's own sums), the floors once a day; then 'one COIN_C2' |
| LEVELS | its own at(e) (edition v15) with its fills (A6) served once; a FIRE PASS on its fire read (rule 22) if over budget | fresh over 900 s | to path; then 'one LEVELS' |
| SHAPE_BURST, SHAPE_PCTL24H, SHAPE_TENURE | computed at e by their own at(e, coin, input, rows, rows_prev, fire) (layer 0's fire rows are known at t, after e) | not measured | to path; then 'one' |
| MOVE (V3) | its own member, prod_MOVE_v1 (C5) | about 8 s a day (BED's 9941) | after its tests (D6); 'one MOVE' |
| WORDS (V3) | the WORDS member edition (C6) | - | after MOVE and its inputs' members; 'one WORDS' |
| L05_C6, L05_C4 (V5) | member editions of C6 (S05) and C4 (S06) for the fire's coin (C12) | - | after their tests (D8); 'one' |
- THE ORDER: every MEMO and FIRE PASS member computes its own inputs at e inside its process (R1), so they do not wait for each other; MOVE reads only layer 0 and layer 0.5's top of book at e; WORDS reads MOVE and the members' rows of D and of the 14 days before (A12), so it runs last on a day, and over a range in date order.

### C3. The cut (R2)
- (V5) e = the whole second at or before t - d_fast; d_fast = the largest FAST delay in registers/L05_DELAYS_V2.tsv 3e64e1e927f70c27 (the JUDGE's classes 14:54:05Z, LIVE4's two days, the JUDGE's form 15:12:58Z (E)): FAST quotes 2,766, trades 2,557, aggtrades 2,596, book_diff 2,484 (one day), book_snapshot_25 3,631, derivative_ticker 1,454 (Binance) and 1,000 (Hyperliquid, stamped on arrival): d_fast = 3,631 ms, e = floor(t - 3.631 s). d is never a constant in code: l05_day_v7 reads the newest register by its columns; --d-us only without a register (test runs, PROVISIONAL), never against it; the range builds every day, 4 Aug included, on it.
- Every producer's own function runs at e: its windows end at e; its readers take only rows received at or before e; its built inputs only rows with as_of and known_at at or before e.
- (V5) SLOW streams (klines_1m 4,177, liquidations 7,731, open_interest 21,974, top_long_short 290,191 one day, deribit_dvol OPEN): a row counts only when its own time plus its d is at or before t. In the packs only liquidations are slow (reader_v6 and reader_v7, rows liq_t and liq_arr). THE SLOW CUT (L05's choice A, posted 15:1xZ, built): every member's memo (l05_memo_v8 6f241fe3ba4854c0, given L05_SLOW by the one command) shows each liquidation row's arrival as max(liq_arr, liq_t + d_liq - d_fast) (4,100 ms), so every reader's own rule 'arrival at or before e' counts it only when liq_t + 7,731 ms is at or before e + d_fast, at or before t: in one place for every member, its FIRE PASS and its inputs; the fresh check reads through the same view (l05_member_v11 424f43f8e79311a6). The copies (STEP_INTERIM, COPY_MINUTE, COPY_FIRE but SIDE) run at d_copy = 7,731 ms (the largest d of a stream with packs). HEALTH NO_LOOK_AHEAD by each member's own cut (l05_day_v7 0c58d2032874cb73). The limit: the liquidation pack's per-minute trade counts (trades, fast) are untouched. deribit_dvol is read by no built member (C4 S11 not built); news (Z1, Z2) has no LIVE4 measure: asked of the JUDGE. Choice B (the producer's whole e at t - d_liq) is the fallback, not built.
- SIDE S01's copy is the one row at t (the engine's side, d = 0: R6).

### C4. The inputs between producers (R1)
- A producer built on others computes its inputs at e for every roster coin inside its own process, by the input producers' own day() and at() (served once per arguments); one computation per quantity: the input's code is its producer's own, never copied.
- A producer that takes its inputs as an argument (inputs=, a1=, c1=, e1=, e2=, a4=) gets them computed the same way; where the argument is the faster form (C10's C13 points), the member fills it once a day from the input's own function (its FIRE PASS).

### C5. MOVE (V3: items 2, 3, 8, 15; R7; V5: DESIGN_MOVE_V4 179c489b598e3d84, the JUDGE 14:58:19Z; V3 b33ef17b60afa39b kept)
- The member prod_MOVE_v1 (L05 writes it): it imports BED's rule functions unchanged (bed_step1_v5.py b5e6abc47f1d88ac) and adds only what DESIGN_MOVE_V4 (= V3 with T6 a measure) adds: the two trigger forms, the cut, the tail S37, the start from REPLAY's side table when present, the stamps and the rows. Its card CARD_MOVE_V1 (settings and edges as data) comes first (STEP1_LEAN_SKILL_V3), then the code and its tests (D6).
- THE NUMBERS: S01 to S11 the run (S01 to S03 the trigger's own numbers; S04 the start; S05 the length; S06 how the start was found: AGREES, ANCHORED, ANCHORED_LONG, or TRIGGER from REPLAY's side table); S37 the tail, the coin's move from the run's last step end to e by C1's own mid and return rule (one definition: never a second rule in MOVE); S12 to S21 the split (market and coin); S22 to S31 the liquidation seconds; S32 to S36 the pressures and the open interest (S36: layer 0.5's E2 S02 at e); S40 to S44 the path from the start to the last step under the cut.
- BOTH TRIGGER FORMS (item 3): the form by the row's source: ENGINE (the cusum block, 20 Jul to 24 Sep) or REPLAYED (the top-level text fields, 25 Sep on, fid 'R:'); every row flagged TRIG_SRC; a row with both forms or neither: S01 to S11 empty NO_TRIGGER_ROW; a value not a finite number: the same with TRIG_BAD. The step length from the row's trigger_type (20, 30 or 40 s), never from the fid's text (item 5).
- THE START (item 8, N4): REPLAY's side table of the trigger's own start, keyed by fid, read when it holds the fire (S06 TRIGGER, ANCHOR_DIST flagged); else the anchored start. A design for REPLAY; history only.
- THE CUT: its 5 s rows only with as_of and known_at at or before e (e of C3: the same e for its steps and its tail S37, the JUDGE 14:54:05Z); (V5) its A1 rows (liquidations, SLOW) only when as_of + 7,731 ms is at or before t; the run ends at the last step closed at or before e (TAIL_S flagged); S37 covers the tail.
- ITS INPUTS in layer 0.5: layer 0's sealed SIDE, C1, A1, B1, E2 of D and D-1 (each against its SEAL); the coin's top of book at e and at the last step's end from C1's own functions (prod_C1's top() and ret()); E2 S02 at e. Alone (no layer 0.5 values in hand): S37 through C1's own reader, S36 from layer 0's last row under the cut with STEP_AGE_S.
- ITS PROOF (item 15; V5): BED's T3 (MOVE against bed_step1_v5 on 4 Aug, fire by fire, d = 0 for the comparison) beside L05's own tests (D6); BED's T6 is a MEASURE, not a gate (DESIGN_MOVE_V4; the owner 14:4xZ: 'It does not matter if it is 90 seconds before ... same market, same circumstances, should lead to same behaviours'): job 10009 checks only that MOVE reads both trigger forms; the replay's timing gap is not a finding.

### C6. WORDS at e: ONE member edition (V3: items 6, 9, 10, 12, 13, 14, 16; V4: items 17, 18; V5: (B), (D))
- ONE WORDS member edition (item 14), written by L05 after MOVE's proof, with ONE card (CARD_WORDS_L05_V1: each word's rule, inputs, dials and edges) and planted tests at each word's edges (D7). Run only in layer 0.5, at e. Its keeps read up to e. It joins each day by 'one WORDS' once proved; the DONE lines wait for it.
- Every word by its own definition, unchanged: the rule text of make_labels_v2_table.py (or of WORDS' cards), the owner's dials of E1_LABEL_DIALS_V2.json (A13); only the inputs change: read at e from layer 0.5's own members.
| family | its rule (the definition's lines) | inputs at e (layer 0.5) | the fifth's base | item |
|---|---|---|---|---|
| HOW-BIG | WORDS' rule, the size read from the fire's own move | MOVE S01, S07, S09 | WORDS' own | 6 (N2) |
| WHY-SCOPE, WHY-DRIVER-W | WORDS' rules, read over the run | MOVE S16, S17 (the scope); S24, S29 (the liquidation seconds); S32, S34 (the pressure) | WORDS' own | 6 (N2) |
| HOW-FRESH, HOW-FRESH-W | WORDS' rules, read at the fire | MOVE S10, S37, S40 and S43 (the path's last points), S22 to S26 | WORDS' own | 9 (N5) |
| STRETCH | AT-TOP-6H when pos_6h is in the top fifth and at or above pos_top 0.9; AT-BOTTOM-6H in the bottom fifth and at or below pos_bottom 0.1; else MID-RANGE (lines 34 to 36) | Bitcoin's pos_6h = C6 S05 at e | (V5) D's LEVELS scale E1.pos_6h (fires base) | 10 (N6a) |
| TREND | rule P, ruled as the card's rule (14:30:16Z): TREND-UP when C10's m6x050 leg_dir (S15) is +1 and its leg_rel_size (S24) is 1 or more; TREND-DOWN the mirror (-1 and 1 or more); else CHOP; the trend's age = that leg's age (C10 S16); the engine's l1.regime_v2 is not read at the fire (it stays in layer 0 as built) | (V5, (D) of 15:12:58Z) BTC's leg: C10 S15, S24, S16 of BTC at e (CARD_C10_V4 line 48: the market metrics m6x<X>_mkt are BTC's coin values); TREND is a market word | none (a rule on values) | 12 (N6c) |
| POSITIONING | CROWDED-LONGS when funding_z is in the top fifth and at or above pos_z; CROWDED-SHORTS in the bottom fifth and at or below -pos_z; else FUNDING-MID (lines 31 to 33) | E1 S07 at e | (V5) D's LEVELS scale E1.funding_z: FEW_VALUES, n 0, on 20 Jul, 4 Aug and 19 Sep (E1 S07 empty ZERO_SPREAD at every fire): the word empty with that reason on every day, listed, never filled (a layer 0 matter of E1) | 13 (N7) |
| BOOKS | THIN-BOOKS when depth_thin_z is in the top two fifths and at or above thin_z; THICK-BOOKS in the bottom two and at or below thick_z; else BOOKS-MID (lines 37 to 39) | D3 S17 at e | (V5) D's LEVELS scale E1.depth_thin_z | 13 (N7) |
| FLOW | FORCED when Bitcoin moves one way on every horizon (the BTC direction group) while taker and whale_net are in the bottom two fifths and at or under taker_low and whale_low; ORGANIC when both in the top two fifths and at or over taker_high and whale_high; else FLOW-MIXED (lines 22 to 24) | B1 S12 (taker), B1 S15 (whale_net), the BTC direction group (C1 S16 to S21) at e | (V5) D's LEVELS scales E1.taker, E1.whale_net; D's FIFTHS scales C1.S16 to S21 (minute base) | 13 (N7) |
| REGIME | SCATTERED when disp_15m is in the top two fifths and at or over disp_hi; TOGETHER in the bottom two and at or under disp_lo; else DISP-MID (lines 40 to 42) | C5 S02 at e | (V5) D's LEVELS scale E1.disp_15m | 16 (N8) |
| ALTS | ALTS-LAGGING when alt_excess_1h is in the bottom two fifths and at or under -alt_lag_pts; ALTS-LEADING in the top two and at or over alt_lag_pts; else ALTS-WITH-BTC (lines 28 to 30) | C2 S08 at e | (V5, E2-1 A ruled 15:12:58Z) its own minute scale: D's FIFTHS C2.S08 | 16 (N8) |
| HEAT (V4) | HOT when dial_2h is in the top fifth and at or over hot_dial_2h, or heat in the top fifth and at or over hot_heat; QUIET when dial_2h is in the bottom two fifths and at or under quiet_dial_2h; else WARM (lines 25 to 27) | C7 S07 (dial_2h) and C6 S07 (heat: C7's dial_15m over its dial_2h; given on 4 Aug, 1,440 of 1,440 minutes) at e | (V5) D's FIFTHS scales C7.S07 and C6.S07 (the minutes, as defined) | 17 (N9) |
| MOVING (V4) | MOVING-NO-DATA when the input is empty; MOVING-CALM under moving_calm 0.7; MOVING-WILD over moving_wild 1.5; else MOVING-NORMAL (lines 133 to 136) | move_range_1h_x7d = C7 S06 (dial_1h) at e over the median of layer 0's C7 S06 at the minute ends of D-7..D-1: L05 checked (hb/L05.txt 15:06:35Z) that CARD_C7_V4's S06 IS the median roster coin's 1 h high-low range in percent of its low (rules 2 and 3), so C7's own code, no new member edition | none (a ratio against its own 7 days) | 17 (N9) |
- THE RULES MODULE (V4, item 18, N10: 'ONE DEFINITION, TWO MOMENTS'): the eight market words (STRETCH, POSITIONING, BOOKS, FLOW, REGIME, ALTS, HEAT, MOVING) are computed by ONE module L05 writes inside the WORDS member edition (words_rules_l05_v1.py: each word's rule once, its dials read from E1_LABEL_DIALS_V2.json; its arguments the input values, their fifths and the dials; no reader of its own); layer 0.5 calls it at the fire second; a new layer 0 WORDS edition (LAYERS writes it: a thin edition importing L05's module by sha16, its card, its planted edge tests, the MINUTE identity: at a minute end both moments give the same word) calls it at every minute end. That layer 0 edition is installed after DAYS2's last day and built by the one-producer command over 20 Jul to 6 Oct before LRUN's first layer job. The module is proved first (D7) and its sha16 posted for LAYERS.
- THE FIFTH (V5, (B) of 15:12:58Z, ONE DEFINITION): a word's fifth is WORDS' own f() (CARD_WORDS_V11 rule 3: LEVELS' fifth of the word's setting) against that setting's OWN scale of D, which layer 0 builds and seals in every day (A12): the fires-base settings in D's LEVELS part (rows <setting>.c1 to .c4 and .n), the minute-base settings in D's FIFTHS part (rows <setting>|c1 to |c4, and the + and - forms of a signed setting); the value is classed by LEVELS' rule 10 (one class function). The base is part of each word's rule in the module, and both callers (layer 0.5 at e; LAYERS' layer 0 WORDS edition at every minute end) hand it the SAME table, D's scale rows read against SEAL_<D>. No layer 0.5 day waits for the days before it. An empty scale (FEW_VALUES, NOT_FILLED) makes the word empty with that reason (WORDS rule 5). Before the module reads FIFTHS, L05 checks on 4 Aug that FIFTHS' cuts of C1.S16 to S21 and C2.S08 equal the cuts WORDS' own driver makes, and posts EQUAL or the difference.
- THE REPLAYED DAYS (item 4): a family whose input is an engine block field (the FS keep's flow_regime, l15_state, flow.ret_60s) is empty NO_ENGINE_BLOCK on 25 Sep to 7 Oct, listed in the manifest's ENGINE_BLOCK list; TREND no longer reads l1 (item 12), so it is given on every day.
- NOT AT THE FIRE: the hindsight families (BESTPLAN, EXIT, PATH-BTC, SEQUENCE, SHAPE) are not written.

### C7. What stops a day, what is only listed
- STOPS the day (no seal, no pointer; the range goes on; named in hb): a gate fault (the fires disagree, V3: or their coins; a layer 0 day not sealed; a part not its SEAL; a pack missing; a pack write asked: PackMissing); a member that fails or runs over its cap; a check DIFFERENT (MEMO = FRESH, COPY = FRESH, the PASS CHECK); a row known after e (not SIDE's); HEALTH FAIL.
- ONLY LISTED (the day seals): NOT_AT_FIRE, AT_ONLY, STEP_INTERIM names; OFF_ROSTER fires; empty values with the producers' own reasons; (V3) ENGINE_BLOCK names empty NO_ENGINE_BLOCK on a replayed day; layer 0's parts read as built on older editions (20 and 21 Jul: HEALTH v7, TRUTH_MINUTE v4, LEVELS v14, named in their manifests, 14:34:52Z); PROVISIONAL d.

### C8. Memory, cores, disk (V3: the machine, 14:31:47Z)
- The Mac: 15 cores, 65,536 MB (measured by 9999). Beside the live day (3 cores) a build takes at most 12 cores.
- One member is one process; its packs in memory capped (L05_PACK_CAP_MB, least recently used let go); MEM_MB = its peak plus 10 percent.
- While layer 0's pool runs (to 6 Oct's seal): nice -n 10, at most 4 cores, a new member only when the free memory is over its MEM_MB plus 8,000. After: K days at once = (the free memory beside the live day) / (a day's peak plus 10 percent), never more than 12 cores in all (14:31:47Z).
- Disk: the day's folder only (T2 measures it); no scratch kept; no pack ever written; the gate stops a day under 300 GB free on WDBLACK.

### C9. Speed (the owner: 'as fast as possible'; the JUDGE's budget, 14:05:59Z)
- The 80 days in at most 6 hours on 12 cores once layer 0's last day is sealed: about 54 core minutes a day, checks included.
- The checks: MEMO = FRESH and COPY = FRESH on 3 fires a producer on 4 Aug and on the first day of each week, 1 fire on the other days (first, middle, last in turn).
- Measured so far: the FIRE PASS takes the 11 heaviest book and funding members from 20 to 50 s a fire (fresh) to under 1 s a fire after one pass of 28 to 70 s a day (10002); C10 and C9 are the exceptions (26 and 2.5 s a fire). The core minutes a day of the base set come from T2 (10004), posted when it ends, with K.

### C10. LIVE (R5, N3: history = live; item 7)
- Live runs the same code at the fire: each producer's own at(e) at e = t - d from the journal read live, as the backtest reads the packs (ARCH_LIVE_LAYER_V3 section 4).
- Not built yet for live: the fire watcher (10.1), the 5 s steps computed when they end (10.2: MOVE and the fast readings), the 1 s budget chosen after the backtest (the owner: 'first we do the whole backtest from July 20 to today and then we decide which ones to keep live').
- Every manifest says per name LIVE_DATA (YES by the cut), LIVE_COST_S (seconds a fire, measured) and LIVE_FIT (YES within the live budget, else NO with the reason); LIVE_<D>.tsv gathers them. Live reads only the ENGINE trigger form (MOVE).

### C11. The replayed days, 25 Sep to 7 Oct (V3: items 3, 4, 5)
- Their fires are the replay's (fid R:<COIN>_<sec>[_w30, _w40]; FIRES_<D>.tsv as layer 0's Y3 and SIDE give them); their trigger rows carry the three numbers at the top level and no engine block (no flow, book, ctx, money, l1, l15, mlofi, mtf, xs).
- MOVE reads the REPLAYED form (C5). Every reader of an engine block field gives an empty value with the reason NO_ENGINE_BLOCK on those fires, listed per producer and name (the manifest's ENGINE_BLOCK list), never a value made up; live has the blocks.
- WHO READS A BLOCK: in WORDS, the FS keep's flow_regime, l15_state, flow.ret_60s (drive_WORDS_KEEPS_v6 lines 117 to 124) and l1.regime_v2 (TREND: replaced by C10, item 12); in layer 0's other members: REPLAY's answer to the JUDGE (14:27:55Z) names them; L05 writes that list into L05_MEMBERS_V3 (a column engine_block) and HEALTH checks it (D4 ENGINE_BLOCK).
- No coin, kind or time is ever taken from a fid's text (item 5); the members take the coin, side and fid as layer 0.5 hands them (kwargs from FIRES_<D>.tsv).

### C12. The two new readings for the fire's coin (V3: item 11, N6b; V5: (C) of 15:12:58Z, ONE DEFINITION PER QUANTITY)
- L05_C6.S05: the fire coin's pos_6h at e by C6 S05's own rule (CARD_C6_V5: the mid at whole seconds, the high and low of the 21,601 samples ending at e; pos = (mid - low) / (high - low)): pos_6h is defined once, by C6 S05; C9's pos (m7w<W>_pos, 60, 120, 240 minutes on C13's minute highs and lows) is another quantity and is not used (the JUDGE's 14:30:16Z corrected).
- L05_C4.S06: the fire coin's er_30m at e by C4 S06's own rule (CARD_C4_V3 rule 8: the mid of the top of book at whole seconds, 30 one-minute steps ending at e, abs(net) over path, NO_MOVE on a flat path): it IS the system's er_30m (the chains read it), only the scope changes; NAUTILUS S41 (Nautilus's ER over 10 one-minute closes) is another quantity and stays as it is.
- How: through C6's and C4's own functions with the coin as scope; where their at() cannot take the coin, a layer 0.5-only member edition of each, importing their functions unchanged. Rows only for the fire's coin (scope C), as_of e, flags fid= first.
- Their names (E2-3, ruled: each name says its rule): L05_C6.S05 and L05_C4.S06, layer 0.5's own, listed L05_OWN in the manifest (the named exception to AT_ONLY); new axes for layer 1 (LAYERS: their cuts).
- Tests (D8): BTC as the coin: L05_C6.S05 = C6 S05 and L05_C4.S06 = C4 S06 at the same e on every fire of 4 Aug (100 percent); then C6's and C4's own edge cases with the coin as scope.

### C13. The order, the groups of days and the DONE lines (V3: the JUDGE 14:28:27Z, 14:32:16Z, 14:31:07Z, 14:34:52Z)
- THE ORDER (14:28:27Z): (1) T2 on 4 Aug with the members whose path is measured within budget (job 10004: the 22 of L05_MEMBERS_V2); (2) the range over the sealed days with those members, K days at once; (3) each slow producer joins by 'one <P> <D1> <D2>' as its FIRE PASS lands and is proved (MEMO = FRESH on its check fires): a new version of each day with that part added and every other part copied byte for byte; (4) MOVE, then the WORDS edition and the two new readings (C12) join the same way, after the base range starts.
- THE DAYS, in date order: 20 Jul to 24 Sep first (sealed), then 25 Sep to 6 Oct as each layer 0 final seals, 7 Oct after 8 Oct's data. 20 and 21 Jul (14:34:52Z): NO r16 tonight; in the range as they stand (r13: sealed, 61 parts each, passed; HEALTH v7, TRUTH_MINUTE v4 and LEVELS v14 named in their manifests: HEALTH and TRUTH_MINUTE are not carried in layer 0.5; layer 0.5 computes LEVELS at the fire with v15, the edition in force).
- THE DONE LINES (14:14:40Z, 14:32:16Z): for each finished group of days, in date order from 20 Jul, 'L05 DONE <A>..<B> PASS' alone on its line in hb/L05.txt, then 'L05 REGISTER <sha16>'; a group is finished when every day of it is sealed with the full set (the 52 members of L05_MEMBERS_V1, WORDS as its layer 0.5 edition, plus MOVE, L05_C6 and L05_C4) and HEALTH PASS; the last line covers the whole range. Layer jobs (LRUN) are filed when their days' DONE line is in.
- JOB IDS: from tools/job_alloc.py; a 5-digit job only into a queue whose IN holds no 4-digit job (14:31:07Z); each job under 4 hours from START.

## D. TESTS (the smallest first; each a runner job; each with its pass rule in numbers)
### D1. T1, the tools (planted, before any real day): PASS
- (V5) THE SLOW CUT: test_l05_memo_v7.py 45c440733e84ffde on l05_memo_v8: 6 of 6 (a slow pack's arrival max(arrival, time + shift), a row without time kept, other arrays and other packs untouched, a slow pack without the fields: PackMissing, the reader's own rule then counts only time + shift at or before e, served again shifted the same), and test_l05_memo_v5's 19 of 19 on v8; test_l05_member_v11.py 1b240928b604a18d on l05_member_v11: 3 of 3 (with the shift a liquidation 2 s before e is not counted, MEMO = FRESH SAME: the fresh process reads through the same view; without it both count); test_l05_member_v10's 21 of 21 on v11; test_l05_day_v6.py faea2c799d0f61d2 on l05_day_v7: 27 of 27 (v5's kept; L05_SLOW from the register reaches every member, the copies at d_copy, NO_LOOK_AHEAD by each member's cut; a slow pack whose fields L05 does not know: STOP; a register without d_ms: STOP).
- The memo: test_l05_memo_v5.py 222083ca8e47023b on l05_memo_v7: 19 of 19 (served loads, read-only arrays, a pack write refused, a lookup answered once, day() and at() once per arguments, long arguments never keyed, a changed file loaded again, the cap, the FIRE PASS slices, paused()).
- The member: test_l05_member_v10.py a8285862e1cdfac3 on l05_member_v10: 21 of 21 (the 3 scopes and BTC's call, e, the twin rule, fid first, empty values as layer 0 writes them, NOT_AT_FIRE and AT_ONLY listed, MEMO = FRESH SAME and a non-pure plant caught (rc 4, no part), the same bytes twice, a row known after e counted, a pack write refused, STEP_INTERIM with its step back, COPY_FIRE, d = 2 s, a served producer and a function that is not point by point caught: PassMismatch).
- The one command: test_l05_day_v4.py a2a8ff5790a71548 on l05_day_v5: 12 of 12 (the gate's faults, FIRES, the same tag never written again, a member fault, resume, a row known after e: HEALTH FAIL and no pointer, RULED disagreeing, a layer 0 file not its sealed bytes). (V4) test_l05_day_v5.py 5bae07128d773a8f on l05_day_v6 a9520b13056fda50: 25 of 25 (D1 to D12 kept; D0 and D24 no delays register: STOP; D13 a planted R: fid whose text names another coin and window: the FIRES row takes Y3's coin and S03's kind; D14 the two coins differ: the gate fails; D15 every member runs on the day's root; D16 a view not its sha16: ROOT FAIL; D17 d from the register, --d-us against it STOPs; D18 a SLOW stream's rows known_at + d after t: NO_LOOK_AHEAD FAIL; D19 'one': the part made new, every other file copied byte for byte, CARRIED PASS, the pointer moved; D20 'one' across two d: STOP; D21 'one' of a SKIP member: STOP; D22 'range': the job texts (header lines, allocator ids, 8 pins, bash -n, no banned word, nothing filed, the 5-digit warning); D23 over 4 hours: STOP).
### D2. T1, per producer, on real data (4 Aug)
- MINUTE: 10 planted fires per producer whose e is a minute end (t = m + d): every name the producer's own at(e) gives equals layer 0's row at that minute (value, known_at, stale, reason): 100 percent, else the member is not used.
- THE CUT (R3): 3 fires per producer computed twice in new processes, on the packs as they are and on the packs cut at e (every row received after e removed, to 23:59:59 of D): the same rows, 100 percent; pack tables that are counts, not rows (the liquidation pack's per-minute trade counts; the news pack's offsets) named as the test's limit.
- BYTES: the member twice on the same input: the same file sha16.
- MEMO = FRESH and COPY = FRESH: 3 fires per producer: SAME. FIRE PASS: the PASS CHECK SAME and MEMO = FRESH SAME (10002: 11 of 11 on 4 Aug).
### D3. T2, 4 Aug whole (job 10004, running: 178 fires, the 22 members of L05_MEMBERS_V2, check 3)
- HEALTH all PASS; each member's core seconds, peak MB and the day's size measured; the cost table of C2 filled; K set (C8).
### D4. HEALTH_<D> (every day, before the seal; any FAIL: no seal, no pointer)
| check | rule |
|---|---|
| GATE | the gate's checks (C1) passed and written |
| MEMBERS | every member of the set wrote a part, or the day stops |
| FIRES | FIRES_<D> = Y3's fids = SIDE S01's = RULED's count; (V3) each fire's coin = SIDE S01's coin; its kind = SIDE S03 |
| CHECKS | every member's MEMO = FRESH, COPY = FRESH and PASS CHECK: SAME |
| NO_LOOK_AHEAD | every row's known_at at or before e (SIDE S01's copy: at t); a slow stream's row: known_at + its d at or before t |
| STAMPS | 8 fields; whole numbers; stale 0 or 1; a value empty if and only if a reason; fid= first in flags; STEP_AGE_S on every row whose as_of is before e |
| COMPLETE | every BUILT fire x carried producer x name it gives x who has exactly one row; NOT_AT_FIRE, AT_ONLY, STEP_INTERIM, L05_OWN listed |
| COPIES | by_coin = the producers' files, row for row (l0b_bycoin_v2's EQUAL) |
| LIVE | LIVE_<D>.tsv names every carried producer's names |
| CARRIED (V3, 'one') | every file copied from the final equals its SEAL sha16 there |
| ENGINE_BLOCK (V3, item 4) | on a replayed day every name of the ENGINE_BLOCK list is empty NO_ENGINE_BLOCK; on an engine day none is |
| TRIG_SRC (V3, MOVE) | every MOVE row of a fire carries TRIG_SRC, ENGINE to 24 Sep and REPLAYED from 25 Sep; S06 TRIGGER only where REPLAY's side table holds the fire |
| IDENTITIES (V3, MOVE) | S14 + S15 = S07 within 1e-9; S16 x S07 = S14; S17 + S18 at most 1; S25, S26, S30, S31 in 0 to 1; S05 over 0; the path's identities (DESIGN_MOVE_V4 section 3) |
### D5. T3, the range
- 20 Jul to 24 Sep, then each day of 25 Sep to 6 Oct as its layer 0 final seals (7 Oct after 8 Oct's data): every day HEALTH PASS; the gate's list of missing packs empty before a day starts; a DONE line per finished group of days in date order (C13), the last one over the whole range, then 'L05 REGISTER <sha16>'.
### D6. MOVE's tests (V3: item 15; V5: DESIGN_MOVE_V4 179c489b598e3d84 section 7)
- T1 planted: the 24 edge cases E1 to E24 (V3's new ones: E18 a REPLAYED row equal to an ENGINE row with the same values, TRIG_SRC=REPLAYED; E19 both forms, neither, 'nan': NO_TRIGGER_ROW and TRIG_BAD; E20 the step from the trigger_type, never the fid; E21 the tail holds the move before e and never after; E22 no top of book at the last step's end: NO_TAIL_INPUT; E23 REPLAY's side table: TRIGGER and ANCHOR_DIST; E24 a delay file with d = 2 s), each expected value worked by hand in the case file; then one coin for one hour.
- T2 an oracle written apart (pure Python from the design and the card, importing nothing of MOVE): equal at every row.
- T3 4 Aug against step 1 (bed_step1_v5.py b5e6abc47f1d88ac, d = 0 in the comparison): equal fire by fire to 1e-6 on every shared field; the named differences (S24 and S29 0 where step 1 left them empty; S32 and S34 on the 5 s flow; S37 not compared).
- T4 the cut: for 20 fires, at(t) on the parts cut at e equals day(D)'s rows byte for byte. T5 the same bytes twice; day(D) against at(e) for every fire of 4 Aug.
- T6 (item 15; V5): the two trigger forms on 4 Aug, a MEASURE, not a gate (DESIGN_MOVE_V4; the JUDGE 14:58:19Z): pairs one to one within one step, the time between, per number the median ratio, the 10th and 90th percentiles and the share within 5 percent, per trigger_type (BED's job 10009, bed_t6_trig_v1.py 700f1d311b9a8ad4); for MOVE it checks only that MOVE reads both trigger forms; then on 25 Sep: no covered fire with NO_TRIGGER_ROW.
- T7 the cost: seconds a fire on 4 Aug on one core (LIVE_COST_S) and the peak; the same on 25 Sep.
### D7. The WORDS edition's tests (V3: item 14)
- Planted, per word, at each edge: the fifth on its edge (4 against 5, 1 against 2, as the rule reads it) with the floor met and not met; the floor exactly at the dial (at or above, at or under); the 'else' word; an empty input (WORDS' own reason); a replayed day (NO_ENGINE_BLOCK where the family reads a block); TREND: leg_dir +1 with leg_rel_size 1 and 0.999, -1 likewise, leg_dir 0; the age = C10 S16. (V5) The base: planted scale rows of D (LEVELS <setting>.c1 to .c4 and .n; FIFTHS <setting>|c1 to |c4 and a signed setting's + and - forms), the value classed by LEVELS' rule 10; a scale empty FEW_VALUES or NOT_FILLED: the word empty with that reason (WORDS rule 5); a scale row not its SEAL's bytes: the member stops.
- (V4) HEAT: dial_2h and heat each at the top fifth's edge (4 against 5) with the floor met and not met, dial_2h at the bottom two fifths' edge with quiet_dial_2h; MOVING: the ratio at 0.7 and 0.6999, 1.5 and 1.5001, an empty input (MOVING-NO-DATA), a 7-day base with empty minutes left out.
- (V4) THE RULES MODULE: each of the eight market words on planted values, fifths and dials at every edge, the same as make_labels_v2_table's own rule text evaluated by WORDS' dialect on the same inputs (100 percent); its sha16 posted for LAYERS' layer 0 edition (their MINUTE identity: at a minute end both moments give the same word).
- On 4 Aug: the member twice gives the same bytes; every word's inputs, as its row's flags name them, equal the inputs' own rows in layer 0.5 for the same fire and e (100 percent); MEMO = FRESH on 3 fires.
### D8. The two new readings' tests (V3: item 11; V5: (C))
- (V5) BTC as the coin: L05_C6.S05 = C6 S05 and L05_C4.S06 = C4 S06 of layer 0.5 at the same e, on every fire of 4 Aug (100 percent).
- (V5) C6's and C4's own edge cases with the coin as scope (a flat 6 hours: pos empty with C6's own reason; a flat 30 minutes: NO_MOVE; the mid at the high: 1, at the low: 0).

## E. Gaps and open choices
### E1. Gaps, said plainly (V5)
- d per stream measured on two days (LIVE4, 10013): registers/L05_DELAYS_V2.tsv 3e64e1e927f70c27, d_fast 3,631 ms; book_diff and top_long_short one day only (ONE_DAY_PROVISIONAL), deribit_dvol OPEN (a third day decides; no built member reads it); news (Z1, Z2) has no LIVE4 measure: asked of the JUDGE.
- Built and tested: the memo (l05_memo_v8, the SLOW shift), the member (l05_member_v11), the one command (l05_day_v7: 'one', 'range', ROOT, d from the register, the slow cut), the FIRE PASS (proved on 11 members). Not written yet: MOVE (its card first), the WORDS edition and its rules module, L05_C6 and L05_C4, the paths of A5, B1, B2, C4, C6, C7, C10 (a second pass point), D5, Z3, Y2, COIN_C1, COIN_C3, COIN_C5, COIN_C10, STREAM_HEALTH, LEVELS, COIN_C2 and the SHAPE fire members (SHAPE_BURST, SHAPE_PCTL24H, SHAPE_TENURE).
- The ENGINE_BLOCK list of layer 0's members: REPLAY's answer to the JUDGE (14:27:55Z).
- T2 (10004, d = 1 s, member v10: a cost measure only) running: the core minutes a day and K follow it; the range builds every day, 4 Aug included, again on the register's d with l05_day_v7.
- l05_day_v5 took a fire's kind from the fid's end (item 5): T2's 4 Aug r1 carries it; fixed since v6.
- The packs of 27 Jun to 4 Jul (Hyperliquid D-23 for E1 and Z3 on 20 to 27 Jul): to be made again (the JUDGE files the makers).
- POSITIONING is empty FEW_VALUES on every day (E1 S07 ZERO_SPREAD at every fire in layer 0): a layer 0 matter of E1, listed, never filled.
- The REPLAYED trigger numbers are the replay's own (BED 14:42:00Z: the replay fires on its own grid); T6 measures them against the engine's; not a finding (the owner 14:4xZ).
- The slow cut's limit: the liquidation pack's per-minute trade counts (trades, fast) are not shifted; the CUT test (D2, R3) names it.
### E2. Open choices (each through the JUDGE, one at a time; L05's recommendation first)
- E2-1 ALTS' fifth: RULED A (15:12:58Z): its own minute scale (D's FIFTHS C2.S08).
- E2-2 The first days' fifths: VOID (15:12:58Z): the scales exist from 20 Jul (layer 0's 6 to 19 Jul are their base).
- E2-3 The names: RULED (15:12:58Z): L05_C6.S05 and L05_C4.S06.
- E2-4 TREND's scope: RULED A (15:12:58Z): BTC's leg.
- E2-5 (from edition 2) the part step for the STEP_INTERIM producers: the owner's question.
- E2-6 (V5) THE SLOW CUT: A (L05's, built: the memo's pack view shifts a slow stream's arrival) or B (the producer's whole e at t - d_slow): posted 15:1xZ; L05 builds on A unless the JUDGE rules B.

## F. Files (V5)
- This file: registers/ARCH_LAYER05_V5.md (sha16 in hb/L05.txt); kept: ARCH_LAYER05_V4.md 74bc371b900fad08 (its section F wrongly still named V3 as 'this file': corrected here), V3 e48f949131ff5f75, V2 ff69fd300ffb0377, V1 7cc1e3d89b597186; the speed plan work_L05/docs/SPEED_PLAN_L05_V1.md 8b5eb3614c2f0d83; the V13 section work_L05/docs/V13_L05_SECTION_V1.md 139fa95d0b971e59.
- Registers: L05_MEMBERS_V1.tsv 70ee3d80a23b23cb (52), L05_MEMBERS_V2.tsv 81cfab63f70dc694 (the base 22); next L05_MEMBERS_V3 (the range's set with T2's measures); L05_DELAYS_V1.tsv 78f5eaa2b01a5762 and V2 3e64e1e927f70c27.
- Code (work_L05/code), in force: l05_memo_v8.py 6f241fe3ba4854c0 (test_l05_memo_v7.py 45c440733e84ffde 6 of 6; test v5's 19 of 19), l05_member_v11.py 424f43f8e79311a6 (test_l05_member_v10.py a8285862e1cdfac3 21 of 21; test_l05_member_v11.py 1b240928b604a18d 3 of 3), l05_day_v7.py 0c58d2032874cb73 (test_l05_day_v6.py faea2c799d0f61d2 27 of 27); kept: memo v1 to v7, member v1 to v10, day v1 to v6, each one change named in its own text; l05_probe_v1.py 557861f7e75dcc58.
- Jobs: 9972 (fresh costs), 9978 (MEMO), 9999 (stopped: serve's inner check too strict), 10002 (the FIRE PASS, 11 of 11), 10004 (T2, running).

## G. BED UPDATES (the JUDGE's list of 14:35:17Z, items 1 to 15, item 16 of 14:35:42Z, (V4) items 17 and 18 of 14:46:52Z, (V5) rows 2 and 10 to 16 changed and rows 19 to 23 by the JUDGE's 14:54:05Z, 14:58:19Z and 15:12:58Z; the JUDGE checks the edition against it)
| # | update | the owner's or BED's line | the JUDGE's line | section that holds it | built in | status |
|---|---|---|---|---|---|---|
| 1 | BED's review of edition 1, R1 to R7 (R1 inputs between producers, R2 the cut, R3 the cut test, R4 the interim value, R5 live, R6 SIDE at t, R7 the replayed trigger numbers) | BED's review of V1 | 14:02:54Z | A, B, C2, C3, C4, C10, D2 (R3), C5 (R7) | memo v7, member v10, day v5 (R1 to R6); prod_MOVE_v1 (R7) | in edition 2, kept; built except R7 (MOVE) |
| 2 | N1 MOVE = DESIGN_MOVE_V4 179c489b598e3d84 (V5; V3 b33ef17b60afa39b kept): the same 37 numbers S01 to S37 (S37 the tail to e) and the path S40 to S44; A10, B and C5 point to it | BED 14:20:26Z, 14:25:09Z (a), 14:42:00Z (V4) | 14:23:56Z, 14:27:55Z (a), 14:58:19Z | A10, B, C5, D6 | prod_MOVE_v1 (L05 writes it) | designed; its card next |
| 3 | both trigger forms: the engine block to 24 Sep, the replayed top-level fields from 25 Sep (fid 'R:'), flag TRIG_SRC | BED 14:10:36Z, 14:25:09Z (a) | 14:27:55Z (a) | A4, C5, C11, D4 TRIG_SRC, D6 E18 to E20 | prod_MOVE_v1 | designed |
| 4 | the replayed rows carry no engine block (l1, flow, l15 ...): every reader of one gives an empty value with a named reason on 25 Sep to 7 Oct, listed, never made up | BED 14:25:09Z (b) | 14:27:55Z (b) | A7, B (manifest ENGINE_BLOCK), C6, C7, C11, D4 ENGINE_BLOCK | the WORDS edition (FS keep fields); l05_day_v6 HEALTH and L05_MEMBERS_V3 (layer 0 members, from REPLAY's list) | designed; REPLAY's list awaited |
| 5 | the kind from trigger_type, the coin from Y3 and SIDE's coin column, never from the fid's text | BED 14:25:09Z (d) | 14:27:55Z (d) | A3, B (FIRES), C1 gate, C5, C11, D1, D4 FIRES | l05_day_v6 (kind = SIDE S03, coin Y3 = SIDE S01's); prod_MOVE_v1 (the step from trigger_type) | v5 took the kind from the fid's end: fixed in v6, in test |
| 6 | N2: WORDS' WHY-SCOPE and WHY-DRIVER-W read MOVE over the run (S16, S17, S24, S29, S32, S34); HOW-BIG the fire's own move (S01, S07, S09) | BED (V1 review, N2) | 14:02:54Z | C6, B (WORDS.tsv.gz) | the WORDS edition | designed |
| 7 | N3: LIVE_DATA, LIVE_COST_S, LIVE_FIT per name, LIVE_<D>.tsv | BED (V1 review, N3) | 14:02:54Z | B, C10, D4 LIVE | l05_day_v5 and member v10 | built (in T2) |
| 8 | N4: REPLAY's side table of the run's start, read when present (design only) | BED (V1 review, N4) | 14:02:54Z | C5 (S06 TRIGGER, ANCHOR_DIST), D6 E23 | prod_MOVE_v1 (reads it when present) | designed; the table is REPLAY's to write |
| 9 | N5: HOW-FRESH and HOW-FRESH-W read MOVE at the fire (S10, S37, S40, S43, S22 to S26) | BED 14:20:26Z; the owner's yes 14:1xZ | 14:23:56Z (2), 14:27:55Z (c) | C6 | the WORDS edition | designed |
| 10 | N6a STRETCH: Bitcoin's pos_6h = C6 S05 at e; (V5) its fifth against D's LEVELS scale E1.pos_6h (the fires base of the 14 days before, built and sealed by layer 0); dials pos_top 0.9, pos_bottom 0.1 | BED 14:28:52Z; the owner's yes 14:2xZ | 14:30:16Z; 15:12:58Z (B) | A12, A13, C6, D7 | the WORDS edition (C6 joins first by 'one C6') | designed; base ruled |
| 11 | N6b: the fire coin's own pos_6h and er_30m at e, layer 0.5's own names (the AT_ONLY exception), new layer 1 axes; (V5) by C6 S05's rule and C4 S06's rule (one definition per quantity; not C9's), named L05_C6.S05 and L05_C4.S06 | BED 14:28:52Z, 14:59:51Z; the owner's yes 14:2xZ | 14:30:16Z; 15:12:58Z (C) | A14, B, C12, D8 | member editions L05_C6 and L05_C4 | designed; names ruled |
| 12 | N6c TREND from C10 at e, rule P (TREND-UP: m6x050 leg_dir +1 and leg_rel_size 1 or more; TREND-DOWN the mirror; else CHOP; age = C10 S16); l1.regime_v2 not read at the fire; (V5) on BTC's leg (the market metric, CARD_C10_V4 line 48) | BED 14:28:52Z; the owner's yes 14:2xZ | 14:30:16Z; 15:12:58Z (D) | C6, C11, D7 | the WORDS edition (C10 joins first) | designed; scope ruled |
| 13 | N7: POSITIONING (funding_z E1 S07), BOOKS (depth_thin_z D3 S17), FLOW (taker B1 S12, whale_net B1 S15, the BTC direction group), dials pos_z, thin_z, thick_z, taker_low, taker_high, whale_low, whale_high; (V5) fifths against D's own scales (LEVELS E1.funding_z, E1.depth_thin_z, E1.taker, E1.whale_net; FIFTHS C1.S16 to S21); POSITIONING empty FEW_VALUES on every day (E1 S07 ZERO_SPREAD), listed | BED 14:33:38Z; the owner's yes 14:3xZ | 14:34:00Z; 15:12:58Z (B) | A12, A13, C6, D7 | the WORDS edition (E1, D3, B1 join first) | designed |
| 14 | ONE WORDS member edition carries 6, 9, 10, 13, the TREND of 12, 16 and 17, with one card and planted edge tests per word and its rules module (18); it joins each day by 'one WORDS' once proved; the DONE line waits for it | the owner 14:3xZ through the JUDGE | 14:34:00Z, 14:35:17Z | C6, C13, D7 | the WORDS edition, CARD_WORDS_L05_V1 | designed |
| 15 | BED's T6 (the two trigger forms on 4 Aug): (V5) a MEASURE, not a gate (DESIGN_MOVE_V4; the owner 14:4xZ: same market, same circumstances, same behaviours); for MOVE, job 10009 checks only that MOVE reads both trigger forms | BED 14:20:26Z; correction 14:42:00Z | 14:23:56Z (1), 14:58:19Z | C5, D6 | BED's job 10009 (bed_t6_trig_v1.py 700f1d311b9a8ad4) | ruled a measure; filed by BED |
| 16 | N8: REGIME (TOGETHER, SCATTERED, DISP-MID on disp_15m = C5 S02) and ALTS (ALTS-LEADING, ALTS-LAGGING, ALTS-WITH-BTC on alt_excess_1h = C2 S08) in the one WORDS edition; dials disp_hi, disp_lo, alt_lag_pts; (V5) REGIME against D's LEVELS E1.disp_15m, ALTS against its own minute scale, D's FIFTHS C2.S08 (E2-1 A) | BED 14:34:44Z; the owner's yes 14:3xZ | 14:35:42Z; 15:12:58Z (B) | A12, A13, C6, D7 | the WORDS edition (C5, C2 join first) | designed; bases ruled |
| 17 | N9: HEAT (HOT, WARM, QUIET on dial_2h = C7 S07 and heat = C6 S07; lines 25 to 27; dials hot_dial_2h, hot_heat, quiet_dial_2h; fifths against the minutes, as defined) and MOVING (MOVING-CALM, -NORMAL, -WILD, -NO-DATA; lines 133 to 136; dials moving_calm 0.7, moving_wild 1.5) on move_range_1h_x7d by C7's own code where its 1 h dial is that quantity (L05 checks and says), else a layer 0.5-only edition; its 7-day base from layer 0's C7 days | BED 14:45:49Z; the owner's yes 14:4xZ | 14:46:52Z | C6 (rows HEAT, MOVING), D7 | the WORDS edition (C7 and C6 join first); checked 15:06:35Z: C7 S06 IS that quantity, no new edition | designed (V4) |
| 18 | N10: ONE DEFINITION, TWO MOMENTS: the eight market words (STRETCH, POSITIONING, BOOKS, FLOW, REGIME, ALTS, HEAT, MOVING) by ONE rules module L05 writes in the WORDS member edition (dials from E1_LABEL_DIALS_V2), called by layer 0.5 at the fire second and by LAYERS' new layer 0 WORDS edition at every minute end (importing it by sha16; MINUTE identity), that edition installed after DAYS2's last day and built over 20 Jul to 6 Oct before LRUN's first layer job | the owner's question 14:4xZ ('shouldn't we have those words for the whole day as well?') | 14:46:52Z | C6 (THE RULES MODULE), D7, A13 | words_rules_l05_v1.py inside the WORDS edition; LAYERS' layer 0 WORDS edition | designed (V4); the module's sha16 to LAYERS once proved |
| 19 | (B) THE FIFTH, ONE DEFINITION: WORDS' own f() against the setting's own scale of D (LEVELS fires base, FIFTHS minute base), the same table for both callers (layer 0.5 at e, LAYERS' layer 0 WORDS edition at the minute); A12 of V3 dropped; E2-1 A; E2-2 void; L05 checks on 4 Aug FIFTHS' cuts of C1.S16 to S21 and C2.S08 against WORDS' own driver and posts EQUAL or the difference | LAYERS 14:55:41Z | 15:12:58Z (B) | A12, C6, D7, E2 | the WORDS edition's rules module | designed; the FIFTHS check to run |
| 20 | (C) N6b, ONE DEFINITION PER QUANTITY: the coin's pos_6h by C6 S05's rule, its er_30m by C4 S06's rule; names L05_C6.S05 and L05_C4.S06; D8: on BTC both equal C6 S05 and C4 S06 at the same e | BED 14:59:51Z | 15:12:58Z (C) | A14, B, C12, D8, E2 | member editions L05_C6, L05_C4 | designed |
| 21 | (D) TREND reads BTC's leg (CARD_C10_V4 line 48: the market metrics are BTC's coin values); TREND is a market word (N10) | L05's E2-4 | 15:12:58Z (D) | C6, E2 | the WORDS edition | designed |
| 22 | (E) THE DELAYS, SECOND DAY: per stream the larger of the two days; FAST d_fast = 3,631 ms (book_snapshot_25); SLOW klines_1m 4,177, liquidations 7,731, open_interest 21,974, top_long_short 290,191 (one day), deribit_dvol OPEN; the register in the JUDGE's form (each day's value, status); every manifest names it; the code reads d from it | LIVE4 15:06:59Z | 14:54:05Z, 15:12:58Z (E) | A9, C3, E1 | registers/L05_DELAYS_V2.tsv 3e64e1e927f70c27 (V1 78f5eaa2b01a5762 kept), read by l05_day_v7 | written and read |
| 23 | THE SLOW CUT (L05's choice A, built): every member's memo serves a slow stream's pack with arrival max(arrival, time + d_slow - d_fast) (liquidations: 4,100 ms), the fresh check through the same view; the copies at d_copy 7,731 ms; NO_LOOK_AHEAD by each member's cut; B (the producer's whole e at t - d_slow) the fallback | L05 15:1xZ (FOR JUDGE: CHOICE SLOW) | 14:54:05Z (the rule); the choice: to rule | C3, C5 (MOVE's A1 rows), D1, E2-6 | l05_memo_v8 6f241fe3ba4854c0, l05_member_v11 424f43f8e79311a6, l05_day_v7 0c58d2032874cb73 | built and tested; the choice awaits the JUDGE |

## H. THE SCHEDULE (V6: ; ARCH)

### H0. One page for the owner
- ONE FILE DECIDES THE RUN: work_ARCH/L05_SCHEDULE_V<n>.tsv (now V1 32ffd12a163236b2), one row a part. The day engine (l05_day_v42) reads its order and its memory from that file only (--schedule <file>@<sha16>), so this page and the run cannot differ.
- ORDER IN A DAY: the shared roots first (today A1's day in layer 0.5's view), then every part that reads only the recordings and layer 0, then the few parts that read another part's rows, then WORDS last.
- HOW MANY AT ONCE: as many as fit in 32,000 MB and 11 cores; the live layer keeps the rest of the Mac.
- THE DAYS: 21 Jul first and alone (the timing), then 20 Jul, then 22 Jul to 6 Oct in date order.
- WHAT IS NOT KNOWN YET: 33 of the 54 rows have no measured cpu and 42 no measured peak; each fills as its 21 Jul check posts.

### H1. The data and its edition
- work_ARCH/L05_SCHEDULE_V<n>.tsv, made by work_ARCH/tools/make_l05_schedule_v1.py 171299e77c284a46 from the parts' own measured lines (PART_RECEIPT, PASS_CPU, ROOT_RECEIPT in hb/L05, LAYERS, REPLAY, BED; the newest line of each part wins; PASS_CPU's plain at() reference is not counted) and registers/L05_MEMBERS_V11.tsv's 53 parts plus the A1 root.
- Columns: part, owner, wave, waits_for, peak_mb, mem_mb (peak x 1.1 rounded up to 100), cpu_s_day, wall_s_day, check_plain_s_fire, check_days, k_group (S under 2 GB, M under 6, L under 12, XL 12 and over), status, source, note.
- A part with no measured peak carries layer 0's 24 Sep pool peak (L0_MEMBERS_TABLE_V1 fbd87b45a00187d7), marked PEAK PROVISIONAL; a part with no measured cpu is ordered by its memory. A new edition (V2, V3 ...) is made as checks close; the engine is given the edition by name and sha16; an edition is never written over.

### H2. The order within a day
1. WAVE 0, THE ROOTS: each quantity many parts read, computed once a day (CANON_COMPUTE_V1). Built today: A1R (A1's day of D-1 and D and A1._run once, in layer 0.5's view, the slow cut applied; 10332). Year work, not in this run: C13's points, C4.top's packs, D2's and D3's days, E1, COIN_C1's day as shared root files; for the 79 days each reader computes them inside its own process.
2. WAVE 1: every part that reads only the packs, layer 0's sealed parts and the roots. A part starts only when every name in its waits_for has written its file: A1, A2, A4, A5, COIN_C2 and the five SHAPE parts wait for A1R.
3. WAVE 2: the parts that read another part's rows: A7 after A4 (A4's day), C6 after C7 (C7's rows).
4. WAVE 3: WORDS, after MOVE, B1, C1, C2, C5, C6, C7, C10, D3 and E1 of the same day; over a range in date order.
5. INSIDE A WAVE: the longest first by cpu_s_day; unmeasured parts by mem_mb, the largest first (l05_day_v39's rule).

### H3. How many at once (V7: the build's budget without the live driver; the owner 06:4xZ, the JUDGE 06:42:03Z (2))
- THE LIVE DRIVER IS STOPPED for the first run (the recorder keeps recording: 1 process, about 1.3 to 2.4 GB measured; 9 Oct's live day is
  computed later from the journal). Its 28 to 35.5 GB and 3 cores go to the builds.
- POOL_CAP_V9 (for the JUDGE to install, after LIVE4's post of the memory freed): MB = 65,536 less the kernel's wired memory (4,274 to
  4,487 MB measured, MEM_10247), less the recorder (2,400), less the desktop apps and the Cowork VM (about 7,500: NOT MEASURED apart; the
  JUDGE's memory watch, quiet, after the stop, gives free + inactive), less 5,000 spare: about 46,000 MB; CORES = 13 (15 less one for the
  recorder and one for the system and the seats' sessions). THE RULE THAT DECIDES: POOL_CAP_V9 MB = the measured (free + inactive) after the
  stop on a quiet Mac, less 5,000, never above 46,000; it is read at each admission.
- THE DAY PARENT takes about 4,000 MB: the parts share POOL_CAP less 4,000 (about 42,000 MB) and at most 13 at once.
- THE RULE: a part starts when the running parts' mem_mb plus its own fits that share, fewer than 13 run, and the available memory
  exceeds its mem_mb plus 5,000 MB. At most two XL parts (12 GB and over) at once. A part over the share never starts: the day stops and names it.
- THE XL PARTS today (L05_SCHEDULE_V3): COIN_C1B 17,100 (PROVISIONAL), C12 14,000, C1 11,800 and C2 (BED), C3 11,700, C13R 9,300, D2 9,100 (with its cap).
- WHEN THE LIVE LAYER COMES BACK (after the first run): the live budget of LIVE_SIZING_V1 (4 cores, 32 GB) is taken from this cap again.

### H4. Each part's check (amends ARCH's C3 of 05:38Z)
- A part whose plain at(e) costs at most 60 s a fire: its one-fire check (plain at(e) in its own process, byte for byte) every day.
- A part over 60 s a fire (A6 250, A7 100, C10 92, COIN_C1B 108, COIN_C2 over 900, LEVELS over 900): its one-fire check on the CHECK DAYS only: 20 and 21 Jul, every Monday (27 Jul, 3, 10, 17, 24 and 31 Aug, 7, 14, 21 and 28 Sep, 5 Oct) and 25 Sep (the first replayed day): 14 days. Why: COIN_C2's check alone would add over 900 s to every day.
- Every part, every day: HEALTH (NO_LOOK_AHEAD, COMPLETE, STAMPS, CHECKS, SHARED_ROOTS) before the seal.

### H5. The days
- 21 Jul first, alone, on the quiet Mac: START TIMING and END TIMING in hb/L05.txt; its minutes go to the owner. Then 20 Jul; then 22 Jul to 6 Oct in date order.
- One day at a time. The next day's wave 0 and wave 1 may start while the day in hand runs only its wave 2 and 3 parts, inside the same single budget (one admission for both). Why: no layer 0.5 day reads another layer 0.5 day except WORDS' date order, so the overlap fills the idle cores of a day's tail without raising the peak.
- A day seals only with every one of its parts and HEALTH PASS; a failed part is run again alone, the others kept.

### H6. The jobs
- One runner queue for the range (Q_V6, L05's); job ids from tools/job_alloc.py.
- Days per job: N = floor(0.8 x 14,400 s / the measured day wall), so each job ends inside the watchdog's 4 hours; the first job is 21 Jul alone.
- Every job: the editions view pinned (--editions PRODUCER_EDITIONS_VIEW_TO_328 83f2cbbd725fb7a4), the schedule pinned, the shared roots checked after (SHARED_ROOTS), nice 10.
- Beside the jobs: the live layer and light board jobs only. Never beside them: layer 0's chain or wave, the daily commit's Expansion copy, any heavy job of another seat, any timing.

### H7. The plan's wall, from the measured numbers (V1 32ffd12a163236b2)
- Measured so far: 21 rows have cpu (sum 466.5 s), 12 a measured peak.
- The A family's path: A1R 119.6 s cpu on 21 Jul (A1's day of 20 and 21 Jul plus A1._run; on later days about 70 s, A1's day of D-1 being the day before's), then A5 54.2 s: about 175 s on 21 Jul.
- The day's wall = the larger of the longest wait chain and (sum of cpu) / K; with 33 rows unmeasured the whole day's wall is NOT KNOWN. Each new schedule edition prints it; the range = 79 x the day's wall, less the tail overlap of H5.

### H8. The year form
- ARCH_YEAR_V1 82049e1bdf849379 sections 1 and 6: one coin worker per coin-day loads the coin's packs once, runs layer 0's minute ends, then layer 0.5's fire points on the same data; the roots of H2 become per coin-day results in memory, not files; this schedule's waves stay the order of the assembly.

## L. THE NIGHT OF 9 TO 10 OCT: LAYER 1 FED BY LAYER 0.5's FIRES, THE EMPTINESS GATE, LAYERS 2, 4, 5 ON IT (V11, ARCH)

L1. THE OWNER'S WORDS. 20:2xZ: "build the days ... layer 0 and 0.5 ... then layers 1-5 ... layer by layer ... check that it builds fast and
that it builds correctly". 20:5xZ, after the question on the minute view: "yes, I agree only feeding layer 0.5 F to layer 1 is enough for
now" and "Please change the input of layer 1 to be layer's 05 fires".

L2. WHAT LAYER 1 READS NOW (edition 7, work_ARCH/code_l1/prod_L1_v7_arch.py f44b799223081a1a, pool prod_L1_pool_v13_arch.py b4f395fb76adc70c).
- The fire list: layer 0's (Y3 fid rows), cross-checked with layer 0.5's FIRES_<D>.tsv (I33 FIRE_VIEW root ${DATA_DRIVE}/volat_l05).
- F (the value at the fire) of every axis layer 0.5 carries: layer 0.5's own row of the fire, as_of = e, the fire second (t - d, d = 3.631 s);
  layer 1's source flag names it (src=<part>:<name>:<coin>:<e>). The fire card shows it equal on 11,514 of 11,538 names (EC31 the rest).
- F of an axis layer 0.5 does not carry, and the minute view (|MINUTE_off, switched off): layer 0's row at the last minute end, as before.
- Edition 7 = edition 6 with ONE change: the fire view groups layer 0.5's series in memory (its files are written fire by fire; edition 5's
  reader refused them: EC24).
- The window (I34 WINDOW_FROM 20260720): each day's cuts read the days before it in the same home: the days run in date order.

L3. THE GATE BEFORE LAYER 1 (per day, in this order):
- layer 0 PASS (the chain ledger) and HEALTH edition 9 (20 and 21 Jul: their finals r13 and r8);
- THE LAYER 0.5 GATE CHECK (team/ARCH/tools/l05_gate_check_v2.py 70fe48c5a29ab405): sealed V13 or V13a, HEALTH all PASS, nothing known after
  the cut on any part (fire check T1), the verdict not STOP, engine rc 0, fires listed;
- THE EMPTINESS GATE (BED's bed_empty_gate_v1 86d05e638a31e8d2, list EMPTY_EXPECTED_V2 791abfb0541cf31a, --l05) into work_ARCH/empty_gate_l1,
  its holds classed by team/ARCH/tools/empty_classes_v7.py 6b0cd7959796dda4 (EC28): only EXPLAINED or KNOWN classes pass;
- the post 'L05 DONE <A>..<B> PASS' in hb/ARCH.txt, written by THE FEEDER (work_ARCH/jobs_l1/L1FEED_LOOP_JOB_V3.sh.tmpl b1f24b56295adb1d)
  only over the range contiguous in both; layer_chain_v10_arch's jobs wait for it (a check a minute, --wait 120).

L4. THE JOBS. Generator work_ARCH/layers/layer_chain_v10_arch.py b8c253352919d29e (LRUN's v9 with L1 edition 7 pinned and the gate read
from hb/ARCH.txt too; NOT v14: its edition gate waits for the words decision). One lane per layer, date order, at most 10 days a job:
L1 Q_V5, L2 Q_V1, L4 and L5 Q_V7. A layer 2 or 5 range is filed only once its inputs' days are sealed (the jobs' gate does not check
the layers below layer 1).

L5. THE NUMBERS (to 22:4xZ).
- Layer 0.5 (to 22:4xZ): 58 of 79 days sealed (20 Jul-15 Sep; the chain 10648 on, 2 days at a time, 261-744 s a day); every built day: HEALTH
  all PASS, nothing known after the cut on any part, engine rc 0, the gate check PASS; the raw spot check (24 fires a day against the Tardis
  files) EQUAL 12,381, DIFFERENT 23 (each in the edges list: filled trades, thin feed), NO_OURS 790 (off-roster fires).
- Layer 1 (edition 7): every day built so far PASS (H01 to H13), 34-84 s a day; 20 and 21 Jul byte-identical to the test home (148 of 148
  data files); the fire cards (28 fires on 14 days): layer 1's F equal to layer 0.5 on 26,869 of 26,952 names, the 83 others all EC31
  (MOVE's path: layer 1 takes the first step K0); raw C13 S01 and S05 56 of 56 EQUAL.
- Layer 2 (edition 3, unchanged): test 10680 PASS (3 days in 14 s); every day PASS; 17-150 s a day, growing with the era (phase C).
- Layer 4 (edition 3): test 10684 PASS; every day PASS; 9-78 s a day.
- Layer 5 (edition 3): test 10690 PASS (peak 2.9 GB on day 3); every day PASS; 0-126 s a day by its 16th day, growing with the era.
- The emptiness gate: every layer 0.5 day HOLD, every hold classed (EC28), no OPEN class to 15 Sep.

L6. OPEN FOR THE OWNER (the morning): the words pass (EC23: the import guard; BED's bundle or not); EC31 (which step of MOVE's path layer 1
reads); the 40 NOT_YET words (their rule stops when any row of their window resolves after the fire: never a value at a fire); the list's
layer 0.5 rows (BED and the JUDGE); layer 5's time (it grows with the era: the record of D is the era to D).
