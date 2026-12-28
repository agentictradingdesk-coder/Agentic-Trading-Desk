#!/usr/bin/env python3
# run_day_v48.py (LAYERS, 29 Oct 2026)
# = run_day_v47.py ecbf338a98b7c128 with ONE change, CUT 48, A HOLE COIN: after cut 30, a close that still fails PASSES when its only faults
# are HEALTH H RANGE rows whose out-of-unit values (read from the test day file of the row's producer) all belong to coins our feed did
# not record that day (<tardis>/NOT_RECORDED_<D>.tsv, written by the feed day job); every other verdict PASS; the day's note HOLE_COIN and
# a CLOSE line naming the coins and rows. No list to edit by hand any more (28 Oct: 1000BONKUSDT, header-only files, Z3 S01 = -1, 5 h lost).
# A Tardis day (no NOT_RECORDED file) is as v47. Units: CUT 48 first.
# run_day_v47.py (LAYERS, 29 Oct 2026) = run_day_v46.py 5ab9604cbeba0634 with ONE change: KNOWN30 is KNOWN_FAULT_ROWS_V2.tsv 46e34c10 (V1 + the 28 Oct
# 2026 HEALTH Z3 S01 BONK 00:01 = -1 row: 1000BONKUSDT is in the build roster, not recorded by our feed; proof notes/fail_20261028). Nothing else.
"""run_day_v46.py (LAYERS, 22 Oct 2026; LAB1's MUST 3 for daily v6: "the run of D makes no D+1 file (TRUTH_* out of the daily reader set),
with a test"; THE ) = run_day_v45.py 8ef7b1a9539a29e2 with ONE change:
the READY step (year_ready, step 0b, and its AHEAD twin) is given the home's IN producers LESS every producer whose reader map rows read
past D (a row with last_back > 0, any status: on L0B_READER_MAP_V4 199a1397 TRUTH_PATH, TRUTH_GRADE, TRUTH_NET, TRUTH_MINUTE; none of them
is a member the day builds). So the ready step makes no reader-day of D+1 and no DONE marker of D+1 (22 Oct: TRUTH_MINUTE's book_ticker_v2
and quotes_v2 markers of D+1, every coin NO_FILE, made before D+1's data existed). The run says 'READY <D>: NOT prepared, they read past D:
...' and the READY_PRODUCERS file names them in its '#' line. Units: CUT 46 first (a planted map, and the real map when it is there). v45 follows.
run_day_v45.py (LAYERS, 22 Oct 2026; THE ) = run_day_v44.py 12986c3f9d0ac26e with ONE change: the raw roll is ../raw_v2/raw_roll_year_v6.py
d2e58ee1 (STREAM_WINDOWS_V2: held_ahead 0, no D+1 raw asked) in place of ../raw_v1/raw_roll_year_v5.py 93700ef3. v44 follows.
run_day_v44.py (EDGE1, 18 Oct 2026, PAPER F258): EDITION 44 = run_day_v43.py af70028620ba5f4e + CUT 32, THE ADD-ON PASS
(ADDON_ARCHITECTURE_V4 section 7; MX6): run_day_v44.py --addon <args>
runs the add-on pass of team/BED/seats/EDGE1/proposals/addon/addon_day_v1.py (pinned by its sha16 below: another file STOPS, rc 2) with
the rest of the line (--from D1 --to D2 --producers ... --x1 ... --raw ... --tardis ... --rosters ... --b ... --tmp ... [--workers N]
[--ahead 3] [--first-carry-day D0]): the raw days prepared ahead on the WDBLACK, phase A days in parallel, phase B in order, write,
seal, release. Without --addon v44 = v43 byte for byte in behaviour. Units: CUT 32 in --selftest first.
run_day_v43.py (LAYERS, 17 Oct 2026, PAPER F258): EDITION 43 = run_day_v42.py 6c2608e8a6f133ed + CUT 31, THE BAD RAW LIST (EDGE1
RULING 23:28:53Z (b); the year's 24 Jun RAWCHECK FAIL: tardis/hyperliquid/derivative_ticker_FIL_2026-06-24.csv.gz zero bytes at its head in
the Tardis archive): the raw roll is ../raw_v1/raw_roll_year_v5.py 93700ef3d84a9ae4 (= raw_roll_year_v4 5d4402ec145be86d + BAD_RAW_V1.tsv beside it,
pinned in it: a listed file is not named, so the roll, the check and the preparation of the days ahead never copy it; its copy already
in the year root leaves moved, never deleted; the build reads it as missing, NO_FILE by the cards). Nothing else.
run_day_v42.py (LAYERS, 17 Oct 2026, PAPER F258): EDITION 42 = run_day_v41.py 46552929bfa79f29 + CUT 30, A KNOWN FAULT ROW OF THE DAY
CHECK (EDGE1's ruling 21:09:58Z (a); LAYERS 21:08:35Z). The close of D passes when every FAULT row of its day check is a HEALTH H
RANGE fault of Z3 S01 and the negative Z3 S01 values of the test day are exactly the rows ../year_v1/KNOWN_FAULT_ROWS_V1.tsv (68ae39335807176b)
lists for D (coin, as_of_us, value), each with its proof; every other verdict PASS, every other close step rc 0. The first row: 20260612
WLFI 04:27 -27.0000 (raw derivative_ticker_WLFIUSDT arrival gap 03:57:26 to 04:26:02; backlog rows stamped 03:57 with funding_timestamp
04:00 received 04:26:02; by CARD_Z3_V2 line 42; proof team/LAYERS/notes/fail_20260612/Z3_S01_WLFI_20260612_PROOF_V1.tsv 29574fbf4bdd4140).
The day's note: Z3_KNOWN_ROW. A changed list file, a missing or extra negative value, any other fault: the close fails as in v41.
Without a listed row v42 = v41. Units: CUT 30 first.
run_day_v41.py (LAYERS, 17 Oct 2026, PAPER F258): EDITION 41 = run_day_v39.py c175430fe49148ad + CUT 28, THE BUDGET RE-READ EACH DAY
(THE OWNER 11:25-11:30 Berlin: the year is priority 1, more RAM, days under 8 min). With --year-mem-reread, before each day's plan
(the main day and the early part of D+1 alike) the pool budget is read again: the Mac's available memory now (vm_stat: free,
inactive, speculative, purgeable: the year template's own count, V13) PLUS the memory this job's own pool already holds (the RSS
of every process whose command is day_build_v<N>.py run <P> <D> <J>, poolrun <J> or closeday <J>, and all their children). So the
budget is what other jobs leave, as at the job start, but fresh every day: when lab jobs free memory the next day books more; when
they take it, less. The pool's own guards stay (DB2_SPARE_MB 12,000 free on every admission; the memory guard). A failed read keeps
the budget it had and says so. Without the flag v41 = v39. Units: CUT 28 first.
run_day_v39.py (LAYERS, 16 Oct 2026, PAPER F258): EDITION 39 = run_day_v38.py 05d332fb0c23bd83 + CUT 24, THE DAY-BEFORE READERS EARLY TOO
(ARCH R9 05:35:32Z): A6 and COIN_C1B (E2 of D-1 to D-14), C8 C9 C10 C11 COIN_C1 COIN_C3 (C13 of D-1), D5 (D2, D3 of D-1) and COIN_C2 (A1,
E2, C13 of D-1, its {ROOT}) join the early members (CROSS_DM1). The early part of D+1 links D's OPEN test day into D+1's test root as
<D> (edition 19's TEST ROOT LINK, run.swaps): day_build_v58 part_path reads the member's own root first (a part counts only with its
manifest beside it), so their D parts come from D's test day, where every member of D but FIFTHS has ended rc 0 before the early part
starts (cut 22's GO); the older days come from the year's l0b as before. FIFTHS' FIF14_ROOTS (the test root first) reads D there too.
The files are the same files D publishes (hard links). No test day of D: the early part is NOT OK and the day is built whole. The early
set stays closed by needs (COIN_C1B waits for A6 and COIN_C1; A6 and COIN_C1B, booked at their peaks of about 30 GB, start when D's pool
ends). AND CUT 26 (job 13218, 2 Jan 2026: 16.0 min on v38): (a) D's raw roll, raw check and ready make run BESIDE its early part (cross_join
moved to just before preflight: the roll leaves only files no day D..keep-to reads; 2 Jan's roll was 71 s after the join), (b) the late pool's
order puts FIFTHS first (late_order -> ORDER_LATE.txt; with the day-before readers early its needs are all built, 2 Jan's FIFTHS waited from
10:25:29Z to 10:28:02Z behind them and the preps). Units: CUT 24 first.
run_day_v38.py (LAYERS, 16 Oct 2026, PAPER F258): EDITION 38 = run_day_v37f.py 28e33dafbc9840e7 (v37 + cut 25) + CUT 22, THE OVERLAP ACROSS DAYS
(WP-Y1, YEAR_SPEED_WP_V1; the owner 07:15 Berlin 'can we do those improvements now? you together with Arch', 07:34 Berlin 'okay, build it'):
a year day's last member (FIFTHS, about 240 s alone) and its close, publish and release ran with most of the Mac idle. Now:
  (a) WATCH: beside the pool of day D a watcher reads D's plan and pool log; when every planned member of D STARTED (ARCH R7) and every one
      but FIFTHS ended rc 0 (none with another rc), the EARLY PART of D+1 starts in its own thread (cross_early): D+1's preparation joined (AHEAD, its READY rc 0 required),
      its plan of every member, then ONE pool of its early members with DB2_SPLIT=first (no close) into D+1's test day. While D's pool runs
      (the file DAY_BEFORE_RUNS, DB2_EARLY_FILE) that pool counts at most DB2_EARLY_MB = the budget less FIFTHS's booking less 4,000 MB and
      DB2_EARLY_CORES = the cores less FIFTHS's (day_build_v58 L0_v5g (X4) (X5), already in the home); when D's pool ends the file goes and
      the early pool takes the whole budget.
  (b) THE EARLY MEMBERS: CROSS_EARLY, the 29 members that read no part of another day (their needs inside the list, no '@'; their logs of
      20 Dec 2025, job 13014, name no file of the year's l0b): A1 A2 A4 A5 A7 B1 B2 B3 C1 C2 C3 C4 C5 C6 C7 C12 C13 D1 D2 D3 D4 E1 E2 E3
      NAUTILUS Y3 Z1 Z2 Z3, all in the early pool, booked at their MEASURED PEAKS (ARCH's MEM_Y52_ORDER_V1, pinned; R10 where two days
      share the Mac), only with every same-day need early too (a closed set; else late). MEMORY DECIDES WHEN, NOT WHETHER: while D's pool
      runs, no early member booked over DB2_EARLY_MB starts, even when the early pool is empty (DB2_EARLY_SMALL_MB with DB2_EARLY_UNTIL_S
      0.001, day_build_v58 L0_v5i (X8)); the big ones start the moment D's pool ends. Every other member
      (FIFTHS, the preps, A6, C8 to C11, COIN_C1, COIN_C1B, COIN_C2, COIN_C3, D5: they read D's parts, D's fill or D's cache) is LATE.
  (c) year_day(D+1) joins the early part first (before its raw roll). OK: its pool is only the SECOND pool (layer0_late): the late members, the
      early ones its reused parts, DB2_SPLIT=second (the record appended, the close over the whole day), the same verdict over both pools'
      lines (L0_POOL_BOTH.log), the same close, seal checks, publish, fill promote, pack roll and release. NOT OK (any stop, a missing part,
      no READY): its folders are set aside (renamed .void_early_<stamp>, never deleted) and D+1 is built whole as before.
  (d) A FAILED day D: nothing of D+1 is published; the command joins the early part at its end and keeps it. The last day of a run starts
      none. Off with --no-year-cross; --year-cross-mb N sets the early budget. Units: CUT 22 first.
AND CUT 23, THE ORDER BY THE CHAIN (WP-Y2; ARCH 06:00:27Z; the owner 07:56 Berlin 'start working on Y2 and Y3'): at a year pass's start the
command runs ARCH's team/ARCH/tools/year_order_v1.py 27927d08f6288e95 (pinned) on the year's own recent pool logs (the 14 latest built days before
the pass, a split day's <D>_early log too) into <out>/ORDER_Y.txt and gives it to every pool as --order-file; any other rc or another sha16: NO
order file (the pool's own chain order). The year never takes the July file ORDER_20260722_V1 (POOL_ENV's default DB2_ORDER_FILE is unset in
the year mode). Off with --no-year-order; an explicit --order-file wins. Only the order of admission changes, never a byte.
run_day_v37f.py (LAYERS, 16 Oct 2026, PAPER F258): = run_day_v37.py 1275fa64665c5720 + CUT 25, cut 21's HEALTH match counts a metric's
variants under its base metric (FAILURES_V7: job 13015, 29 Dec 2025: 3 FIFTHS C1 rows of E1.S01 and its 2 variants at the none value with -none,
each proved; HEALTH 'FAULT: FIFTHS 3' of E1 S01; cut 21 keyed the variants apart, 1 != 3, the day FAILED on a known false fault). The key is now
<producer>.<metric before its first dot> (fifths_key) for the C1 rows, all FIFTHS FAULT rows and the HEALTH row. Nothing else. Units: CUT 25 first.
run_day_v37.py (LAYERS, 15 Oct 2026 20:0xZ, PAPER F258): EDITION 37 = run_day_v36.py 1460930042091737 + CUT 21, THE DAY CHECK'S FIFTHS
CUT AT THE NONE VALUE OF A -NONE SIZE (FAILURES_V7 164; job 12488, 21 Nov 2025: all 52 members rc 0, sealed, the close FAIL on 1 FIFTHS C1 row
'c4 0.00005 is the none value 0.00005 (rule 9: never a size)' of ENA E1.S09|w7_off and the HEALTH row 'FAULT: FIFTHS 1' of E1 S09 it makes).
The source: CARD_FIFTHS_V8 rule 9 (a value EQUAL to the none value is none, never a size) and rule 10 (the sizes are |v| of every other number):
ENA's E1 S09 on 14 to 20 Nov holds 2,160 minutes of +0.00005 (its none value: n_none 2160 exactly) and 240 minutes of -0.00005 (16 Nov): those
are sizes of 0.00005, so a cut at 0.00005 is one of the sizes (rule 12b); day_complete_v20.c1_set (line 210) flags a cut equal to the none value
without its sign: a false fault of the check, the producer right. close_known_v21(): the close of D passes when every FAULT row of its day check
is one of (a) cut 17's FIFTHS A2 coverage rows, (b) a FIFTHS C1 row whose every miss is 'c<k> <v> is the none value <v>' with a none value not
0, and the producer's own day files of the pair's window (D-1 back to D-k: 14 days, or k of '|w<k>_off') hold that coin's metric at -none (the
proof, read from the year's l0b; the minutes and the day are said), (c) a HEALTH row 'FAULT: FIFTHS <n>; ...' of a metric whose FIFTHS FAULT rows
are all (b), n of them; every verdict but COVERAGE, FIFTHS and HEALTH PASS (LOOKAHEAD WAIT too), each verdict's count its rows; at least one (b);
the close steps but the day check rc 0; no STOP, ERROR or Traceback. The row's note FIFTHS_NONE_SIZE (and FIFTHS_A2_SETTINGS with (a)).
It runs only when cut 17 said no. The check's own fix (c1_set with the sign) belongs to the check's owner. Units: CUT 21 first.
run_day_v36.py (LAYERS, 15 Oct 2026, PAPER F258): EDITION 36 = run_day_v35.py 489e2cb9d073cbdc + CUT 20, THE COMMAND CLEARS WHAT A
PUBLISHED DAY LEAVES (the owner 12:27 Berlin: 'I think the command itself should clear things right, instead of having an agent monitoring this
constantly'; 12:04 Berlin: 'anything that is no raw data and we are not going to use again can be deleted'): (b) after every PUBLISHED year day
(its row PASS, its fill promoted, its pack roll) the day check cache of its test folder (work_DB2/drivers_<name>/judge_scratch/work_XDAY/cache,
about 1.0 GiB a day, day_complete_v22 line 285) and its members' packs-link folders (work_DB2/<D>_<name>/links_*, hard links that keep rolled
packs alive) are removed; a RELEASE line says the folders and the bytes held only there; (a) at the start of every year run the same for every
PASS row of YEAR_DAYS.tsv (RELEASE SWEEP: the days published before, by any edition). Never the published files, the test day, the pickles (the
fill is linked into Y/fill) or raw data; a link is never followed; a FAIL row's folders stay for a look; a failure is said, never a stop.
Units: CUT 20 first.
run_day_v35.py (LAYERS, 15 Oct 2026, PAPER F258): EDITION 35 = run_day_v34.py bb64ebe4bcd57b70 + CUT 19, ADD MEMBERS TO A PUBLISHED YEAR DAY
(the owner 07:05 Berlin: 'do we need to rebuild the whole day? can't we just do that one producer? ... only that producer and the ones that depend
on that one ... otherwise we waste time'): --year-add (with --year-remake, under a new --year-tag) builds ONLY the members of --only 0=... on a
published day; every other member file of the version in force (<P>.tsv.gz, parts/<P>.manifest.tsv, parts/<P>.inputs.tsv, parts/<P>.coins.tsv)
is CARRIED: hard-linked into the test day before the pool starts (the same files, never rebuilt) and named in the pool's reuse field, so the
day build's own record writes them REUSED and its close assembles the manifest, the coin view and the seal over the WHOLE day, and its day
check judges the whole day. The ready step makes the items of the added members only; the pack probe (ETHUSDT's book ticker) runs only when
an added member reads book_ticker_v2 by the year's reader map (each reader checks its packs against the raw anyway). The verdict judges every expected member's files, the manifest
and the seal, and the pool's END line rc 0 of the members built here (a carried member has none in this pool). Cut 18 then compares (the
carried members EQUAL, the added NEW) and publishes the new version beside the old (note ADDED_TO_<old>). Without --year-add every line runs
as edition 34. EDITION 34 FOLLOWS.
run_day_v34.py (LAYERS, 15 Oct 2026, PAPER F258): EDITION 34 = run_day_v33.py 4611afb607ffe87a + CUT 18, THE RE-MAKE OF A PUBLISHED YEAR DAY
(the owner 06:33 Berlin: 'fix 10-12 October and re-run them'; FAILURES_V7 152; EDGE1 15 Oct 00:52:51Z (3), (4)): --year-remake builds days
that ARE published (each must be; a day not published STOPS, rc 6), under a NEW --year-tag (its <D>_<tag> must not exist, else STOP), by the
same steps as any year day (raw roll, ready make, layer 0 by the test path, verdict, close, seal check of the test day); then, BEFORE anything is
published, year_remake_v1.compare: every member file of D's version in force against the test day's, the lines after the '#' header lines byte
for byte; a member that differs or is gone FAILS the day (nothing published, rc 5), except the members of --year-remake-lax (default D1, ARCH's
rule 18), whose differing lines are counted and said; a member only in the re-make is NEW. REMAKE_COMPARE.tsv in the day's run folder. With
--year-remake-test the day stops there (compared, never published; row TEST, not recorded). Otherwise year_remake_v1.publish_remake: the new
version beside the old one (nothing moved or deleted), its _r2roots link, the pointer replaced in one rename; the YEAR_DAYS row PASS with the
note REMAKE_OF_<the old version>. Without --year-remake every line runs as edition 33. EDITION 33 FOLLOWS.
run_day_v33.py (LAYERS, 14 Oct 2026, PAPER F258): EDITION 33 = run_day_v32.py d1bc06af9ff374f9 + CUT 17, THE DAY CHECK'S FIFTHS A2 FALSE FAULT (job
12254, 24 Sep 2025, the 52: every member rc 0, sealed, FIFTHS PASS, but day_complete (v17's A2 coverage, kept to v28) wrote 7 FAULT rows COVERAGE A2
FIFTHS F01, F03 to F08 'MISSING: setting of SETTINGS_FIFTHS_V9.tsv (...) with no name in the part': its setting_seen() finds a setting only in a
name that carries it as a prefix, and FIFTHS' settings are classes of names (the list of record), never a prefix, so the check can never see them
(the 2026 line's DAY_COMPLETE_20261009_V1 has the same 7 rows); FIFTHS' own check is the day check's FIFTHS section). fifths_a2_only(): the close
passes when EVERY other close step is rc 0, no STOP/ERROR/Traceback in its log, the day check's verdicts are PASS but COVERAGE (FAIL) and
LOOKAHEAD (PASS or WAIT), and its FAULT rows are exactly those (COVERAGE, A2, FIFTHS, a setting of F01 F03 F04 F05 F06 F07 F08, 'MISSING: setting
of SETTINGS_FIFTHS_V9.tsv'), as many as COVERAGE's FAULT count; the row's note FIFTHS_A2_SETTINGS and a line say so. Units CUT 17.
EDITION 32 FOLLOWS.
run_day_v32.py (LAYERS, 14 Oct 2026, PAPER F258): EDITION 32 = run_day_v31.py 352f0625bbbd832f + CUT 16, THE PREP_LVF FILL WINDOW IN THE YEAR (the owner
21:48 and 21:55 Berlin: layer 0 only, all 52 producers; job 12235's 24 Sep: the 11 PREP_LVF stopped in 2 s, FileNotFoundError: the year root has no
fill/): --year-fill-keys FILE (one <P>_<key16> a line, FILL_KEYS_V1: each named by the member's own driver, job 12252) makes Y/fill/<P>_<key> for
every family at the pass's start (prep_db2_lvfill only needs the folder: a day's fill is made from that day alone; the window it links is LEVELS'
read), and after every PUBLISHED day D links D's fill of every family (work_DB2/<D>_<name>/pickles/lvfill/<k>/<D>.pkl.gz, the members' OUT) into
Y/fill/<k>/ by a hard link, KEY.txt beside once, so the next days' window holds it (FILL PROMOTE line; a family with no D file is named). Units CUT 16.
EDITION 31 FOLLOWS.
run_day_v31.py (LAYERS, 14 Oct 2026, PAPER F258): EDITION 31 = run_day_v30.py 520fdb68dd38ffc9 + CUT 15, THE NEXT PASS PREPARED TOO (the owner
21:22 Berlin: 'get as far as possible with the days making sure they run one after the other as fast as possible'; the runner kills a job after
4 hours, so the year runs as a chain of passes of about 15 days, and each pass's first day paid its whole preparation, about 8 minutes):
--year-prep-to <YYYYMMDD> (default: --to) lets the preparation of the days ahead (raw window and ready items) run past the pass's last day, up to
that day; the roll of each day keeps the raw of the days ahead up to it; nothing past --to is built; the end joins every preparation as in v29.
The next pass, filed behind this one in the same queue, finds its first days prepared. (b) FIFTHS' ROOTS in the year: the pool's FIF14_ROOTS = the
day's test root and the year's l0b (job 12235's 24 Sep: FIFTHS read the test root and the 2026 line's volat_l0b, no 2025 day there, and made its
values from D alone: 252,153 values without the 14 days before). Units: CUT 15 first.
run_day_v30.py (LAYERS, 14 Oct 2026, PAPER F258): EDITION 30 = run_day_v29.py c8851d58029a36ae + CUT 14, THE PACK ROLL (the owner 20:30 to 20:44
Berlin: 'the year build is taking a lot of space and never giving any space back'; 'the one command should deal with that too'; 'We can delete them';
ARCH 18:41:33Z ruled the one definition; HANDOVER V4 O3): the year's packs that no later day reads are DELETED by team/LAYERS/scripts/year_v1/
pack_roll_year_v1.py (pinned): a pack of reader r and day d goes when d < F + first_back(r) (the reader map in force, the least first_back of its IN packs
rows), F = the next day the pass builds; its markers copied into Y/pack_roll/<F>/ first, a receipt PACKROLL_<F>.tsv. It runs (a) once at the start
of the pass, F = the first day, before anything is built (the backlog of earlier passes), and (b) after every PUBLISHED day D, F = D+1 (the preparation
of the days ahead makes only reader-days at or after F + first_back: never one the roll removes). A roll that fails is said in RUN.log and never stops the
pass (the day is published; the next roll tries again). --no-year-pack-roll turns it off; --year-pack-keep-min N keeps N days back for every reader
(layer 0.5 would need 31). Units: CUT 14 first.
run_day_v29.py (LAYERS, 14 Oct 2026, PAPER F258): EDITION 29 = run_day_v28.py eb116a742ddd4101 + CUT 13 (FAILURES_V7 rows 139 to 142;
job 12187 stopped 15 Sep at READY: 34 items BEFORE_ONBOARD; notes/EDGE_CASE_NEW_COIN_V1.md; the owner 19:07 Berlin 'a one command that builds days one
after the other flawless, no stops' and 19:13 'a feature in the command for adding a new coin that has no previous record'):
  (a) THE YEAR PACKER: year_ready's --pk is ARCH's year edition team/ARCH/tools/pk_year_v1 (PKY: coins_for leaves out a coin before its roster
      onboard date), never the 80-coin line's work_wd/work_PK (which packed ASTER, onboard 19 Sep, as NO_FILE on 10 to 17 Sep, so the ready
      check refused those markers); layer 0's pool imports the same packer (PYTHONPATH starts with PKY).
  (b) ONE RAW WRITER: the preparation's raw copies go through raw_roll_year_v4.copy_locked (the roll's own flock, per file; a '.part' name per
      process and thread): 15 and 16 Sep's preparation died in 7 s on one '.part' name, two threads copying one file.
  (c) THE DAYS AHEAD KEEP THEIR RAW: the day's roll is raw_roll_year_v4 with --keep-to min(D + depth, the last day): 15 Sep's roll deleted the
      17.11 GB 17 Sep's preparation had just copied.
  (d) NO MAKER OUTLIVES THE COMMAND: at its end (any rc) the command waits for every preparation still running (12187's 17 Sep ready make ran
      on 4 minutes after the job ended).
  (e) NEW COIN (the edge case): from the year's rosters' onboard dates, each day logs 'COINS <D>': the coins its week lists, the coins not yet
      trading (no raw, no packs before their onboard date) and the new coins (trading for under 14 days, inside the year); its YEAR_DAYS note
      names them (NOT_YET_<coin>, NEW_COIN_<coin>); and once at the start, before anything runs, every marker, pack or link of a coin on a day
      before its onboard date is MOVED (never deleted) to <Y>/aside/before_onboard_<job>/ with a receipt (ASIDE_BEFORE_ONBOARD.tsv): a marker
      holding such a row moves whole and its reader-day is made again by the year packer.
  The YEAR_DAYS note keeps the day's own notes (FIRST_DAY_SKIP_..., the coins) beside the close's (v28 replaced them). Units: CUT 13 first.
run_day_v28.py (LAYERS, 14 Oct 2026, PAPER F258): EDITION 28 = run_day_v27.py 3022b3a4c9a587c1 + CUT 12 (FAILURES_V7 row 138; the owner's law 'no waiting time between days': job 12182's 12 Sep waited 323 s, its preparation took 649 s (raw copy 193 s + year_ready 456 s at --workers 4) against a 6-minute build): (a) --year-ahead-depth K (default 3, the owner 18:35 Berlin: 'update the new 2-3 day preparation in the command itself'; 1 = v27): at each day D the days D+1..D+K not yet started are prepared, each one's raw copy at once and its ready make only after the day before it has finished its preparation (a chain: one ready make at a time, so no two makers touch the same packs); (b) --year-ready-workers N (default 12; 4 = v27) for year_ready's --workers, in the day's own ready step and in the preparation (the pack makers ran 4 coins at a time: book_snapshot_25_v1's 50 coins took 604 coin-seconds in 154 s). Nothing else changed. Units: CUT 12 (7) before CUT 11.
run_day_v27.py (LAYERS, 14 Oct 2026, PAPER F258): EDITION 27 = run_day_v26.py 49be570da81a662c + CUT 11 (FAILURES_V7 row 136, notes/EDGE_CASE_TRACE_V1.md; job 12175's trace counted 9 programs started and 88 rmtree removals, placed in the wrong folder, as writes): the trace is l0h_trace_v4 (l0h_trace_v3 loaded as usercustomize: a removal placed by its folder handle, a program by the PATH, a script by the Popen's cwd) in place of l0h_trace_v2, in all 3 places (layer 0, layer 0.5, the layers); the year's isolation check is year_isolation_v3 (way p listed as PROGRAM, never a fault; a path the trace could not place is a fault) in place of v2. Nothing else changed. Units: CUT 11 (4) before CUT 10.
run_day_v26.py (LAYERS, 14 Oct 2026, PAPER F258): EDITION 26 = run_day_v25.py acbec62a9c25e0bf + CUT 10 (the owner 16:41 Berlin): THE FIRST DAY: --year-first-skip <file> names the members not run on the year's first day (they STOP without a part of the day before: COIN_C2, job 12161); every other day unchanged; the day's row note FIRST_DAY_SKIP_<names>. V25 follows.
run_day_v25.py (LAYERS, 14 Oct 2026, PAPER F258): EDITION 25 = run_day_v24.py 76dd396927ba945e + CUT 9 (the owner 16:21, 16:31 Berlin; ARCH_DATAFLOW_V1 section 3): in the year mode the NEXT day is prepared while a day builds: its raw window copied in and its ready items (packs, fire lists, trades fill) made in a thread started right before layer 0 of D; D+1 joins it first, so its own roll and ready find the work done. --no-year-ahead turns it off. V24 follows.
run_day_v24.py (LAYERS, 14 Oct 2026, PAPER F258): THE ONE COMMAND, EDITION 24 = run_day_v23.py 7d98d5ab0ddeebc7 with ONE change, CUT 8 of the year mode (job 12156: READY made 10 Sep's engine fire list from root_year52, which holds no fire files, 0 rows; the year's fires are in root_year52r, the line profile's FOR): --year-for <dir> sets the year's VOLAT_FOR for READY (--for) and for the members (the pool's env); without it, as v23. Units CUT 8 year_for 2 checks. V23's header follows.
run_day_v23.py (LAYERS, 14 Oct 2026, PAPER F258): THE ONE COMMAND, EDITION 23 = run_day_v22.py 88162123fcc2c2b7 with ONE change, CUT 7 of the year mode (job 12153 stopped after its READY: 'the raw book_ticker of 20250909 is not in the year's store'): on the year's FIRST day (--first-day) the preflight's raw check and the pack probe check D only, not D-1 (probe_days); every other day as v22. Units: CUT 7 probe_days 3 checks first in --selftest. (The layer 0.5 year mode, once made, takes the next edition.) V22's header follows.
run_day_v22.py (LAYERS, 12 Oct 2026, PAPER F258): THE ONE COMMAND, EDITION 22 = run_day_v21.py 182d2675bc642dc3 with ONE change, (N) THE DAY'S MEMBERS FILE FROM THE GATE (FAILURES_V7 row 122): with --l05-recipe-late, a gate line 'MEMBERS <file>@<sha16>' (one at most; run_days_v5 (M) puts ARCH's step v12's there) replaces --l05-members once checked (the file at its sha16, its members the recipe's parts, its header the given file's); said ('L05 MEMBERS LATE'), RUN.json 'l05_members_late'; else STOP at the gate, the engine never started. EDITION 21's text: run_day_v21.py (LAYERS, 12 Oct 2026, PAPER F258): THE ONE COMMAND, EDITION 21 = run_day_v20.py 3c8fb303c898ab9a with ONE change, (U) THE LAYER 0.5 RESUME: --l05-resume <the stopped run's out> --layers 05 --base <the same> --tag05 <its engine tag>: the engine runs again in that run's folders with the same tag, keeps every part with its manifest and runs only the rest (FAILURES_V7 117, 121, 122); then ARCH's checks and the verdict on every member. EDITION 20's text: run_day_v20.py (LAYERS, 12 Oct 2026, PAPER F258): THE ONE COMMAND, EDITION 20 = run_day_v19.py f02a066f77b476d5 with ONE change: the C13.day roots in the folder the recipe's C13_day_key row names (a provisional day's own roots, ARCH's step v5 onward), else the shared work_L05/roots/C13D_v1 (11644 stopped at the late recipe: the root was in PROVISIONAL_ROOTS_20261011_11644/C13D_v1). Edition 19's text:
run_day_v19.py (LAYERS, 12 Oct 2026, PAPER F258): THE ONE COMMAND, EDITION 19 = run_day_v18.py 40ea511319e4d3d6 with ONE addition:
  (Y) every swapped day (--l0-swap) is also linked into layer 0's test root drivers_<name>/r2_l0b/<day>, right after the test day is made
      there and before any member runs: layer 0's members read a day's built parts there first (COIN_C2: D-1's A1, E2, C13; 11458).
EDITION 18'S TEXT: run_day_v18.py (LAYERS, 12 Oct 2026, PAPER F258): THE ONE COMMAND, EDITION 18 = run_day_v17.py (085991b74429a0d8) with ONE addition, for
the NEW days (9, 10, 11 Oct; to catch up with the live layer), whose
layer 0.5 inputs (the sandboxes, A6D, C13.day, LEVELS' map, the keeps, the days row) ARCH's step l05_inputs_day_v2 makes only after the
day's SEAL (ARCH 05:01:22Z); made by make_run_day_v18.py:
  (L) THE LATE RECIPE: --l05-recipe-late (needs --l05-gate and --l05-recipe): --l05-recipe is the BASE (ARCH's V23), checked at the start
      without its checks of the day itself (A6D's day root of D, the C13.day roots of D-1 and D, the days file's row of D: they do not
      exist yet); when the gate says GO, its next line 'RECIPE <file>@<sha16>' (one, else STOP) is the day's own recipe: read with EVERY
      check of the day (read_recipe as edition 8) and with the base's engine, members, schedule, delays and parts (else STOP: only the day's
      rows may differ); layer 0.5 then runs on it (layer05 reads run.recipe when it starts). Said in the log ('L05 RECIPE LATE'), RUN.json
      ('l05_recipe' the day's, 'l05_recipe_late': base and late). Any STOP there: the engine never started, the second pool stopped.
  (L1) THE GATE AND A SEALED DAY: the second pool ending rc not 0 while the engine waits stops the run only when the day is NOT sealed;
      when the test day holds SEAL_<D>.tsv and the close log says 'CLOSE <D> seal check rc 0' (a test day's close check after the seal
      ends rc 5: 11355), the engine goes on waiting for GO (said once: 'AFTER the seal'). The gate's verdict is its file's FIRST line.
EDITION 17: run_day_v17.py (LAYERS, 12 Oct 2026, PAPER F258): THE ONE COMMAND, EDITION 17 = run_day_v16.py (96c64e96c69ed366) with ONE addition, for
the days in one pass (ARCH
04:41:12Z (a): "each day must end flawless or the next day's layer 0.5 does not start"); made by make_run_day_v17.py:
  (G) THE OWNER'S GATE: --l05-gate <file> (absolute; needs --overlap) [--l05-gate-s N, default 7200]: when layer 0 has ended rc 0 with
      every part written, the run does NOT start layer 0.5's engine until <file> holds a first word GO; a first word STOP, N seconds
      without GO, or the second pool ending rc not 0 while it waits stop the run (the engine never started, the second pool stopped by
      SIGTERM, rc 5). The second pool (the day-build, beside layer 0 with --early-second) goes on while the engine waits. Said in the
      log ('L05 GATE'), RUN.json ('l05_gate': the file, the seconds waited, the verdict). The driver of the days (run_days_v1) writes
      GO when the day before ended flawless.
EDITION 16: run_day_v16.py (LAYERS, 12 Oct 2026, PAPER F258): THE ONE COMMAND, EDITION 16 = run_day_v15.py (1a750382e1b6dea8) with ONE addition, for
the owner's 20 minutes; made by make_run_day_v16.py:
  (C) ARCH'S TWO CHECKS OF THE LAYER 0.5 DAY SIDE BY SIDE: the fire check (fire_check_v3, a fork pool of K over the parts) beside the
      spot raw (spot_raw_v4, K workers over the coins), then the day verdict as before; --l05-check-k FIRE,SPOT (two whole numbers, 1 to
      16; needs layer 05) gives their K (unset: 3 and 3, edition 8's). ARCH 03:27:46Z: both read only, neither reads what the other
      writes, each prints its own file (11346, 11353: 30 s then 11 s on 3 workers each, the Mac idle). Said in the log ('L05 CHECKS SIDE
      BY SIDE'), RUN.json ('l05_check_k'). With --print: one after the other, nothing run (as before).
EDITION 15: run_day_v15.py (LAYERS, 12 Oct 2026, PAPER F258): THE ONE COMMAND, EDITION 15 = run_day_v14.py (335408195d8f870b) with ONE addition, for
the owner's 20 minutes (layer 0's pool leaves the Mac 20% idle, ARCH's sampler 11286; about 1,500 CPU s of layer 0.5's day build need no
layer 0 member); made by make_run_day_v15.py:
  (Y) THE EARLY SECOND POOL: --early-second N (with --split and --overlap; a home with day_build_v58's L0_v5g edits (X0) to (X6)): the
      second pool starts BESIDE the first, once the first pool's built record is there (it appends to it), with DB2_EXT_MEMBERS = the
      first list (each member waits for its first-pool members' DONE markers, its close for all of them), DB2_EARLY_FILE = <out>/L0_RUNNING
      (there while the first pool runs; moved aside, never deleted, when it ends), DB2_EARLY_CORES = N (its cores cap until then; then its
      own), DB2_EARLY_MB = --early-mb (its budget until then, when given), DB2_MARK_READ = <out>/BARRIER_MARK_L0 (no admission while it is
      fresh); the first pool gets DB2_BARRIER_MARK = <out>/BARRIER_MARK_L0 (its own; the engine keeps <out>/BARRIER_MARK, the second
      pool's) and DB2_MARK_ONLY = --mark-only (default A6,COIN_C1B,C6: their waits for the Mac's memory put the mark up, without barring
      the first pool). Layer 0.5's engine starts when the first pool ends, as before. The first pool failing (rc, a part missing, the day
      sealed) stops the second (SIGTERM: its members stopped with it) and the run. Said in the log ('EARLY SECOND POOL'), RUN.json
      ('early_second'). Without --early-second: edition 14.
EDITION 14: run_day_v14.py (LAYERS, 11 Oct 2026, PAPER F258): THE ONE COMMAND, EDITION 14 = run_day_v13.py (b7dd1794f8d635cb) with TWO additions, for
ARCH's engine l05_day_v70_arch (recipe ONE_COMMAND_L05_V8, 20:27:53Z: the provisional seal V70 and the barrier's mark V69); made by
make_run_day_v14.py:
  (E) --l05-env NAME=VALUE (repeatable; NAME upper case, digits and '_'; needs layer 05): put into layer 0.5's engine's environment LAST
      (after the recipe's exports), said in the log ('L05 ENV') and RUN.json ('l05_env'); for v70: L05_OVERLAP_PROVISIONAL=1 and
      L05_OVERLAP_NEEDS=... . With --overlap the run also gives the engine L05_DAYBUILD_MEMBERS = the split's second list, comma (unless
      --l05-env names it).
  (K) THE BARRIER'S MARK: with --split, both pools get DB2_BARRIER_MARK=<out>/BARRIER_MARK (a home with day_build_v58's (M), L0_v5b on,
      writes it while a barred member waits for memory and moves it aside after; another home ignores it), and with --overlap the engine
      gets L05_BARRIER_MARK=<the same> (v69 on: no new part starts while it is there). Said in the log ('BARRIER MARK'), RUN.json
      ('barrier_mark').
EDITION 13: run_day_v13.py (LAYERS, 11 Oct 2026, PAPER F258): THE ONE COMMAND, EDITION 13 = run_day_v12.py (cb0bf054cdf1de46) with ONE addition, for
ARCH's (A) of 20:15:13Z (LEVELS, MOVE and WORDS on their own inputs, not on the SEAL: the engine must see when a prep member's output is
whole); made by make_run_day_v13.py:
  (D) THE DONE MARKERS: with --split, the run makes <out>/done and gives it to both pools as DB2_DONE_DIR (a home with day_build_v58's
      edit (D), L0_v5a, writes DONE_<P>_<D> there per member ended rc 0, whole: a temp file renamed; a home without it ignores the
      variable) and to layer 0.5's engine as L05_DONE_DIR; said in the log ('DONE MARKERS') and RUN.json ('done_dir'). Without --split,
      edition 12 line for line.
EDITION 12: run_day_v12.py (LAYERS, 11 Oct 2026, PAPER F258): THE ONE COMMAND, EDITION 12 = run_day_v11.py (742e9c357184dd41) with ONE addition, THE
OVERLAP (LAYERS' proposal 17:49Z, ARCH's YES and his engine's side 18:19:10Z: l05_day_v67_arch, L05_OVERLAP_DIR, L05_OVERLAP_SEAL), for the
owner's 20 minutes; made by make_run_day_v12.py:
  (O) --overlap <P,P,..> (with --split, --l05-recipe whose engine reads L05_OVERLAP_DIR, and --layers 0,05): when the split's first pool
      has ended (layer 0's parts written), the l0 root is made at once (the swaps; D -> the OPEN test day folder, where the second pool
      writes its parts and the close then seals in place), and layer 0.5's engine starts BESIDE the second pool, its environment naming
      L05_OVERLAP_DIR = the test day folder and L05_OVERLAP_SEAL = the parts given (they wait for the day's SEAL; ARCH's ruling: LEVELS,
      WORDS, MOVE); the engine's gate waits for the fire list in the open day, each part for its own layer 0 files, and the day's checks
      after the SEAL (v67). WORDS' pre step is not run (WORDS then reads layer 0 itself, the same text). The command waits for the second
      pool (its seal and close), compares layer 0 as before, then waits for layer 0.5 and runs ARCH's checks as before. The order should
      put Y1, Y2, Y3 and SIDE first (the engine's gate waits for Y3 and SIDE). Without --overlap the run is edition 11's.
EDITION 11: run_day_v11.py (LAYERS, 11 Oct 2026, PAPER F258): THE ONE COMMAND, EDITION 11 = run_day_v10.py (514a73f729e103e4) with ONE change, for the
owner's 20 minutes (11248: the second pool's close took 286 s, of which the day check 185 s and the compare after it ran while nothing
else could start); made by make_run_day_v11.py:
  (S2) THE ENGINE AT THE SEAL: with --split, the second pool runs beside the command; as soon as its close says 'CLOSE <D> seal check rc
      0' (the day sealed and its seal checked, in work_DB2/<D>_<test>/JOB<job>_CLOSE.log), the command goes on (the l0 root, its compare,
      layer 0.5's engine) while the close's day check and compare end beside it; the pool is waited for at the end and its rc said
      ('SPLIT LAYER 0.5 DAY-BUILD CLOSE'), as edition 9 said it (information: the close's checks after the seal). A pool that ends
      without that line (a member failed, no seal) is handled as in edition 10. RUN.json's split gains close_rc.
EDITION 10: run_day_v10.py (LAYERS, 11 Oct 2026, PAPER F258): THE ONE COMMAND, EDITION 10 = run_day_v9.py (f1a92ebc830eb36a) with ONE change, for ARCH's
recipe ONE_COMMAND_L05_V3 (18:07:00Z: the engine l05_day_v66_arch with A1D, its schedule L05_SCHEDULE_V10, its members V2 with A1D);
made by make_run_day_v10.py:
  (R2) WITH --l05-recipe, THE RECIPE'S OWN SCHEDULE AND MEMBER SET: the schedule is the recipe's file at the recipe's sha16 (read_recipe
      checks it), passed to the engine as --schedule <file>@<sha16>; the layer 0.5 home's copy of the schedule is no longer required (the
      delays still are: the home's copy at the recipe's sha16). The member set is the recipe's parts (the preflight checks --l05-members
      against them), so the members file may add or leave out a member of the home's register (said: 'new: ...', 'not in it: ...'); its
      header must still be the home register's. Without a recipe, edition 9's checks, line for line.
EDITION 9: run_day_v9.py (LAYERS, 11 Oct 2026, PAPER F258): THE ONE COMMAND, EDITION 9 = run_day_v8.py (3a35922811dc01c8) with THREE additions and
one line more, for the owner's split, through ARCH 17:09:56Z
NOW."
SPLIT NOW") and his 18:59 ("October 7 has to run layers 0 and 05 in one pass flalessly", "and in under 20 minutes"); made by
make_run_day_v9.py:
  (P) --split <layer 0's list>@<sha16>,<layer 0.5's day-build list>@<sha16> (ARCH's SPLIT_L0_MEMBERS_V1 and SPLIT_L05_MEMBERS_V1): layer
      0's plan is made as before (every IN member), then run as TWO pools of the same test day, each timed: the first with the members of
      the first list (DB2_SPLIT=first: the day build's L0_v4x (S) leaves the close to the second pool), checked to end rc 0 with every
      part of its members written (a PREP_ member writes none) and the day not sealed; then the second with the members of the second
      list (DB2_SPLIT=second: their needs inside the first pool are met, the build record appended, the close over both pools' parts:
      the first list given as the day's earlier parts). The two lists must be the plan's members exactly, neither in both; a plan that
      reuses parts STOPS (a test builds every part). L0_POOL.log is the first pool's log, L05DB_POOL.log the second's; 'SPLIT LAYER 0'
      and 'SPLIT LAYER 0.5 DAY-BUILD' lines give their times; then layer 0.5's engine as before (its own time).
  (W) --l0-swap <day>=<version folder>@<its SEAL sha16> (repeatable): in the l0 root (and so in layer 0.5's pin), that day is that sealed
      version folder, not the date pointer's (ARCH's ruling 17:16:32Z (2): in the test, 6 Oct as layer 0 read it, 20261006_r11, the 80
      coins; the pointer volat_l0b/20261006 stays r8). Not D; the folder named <day>_r<n>, its SEAL_<day>.tsv at that sha16.
  (Q) --equiv <file>@<sha16>: banner fields proven equal (a speed edition with the same rows: C2 v8 = v7, A6 v4 = v3; ARCH 17:14:38Z),
      one pair a line ('producer P <file> <sha16>' TAB 'producer P <file> <sha16>', the same P): set as DB2_EQUIV for every step, so the
      day build's compare (compare_rows_v1 of the home, L0_v4x (Q)) and this run's layer 0 compare count such a part SAME when every byte
      after its banner is the same.
  PATHS: one line in RUN.log naming every folder the run reads or writes.
  None of them in the year mode (refused). Without them the run is edition 8's.
EDITION 8: run_day_v8.py (LAYERS, 11 Oct 2026, PAPER F258): THE ONE COMMAND, EDITION 8 = run_day_v7.py (a814177690a8b2ec) with TWO additions, for
); made by make_run_day_v8.py:
  (S) --store-dir <an absolute folder ending in binance-futures>: the TEST's own raw store (raw_window_v1.py makes it from the line's
      build/raw/MANIFEST_<D>.tsv): the preflight's raw files, the pack probe, the plan and the pool read it (VOLAT_STORE), and the pool's
      environment is checked to carry it; never the line's build/raw nor the archive; not with --store archive nor the year mode.
      Why: build/raw moves on (on 11 Oct it holds 8 Oct's window), and a pack reader whose day is not in its store rebuilds the pack from
      nothing (prod_reader_liquidations_v7.pack_fresh; ARCH 15:27:16Z and 15:37:21Z: 7 Oct's tests 11202 and 11204).
  (R) --l05-recipe <ONE_COMMAND_L05_V1.tsv>@<sha16> (ARCH, job 11205): layer 0.5 of the 80
      coins as ARCH's test day ran it (job 10979, step 8), on THIS run's layer 0 (L05_L0B: the l0 root, the test day in it): its engine
      (l05_day_v65_arch, sha16 checked), its editions view (row 586), its two sandboxes, VOLAT_FOR (root_live80r, the days file's row of
      D agreeing), the caches and the keeps it names (cloned into the run), its args (--k, --day-workers, --mem-mb as the footprint cap,
      --check) and L05_SLOTS, ARCH's exports (VOLAT_FOR, L05_SLOW, L05_DELAYS_FILE), the code and registers IN FORCE (the view names
      prod_E1_v3, which the home's code lacks), the layer 0.5 home's Mac copies of the member, part, root, pass, shape, source cache, day
      product and serve forms (the owner's law); the members: --l05-members, required, the recipe's register carried onto the home's
      copy (l05_members_home_v1.py: the same producers); WORDS' pre step BESIDE the engine as 10979 (WORDS reads its file when there,
      else bed_words_v10 exactly: the same text); then ARCH's checks of the day (fire_check_v3 on the l0 root's day, spot_raw_v4 on this
      run's raw store, day_verdict_v2 against KNOWN_FAILS_V1: rc 0 OK, 2 EDGE pass as in 10979, 3 STOP fails; both sandboxes verified
      unchanged), COMPARE 05 'L05 CHECKS <D>: PASS|FAIL'. Everything checked in the preflight before anything is made. No compare with a
      layer 0.5 day in force unless --ref 05 names one (the 80 coins' 7 Oct has none).
EDITION 7: run_day_v7.py (LAYERS, 11 Oct 2026, PAPER F258): THE ONE COMMAND, EDITION 7 = run_day_v6.py (7ca264cd68742f25) with ONE addition,
THE YEAR MODE (YEAR_PREP_V1 Y6; ARCH 11:42:18Z: way (B) and its 4 conditions; made by make_run_day_v7.py; beside it year_l0_v2.py and
year_isolation_v2.py):
  python3 run_day_v7.py <A> --to <B> --year <Y> --year-l0b <name> --year-tag r<n> --year-env VOLAT_STORE=<raw root>
          --year-env VOLAT_PACKS=<packs> --year-env DB2_PACKS_ROOT=<packs> --job <J> --out <new folder> --l0-home <home>
          --l0-pin <sha16> --layers 0 [--first] [--expect <file: one member a line>] [--only 0=<members>] [--name <stem>] [--trace]
          [--year-allow <folder> ..] [--year-tardis <root> --year-rosters <dir> --first-day <YYYYMMDD>] [--mem-table ..]
          [--order-file ..] [--pool-env ..]
  The days A..B in order, layer 0 only, each into the year's layer 0 root Y/<l0b> (ARCH's YEAR_START_V1 section 2: Y
  ${DATA_DRIVE}/volat_year52, l0b). CUT 2 (found before any run, LAYERS' fault): the year's raw store and packs are the year's own
  (--year-env: VOLAT_STORE, VOLAT_PACKS and DB2_PACKS_ROOT, all three required, none the 80-coin line's folder or inside it; the
  preflight's raw files are looked for in the year's VOLAT_STORE, the pack probe reads the year's packs, the trace allows writes in the
  year's packs); cut 1 kept the 80-coin line's (POOL_ENV). --store is refused with --year. CUT 3 (ARCH 13:07:17Z note (1): COIN_C2's
  cache is the year's own, judge_scratch/year52/cache_l0b): --year-allow <folder> (repeatable): a folder the members may write in (the
  trace's allow list): an absolute folder, neither a root in force, the 80-coin line's packs, raw store or cache_l0b, nor the year's
  raw store, nor inside or holding one. CUT 4 (ARCH 13:50:16Z (1): "THE RAW ROLL IS YOURS ... BY EXACT PATHS"): with --year-tardis
  <the Tardis root> --year-rosters <the year root's roster folder> --first-day <YYYYMMDD>, each day's step (0) is the year's rolling raw
  window: raw_roll_year_v1.py (team/LAYERS/scripts/raw_v1, beside this file's folder, sha16 pinned) 'roll <D>' into the parent of the
  year's VOLAT_STORE (its folder binance-futures), then 'check <D>'; either failing stops the day before anything is built (the row
  FAIL, note RAW). The source is never listed (the tool names every file). CUT 5 (ARCH 14:08:50Z): the roll is raw_roll_year_v2.py
  (B1: check names every coin file of the window and fails on any absent, a known gap only through --year-raw-gaps <file>@<sha16>;
  B2: no coin file before the coin's roster onboard date); step (0b), with --year-ready <tool>@<sha16> --year-reader-map
  <file>@<sha16>: ARCH's year_ready_v1.py 'make' (or 'check' with --year-ready-mode check) for D: the packs of the day's producers'
  reader-days, the fire lists (--year-fire-kinds, engine by default: positions is the owner's open decision), the trades fill; its
  roots the year's (K = VOLAT_PACKS, KF = DB2_PACKS_ROOT, VOLAT_FOR = the root above --year-rosters, the archive's binance-futures,
  the shared extcheck), its code the layer 0 home's (day_build_v58, prod_reader_fire_list_v1, build_trades_packs_v2) and the packer
  work_wd/work_PK; the producers = the home's IN members (READY_PRODUCERS.txt); a fail stops the day before anything is built (the
  row FAIL, note READY). CUT 6 (ARCH 14:21:33Z (B6), the owner's yes 'Yes, delete the copies (Recommended)'): the roll is
  raw_roll_year_v3.py: a copy leaving the window is deleted only when its original on the Tardis root is there (by its exact path)
  with the same size and mtime, any other leaving entry moved out and named; it stops before anything when the Tardis store is not
  there or the two roots are one. Nothing else changed. Each day D:
  (1) nothing of D published in Y yet; unless --first on A, the day before published in Y with its PASS row (year_l0_v2.previous_ok);
  (2) the day build's TEST path as edition 6 builds a test day (the test name <stem><yymmdd>, the stem --name or y<J>), with the year's
      root as the members' root: DB2_L0B and DB2_L0B_OLD for the day build (which hands DB2_L0B on to its processes: envpfx; a test
      member reads its own test root, then DB2_L0B: day_build_v58 line 1585), VOLAT_L0B for the members that read it by name
      (prod_C6_v3's l0b_root); the version tag r<n>; edition 6's compare with a day in force is not run (a year day has none);
  (3) the verdict (year_l0_v2.verdict: every expected member rc 0 in the pool's log, its files, the manifest and the seal exactly them;
      expected = --expect, else the plan's members without the preps, kind prep) AND the close (year_l0_v2.close_ok: assemble, by coin,
      editions, seal, seal check and day complete each rc 0 in the close's log; a day complete whose only verdict not PASS is
      LOOKAHEAD WAIT passes as on the real path, with the note LOOKAHEAD_WAIT; the test's compare not judged);
  (4) THE WRITE TRACE (ARCH (3)) on the year's first day (--first) always, on every day with --trace: year_isolation_v2 on the day's
      trace: no read of a root in force, no write outside Y, the day's test folders (work_DB2/drivers_<test>, <D>_<test>,
      pool_<test>_<J>), its run folder, the year's packs (cut 2) and the --year-allow folders (cut 3), hb/DB2.txt (the day build's board) listed as a known write, every expected member traced;
  (5) the home's own seal check (l0b_seal_v1.py check) of the test day; (6) year_l0_v2.publish into Y/<l0b>/<D>_<tag> (hard
      links, read-only, its _r2roots link, the pointer last); (7) the seal check again in Y; (8) the row in Y/YEAR_DAYS.tsv (PASS with
      its note, or FAIL and the day's RUN.log says why).
  The first failure stops the range (rc 5; rc 6 for a refusal before the day is built). The range's log is <out>/RUN.log and
  <out>/YEAR_RUN.json; each day's run <out>/<D>/. Refused: --layers other than 0, --to before A, a --year-tag not r<n>, --base, --ref,
  --real, --tag, --print; a year root that is or holds a root in force (year_l0_v2.FORBIDDEN and this command's own roots), or exists
  without its mark.
  ARCH (1), THE TEST PATH AGAINST THE REAL PATH (day_build_v58: closeday line 2154, close_steps36 line 3422, close_steps15, final_days):
  the test close runs the real close's steps (assemble, by coin, editions, seal, seal check, day complete) and adds its compare; it
  skips the real path's final step (final_days, R1 to R4: older versions moved to volat_l0b_old, the pointer, the seal check of the
  final, the final log's row), which (6) to (8) stand for (a year day has no older version); and its close stops on a day check whose
  only verdict not PASS is LOOKAHEAD WAIT, which the real close passes (edition 47 (F)): (3) passes it as the real close does.
EDITION 6: run_day_v6.py (LAYERS, 11 Oct 2026, PAPER F258): THE ONE COMMAND, EDITION 6 = run_day_v5.py (06425be11f29bfad) with TWO changes:
  (E) THE POOL'S ENVIRONMENT AS ITS JOB'S SHELL SETS IT. The day build's command prefix holds shell forms: with DB2_AUDIT_DIR (--trace)
      it is 'PYTHONPATH=<code>/db2_audit_v1${PYTHONPATH:+:$PYTHONPATH}'. Editions 3 to 5 gave that text to the pool as it stands, so no
      member found the audit's site (the folder name holds '${PYTHONPATH'): job 11130's trace held 2 processes and 0 members (MY FAULT,
      found 11 Oct 11:4xZ; its parts and compares stand, its code check did not cover the members). Now each value is expanded as bash
      does, against the environment the pool starts with: ${X:+WORD} (WORD when X is set and not empty), ${X} and $X; any other $ form
      STOPS. The expanded names are said in the log.
  (M) --l05-members <file>@<sha16>: a TEST copy of layer 0.5's members register in place of the home's (e.g. one member's row naming
      another form, C10's step form edition 3); its sha16 checked, its header and its members the home's (else STOP); the rows that
      differ named in the log and RUN.json; the fill view and the pack caps then apply to it as to the home's.
Nothing else changed.
EDITION 5: run_day_v5.py (LAYERS, 11 Oct 2026, PAPER F258): THE ONE COMMAND, EDITION 5 = run_day_v4.py (ea87e98a0c250fce, ARCH APPROVED
09:43:07Z) with ONE addition, for the CPU probe of layer 0.5's pack cap (LAYERS 10:3xZ: COIN_C10 decoded 47,106 MB of packs for a cap of
3,000 MB, 728 packs let go and loaded again): --pack-caps <P>:<MB>[,<P>:<MB>..] makes a COPY of layer 0.5's members register (after the
fill view, when there is one) whose 8th column pack_cap_mb holds those numbers for those members, and the engine reads the copy (its name
and sha16 in the log and RUN.json); a member not in the register, a number under 100 or a register without the column STOPS. A pack cap
changes no row (the same packs, loaded once or again), only the decode work and the memory. Nothing else changed.
EDITION 4: run_day_v4.py (LAYERS, 11 Oct 2026, PAPER F258): THE ONE COMMAND, EDITION 4 = run_day_v3.py (8b3017456036ca0a) with ARCH's review
of 08:48:12Z: (F1) --mem-table STOPS when it does not name a member of the plan: no member is ever counted at the plan's MB (the day
build's count from whatever ran since DB2_PEAKS_SINCE, the variance the owner removed at 10:35 Berlin); and the selftest runs the
capture unit (1) first and catches an exception of the flow units as a FAIL line of its own, so a planted break names its unit.
EDITION 3 (run_day_v3.py) = run_day_v2.py (6ba9dc65a04f84d5) with THREE changes:
  (1) THE FIX of job 10994 (rc 5 at its first step; LAYERS' bug): layer 0's IN list (--only 0=IN, the default) is the newest row of
      every producer with status IN in the home's register, read by the day build's own pe_newest() (the rows its view is made of)
      before its main; edition 2 asked editions(), which needs the view main makes, and stopped (FileNotFoundError on the empty name).
  (2) --mem-table <tsv> (columns member, mb): each member of layer 0's plan is counted in the pool at the table's MB, not the plan's
      (the plan counts a member at its highest peak in any pool since DB2_PEAKS_SINCE plus 10 percent, every coin count mixed: 8 Oct
      counted A6 at 35,300 MB and D5 at 29,200 MB for a 225 MB day, so each waited for an empty pool, then ran alone). A member the
      table does not name keeps the plan's MB (listed). The pool gets the new spec; BUILD_PLAN.tsv carries it. mem_order_v1.py makes
      the table from the pools of the same coin count.
  (3) --order-file <txt>: the pool's DB2_ORDER_FILE (one member a line, admitted first in that order) in place of the July file
      ORDER_20260722_V1.txt; mem_order_v1.py writes the longest chain first.
  RUN.json names both files with their sha16. Nothing else changed.
EDITION 2 (run_day_v2.py): = run_day_v1.py (23565b5ea76aa607, its TEST mode unchanged)
with ONE addition, the REAL mode for layers 1 to 5 over a range of days (YEAR_PREP_V1 Y6: the live days from 7 Oct, the year build):
  python3 run_day_v2.py <A> --to <B> --job <J> --out <new folder> --real --homes <folder holding L1, L1T, L2, L4, L5>
          [--layers 1,2,4,5] [--only 1=<families> | 4=<families> | 5=slice] [--l0b <layer 0 root>] [--settings1 <tsv>] [--settings5 <tsv>]
          [--state] [--make-twin-home <old L1 home>] [--workers N] [--print]
  Each producer runs its own range A..B straight into the named homes, in order: prod_L1_v9, prod_L1_notes_v1, prod_L1_win_v1,
  prod_L1_twin_v1 (into L1T, when 2 or 5 runs), prod_L2_v4 (--no-state unless --state: PAIRSTATE, 3.8 GB, on the range's last day),
  prod_L4_v4, prod_L5_v4, prod_L5_slice_v1. Before anything: every day of the range has its sealed layer 0 day (--l0b, default
  volat_l0b) and its sealed layer 0.5 day (the root of layer 1's settings, I33), or the homes' finals a layer reads when the layer
  before is not run. After each producer: EVERY day of the range has a NEW sealed version in the home (never a silent skip), else
  STOP. Layers 0 and 0.5 are refused (in force they are built by ARCH's range job); the old homes (volat_lyr) are refused;
  --only 5=v4 is refused (a new layer 5 day without its slices). A day that already has a final gets a new version (nothing is written
  over); the later days that carry its totals are not rebuilt (plan_lyr_v1.py names them): said in the log.
  --make-twin-home <old L1 home>: when <homes>/L1T is not there, it is made as links to every day of that home (the era before).
  Also in edition 2, for TEST runs: --pool-env NAME=VALUE (repeatable) adds a variable to layer 0's pool (S1's profiles: PYTHONPATH of
  speed_s1/prof_site and S1_PROF_DIR).
EDITION 1 (run_day_v1.py): THE ONE COMMAND FOR LAYERS 0 TO 5 OF ONE DAY. The owner (11 Oct, 07:30 Berlin):
"make sure layers 0-5 run on one day, that the command can also execute layers individually, that inside each layer it can execute it
modularly, let's say 1 specific producer only". Layers 0 and 0.5 are run_l0l05_day_v4.py's blocks (29d9900dd3345810: the capture of the
day build's own plan, the pack probe, the homes kept as made), layer 0 now in the day build's TEST mode; layers 1, 2, 4 and 5 run their
producers by parts (lyr_parts) into test homes.

  python3 run_day_v1.py <D> --job <J> --out <new folder> [--layers 0,05,1,2,4,5] [--only <layer>=<names>] [--base <earlier out>] ...
  python3 run_day_v1.py compare <test home> <reference home> <D> [--families F,F]   (layers 1 to 5: every part's arrays, the keys aside)
  python3 run_day_v1.py --selftest

TEST MODE ONLY: nothing in force is written or moved, and the homes of the code stay as made (a file a run adds in one is moved to
<out>/home_outputs). Each layer reads the layers before it from THIS run when they ran, else from --base's run, else from the day in force.
  0    the home's day build, its pool in TEST mode (pool <D> --test <name> --tag <the version in force> --only <members>): every write in
       work_DB2/drivers_<name> (the test day r2_l0b/<D>, sealed by its close) and work_DB2/<D>_<name>; then <out>/l0root = a link to every
       day of volat_l0b, <D> -> the test day. Compared with the version in force (compare_rows_v1, the members both hold).
  05   layer 0.5 from its home (ARCH's sandbox, the caches cloned, WORDS' pre step, the engine) into <out>/l05/<D>_<tag05>, reading layer 0
       through the run's layer 0 root; <out>/l05view = the links of volat_l05, <D> -> it (layer 1's fire view: its settings copy's I33
       root). Compared with layer 0.5's day in force (compare_l05_v1).
  1    prod_L1_v9 (FIRE, READ, CNT, EDGE, WORD), prod_L1_notes_v1 (NOTE), prod_L1_win_v1 (WIN, COIN, WORDW) into <out>/homes/L1
  1T   prod_L1_twin_v1 (when 2 or 5 runs): the layer 1 day in the old twin format, read by layer 2 and the slices, into <out>/homes/L1T
  2    prod_L2_v4 --no-state into <out>/homes/L2
  4    prod_L4_v4 into <out>/homes/L4
  5    prod_L5_v4 (DP, DC, TC, REC), then prod_L5_slice_v1 (SLP, SLC) into <out>/homes/L5
  A test home <out>/homes/<L> is a MIRROR: a link to every day entry of the layer's home in force (volat_lyr_mod/<L>; L1T: volat_lyr/L1),
  the day's own entries left out so the day is built whole (kept for a run of one producer, whose other parts are carried by reference);
  the earlier days (the window, the era's totals, the days x cells table) are read through the links. A built layer is checked: the
  test home's day must be a NEW sealed version made here (never a silent skip). Layers 1 to 5 are compared part by part with the home
  in force or the --base run's (compare: every array the same; the meta keys that differ are named: SAME_ARRAYS); the twin by its prove.
--layers 0,05,1,2,4,5 (default all): any subset, run in this order. Every program runs with L1_V7_DIR = the Mac's copy of ARCH's
  prod_L1_v7_arch.py (team/ARCH/scripts/code_l1, f44b799223081a1a): no code is read from a drive.
--only <layer>=<names> (repeatable) runs ONE PRODUCER (or a few) of a layer: 0=<members> (the pool's --only; default IN = every IN member
  of the home's register, the preps too, as an r-version); 05=<members> (the engine's --only); 1=<families> (prod_L1_v9 and
  prod_L1_win_v1 --families; notes whole; the other families carried by reference from the day the run starts from); 4=<families>
  (prod_L4_v4 --families --force); 5=v4 or slice (one of the two programs; slice on the day's L5 final, v4 a new day of DP to REC);
  2 has no producers apart (refused). With --only and no --layers, only that layer runs. A layer 0 or 0.5 run of a few members leaves the
  day incomplete: no later layer runs.
--base <out of an earlier run>: that run's roots, homes and settings (its RUN.json) are the day in force for this run, so one producer
  rebuilt against a full run of the same day must give the same parts.
--print: layer 0's plan made for real (the day build's own 'pool --print'); every other step printed, nothing built.
rc: 0 built and every compare the same; 1 built, a compare differs; 5 a step failed (later layers not run); 6, 7 a check before or
between the layers."""
import argparse, datetime, glob, hashlib, json, os, re, shlex, shutil, subprocess, sys, tempfile, time

MAC = os.path.isdir('${DATA_DRIVE}') and os.path.isdir('${HOME_DIR}')
HM = os.path.expanduser('~/mnt')
ME = os.path.abspath(__file__)
S = os.environ['L0_SCRATCH']
R = os.environ['L0_FX']
VOLAT_L0B = '${DATA_DRIVE}/volat_l0b'
VOLAT_L05 = '${DATA_DRIVE}/volat_l05'
L0H = R + '/testbed/value_audit/code/L0_v1'
L05H = R + '/testbed/value_audit/code/L05_v3'
T = R + '/team/LAYERS/scripts/home_v1'
CODE = R + '/testbed/value_audit/code'
SETTINGS_L1 = R + '/testbed/value_audit/registers/SETTINGS_L1_V6.tsv'
V7_DIR = R + '/team/ARCH/scripts/code_l1'                                               # the Mac's copy of prod_L1_v7_arch.py
V7_PIN = 'f44b799223081a1a'
LYR = {'L1': '${DATA_DRIVE}/volat_lyr_mod/L1', 'L1T': '${DATA_DRIVE}/volat_lyr/L1', 'L2': '${DATA_DRIVE}/volat_lyr_mod/L2',
       'L4': '${DATA_DRIVE}/volat_lyr_mod/L4', 'L5': '${DATA_DRIVE}/volat_lyr_mod/L5'}
PROGS = {'L1_v9': ('L1_v9/prod_L1_v9.py', 'a6f82fed0b6854e6'), 'L1_notes': ('L1_win_v1/prod_L1_notes_v1.py', 'c714adf857f5a9c5'),
         'L1_win': ('L1_win_v1/prod_L1_win_v1.py', 'cb5ed96cb40cb200'), 'L1_twin': ('L1_twin_v1/prod_L1_twin_v1.py', 'd32da7e1d1dce032'),
         'L2_v4': ('L2_v4/prod_L2_v4.py', '74250a8f8c5eefa9'), 'L4_v4': ('L4_v4/prod_L4_v4.py', 'ce54e4b06c03da98'),
         'L5_v4': ('L5_v4/prod_L5_v4.py', '97ecdbac4db1f5a6'), 'L5_slice': ('L5_slice_v1/prod_L5_slice_v1.py', '21d1266332dedd32'),
         'lyr_parts': ('lyr_parts_v1/lyr_parts.py', '48e292114b24012e')}
L5_V4_FAMS = ('DP', 'DC', 'TC', 'REC')
POOL_ENV = [('VOLAT_PACKS', S + '/packs_l0b'), ('DB2_PACKS_ROOT', S + '/packs_l0b_fill'), ('DB2_SPARE_MB', '5000'),
            ('DB2_LIVE_LAG_FILE', S + '/work_JUDGE/NO_LAG_FILE_load_hold_only_{D}.txt'), ('DB2_LOAD_HOLD', '1000'),
            ('DB2_PEAKS_SINCE', '2026-10-08T04:00:00Z'), ('VOLAT_STORE', S + '/build/raw/binance-futures'),
            ('DB2_ORDER_FILE', S + '/work_JUDGE/speed/ORDER_20260722_V1.txt'), ('DB2_POOL_CORES', '10'), ('PYTHONDONTWRITEBYTECODE', '1')]
L05_SLOW = 'reader_v6:liq_arr:liq_t:-1325000;reader_v7:liq_arr:liq_t:-1325000'
SB_REUSE = (S + '/work_ARCH/sandbox/packs_10589', S + '/work_ARCH/sandbox/packs_l0b_10589', S + '/work_ARCH/sandbox/RANGE_10589.txt')
CACHES = ((S + '/work_ARCH/srccache_v13', 'srccache'), (S + '/work_ARCH/levels_rw_v13', 'levels_rw'), (S + '/work_ARCH/build_v13/wrd_keeps_10589', 'keeps'))
SCH_PIN, PE328_PIN = 'a88aed15a2c36bbe', '83f2cbbd725fb7a4'
ENGINE_REL, ENGINE_PIN = 'team/LAYERS/scripts/home_v1/l05_test/l05_day_v63_arch_floor120.py', 'c426d9da38fa4a82'   # job 10949's engine: v63, floor 120 GB
L05_FIRE = (R + '/team/ARCH/tools/fire_check_v3.py', '75b4d13bb6a0f06d')                # edition 8 (R): ARCH's checks of a layer 0.5 day (job 10979)
L05_SPOT = (R + '/team/ARCH/tools/spot_raw_v4.py', 'd78359b5ae6a1962')
L05_VERDICT = (R + '/team/ARCH/tools/day_verdict_v2.py', 'fc07938679c8f3e0')
L05_KNOWN = (S + '/work_ARCH/KNOWN_FAILS_V1.tsv', 'a88c3be78ad31509')
L05_SBX_REL, L05_SBX_PIN = 'drivers/work_REPLAY/code/l05_sandbox_v6.py', '7ef91e76ded8f4d0'   # the home's copy of ARCH's sandbox verify
RECIPE_KEYS = ('engine', 'members', 'schedule', 'editions', 'only', 'L05_SANDBOX', 'L05_PACKS', 'L05_PACKS_FILL', 'VOLAT_FOR', 'C13_day_key', 'A6D',
               'WRD_SD', 'L05_SRC_CACHE', 'L05_LEVELS_CACHE', 'L05_DELAYS', 'env', 'args', 'days')
VIEWS = S + '/work_DB2/editions/views'                                                  # the day build's editions views (layer 0.5 reads the day's)
ARCHIVE = '/Volumes/Expansion/volat_archive/pulled_20260910_eramap/tardis/binance-futures'
CLONE = ['cp', '-cR']                                                                   # macOS clones (no bytes); the selftest: cp -R
ALL = ['0', '05', '1', '2', '4', '5']
NAMES = {'0': 'layer 0', '05': 'layer 0.5', '1': 'layer 1', '2': 'layer 2', '4': 'layer 4', '5': 'layer 5'}


def L(p):
    if MAC:
        return p
    return p.replace('${DATA_DRIVE}', HM + '/WDBLACK').replace('/Volumes/Expansion', HM + '/Expansion').replace('${HOME_DIR}/dev', HM + '/dev')


def sha16(p):
    h = hashlib.sha256()
    with open(L(p), 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()[:16]


def year_for(a, ros):
    """cut 8 (LAYERS, 14 Oct 2026, job 12156): the year's VOLAT_FOR: --year-for when given (the line profile's FOR, the root holding the year's fire
    files, e.g. root_year52r), else as cut 5: the root above --year-rosters"""
    f = getattr(a, 'year_for', None)
    return f.rstrip('/') if f else os.path.dirname(os.path.dirname(ros.rstrip('/')))


def probe_days(a, D):
    """cut 7 (LAYERS, 14 Oct 2026, job 12153): the days whose raw and ETHUSDT pack the preflight and the pack probe check: D-1 and D, but on the
    year's FIRST day (--first-day, the raw roll's) only D: no raw or pack exists before it (the roll names nothing before it, READY marks those
    items BEFORE_FIRST_DAY)"""
    yr = getattr(a, 'year_roll', None)
    return [D] if (yr and yr[2] == D) else [shift(D, -1), D]


def shift(D, k):
    return (datetime.date(int(D[:4]), int(D[4:6]), int(D[6:])) + datetime.timedelta(days=k)).strftime('%Y%m%d')


def utc():
    return datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')


def env_table(home):
    """the home's ENV.tsv as [(name, value)]"""
    ls = [l.rstrip('\n').split('\t') for l in open(L(home + '/ENV.tsv')) if l.strip() and not l.startswith('#')]
    return [(r[0], re.sub(r'(?:^|(?<=[\s,=:;]))/[^\s,=:;]*?(?=/testbed/value_audit/code/L0_y52f11(?:[/\s,=:;]|$))', lambda m: os.environ['L0_FX'], r[1]) if os.environ.get('L0_FX') else r[1]) for r in ls[1:]]   # layer0 V1.0 (PATCHES_V1): the L0 home's paths as this home holds them


CAPTURE = r"""import json, os, sys
capf = sys.argv[1]; sys.argv = sys.argv[2:]; sys.path[0] = os.getcwd()
import day_build_v58 as DB
if '--only' in sys.argv and sys.argv[sys.argv.index('--only') + 1] == 'IN':      # IN = every IN member of the register, preps too
    sys.argv[sys.argv.index('--only') + 1] = ','.join(sorted(P for P, e in DB.pe_newest().items() if (e.get('status') or 'IN').strip() == 'IN'))   # edition 3 (1)
_fp2 = DB.file_pool2
def file_pool2(days, tag, do_file, test, plans, xs, notes, checks, budget, maxpar, heavy, E, csha, eds, SDRV, cores=DB.POOL_CORES, here=None):
    if do_file:
        raise SystemExit('STOP: the capture is for --print only')
    cmd = DB.envpfx() + 'DB2_POOL_CORES=%g ' % float(cores) + '$PY day_build_v%d.py poolrun %d %d %d %d %s >> "$L" 2>&1; r=$?' % (
        E, 900000, budget, maxpar, heavy, ' '.join("'%s'" % x for x in xs))
    with open(capf, 'x') as f:
        json.dump(dict(cmd=cmd, xs=list(xs), days=list(days), tag=tag, budget=budget, maxpar=maxpar, heavy=heavy, E=E, csha=csha, cores=float(cores)), f)
    return _fp2(days, tag, do_file, test, plans, xs, notes, checks, budget, maxpar, heavy, E, csha, eds, SDRV, cores, here)
DB.file_pool2 = file_pool2
sys.exit(DB.main())
"""                                                                                     # v4 edition 3: the day build's own --print


PROBE = r"""import os, sys
sys.path[0] = os.getcwd()
import prod_reader_book_ticker_v2 as R
bad = 0
for D in sys.argv[1:]:
    out = os.path.join(os.environ['VOLAT_PACKS'], R.PACK_DIR, 'ETHUSDT', '%s.npz' % D); p = R.path_of(R.STORE, 'ETHUSDT', D)
    ok = os.path.exists(out) and os.path.exists(p) and R.pack_fresh(out, p)
    print('PACK PROBE %s: %s against %s: %s' % (D, out, p, 'FRESH' if ok else 'NOT FRESH (no pack, no raw file, or another source: the readers would rebuild it)'), flush=True)
    bad += not ok
sys.exit(1 if bad else 0)
"""                                                                                     # v4 edition 4 (c): the home's own reader judges the packs


SHX = re.compile(r'\$\{(\w+):\+([^}]*)\}|\$\{(\w+)\}|\$(\w+)')


def expand_env(ev, base):
    """edition 6 (E): the prefix's values as the job's shell expands them against base (the environment the pool starts with)"""
    out = {}
    for k, v in ev.items():
        def one(m):
            if m.group(1):
                return re.sub(r'\$\{(\w+)\}|\$(\w+)', lambda n: base.get(n.group(1) or n.group(2)) or '', m.group(2)) if base.get(m.group(1)) else ''
            return base.get(m.group(3) or m.group(4)) or ''
        w = SHX.sub(one, v)
        if '$' in w:
            raise SystemExit('STOP: the pool\'s environment %s=%r holds a shell form this command does not expand' % (k, v))
        out[k] = w
    return out


def parse_plan(text, cap):
    """the day build's 'pool --print' text and the capture of its file_pool2 arguments -> dict(budget, maxpar, heavy, D, tag, test, spec,
    reuse, editions, members, env, E, xs); STOP unless the print agrees with the capture (v4 edition 3)"""
    m = re.search(r'^CMD (.*)$', text, re.M)
    if not m:
        raise SystemExit('STOP: no CMD line in the plan')
    full = cap['cmd']
    if m.group(1) != full[:1500]:
        raise SystemExit('STOP: the printed CMD line is not the captured command cut at 1,500 characters')
    if len(cap['xs']) != 1:
        raise SystemExit('STOP: the plan has %d days, not one' % len(cap['xs']))
    D, tag, test, spec, reuse = cap['xs'][0].split('|')
    i = full.find('$PY ')
    if i < 0:
        raise SystemExit('STOP: no $PY in the captured command')
    m2 = re.match(r"\$PY day_build_v(\d+)\.py poolrun (\d+) (\d+) (\d+) (\d+) '([^']*)'", full[i:])
    if not m2 or (int(m2.group(1)), int(m2.group(3)), int(m2.group(4)), int(m2.group(5)), m2.group(6)) != (
            cap['E'], cap['budget'], cap['maxpar'], cap['heavy'], cap['xs'][0]):
        raise SystemExit('STOP: the captured command is not its own arguments')
    ev = dict(kv.split('=', 1) for kv in full[:i].split() if '=' in kv)
    sp = [(x.split(':')[0], int(x.split(':')[1])) for x in spec.split(',') if x]
    mp = [(P, int(mb)) for P, mb in re.findall(r'^MEMBER PLAN %s (\S+): (\d+) MB' % D, text, re.M)]
    if mp != sp:
        raise SystemExit('STOP: the MEMBER PLAN lines (%d) are not the captured members (%d)' % (len(mp), len(sp)))
    nre = len([x for x in reuse.split(',') if x and x != '-'])
    sm = re.search(r'; %s (\d+) members(?:, (\d+) reused)?' % D, text)
    if not sm or (int(sm.group(1)), int(sm.group(2) or 0)) != (len(sp), nre):
        raise SystemExit('STOP: the plan\'s summary line does not say %d members, %d reused' % (len(sp), nre))
    return dict(budget=cap['budget'], maxpar=cap['maxpar'], heavy=cap['heavy'], D=D, tag=tag, test=None if test == '-' else test, spec=spec,
                reuse='' if reuse == '-' else reuse, editions=ev.get('DB2_EDITIONS'), members=[P for P, _ in sp], env=ev, E=cap['E'], xs=cap['xs'][0])


def read_mem_table(p):
    """edition 3 (2): {member: mb} from a TSV with member and mb columns ('#' lines skipped); STOP on a name twice or no such columns"""
    rows = [l.rstrip('\n').split('\t') for l in open(L(p)) if l.strip() and not l.startswith('#')]
    if not rows or 'member' not in rows[0] or 'mb' not in rows[0]:
        raise SystemExit('STOP: the memory table %s has no member and mb columns' % p)
    t = {}
    for r in rows[1:]:
        d = dict(zip(rows[0], r))
        if d['member'] in t:
            raise SystemExit('STOP: the memory table %s names %s twice' % (p, d['member']))
        t[d['member']] = int(d['mb'])
    return t


def mem_spec(spec, table, floor=600):
    """edition 3 (2): the plan's spec 'P:MB,...' with each member at the table's MB -> (spec, [(P, old, new)], [kept]); edition 4 (F1):
    a member the table does not name STOPS (kept is always empty)"""
    out, chg, kept = [], [], []
    miss = [y.split(':')[0] for y in spec.split(',') if y and y.split(':')[0] not in table]
    if miss:
        raise SystemExit('STOP: the memory table does not name %d member(s) of the plan: %s (edition 4: no member is counted at the plan\'s MB)' % (len(miss), ','.join(miss)))
    for y in [y for y in spec.split(',') if y]:
        P, mb = y.split(':')
        if table[P] < floor:
            raise SystemExit('STOP: the memory table counts %s at %d MB (at least %d)' % (P, table[P], floor))
        out.append('%s:%d' % (P, table[P]))
        if table[P] != int(mb):
            chg.append((P, int(mb), table[P]))
    return ','.join(out), chg, kept


def plan_text(p, J, name, E, csha, view, label):
    """the BUILD_PLAN.tsv the day build's file_pool2 writes into a test's day folder (its test branch)"""
    return ('# BUILD_PLAN %s pool %s: day_build_v%d.py %s; editions %s %s; job %s; %d members, %d reused; planned %s\n'
            'job_id\tjob\tkind\tday\tmem_mb\tworkers\tmembers\treused\n%d\t%s\tpool\t%s\t%d\t%d\t%s\t%s\n') % (
        p['D'], label, E, csha, os.path.basename(view), sha16(view), name, len(p['members']),
        len([x for x in p['reuse'].split(',') if x and x != '-']), utc(), J, name, p['D'], p['budget'], p['maxpar'], p['spec'], p['reuse'] or '-')


def link_root(dst, src_root, swap=None):
    """a folder of links: every day pointer of src_root (an entry named YYYYMMDD that is a link) to the folder it resolves to now;
    swap {D: folder} first"""
    os.makedirs(L(dst)); n = 0
    for x in sorted(os.listdir(L(src_root))):
        p = os.path.join(L(src_root), x)
        if re.match(r'^\d{8}$', x) and os.path.islink(p):
            t = (swap or {}).get(x) or os.path.realpath(p)
            if not MAC:
                t = t.replace(HM + '/WDBLACK', '${DATA_DRIVE}')
            os.symlink(t, os.path.join(L(dst), x)); n += 1
    for x, t in (swap or {}).items():
        if not os.path.lexists(os.path.join(L(dst), x)):
            os.symlink(t, os.path.join(L(dst), x)); n += 1                            # a day the root does not hold yet
    return n


def view_day(src, dst):
    """a sealed day seen under another name (layer 0.5's gate reads only a folder named <D>_r<n>): the same tree, every file a hard link
    (no bytes; a symlink where the volume refuses one); -> files"""
    os.makedirs(L(dst)); n = 0
    for dp, dn, fn in os.walk(L(src)):
        rel = os.path.relpath(dp, L(src)); d = L(dst) if rel == '.' else os.path.join(L(dst), rel)
        if rel != '.':
            os.makedirs(d)
        for f in sorted(fn):
            try:
                os.link(os.path.join(dp, f), os.path.join(d, f))
            except OSError:
                os.symlink(os.path.join(dp, f), os.path.join(d, f))
            n += 1
    return n


def mirror(dst, src_home, D, keep):
    """a test home: a link to every day entry of src_home (its pointers stay pointers), the entries of D left out unless keep;
    .tmp folders left out. Returns (links, D's entries left out)"""
    os.makedirs(L(dst)); n = out = 0
    for e in sorted(os.listdir(L(src_home))):
        if not re.match(r'^\d{8}', e) or e.endswith('.tmp'):
            continue
        if not keep and (e == D or e.startswith(D + '_') or e.startswith(D + '.')):
            out += 1; continue
        os.symlink(os.path.join(src_home, e), os.path.join(L(dst), e)); n += 1
    return n, out


def settings_copy(src, dst, root):
    """layer 1's settings with the FIRE_VIEW row's root (I33, column key) -> root; every other byte the same"""
    lines = open(L(src)).read().split('\n')
    hi = next(i for i, l in enumerate(lines) if l.startswith('setting\t'))
    h = lines[hi].split('\t'); ki, ii = h.index('key'), h.index('input')
    hit = []
    for i, l in enumerate(lines):
        c = l.split('\t')
        if i > hi and len(c) == len(h) and c[ii] == 'FIRE_VIEW':
            c[ki] = root; lines[i] = '\t'.join(c); hit.append(c[0])
    if len(hit) != 1:
        raise SystemExit('STOP: %s has %d FIRE_VIEW rows, want 1' % (src, len(hit)))
    os.makedirs(os.path.dirname(L(dst)), exist_ok=True)
    with open(L(dst), 'x') as f:
        f.write('\n'.join(lines))
    return hit[0]


def listing(home):
    """every file under a home, relative to it"""
    out = set()
    for dp, dn, fn in os.walk(L(home)):
        for f in fn:
            out.add(os.path.relpath(os.path.join(dp, f), L(home)))
    return out


def move_new(home, before, dst):
    """the files a run added inside a home -> dst/<the same sub-path> (mv -n: nothing deleted, nothing written over)"""
    new = sorted(listing(home) - before); bad = []
    for r in new:
        d = os.path.join(L(dst), r); os.makedirs(os.path.dirname(d), exist_ok=True)
        if os.path.lexists(d) or subprocess.run(['mv', '-n', os.path.join(L(home), r), d]).returncode != 0 or os.path.lexists(os.path.join(L(home), r)):
            bad.append(r)
    return new, bad


def final_of(home, D):
    """the day's sealed final through the home's pointer (realpath), or None"""
    p = os.path.join(L(home), D)
    if not os.path.lexists(p):
        return None
    f = os.path.realpath(p)
    return f if os.path.exists(os.path.join(f, 'SEAL_%s.tsv' % D)) else None


def resume_check(a, D, layers, only):
    """edition 21 (U): --l05-resume <out>: everything a resume of layer 0.5 in that run's folders needs, before anything (SystemExit)"""
    rs = getattr(a, 'l05_resume', None)
    if not rs:
        return None
    rs = rs.rstrip('/')
    if layers != ['05'] or '05' in only:
        raise SystemExit('STOP: --l05-resume %s: --layers 05 only and no --only 05 (the engine keeps every part with its manifest and runs the rest)' % rs)
    if not a.base or os.path.realpath(L(a.base.rstrip('/'))) != os.path.realpath(L(rs)):
        raise SystemExit('STOP: --l05-resume %s: --base must be the same run (its roots are the day this resume reads)' % rs)
    if not a.tag05:
        raise SystemExit('STOP: --l05-resume %s: --tag05 <the stopped engine\'s tag> (the same tag resumes)' % rs)
    if not os.path.isdir(L(rs + '/l05/_build_%s/%s' % (a.tag05, D))):
        raise SystemExit('STOP: --l05-resume: no engine build %s/l05/_build_%s/%s to resume' % (rs, a.tag05, D))
    for x in ('runs/%s_%s/l0pin' % (D, a.tag05), 'srccache', 'levels_rw', 'keeps', 'dayprod'):
        if not os.path.exists(L(rs + '/' + x)):
            raise SystemExit('STOP: --l05-resume: %s/%s is not there' % (rs, x))
    return rs


def parse_args_layers(a):
    """-> (layers in order, only {layer: [names]}); SystemExit on a request the command refuses"""
    norm = {'0.5': '05', 'L0': '0', 'L05': '05', 'L1': '1', 'L2': '2', 'L4': '4', 'L5': '5'}
    only = {}
    for x in a.only or []:
        k, _, v = x.partition('=')
        k = norm.get(k, k)
        names = [n for n in v.split(',') if n]
        if k not in ALL or not names:
            raise SystemExit('STOP: --only %s: want <layer>=<names>, a layer of %s' % (x, ','.join(ALL)))
        if k == '2':
            raise SystemExit('STOP: --only 2: layer 2 builds its parts together (prod_L2_v4 has no families option); run --layers 2')
        if k == '5' and not set(names) <= {'v4', 'slice'}:
            raise SystemExit('STOP: --only 5=%s: layer 5 has two programs, v4 and slice' % v)
        if k in only:
            raise SystemExit('STOP: --only %s twice' % k)
        only[k] = names
    if a.layers:
        ls = [norm.get(x.strip(), x.strip()) for x in a.layers.split(',') if x.strip()]
        bad = [x for x in ls if x not in ALL]
        if bad:
            raise SystemExit('STOP: --layers %s: unknown %s' % (a.layers, ','.join(bad)))
        layers = [x for x in ALL if x in ls]
    else:
        layers = [x for x in ALL if x in only] if only else list(ALL)
    for k in only:
        if k not in layers:
            raise SystemExit('STOP: --only %s names a layer this run does not run (--layers %s)' % (k, ','.join(layers)))
    for k in ('0', '05'):
        part = k in only and not (k == '0' and only[k] == ['IN'])
        later = [x for x in layers if ALL.index(x) > ALL.index(k)]
        if part and later:
            raise SystemExit('STOP: --only %s builds a few members: the day is not whole, so no later layer runs (asked: %s)' % (k, ','.join(later)))
    return layers, only


class Run(object):
    def __init__(self, a):
        self.a = a; self.out = a.out; self.t0 = time.time(); self.times = []; self.log = None; self.homes = []; self.cmp = []; self.built = []
        self.src = {}; self.rc = None

    def say(self, s):
        line = '[%s] %s' % (utc()[11:], s)
        print(line, flush=True)
        if self.log:
            with open(L(self.log), 'a') as f:
                f.write(line + '\n')

    def sh(self, name, cmd, env=None, cwd=None, out=None, always=False, show=None):
        e = dict(os.environ)
        for k, v in (env or {}).items():
            if v is None:
                e.pop(k, None)
            else:
                e[k] = v
        t = time.time()
        self.say('STEP %s: %s%s' % (name, show or ' '.join(shlex.quote(c) for c in cmd)[:1200], (' (cwd %s)' % cwd) if cwd and not show else ''))
        if self.a.print and not always:
            return 0
        with open(L(out or (self.out + '/%s.log' % name.replace(' ', '_'))), 'a') as f:
            rc = subprocess.run(cmd, env=e, cwd=L(cwd) if cwd else None, stdout=f, stderr=subprocess.STDOUT).returncode
        s = time.time() - t; self.times.append((name, s, rc))
        self.say('STEP %s: rc %d in %.0f s' % (name, rc, s))
        return rc

    def bg(self, name, cmd, env=None, cwd=None, out=None):
        """edition 8 (R): a step BESIDE the next ones (its own log); join() waits for it"""
        e = dict(os.environ)
        for k, v in (env or {}).items():
            if v is None:
                e.pop(k, None)
            else:
                e[k] = v
        self.say('STEP %s (beside the next steps): %s%s' % (name, ' '.join(shlex.quote(c) for c in cmd)[:1200], (' (cwd %s)' % cwd) if cwd else ''))
        f = open(L(out or (self.out + '/%s.log' % name.replace(' ', '_'))), 'a')
        return (name, subprocess.Popen(cmd, env=e, cwd=L(cwd) if cwd else None, stdout=f, stderr=subprocess.STDOUT), f, time.time())

    def join(self, h):
        name, p, f, t = h
        rc = p.wait(); f.close(); s = time.time() - t; self.times.append((name, s, rc))
        self.say('STEP %s: rc %d in %.0f s (it ran beside)' % (name, rc, s))
        return rc


def preflight(run, a, D, layers, only, py):
    """everything checked before anything is made; -> the sources (the roots and homes each layer reads)"""
    if not re.match(r'^\d{8}$', D):
        raise SystemExit('STOP: the day %s is not YYYYMMDD' % D)
    src = {'l0': VOLAT_L0B, 'l05': VOLAT_L05, 'L1': LYR['L1'], 'L1T': LYR['L1T'], 'L2': LYR['L2'], 'L4': LYR['L4'], 'L5': LYR['L5'],
           'l1settings': SETTINGS_L1, 'views': VIEWS}
    if a.base:
        j = json.load(open(L(a.base + '/RUN.json')))
        if j['D'] != D:
            raise SystemExit('STOP: --base %s is a run of %s, not %s' % (a.base, j['D'], D))
        src.update(j['roots'])
    homes = []
    if '0' in layers:
        if sha16(run.l0h + '/MANIFEST.tsv') != a.l0_pin:
            raise SystemExit('STOP: %s/MANIFEST.tsv is %s, not %s' % (run.l0h, sha16(run.l0h + '/MANIFEST.tsv'), a.l0_pin))
        if not re.match(r'^[a-z][a-z0-9]{1,15}$', run.name):
            raise SystemExit('STOP: the test name %s: want [a-z][a-z0-9]{1,15}' % run.name)
        for d in probe_days(a, D):                                                       # cut 7: the year's first day has no D-1
            dd = '%s-%s-%s' % (d[:4], d[4:6], d[6:])
            for s in ('book_ticker', 'quotes', 'trades'):
                if not os.path.exists(L(run.sroot + '/%s_ETHUSDT_%s.csv.gz' % (s, dd))):
                    raise SystemExit('STOP: the raw %s of %s is not in %s (the pack readers check every pack against its raw file)' % (s, d, run.sroot))
        for x in (() if getattr(run, 'cross_late', False) else (S + '/work_DB2/drivers_%s' % run.name, S + '/work_DB2/%s_%s' % (D, run.name))):   # cut 22: its early part made them
            if os.path.lexists(L(x)):
                raise SystemExit('STOP: %s exists (another test of this name)' % x)
        homes.append(run.l0h)
    if '05' in layers:
        if sha16(run.l05h + '/MANIFEST.tsv') != a.l05_pin:
            raise SystemExit('STOP: %s/MANIFEST.tsv is %s, not %s' % (run.l05h, sha16(run.l05h + '/MANIFEST.tsv'), a.l05_pin))
        if a.fill_aside and not os.path.isdir(L(a.fill_aside)):
            raise SystemExit('STOP: no aside folder %s' % a.fill_aside)
        if a.fill_view and not os.path.isdir(L(a.fill_view)):
            raise SystemExit('STOP: no fill view %s' % a.fill_view)
        if a.fill_view and a.fill_aside:
            raise SystemExit('STOP: --fill-view or --fill-aside, not both')
        if not a.engine and not getattr(a, 'l05_recipe', None) and sha16(run.l05h + '/' + ENGINE_REL) != ENGINE_PIN:
            raise SystemExit('STOP: %s/%s is not %s' % (run.l05h, ENGINE_REL, ENGINE_PIN))
        if getattr(a, 'l05_recipe', None):                                               # edition 8 (R): the recipe, before anything
            if a.engine:
                raise SystemExit('STOP: --l05-recipe names its engine: not with --engine')
            if a.fill_view or a.fill_aside:
                raise SystemExit('STOP: --l05-recipe: not with --fill-view or --fill-aside')
            if not getattr(a, 'l05_members', None):
                raise SystemExit('STOP: --l05-recipe needs --l05-members: the recipe\'s register carried onto the home\'s copy (l05_members_home_v1.py)')
            run.recipe = read_recipe(a.l05_recipe, D, late=bool(getattr(a, 'l05_recipe_late', False)))   # edition 18 (L): the base
            if getattr(run, 'overlap', None) and 'L05_OVERLAP_DIR' not in open(L(run.recipe['engine'][0]), errors='replace').read():   # edition 12 (O)
                raise SystemExit('STOP: --overlap: the recipe\'s engine %s does not read L05_OVERLAP_DIR (ARCH\'s v67 does)' % '@'.join(run.recipe['engine']))
            f = a.l05_members.rpartition('@')[0]
            mm = sorted(l.split('\t')[0] for l in open(L(f)) if l.strip() and not l.startswith(('#', 'producer\t'))) if os.path.isfile(L(f)) else []
            if mm != sorted(run.recipe['parts']):
                raise SystemExit('STOP: --l05-members %s: its members are not the recipe\'s parts (%s)' % (f, run.recipe['members'][0]))
            for k, hp in (('L05_DELAYS', run.l05h + '/value_audit/registers/L05_DELAYS_V4.tsv'),):   # edition 10 (R2): the schedule is the recipe's own file
                if not os.path.isfile(L(hp)) or sha16(hp) != run.recipe[k][1]:
                    raise SystemExit('STOP: --l05-recipe: the home\'s copy %s of the %s is not the recipe\'s %s' % (hp, k, '@'.join(run.recipe[k])))
            for k, (p, pin) in (('fire check', L05_FIRE), ('spot raw', L05_SPOT), ('day verdict', L05_VERDICT), ('known fails', L05_KNOWN),
                                ('sandbox verify', (run.l05h + '/' + L05_SBX_REL, L05_SBX_PIN))):
                if not os.path.isfile(L(p)) or sha16(p) != pin:
                    raise SystemExit('STOP: --l05-recipe: ARCH\'s %s %s is not %s' % (k, p, pin))
        homes.append(run.l05h)
    lyr = [x for x in layers if x in ('1', '2', '4', '5')]
    if lyr:
        for k, (rel, pin) in sorted(PROGS.items()):
            if sha16(CODE + '/' + rel) != pin:
                raise SystemExit('STOP: %s/%s is %s, not %s' % (CODE, rel, sha16(CODE + '/' + rel), pin))
        if sha16(V7_DIR + '/prod_L1_v7_arch.py') != V7_PIN:
            raise SystemExit('STOP: %s/prod_L1_v7_arch.py is not %s' % (V7_DIR, V7_PIN))
        homes += sorted({CODE + '/' + rel.split('/')[0] for rel, _ in PROGS.values()}) + [V7_DIR]
        need = []                                                                        # the inputs of the first layer that reads them
        if ('1' in lyr or '4' in lyr) and '0' not in layers:
            need.append(('layer 0', src['l0'] + '/%s/SEAL_%s.tsv' % (D, D)))
        if '1' in lyr and '05' not in layers:
            need.append(('layer 1\'s settings', src['l1settings']))
        if '1' in only or ('1' not in lyr and ('2' in lyr or '5' in lyr)):
            need.append(('layer 1', (final_of(src['L1'], D) or src['L1'] + '/' + D + ' (no sealed final)') + '/SEAL_%s.tsv' % D))
        if '4' in only or ('4' not in lyr and '5' in lyr):
            need.append(('layer 4', (final_of(src['L4'], D) or src['L4'] + '/' + D + ' (no sealed final)') + '/SEAL_%s.tsv' % D))
        if '2' not in lyr and '5' in lyr:
            need.append(('layer 2', (final_of(src['L2'], D) or src['L2'] + '/' + D + ' (no sealed final)') + '/SEAL_%s.tsv' % D))
        if only.get('5') == ['slice']:
            need.append(('layer 5', (final_of(src['L5'], D) or src['L5'] + '/' + D + ' (no sealed final)') + '/SEAL_%s.tsv' % D))
        for what, p in need:
            if not os.path.exists(L(p)):
                raise SystemExit('STOP: %s of %s is not there: %s' % (what, D, p))
        for k in ('L1', 'L1T', 'L2', 'L4', 'L5'):
            if not os.path.isdir(L(src[k])):
                raise SystemExit('STOP: the home %s (%s) is not there' % (src[k], k))
    return src, homes


def main(a):
    D = a.D; py = sys.executable; out = a.out
    layers, only = parse_args_layers(a)
    resume_check(a, D, layers, only)                                                    # edition 21 (U)
    if os.path.lexists(L(out)):
        raise SystemExit('STOP: %s exists' % out)
    run = Run(a)
    run.l0h = a.l0_home or L0H; run.l05h = a.l05_home or L05H; run.name = a.name or ('od%d' % a.job)
    run.store = a.store or 'raw'; run.sroot = (S + '/build/raw/binance-futures') if run.store == 'raw' else ARCHIVE
    if getattr(a, 'store_dir', None):                                                    # edition 8 (S): the test's own raw store
        sd = a.store_dir.rstrip('/')
        if run.store != 'raw' or not sd.startswith('/') or os.path.basename(sd) != 'binance-futures' or not os.path.isdir(L(sd)):
            raise SystemExit('STOP: --store-dir %s: an absolute folder ending in binance-futures, there, and not with --store archive' % a.store_dir)
        if os.path.realpath(L(sd)) in (os.path.realpath(L(S + '/build/raw/binance-futures')), os.path.realpath(L(ARCHIVE))):
            raise SystemExit('STOP: --store-dir %s is the line\'s raw store or the archive: a test store is a folder of its own' % a.store_dir)
        run.store = 'dir'; run.sroot = sd
    split_swap_equiv(run, a, D, layers)                                                  # edition 9 (P), (W), (Q): checked before anything
    run.tag = a.tag
    if '0' in layers and not run.tag:
        f = os.path.basename(os.path.realpath(L(VOLAT_L0B + '/' + D)))
        run.tag = f[len(D) + 1:] if f.startswith(D + '_') else None
        if not run.tag:
            raise SystemExit('STOP: no version in force of %s in %s: give --tag' % (D, VOLAT_L0B))
    src, homes = preflight(run, a, D, layers, only, py)
    os.makedirs(L(out)); run.log = out + '/RUN.log'; run.src = dict(src); run.layers = layers; run.only = only
    run.say('ONE COMMAND %s: layers %s%s; out %s; base %s%s' % (D, ','.join(layers), ''.join(' --only %s=%s' % (k, ','.join(v)) for k, v in only.items()),
            out, a.base or '- (the days in force)', ' (PRINT)' if a.print else ''))
    run.say('PREFLIGHT PASS: %s' % '; '.join('%s %s' % (k, v) for k, v in sorted(src.items())))
    run.homes = [(h, listing(h)) for h in homes]
    run.say('HOMES LISTED: %s' % (', '.join('%s %d files' % (os.path.basename(h), len(b)) for h, b in run.homes) or 'none'))
    run.say(paths_line(run, a, D, layers))                                                # edition 9: the PATHS line
    if getattr(run, 'split', None):
        run.say('SPLIT %s: layer 0 = %s (sha16 %s, %d members); layer 0.5\'s day-build members = %s (sha16 %s, %d members)' % (
            D, run.split_files[0][0], run.split_files[0][1], len(run.split[0]), run.split_files[1][0], run.split_files[1][1], len(run.split[1])))
    for d_, (f_, s_) in sorted((getattr(run, 'swap_files', None) or {}).items()):
        run.say('L0 SWAP %s -> %s (SEAL_%s.tsv sha16 %s): the l0 root and layer 0.5\'s pin read this version of %s (edition 9 (W))' % (d_, f_, d_, s_, d_))
    if getattr(run, 'equiv', None):
        run.say('EQUIV %s (sha16 %s), DB2_EQUIV for every step: %s' % (run.equiv[0], run.equiv[1], '; '.join('%s = %s' % kv for kv in run.equiv[2])))
    try:
        import resource                                                                  # the macOS open-file limit (PROOF_79D faults)
        soft, hard = resource.getrlimit(resource.RLIMIT_NOFILE)
        want = 8192 if hard == resource.RLIM_INFINITY else min(hard, 8192)
        if soft < want:
            resource.setrlimit(resource.RLIMIT_NOFILE, (want, hard))
    except (ImportError, ValueError, OSError):
        pass
    steps = (('0', layer0), ('05', layer05), ('1', layer1), ('1T', twin), ('2', layer2), ('4', layer4), ('5', layer5))
    for k, fn in steps:
        if k == '1T':
            if not ('2' in layers or '5' in layers):
                continue
        elif k not in layers:
            continue
        if k == '05' and getattr(run, 'l05_thread', None):                               # edition 12 (O): it runs beside since the first pool
            run.say('LAYER 0.5: waiting for the engine beside the second pool (edition 12 (O))')
            run.l05_thread.join(); rc = run.l05_rc if run.l05_rc is not None else 5
        else:
            rc = fn(run, a, D, only, py)
        if rc:
            if getattr(run, 'l05_thread', None) and run.l05_thread.is_alive():          # edition 12 (O): a stop of layer 0 waits for layer 0.5's end
                run.say('LAYER 0 STOPPED rc %d: waiting for layer 0.5 beside it to end' % rc); run.l05_thread.join()
            return finish(run, a, rc)
    return finish(run, a, 0)


def layer0(run, a, D, only, py):
    out = run.out; L0H_ = run.l0h; code0 = L0H_ + '/value_audit/code'
    penv = dict(POOL_ENV); penv.update(dict(env_table(L0H_)))
    if run.store == 'archive':
        penv['VOLAT_STORE'] = None                                                       # the readers' own default store, the archive
    if run.store == 'dir':                                                               # edition 8 (S): the probe, the plan and the pool read it
        penv['VOLAT_STORE'] = run.sroot
        run.say('STORE %s: the test\'s own raw store (edition 8 (S))' % run.sroot)
    for x in ('views', 'status', 'built'):
        os.makedirs(L(out + '/' + x))
    penv.update({'DB2_VIEWS': out + '/views', 'DB2_STATUS_DIR': out + '/status', 'DB2_BUILT_DIR': out + '/built'})
    if getattr(run, 'year_env', None):                                                   # edition 7 (Y): the year's root for the members
        penv.update(run.year_env)
        run.say('YEAR ENV: %s' % ', '.join('%s=%s' % kv for kv in sorted(run.year_env.items())))
        penv['DB2_ORDER_FILE'] = None                                                    # cut 23: never the July file in the year (--order-file sets it below)
    if a.trace:
        os.makedirs(L(out + '/audit_l0')); penv.update({'DB2_AUDIT_DIR': out + '/audit_l0', 'PYTHONPATH': T + '/l0h_trace_v4'})
    if getattr(run, 'year_env', None):                                                   # cut 13 (a): the pool imports the year packer first
        penv['PYTHONPATH'] = pky_path(penv.get('PYTHONPATH') if 'PYTHONPATH' in penv else os.environ.get('PYTHONPATH'))
        penv['FIF14_ROOTS'] = fifths_roots(run)                                          # cut 15 (b): FIFTHS reads the year's days
    prf = out + '/PACK_PROBE.txt'
    pdays = probe_days(a, D)                                                             # cut 7
    add_bt = add_reads_bt(a, only)                                                       # cut 19: None (no add), True or False
    if add_bt is False:
        open(L(prf), 'w').write('PACK PROBE skipped (cut 19, --year-add: no added member reads book_ticker_v2 by the reader map %s; the ready items were made for the added members only)\n' % a.year_ready[1])
    rc = 0 if add_bt is False else run.sh('pack probe', [py, '-B', '-c', PROBE] + pdays, penv, code0, prf, always=True,
                show='%s -B -c <PROBE: prod_reader_book_ticker_v2.pack_fresh of ETHUSDT> %s (cwd %s)' % (py, ' '.join(pdays), code0))
    run.say(' | '.join(l.strip() for l in open(L(prf)) if l.startswith('PACK PROBE'))[:900] or 'PACK PROBE: no line')
    if rc != 0:
        run.say('STOP: the pack probe (rc %d): a pack of %s or %s is not fresh against %s; nothing built' % (rc, shift(D, -1), D, penv.get('VOLAT_STORE') or 'the archive'))
        return 5
    members = ','.join(only.get('0', ['IN']))
    if getattr(a, 'year_mem_reread', False):                                             # cut 28
        mr = mem_reread(a.job)
        if mr is None:
            run.say('MEMORY RE-READ %s: the read failed; the budget stays %s MB (cut 28)' % (D, a.budget))
        else:
            run.say('MEMORY RE-READ %s: available %d MB + this job\'s own %d MB = budget %d MB (was %s MB) (cut 28)' % (D, mr[0], mr[1], mr[2], a.budget))
            a.budget = mr[2]
    popt = []
    for k in ('budget', 'maxpar', 'heavy', 'cores'):
        if getattr(a, k, None):
            popt += ['--' + k, str(getattr(a, k))]
    if a.order_file:                                                                     # edition 3 (3)
        of = [x.strip() for x in open(L(a.order_file)) if x.strip() and not x.lstrip().startswith('#')]
        penv['DB2_ORDER_FILE'] = a.order_file
        run.say('ORDER FILE %s (sha16 %s): %d names, first %s' % (a.order_file, sha16(a.order_file), len(of), ', '.join(of[:6])))
    planf = out + '/PLAN_L0.txt'; capf = out + '/PLAN_L0_CAPTURE.json'
    cmd = ['day_build_v58.py', 'pool', D, '--test', run.name, '--tag', run.tag, '--only', members, '--print'] + popt
    rc = run.sh('plan l0', [py, '-B', '-c', CAPTURE, capf] + cmd, penv, code0, planf, always=True,
                show='%s -B -c <CAPTURE: file_pool2\'s arguments into %s> %s (cwd %s)' % (py, capf, ' '.join(cmd), code0))
    txt = open(L(planf)).read()
    if rc != 0 or not re.search(r'^CMD ', txt, re.M) or not os.path.isfile(L(capf)):
        run.say('STOP: the plan of layer 0 (rc %d%s): %s' % (rc, '' if os.path.isfile(L(capf)) else ', no capture', ' | '.join(txt.strip().splitlines()[-3:])[:600]))
        return 5
    cap = json.load(open(L(capf))); p = parse_plan(txt, cap)
    if p['test'] != run.name or p['tag'] != run.tag or p['reuse']:
        run.say('STOP: the plan is not the test %s of %s (test %s, tag %s, reused %s)' % (run.name, run.tag, p['test'], p['tag'], p['reuse'] or '-'))
        return 5
    run.say('PLAN %s TEST %s against %s: %d members (%s); pool %d MB, %d at once, %d heavy; the print agrees with the capture (CMD cut at 1,500 of %d characters)' % (
        D, run.name, run.tag, len(p['members']), ','.join(p['members'])[:900], p['budget'], p['maxpar'], p['heavy'], len(cap['cmd'])))
    if a.mem_table:                                                                      # edition 3 (2)
        tb = read_mem_table(a.mem_table); old = p['spec']
        spec, chg, kept = mem_spec(old, tb)
        x = p['xs'].split('|'); x[3] = spec; p['spec'] = spec; p['xs'] = '|'.join(x)
        tot = lambda sp: sum(int(y.split(':')[1]) for y in sp.split(',') if y)
        run.say('MEMORY TABLE %s (sha16 %s, %d rows): %d of %d members at the table\'s MB, %d changed (%s); %d kept at the plan\'s MB (%s); '
                'counted in all %d MB (the plan %d MB)' % (a.mem_table, sha16(a.mem_table), len(tb), len(p['members']) - len(kept), len(p['members']),
                len(chg), ', '.join('%s %d->%d' % c for c in chg)[:1500] or 'none', len(kept), ','.join(kept) or 'none', tot(spec), tot(old)))
    if getattr(a, 'year_add', False):                                                    # cut 19: the carried members are the pool's reused parts (its record, its close)
        x = p['xs'].split('|'); x[4] = ','.join(a.year_add_carry) or '-'; p['reuse'] = '' if x[4] == '-' else x[4]; p['xs'] = '|'.join(x)
        run.say('ADD PLAN %s: the pool builds %d members (%s); %d carried as its reused parts: its record names them REUSED, its close assembles, '
                'views by coin, seals and checks the whole day' % (D, len(p['members']), ','.join(p['members']), len(a.year_add_carry)))
    troot = S + '/work_DB2/drivers_%s/r2_l0b' % run.name; tday = troot + '/' + D
    jname = '%d_judge_LAYERS_onecmd_%s_%s' % (a.job, D, run.name)
    if not a.print:
        os.makedirs(L(tday))
        with open(L(tday + '/BUILD_PLAN.tsv'), 'x') as f:
            f.write(plan_text(p, a.job, jname, p['E'], sha16(code0 + '/day_build_v58.py'), p['editions'], run.name))
        run.say('TEST ROOT %s: BUILD_PLAN %s' % (tday, sha16(tday + '/BUILD_PLAN.tsv')))
        if getattr(a, 'year_add', False):                                                # cut 19: the carried members' files in the test day before the pool
            n_, miss_ = add_carry(a.year_add_from, tday, a.year_add_carry)
            if miss_:
                run.say('STOP: --year-add: %d files of the carried members are not in %s: %s' % (len(miss_), a.year_add_from, ', '.join(miss_)[:600])); return 5
            run.say('CARRIED %s: %d files of %d members hard-linked from %s into the test day' % (D, n_, len(a.year_add_carry), a.year_add_from))
        for d_, f_ in sorted((getattr(run, 'swaps', None) or {}).items()):              # edition 19 (Y): the swapped days in the test root too
            os.symlink(f_, L(troot + '/' + d_))
            run.say('TEST ROOT LINK %s/%s -> %s (a swapped day: layer 0\'s members read its built parts there first, COIN_C2 those of D-1)' % (troot, d_, f_))
    dif = sorted(k for k, v in p['env'].items() if penv.get(k) != v)
    run.say('POOL ENV: the command\'s prefix sets %d variables; new or changed: %s' % (len(p['env']), ', '.join(dif) or 'none'))
    base = dict(os.environ); base.update((k, v) for k, v in penv.items() if v is not None)
    ex = expand_env(p['env'], base)                                                      # edition 6 (E)
    xch = sorted(k for k in ex if ex[k] != p['env'][k])
    if xch:
        run.say('POOL ENV EXPANDED as the job\'s shell would: %s' % ('; '.join('%s=%s' % (k, ex[k]) for k in xch))[:900])
    penv.update(ex)
    if a.pool_env:                                                                       # edition 2: e.g. S1's profiles (PYTHONPATH, S1_PROF_DIR)
        penv.update(dict(x.split('=', 1) for x in a.pool_env))
        run.say('POOL ENV --pool-env: %s' % ', '.join(a.pool_env))
    if run.store == 'dir' and penv.get('VOLAT_STORE') != run.sroot:                      # edition 8 (S)
        run.say('STOP: the pool\'s VOLAT_STORE is %s, not the test\'s store %s' % (penv.get('VOLAT_STORE'), run.sroot)); return 5
    if getattr(run, 'cross', None) == 'first':                                           # cut 22: the early part of the next day, then back
        return cross_first(run, a, D, p, penv, code0, py, tday)
    if getattr(run, 'split', None):                                                      # edition 9 (P): the owner's split, two pools
        rc = split_pools(run, a, D, p, penv, code0, py, tday)
        if rc is None:
            return 5
    else:
        rc = run.sh('layer 0 pool', [py, '-B', 'day_build_v58.py', 'poolrun', str(a.job), str(p['budget']), str(p['maxpar']), str(p['heavy']), p['xs']],
                    penv, code0, out + '/L0_POOL.log')
    l0root = out + '/l0root'
    if a.print:
        run.src['l0'] = l0root; return 0
    if not os.path.exists(L(tday + '/SEAL_%s.tsv' % D)):
        run.say('STOP: layer 0\'s test day %s is not sealed (pool rc %d): no later layer' % (tday, rc)); return 5
    run.say('LAYER 0 %s SEALED (pool rc %d%s)' % (tday, rc, ': the close\'s check after the seal, see L0_POOL.log' if rc else ''))
    run.plan = p; run.tday = tday                                                        # edition 7 (Y)
    if getattr(run, 'year_env', None):
        run.built.append('0'); return 0                                                  # a year day: its verdict and close follow
    ref0 = a.ref.get('0') or (run.src['l0'] if a.base else VOLAT_L0B + '/_r2roots/%s_%s' % (D, run.tag))
    if not os.path.isdir(L(ref0)):
        ref0 = VOLAT_L0B                                                                 # the day in force (an information)
    if getattr(run, 'overlap_dir', None):                                               # edition 12 (O): the l0 root was made before the engine
        run.say('L0 ROOT %s (overlap): %s -> the test day %s, now sealed' % (l0root, D, tday))
    else:
        view = out + '/l0v/%s_r%d' % (D, a.job)
        nf = view_day(tday, view)
        sw = dict(getattr(run, 'swaps', None) or {}); sw[D] = view                        # edition 9 (W): the swaps, then the test day
        n = link_root(l0root, run.src['l0'], swap=sw)
        run.say('L0 ROOT %s: %d day links, %s -> %s (the test day %s as a version folder: %d files, hard links)' % (l0root, n, D, view, tday, nf))
    run.src['l0'] = l0root; run.src['views'] = out + '/views'; run.built.append('0')
    mem = [P for P in p['members'] if os.path.exists(L(tday + '/%s.tsv.gz' % P))]
    both = sorted(set(os.path.basename(x)[:-7] for x in glob.glob(L(ref0 + '/%s/*.tsv.gz' % D))) & set(mem))
    if both:
        run.say('COMPARE L0 against %s: %d members both hold' % (ref0, len(both)))
        run.sh('compare layer 0', [py, '-B', code0 + '/compare_rows_v1.py', D, ref0, troot, ','.join(both), '--workers', '2'], {}, None, out + '/COMPARE_L0.txt')
        run.cmp.append(('0', last_line(out + '/COMPARE_L0.txt', 'ROWS COMPARE')))
    else:
        run.cmp.append(('0', 'no member both hold (%s)' % ref0))
    return 0


def pinned_file(spec, what):
    """edition 9: '<file>@<sha16>' -> the file, its sha16 checked, else STOP"""
    f, sep, want = (spec or '').rpartition('@')
    got = sha16(f) if sep and f.startswith('/') and os.path.isfile(L(f)) else 'no file'
    if not sep or got != want:
        raise SystemExit('STOP: %s %s is not <an absolute file>@<its sha16> (the file: %s)' % (what, spec, got))
    return f, want


def split_swap_equiv(run, a, D, layers):
    """edition 9 (P), (W), (Q): the options read and checked before anything is made; STOP (SystemExit) otherwise"""
    run.split = None; run.swaps = {}; run.swap_files = {}; run.equiv = None
    if getattr(a, 'split', None):
        if '0' not in layers:
            raise SystemExit('STOP: --split splits layer 0\'s pool: give --layers with 0')
        two = a.split.split(',')
        if len(two) != 2:
            raise SystemExit('STOP: --split <layer 0 list>@<sha16>,<layer 0.5 day-build list>@<sha16>: %s' % a.split)
        fs = [pinned_file(x, '--split') for x in two]
        ls = [[x.strip() for x in open(L(f)) if x.strip() and not x.lstrip().startswith('#')] for f, _ in fs]
        both = sorted(set(ls[0]) & set(ls[1])); dup = sorted(set(x for l_ in ls for x in l_ if l_.count(x) > 1))
        if not ls[0] or not ls[1] or both or dup or any(not re.match(r'^[A-Z][A-Z0-9_]*$', x) for l_ in ls for x in l_):
            raise SystemExit('STOP: --split: two lists of producers, neither empty, none twice, none in both (in both: %s; twice: %s)' % (
                ','.join(both) or '-', ','.join(dup) or '-'))
        run.split = (ls[0], ls[1]); run.split_files = [list(fs[0]), list(fs[1])]
    for x in getattr(a, 'l0_swap', None) or []:
        d_, sep, rest = x.partition('='); f_, sep2, s_ = rest.rpartition('@'); f_ = f_.rstrip('/')
        if not (sep and sep2 and re.match(r'^\d{8}$', d_) and f_.startswith('/') and re.match(r'^[0-9a-f]{16}$', s_)) or d_ == D or d_ in run.swaps \
                or not re.match(r'^%s_r\d+$' % d_, os.path.basename(f_)):
            raise SystemExit('STOP: --l0-swap %s: <day>=<its version folder <day>_r<n>>@<its SEAL sha16>, another day than %s, each day once' % (x, D))
        seal = f_ + '/SEAL_%s.tsv' % d_
        got = sha16(seal) if os.path.isfile(L(seal)) else 'no SEAL'
        if got != s_:
            raise SystemExit('STOP: --l0-swap %s: %s is %s, not %s' % (x, seal, got, s_))
        run.swaps[d_] = f_; run.swap_files[d_] = [f_, s_]
    if getattr(a, 'equiv', None):
        f, s = pinned_file(a.equiv, '--equiv'); pairs = []
        for l in open(L(f)):
            if not l.strip() or l.startswith('#'):
                continue
            p_ = l.rstrip('\n').split('\t')
            m = [re.match(r'^producer (\S+) (\S+\.py) ([0-9a-f]{16})$', y) for y in p_[:2]]
            if len(p_) != 2 or not all(m) or m[0].group(1) != m[1].group(1) or p_[0] == p_[1]:
                raise SystemExit('STOP: --equiv %s: a line is not \'producer P <file> <sha16>\' TAB the same P\'s other edition: %r' % (f, l[:200]))
            pairs.append((p_[0], p_[1]))
        if not pairs:
            raise SystemExit('STOP: --equiv %s holds no pair' % f)
        run.equiv = (f, s, pairs); os.environ['DB2_EQUIV'] = L(f)
    for x in getattr(a, 'l05_env', None) or []:                                         # edition 14 (E): checked before anything
        if not re.match(r'^[A-Z][A-Z0-9_]*=', x) or '05' not in layers:
            raise SystemExit('STOP: --l05-env NAME=VALUE (NAME upper case, digits, _) needs --layers with 05: %s' % x)
    run.overlap = None
    if getattr(a, 'overlap', None):                                                      # edition 12 (O)
        ps = [x for x in a.overlap.split(',') if x]
        if not run.split or '05' not in layers or not getattr(a, 'l05_recipe', None) or not ps or any(not re.match(r'^[A-Z][A-Z0-9_]*$', x) for x in ps):
            raise SystemExit('STOP: --overlap P,P,.. needs --split, --l05-recipe and --layers with 0 and 05: %s' % a.overlap)
        run.overlap = ps
    if getattr(a, 'early_second', None) is not None:                                     # edition 15 (Y): checked before anything
        if not run.overlap or not (a.early_second > 0) or (getattr(a, 'early_mb', None) is not None and a.early_mb <= 0) or \
                any(not re.match(r'^[A-Z][A-Z0-9_]*$', x) for x in (getattr(a, 'mark_only', None) or 'A6').split(',')):
            raise SystemExit('STOP: --early-second N (N > 0; --early-mb MB > 0; --mark-only P,P) needs --split and --overlap: %s' % a.early_second)
    run.check_k = None
    if getattr(a, 'l05_check_k', None) is not None:                                      # edition 16 (C): checked before anything
        m = re.match(r'^(\d+),(\d+)$', a.l05_check_k)
        if not m or '05' not in layers or not all(1 <= int(g) <= 16 for g in m.groups()):
            raise SystemExit('STOP: --l05-check-k FIRE,SPOT (two whole numbers, 1 to 16) needs --layers with 05: %s' % a.l05_check_k)
        run.check_k = (str(int(m.group(1))), str(int(m.group(2))))
    run.gate = None
    if getattr(a, 'l05_gate', None) is not None or getattr(a, 'l05_gate_s', None) is not None:   # edition 17 (G): checked before anything
        if not getattr(a, 'l05_gate', None) or not a.l05_gate.startswith('/') or not run.overlap or \
                (getattr(a, 'l05_gate_s', None) is not None and a.l05_gate_s <= 0):
            raise SystemExit('STOP: --l05-gate <absolute file> [--l05-gate-s N > 0] needs --overlap: %s' % getattr(a, 'l05_gate', None))
    if getattr(a, 'l05_recipe_late', False):                                             # edition 18 (L): checked before anything
        if not getattr(a, 'l05_gate', None) or not getattr(a, 'l05_recipe', None):
            raise SystemExit('STOP: --l05-recipe-late needs --l05-gate and --l05-recipe (the base): gate %s, recipe %s' % (
                getattr(a, 'l05_gate', None), getattr(a, 'l05_recipe', None)))


def paths_line(run, a, D, layers):
    """edition 9: every folder the run reads or writes, in one line"""
    xs = [('out', run.out), ('layer 0 home', run.l0h), ('layer 0.5 home', run.l05h), ('raw store', run.sroot)]
    if '0' in layers:
        xs += [('test day', S + '/work_DB2/drivers_%s/r2_l0b/%s' % (run.name, D)), ('members\' folders', S + '/work_DB2/%s_%s' % (D, run.name)),
               ('views, status, built', run.out + '/views, /status, /built'), ('l0 root', run.out + '/l0root'), ('layer 0 in force', VOLAT_L0B)]
    if '05' in layers:
        xs += [('layer 0.5 runs', run.out + '/runs'), ('layer 0.5 day', run.out + '/l05')]
    if getattr(run, 'recipe', None):
        xs += [('recipe', run.recipe['file'])]
    if getattr(a, 'l05_members', None):
        xs += [('layer 0.5 members', a.l05_members.rpartition('@')[0])]
    for k in ('mem_table', 'order_file'):
        if getattr(a, k, None):
            xs += [(k.replace('_', ' '), getattr(a, k))]
    if getattr(run, 'split', None):
        xs += [('split lists', ' and '.join(f for f, _ in run.split_files))]
    xs += [('swap %s' % d_, f_) for d_, (f_, _) in sorted((getattr(run, 'swap_files', None) or {}).items())]
    if getattr(run, 'equiv', None):
        xs += [('equiv', run.equiv[0])]
    return 'PATHS: ' + '; '.join('%s %s' % kv for kv in xs)


def early_second(run, a, D, tday, cmd, xs1, xs2, penv, code0, l0s):
    """edition 15 (Y): the first pool, and the second beside it once the first's built record is there; -> (the first's rc, the second's handle)"""
    early = run.out + '/L0_RUNNING'; mk0 = run.out + '/BARRIER_MARK_L0'; mo = getattr(a, 'mark_only', None) or 'A6,COIN_C1B,C6'
    open(L(early), 'w').write('%s the first pool runs (edition 15 (Y))\n' % utc())
    e1 = dict(penv, DB2_SPLIT='first', DB2_BARRIER_MARK=mk0, DB2_MARK_ONLY=mo)
    e2 = dict(penv, DB2_SPLIT='second', DB2_EXT_MEMBERS=','.join(l0s), DB2_EARLY_FILE=early, DB2_EARLY_CORES='%g' % a.early_second, DB2_MARK_READ=mk0)
    if getattr(a, 'early_mb', None):
        e2['DB2_EARLY_MB'] = str(a.early_mb)
    rec = os.path.dirname(os.path.dirname(tday)) + '/L0B_EDITIONS_BUILT_%s.tsv' % D
    run.say('EARLY SECOND POOL (edition 15 (Y)): layer 0.5\'s day-build pool beside layer 0 once %s is there: DB2_EXT_MEMBERS (the first list, %d), '
            'DB2_EARLY_FILE %s (moved aside when layer 0 ends), DB2_EARLY_CORES %g%s, DB2_MARK_READ %s; layer 0: DB2_BARRIER_MARK %s, DB2_MARK_ONLY %s' % (
                rec, len(l0s), early, a.early_second, (', DB2_EARLY_MB %d' % a.early_mb) if getattr(a, 'early_mb', None) else '', mk0, mk0, mo))
    h1 = run.bg('layer 0 pool (the split\'s first: layer 0)', cmd(xs1), e1, code0, run.out + '/L0_POOL.log')
    w0 = time.time()
    while h1[1].poll() is None and not os.path.exists(L(rec)) and time.time() - w0 < 300:
        time.sleep(0.5)
    run.say('EARLY SECOND POOL: the first pool\'s record %s after %.0f s; the second pool starts' % ('there' if os.path.exists(L(rec)) else 'NOT there', time.time() - w0))
    h2 = run.bg('layer 0.5 day-build pool (the split\'s second, EARLY: beside layer 0, then beside layer 0.5\'s engine)', cmd(xs2), e2, code0,
                run.out + '/L05DB_POOL.log')
    r1 = run.join(h1)
    os.replace(L(early), L(early) + '.ended_%d' % int(time.time() * 1000))
    run.say('EARLY SECOND POOL: layer 0 ended rc %d; %s moved aside: the second pool at its own budget and cores' % (r1, early))
    return r1, h2


def split_pools(run, a, D, p, penv, code0, py, tday):
    """edition 9 (P): layer 0's pool with the first list (DB2_SPLIT=first: no close), then layer 0.5's day-build pool with the second
    (DB2_SPLIT=second: the first list as the day's earlier parts, the record appended, the close over both), each timed: the second
    pool's rc, or None after a STOP (said)"""
    l0s, l05s = run.split; x = p['xs'].split('|')
    if len(x) != 5 or x[4] not in ('-', ''):
        run.say('STOP: the split: the plan reuses parts (%s): a test builds every part' % (x[4] if len(x) == 5 else p['xs'][:200])); return None
    spec = [y for y in x[3].split(',') if y]; names = [y.split(':')[0] for y in spec]
    miss = sorted(set(names) - set(l0s) - set(l05s)); extra = sorted((set(l0s) | set(l05s)) - set(names))
    if miss or extra:
        run.say('STOP: the split: the plan\'s %d members are not the two lists\' %d and %d (in the plan, in no list: %s; in a list, not in the plan: %s)' % (
            len(names), len(l0s), len(l05s), ','.join(miss) or '-', ','.join(extra) or '-')); return None
    s1 = ','.join(y for y in spec if y.split(':')[0] in l0s); s2 = ','.join(y for y in spec if y.split(':')[0] in l05s)
    xs1 = '|'.join(x[:3] + [s1, '-']); xs2 = '|'.join(x[:3] + [s2, ','.join(P for P in names if P in l0s)])
    cmd = lambda xs: [py, '-B', 'day_build_v58.py', 'poolrun', str(a.job), str(p['budget']), str(p['maxpar']), str(p['heavy']), xs]
    run.done_dir = run.out + '/done'; penv = dict(penv, DB2_DONE_DIR=run.done_dir)                                # edition 13 (D)
    run.barrier_mark = run.out + '/BARRIER_MARK'; penv = dict(penv, DB2_BARRIER_MARK=run.barrier_mark)               # edition 14 (K)
    run.say('BARRIER MARK %s: both pools write it while a barred member waits for memory (DB2_BARRIER_MARK; a home without day_build_v58\'s '
            'edit (M) ignores it)%s (edition 14 (K))' % (run.barrier_mark, '; layer 0.5\'s engine reads it as L05_BARRIER_MARK' if getattr(run, 'overlap', None) else ''))
    if not a.print:
        os.makedirs(L(run.done_dir), exist_ok=True)
    run.say('DONE MARKERS %s: both pools write DONE_<P>_<D> there per member ended rc 0 (DB2_DONE_DIR; a home without day_build_v58\'s edit (D) '
            'ignores it); layer 0.5\'s engine reads it as L05_DONE_DIR (edition 13 (D))' % run.done_dir)
    t1 = time.time(); h2e = None
    if getattr(a, 'early_second', None) and getattr(run, 'overlap', None) and not a.print:  # edition 15 (Y): both pools at once
        r1, h2e = early_second(run, a, D, tday, cmd, xs1, xs2, penv, code0, l0s)
    else:
        r1 = run.sh('layer 0 pool (the split\'s first: layer 0)', cmd(xs1), dict(penv, DB2_SPLIT='first'), code0, run.out + '/L0_POOL.log')
    s_1 = time.time() - t1
    if a.print:
        run.sh('layer 0.5 day-build pool (the split\'s second)', cmd(xs2), dict(penv, DB2_SPLIT='second'), code0, run.out + '/L05DB_POOL.log')
        return 0
    no = [P for P in l0s if not P.startswith('PREP_') and not os.path.exists(L(tday + '/%s.tsv.gz' % P))]
    sealed = os.path.exists(L(tday + '/SEAL_%s.tsv' % D))
    if r1 != 0 or no or sealed:
        if h2e:                                                                          # edition 15 (Y): the early second pool stopped with it
            h2e[1].terminate(); run.join(h2e); run.say('EARLY SECOND POOL STOPPED: the first pool failed (SIGTERM; its members stopped with it)')
        run.say('STOP: the split\'s first pool (layer 0, %d members) rc %d in %.0f s%s%s: layer 0.5\'s day-build pool not started' % (
            len(l0s), r1, s_1, ('; no part of %s' % ','.join(no)) if no else '', '; the day is sealed' if sealed else '')); return None
    run.say('SPLIT LAYER 0 %s: %d members in %.0f s (rc 0, every part written, the day not sealed: its close after the second pool)' % (D, len(l0s), s_1))
    if getattr(run, 'overlap', None):                                                    # edition 12 (O): the engine beside the second pool
        l0root = run.out + '/l0root'; sw = dict(getattr(run, 'swaps', None) or {}); sw[D] = tday
        n = link_root(l0root, run.src['l0'], swap=sw); run.src['l0'] = l0root; run.src['views'] = run.out + '/views'; run.overlap_dir = tday
        run.say('L0 ROOT %s (overlap): %d day links, %s -> the OPEN test day %s (the close seals it in place)' % (l0root, n, D, tday))
        import threading
        run.l05_rc = None
        def _l05():
            try:
                run.l05_rc = layer05(run, a, D, run.only, py)
            except BaseException as e:
                run.say('STOP: layer 0.5 beside the second pool raised %r' % e); run.l05_rc = 5
        if getattr(a, 'l05_gate', None):                                                 # edition 17 (G): the owner's gate before the engine
            g = a.l05_gate; gs = getattr(a, 'l05_gate_s', None) or 7200; tg = time.time(); verdict = None
            run.say('L05 GATE %s: layer 0 ended rc 0, every part written; the engine waits for GO there (at most %d s; the second pool goes on) '
                    '(edition 17 (G))' % (g, gs))
            late18 = []; late18m = []; said18 = [False]; clog18 = L(S + '/work_DB2/%s_%s/JOB%d_CLOSE.log' % (D, run.name, a.job))
            sealed18 = lambda: os.path.exists(L(tday + '/SEAL_%s.tsv' % D)) and os.path.isfile(clog18) and \
                ('CLOSE %s seal check rc 0' % D) in open(clog18, errors='replace').read()
            while time.time() - tg < gs:
                if os.path.isfile(L(g)):
                    gl = open(L(g), errors='replace').read().splitlines(); w = (gl[0] if gl else '').split()   # edition 18 (L): the first line
                    if w and w[0] in ('GO', 'STOP'):
                        verdict = ' '.join(w)[:300]; late18 = [l.split()[1] for l in gl[1:] if l.startswith('RECIPE ') and len(l.split()) >= 2]; late18m = [l.split()[1] for l in gl[1:] if l.startswith('MEMBERS ') and len(l.split()) >= 2]; break
                if h2e and h2e[1].poll() is not None and h2e[1].returncode != 0:
                    if not sealed18():                                                   # edition 18 (L1): a sealed day's close check is no stop
                        verdict = 'STOP the second pool ended rc %d while the engine waited' % h2e[1].returncode; break
                    if not said18[0]:
                        said18[0] = True
                        run.say('L05 GATE %s: the second pool ended rc %d AFTER the seal (SEAL_%s.tsv there, its close log says the seal check rc 0): '
                                'the engine still waits for GO (edition 18 (L1))' % (g, h2e[1].returncode, D))
                time.sleep(1)
            run.gate = dict(file=g, waited=round(time.time() - tg, 1), verdict=verdict or 'NO GO in %d s' % gs)
            if not verdict or verdict.split()[0] != 'GO':
                if h2e and h2e[1].poll() is None:
                    h2e[1].terminate()
                if h2e:
                    run.join(h2e)
                run.say('STOP: L05 GATE %s: %s after %.0f s: layer 0.5\'s engine not started; the second pool stopped (edition 17 (G))' % (
                    g, run.gate['verdict'], run.gate['waited']))
                return None
            if getattr(a, 'l05_recipe_late', False):                                     # edition 18 (L): the day's own recipe, from the gate
                why = None; base = run.recipe; rl = None
                if len(late18) != 1:
                    why = 'GO without one RECIPE <file>@<sha16> line (%d of them)' % len(late18)
                else:
                    try:
                        rl = read_recipe(late18[0], D)
                        diff = [k for k in ('engine', 'members', 'schedule', 'L05_DELAYS') if rl[k] != base[k]] + \
                            (['parts'] if sorted(rl['parts']) != sorted(base['parts']) else [])
                        if diff:
                            why = 'the late recipe %s changes the base\'s %s' % (late18[0], ', '.join(diff))
                    except SystemExit as e:
                        why = 'the late recipe %s: %s' % (late18[0], str(e)[:300])
                if why:
                    if h2e and h2e[1].poll() is None:
                        h2e[1].terminate()
                    if h2e:
                        run.join(h2e)
                    run.gate['verdict'] = ('STOP ' + why)[:300]
                    run.say('STOP: L05 GATE %s: %s: layer 0.5\'s engine not started; the second pool stopped (edition 18 (L))' % (g, why))
                    return None
                run.recipe_late = dict(base=[base['file'], base['sha16']], late=[rl['file'], rl['sha16']]); run.recipe = rl
                run.say('L05 RECIPE LATE %s (sha16 %s) from the gate, in place of the base %s (sha16 %s; the day\'s own checks done now): the same '
                        'engine, members, schedule, delays and parts; A6D %s, keeps %s, sandboxes %s and %s, the days file %s (%s), the C13.day key %s '
                        '(edition 18 (L))' % (rl['file'], rl['sha16'], base['file'], base['sha16'], rl['a6d'], rl['keeps'], rl['sb'], rl['sb2'],
                                              rl['days'][0], rl['l0_version'], rl['key']))
                if late18m:                                                              # edition 22 (N): the day's members file, from the gate
                    whym = None
                    if len(late18m) != 1:
                        whym = 'GO with %d MEMBERS lines (one at most)' % len(late18m)
                    else:
                        mf_, sep_, ms_ = late18m[0].rpartition('@')
                        if not sep_ or not os.path.isfile(L(mf_)) or sha16(mf_) != ms_:
                            whym = 'the late members %s is not <file>@<its sha16>' % late18m[0]
                        else:
                            mm_ = sorted(l.split('\t')[0] for l in open(L(mf_)) if l.strip() and not l.startswith(('#', 'producer\t')))
                            hd_ = lambda p: next((l for l in open(L(p)) if l.startswith('producer\t')), None)
                            if mm_ != sorted(rl['parts']):
                                whym = 'the late members %s: its members are not the recipe\'s parts' % late18m[0]
                            elif hd_(mf_) != hd_(a.l05_members.rpartition('@')[0]):
                                whym = 'the late members %s: its header is not the header of %s' % (late18m[0], a.l05_members)
                    if whym:
                        if h2e and h2e[1].poll() is None:
                            h2e[1].terminate()
                        if h2e:
                            run.join(h2e)
                        run.gate['verdict'] = ('STOP ' + whym)[:300]
                        run.say('STOP: L05 GATE %s: %s: layer 0.5\'s engine not started; the second pool stopped (edition 22 (N))' % (g, whym))
                        return None
                    run.members_late = dict(base=a.l05_members.split('@'), late=late18m[0].split('@'))
                    run.say('L05 MEMBERS LATE %s from the gate, in place of %s: the same members, the same header (edition 22 (N))' % (late18m[0], a.l05_members))
                    a.l05_members = late18m[0]
            run.say('L05 GATE %s: GO after %.0f s (%s): the engine starts (edition 17 (G))' % (g, run.gate['waited'], verdict))
        run.l05_thread = threading.Thread(target=_l05, name='layer05'); run.l05_thread.start()
        t2 = time.time()
        r2 = run.join(h2e) if h2e else run.sh('layer 0.5 day-build pool (the split\'s second, beside layer 0.5\'s engine)', cmd(xs2), dict(penv, DB2_SPLIT='second'), code0,
                    run.out + '/L05DB_POOL.log')                                                 # edition 15 (Y): already running when early
        s_2 = time.time() - t2; run.split_times = [round(s_1, 1), round(s_2, 1)]
        run.say('SPLIT LAYER 0.5 DAY-BUILD %s: %d members and the day\'s close in %.0f s (rc %d), beside layer 0.5\'s engine (edition 12 (O)); layer 0 then '
                'layer 0.5\'s day-build: %.0f s' % (D, len(l05s), s_2, r2, s_1 + s_2))
        return r2
    t2 = time.time()
    h2 = run.bg('layer 0.5 day-build pool (the split\'s second)', cmd(xs2), dict(penv, DB2_SPLIT='second'), code0, run.out + '/L05DB_POOL.log')
    clog = L(S + '/work_DB2/%s_%s/JOB%d_CLOSE.log' % (D, run.name, a.job)); want = 'CLOSE %s seal check rc 0' % D       # edition 11 (S2)
    while h2[1].poll() is None:
        if os.path.isfile(clog) and want in open(clog, errors='replace').read() and os.path.exists(L(tday + '/SEAL_%s.tsv' % D)):
            break
        time.sleep(2)
    if h2[1].poll() is None:                                                             # sealed and checked: the engine now, the close's checks beside
        s_2 = time.time() - t2; run.split_times = [round(s_1, 1), round(s_2, 1)]; run.split_bg = (h2, t2, len(l05s))
        run.say('SPLIT LAYER 0.5 DAY-BUILD %s: %d members and the seal in %.0f s; the close\'s day check and compare go on BESIDE what follows (edition 11 '
                '(S2)); layer 0 then layer 0.5\'s day-build: %.0f s' % (D, len(l05s), s_2, s_1 + s_2))
        return 0
    r2 = run.join(h2)
    s_2 = time.time() - t2; run.split_times = [round(s_1, 1), round(s_2, 1)]
    run.say('SPLIT LAYER 0.5 DAY-BUILD %s: %d members and the day\'s close in %.0f s (rc %d); layer 0 then layer 0.5\'s day-build: %.0f s' % (
        D, len(l05s), s_2, r2, s_1 + s_2))
    return r2


def c13_folder(note):
    """edition 20: the C13.day roots' folder: the recipe's C13_day_key note's first word when it is an absolute path (ARCH's step names a
    provisional day's own roots there, PROVISIONAL_ROOTS_<D>_<J>/C13D_v1), else the shared work_L05/roots/C13D_v1; a named path that is not
    a folder there STOPS"""
    w = (note or '').split()
    if w and w[0].startswith('/'):
        if not os.path.isdir(L(w[0])):
            raise SystemExit('STOP: --l05-recipe: the C13.day folder %s (the recipe\'s C13_day_key note) is not a folder there' % w[0])
        return w[0]
    return S + '/work_L05/roots/C13D_v1'


def read_recipe(spec, D, late=False):                                                    # edition 18 (L): late=True, the base: no check of D itself
    """edition 8 (R): ARCH's ONE_COMMAND_L05_V1.tsv (job 11205) read and checked before anything is made: <file>@<sha16>; every entry; the
    engine, members, schedule, editions view and delays at their sha16; the sandboxes, VOLAT_FOR, A6D, the keeps and the two caches folders
    there; A6D's day root of D; the C13.day roots of D-1 and D under the recipe's key (work_L05/roots/C13D_v1); the days file's one row of D
    naming the same VOLAT_FOR and key; the parts the members' own; the args --k N --day-workers N --mem-mb N --check N; env L05_SLOTS=..."""
    f, sep, want = spec.rpartition('@')
    if not sep or not os.path.isfile(L(f)) or sha16(f) != want:
        raise SystemExit('STOP: --l05-recipe %s is not <file>@<its sha16> (the file: %s)' % (spec, sha16(f) if sep and os.path.isfile(L(f)) else 'no file'))
    rows = {}; notes = {}                                                              # edition 20: notes
    for line in open(L(f)):
        x = line.rstrip('\n').split('\t')
        if line.startswith('#') or not line.strip() or x[0] == 'what':
            continue
        if x[0] in rows:
            raise SystemExit('STOP: --l05-recipe %s names %s twice' % (f, x[0]))
        rows[x[0]] = x[1] if len(x) > 1 else ''
        notes[x[0]] = x[2] if len(x) > 2 else ''                                       # edition 20
    miss = [k for k in RECIPE_KEYS if not rows.get(k)]
    if miss:
        raise SystemExit('STOP: --l05-recipe %s: no %s' % (f, ', '.join(miss)))
    r = {'file': f, 'sha16': want}
    for k in ('engine', 'members', 'schedule', 'editions', 'L05_DELAYS'):
        p, s2, w = rows[k].rpartition('@')
        got = sha16(p) if s2 and os.path.isfile(L(p)) else 'no file'
        if not s2 or got != w:
            raise SystemExit('STOP: --l05-recipe: the %s %s is not <file>@<its sha16> (the file: %s)' % (k, rows[k], got))
        r[k] = (p, w)
    sb, _, sb2 = rows['L05_SANDBOX'].partition(':')
    if rows['L05_PACKS_FILL'] != sb or rows['L05_PACKS'] != sb2:
        raise SystemExit('STOP: --l05-recipe: L05_SANDBOX %s is not L05_PACKS_FILL:L05_PACKS (%s:%s)' % (rows['L05_SANDBOX'], rows['L05_PACKS_FILL'], rows['L05_PACKS']))
    for k, p in (('the fill sandbox', sb), ('the packs sandbox', sb2), ('VOLAT_FOR', rows['VOLAT_FOR']), ('A6D', rows['A6D']), ('WRD_SD', rows['WRD_SD']),
                 ('L05_SRC_CACHE', rows['L05_SRC_CACHE']), ('L05_LEVELS_CACHE', rows['L05_LEVELS_CACHE'])):
        if not p.startswith('/') or not os.path.isdir(L(p)):
            raise SystemExit('STOP: --l05-recipe: %s %s is not a folder there' % (k, p))
    if not late and not os.path.isfile(L(rows['A6D'] + '/A6D_%s/E2_S02.pkl' % D)):          # edition 18 (L): the late recipe's, at the gate
        raise SystemExit('STOP: --l05-recipe: no A6D day root of %s in %s' % (D, rows['A6D']))
    key = rows['C13_day_key']
    if not re.match(r'^[0-9a-f]{16}$', key):
        raise SystemExit('STOP: --l05-recipe: the C13.day key %s' % key)
    c13 = c13_folder(notes.get('C13_day_key', ''))                                      # edition 20
    for d in (() if late else (shift(D, -1), D)):                                       # edition 18 (L)
        p = c13 + '/prod_C13_v3.day_%s_%s.pkl' % (d, key)
        if not os.path.isfile(L(p)) or os.path.getsize(L(p)) == 0:
            raise SystemExit('STOP: --l05-recipe: no C13.day root of %s under the key %s (%s)' % (d, key, p))
    if not os.path.isfile(L(rows['days'])):
        raise SystemExit('STOP: --l05-recipe: no days file %s' % rows['days'])
    dl = [l.rstrip('\n').split('\t') for l in open(L(rows['days'])) if l.startswith(D + '\t')]
    if late:                                                                             # edition 18 (L): the day's row comes with the late recipe
        dl = [[D, '(the late recipe)', rows['VOLAT_FOR'], '-', key]]
    if len(dl) != 1 or len(dl[0]) < 5 or dl[0][2] != rows['VOLAT_FOR'] or dl[0][4] != key:
        raise SystemExit('STOP: --l05-recipe: the days file %s has no one row of %s naming VOLAT_FOR %s and the key %s' % (rows['days'], D, rows['VOLAT_FOR'], key))
    if not os.path.isfile(L(rows['only'])):
        raise SystemExit('STOP: --l05-recipe: no parts file %s' % rows['only'])
    parts = [x.strip() for x in open(L(rows['only'])) if x.strip()]
    mem = [l.split('\t')[0] for l in open(L(r['members'][0])) if l.strip() and not l.startswith(('#', 'producer\t'))]
    if sorted(parts) != sorted(mem):
        raise SystemExit('STOP: --l05-recipe: the parts %s are not the members of %s' % (rows['only'], r['members'][0]))
    args = rows['args'].split()
    if len(args) != 8 or tuple(args[0::2]) != ('--k', '--day-workers', '--mem-mb', '--check') or not all(v.isdigit() for v in args[1::2]):
        raise SystemExit('STOP: --l05-recipe: the args %r: want --k N --day-workers N --mem-mb N --check N' % rows['args'])
    ev = rows['env'].split('=', 1)
    if len(ev) != 2 or ev[0] != 'L05_SLOTS' or not ev[1]:
        raise SystemExit('STOP: --l05-recipe: the env %r: want L05_SLOTS=..' % rows['env'])
    r.update(sb=sb, sb2=sb2, volat_for=rows['VOLAT_FOR'], a6d=rows['A6D'], keeps=rows['WRD_SD'], srccache=rows['L05_SRC_CACHE'],
             levels=rows['L05_LEVELS_CACHE'], key=key, days=(rows['days'], sha16(rows['days'])), parts=parts, slots=ev[1],
             k=args[1], day_workers=args[3], mem_mb=args[5], check=args[7], l0_version=dl[0][1])
    return r


def l05_checks(run, D, py, v05, l0r, o5, sb, sb2, env, cwd):
    """edition 8 (R): ARCH's checks of a layer 0.5 day as job 10979 ran them (the same environment and folder as the engine): fire_check_v3
    (every part against the fires and layer 0 of D: the day this run read), spot_raw_v4 (24 fires against this run's raw store),
    day_verdict_v2 against KNOWN_FAILS_V1 (rc 0 OK, 2 EDGE: passed as in 10979, 3 STOP), both sandboxes verified unchanged (the home's copy
    of l05_sandbox_v6) -> (passed, the line)"""
    out = run.out; raw = run.sroot if run.store in ('dir', 'raw') else ARCHIVE
    kf, ks = getattr(run, 'check_k', None) or ('3', '3')                                  # edition 16 (C): K from --l05-check-k (unset: 3 and 3)
    cf = [py, '-B', L05_FIRE[0], v05, l0r + '/' + D, kf]; cs = [py, '-B', L05_SPOT[0], v05, D, '24', raw, ks]
    run.say('L05 CHECKS SIDE BY SIDE (edition 16 (C)): the fire check on %s workers beside the spot raw on %s workers (both read only, each its own file)' % (kf, ks))
    if run.a.print:
        r1 = run.sh('l05 fire check', cf, env, cwd, out + '/L05_FIRE.txt'); r2 = run.sh('l05 spot raw', cs, env, cwd, out + '/L05_SPOT.txt')
    else:
        h1 = run.bg('l05 fire check', cf, env, cwd, out + '/L05_FIRE.txt')            # edition 16 (C): beside the spot raw
        r2 = run.sh('l05 spot raw', cs, env, cwd, out + '/L05_SPOT.txt')
        r1 = run.join(h1)
    rv = run.sh('l05 day verdict', [py, '-B', L05_VERDICT[0], D, out + '/L05_FIRE.txt', out + '/L05_SPOT.txt', L05_KNOWN[0], ','.join(o5)], env, cwd,
                out + '/L05_VERDICT.txt')
    sbx = run.l05h + '/' + L05_SBX_REL
    s1 = run.sh('l05 sandbox verify', [py, '-B', sbx, 'verify', sb], env, cwd, out + '/L05_SANDBOX_VERIFY.log')
    s2 = run.sh('l05 sandbox verify', [py, '-B', sbx, 'verify', sb2], env, cwd, out + '/L05_SANDBOX_VERIFY.log')
    head = next((l.strip() for l in open(L(out + '/L05_VERDICT.txt')) if l.strip()), 'no verdict line') if os.path.isfile(L(out + '/L05_VERDICT.txt')) else 'no verdict file'
    ok = rv in (0, 2) and s1 == 0 and s2 == 0
    return ok, 'L05 CHECKS %s: %s: the day verdict rc %d%s (%s); fire check rc %d, spot raw rc %d; the sandboxes %s' % (
        D, 'PASS' if ok else 'FAIL', rv, ' EDGE' if rv == 2 else '', head[:300], r1, r2, 'unchanged' if s1 == s2 == 0 else 'NOT VERIFIED (rc %d, %d)' % (s1, s2))


def layer05(run, a, D, only, py):
    out = run.out; L05H_ = run.l05h; code05 = L05H_ + '/value_audit/code'; tag05 = a.tag05 or ('h' + run.name)
    rs = resume_check(a, D, ['05'], {}) if getattr(a, 'l05_resume', None) else None; ro = rs or out   # edition 21 (U): the resumed run's folders
    l0r = run.src['l0']; runs = ro + '/runs'; pin = runs + '/%s_%s/l0pin' % (D, tag05)
    sb, sb2, rf = SB_REUSE
    rcp = getattr(run, 'recipe', None)                                                   # edition 8 (R): ARCH's 80-coin recipe
    if rcp:
        sb, sb2 = rcp['sb'], rcp['sb2']
        run.say('L05 RECIPE %s (sha16 %s): engine %s, members %s (carried onto the home: --l05-members), editions %s, sandboxes %s and %s, '
                'VOLAT_FOR %s (the days file %s, sha16 %s: %s), the C13.day key %s, A6D %s, keeps %s, --k %s --day-workers %s --mem-mb %s --check %s, '
                'L05_SLOTS %s; the code in force %s' % (rcp['file'], rcp['sha16'], '@'.join(rcp['engine']), '@'.join(rcp['members']), '@'.join(rcp['editions']),
                sb, sb2, rcp['volat_for'], rcp['days'][0], rcp['days'][1], rcp['l0_version'], rcp['key'], rcp['a6d'], rcp['keeps'], rcp['k'],
                rcp['day_workers'], rcp['mem_mb'], rcp['check'], rcp['slots'], CODE))
    if not a.print:
        if not rcp:
            r1, r2 = open(L(rf)).read().split()[:2]
            if not (r1 <= shift(D, -1) and D <= r2):
                run.say('STOP: ARCH\'s sandbox covers %s..%s, not %s and the day before' % (r1, r2, D)); return 6
        if rs:                                                                           # edition 21 (U): its pin as it is
            n = len(os.listdir(L(pin)))
            run.say('L05 RESUME %s: its pin %s kept (%d day links), its srccache, levels_rw, keeps and dayprod kept: nothing cloned or made again' % (rs, pin, n))
        else:
            os.makedirs(L(runs + '/%s_%s' % (D, tag05))); n = link_root(pin, l0r, swap=getattr(run, 'swaps', None) or None)   # edition 9 (W)
        run.say('L05 PIN %s: %d day links from %s' % (pin, n, l0r))
    for x in (sb, sb2):
        if run.sh('sandbox copies', [py, '-B', T + '/sandbox_copies_v1.py', x], {}, None, out + '/SANDBOX.log') != 0:
            run.say('STOP: the sandbox %s is not whole' % x); return 7
    for s_, nm in (() if rs else (((rcp['srccache'], 'srccache'), (rcp['levels'], 'levels_rw'), (rcp['keeps'], 'keeps')) if rcp else CACHES)):   # edition 21 (U)
        if run.sh('clone ' + nm, CLONE + [s_, out + '/' + nm], {}, None, out + '/CLONES.log') != 0:
            run.say('STOP: the clone of %s' % s_); return 7
    if not a.print:
        if not rs:                                                                       # edition 21 (U)
            os.makedirs(L(out + '/dayprod'))
    mem = L05H_ + '/drivers/work_ARCH/registers/L05_MEMBERS_V13P_ARCH.tsv'
    if getattr(a, 'l05_members', None):                                                  # edition 6 (M): a test copy of the register
        f, sep, want = a.l05_members.rpartition('@')
        got = sha16(f) if sep and os.path.isfile(L(f)) else 'no file'
        if not sep or got != want:
            run.say('STOP: --l05-members %s is not <file>@<its sha16> (the file: %s)' % (a.l05_members, got)); return 6
        rows_of = lambda p: [l.rstrip('\n').split('\t') for l in open(L(p))]
        hdr = lambda rs: next((r for r in rs if r and r[0] == 'producer'), None)
        mems = lambda rs: dict((r[0], r) for r in rs if r and r[0] and not r[0].startswith('#') and r[0] != 'producer')
        old, new = rows_of(mem), rows_of(f)
        if hdr(old) != hdr(new) or (sorted(mems(old)) != sorted(mems(new)) and not rcp):  # edition 10 (R2): a recipe's parts are its members
            run.say('STOP: --l05-members %s: its header or its members are not the home\'s %s' % (f, mem)); return 6
        chg = sorted(P for P, r in mems(new).items() if P in mems(old) and r != mems(old)[P])
        add = sorted(set(mems(new)) - set(mems(old))); gone = sorted(set(mems(old)) - set(mems(new)))
        run.say('L05 MEMBERS %s (sha16 %s) in place of the home\'s: %d rows differ: %s%s%s' % (f, want, len(chg), ','.join(chg) or 'none',
                ('; new: %s' % ','.join(add)) if add else '', ('; not in it: %s' % ','.join(gone)) if gone else ''))
        run.l05_members = [f, want, chg]; mem = f
    sch = L05H_ + '/drivers/work_ARCH/L05_SCHEDULE_V9.tsv'; pe328 = L05H_ + '/drivers/work_BED/l05/PRODUCER_EDITIONS_VIEW_TO_328.tsv'
    eng = a.engine or (L05H_ + '/' + ENGINE_REL)
    days = L05H_ + '/drivers/work_ARCH/DAYS_CHAIN_V1.tsv'
    rd = next((l.split('\t')[2] for l in open(L(days)) if l.startswith(D + '\t')), S + '/work_REPLAY/root_phase1r/volat-agent/forensics')
    pepin = PE328_PIN; schpin = SCH_PIN
    if rcp:                                                                              # edition 8 (R)
        (pe328, pepin), eng, days, rd = rcp['editions'], rcp['engine'][0], rcp['days'][0], rcp['volat_for']
        sch, schpin = rcp['schedule']                                                    # edition 10 (R2): the recipe's own schedule
    allm = [l.split('\t')[0] for l in open(L(mem)) if l.strip() and not l.startswith(('#', 'producer\t'))]
    o5 = only.get('05') or allm
    bad = [P for P in o5 if P not in allm]
    if bad:
        run.say('STOP: --only 05 names %s, not members of %s' % (','.join(bad), mem)); return 6
    fill = S + '/work_LV5/fill'
    if a.fill_aside or a.fill_view:                                                      # LEVELS' fill as an earlier build saw it (job 10949)
        fv = a.fill_view or (out + '/fill_view'); mem2 = out + '/' + os.path.basename(mem)[:-4] + '_FILLVIEW.tsv'
        if (a.fill_aside and run.sh('fill view', [py, '-B', T + '/fill_view_v1.py', 'view', fill, a.fill_aside, fv], {}, None, out + '/FILL_VIEW.log') != 0) or \
           run.sh('fill register', [py, '-B', T + '/fill_view_v1.py', 'register', mem, fill, fv, mem2], {}, None, out + '/FILL_VIEW.log') != 0:
            run.say('STOP: the fill view'); return 7
        mem, fill = mem2, fv
    if getattr(a, 'pack_caps', None):                                                    # edition 5: the pack caps of a test
        caps = dict((x.split(':')[0], int(x.split(':')[1])) for x in a.pack_caps.split(','))
        rows = [l.rstrip('\n').split('\t') for l in open(L(mem))]
        hi = next((i for i, c in enumerate(rows) if c and c[0] == 'producer'), None)
        if hi is None or len(rows[hi]) < 8 or rows[hi][7] != 'pack_cap_mb':
            run.say('STOP: --pack-caps: %s has no pack_cap_mb column (the 8th)' % mem); return 6
        bad = sorted(set(caps) - {c[0] for c in rows[hi + 1:] if c and c[0]})
        if bad:
            run.say('STOP: --pack-caps names %s, not members of %s' % (','.join(bad), mem)); return 6
        mem3 = out + '/' + os.path.basename(mem)[:-4] + '_PACKCAPS.tsv'
        if not a.print:
            with open(L(mem3), 'x') as f:
                for i, c in enumerate(rows):
                    if i > hi and c and c[0] in caps:
                        c = c + [''] * (8 - len(c)); c[7] = str(caps[c[0]])
                    f.write('\t'.join(c) + '\n')
            run.say('PACK CAPS %s (sha16 %s): %s' % (mem3, sha16(mem3), ', '.join('%s %d MB' % kv for kv in sorted(caps.items()))))
            run.pack_caps = [mem3, sha16(mem3)]
        mem = mem3
    e5 = dict(env_table(L05H_)); e5.update({
        'L05_HOME': ro + '/l05', 'L05_RUNS': runs, 'L05_L0B': l0r, 'L05_SANDBOX': sb + ':' + sb2, 'L05_PACKS': sb2, 'L05_PACKS_FILL': sb,
        'L05_PACK_CAP_MB': '1000', 'L05_PART_SHA16': 'ffb6b5a0f50a66df', 'L05_ROOT_SHA16': '0159ab359a64aa8e', 'L05_SRC_CACHE': ro + '/srccache',
        'L05_DAYPROD': ro + '/dayprod', 'L05_LEVELS_RO': S + '/cache_l0b/levels_v4_inputs', 'L05_LEVELS_CACHE': ro + '/levels_rw',
        'L05_VIEWS': run.src['views'],
        'L05_DELAYS_PIN': L05H_ + '/value_audit/registers/L05_DELAYS_V4.tsv', 'L05_FOOTPRINT_CAP_MB': str(a.l05_mb), 'L05_DAYPROD_PRELOAD': '',
        'L05_NO_F1': '1', 'ARCH_C13_WORKERS': '2', 'L05_SLOTS': 'A1R:1,COIN_C5:3,Y2:1,C6:4,C4:2,C10:4,A6:4,C8:2',
        'DB2_PACKS_ROOT': S + '/work_ARCH/build_v13/keyname_only/packs_l0b_fill', 'N10_FILL_ROOT': fill, 'WRD_SD': ro + '/keeps',
        'ARCH_WORDS_PRE': runs + '/words_pre_{D}.pkl', 'OMP_NUM_THREADS': '1', 'OPENBLAS_NUM_THREADS': '1', 'VECLIB_MAXIMUM_THREADS': '1',
        'MKL_NUM_THREADS': '1', 'PYTHONDONTWRITEBYTECODE': '1'})
    if getattr(run, 'overlap_dir', None):                                               # edition 12 (O): ARCH's v67 interface
        e5.update({'L05_OVERLAP_DIR': run.overlap_dir, 'L05_OVERLAP_SEAL': ','.join(run.overlap)})
        run.say('L05 OVERLAP: L05_OVERLAP_DIR %s (the open test day), L05_OVERLAP_SEAL %s; WORDS\' pre step not run (WORDS reads layer 0 itself)' % (
            run.overlap_dir, ','.join(run.overlap)))
    if getattr(run, 'done_dir', None):                                                  # edition 13 (D): the pools' DONE markers
        e5['L05_DONE_DIR'] = run.done_dir
    if getattr(run, 'overlap', None) and getattr(run, 'barrier_mark', None):            # edition 14 (K): the barrier's mark, one path for both sides
        e5['L05_BARRIER_MARK'] = run.barrier_mark
    if getattr(run, 'overlap', None) and getattr(run, 'split', None):                   # edition 14 (E): the day build's members for v70's '*'
        e5['L05_DAYBUILD_MEMBERS'] = ','.join(run.split[1])
    if rcp:                                                                              # edition 8 (R): ARCH's exports (10979 steps 5 and 8), the code in force
        e5.update({'L05_FOOTPRINT_CAP_MB': rcp['mem_mb'], 'L05_SLOTS': rcp['slots'], 'VOLAT_FOR': rd, 'L05_SLOW': L05_SLOW,
                   'L05_DELAYS_FILE': L05H_ + '/value_audit/registers/L05_DELAYS_V4.tsv', 'L05_CODE': CODE,
                   'L05_REG': os.path.join(os.path.dirname(CODE), 'registers'), 'VOLAT_CODE': CODE, 'LV5_CODE': CODE, 'LV4_CODE': CODE, 'WRD_CODE': CODE})
        code05 = CODE
    if a.trace:
        if not a.print:
            os.makedirs(L(out + '/audit_l05'))
        e5.update({'DB2_AUDIT_DIR': out + '/audit_l05', 'PYTHONPATH': T + '/l0h_trace_v4'})
    if run.store == 'archive':
        e5['VOLAT_STORE'] = None
    if getattr(a, 'l05_env', None):                                                      # edition 14 (E): last, so it is what the engine gets
        e5.update(dict(x.split('=', 1) for x in a.l05_env))
        run.say('L05 ENV --l05-env: %s (edition 14 (E))' % ', '.join(a.l05_env))
    pre = dict(e5); pre.update({'VOLAT_FOR': rd, 'VOLAT_PACKS': sb, 'DB2_PE': pe328, 'L05_SLOW': L05_SLOW,
                                'L05_DELAYS_FILE': L05H_ + '/value_audit/registers/L05_DELAYS_V4.tsv', 'L05_L0B_DAY': l0r + '/' + D})
    precmd = [py, '-B', L05H_ + '/team/ARCH/tools/bed_words_arch_v3.py', 'pre', D, pin, runs + '/words_pre_%s.pkl' % D, code05]
    bgp = None
    if getattr(run, 'overlap_dir', None):                                               # edition 12 (O): no WORDS pre beside an open day
        pass
    elif rs:                                                                             # edition 21 (U)
        run.say('L05 RESUME: WORDS\' pre step not run (the engine keeps WORDS\' part when its manifest is there; else WORDS reads layer 0 itself)')
    elif rcp and not a.print:                                                            # edition 8 (R): beside the engine, as job 10979
        bgp = run.bg('words pre', precmd, pre, code05, out + '/L05_PRE.log')
    elif run.sh('words pre', precmd, pre, code05, out + '/L05_PRE.log') != 0:
        run.say('STOP: WORDS pre step failed'); return 5
    k5, dw5, mb5, ck5 = (rcp['k'], rcp['day_workers'], rcp['mem_mb'], rcp['check']) if rcp else (str(a.l05_k), '1', str(a.l05_mb), '0')
    if rs:                                                                               # edition 21 (U): the call before it runs
        run.say('L05 RESUME %s ENGINE FOLDERS: tag %s; L05_HOME %s; L05_RUNS %s; L05_L0B %s; L05_SRC_CACHE %s; L05_DAYPROD %s; L05_LEVELS_CACHE %s; WRD_SD %s; members %s' % (
            D, tag05, e5['L05_HOME'], e5['L05_RUNS'], e5['L05_L0B'], e5['L05_SRC_CACHE'], e5['L05_DAYPROD'], e5['L05_LEVELS_CACHE'], e5.get('WRD_SD'), mem))
    rc = run.sh('layer 0.5 engine', [py, '-B', eng, 'day', D, tag05, '--members', mem, '--schedule', sch + '@' + schpin, '--editions', pe328 + '@' + pepin,
                                      '--only', ','.join(o5), '--k', k5, '--day-workers', dw5, '--mem-mb', mb5, '--check', ck5],
                e5, code05, out + '/L05_ENGINE.log')
    if bgp is not None:
        prc = run.join(bgp)
        if prc != 0:
            run.say('WORDS PRE rc %d beside the engine: WORDS read layer 0 itself (bed_words_v10 exactly, the same text)' % prc)
    v05 = ro + '/l05/%s_%s' % (D, tag05); view = out + '/l05view'
    if a.print:
        run.src['l05'] = view; return 0
    if rc != 0 or not os.path.isdir(L(v05)):
        run.say('STOP: layer 0.5 engine rc %d, %s %s' % (rc, v05, 'there' if os.path.isdir(L(v05)) else 'missing')); return 5
    ref5 = a.ref.get('05') or (None if rcp else os.path.realpath(L(run.src['l05'] + '/' + D)))   # edition 8 (R): only a day --ref 05 names
    n = link_root(view, run.src['l05'], swap={D: v05})
    run.say('LAYER 0.5 %s (engine rc 0); L05 VIEW %s: %d day links, %s -> it' % (v05, view, n, D))
    run.src['l05'] = view; run.built.append('05')
    if ref5 and os.path.isdir(L(ref5)):
        run.sh('compare layer 0.5', [py, '-B', T + '/compare_l05_v1.py', ref5, v05] + ([','.join(o5)] if only.get('05') else []), {}, None, out + '/COMPARE_L05.txt')
        run.cmp.append(('05', last_line(out + '/COMPARE_L05.txt', 'L05 COMPARE')))
    if rcp:                                                                              # edition 8 (R): ARCH's checks of the day
        ok5, line5 = l05_checks(run, D, py, v05, l0r, o5, sb, sb2, e5, code05)
        run.cmp.append(('05', line5))
        if not ok5:
            run.say('STOP: %s' % line5); return 5
    return 0


def days_between(A, B):
    x = datetime.date(int(A[:4]), int(A[4:6]), int(A[6:])); y = datetime.date(int(B[:4]), int(B[4:6]), int(B[6:]))
    return [(x + datetime.timedelta(i)).strftime('%Y%m%d') for i in range((y - x).days + 1)]


def fire_view_root(settings):
    """the root of layer 1's FIRE_VIEW row (I33) in a settings file, or None"""
    rows = [l.rstrip('\n').split('\t') for l in open(L(settings))]
    hi = next((i for i, c in enumerate(rows) if c[0] == 'setting'), None)
    if hi is None:
        return None
    h = rows[hi]; ki, ii = h.index('key'), h.index('input')
    fv = [c for c in rows[hi + 1:] if len(c) == len(h) and c[ii] == 'FIRE_VIEW']
    return fv[0][ki] if len(fv) == 1 else None


def real_step(run, name, key, args, home, days, py, on_top=False):
    """one producer over the range into its home; every day must get a new sealed version there (on_top: a producer that adds its parts
    to the day's final, notes, windows, slices)"""
    before = {} if run.a.print else dict((d, final_of(home, d)) for d in days)
    again = sorted(d for d, f in before.items() if f)
    if again and not on_top:
        run.say('%s: %d of %d days already have a final in %s (%s ..): a new version each; the later days that carry their totals are not '
                'rebuilt here (plan_lyr_v1.py names them)' % (name, len(again), len(days), home, again[0]))
    rc = prog(run, name, key, args, py)
    if rc:
        run.say('STOP: %s rc %d (see %s/%s.log): no later layer' % (name, rc, run.out, name.replace(' ', '_'))); return 5
    if run.a.print:
        return 0
    hr = os.path.realpath(L(home))
    bad = [d for d in days if not final_of(home, d) or final_of(home, d) == before[d] or os.path.dirname(final_of(home, d)) != hr]
    if bad:
        run.say('STOP: %s made no new sealed day in %s for %d of %d days (%s)' % (name, home, len(bad), len(days), ','.join(bad[:6]))); return 5
    run.say('%s: %d days sealed in %s (%s .. %s)' % (name, len(days), home, os.path.basename(final_of(home, days[0])), os.path.basename(final_of(home, days[-1]))))
    run.built.append(name)
    return 0


def main_real(a):
    """the REAL mode: layers 1 to 5 over the days A..B straight into the named homes (edition 2)"""
    D = a.D; B = a.to or D; py = sys.executable; out = a.out
    if not a.layers and not a.only:
        a.layers = '1,2,4,5'                                                             # the real mode's whole run: layers 1 to 5
    layers, only = parse_args_layers(a)
    if [x for x in layers if x in ('0', '05')]:
        raise SystemExit('STOP: --real builds layers 1 to 5 only (asked: %s); layers 0 and 0.5 in force are built by ARCH\'s range job' % ','.join(layers))
    if a.base:
        raise SystemExit('STOP: --base is for test runs')
    if only.get('5') == ['v4']:
        raise SystemExit('STOP: --real --only 5=v4: a new layer 5 day would drop its slices; run --layers 5 (v4, then the slices)')
    if not a.homes:
        raise SystemExit('STOP: --real needs --homes <a folder holding L1, L1T, L2, L4, L5>')
    if not (re.match(r'^\d{8}$', D) and re.match(r'^\d{8}$', B)) or B < D:
        raise SystemExit('STOP: the days %s..%s' % (D, B))
    days = days_between(D, B)
    if len(days) > 400:
        raise SystemExit('STOP: %d days: at most 400 in one run' % len(days))
    if os.path.lexists(L(out)):
        raise SystemExit('STOP: %s exists' % out)
    H = dict((k, a.homes.rstrip('/') + '/' + k) for k in ('L1', 'L1T', 'L2', 'L4', 'L5'))
    for k, h in H.items():
        rp = os.path.realpath(L(h))
        if 'volat_lyr' in rp.split(os.sep) or 'volat_lyr' in os.path.abspath(L(h)).split(os.sep):
            raise SystemExit('STOP: %s is under volat_lyr, the old homes: never built into' % h)
    st1 = a.settings1 or SETTINGS_L1; root05 = fire_view_root(st1); l0 = a.l0b or VOLAT_L0B
    lyr = [x for x in layers if x in ('1', '2', '4', '5')]
    for k, (rel, pin) in sorted(PROGS.items()):
        if sha16(CODE + '/' + rel) != pin:
            raise SystemExit('STOP: %s/%s is %s, not %s' % (CODE, rel, sha16(CODE + '/' + rel), pin))
    if sha16(V7_DIR + '/prod_L1_v7_arch.py') != V7_PIN:
        raise SystemExit('STOP: %s/prod_L1_v7_arch.py is not %s' % (V7_DIR, V7_PIN))
    need = []
    for d in days:
        if '1' in lyr or '4' in lyr:
            need.append(('layer 0', l0 + '/%s/SEAL_%s.tsv' % (d, d)))
        if '1' in lyr:
            if not root05:
                raise SystemExit('STOP: %s has no FIRE_VIEW row (I33): layer 1 reads layer 0.5 through it' % st1)
            need.append(('layer 0.5', root05 + '/%s/SEAL_%s.tsv' % (d, d)))
        if '1' in only:
            need.append(('layer 1 (its other families are carried)', H['L1'] + '/%s/SEAL_%s.tsv' % (d, d)))
        if '1' not in lyr and ('2' in lyr or '5' in lyr):
            need.append(('layer 1', H['L1'] + '/%s/SEAL_%s.tsv' % (d, d)))
        if '4' in only or ('4' not in lyr and '5' in lyr):
            need.append(('layer 4', H['L4'] + '/%s/SEAL_%s.tsv' % (d, d)))
        if '2' not in lyr and '5' in lyr:
            need.append(('layer 2', H['L2'] + '/%s/SEAL_%s.tsv' % (d, d)))
        if only.get('5') == ['slice']:
            need.append(('layer 5', H['L5'] + '/%s/SEAL_%s.tsv' % (d, d)))
    miss = [(w, p) for w, p in need if not os.path.exists(L(p))]
    if miss:
        raise SystemExit('STOP: %d inputs are not there, the first: %s %s' % (len(miss), miss[0][0], miss[0][1]))
    tw = ('2' in lyr or '5' in lyr)
    if tw and not os.path.isdir(L(H['L1T'])) and a.make_twin_home and not os.path.isdir(L(a.make_twin_home)):
        raise SystemExit('STOP: no old L1 home %s' % a.make_twin_home)
    os.makedirs(L(out)); run = Run(a); run.log = out + '/RUN.log'; run.layers = layers; run.only = only
    run.src = dict(H, l0=l0, l05=root05, l1settings=st1)
    run.say('ONE COMMAND REAL %s..%s (%d days): layers %s%s; homes %s; layer 0 %s; layer 0.5 %s (%s I33); out %s%s' % (
        D, B, len(days), ','.join(layers), ''.join(' --only %s=%s' % (k, ','.join(v)) for k, v in only.items()), a.homes, l0, root05, st1, out,
        ' (PRINT)' if a.print else ''))
    run.say('PREFLIGHT PASS: %d inputs there' % len(need))
    homes = sorted({CODE + '/' + rel.split('/')[0] for rel, _ in PROGS.values()}) + [V7_DIR]
    run.homes = [(h, listing(h)) for h in homes]
    try:
        import resource
        soft, hard = resource.getrlimit(resource.RLIMIT_NOFILE)
        want = 8192 if hard == resource.RLIM_INFINITY else min(hard, 8192)
        if soft < want:
            resource.setrlimit(resource.RLIMIT_NOFILE, (want, hard))
    except (ImportError, ValueError, OSError):
        pass
    if tw and not os.path.isdir(L(H['L1T'])) and a.make_twin_home:
        if a.print:
            run.say('TWIN HOME %s: would be made as links to every day of %s' % (H['L1T'], a.make_twin_home))
        else:
            n, _ = mirror(H['L1T'], a.make_twin_home, '-', True)
            run.say('TWIN HOME %s made: %d links to %s (the era before)' % (H['L1T'], n, a.make_twin_home))
    W = str(a.workers); rng = [D, B]
    st5 = ['--settings', a.settings5] if a.settings5 else []
    steps = []
    if '1' in lyr:
        fl = ['--families', ','.join(only['1'])] if '1' in only else []
        steps += [('L1 v9', 'L1_v9', ['range'] + rng + ['--l0b', l0, '--home', H['L1'], '--settings', st1, '--workers', W] + fl, H['L1']),
                  ('L1 notes', 'L1_notes', ['range'] + rng + ['--home', H['L1']], H['L1']),
                  ('L1 win', 'L1_win', ['range'] + rng + ['--l0b', l0, '--home', H['L1'], '--settings', st1, '--workers', W] + fl, H['L1'])]
    if tw:
        steps.append(('L1 twin', 'L1_twin', ['range'] + rng + ['--l1', H['L1'], '--home', H['L1T'], '--workers', W], H['L1T']))
    if '2' in lyr:
        steps.append(('L2 v4', 'L2_v4', ['range'] + rng + ['--l1', H['L1T'], '--home', H['L2'], '--workers', W] + ([] if a.state else ['--no-state']), H['L2']))
    if '4' in lyr:
        steps.append(('L4 v4', 'L4_v4', ['range'] + rng + ['--l0b', l0, '--home', H['L4'], '--workers', W] +
                      (['--families', ','.join(only['4']), '--force'] if '4' in only else []), H['L4']))
    if '5' in lyr:
        if only.get('5') != ['slice']:
            steps.append(('L5 v4', 'L5_v4', ['range'] + rng + ['--l2', H['L2'], '--l4', H['L4'], '--home', H['L5'], '--workers', W] + st5, H['L5']))
        steps.append(('L5 slice', 'L5_slice', ['range'] + rng + ['--home', H['L5'], '--l1', H['L1T'], '--l1w', H['L1'], '--l4', H['L4'],
                                                             '--workers', str(min(3, a.workers))] + st5, H['L5']))
    for name, key, args, home in steps:
        rc = real_step(run, name, key, args, home, days, py, on_top=name in ('L1 notes', 'L1 win', 'L5 slice'))
        if rc:
            return finish(run, a, rc)
    return finish(run, a, 0)


def lyr_env(run):
    e = {'L1_V7_DIR': V7_DIR, 'PYTHONDONTWRITEBYTECODE': '1'}
    if run.a.trace:
        e.update({'DB2_AUDIT_DIR': run.out + '/audit_lyr', 'PYTHONPATH': T + '/l0h_trace_v4'})
        if not run.a.print:
            os.makedirs(L(run.out + '/audit_lyr'), exist_ok=True)
    return e


def prog(run, step, key, args, py):
    rel = PROGS[key][0]; p = CODE + '/' + rel
    return run.sh(step, [py, '-B', p] + args, lyr_env(run), os.path.dirname(p), run.out + '/%s.log' % step.replace(' ', '_'))


def test_home(run, k, D, keep):
    """<out>/homes/<k>: a mirror of the layer's home the run starts from"""
    h = run.out + '/homes/' + k
    if run.a.print:
        run.say('MIRROR %s of %s (%s)' % (h, run.src[k], 'the day kept' if keep else 'the day left out'))
        return h
    n, left = mirror(h, run.src[k], D, keep)
    run.say('MIRROR %s: %d links to %s; %s' % (h, n, run.src[k], ('%s kept: its other parts are carried' % D) if keep else ('%d entries of %s left out: the day is built whole' % (left, D))))
    return h


def built_here(run, h, D, before, what):
    """the test home's day must be a new sealed version made in it (never a silent skip); -> 0 or the stop rc"""
    if run.a.print:
        return 0
    f = final_of(h, D)
    if not f or f == before or os.path.dirname(f) != os.path.realpath(L(h)):
        run.say('STOP: %s made no new sealed day %s in %s (final now %s, before %s)' % (what, D, h, f, before)); return 5
    return 0


def compare_step(run, k, h, ref, D, py, fams=None):
    if run.a.print:
        return
    f = run.out + '/COMPARE_%s.txt' % k
    if not final_of(ref, D):
        run.cmp.append((k, 'no sealed day in %s' % ref)); return
    run.sh('compare %s' % k, [py, '-B', ME, 'compare', h, ref, D, '--lp', CODE + '/' + PROGS['lyr_parts'][0], '--lp-pin', PROGS['lyr_parts'][1]] +
           (['--families', ','.join(fams)] if fams else []), {}, None, f)
    run.cmp.append((k, last_line(f, 'PARTS COMPARE')))


def step_done(run, k, h, D, before, what):
    rc = built_here(run, h, D, before, what)
    if rc:
        return rc
    if not run.a.print:
        run.say('%s: %s sealed %s' % (what, D, final_of(h, D)))
    return 0


def layer1(run, a, D, only, py):
    fams = only.get('1'); ref = a.ref.get('1') or run.src['L1']
    h = test_home(run, 'L1', D, keep=bool(fams))
    if '05' in run.built or (a.print and '05' in run.layers):
        st = run.out + '/settings/SETTINGS_L1_V6.tsv'
        if not a.print:
            settings_copy(SETTINGS_L1, st, run.src['l05'])
        run.say('SETTINGS %s: %s with I33 FIRE_VIEW root %s' % (st, SETTINGS_L1, run.src['l05']))
    else:
        st = run.src['l1settings']
    fl = ['--families', ','.join(fams)] if fams else []
    for step, key, args in (('L1 v9', 'L1_v9', ['range', D, '--l0b', run.src['l0'], '--home', h, '--settings', st, '--workers', str(a.workers)] + fl),
                            ('L1 notes', 'L1_notes', ['range', D, '--home', h]),
                            ('L1 win', 'L1_win', ['range', D, '--l0b', run.src['l0'], '--home', h, '--settings', st, '--workers', str(a.workers)] + fl)):
        before = final_of(h, D) if not a.print else None
        rc = prog(run, step, key, args, py)
        if rc:
            run.say('STOP: %s rc %d (see %s/%s.log): no later layer' % (step, rc, run.out, step.replace(' ', '_'))); return 5
        rc = step_done(run, step, h, D, before, step)
        if rc:
            return rc
    run.src['L1'] = h; run.src['l1settings'] = st; run.built.append('1')
    compare_step(run, 'L1', h, ref, D, py)
    return 0


def twin(run, a, D, only, py):
    ref = a.ref.get('1T') or run.src['L1T']
    h = test_home(run, 'L1T', D, keep=False)
    rc = prog(run, 'L1 twin', 'L1_twin', ['range', D, '--l1', run.src['L1'], '--home', h], py)
    if rc:
        run.say('STOP: L1 twin rc %d: no later layer' % rc); return 5
    rc = step_done(run, 'L1 twin', h, D, None, 'L1 twin')
    if rc:
        return rc
    run.src['L1T'] = h; run.built.append('1T')
    if not a.print:
        if os.path.exists(L(ref + '/%s/SEAL_%s.tsv' % (D, D))):
            prog(run, 'compare L1T', 'L1_twin', ['prove', D, '--home', h, '--old', ref], py)
            run.cmp.append(('L1T', last_line(run.out + '/compare_L1T.log', 'TWIN %s ' % D)))
        else:
            run.cmp.append(('L1T', 'no day %s in %s' % (D, ref)))
    return 0


def layer2(run, a, D, only, py):
    ref = a.ref.get('2') or run.src['L2']
    h = test_home(run, 'L2', D, keep=False)
    rc = prog(run, 'L2 v4', 'L2_v4', ['range', D, '--l1', run.src['L1T'], '--home', h, '--workers', str(a.workers), '--no-state'], py)
    if rc:
        run.say('STOP: L2 v4 rc %d: no later layer' % rc); return 5
    rc = step_done(run, 'L2 v4', h, D, None, 'L2 v4')
    if rc:
        return rc
    run.src['L2'] = h; run.built.append('2')
    compare_step(run, 'L2', h, ref, D, py)
    return 0


def layer4(run, a, D, only, py):
    fams = only.get('4'); ref = a.ref.get('4') or run.src['L4']
    h = test_home(run, 'L4', D, keep=bool(fams))
    before = final_of(h, D) if not a.print else None
    rc = prog(run, 'L4 v4', 'L4_v4', ['range', D, '--l0b', run.src['l0'], '--home', h, '--workers', str(a.workers)] +
              (['--families', ','.join(fams), '--force'] if fams else []), py)
    if rc:
        run.say('STOP: L4 v4 rc %d: no later layer' % rc); return 5
    rc = step_done(run, 'L4 v4', h, D, before, 'L4 v4')
    if rc:
        return rc
    run.src['L4'] = h; run.built.append('4')
    compare_step(run, 'L4', h, ref, D, py)
    return 0


def layer5(run, a, D, only, py):
    which = only.get('5') or ['v4', 'slice']; ref = a.ref.get('5') or run.src['L5']
    h = test_home(run, 'L5', D, keep=('v4' not in which))
    if 'v4' in which:
        rc = prog(run, 'L5 v4', 'L5_v4', ['range', D, '--l2', run.src['L2'], '--l4', run.src['L4'], '--home', h, '--workers', str(a.workers)], py)
        if rc:
            run.say('STOP: L5 v4 rc %d' % rc); return 5
        rc = step_done(run, 'L5 v4', h, D, None, 'L5 v4')
        if rc:
            return rc
    if 'slice' in which:
        before = final_of(h, D) if not a.print else None
        rc = prog(run, 'L5 slice', 'L5_slice', ['range', D, '--home', h, '--l1', run.src['L1T'], '--l1w', run.src['L1'], '--l4', run.src['L4'],
                                                '--workers', str(min(3, a.workers))], py)
        if rc:
            run.say('STOP: L5 slice rc %d' % rc); return 5
        rc = step_done(run, 'L5 slice', h, D, before, 'L5 slice')
        if rc:
            return rc
    run.src['L5'] = h; run.built.append('5')
    compare_step(run, 'L5', h, ref, D, py, list(L5_V4_FAMS) if which == ['v4'] else None)
    return 0


def last_line(p, pre):
    try:
        ls = [l.strip() for l in open(L(p)) if l.strip() and l.startswith(pre)]
    except OSError:
        return 'no output %s' % p
    return (ls[-1] if ls else 'no line %s in %s' % (pre or '-', p))[:400]


def cmp_verdict(k, line):
    """a compare's summary line -> True (the same), False (differs) or None (nothing compared)"""
    if line.startswith('PARTS COMPARE'):
        m = re.search(r'(\d+) DIFFERENT, (\d+) MISSING, (\d+) EXTRA', line)
        return bool(m) and m.groups() == ('0', '0', '0')
    if line.startswith('L05 COMPARE'):
        m = re.search(r'(\d+) DIFFERENT, (\d+) MISSING, (\d+) EXTRA', line)
        return bool(m) and m.groups() == ('0', '0', '0')
    if line.startswith('ROWS COMPARE'):
        return bool(re.search(r'\b0 DIFFERENT\b', line)) and not re.search(r'\b[1-9]\d* (MISSING|DIFFERENT)\b', line)
    if line.startswith('TWIN '):
        return line.split()[2:3] == ['SAME']
    if line.startswith('L05 CHECKS '):                                                   # edition 8 (R)
        return line.split(': ')[1:2] == ['PASS']
    return None


def finish(run, a, rc):
    for h, before in run.homes:                                                          # the homes stay as made
        new, bad = move_new(h, before, run.out + '/home_outputs/' + os.path.basename(h))
        if new or bad:
            run.say('HOME %s: %d files added by the run, moved to %s/home_outputs/%s%s' % (os.path.basename(h), len(new), run.out, os.path.basename(h),
                    ('; NOT MOVED %d: %s' % (len(bad), ', '.join(bad[:5]))) if bad else ''))
        if bad and rc == 0:
            rc = 7
    run.say('HOMES: %d listed, %s' % (len(run.homes), 'as made' if rc != 7 else 'NOT as made'))
    if getattr(run, 'split_bg', None):                                                   # edition 11 (S2): the close's checks that ran beside
        h2, t2, n2 = run.split_bg; run.split_bg = None; r2 = run.join(h2); run.split_close_rc = r2
        run.say('SPLIT LAYER 0.5 DAY-BUILD CLOSE %s: the close\'s day check and compare ended rc %d, %.0f s after the second pool began (beside; '
                'information: the close\'s checks after the seal, see L05DB_POOL.log)' % (a.D, r2, time.time() - t2))
    same = [cmp_verdict(k, l) for k, l in run.cmp]
    if rc == 0 and any(v is False for v in same):
        rc = 1
    for k, l in run.cmp:
        run.say('COMPARE %s: %s' % (k, l))
    tot = time.time() - run.t0
    parts = ', '.join('%s %.0f s%s' % (n, s, '' if r == 0 else ' rc %d' % r) for n, s, r in run.times)
    if not a.print:
        with open(L(run.out + '/RUN.json'), 'x') as f:
            json.dump({'D': a.D, 'to': getattr(a, 'to', None), 'real': bool(getattr(a, 'real', False)), 'layers': run.layers, 'only': run.only,
                       'built': run.built, 'roots': run.src, 'base': a.base, 'rc': rc,
                       'compares': run.cmp, 'times': run.times, 'seconds': round(tot, 1), 'ended': utc(),
                       'mem_table': [getattr(a, 'mem_table', None), sha16(a.mem_table)] if getattr(a, 'mem_table', None) else None,      # edition 3
                       'order_file': [getattr(a, 'order_file', None), sha16(a.order_file)] if getattr(a, 'order_file', None) else None,
                       'pack_caps': getattr(run, 'pack_caps', None), 'l05_members': getattr(run, 'l05_members', None),
                       'store_dir': run.sroot if getattr(run, 'store', None) == 'dir' else None,                                        # edition 8 (S)
                       'l05_recipe': [run.recipe['file'], run.recipe['sha16']] if getattr(run, 'recipe', None) else None,                     # edition 8 (R)
                       'split': dict(files=run.split_files, times=getattr(run, 'split_times', None), close_rc=getattr(run, 'split_close_rc', None))
                       if getattr(run, 'split', None) else None,                                                                         # edition 9 (P), 11 (S2)
                       'swaps': getattr(run, 'swap_files', None) or None, 'equiv': list(run.equiv[:2]) if getattr(run, 'equiv', None) else None,
                       'done_dir': getattr(run, 'done_dir', None), 'barrier_mark': getattr(run, 'barrier_mark', None),                    # edition 13 (D), 14 (K)
                       'l05_env': list(getattr(a, 'l05_env', None) or []) or None,                                                      # edition 14 (E)
                       'early_second': dict(cores=a.early_second, mb=getattr(a, 'early_mb', None), mark_only=getattr(a, 'mark_only', None) or 'A6,COIN_C1B,C6')
                       if getattr(a, 'early_second', None) else None,                                                                    # edition 15 (Y)
                       'l05_check_k': list(getattr(run, 'check_k', None) or []) or None,                                                # edition 16 (C)
                       'l05_gate': getattr(run, 'gate', None), 'l05_recipe_late': getattr(run, 'recipe_late', None), 'l05_members_late': getattr(run, 'members_late', None)},                  # edition 17 (G), 18 (L)
                      f, indent=1, sort_keys=True)
    run.say('ONE COMMAND END rc %d in %.0f s: built %s; compares %s; %s' % (rc, tot, 'nothing (print)' if a.print else (','.join(run.built) or 'nothing'),
            ', '.join('%s %s' % (k, {True: 'SAME', False: 'DIFFERENT', None: '-'}[v]) for (k, _), v in zip(run.cmp, same)) or 'none', parts or 'nothing run'))
    return rc


# ------------------------------------------------------------------------------------------------ the compare of layers 1 to 5
def load_lp(p=None, pin=None):
    p = p or (CODE + '/' + PROGS['lyr_parts'][0]); pin = pin or PROGS['lyr_parts'][1]
    if sha16(p) != pin:
        raise SystemExit('STOP: %s is not %s' % (p, pin))
    sys.path.insert(0, os.path.dirname(L(p)))
    import lyr_parts as LP
    return LP


def arrays_equal(x, y):
    import numpy as np
    if x.dtype != y.dtype or x.shape != y.shape:
        return False
    fx, fy = x.reshape(-1), y.reshape(-1); step = 1 << 24; nan = x.dtype.kind in 'fc'
    for i in range(0, fx.shape[0], step):
        u, v = np.asarray(fx[i:i + step]), np.asarray(fy[i:i + step])
        if not (np.array_equal(u, v, equal_nan=True) if nan else np.array_equal(u, v)):
            return False
    return True


def compare_parts(test, ref, D, fams=None, lp=None, pin=None):
    """every part of D in the test home against the reference home: SAME (every array and the meta), SAME_ARRAYS (every array; the meta
    keys that differ named), DIFFERENT (an array), MISSING (not in the test), EXTRA (only in the test). The keys (inputs) are not compared."""
    LP = load_lp(lp, pin)
    ta, rb = LP.check_day(L(test), D), LP.check_day(L(ref), D)
    names = sorted(set(ta) | set(rb))
    if fams:
        names = [n for n in names if n in fams]
    out = []
    for fam in names:
        if fam not in ta:
            out.append((fam, 'MISSING', 'not in the test day')); continue
        if fam not in rb:
            out.append((fam, 'EXTRA', 'only in the test day')); continue
        if os.path.realpath(ta[fam]) == os.path.realpath(rb[fam]):
            out.append((fam, 'SAME', 'the same part (by reference)')); continue
        A, am = LP.load_part(ta[fam], check=False)
        B, bm = LP.load_part(rb[fam], check=False)
        bad = []
        for n in sorted(set(A) | set(B)):
            if n not in A or n not in B:
                bad.append('%s only in the %s' % (n, 'test' if n in A else 'reference')); continue
            x, y = A[n], B[n]
            if x.dtype != y.dtype or x.shape != y.shape:
                bad.append('%s %s%s vs %s%s' % (n, x.dtype, x.shape, y.dtype, y.shape)); continue
            if not arrays_equal(x, y):
                bad.append('%s values' % n)
        mk = sorted(k for k in set(am) | set(bm) if am.get(k) != bm.get(k))
        if bad:
            out.append((fam, 'DIFFERENT', '; '.join(bad[:6]) + (' (and %d more)' % (len(bad) - 6) if len(bad) > 6 else '')))
        elif mk:
            out.append((fam, 'SAME_ARRAYS', 'arrays %d the same; meta keys differ: %s' % (len(A), ','.join(mk[:10]))))
        else:
            out.append((fam, 'SAME', 'arrays %d' % len(A)))
    return out


def compare_main(argv):
    ap = argparse.ArgumentParser()
    ap.add_argument('test'); ap.add_argument('ref'); ap.add_argument('D'); ap.add_argument('--families', default='')
    ap.add_argument('--lp', help='lyr_parts.py (default: the code folder\'s)'); ap.add_argument('--lp-pin')
    x = ap.parse_args(argv)
    res = compare_parts(x.test, x.ref, x.D, [f for f in x.families.split(',') if f] or None, x.lp, x.lp_pin)
    for f, s, w in res:
        print('%s %s %s' % (f, s, w))
    c = dict((k, sum(1 for _, s, _ in res if s == k)) for k in ('SAME', 'SAME_ARRAYS', 'DIFFERENT', 'MISSING', 'EXTRA'))
    print('PARTS COMPARE %s: %d SAME, %d SAME_ARRAYS, %d DIFFERENT, %d MISSING, %d EXTRA of %d (a %s, b %s)' % (
        x.D, c['SAME'], c['SAME_ARRAYS'], c['DIFFERENT'], c['MISSING'], c['EXTRA'], len(res), x.ref, x.test))
    return 0 if c['DIFFERENT'] + c['MISSING'] + c['EXTRA'] == 0 else 1


def year_members(run, a, expect):
    """edition 7 (Y): the members a year day's verdict expects: --expect, else the plan's members whose newest row is not kind prep"""
    if expect is not None:
        return list(expect)
    reg = run.l0h + '/value_audit/registers/PRODUCER_EDITIONS.tsv'
    rows = [l.rstrip('\n').split('\t') for l in open(L(reg)) if l.strip() and not l.startswith('#')]
    newest = dict((r[rows[0].index('producer')], dict(zip(rows[0], r))) for r in rows[1:])
    return [P for P in run.plan['members'] if (newest.get(P, {}).get('kind') or '').strip() != 'prep']


def selftest_cut13():
    import tempfile as _tf
    ok = []; src = open(ME).read()
    ok.append(('pky_path: the year packer first, once', pky_path(None) == PKY and pky_path('/a:/b') == PKY + ':/a:/b' and pky_path(PKY + ':/a') == PKY + ':/a'))
    class _A: pass
    a = _A(); a.year_ahead = True; a.year_ahead_depth = 3; a.year_last = '20250923'
    b = _A(); b.year_ahead = True; b.year_ahead_depth = 3; b.year_last = '20250916'
    c = _A(); c.year_ahead = False
    ok.append(('keep_to: D + depth, never past the last day, none on the last day or without the preparation',
               keep_to(a, '20250915') == '20250918' and keep_to(b, '20250915') == '20250916' and keep_to(b, '20250916') is None and keep_to(c, '20250915') is None
               and keep_to(a, '20250922') == '20250923'))
    ok.append(('(a) both ready calls pass --pk PKY, none the 80-coin packer; the pool takes pky_path; PKY pinned',
               src.count("'--pk', " + "PKY") == 3 and src.count("'--pk', R + '/work_wd" + "/work_PK'") == 0 and src.count("penv['PYTHONPATH'] = pky_" + "path(") == 1
               and src.count('for n_, w_ in PKY_' + 'PINS:') == 1))
    ok.append(('(b) the preparation copies through copy_locked only; (c) the roll gets --keep-to; (d) the end joins every preparation',
               src.count('RRm.copy_' + 'locked(') == 1 and src.count('RRm.copy_' + 'one(') == 0 and src.count("(['--keep-to', " + "kt] if kt else [])") == 1
               and src.count('AHEAD.pop(' + 'Dn).join()') == 1 and src.count("'raw_roll_year_v" + "6.py'") == 1))
    with _tf.TemporaryDirectory() as t:
        ro = os.path.join(t, 'roster'); os.makedirs(ro)
        h = '# x\nrank,coin,binance_symbol,cg_id,name,market_cap_usd,cap_stamp,vol_rank_prev_week,onboard_date\n'
        base = '1,BTC,BTCUSDT,b,B,1,s,1,2019-09-08\n2,PEPE,1000PEPEUSDT,p,P,1,s,2,2023-05-05\n'
        open(os.path.join(ro, 'ROSTER_20250908.csv'), 'w').write(h + base)
        for w in ('20250915', '20250922', '20250929'):
            open(os.path.join(ro, 'ROSTER_%s.csv' % w), 'w').write(h + base + '3,ASTER,ASTERUSDT,a,A,1,s,3,2025-09-19\n')
        obs = onboard_dates(ro)
        l15, n15 = coins_line(ro, '20250915', obs, '20250910'); l19, n19 = coins_line(ro, '20251002', obs, '20250910')
        l03, n03 = coins_line(ro, '20251003', obs, '20250910'); l12, n12 = coins_line(ro, '20250912', obs, '20250910')
        ok.append(('(e) NEW COIN: 15 Sep lists 3, ASTER not trading yet (note NOT_YET_ASTER); 2 Oct ASTER new (NEW_COIN_ASTER); 3 Oct (14 days on) and 12 Sep (not listed) no note; '
                   'a coin trading before the year\'s first day is never new',
                   obs['ASTERUSDT'] == ('ASTER', '20250919') and n15 == 'NOT_YET_ASTER' and 'lists 3' in l15 and 'ASTERUSDT from 20250919' in l15
                   and n19 == 'NEW_COIN_ASTER' and n03 == '' and n12 == '' and 'new (under 14 days of trading): none' in l12))
        open(os.path.join(ro, 'ROSTER_20251006.csv'), 'w').write(h + base + '3,ASTER,ASTERUSDT,a,A,1,s,3,2025-09-20\n')
        try:
            onboard_dates(ro); two = False
        except SystemExit:
            two = True
        ok.append(('(e) a symbol with two onboard dates in the rosters STOPS', two))
        K = os.path.join(t, 'packs'); KF = K + '/fill'
        for d_ in (K + '/DONE', KF + '/DONE', K + '/trades_v1/ASTER', K + '/trades_v1/BTC', K + '/book_ticker_v2', KF + '/trades_v1/ASTER'):
            os.makedirs(d_)
        mk = lambda n, rows: open(K + '/DONE/' + n, 'w').write('# m\ncoin\tsymbol\tstatus\tbytes\tseconds\tpacks\n' + ''.join('%s\t%s\tOK\t1\t0\tx\n' % (c_, s_) for c_, s_ in rows))
        mk('trades_v1_20250910', [('BTC', 'BTCUSDT')]); mk('trades_v1_20250910_v2', [('ASTER', 'ASTERUSDT')]); mk('trades_v1_20250915', [('BTC', 'BTCUSDT'), ('ASTER', 'ASTERUSDT')])
        mk('trades_v1_20250919', [('BTC', 'BTCUSDT'), ('ASTER', 'ASTERUSDT')]); mk('news_v1_20250915', [('NEWS', 'NEWSUSDT')])
        open(K + '/DONE/book_ticker_v2_20250916', 'w').write('# m\ncoin\tsymbol\tstatus\nASTER\tASTERUSDT\tIN_V1_MARKER\nBTC\tBTCUSDT\tOK\n')
        for n_ in ('trades_v1/ASTER/20250910.npz', 'trades_v1/ASTER/20250919.npz', 'trades_v1/BTC/20250910.npz'):
            open(K + '/' + n_, 'w').write('x')
        os.symlink(K + '/DONE/trades_v1_20250915', KF + '/DONE/trades_v1_20250915'); os.symlink(K + '/DONE/trades_v1_20250910', KF + '/DONE/trades_v1_20250910')
        os.symlink(K + '/trades_v1/ASTER/20250915.npz', KF + '/trades_v1/ASTER/20250915.npz'); os.symlink(K + '/book_ticker_v2', KF + '/book_ticker_v2')
        os.symlink(K + '/DONE/liquidations_v7_20250910_v2', KF + '/DONE/liquidations_v7_20250910_v2')                 # its marker gone already (ARCH 12199)
        os.symlink(K + '/DONE/trades_v1_20250910_v2', KF + '/DONE/trades_v1_20250910_v2')                               # to an edition marker this run moves
        open(KF + '/DONE/trades_v1_20250915_fill', 'w').write('# f\ncoin\tsymbol\tstate\nBTC\tBTCUSDT\tFILLED\n')
        dest = os.path.join(t, 'aside', 'before_onboard_1')
        mv = aside_before_onboard(K, KF, obs, '20250910', dest, os.path.join(t, 'R1.tsv'))
        got = sorted((k_, os.path.relpath(f_, t)) for k_, f_, q_, b_ in mv)
        want = sorted([('marker', 'packs/DONE/trades_v1_20250910_v2'), ('marker', 'packs/DONE/trades_v1_20250915'),
                       ('pack', 'packs/trades_v1/ASTER/20250910.npz'), ('link', 'packs/fill/trades_v1/ASTER/20250915.npz'), ('link', 'packs/fill/DONE/liquidations_v7_20250910_v2'),
                       ('link', 'packs/fill/DONE/trades_v1_20250910_v2')])
        ok.append(('(e) ASIDE: the markers with a row of ASTER before 19 Sep (whole), the link to one, ASTER\'s packs and links before 19 Sep MOVED, each under the aside '
                   'with its path; 19 Sep, BTC, news, an IN_V1_MARKER row, the fill marker and a folder link stay (%s)' % got,
                   got == want and all(os.path.lexists(q_) and not os.path.lexists(f_) for k_, f_, q_, b_ in mv)
                   and os.path.isfile(dest + '/packs/DONE/trades_v1_20250915') and os.path.islink(K + '/fill/DONE/trades_v1_20250915')
                   and all(os.path.lexists(K + '/' + n_) for n_ in ('DONE/trades_v1_20250910', 'DONE/trades_v1_20250919', 'DONE/news_v1_20250915', 'DONE/book_ticker_v2_20250916',
                                                                   'trades_v1/ASTER/20250919.npz', 'trades_v1/BTC/20250910.npz', 'fill/DONE/trades_v1_20250910', 'fill/DONE/trades_v1_20250915_fill', 'fill/book_ticker_v2'))
                   and len(open(os.path.join(t, 'R1.tsv')).read().splitlines()) == 8))
        mk('trades_v1_20250915', [('BTC', 'BTCUSDT')])                                   # the year packer remakes the base marker at its path
        ok.append(('(e) the link to a moved BASE marker stayed and resolves again once the marker is made again', os.path.isfile(KF + '/DONE/trades_v1_20250915')))
        mv2 = aside_before_onboard(K, KF, obs, '20250910', dest, os.path.join(t, 'R2.tsv'))
        ok.append(('(e) ASIDE again (after the remake): nothing to move (the guard is idempotent)', mv2 == []))
        mk('trades_v1_20250911_v2', [('ASTER', 'ASTERUSDT')]); os.makedirs(dest + '/packs/DONE', exist_ok=True); open(dest + '/packs/DONE/trades_v1_20250911_v2', 'w').write('old')
        try:
            aside_before_onboard(K, KF, obs, '20250910', dest, os.path.join(t, 'R3.tsv')); st_ = False
        except SystemExit:
            st_ = True
        ok.append(('(e) ASIDE never moves over a file there: STOPS, the marker still in place', st_ and os.path.isfile(K + '/DONE/trades_v1_20250911_v2')))
        _ren = os.rename
        def _gone(a_, b_):                                                               # another hand moves the first item just before this one does
            os.rename = _ren; os.unlink(a_); raise FileNotFoundError(a_)
        os.rename(K + '/DONE/trades_v1_20250911_v2', K + '/DONE/trades_v1_20250912_v2'); os.rename = _gone
        try:
            mv4 = aside_before_onboard(K, KF, obs, '20250910', dest + '_b', os.path.join(t, 'R4.tsv')); cr = False
        except Exception:
            mv4, cr = [], True
        finally:
            os.rename = _ren
        ok.append(('(e) ASIDE: an item moved by another hand meanwhile is named gone, never a crash (%s)' % mv4, not cr and [x[0] for x in mv4] == ['gone']))
    return ok


def roots_in_force():
    """edition 7 (Y): the roots in force this command knows: layer 0, its older versions, layer 0.5, the homes of layers 1 to 5"""
    return sorted({VOLAT_L0B, VOLAT_L0B + '_old', VOLAT_L05} | {os.path.dirname(v) for v in LYR.values()})


RAWROLL_PIN = '45cbbdcfcd0eae40'   # layer0 V1_2_4 (LAYERS 6 Nov): raw_roll_year_v6.py edition 6b (a coin named only on days its week roster holds); was d2e58ee15ced7291; v45: raw_roll_year_v6.py (STREAM_WINDOWS_V2, held_ahead 0); cut 31 v5 93700ef3d84a9ae4                                                         # cut 31: raw_roll_year_v5.py; cut 13: v4 5d4402ec145be86d
RAWROLL_V4 = '5d4402ec145be86d'                                                         # cut 13: raw_roll_year_v4.py (cut 6: v3 06fc0e256e5aa949; cut 5: v2 0d355be6bc57a167; cut 4: v1 2016187e5e9f7722)
PKY = R + '/team/ARCH/tools/pk_year_v1'                                                   # cut 13 (a): ARCH's year packer
PKY_PINS = (('pk_build_v1.py', '61997038e74a919a'), ('pk_build_v4.py', '0c680ba4dbd3a456'))                    # cut 13 (a): its two modules by sha16


def pky_path(cur):
    """cut 13 (a): PYTHONPATH with the year packer first, then what was there"""
    return ':'.join([PKY] + [x for x in (cur or '').split(':') if x and x != PKY])


def fifths_roots(run):
    """cut 15 (b): FIFTHS' l0b roots in the year (drive_l0b_FIFTHS_v14_arch roots_u: FIF14_ROOTS when set): the day's test root (D itself) and the
    year's l0b (D-1..D-14 published); without it FIFTHS read the 2026 line's volat_l0b (no 2025 day) and made 24 Sep's values from D alone (job 12235)"""
    return S + '/work_DB2/drivers_%s/r2_l0b' % run.name + ':' + run.year_env['DB2_L0B']


FIFTHS_A2_KNOWN = ('F01', 'F03', 'F04', 'F05', 'F06', 'F07', 'F08')                     # cut 17
CLOSE_STEPS17 = ('assemble', 'by coin', 'editions', 'seal', 'seal check', 'day complete')   # year_l0_v2.CLOSE_STEPS


def fifths_a2_only(close_log, D):
    """cut 17: the close of D passes when its only fault is the day check's FIFTHS A2 coverage false fault (see the header): -> (True or False, why)"""
    if not os.path.isfile(L(close_log)):
        return False, 'no close log %s' % close_log
    text = open(L(close_log), errors='replace').read()
    if re.search(r'\b(STOP|ERROR|Traceback)\b', text):
        return False, 'STOP, ERROR or Traceback in the close log'
    got = dict((m.group(1), int(m.group(2))) for m in re.finditer(r'^CLOSE %s (.+?) rc (-?\d+) in ' % D, text, re.M))
    if 'day complete' not in got or any(got.get(x) != 0 for x in CLOSE_STEPS17 if x != 'day complete'):
        return False, 'a close step other than the day check is not rc 0 (%s)' % ', '.join('%s %s' % (x, got.get(x, '-')) for x in CLOSE_STEPS17)
    m = re.search(r'^WROTE (\S+/DAY_COMPLETE_%s_V\d+\.tsv) ' % D, text, re.M)
    if not m or not os.path.isfile(L(m.group(1))):
        return False, 'the close log names no DAY_COMPLETE file of %s' % D
    rows = [l.rstrip('\n').split('\t') for l in open(L(m.group(1)), errors='replace')]
    vl = next((r[0] for r in rows if r and r[0].startswith('# verdicts:')), '')
    v = dict((a, (b, int(c))) for a, b, c in re.findall(r'\b([A-Z][A-Z0-9_]*) ([A-Z]+) \((\d+) FAULT\)', vl))
    if len(v) < 3 or v.get('COVERAGE', ('', 0))[0] != 'FAIL':
        return False, 'no verdicts line, or COVERAGE not FAIL: %s' % vl[:200]
    bad = sorted(a for a, (b, c) in v.items() if a != 'COVERAGE' and not (b == 'PASS' or (a == 'LOOKAHEAD' and b == 'WAIT')))
    if bad:
        return False, 'verdicts not PASS beside COVERAGE: %s' % ', '.join('%s %s' % (a, v[a][0]) for a in bad)
    faults = [r for r in rows if r and not r[0].startswith('#') and r[-1] == 'FAULT']
    known = [r for r in faults if len(r) >= 6 and r[:3] == ['COVERAGE', 'A2', 'FIFTHS'] and r[3] in FIFTHS_A2_KNOWN
             and r[5].startswith('MISSING: setting of SETTINGS_FIFTHS_V9.tsv')]
    if len(known) != len(faults) or len(faults) != v['COVERAGE'][1]:
        return False, '%d FAULT rows, %d of them the FIFTHS A2 kind, COVERAGE counts %d' % (len(faults), len(known), v['COVERAGE'][1])
    return True, '%d FAULT rows, every one COVERAGE A2 FIFTHS %s MISSING (setting_seen cannot see FIFTHS\' settings); every other verdict %s; %s' % (
        len(faults), ','.join(sorted(r[3] for r in known)), 'PASS' + (' (LOOKAHEAD WAIT)' if v.get('LOOKAHEAD', ('', 0))[0] == 'WAIT' else ''), m.group(1))


NONE_SIZE_RE = re.compile(r'^c([1-4]) (\S+) is the none value (\S+) \(rule 9: never a size\)$')    # cut 21
HEALTH_FIFTHS_RE = re.compile(r'^FAULT: FIFTHS ([0-9]+); ')                                          # cut 21


def fifths_window(pair):
    """cut 21: a FIFTHS pair '<P>.<S>', '<P>.<S>|min_count_off' (14 days) or '<P>.<S>|w<k>_off' (k days) -> (P, S, days), else None"""
    base, _, win = pair.partition('|')
    if '.' not in base:
        return None
    P, S_ = base.split('.', 1)
    if not P or not S_:
        return None
    if win in ('', 'min_count_off'):
        return P, S_, 14
    m = re.match(r'^w([0-9]+)_off$', win)
    return (P, S_, int(m.group(1))) if m and int(m.group(1)) > 0 else None


def neg_none_minutes(l0b, D, P, S_, coin, none, k):
    """cut 21: the rows of <l0b>/<d>/<P>.tsv.gz (d = D-1 back to D-k) of metric S_ and coin `coin` whose value is -none; stops at the first
    day that holds one -> (rows, that day or None, day files read)"""
    import gzip as _gz
    want = -float(none); d0 = datetime.date(int(D[:4]), int(D[4:6]), int(D[6:])); rd = 0; key = S_ + '\t' + coin + '\t'
    for i in range(1, k + 1):
        d = (d0 - datetime.timedelta(i)).strftime('%Y%m%d'); p = L('%s/%s/%s.tsv.gz' % (l0b, d, P))
        if not os.path.isfile(p):
            continue
        rd += 1; n = 0
        with _gz.open(p, 'rt', errors='replace') as f:
            for l in f:
                if l.startswith(key):
                    v = l.split('\t')[3] if l.count('\t') >= 3 else ''
                    try:
                        n += 1 if (v != '' and float(v) == want) else 0
                    except ValueError:
                        pass
        if n:
            return n, d, rd
    return 0, None, rd


def fifths_key(prod, metric):
    """cut 25: <producer>.<metric before its first dot>: E1, S01.any_age_off -> E1.S01 (the HEALTH row counts a metric with its variants)"""
    return prod + '.' + (metric or '').split('.')[0]


def selftest_cut25():
    out = []
    out.append(('fifths_key: a variant under its base metric', fifths_key('E1', 'S01.any_age_off') == 'E1.S01' and fifths_key('E1', 'S01') == 'E1.S01'))
    out.append(('fifths_key from a FIFTHS row name', fifths_key(*('E1.S01.own_interval_off|w30_off'.split('|')[0].split('.', 1) + [''])[:2]) == 'E1.S01'
                and fifths_key(*('E1.S09|w7_off'.split('|')[0].split('.', 1) + [''])[:2]) == 'E1.S09'))
    cl = S + '/work_DB2/20251229_y13015251229/JOB13015_CLOSE.log'
    if os.path.isfile(L(cl)):                                                            # the real 29 Dec close of job 13015, where it is
        ok_, why_, note_ = close_known_v21(cl, '20251229', '${DATA_DRIVE}/volat_year_20250910/l0b')
        out.append(('job 13015 29 Dec: 7 A2, 3 C1 of E1.S01 and 2 variants, HEALTH FIFTHS 3 -> PASSED (%s)' % why_[:60], ok_ and note_ == 'FIFTHS_A2_SETTINGS+FIFTHS_NONE_SIZE'))
    return out


def close_known_v21(close_log, D, l0b):
    """cut 21: the close of D passes when its only faults are known false faults of the day check (see the header) -> (True or False, why, note)"""
    if not os.path.isfile(L(close_log)):
        return False, 'no close log %s' % close_log, '-'
    text = open(L(close_log), errors='replace').read()
    if re.search(r'\b(STOP|ERROR|Traceback)\b', text):
        return False, 'STOP, ERROR or Traceback in the close log', '-'
    got = dict((m.group(1), int(m.group(2))) for m in re.finditer(r'^CLOSE %s (.+?) rc (-?\d+) in ' % D, text, re.M))
    if 'day complete' not in got or any(got.get(x) != 0 for x in CLOSE_STEPS17 if x != 'day complete'):
        return False, 'a close step other than the day check is not rc 0 (%s)' % ', '.join('%s %s' % (x, got.get(x, '-')) for x in CLOSE_STEPS17), '-'
    m = re.search(r'^WROTE (\S+/DAY_COMPLETE_%s_V\d+\.tsv) ' % D, text, re.M)
    if not m or not os.path.isfile(L(m.group(1))):
        return False, 'the close log names no DAY_COMPLETE file of %s' % D, '-'
    rows = [l.rstrip('\n').split('\t') for l in open(L(m.group(1)), errors='replace')]
    vl = next((r[0] for r in rows if r and r[0].startswith('# verdicts:')), '')
    v = dict((a, (b, int(c))) for a, b, c in re.findall(r'\b([A-Z][A-Z0-9_]*) ([A-Z]+) \((\d+) FAULT\)', vl))
    if len(v) < 3:
        return False, 'no verdicts line: %s' % vl[:200], '-'
    bad = sorted(a for a, (b, c) in v.items() if a not in ('COVERAGE', 'FIFTHS', 'HEALTH') and not (b == 'PASS' or (a == 'LOOKAHEAD' and b == 'WAIT')))
    if bad:
        return False, 'verdicts not PASS beside COVERAGE, FIFTHS, HEALTH: %s' % ', '.join('%s %s' % (a, v[a][0]) for a in bad), '-'
    faults = [r for r in rows if r and not r[0].startswith('#') and r[0] != 'SUMMARY' and r[-1] == 'FAULT']
    a2 = [r for r in faults if len(r) >= 6 and r[:3] == ['COVERAGE', 'A2', 'FIFTHS'] and r[3] in FIFTHS_A2_KNOWN
          and r[5].startswith('MISSING: setting of SETTINGS_FIFTHS_V9.tsv')]
    c1 = [r for r in faults if len(r) >= 8 and r[:3] == ['FIFTHS', 'C1', 'FIFTHS']]
    ok1, proofs, per = [], [], {}
    for r in c1:
        ms = [NONE_SIZE_RE.match(x) for x in r[5].split('; ')]
        w = fifths_window(r[3])
        if not ms or not all(ms) or w is None:
            continue
        try:
            same = all(float(x.group(2)) == float(x.group(3)) != 0 for x in ms) and len(set(float(x.group(3)) for x in ms)) == 1
        except ValueError:
            same = False
        if not same:
            continue
        n_, d_, rd_ = neg_none_minutes(l0b, D, w[0], w[1], r[4], ms[0].group(3), w[2])
        if n_:
            k_ = fifths_key(w[0], w[1]); ok1.append(r); per[k_] = per.get(k_, 0) + 1   # cut 25: a variant counts under its base metric
            proofs.append('%s %s %s: %d minutes of -%s on %s (the window %d days, %d day files read)' % (r[3], r[4], ','.join('c' + x.group(1) for x in ms),
                          n_, ms[0].group(3), d_, w[2], rd_))
    if not ok1:
        return False, 'no FIFTHS C1 row of a cut at the none value with -none in its window (%d C1 rows)' % len(c1), '-'
    allbase = {}
    for r in faults:
        if r[:1] == ['FIFTHS'] and len(r) >= 4:
            q = fifths_key(*(r[3].split('|')[0].split('.', 1) + [''])[:2]); allbase[q] = allbase.get(q, 0) + 1   # cut 25
    hok = []
    for r in faults:
        if len(r) >= 6 and r[:2] == ['HEALTH', 'H']:
            hm = HEALTH_FIFTHS_RE.match(r[5]); q = r[2] + '.' + r[3]
            if hm and int(hm.group(1)) == per.get(q, -1) == allbase.get(q, -2):
                hok.append(r)
    if len(a2) + len(ok1) + len(hok) != len(faults):
        return False, '%d FAULT rows: %d FIFTHS A2, %d FIFTHS C1 at the none value with -none, %d HEALTH of them; the rest not known' % (
            len(faults), len(a2), len(ok1), len(hok)), '-'
    want = {'COVERAGE': len(a2), 'FIFTHS': len(ok1), 'HEALTH': len(hok)}
    for a, n in want.items():
        b, c = v.get(a, ('PASS', 0))
        if (n and (b != 'FAIL' or c != n)) or (not n and b != 'PASS'):
            return False, 'verdict %s %s (%d FAULT) against %d known rows' % (a, b, c, n), '-'
    note = '+'.join((['FIFTHS_A2_SETTINGS'] if a2 else []) + ['FIFTHS_NONE_SIZE'])
    return True, '%d FAULT rows: %d FIFTHS A2 (cut 17), %d FIFTHS C1 at the none value of a -none size (%s), %d HEALTH of them; every other verdict PASS; %s' % (
        len(faults), len(a2), len(ok1), '; '.join(proofs), len(hok), m.group(1)), note


KNOWN30 = (os.path.join(os.path.dirname(ME), '..', 'year_v1', 'KNOWN_FAULT_ROWS_V2.tsv'), '46e34c10f9753418')   # cut 30; v47 (29 Oct): V2 = V1 + the 28 Oct BONK row
RANGE30_RE = re.compile(r'^FAULT: RANGE ([0-9]+); ')                                                      # cut 30


def known30_rows(D, known=None):
    """cut 30: the rows (coin, as_of_us, value) the known list gives for D (check HEALTH, Z3 S01) -> (set or None, why)"""
    p, pin = known or KNOWN30
    if not os.path.isfile(L(p)):
        return None, 'no known list %s' % p
    got = hashlib.sha256(open(L(p), 'rb').read()).hexdigest()[:16]
    if got != pin:
        return None, 'the known list %s is %s, not %s' % (p, got, pin)
    out = set()
    for l in open(L(p), errors='replace'):
        r = l.rstrip('\n').split('\t')
        if l.startswith('#') or len(r) < 7 or r[0] == 'day':
            continue
        if r[0] == D and r[1:4] == ['HEALTH', 'Z3', 'S01']:
            out.add((r[4], r[5], r[6]))
    return out, '%s %s' % (os.path.basename(p), pin)


def close_known_v30(close_log, D, troot, known=None):
    """cut 30: the close of D passes when its only faults are HEALTH H RANGE rows of Z3 S01 whose negative values in the test day are exactly
    the known list's rows for D -> (True or False, why, note)"""
    if not os.path.isfile(L(close_log)):
        return False, 'no close log %s' % close_log, '-'
    text = open(L(close_log), errors='replace').read()
    if re.search(r'\b(STOP|ERROR|Traceback)\b', text):
        return False, 'STOP, ERROR or Traceback in the close log', '-'
    got = dict((m.group(1), int(m.group(2))) for m in re.finditer(r'^CLOSE %s (.+?) rc (-?\d+) in ' % D, text, re.M))
    if 'day complete' not in got or any(got.get(x) != 0 for x in CLOSE_STEPS17 if x != 'day complete'):
        return False, 'a close step other than the day check is not rc 0 (%s)' % ', '.join('%s %s' % (x, got.get(x, '-')) for x in CLOSE_STEPS17), '-'
    m = re.search(r'^WROTE (\S+/DAY_COMPLETE_%s_V\d+\.tsv) ' % D, text, re.M)
    if not m or not os.path.isfile(L(m.group(1))):
        return False, 'the close log names no DAY_COMPLETE file of %s' % D, '-'
    rows = [l.rstrip('\n').split('\t') for l in open(L(m.group(1)), errors='replace')]
    vl = next((r[0] for r in rows if r and r[0].startswith('# verdicts:')), '')
    v = dict((a, (b, int(c))) for a, b, c in re.findall(r'\b([A-Z][A-Z0-9_]*) ([A-Z]+) \((\d+) FAULT\)', vl))
    if len(v) < 3:
        return False, 'no verdicts line: %s' % vl[:200], '-'
    bad = sorted(a for a, (b, c) in v.items() if a != 'HEALTH' and not (b == 'PASS' or (a == 'LOOKAHEAD' and b == 'WAIT')))
    if bad:
        return False, 'verdicts not PASS beside HEALTH: %s' % ', '.join('%s %s' % (a, v[a][0]) for a in bad), '-'
    faults = [r for r in rows if r and not r[0].startswith('#') and r[0] != 'SUMMARY' and r[-1] == 'FAULT']
    hz = [r for r in faults if len(r) >= 6 and r[:4] == ['HEALTH', 'H', 'Z3', 'S01'] and RANGE30_RE.match(r[5])
          and r[5].split(';')[0] == 'FAULT: RANGE %s' % RANGE30_RE.match(r[5]).group(1)]
    if not faults or len(hz) != len(faults) or len(hz) != 1:
        return False, '%d FAULT rows, %d of them one HEALTH RANGE row of Z3 S01: not known fault rows alone' % (len(faults), len(hz)), '-'
    if v.get('HEALTH') != ('FAIL', 1):
        return False, 'verdict HEALTH %s against 1 known row' % (v.get('HEALTH'),), '-'
    n = int(RANGE30_RE.match(hz[0][5]).group(1))
    zf = os.path.join(troot, D, 'Z3.tsv.gz')
    if not os.path.isfile(L(zf)):
        return False, 'no Z3 file %s' % zf, '-'
    import gzip as _gz
    neg = set()
    for l in _gz.open(L(zf), 'rt', errors='replace'):
        r = l.rstrip('\n').split('\t')
        if len(r) < 4 or r[0] != 'S01' or r[3] == '':
            continue
        try:
            if float(r[3]) < 0:
                neg.add((r[1], r[2], r[3]))
        except ValueError:
            return False, 'a Z3 S01 value not a number: %s' % r[3][:20], '-'
    kn, kwhy = known30_rows(D, known)
    if kn is None:
        return False, kwhy, '-'
    if not neg or neg != kn or len(neg) != n:
        return False, 'the negative Z3 S01 values of %s %s, the known rows %s, RANGE %d: not the same' % (D, sorted(neg)[:3], sorted(kn)[:3], n), '-'
    return True, '1 FAULT row: HEALTH RANGE %d of Z3 S01, its values exactly the known rows (%s; %s); every other verdict PASS; %s' % (
        n, ', '.join('%s %s %s' % x for x in sorted(neg)), kwhy, m.group(1)), 'Z3_KNOWN_ROW'


def selftest_cut30():
    import gzip as _gz, tempfile as _tf
    t = _tf.mkdtemp(prefix='cut30_'); D = '20260612'; out = []; troot = os.path.join(t, 'r2_l0b')
    kf = os.path.join(t, 'KNOWN.tsv')
    with open(kf, 'w') as f:
        f.write('# known\nday\tcheck\tgroup\tsetting\tcoin\tas_of_us\tvalue\tproof\truling\n20260612\tHEALTH\tZ3\tS01\tWLFI\t1781238420000000\t-27.0000\tp\tr\n')
    kpin = (kf, hashlib.sha256(open(kf, 'rb').read()).hexdigest()[:16])
    def z3(name, vals):
        d = os.path.join(t, name, 'r2_l0b', D); os.makedirs(d)
        with _gz.open(os.path.join(d, 'Z3.tsv.gz'), 'wt') as f:
            f.write('# era TARDIS\nname\tcoin\tas_of_us\tvalue\tknown_at_us\tstale\tempty_reason\tflags\n')
            for s_, c_, a_, v_ in vals:
                f.write('%s\t%s\t%s\t%s\t1\t0\t\t\n' % (s_, c_, a_, v_))
        return os.path.join(t, name, 'r2_l0b')
    base = [('S01', 'WLFI', '1781238360000000', ''), ('S01', 'WLFI', '1781238420000000', '-27.0000'), ('S01', 'BTC', '1781238420000000', '213.0000'),
            ('S01.clock_8h_off', 'WLFI', '1781238420000000', '213.0000'), ('S02', 'MARKET', '1781238420000000', '33.0000')]
    def plant(name, faults, verdicts, steps=None, extra=''):
        dcn = os.path.join(t, name, 'DAY_COMPLETE_%s_V1.tsv' % D); os.makedirs(os.path.dirname(dcn), exist_ok=True); cl = os.path.join(t, name + '_CLOSE.log')
        with open(dcn, 'w') as f:
            f.write('# DAY_COMPLETE\n# verdicts: %s\nSUMMARY\tHEALTH\t-\t\t\tFAIL\t1 FAULT\tFAIL\n' % verdicts)
            for r in faults:
                f.write('\t'.join(r) + '\n')
        st = dict((x, 0) for x in CLOSE_STEPS17); st['day complete'] = 5; st.update(steps or {})
        with open(cl, 'w') as f:
            for x in CLOSE_STEPS17:
                if x != 'day complete':
                    f.write('CLOSE %s %s rc %d in 0.1 s\n' % (D, x, st[x]))
            f.write('WROTE %s f8cffe24a9a53f50\n%sCLOSE %s day complete rc %d in 55.0 s\n' % (dcn, extra, D, st['day complete']))
        return cl
    h = lambda n=1, g='Z3', s_='S01', w='': ['HEALTH', 'H', g, s_, '', "FAULT: RANGE %d%s; values -27 to 479 outside its unit 'minutes': 0 to any; rows 74880 on 52 coins" % (n, w),
                                         'names: S01', 'FAULT']
    okv = lambda he=1, st='PASS': ('COVERAGE PASS (0 FAULT) STAMPS %s (0 FAULT) STREAMS PASS (0 FAULT) LOOKAHEAD PASS (0 FAULT) IDENTITY PASS (0 FAULT) '
                                   'FIFTHS PASS (0 FAULT) HEALTH %s (%d FAULT) EDITION PASS (0 FAULT) CLOCK PASS (0 FAULT)') % (st, 'FAIL' if he else 'PASS', he)
    c = lambda name, faults=None, verdicts=None, vals=None, known=None, **kw: close_known_v30(
        plant(name, [h()] if faults is None else faults, okv() if verdicts is None else verdicts, **kw), D, z3(name, base if vals is None else vals),
        kpin if known is None else known)
    r_ = c('a'); out.append(('the 12 Jun row exactly as listed: PASSED, note Z3_KNOWN_ROW', r_[0] is True and r_[2] == 'Z3_KNOWN_ROW'))
    out.append(('a second negative value not listed: FAIL', c('b', vals=base + [('S01', 'ADA', '1781238420000000', '-3.0000')])[0] is False))
    out.append(('the listed coin with another value (-28): FAIL', c('c', vals=[('S01', 'WLFI', '1781238420000000', '-28.0000')])[0] is False))
    out.append(('the listed row at another minute: FAIL', c('d', vals=[('S01', 'WLFI', '1781238480000000', '-27.0000')])[0] is False))
    out.append(('no negative value at all: FAIL', c('e', vals=[('S01', 'WLFI', '1781238420000000', '1.0000')])[0] is False))
    out.append(('a HEALTH RANGE row of another setting (E1 S01): FAIL', c('f', faults=[h(g='E1')])[0] is False))
    out.append(('a HEALTH row with a second fault kind (RANGE 1, FIFTHS 1): FAIL', c('g', faults=[h(w=', FIFTHS 1')])[0] is False))
    out.append(('a second FAULT row beside: FAIL', c('h', faults=[h(), ['COVERAGE', 'A2', 'X', 'S01', '', 'MISSING', '', 'FAULT']])[0] is False))
    out.append(('STAMPS FAIL beside: FAIL', c('i', verdicts=okv(st='FAIL'))[0] is False))
    out.append(('the seal check rc 1: FAIL', c('j', steps={'seal check': 1})[0] is False))
    out.append(('a Traceback in the close log: FAIL', c('k', extra='Traceback (most recent call last):\n')[0] is False))
    out.append(('RANGE 2 against one negative value: FAIL', c('l', faults=[h(n=2)])[0] is False))
    out.append(('a changed known list (another sha16): FAIL', c('m', known=(kf, '0000000000000000'))[0] is False))
    out.append(('the same close read as another day (13 Jun, no row listed, no close lines of it): FAIL', close_known_v30(plant('n', [h()], okv()), '20260613', z3('n', base), kpin)[0] is False))
    out.append(('the real list file is pinned at 68ae39335807176b and gives the 12 Jun row',
                known30_rows('20260612')[0] == {('WLFI', '1781238420000000', '-27.0000')}))
    src_ = open(ME).read()
    out.append(('the hook: after cut 21, only when the close still failed, before the lines are said', src_.count("k30, why30, n30 = close_known_" + "v30(") == 1
                and src_.index("k30, why30, n30 = close_known_" + "v30(") > src_.index("k21, why21, n21 = close_known_" + "v21(")
                and src_.index("k30, why30, n30 = close_known_" + "v30(") < src_.index("    for x in lines + lines" + "c:\n")))
    shutil.rmtree(t, ignore_errors=True)
    return out


def selftest_cut21():
    import gzip as _gz, tempfile as _tf
    t = _tf.mkdtemp(prefix='cut21_'); D = '20251121'; out = []; l0b = os.path.join(t, 'l0b')
    def day(d, rows):
        os.makedirs(os.path.join(l0b, d), exist_ok=True)
        with _gz.open(os.path.join(l0b, d, 'E1.tsv.gz'), 'wt') as f:
            f.write('# era TARDIS\nname\tcoin\tas_of_us\tvalue\tknown_at_us\tstale\tempty_reason\tflags\n')
            for s_, c_, v_ in rows:
                f.write('%s\t%s\t1\t%s\t1\t0\t\t\n' % (s_, c_, v_))
    for i, d in enumerate(('20251120', '20251119', '20251118', '20251117', '20251116', '20251115', '20251114', '20251113')):
        day(d, [('S09', 'ENA', '0.00005'), ('S09', 'ENA', '0.0000113'), ('S09', 'AAVE', '-0.00005')]
            + ([('S09', 'ENA', '-0.00005')] * 3 if d == '20251116' else []) + ([('S09', 'ENA', '-0.00002')] if d == '20251113' else []))
    def plant(name, faults, verdicts, steps=None, extra=''):
        dcn = os.path.join(t, name, 'DAY_COMPLETE_%s_V1.tsv' % D); os.makedirs(os.path.dirname(dcn)); cl = os.path.join(t, name + '_CLOSE.log')
        with open(dcn, 'w') as f:
            f.write('# DAY_COMPLETE\n# verdicts: %s\nSUMMARY\tCOVERAGE\t-\t\t\tFAIL\t7 FAULT\tFAIL\n' % verdicts)
            for r in faults:
                f.write('\t'.join(r) + '\n')
        st = dict((x, 0) for x in ('assemble', 'by coin', 'editions', 'seal', 'seal check')); st['day complete'] = 5; st.update(steps or {})
        with open(cl, 'w') as f:
            for x in ('assemble', 'by coin', 'editions', 'seal', 'seal check'):
                f.write('CLOSE %s %s rc %d in 0.1 s\n' % (D, x, st[x]))
            f.write('WROTE %s f8cffe24a9a53f50\nV22 SEAL FAIL\n%sCLOSE %s day complete rc %d in 55.0 s\n' % (dcn, extra, D, st['day complete']))
        return cl
    k = lambda s_: ['COVERAGE', 'A2', 'FIFTHS', s_, '', 'MISSING: setting of SETTINGS_FIFTHS_V9.tsv (ede04319e989965e) with no name in the part', '', 'FAULT']
    seven = [k(x) for x in FIFTHS_A2_KNOWN]
    c1 = lambda pair='E1.S09|w7_off', coin='ENA', what='c4 0.00005 is the none value 0.00005 (rule 9: never a size)': [
        'FIFTHS', 'C1', 'FIFTHS', pair, coin, what, 'none 0.00005; c 0.00000905 0.00001842 0.00002715 0.00005; n 7920; min_count 100', 'FAULT']
    h = lambda n=1, w='': ['HEALTH', 'H', 'E1', 'S09', '', 'FAULT: FIFTHS %d%s; rows 146880 on 51 coins, empty 0 (-), stale 0, min -0.00217087, max 0.0001' % (n, w),
                           'names: S09 and 1 variants', 'FAULT']
    okv = lambda cov=7, fi=1, he=1: ('COVERAGE %s (%d FAULT) STAMPS PASS (0 FAULT) STREAMS PASS (0 FAULT) LOOKAHEAD PASS (0 FAULT) IDENTITY PASS (0 FAULT) '
                                     'FIFTHS %s (%d FAULT) HEALTH %s (%d FAULT) EDITION PASS (0 FAULT) CLOCK PASS (0 FAULT)') % (
                                     'FAIL' if cov else 'PASS', cov, 'FAIL' if fi else 'PASS', fi, 'FAIL' if he else 'PASS', he)
    r_ = close_known_v21(plant('a', seven + [c1(), h()], okv()), D, l0b)
    out.append(('21 Nov as job 12488 closed it (7 A2, 1 C1 at the none value, 1 HEALTH FIFTHS 1; -none on 16 Nov): PASSED, note FIFTHS_A2_SETTINGS+FIFTHS_NONE_SIZE',
                r_[0] is True and r_[2] == 'FIFTHS_A2_SETTINGS+FIFTHS_NONE_SIZE' and '3 minutes of -0.00005 on 20251116' in r_[1]))
    r_ = close_known_v21(plant('b', [c1(), h()], okv(0)), D, l0b)
    out.append(('the same without the A2 rows, COVERAGE PASS: PASSED, note FIFTHS_NONE_SIZE', r_[0] is True and r_[2] == 'FIFTHS_NONE_SIZE'))
    out.append(('a coin with no -none in its window (AAVE has -0.00005 but the row names SOL): FAIL',
                close_known_v21(plant('c', seven + [c1(coin='SOL'), h()], okv()), D, l0b)[0] is False))
    out.append(('-none only before the window (w3_off: 18 to 20 Nov): FAIL', close_known_v21(plant('d', seven + [c1('E1.S09|w3_off'), h()], okv()), D, l0b)[0] is False))
    out.append(('the 14 days (no window suffix) and min_count_off: PASSED', close_known_v21(plant('e', seven + [c1('E1.S09'), h()], okv()), D, l0b)[0] is True
                and close_known_v21(plant('e2', seven + [c1('E1.S09|min_count_off'), h()], okv()), D, l0b)[0] is True))
    out.append(('a C1 row with one more miss (a falling cut): FAIL', close_known_v21(plant('f', seven + [c1(what='c4 0.00005 is the none value 0.00005 (rule 9: never a size); '
                'c4 0.00005 is below c3 0.00006'), h()], okv()), D, l0b)[0] is False))
    out.append(('a cut that is not the none value it names: FAIL', close_known_v21(plant('g', seven + [c1(what='c4 0.00006 is the none value 0.00005 (rule 9: never a size)'), h()],
                okv()), D, l0b)[0] is False))
    out.append(('a none value 0: FAIL', close_known_v21(plant('g2', seven + [c1(what='c4 0 is the none value 0 (rule 9: never a size)'), h()], okv()), D, l0b)[0] is False))
    out.append(('a HEALTH row with another fault (FIFTHS 1, RANGE 2): FAIL', close_known_v21(plant('h', seven + [c1(), h(1, ', RANGE 2')], okv()), D, l0b)[0] is False))
    out.append(('a HEALTH count that is not the C1 rows (FIFTHS 2): FAIL', close_known_v21(plant('i', seven + [c1(), h(2)], okv()), D, l0b)[0] is False))
    out.append(('a FIFTHS C2 row beside: FAIL', close_known_v21(plant('j', seven + [c1(), ['FIFTHS', 'C2', 'FIFTHS', 'E1.S09', 'ENA', 'EMPTY_GRADE where g2 holds sizes', '', 'FAULT'],
                h(2)], okv(7, 2, 1)), D, l0b)[0] is False))
    out.append(('STAMPS FAIL beside: FAIL', close_known_v21(plant('k', seven + [c1(), h()], okv().replace('STAMPS PASS (0', 'STAMPS FAIL (3')), D, l0b)[0] is False))
    out.append(('a verdict count that is not its rows (FIFTHS FAIL 2, 1 row): FAIL', close_known_v21(plant('l', seven + [c1(), h()], okv(7, 2, 1)), D, l0b)[0] is False))
    out.append(('the seal check rc 1: FAIL', close_known_v21(plant('m', seven + [c1(), h()], okv(), {'seal check': 1}), D, l0b)[0] is False))
    out.append(('a Traceback in the close log: FAIL', close_known_v21(plant('n', seven + [c1(), h()], okv(), extra='Traceback (most recent call last):\n'), D, l0b)[0] is False))
    out.append(('cut 17 alone (7 A2, no C1 row) is not cut 21: FAIL', close_known_v21(plant('o', seven, okv(7, 0, 0)), D, l0b)[0] is False))
    out.append(('fifths_window: w7_off 7, none 14, min_count_off 14, a metric with dots, w200_off 200, an unknown suffix None',
                fifths_window('E1.S09|w7_off') == ('E1', 'S09', 7) and fifths_window('E1.S09') == ('E1', 'S09', 14)
                and fifths_window('E1.S09|min_count_off') == ('E1', 'S09', 14) and fifths_window('E1.S09.in_force_at_settle_off|w30_off') == ('E1', 'S09.in_force_at_settle_off', 30)
                and fifths_window('A2.S03|w200_off') == ('A2', 'S03', 200) and fifths_window('E1.S09|q1') is None and fifths_window('E1') is None))
    src_ = open(ME).read()
    out.append(('the hook: after cut 17, only when the close still failed, its note added', src_.count("k21, why21, n21 = close_known_" + "v21(") == 1
                and src_.index("k21, why21, n21 = close_known_" + "v21(") > src_.index("k17, why17 = fifths_a2_" + "only(")
                and src_.index("k21, why21, n21 = close_known_" + "v21(") < src_.index("    for x in lines + lines" + "c:\n")))
    shutil.rmtree(t, ignore_errors=True)
    return out


def add_carry(src, tday, carry):
    """cut 19: the carried members' files of the version in force src hard-linked into the test day: -> (files linked, missing [rel])"""
    n = 0; miss = []
    for P in carry:
        for rel in ('%s.tsv.gz' % P, 'parts/%s.manifest.tsv' % P, 'parts/%s.inputs.tsv' % P, 'parts/%s.coins.tsv' % P):
            s = os.path.join(src, rel); t = os.path.join(tday, rel)
            if os.path.isfile(L(s)) and not os.path.islink(L(s)):
                os.makedirs(L(os.path.dirname(t)), exist_ok=True); os.link(L(s), L(t)); n += 1
            elif not rel.endswith('.coins.tsv'):
                miss.append(rel)
    return n, miss


def add_reads_bt(a, only):
    """cut 19: None without --year-add; else whether an added member reads book_ticker_v2 by the year's reader map (the pack probe reads ETHUSDT's)"""
    if not getattr(a, 'year_add', False):
        return None
    rm = (getattr(a, 'year_ready', None) or (None, None))[1]
    if not rm:
        return True
    add = set(only.get('0') or [])
    return any(len(c) > 1 and c[0] in add and c[1] == 'book_ticker_v2' for c in (l.split('\t') for l in open(L(rm)) if not l.startswith('#')))


def add_verdict(lines, carry, D, n, frm):
    """cut 19: year_l0_v2.verdict's lines less 'MEMBER <P>: no END line in the pool log' of the carried members (their files, the manifest and
    the seal are still judged): -> (ok, lines)"""
    drop = set('MEMBER %s: no END line in the pool log' % P for P in carry)
    bad = [x for x in lines[1:] if x not in drop]
    ok = not bad
    return ok, ['VERDICT %s %s: %d expected members, %d carried from %s (their files), the others built in this pool; %s' % (
        D, 'PASS' if ok else 'FAIL', n, len(carry), frm, 'each built one rc 0, every file, the manifest and the seal exactly them' if ok else '%d faults' % len(bad))] + bad


def selftest_cut19():
    import tempfile as _tf
    t = _tf.mkdtemp(prefix='cut19_'); out = []
    src = os.path.join(t, 'v'); td = os.path.join(t, 'td'); os.makedirs(src + '/parts'); os.makedirs(td)
    for P in ('A1', 'C3'):
        open(src + '/%s.tsv.gz' % P, 'w').write(P); open(src + '/parts/%s.manifest.tsv' % P, 'w').write('m' + P); open(src + '/parts/%s.inputs.tsv' % P, 'w').write('i' + P)
    open(src + '/parts/C3.coins.tsv', 'w').write('cC3')
    n, miss = add_carry(src, td, ['A1', 'C3'])
    out.append(('add_carry: 7 files hard-linked (the same inode), no coins file of A1 is no fault', n == 7 and miss == []
                and os.stat(src + '/A1.tsv.gz').st_ino == os.stat(td + '/A1.tsv.gz').st_ino and os.path.isfile(td + '/parts/C3.coins.tsv')))
    td2 = os.path.join(t, 'td2'); os.makedirs(td2); os.remove(src + '/parts/C3.inputs.tsv')
    n2, miss2 = add_carry(src, td2, ['C3'])
    out.append(('add_carry: a missing inputs part is named', miss2 == ['parts/C3.inputs.tsv']))
    D = '20251010'
    ln = ['VERDICT %s FAIL: 3 expected members, 2 faults' % D, 'MEMBER A1: no END line in the pool log', 'MEMBER C3: no END line in the pool log']
    ok, l2 = add_verdict(ln, ['A1', 'C3'], D, 3, '/y/20251010_r1')
    out.append(('add_verdict: the carried members missing END lines only: PASS', ok and l2[0].startswith('VERDICT %s PASS' % D) and len(l2) == 1))
    ok3, l3 = add_verdict(ln + ['FILE parts/D3.manifest.tsv: missing'], ['A1', 'C3'], D, 3, '-')
    out.append(('add_verdict: a missing file stays a fault: FAIL', not ok3 and l3[1:] == ['FILE parts/D3.manifest.tsv: missing']))
    ok4, l4 = add_verdict(ln + ['MEMBER D3: rc 1'], ['A1', 'C3'], D, 3, '-')
    out.append(('add_verdict: a built member rc 1 stays a fault: FAIL', not ok4 and l4[1:] == ['MEMBER D3: rc 1']))
    ok5, l5 = add_verdict(ln + ['MEMBER D3: no END line in the pool log'], ['A1', 'C3'], D, 3, '-')
    out.append(('add_verdict: a built member with no END line stays a fault: FAIL', not ok5))
    rmf = os.path.join(t, 'RMAP.tsv'); open(rmf, 'w').write('# map\nD1\tbook_ticker_v2\t-1\t0\nD3\tbook_snapshot_25_v1\t-1\t0\nD5\tbook_ticker_v2\t-2\t0\n')
    class _A(object):
        pass
    a_ = _A(); a_.year_add = True; a_.year_ready = ('tool', rmf, 'make', 'engine'); a0 = _A()
    out.append(('add_reads_bt: D3 alone reads no book ticker (False); D3 and D1 (True); D5 (True); no --year-add (None)',
                add_reads_bt(a_, {'0': ['D3']}) is False and add_reads_bt(a_, {'0': ['D3', 'D1']}) is True and add_reads_bt(a_, {'0': ['D5']}) is True
                and add_reads_bt(a0, {'0': ['D3']}) is None))
    s = open(ME).read()
    out.append(('the hooks: the reuse field set after the plan STOP on reuse; the carry before the pool; the probe skipped; the ready list; the verdict; the note',
                s.count("x[4] = ','.join(a.year_add_" + "carry)") == 1 and s.index("x[4] = ','.join(a.year_add_" + "carry)") > s.index("if p['test'] != run.name or p['tag'] != run.tag or p['re" + "use']:")
                and s.index("n_, miss_ = add_" + "carry(") > s.index("run.say('TEST ROOT %s: BUILD_" + "PLAN %s'") and s.index("n_, miss_ = add_" + "carry(") < s.index("rc = run.sh('layer 0 " + "pool'")
                and s.count("rc = 0 if add_bt is False else run.sh('pack " + "probe'") == 1
                and s.count("ins = [x for x in only.get('0', []) if x in " + "ins]") == 1
                and s.count("ok, lines = add_" + "verdict(lines, a1.year_add_carry") == 1 and s.count("'ADDED_TO_' if getattr(a1, 'year_" + "add', False)") == 1))
    shutil.rmtree(t, ignore_errors=True)
    return out


RELEASE_NAME_RE = re.compile(r'^y[0-9]{11}$')                                           # cut 20: a year day's run name, y<job><yymmdd>


def release_paths(S_, D, name):
    """cut 20: what a PUBLISHED year day leaves that nothing reads again: the day check's cache of its test folder
    (<S>/work_DB2/drivers_<name>/judge_scratch/work_XDAY/cache) and the members' packs-link folders (<S>/work_DB2/<D>_<name>/links_*).
    Never the published files, the test day, the pickles or raw data; a link is never followed.
    -> the existing paths; [] for a name that is not this day's y<job><yymmdd>"""
    if not RELEASE_NAME_RE.match(name or '') or not re.match(r'^[0-9]{8}$', D or '') or name[-6:] != D[2:]:
        return []
    out = []
    c = '%s/work_DB2/drivers_%s/judge_scratch/work_XDAY/cache' % (S_, name)
    if os.path.isdir(L(c)) and not any(os.path.islink(L(x)) for x in (c, os.path.dirname(c), os.path.dirname(os.path.dirname(c)))):
        out.append(c)
    w = '%s/work_DB2/%s_%s' % (S_, D, name)
    if os.path.isdir(L(w)) and not os.path.islink(L(w)):
        out += ['%s/%s' % (w, f) for f in sorted(os.listdir(L(w))) if f.startswith('links_') and os.path.isdir(L(w + '/' + f)) and not os.path.islink(L(w + '/' + f))]
    return out


def release_day(say, S_, D, name):
    """cut 20 (b): removes release_paths(S_, D, name), first counting the bytes of the files held only there (one link); a failure is said,
    never a stop. -> (folders removed, bytes held only there)"""
    n, b = 0, 0
    for p in release_paths(S_, D, name):
        try:
            for dp, dn, fn in os.walk(L(p)):
                for f in fn:
                    try:
                        st = os.lstat(os.path.join(dp, f))
                        b += st.st_size if st.st_nlink == 1 else 0
                    except OSError:
                        pass
            shutil.rmtree(L(p)); n += 1
        except OSError as e:
            say('RELEASE %s: %s not removed (%s): not a stop' % (D, p, e))
    return n, b


def release_sweep(say, S_, Y):
    """cut 20 (a): at the start of a year run, every day the year's record holds as PASS (YEAR_DAYS.tsv, its test_day
    <S>/work_DB2/drivers_<name>/r2_l0b/<D>) gets release_day(); a FAIL row's folders stay for a look. -> (PASS rows, folders, bytes)"""
    p = L(Y + '/YEAR_DAYS.tsv')
    if not os.path.isfile(p):
        return 0, 0, 0
    rx = re.compile('^' + re.escape(S_) + r'/work_DB2/drivers_(y[0-9]{11})/r2_l0b/([0-9]{8})$')
    k, n, b = 0, 0, 0
    for r in [l.rstrip('\n').split('\t') for l in open(p) if l[:1].isdigit()]:
        m = rx.match(r[7]) if len(r) > 8 and r[3] == 'PASS' else None
        if m and m.group(2) == r[1]:
            k += 1; n_, b_ = release_day(say, S_, r[1], m.group(1)); n += n_; b += b_
    return k, n, b


def selftest_cut20():
    import tempfile as _tf
    t = _tf.mkdtemp(prefix='cut20_'); out = []; said = []
    S_ = os.path.join(t, 'S'); Y = os.path.join(t, 'Y'); W = S_ + '/work_DB2'
    def mk(p, b=b'x'):
        os.makedirs(os.path.dirname(p), exist_ok=True); open(p, 'wb').write(b)
    for D, j in (('20251021', 'y12345251021'), ('20251022', 'y12345251022')):
        mk('%s/drivers_%s/r2_l0b/%s/A1.tsv.gz' % (W, j, D), b'A1' * 10)
        mk('%s/drivers_%s/judge_scratch/work_XDAY/cache/%s/x.pkl' % (W, j, D), b'c' * 100)
        mk('%s/%s_%s/links_A1_12345_r2/trades_v1/BTC/p.npz' % (W, D, j), b'p' * 200)
        mk('%s/%s_%s/pickles/lvfill/K/%s.pkl.gz' % (W, D, j, D), b'f' * 50)
    mk(t + '/packs/q.npz', b'q' * 70); os.makedirs('%s/20251021_y12345251021/links_C1_12345_r2' % W)
    os.link(t + '/packs/q.npz', '%s/20251021_y12345251021/links_C1_12345_r2/q.npz' % W)
    os.makedirs(Y + '/l0b/20251021_r1'); os.link('%s/drivers_y12345251021/r2_l0b/20251021/A1.tsv.gz' % W, Y + '/l0b/20251021_r1/A1.tsv.gz')
    mk(t + '/outside/keep.pkl', b'o' * 30); os.makedirs('%s/drivers_y12345251023/judge_scratch/work_XDAY' % W)
    os.symlink(t + '/outside', '%s/drivers_y12345251023/judge_scratch/work_XDAY/cache' % W)
    hdr = '# YEAR_DAYS\nutc\tday\ttag\tverdict\tseal_sha16\tfiles\tbytes\ttest_day\tjob\tnote\n'
    rows = [('20251021', 'PASS', 'y12345251021'), ('20251022', 'FAIL', 'y12345251022'), ('20251023', 'PASS', 'y12345251023')]
    open(Y + '/YEAR_DAYS.tsv', 'w').write(hdr + ''.join('2026-10-15T00:00:00Z\t%s\tr1\t%s\t-\t-\t-\t%s/drivers_%s/r2_l0b/%s\t12345\t-\n' % (D, v, W, j, D) for D, v, j in rows))
    pths = release_paths(S_, '20251021', 'y12345251021')
    out.append(('release_paths: the cache and the two links_ folders of the day, nothing else (no pickles, no test day)',
                [os.path.relpath(p, W) for p in pths] == ['drivers_y12345251021/judge_scratch/work_XDAY/cache', '20251021_y12345251021/links_A1_12345_r2',
                                                          '20251021_y12345251021/links_C1_12345_r2']))
    out.append(('release_paths: a name that is not the day y<job><yymmdd> gives nothing', release_paths(S_, '20251021', 'y12345251022') == []
                and release_paths(S_, '20251021', 'y123') == [] and release_paths(S_, '20251021', 'x12345251021') == [] and release_paths(S_, '2025102', 'y12345251021') == []))
    out.append(('release_paths: a cache that is a link is never followed', release_paths(S_, '20251023', 'y12345251023') == []))
    k, n, b = release_sweep(said.append, S_, Y)
    out.append(('release_sweep: 2 PASS rows, 3 folders removed, 300 bytes held only there (the hard-linked pack not counted)', (k, n, b) == (2, 3, 300)))
    out.append(('release_sweep: the published file, the test day, the pickles, the pack and the linked outside file stay; the FAIL day untouched',
                os.path.isfile(Y + '/l0b/20251021_r1/A1.tsv.gz') and os.path.isfile('%s/drivers_y12345251021/r2_l0b/20251021/A1.tsv.gz' % W)
                and os.path.isfile('%s/20251021_y12345251021/pickles/lvfill/K/20251021.pkl.gz' % W) and os.path.isfile(t + '/packs/q.npz')
                and os.path.isfile(t + '/outside/keep.pkl') and not os.path.exists('%s/drivers_y12345251021/judge_scratch/work_XDAY/cache' % W)
                and not os.path.exists('%s/20251021_y12345251021/links_A1_12345_r2' % W)
                and os.path.isfile('%s/drivers_y12345251022/judge_scratch/work_XDAY/cache/20251022/x.pkl' % W)
                and os.path.isfile('%s/20251022_y12345251022/links_A1_12345_r2/trades_v1/BTC/p.npz' % W)))
    out.append(('release_day: a second time removes nothing and says nothing', release_day(said.append, S_, '20251021', 'y12345251021') == (0, 0) and said == []))
    s = open(ME).read()
    i_pub = s.index("run.say('PUBLI" + "SHED %s: %s/%s/%s_%s")
    i_roll = s.index("pack_roll(run, shift(" + "D, 1), a1.year_" + "env_d['VOLAT_PACKS']")
    i_rel = s.index("rn_, rb_ = release_" + "day(run.say, S, D, run.name)")
    i_fin = s.index("    finish(run, a1, 0)\n    return " + "0, row")
    i_sw = s.index("release_" + "sweep(rr.say, S, Y)")
    out.append(('the hooks: (b) after the published day pack roll, before its finish; (a) the sweep after FILL KEYS, before the first day',
                s.count("release_" + "day(run.say, S, D, run.name)") == 1 and i_pub < i_roll < i_rel < i_fin and s.count("release_" + "sweep(rr.say, S, Y)") == 1
                and s.index("rr.say('FILL " + "KEYS:") < i_sw < s.index("rr.say('DAY %s " + "START")))
    shutil.rmtree(t, ignore_errors=True)
    return out


FILLKEY_RE = re.compile(r'^[A-Z][A-Z0-9]*_[0-9a-f]{16}$')                                # cut 16


def fill_keys_read(path):
    """cut 16: the PREP_LVF families' window folders of the year, one <P>_<key16> a line (a second column allowed, '#' comments)"""
    ks = [l.split('\t')[0].strip() for l in open(L(path)) if l.strip() and not l.startswith('#')]
    bad = [k for k in ks if not FILLKEY_RE.match(k)]
    if bad or not ks or len(set(ks)) != len(ks):
        raise SystemExit('STOP: --year-fill-keys %s: %s' % (path, 'no key' if not ks else ('not <P>_<key16>: ' + ','.join(bad)) if bad else 'a key twice'))
    return ks


def fill_keys_init(Y, ks):
    """cut 16 (a): Y/fill/<P>_<key> for every family (prep_db2_lvfill stops when it is not a folder): -> (made, already there)"""
    made = []
    for k in ks:
        p = os.path.join(Y, 'fill', k)
        if not os.path.isdir(L(p)):
            os.makedirs(L(p)); made.append(k)
    return made, len(ks) - len(made)


def fill_promote(Y, src, D, ks):
    """cut 16 (b): after D is published, D's fill of every family (src/<k>/<D>.pkl.gz) into Y/fill/<k>/<D>.pkl.gz by a hard link (never over a
    file), its KEY.txt beside once (copied, never over): -> (linked, already there, missing)"""
    linked, there, missing = [], [], []
    for k in ks:
        f = os.path.join(src, k, D + '.pkl.gz'); t = os.path.join(Y, 'fill', k, D + '.pkl.gz')
        if os.path.lexists(L(t)):
            there.append(k)
        elif os.path.isfile(L(f)) and not os.path.islink(L(f)):
            os.makedirs(L(os.path.dirname(t)), exist_ok=True); os.link(L(f), L(t)); linked.append(k)
        else:
            missing.append(k)
        kt = os.path.join(src, k, 'KEY.txt'); kd = os.path.join(Y, 'fill', k, 'KEY.txt')
        if os.path.isfile(L(kt)) and os.path.isdir(L(os.path.dirname(kd))) and not os.path.lexists(L(kd)):
            shutil.copy2(L(kt), L(kd))
    return linked, there, missing


def prep_last(a1, D):
    """cut 15: the last day the preparation may reach: --year-prep-to when set and not before --to, else --to"""
    last = getattr(a1, 'year_last', D) or D; pt = getattr(a1, 'year_prep_to', None)
    return pt if (pt and pt > last) else last


def keep_to(a1, D):
    """cut 13 (c): the last day whose raw the day's roll keeps: min(D + depth, the last day), None without the preparation"""
    if not getattr(a1, 'year_ahead', False):
        return None
    k = min(shift(D, max(1, int(getattr(a1, 'year_ahead_depth', 3) or 1))), prep_last(a1, D))                    # cut 15: past --to up to --year-prep-to
    return k if k > D else None


def onboard_dates(ros):
    """cut 13 (e): {binance symbol: (coin, YYYYMMDD)} from the onboard_date of every ROSTER_*.csv of the year's rosters (one date a symbol)"""
    import csv as _csv
    out = {}
    for f in sorted(glob.glob(L(ros) + '/ROSTER_*.csv')):
        for r_ in _csv.DictReader(l for l in open(f) if not l.startswith('#')):
            sy = r_.get('binance_symbol') or r_['coin'] + 'USDT'; ob = (r_.get('onboard_date') or '').strip().replace('-', '')
            if not (len(ob) == 8 and ob.isdigit()) or (sy in out and out[sy][1] != ob):
                raise SystemExit('STOP: --year: %s: %s has no onboard date, or two' % (f, sy))
            out[sy] = (r_['coin'], ob)
    return out


def coins_line(ros, D, obs, first):
    """cut 13 (e): -> ('COINS <D>: ...' line, the YEAR_DAYS note part): the week's coins, those not trading yet, the new ones (under 14 days, inside the year)"""
    import csv as _csv
    x = datetime.date(int(D[:4]), int(D[4:6]), int(D[6:])); wk = (x - datetime.timedelta(days=x.weekday())).strftime('%Y%m%d')
    sy = [r_.get('binance_symbol') or r_['coin'] + 'USDT' for r_ in _csv.DictReader(l for l in open(L(ros) + '/ROSTER_%s.csv' % wk) if not l.startswith('#'))]
    notyet = [s_ for s_ in sy if obs[s_][1] > D]
    new = [s_ for s_ in sy if first < obs[s_][1] <= D < shift(obs[s_][1], 14)]
    line = 'COINS %s: the week of %s lists %d; not trading yet (no raw, no packs): %s; new (under 14 days of trading): %s' % (
        D, wk, len(sy), ', '.join('%s from %s' % (s_, obs[s_][1]) for s_ in notyet) or 'none', ', '.join('%s since %s' % (s_, obs[s_][1]) for s_ in new) or 'none')
    note = '+'.join(['NOT_YET_' + obs[s_][0] for s_ in notyet] + ['NEW_COIN_' + obs[s_][0] for s_ in new])
    return line, note


def aside_before_onboard(K, KF, obs, first, dest, receipt):
    """cut 13 (e), NEW COIN: every marker, pack or link of a coin on a day before its onboard date MOVED (never deleted) to dest, its path under
    the year root kept, a row of the receipt each: a marker (K/DONE or KF/DONE) holding a row of such a coin-day moves whole (the year packer
    makes its reader-day again without the coin); a KF/DONE link to a moved or absent EDITION marker (<reader>_<day>_v<k>: never made again;
    ARCH's 12199 moved 3); a link to a moved BASE marker stays (the year packer remakes the marker at that path, the link resolves again); every <sub>/<coin>/<day>* of K and KF (not through a link)
    -> [(kind, from, to, bytes)]. Only coins whose onboard date is after the year's first day."""
    late = dict((s_, ob) for s_, (c_, ob) in obs.items() if ob > first)
    rows = []
    if not late:
        return rows
    rx = re.compile(r'^(.+)_(\d{8})(_v\d+|_fill)?$'); top = os.path.dirname(K.rstrip('/'))
    def early(p, d):
        for l in open(p):
            x = l.rstrip('\n').split('\t')
            if len(x) >= 3 and not l.startswith('#') and x[0] != 'coin' and x[2] != 'IN_V1_MARKER' and x[1] in late and late[x[1]] > d:
                return True
        return False
    todo, goneK = [], set()
    for root in (K, KF):
        dn = L(root.rstrip('/') + '/DONE')
        for e in sorted(os.scandir(dn), key=lambda e: e.name) if os.path.isdir(dn) else []:
            m = rx.match(e.name)
            if m and e.is_file(follow_symlinks=False) and early(e.path, m.group(2)):
                todo.append(('marker', root.rstrip('/') + '/DONE/' + e.name))
                if root == K:
                    goneK.add(e.name)
    dk = L(KF.rstrip('/') + '/DONE')
    for e in sorted(os.scandir(dk), key=lambda e: e.name) if os.path.isdir(dk) else []:
        if e.is_symlink():
            t_ = os.readlink(e.path)
            m_ = rx.match(os.path.basename(t_))
            if (os.path.dirname(t_).rstrip('/') == K.rstrip('/') + '/DONE' and m_ and (m_.group(3) or '').startswith('_v')
                    and (os.path.basename(t_) in goneK or not os.path.lexists(L(t_)))):  # an edition marker moved or gone: never made again
                todo.append(('link', KF.rstrip('/') + '/DONE/' + e.name))
    for root in (K, KF):
        for sub in sorted(os.scandir(L(root)), key=lambda e: e.name):
            if sub.name == 'DONE' or not sub.is_dir(follow_symlinks=False):
                continue
            for s_, ob in sorted(late.items()):
                cd = os.path.join(sub.path, s_[:-4])
                if os.path.isdir(cd) and not os.path.islink(cd):
                    for e in sorted(os.scandir(cd), key=lambda e: e.name):
                        if re.match(r'^\d{8}', e.name) and e.name[:8] < ob:
                            todo.append(('link' if e.is_symlink() else 'pack', root.rstrip('/') + '/' + sub.name + '/' + s_[:-4] + '/' + e.name))
    for kind, p_ in todo:
        q_ = dest.rstrip('/') + '/' + os.path.relpath(p_, top)
        if os.path.lexists(L(q_)):
            raise SystemExit('STOP: --year: the aside %s is there already' % q_)
        try:
            b_ = os.lstat(L(p_)).st_size; os.makedirs(L(os.path.dirname(q_)), exist_ok=True); os.rename(L(p_), L(q_)); rows.append((kind, p_, q_, b_))
        except FileNotFoundError:                                                        # moved by another hand meanwhile (ARCH's aside job): named, never a crash
            rows.append(('gone', p_, '-', 0))
    with open(L(receipt), 'x') as f:
        f.write('# ASIDE BEFORE ONBOARD (run_day_v29 cut 13, NEW COIN): every marker, pack or link of a coin on a day before its onboard date, moved (never deleted)\nkind\tfrom\tto\tbytes\n'
                + ''.join('%s\t%s\t%s\t%d\n' % r_ for r_ in rows))
    return rows


def newest_rows(home):
    """cut 5: the newest row of each producer of the home's register, as dicts"""
    rows = [l.rstrip('\n').split('\t') for l in open(L(home + '/value_audit/registers/PRODUCER_EDITIONS.tsv')) if l.strip() and not l.startswith('#')]
    h = rows[0]; out = {}
    for r_ in rows[1:]:
        out[r_[h.index('producer')]] = dict(zip(h, r_))
    return [out[k] for k in sorted(out)]


def past_d_readers(rmap):
    """v46 (CUT 46): the producers of the reader map with a row reading past D (last_back > 0, any status)"""
    out = set()
    for l_ in open(L(rmap)):
        if not l_.strip() or l_.startswith('#'):
            continue
        f_ = l_.rstrip('\n').split('\t')
        if f_[0] == 'producer' or len(f_) < 4:
            continue
        try:
            if int(f_[3]) > 0:
                out.add(f_[0])
        except ValueError:
            raise SystemExit('STOP CUT 46: the reader map %s has a last_back that is not a number: %r' % (rmap, f_[3]))
    return out


def no_past_d(ins, rmap):
    """v46 (CUT 46): (the producers READY prepares, the producers left out because they read past D), each in the order given"""
    past = past_d_readers(rmap)
    return [x for x in ins if x not in past], [x for x in ins if x in past]


def selftest_cut46():
    """v46: no READY item of D+1: the producers reading past D are left out"""
    t = tempfile.mkdtemp(prefix='cut46_'); m = os.path.join(t, 'MAP.tsv')
    open(m, 'w').write('# map\nproducer\treader\tfirst_back\tlast_back\tcode_file\n'
                       'A1\tliquidations_v6\t-2\t0\tx\nTRUTH_MINUTE\tbook_ticker_v2\t-2\t1\tx\nTRUTH_MINUTE\tfire_list_v1\t-1\t0\tx\n'
                       'TRUTH_PATH\tquotes_v2\t-1\t1\tx\nB1\ttrades_v1\t-16\t0\tx\n')
    out = [('a producer with one row past D is left out, the rest kept in order',
            no_past_d(['A1', 'TRUTH_MINUTE', 'B1', 'TRUTH_PATH'], m) == (['A1', 'B1'], ['TRUTH_MINUTE', 'TRUTH_PATH']))]
    open(m, 'a').write('C1\tx\t0\tlate\tx\n')
    try:
        past_d_readers(m); bad = False
    except SystemExit:
        bad = True
    out.append(('a last_back that is not a number STOPS', bad))
    real = os.environ['L0_FX'] + '/testbed/value_audit/registers/L0B_READER_MAP_V4.tsv'
    if os.path.isfile(real) and sha16(real) == '199a139706ce2e75':
        out.append(('on L0B_READER_MAP_V4 199a1397 exactly TRUTH_GRADE, TRUTH_MINUTE, TRUTH_NET, TRUTH_PATH read past D',
                    sorted(past_d_readers(real)) == ['TRUTH_GRADE', 'TRUTH_MINUTE', 'TRUTH_NET', 'TRUTH_PATH']))
    src = open(ME).read()
    out.append(('both READY lists (step 0b and AHEAD) pass through no_past_d', src.count('ins, past_ = no_past_' + 'd(ins, rmap)') == 2))
    return out


PACKROLL_PIN = '8584c81d33088ef4'                                                         # cut 14: pack_roll_year_v1.py


def packroll_path():
    """cut 14: the pack roll tool, team/LAYERS/scripts/year_v1/pack_roll_year_v1.py"""
    return os.path.normpath(os.path.join(os.path.dirname(ME), '..', 'year_v1', 'pack_roll_year_v1.py'))


def pack_roll(runner, F, K, KF, rmap, Y, keep_min, py, out):
    """cut 14: the pack roll for the next day F (non-fatal) -> its rc"""
    args = [py, '-B', packroll_path(), 'roll', '--next', F, '--k', K, '--kf', KF, '--reader-map', rmap, '--pk', PKY, '--receipts', Y + '/pack_roll',
            '--keep-min', str(int(keep_min or 0))]
    r = runner.sh('pack roll', args, {}, None, out)
    runner.say(last_line(out, 'PACKROLL') or last_line(out, 'STOP') or 'PACKROLL: no line (%s)' % out)
    if r:
        runner.say('PACKROLL FAIL rc %d for F %s: not a stop; the next roll tries again (%s)' % (r, F, out))
    return r


def rawroll_path():
    """cut 4: the raw roll tool, in the folder raw_v1 beside this file's folder (team/LAYERS/scripts)"""
    return os.path.normpath(os.path.join(os.path.dirname(ME), '..', 'raw_v2', 'raw_roll_year_v6.py'))   # v45           # cut 31 (cut 13: v4)


AHEAD = {}                                                                               # cut 9: the next day's preparation, {D: thread}


def ahead_dir(a1, Dn):
    """cut 9: the folder of the next day's preparation, beside the day folders of the run"""
    return os.path.dirname(a1.out) + '/' + Dn + '_ahead'


def ahead_plan(D, K, last, have):
    """cut 12: the days to start preparing at day D: D+1 .. D+K, not past the last day, not already started (in have) -> [(Dk, the day before Dk)]"""
    out = []
    for k in range(1, max(1, int(K or 1)) + 1):
        Dk = shift(D, k)
        if Dk <= last and Dk not in have:
            out.append((Dk, shift(Dk, -1)))
    return out


def ready_workers(a1):
    """cut 12: year_ready's --workers (--year-ready-workers, default 12)"""
    return str(max(1, int(getattr(a1, 'year_ready_workers', 12) or 12)))


def ahead_prep(a1, Dn, prev=None):
    """cut 9 (LAYERS, 14 Oct 2026; ARCH_DATAFLOW_V1 section 3; the owner 16:21 and 16:31 Berlin: the next day prepared and copied while a day
    builds, in the command): (1) the raw window of Dn copied from the Tardis store into the year's raw root (raw_roll_year_v3's own window,
    names and copy, without its leave step: the roll of Dn does that), (2) the ready items of Dn (the same year_ready call as step (0b)) into
    <run>/<Dn>_ahead/ready. Never fails the run: Dn's own steps (0) and (0b) still run and check everything, finding the work done."""
    od = ahead_dir(a1, Dn); os.makedirs(L(od), exist_ok=True); lg = open(L(od + '/AHEAD.log'), 'a'); t0 = time.time()
    def say(x):
        lg.write('[%s] %s\n' % (utc(), x)); lg.flush()
    try:
        tar, ros, first = a1.year_roll; root = os.path.dirname(a1.year_env_d['VOLAT_STORE'])
        import importlib.util as _iu
        sp = _iu.spec_from_file_location('raw_roll_ahead', L(rawroll_path())); RRm = _iu.module_from_spec(sp); sp.loader.exec_module(RRm)
        win = RRm.windows(); gs = RRm.groups(Dn, win); syms = RRm.symbols(Dn, ros, gs); want = RRm.names(gs, syms, [0])
        n = nb = 0
        for v, nm, g, kind in want:
            try:
                st = os.stat(L(os.path.join(tar, v, nm)))
            except FileNotFoundError:
                continue
            c = RRm.copy_locked(L(os.path.join(tar, v, nm)), L(os.path.join(root, v, nm)), st, L(root)); n += c; nb += c * st.st_size   # cut 13 (b)
        say('AHEAD %s RAW: %d copied (%.2f GB) in %.0f s' % (Dn, n, nb / 1e9, time.time() - t0))
        if prev is not None:                                                             # cut 12: one ready make at a time, in day order
            tw = time.time(); prev.join()
            say('AHEAD %s READY waited %.0f s for the preparation of %s' % (Dn, time.time() - tw, shift(Dn, -1)))
        if getattr(a1, 'year_ready', None):
            tool, rmap, mode, kinds = a1.year_ready; code0 = (a1.l0_home or L0H) + '/value_audit/code'
            pf = od + '/READY_PRODUCERS.txt'
            ins = [r_['producer'] for r_ in newest_rows(a1.l0_home or L0H) if r_.get('status', 'IN') == 'IN']
            ins, past_ = no_past_d(ins, rmap)                                            # v46 (CUT 46): nothing of D+1
            open(L(pf), 'w').write('# the producers of %s (the home\'s IN members less those reading past D: %s), for year_ready (cut 9, ahead)\n' % (Dn, ' '.join(past_) or 'none') + ''.join(x + '\n' for x in ins))
            args = [sys.executable, '-B', tool, mode, '--day', Dn, '--producers', pf, '--reader-map', rmap, '--for', year_for(a1, ros),
                    '--k', a1.year_env_d['VOLAT_PACKS'], '--kf', a1.year_env_d['DB2_PACKS_ROOT'], '--tardis', tar + '/binance-futures', '--ext', S + '/extcheck',
                    '--first-day', first, '--day-build', code0 + '/day_build_v58.py', '--pk', PKY, '--fire-reader', code0 + '/prod_reader_fire_list_v1.py',
                    '--fill', code0 + '/build_trades_packs_v2.py', '--workers', ready_workers(a1), '--out', od + '/ready', '--fire-kinds', kinds]
            t1 = time.time(); rc = subprocess.call([L(x) if x.startswith('/') else x for x in args], stdout=lg, stderr=subprocess.STDOUT)
            say('AHEAD %s READY rc %d in %.0f s' % (Dn, rc, time.time() - t1))
    except BaseException as e:                                                           # never fails the run: Dn's own steps check all
        say('AHEAD %s: %s: %s (Dn\'s own steps will do it)' % (Dn, type(e).__name__, e))
    say('AHEAD %s END in %.0f s' % (Dn, time.time() - t0)); lg.close()


def first_day_members(a, D, only, expect, yroll):
    """cut 10 (LAYERS, 14 Oct 2026; the owner 16:41 Berlin: 'this is an edge case, we should have a first day feature to handle it so it does not
    impact the rest of the days'): on the year's first day (--first-day) the members named in --year-first-skip (one a line, '#' comments: the
    members that STOP without a part of the day before, e.g. COIN_C2 reads A1, E2 and C13 of D-1; job 12161) are not run and not expected;
    -> (only, expect, skipped). Every other day: (only, expect, []) unchanged."""
    f = getattr(a, 'year_first_skip', None)
    if not (f and yroll and yroll[2] == D):
        return only, expect, []
    skip = [x.split('#')[0].strip() for x in open(L(f)) if x.split('#')[0].strip()]
    ins = (only.get('0') if only.get('0') not in (None, ['IN']) else [r_['producer'] for r_ in newest_rows(a.l0_home or L0H) if r_.get('status', 'IN') == 'IN'])
    gone = [x for x in skip if x in ins or (expect and x in expect)]
    o = dict(only); o['0'] = [x for x in ins if x not in skip]
    return o, ([x for x in expect if x not in skip] if expect is not None else None), gone


def year_day(a1, D, only, expect, Y, YL):
    """edition 7 (Y): one year day, steps (2) to (8) of the year mode; -> (rc, its YEAR_DAYS row)"""
    py = sys.executable
    run = Run(a1); run.l0h = a1.l0_home or L0H; run.l05h = a1.l05_home or L05H; run.name = a1.name
    l0 = a1.year_l0b; run.store = 'raw'; run.sroot = a1.year_env_d['VOLAT_STORE']                # cut 2: the year's raw store
    run.tag = a1.tag; run.year_env = dict({'DB2_L0B': Y + '/' + l0, 'DB2_L0B_OLD': Y + '/' + l0 + '_old', 'VOLAT_L0B': Y + '/' + l0}, **a1.year_env_d)
    if getattr(a1, 'year_for', None):                                                    # cut 8: the members read the year's fires by VOLAT_FOR
        run.year_env['VOLAT_FOR'] = a1.year_for
    tday = S + '/work_DB2/drivers_%s/r2_l0b/%s' % (run.name, D)
    if D in AHEAD:                                                                       # cut 9: the preparation of D made while D-1 built
        t_ = time.time(); AHEAD.pop(D).join(); a1.ahead_wait = time.time() - t_
    row = dict(utc=utc(), day=D, tag=a1.tag, verdict='FAIL', seal_sha16='-', files='-', bytes='-', test_day=tday, job=a1.job,
               note=('FIRST_DAY_SKIP_' + '_'.join(getattr(a1, 'first_skip', []) or [])) if getattr(a1, 'first_skip', None) else '-')   # cut 10
    if getattr(a1, 'year_obs', None):                                                    # cut 13 (e): NEW COIN
        cl, cn = coins_line(a1.year_roll[1], D, a1.year_obs, a1.year_roll[2])
        row['note'] = '+'.join(x for x in (row['note'], cn) if x and x != '-') or '-'
    keep_note = row['note']                                                              # cut 13: the day's own notes beside the close's
    if getattr(a1, 'year_roll', None):                                                   # cut 4: step (0), the year's rolling raw window
        os.makedirs(L(a1.out)); run.log = a1.out + '/RUN.log'
        tar, ros, first = a1.year_roll; root = os.path.dirname(a1.year_env_d['VOLAT_STORE'])
        kt = keep_to(a1, D)                                                              # cut 13 (c): the days ahead keep their raw
        for step, args in (('raw roll', ['roll', D, '--tardis', tar] + (['--keep-to', kt] if kt else [])), ('raw check', ['check', D] + (['--gaps', a1.year_gaps] if getattr(a1, 'year_gaps', None) else []))):
            o = a1.out + '/RAW_%s.txt' % step.split()[1].upper()
            r = run.sh(step, [py, '-B', rawroll_path()] + args + ['--root', root, '--rosters', ros, '--first-day', first], {}, None, o)
            run.say(last_line(o, 'RAW') or last_line(o, 'STOP'))
            if r:
                run.say('STOP: the %s of %s (rc %d, %s): nothing built' % (step, D, r, o)); row.update(note='RAW', utc=utc()); YL.record(L(Y), row)
                return 6, row
    if getattr(a1, 'year_ready', None):                                                  # cut 5: step (0b), ARCH's ready items of D
        tool, rmap, mode, kinds = a1.year_ready; tar, ros, first = a1.year_roll; code0 = (a1.l0_home or L0H) + '/value_audit/code'
        pf = a1.out + '/READY_PRODUCERS.txt'
        ins = [r_['producer'] for r_ in newest_rows(a1.l0_home or L0H) if r_.get('status', 'IN') == 'IN']
        if getattr(a1, 'year_add', False):                                               # cut 19: the ready items of the added members only
            ins = [x for x in only.get('0', []) if x in ins]
        ins, past_ = no_past_d(ins, rmap)                                                # v46 (CUT 46): nothing of D+1
        run.say('READY %s: %d producers prepared; NOT prepared, they read past D (the owner 11:40 Berlin): %s' % (D, len(ins), ' '.join(past_) or 'none'))
        with open(L(pf), 'x') as f:
            f.write('# the producers of %s (the home\'s IN members less those reading past D: %s), for year_ready_v1\n' % (D, ' '.join(past_) or 'none') + ''.join(x + '\n' for x in ins))
        args = [py, '-B', tool, mode, '--day', D, '--producers', pf, '--reader-map', rmap, '--for', year_for(a1, ros),
                '--k', a1.year_env_d['VOLAT_PACKS'], '--kf', a1.year_env_d['DB2_PACKS_ROOT'], '--tardis', tar + '/binance-futures', '--ext', S + '/extcheck',
                '--first-day', first, '--day-build', code0 + '/day_build_v58.py', '--pk', PKY, '--fire-reader', code0 + '/prod_reader_fire_list_v1.py',
                '--fill', code0 + '/build_trades_packs_v2.py', '--workers', ready_workers(a1), '--out', a1.out + '/ready', '--fire-kinds', kinds]
        o = a1.out + '/READY.txt'
        r = run.sh('ready ' + mode, args, {}, None, o)
        run.say(last_line(o, 'READY') or 'READY: no line (%s)' % o)
        if r:
            run.say('STOP: the ready items of %s (%s rc %d, %s): nothing built' % (D, mode, r, o)); row.update(note='READY', utc=utc()); YL.record(L(Y), row)
            return 6, row
    cross_join(run, a1, D, Y)                                                            # cut 22; cut 26: after D's raw roll, raw check and ready, which run beside D's early part
    src, homes = preflight(run, a1, D, ['0'], only, py)
    os.makedirs(L(a1.out), exist_ok=bool(getattr(a1, 'year_roll', None))); run.log = a1.out + '/RUN.log'; run.src = dict(src); run.layers = ['0']; run.only = only
    if getattr(a1, 'year_add', False):                                                   # cut 19: the members carried from the version in force
        old_ = YL.published(L(Y), D, a1.year_l0b); add_ = list(only.get('0') or [])
        if not old_ or not add_ or 'IN' in add_:
            run.say('STOP: --year-add: %s' % ('%s has no version in force' % D if not old_ else 'name the members to add (--only 0=...)')); row.update(note='ADD', utc=utc()); return 6, row
        a1.year_add_from = old_
        a1.year_add_carry = sorted(f[:-7] for f in os.listdir(L(old_)) if f.endswith('.tsv.gz') and os.path.isfile(L(old_ + '/' + f)) and f[:-7] not in add_)
        run.say('ADD %s: %d members built here (%s); %d carried from %s as they are (hard links, never rebuilt): %s' % (
            D, len(add_), ','.join(add_), len(a1.year_add_carry), old_, ','.join(a1.year_add_carry)))
    run.homes = [(h, listing(h)) for h in homes]
    run.say('YEAR DAY %s: layer 0 by the TEST path %s, version tag %s, the members\' root %s/%s, the year\'s store and packs %s%s' % (
        D, run.name, a1.tag, Y, l0, ', '.join('%s=%s' % kv for kv in sorted(a1.year_env_d.items())), '; TRACED (ARCH (3))' if a1.trace else ''))

    def fail(rc, why):
        run.say('STOP: %s' % why); row['verdict'] = 'FAIL'; row['utc'] = utc(); YL.record(L(Y), row); finish(run, a1, rc)
        return rc, row
    if getattr(a1, 'year_ahead', False) and getattr(a1, 'year_roll', None):           # cut 9: prepare D+1 while D builds; cut 12: up to D+K, chained
        import threading as _thn
        for Dn, Dp in ahead_plan(D, getattr(a1, 'year_ahead_depth', 3), prep_last(a1, D), AHEAD):                 # cut 15
            pv = AHEAD.get(Dp)
            AHEAD[Dn] = _thn.Thread(target=ahead_prep, args=(a1, Dn, pv), name='ahead_' + Dn, daemon=True); AHEAD[Dn].start()
            run.say('AHEAD %s START: its raw window and ready items made beside the build of %s (%s)%s' % (
                Dn, D, ahead_dir(a1, Dn), (', its ready make after %s\'s preparation' % Dp) if pv is not None else ''))
    if getattr(a1, 'ahead_wait', None) is not None:
        run.say('AHEAD %s WAITED %.0f s for its preparation' % (D, a1.ahead_wait))
    for x_ in getattr(a1, 'cross_msgs', None) or []:                                     # cut 22
        run.say(x_)
    if getattr(a1, 'year_obs', None):
        run.say(cl)                                                                      # cut 13 (e)
    wx = cross_watch(run, a1, D, Y, py)                                                  # cut 22: the next day's early part beside D's last member
    try:
        rc = layer0_late(run, a1, D, py) if (getattr(a1, 'cross', None) or {}).get('ok') else layer0(run, a1, D, only, py)
    finally:
        cross_unwatch(run, wx)
    if rc:
        return fail(rc, 'layer 0 of %s (rc %d): nothing published' % (D, rc))
    exp = year_members(run, a1, expect)
    code0 = run.l0h + '/value_audit/code'
    ok, lines = YL.verdict(L(tday), D, exp, L(getattr(a1, 'cross_log', None) or a1.out + '/L0_POOL.log'))   # cut 22: both pools' lines
    if getattr(a1, 'year_add', False):                                                   # cut 19: a carried member has no END line in this pool
        ok, lines = add_verdict(lines, a1.year_add_carry, D, len(exp), a1.year_add_from)
    okc, linesc, note = YL.close_ok(L(S + '/work_DB2/%s_%s/JOB%d_CLOSE.log' % (D, run.name, a1.job)), D)
    if not okc:                                                                          # cut 17: the day check's FIFTHS A2 false fault
        k17, why17 = fifths_a2_only(S + '/work_DB2/%s_%s/JOB%d_CLOSE.log' % (D, run.name, a1.job), D)
        linesc = linesc + ['CLOSE %s %s (cut 17): %s' % (D, 'PASSED, its only faults the FIFTHS A2 false fault' if k17 else 'not the FIFTHS A2 false fault alone', why17)]
        if k17:
            okc = True; note = '+'.join(x for x in ('FIFTHS_A2_SETTINGS', note) if x and x != '-')
    if not okc:                                                                          # cut 21: the FIFTHS cut at the none value of a -none size
        k21, why21, n21 = close_known_v21(S + '/work_DB2/%s_%s/JOB%d_CLOSE.log' % (D, run.name, a1.job), D, run.year_env['DB2_L0B'])
        linesc = linesc + ['CLOSE %s %s (cut 21): %s' % (D, 'PASSED, its only faults known false faults of the day check' if k21 else 'not the known false faults alone', why21)]
        if k21:
            okc = True; note = '+'.join(x for x in (n21, note) if x and x != '-')
    if not okc:                                                                          # cut 30: a known fault row (KNOWN_FAULT_ROWS_V1)
        k30, why30, n30 = close_known_v30(S + '/work_DB2/%s_%s/JOB%d_CLOSE.log' % (D, run.name, a1.job), D, S + '/work_DB2/drivers_%s/r2_l0b' % run.name)
        linesc = linesc + ['CLOSE %s %s (cut 30): %s' % (D, 'PASSED, its only fault a known fault row' if k30 else 'not a known fault row alone', why30)]
        if k30:
            okc = True; note = '+'.join(x for x in (n30, note) if x and x != '-')
    if not okc:                                                                          # cut 48 (v48): HEALTH RANGE rows of HOLE coins only
        yr48 = getattr(a1, 'year_roll', None)
        k48, why48, n48 = close_hole_v48(S + '/work_DB2/%s_%s/JOB%d_CLOSE.log' % (D, run.name, a1.job), D, S + '/work_DB2/drivers_%s/r2_l0b' % run.name,
                                         yr48[0] if yr48 else '')
        linesc = linesc + ['CLOSE %s %s (cut 48): %s' % (D, 'PASSED, its only faults HEALTH RANGE rows of coins our feed did not record (HOLE)' if k48 else 'not HOLE coins alone', why48)]
        if k48:
            okc = True; note = '+'.join(x for x in (n48, note) if x and x != '-')
    for x in lines + linesc:
        run.say(x)
    if not (ok and okc):
        return fail(5, 'the verdict of %s (%s): nothing published' % (D, ' and '.join(w for w, v in (('its members and files', ok), ('its close', okc)) if not v)))
    row['note'] = '+'.join(x for x in (keep_note, note) if x and x != '-') or '-'           # cut 13: v28 replaced the day's own notes
    if a1.trace:
        allow = [Y, S + '/work_DB2/drivers_%s' % run.name, S + '/work_DB2/%s_%s' % (D, run.name), S + '/work_DB2/pool_%s_%d' % (run.name, a1.job), a1.out,
                 a1.year_env_d['VOLAT_PACKS'], a1.year_env_d['DB2_PACKS_ROOT']] + list(getattr(a1, 'year_allow_l', []))   # cut 2: the year's packs; cut 3
        r = run.sh('isolation', [py, '-B', os.path.dirname(ME) + '/year_isolation_v3.py', a1.out + '/audit_l0', '--allow', ','.join(allow),
                                 '--forbid', ','.join(roots_in_force()), '--known', R + '/hb/DB2.txt', '--members', ','.join(exp)], {}, None,
                   a1.out + '/ISOLATION.txt')
        run.say(last_line(a1.out + '/ISOLATION.txt', 'ISOLATION'))
        if r:
            return fail(5, 'the trace: the day read a root in force, wrote outside, or a member has no trace (ISOLATION.txt): nothing published')
    if run.sh('seal check of the test day', [py, '-B', code0 + '/l0b_seal_v1.py', 'check', D, '--root', S + '/work_DB2/drivers_%s/r2_l0b' % run.name],
              {}, code0, a1.out + '/SEAL_CHECK.txt'):
        return fail(5, 'the seal check of the test day (SEAL_CHECK.txt): nothing published')
    if getattr(a1, 'year_remake', False):                                                # cut 18: the re-make, compared before anything is published
        import year_remake_v1 as RM
        okr, linr, rowr = RM.compare(L(tday), L(Y), D, l0, [x for x in (getattr(a1, 'year_remake_lax', '') or '').split(',') if x])
        with open(L(a1.out + '/REMAKE_COMPARE.tsv'), 'x') as f:
            f.write('member\tstate\tlines_in_force\tlines_remake\tnote\n' + ''.join('\t'.join(str(c) for c in r_) + '\n' for r_ in rowr))
        for x in linr:
            run.say('REMAKE COMPARE %s: %s' % (D, x))
        if not okr:
            return fail(5, 'the re-make of %s differs from its version in force where it must not (REMAKE_COMPARE.tsv): nothing published' % D)
        if getattr(a1, 'year_remake_test', False):
            run.say('REMAKE TEST %s: compared and PASSED, not published (--year-remake-test)' % D); finish(run, a1, 0)
            row.update(verdict='TEST', utc=utc()); return 0, row
    try:
        if getattr(a1, 'year_remake', False):                                            # cut 18: the new version beside the old, the pointer in one rename
            v, n, b, old_ = RM.publish_remake(L(tday), L(Y), D, a1.tag, l0, YL)
            run.say('REMAKE %s: the pointer %s/%s/%s moved from %s to %s_%s; the old version stays as it was' % (D, Y, l0, D, old_, D, a1.tag))
            row['note'] = '+'.join(x for x in (row['note'], ('ADDED_TO_' if getattr(a1, 'year_add', False) else 'REMAKE_OF_') + os.path.basename(old_)) if x and x != '-')
        else:
            v, n, b = YL.publish(L(tday), L(Y), D, a1.tag, l0=l0)
    except YL.YearStop as e:
        return fail(5, 'publish: %s' % e)
    run.say('PUBLISHED %s: %s/%s/%s_%s, %d files, %d bytes (hard links, read-only), the pointer %s last' % (D, Y, l0, D, a1.tag, n, b, D))
    if run.sh('seal check in the year root', [py, '-B', code0 + '/l0b_seal_v1.py', 'check', D, '--root', Y + '/' + l0], {}, code0,
              a1.out + '/SEAL_CHECK_Y.txt'):
        return fail(5, 'the seal check of the published day (SEAL_CHECK_Y.txt)')
    row.update(verdict='PASS', seal_sha16=sha16(tday + '/SEAL_%s.tsv' % D), files=n, bytes=b, utc=utc())
    YL.record(L(Y), row)
    if getattr(a1, 'year_fill_keys_l', None):                                            # cut 16 (b): D's fill into the year's window
        lk, th, ms = fill_promote(Y, S + '/work_DB2/%s_%s/pickles/lvfill' % (D, run.name), D, a1.year_fill_keys_l)
        run.say('FILL PROMOTE %s: %d of %d families linked into %s/fill, %d there already, %d MISSING%s' % (
            D, len(lk), len(a1.year_fill_keys_l), Y, len(th), len(ms), (' (' + ','.join(ms) + ')') if ms else ''))
    if getattr(a1, 'year_pack_roll', False):                                             # cut 14 (b): after the published day, F = D+1
        pack_roll(run, shift(D, 1), a1.year_env_d['VOLAT_PACKS'], a1.year_env_d['DB2_PACKS_ROOT'], a1.year_ready[1], Y,
                  getattr(a1, 'year_pack_keep_min', 0), py, a1.out + '/PACK_ROLL.txt')
    rn_, rb_ = release_day(run.say, S, D, run.name)                                     # cut 20 (b): what the published day leaves that nothing reads again
    run.say('RELEASE %s: %d folders removed (the day check cache, the members packs links), %.2f GiB held only there' % (D, rn_, rb_ / 1073741824.0))
    finish(run, a1, 0)
    return 0, row


CROSS = {}                                                                               # cut 22: the next day's early part, {Dn: its state}
CROSS_EARLY = ('A1', 'A2', 'A4', 'A5', 'A7', 'B1', 'B2', 'B3', 'C1', 'C2', 'C3', 'C4', 'C5', 'C6', 'C7', 'C12', 'C13', 'D1', 'D2', 'D3', 'D4',
               'E1', 'E2', 'E3', 'NAUTILUS', 'Y3', 'Z1', 'Z2', 'Z3')
CROSS_LAST = 'FIFTHS'
CROSS_DM1 = ('A6', 'COIN_C1B', 'C8', 'C9', 'C10', 'C11', 'COIN_C1', 'COIN_C3', 'D5', 'COIN_C2')   # cut 24: they read D's parts in D's test day
CROSS_EARLY = CROSS_EARLY + CROSS_DM1
CROSS_POLL_S = 5.0


def cross_lists(spec, cap, needs=None, book=None):
    """cut 22: the plan's spec 'P:MB,...' and the early budget -> (early, late, early spec): early = the CROSS_EARLY members of the plan
    (cap: None for all of them, else only those booked at most cap MB), then CLOSED: a member whose same-day need (needs[P], '@' and 'hb:'
    needs left out) is a plan member not early goes late too, until none; late = every other member; both in the plan's order; the early
    spec books each early member at book[P] (the measured peaks) else the plan's MB"""
    sp = [(y.split(':')[0], int(y.split(':')[1])) for y in spec.split(',') if y]; names = set(P for P, _ in sp)
    bk = lambda P, mb: int((book or {}).get(P, mb))
    e = [P for P, mb in sp if P in CROSS_EARLY and (cap is None or bk(P, mb) <= cap)]
    while True:
        drop = [P for P in e if any(q in names and q not in e for q in (needs or {}).get(P, []))]
        if not drop:
            break
        e = [P for P in e if P not in drop]
    return e, [P for P, _ in sp if P not in e], ','.join('%s:%d' % (P, bk(P, mb)) for P, mb in sp if P in e)


CROSS_MEM = (R + '/team/ARCH/notes/year_speed/MEM_Y52_ORDER_V1.tsv', '239b323d4eb576d0')   # cut 22: the early pool's bookings, the measured peaks


def cross_book(mem):
    """cut 22 (ARCH R10 where two days share the Mac): the early members booked at their measured peaks (MEM_Y52_ORDER_V1: the 18 December
    days' highest peak x 1.10 + 300 MB) -> ({member: MB}, what said); a missing file or another sha16: {} (the plan's MB)"""
    f, w = mem
    try:
        if sha16(f) != w:
            return {}, 'at the plan\'s MB (%s is not %s)' % (f, w)
        return read_mem_table(f), 'at their measured peaks (%s %s)' % (os.path.basename(f), w)
    except (OSError, SystemExit, ValueError, KeyError) as e:
        return {}, 'at the plan\'s MB (%s: %s)' % (f, e)


def cross_cap(budget, mbs, last=CROSS_LAST, margin=4000):
    """cut 22: the early part's budget while the day before still runs: the pool's budget less the last member's booking less 4,000 MB
    (ARCH's memory rule); 0 when nothing is left"""
    return max(0, int(budget or 0) - int(mbs.get(last, 0)) - margin)


def cross_state(plan_text, log_texts, D, last=CROSS_LAST):
    """cut 22: day D's state from its plan and its pool logs -> ('go', why) when every planned member STARTED (ARCH R7: D's members all
    admitted before any of D+1's) and every one but the last ENDED rc 0; ('stop', why) when one ended with another rc; else ('wait', why)"""
    ps = re.findall(r'^MEMBER PLAN %s (\S+): \d+ MB' % D, plan_text, re.M)
    if not ps:
        return 'wait', 'no plan yet'
    end = {}; sta = set()
    for t in log_texts:
        sta.update(re.findall(r'^MEMBER (\S+) %s START ' % D, t, re.M))
        for P, rc in re.findall(r'^MEMBER (\S+) %s END \S+ rc (-?\d+)' % D, t, re.M):
            end[P] = rc
    bad = sorted(P for P, rc in end.items() if rc != '0')
    if bad:
        return 'stop', 'ended not rc 0: %s' % ','.join(bad)
    left = sorted(set(ps) - set(end) - {last}); ns = sorted(set(ps) - sta)
    if left or ns:
        return 'wait', '%d members to end, %d to start' % (len(left), len(ns))
    return 'go', 'every member started, every one but %s ended rc 0 (%d)' % (last, len(set(ps) - {last}))


def cross_watch(run, a1, D, Y, py):
    """cut 22: a watcher beside D's pool: when every member of D but FIFTHS ended rc 0, the early part of D+1 starts (cross_early) in its own
    thread; -> the watcher's handle, or None (D the run's last day, the cut off, an add, no raw roll)"""
    Dn = shift(D, 1)
    if not getattr(a1, 'year_cross', False) or getattr(a1, 'year_add', False) or not getattr(a1, 'year_roll', None) or \
            getattr(a1, 'print', False) or Dn > (getattr(a1, 'year_last', None) or D) or Dn in CROSS:
        return None
    import threading as _thx
    cx = getattr(a1, 'cross', None) or {}
    plan = (cx['out'] if cx.get('ok') else a1.out) + '/PLAN_L0.txt'
    logs = ([cx['log']] if cx.get('ok') else []) + [a1.out + '/L0_POOL.log']
    stop = _thx.Event(); mark = os.path.dirname(a1.out) + '/' + Dn + '_early/DAY_BEFORE_RUNS'

    def _rd(f):
        try:
            return open(L(f), errors='replace').read()
        except OSError:
            return ''

    def _w():
        try:
            while not stop.is_set():
                st, why = cross_state(_rd(plan), [_rd(x) for x in logs], D)
                if st == 'stop':
                    run.say('CROSS %s: not started (%s, %s)' % (Dn, D, why)); return
                if st == 'go':
                    os.makedirs(L(os.path.dirname(mark)), exist_ok=True)
                    with open(L(mark), 'w') as f:
                        f.write('%s: its pool runs (cut 22, DB2_EARLY_FILE of the early part of %s)\n' % (D, Dn))
                    s_ = dict(D=Dn, ok=False, why='running', out=os.path.dirname(mark), mark=mark, t0=time.time())
                    t = _thx.Thread(target=cross_early, args=(a1, D, Dn, Y, py, s_), name='cross_' + Dn, daemon=True)
                    s_['thread'] = t; CROSS[Dn] = s_; t.start()
                    run.say('CROSS %s START beside %s\'s last member (%s): its early part in %s' % (Dn, D, why, s_['out'])); return
                stop.wait(CROSS_POLL_S)
        except BaseException as e:
            run.say('CROSS %s: the watcher stopped (%s: %s); the day will be built whole' % (Dn, type(e).__name__, e))
    w = _thx.Thread(target=_w, name='crosswatch_' + D, daemon=True); w.start()
    return (w, stop, mark)


def cross_unwatch(run, wx):
    """cut 22: D's pool ended: the watcher stops; a started early part takes the whole budget (its DB2_EARLY_FILE removed)"""
    if not wx:
        return
    w, stop, mark = wx; stop.set(); w.join()
    if os.path.exists(L(mark)):
        os.remove(L(mark)); run.say('CROSS: the day before ended its pool: %s removed, the early part takes the whole budget' % mark)


def cross_early(a1, D, Dn, Y, py, st):
    """cut 22: (a thread) the early part of Dn: its preparation joined (AHEAD; READY rc 0 required), its plan of every member, then the first
    pool of its early members (cross_first) into Dn's test day. st gets ok, why and the second pool's arguments. Never fails the run: Dn is
    built whole when st is not ok."""
    import copy
    try:
        if Dn in AHEAD:
            t_ = time.time(); th_ = AHEAD.pop(Dn); th_.join(); st['ahead_wait'] = time.time() - t_   # (not the text cut 13's unit counts)
        al = ahead_dir(a1, Dn) + '/AHEAD.log'
        try:
            atxt = open(L(al), errors='replace').read()
        except OSError:
            atxt = ''
        if ('AHEAD %s READY rc 0' % Dn) not in atxt:
            st['why'] = 'its preparation has no READY rc 0 (%s)' % al; return
        a1n = copy.copy(a1)                                                              # ARCH note 3: no list, dict or set shared with D's own run
        for k_, v_ in list(vars(a1n).items()):
            if isinstance(v_, (list, dict, set)) and k_ not in ('cross', 'cross_msgs'):
                setattr(a1n, k_, copy.deepcopy(v_))
        a1n.D = Dn; a1n.out = st['out']; a1n.name = a1.name[:-6] + Dn[2:]; a1n.trace = False; a1n.first_skip = []; a1n.cross = None; a1n.cross_msgs = []
        only = copy.deepcopy(getattr(a1, 'year_only_all', None) or {'0': ['IN']})
        run = Run(a1n); run.l0h = a1n.l0_home or L0H; run.l05h = a1n.l05_home or L05H; run.name = a1n.name
        l0 = a1n.year_l0b; run.store = 'raw'; run.sroot = a1n.year_env_d['VOLAT_STORE']; run.tag = a1n.tag
        run.year_env = dict({'DB2_L0B': Y + '/' + l0, 'DB2_L0B_OLD': Y + '/' + l0 + '_old', 'VOLAT_L0B': Y + '/' + l0}, **a1n.year_env_d)
        if getattr(a1n, 'year_for', None):
            run.year_env['VOLAT_FOR'] = a1n.year_for
        os.makedirs(L(a1n.out), exist_ok=True); run.log = a1n.out + '/RUN.log'
        run.say('CROSS %s: the early part beside %s\'s last member (cut 22); its preparation joined%s' % (
            Dn, D, (' after %.0f s' % st['ahead_wait']) if 'ahead_wait' in st else ''))
        src, homes = preflight(run, a1n, Dn, ['0'], only, py)
        run.src = dict(src); run.layers = ['0']; run.only = only
        run.cross = 'first'; run.cross_st = st
        tdD = S + '/work_DB2/drivers_%s/r2_l0b/%s' % (a1.name, D)                    # cut 24: D's open test day into Dn's test root as <D>
        if not os.path.isdir(L(tdD)):
            st['why'] = 'no test day of %s (%s): the day-before readers have no D' % (D, tdD); run.say('CROSS %s: %s' % (Dn, st['why'])); return
        run.swaps = {D: tdD}   # D's test day stays whole while the early part reads it: D's publish only hard-links it (Y/l0b/<D>_r1), its release
        # removes only links_* folders and the day check cache, its pack roll touches only packs; a FAILED D publishes nothing of D+1 (ARCH 07:20:42Z (2))
        run.say('CROSS %s: %s linked into its test root as %s (cut 24: the day-before readers read D\'s parts there first)' % (Dn, tdD, D))
        rc = layer0(run, a1n, Dn, only, py)
        if rc == 0 and st.get('xs2'):
            st.update(ok=True, why='its early part built', log=a1n.out + '/L0_POOL.log')
        elif st.get('why') in (None, 'running'):
            st['why'] = 'layer 0 rc %s' % rc
        run.say('CROSS %s EARLY END: %s in %.0f s' % (Dn, 'OK' if st['ok'] else 'NOT OK (%s): the day will be built whole' % st['why'], time.time() - st['t0']))
    except BaseException as e:
        st['ok'] = False; st['why'] = '%s: %s' % (type(e).__name__, str(e)[:400])


def cross_first(run, a, D, p, penv, code0, py, tday):
    """cut 22: (inside layer0, the early part of D) the first pool: the early members (cross_lists at cross_cap) with DB2_SPLIT=first; while
    the day before runs (DB2_EARLY_FILE) at most DB2_EARLY_MB MB and DB2_EARLY_CORES cores, then the whole budget; the second pool's
    arguments into run.cross_st. -> 0, or 5 (said)"""
    st = run.cross_st; x = p['xs'].split('|')
    if len(x) != 5 or x[4] not in ('-', ''):
        st['why'] = 'the plan reuses parts'; run.say('CROSS %s: %s' % (D, st['why'])); return 5
    spec = [y for y in x[3].split(',') if y]; mbs = dict((y.split(':')[0], int(y.split(':')[1])) for y in spec)
    cap = getattr(a, 'year_cross_cap', None) or cross_cap(p['budget'], mbs)
    rows_ = newest_rows(run.l0h)
    nd_ = dict((r_['producer'], [q for q in (r_.get('needs') or '-').split(',') if q and q != '-' and '@' not in q and not q.startswith('hb:')]) for r_ in rows_)
    book, bwhy = cross_book(CROSS_MEM)
    early, late, s1 = cross_lists(x[3], None, nd_, book)             # every early member; memory decides WHEN (DB2_EARLY_SMALL_MB), not whether
    if not early or not late:
        st['why'] = 'no early member' if not early else 'no late member'
        run.say('CROSS %s: %s' % (D, st['why'])); return 5
    s2 = ','.join(y for y in spec if y.split(':')[0] in late)
    xs1 = '|'.join(x[:3] + [s1, '-']); xs2 = '|'.join(x[:3] + [s2, ','.join(early)])
    fc = 0.0
    for r_ in rows_:
        if r_.get('producer') == CROSS_LAST:
            try:
                fc = float(r_.get('cores') or 0)
            except ValueError:
                fc = 0.0
    cores = float(getattr(a, 'cores', None) or 0); ec = max(1.0, cores - fc) if cores else 0.0
    env1 = dict(penv, DB2_SPLIT='first', DB2_EARLY_FILE=st['mark'], DB2_EARLY_MB=str(cap), DB2_EARLY_UNTIL_S='0.001', DB2_EARLY_SMALL_MB=str(cap))   # X8: while D runs no member over cap starts, even alone
    if ec:
        env1['DB2_EARLY_CORES'] = '%g' % ec
    run.say('CROSS %s PLAN: %d early members (%s); while %s runs (%s) only members booked at most %d MB start, at most %d MB and %s cores in all, then all at %d MB; booked %s; %d late members after it (%s)' % (
        D, len(early), s1, shift(D, -1), st['mark'], cap, cap, ('%g' % ec) if ec else 'no count of', p['budget'], bwhy, len(late), ','.join(late)))
    cmd = [py, '-B', 'day_build_v58.py', 'poolrun', str(a.job), str(p['budget']), str(p['maxpar']), str(p['heavy']), xs1]
    r1 = run.sh('layer 0 pool (cut 22: the early part)', cmd, env1, code0, run.out + '/L0_POOL.log')
    no = [P for P in early if not P.startswith('PREP_') and not os.path.exists(L(tday + '/%s.tsv.gz' % P))]
    sealed = os.path.exists(L(tday + '/SEAL_%s.tsv' % D))
    if r1 != 0 or no or sealed:
        st['why'] = 'the early pool rc %d%s%s' % (r1, ('; no part of %s' % ','.join(no)) if no else '', '; the day is sealed' if sealed else '')
        run.say('CROSS %s: %s' % (D, st['why'])); return 5
    st.update(xs2=xs2, penv=dict((k, v) for k, v in penv.items() if k not in ('DB2_SPLIT', 'DB2_EARLY_FILE', 'DB2_EARLY_MB', 'DB2_EARLY_CORES')),
              p=p, tday=tday, early=early, late=late, code0=code0)
    run.say('CROSS %s EARLY POOL: %d members rc 0, every part written, the day not sealed (its close after the late part)' % (D, len(early)))
    return 0


def layer0_late(run, a1, D, py):
    """cut 22: layer 0 of D after its early part: the second pool only (the late members, the early ones its reused parts, DB2_SPLIT=second:
    the record appended, the close over the whole day) at the whole budget; both pools' lines in L0_POOL_BOTH.log for the verdict. -> rc"""
    cx = a1.cross; p = cx['p']; tday = cx['tday']
    run.say('CROSS %s LATE: %d early members built beside %s (%s); the second pool: %d late members (%s), the early ones its reused parts' % (
        D, len(cx['early']), shift(D, -1), cx['log'], len(cx['late']), ','.join(cx['late'])))
    cmd = [py, '-B', 'day_build_v58.py', 'poolrun', str(a1.job), str(p['budget']), str(p['maxpar']), str(p['heavy']), cx['xs2']]
    env2 = dict(cx['penv'], DB2_SPLIT='second')                                            # cut 26: FIFTHS first in the late pool (its needs are all early now)
    ol = late_order(cx['late'], env2.get('DB2_ORDER_FILE'), a1.out + '/ORDER_LATE.txt')
    if ol:
        env2['DB2_ORDER_FILE'] = ol; run.say('CROSS %s LATE ORDER %s (sha16 %s): %s first (cut 26)' % (D, ol, sha16(ol), CROSS_LAST))
    rc = run.sh('layer 0 pool (cut 22: the late part)', cmd, env2, cx['code0'], a1.out + '/L0_POOL.log')
    both = a1.out + '/L0_POOL_BOTH.log'
    with open(L(both), 'x') as f:
        for x in (cx['log'], a1.out + '/L0_POOL.log'):
            try:
                t = open(L(x), errors='replace').read()
            except OSError:
                t = ''
            f.write('# cut 22: %s\n%s' % (x, t if t.endswith('\n') or not t else t + '\n'))
    a1.cross_log = both
    if not os.path.exists(L(tday + '/SEAL_%s.tsv' % D)):
        run.say('STOP: layer 0\'s test day %s is not sealed (the late pool rc %d)' % (tday, rc)); return 5
    run.say('LAYER 0 %s SEALED (the late pool rc %d%s)' % (tday, rc, ': the close\'s check after the seal, see L0_POOL.log' if rc else ''))
    run.plan = p; run.tday = tday; run.built.append('0')
    return 0


def cross_aside(S_, D, name, job, Y):
    """cut 22: an early part not used: its folders set aside (renamed <path>.void_early_<stamp>, never deleted) so D is built whole -> [(from, to)]"""
    stamp = utc().replace('-', '').replace(':', '')[:15]; out = []
    ps = [S_ + '/work_DB2/drivers_%s' % name, S_ + '/work_DB2/%s_%s' % (D, name), S_ + '/work_DB2/pool_%s_%s' % (name, job)]
    lk = Y + '/work/work_DB2/links'
    if os.path.isdir(L(lk)):
        ps += sorted(lk + '/' + f for f in os.listdir(L(lk)) if f.startswith('packs_%s_' % job) and f.endswith('_' + D))
    for p_ in ps:
        if os.path.lexists(L(p_)):
            q = p_ + '.void_early_' + stamp
            if not os.path.lexists(L(q)):
                os.rename(L(p_), L(q)); out.append((p_, q))
    return out


def cross_join(run, a1, D, Y):
    """cut 22: at the start of year day D: its early part (made while D-1 built) joined; OK: D builds only its late part (run.cross_late); NOT OK:
    its folders set aside and D is built whole. Its lines are said once the day's log is open (a1.cross_msgs)."""
    a1.cross = None; a1.cross_msgs = []; a1.cross_log = None
    if D not in CROSS:
        return
    t_ = time.time(); c_ = CROSS.pop(D); c_['thread'].join(); c_['wait'] = time.time() - t_; a1.cross = c_
    if c_.get('ok'):
        run.cross_late = True
        a1.cross_msgs.append('CROSS %s JOINED after %.0f s: its early part built (%d members, %s); the day builds its late part' % (
            D, c_['wait'], len(c_['early']), c_['log']))
    else:
        mv = cross_aside(S, D, run.name, a1.job, Y)
        a1.cross_msgs.append('CROSS %s JOINED after %.0f s: its early part NOT OK (%s): %d folders set aside (%s); the day is built whole' % (
            D, c_['wait'], c_.get('why', '-'), len(mv), ', '.join(q for _, q in mv)[:900] or 'none'))


YEAR_ORDER_TOOL = R + '/team/ARCH/tools/year_order_v1.py'; YEAR_ORDER_PIN = '27927d08f6288e95'     # cut 23


def year_order_cmd(a, A, out, py=None):
    """cut 23: ARCH's year_order_v1 call for a pass starting A -> its argv"""
    return [py or sys.executable, '-B', YEAR_ORDER_TOOL, '--runs', S + '/work_LAYERS/year_v1', '--before', A,
            '--view', (a.l0_home or L0H) + '/value_audit/registers/PRODUCER_EDITIONS.tsv', '--order', out + '/ORDER_Y.txt']


def year_order(rr, a, A, out):
    """cut 23 (WP-Y2): the pass's order file made by the command itself -> its path, or None (the pool's own chain order); never a stop"""
    if not os.path.isfile(L(YEAR_ORDER_TOOL)) or sha16(YEAR_ORDER_TOOL) != YEAR_ORDER_PIN:
        rr.say('YEAR ORDER: %s is not year_order_v1 %s: no order file, the pool\'s own chain order (cut 23)' % (YEAR_ORDER_TOOL, YEAR_ORDER_PIN)); return None
    r = rr.sh('year order', year_order_cmd(a, A, out), {}, None, out + '/YEAR_ORDER.txt')
    f = out + '/ORDER_Y.txt'
    if r != 0 or not os.path.isfile(L(f)):
        rr.say('YEAR ORDER: rc %d (%s): no order file, the pool\'s own chain order (cut 23)' % (r, last_line(out + '/YEAR_ORDER.txt', 'YEAR ORDER') or 'no line')); return None
    rr.say('YEAR ORDER %s (sha16 %s) by year_order_v1 %s: every pool of this pass takes it as --order-file (cut 23)' % (f, sha16(f), YEAR_ORDER_PIN))
    return f


def late_order(late, base, out):
    """cut 26: the late pool's order file: FIFTHS first (when it is late), then the base order file's names (if any), then the other late members
    -> its path, or None when FIFTHS is not late"""
    if CROSS_LAST not in late:
        return None
    names = []
    try:
        names = [x.strip() for x in open(L(base)) if x.strip() and not x.lstrip().startswith('#')] if base else []
    except OSError:
        names = []
    seq = [CROSS_LAST] + [x for x in names if x != CROSS_LAST] + [x for x in late if x != CROSS_LAST and x not in names]
    with open(L(out), 'w') as f:
        f.write('# ORDER_LATE (run_day cut 26): FIFTHS first, then %s\n' % (base or 'the late members') + ''.join(x + '\n' for x in seq))
    return out
def selftest_cut22():
    import tempfile as _tf
    out = []; D = '20251219'
    e, l, s = cross_lists('A1:3700,C6:21000,FIFTHS:29300,COIN_C2:4600,Y3:600,PREP_LVF_A2:2100', None)
    out.append(('cross_lists (cap None, as the command): every listed member early, C6 and COIN_C2 too (cut 24); FIFTHS, a prep late', e == ['A1', 'C6', 'COIN_C2', 'Y3'] and l == ['FIFTHS', 'PREP_LVF_A2'] and s == 'A1:3700,C6:21000,COIN_C2:4600,Y3:600'))
    e, l, s = cross_lists('A1:3700,C6:21000,FIFTHS:29300,Y3:600', 12000)
    out.append(('cross_lists with a cap: only those within it', e == ['A1', 'Y3'] and l == ['C6', 'FIFTHS']))
    e, l, s = cross_lists('C1:6800,C2:2600,C7:3600,C6:21000,Z3:600,E1:2400', 3000, {'C2': ['C1'], 'C6': ['C7'], 'Z3': ['E1']})
    out.append(('cross_lists CLOSED: C2 goes late with its need C1 (over the cap); Z3 stays early with E1 (both early)', e == ['Z3', 'E1'] and l == ['C1', 'C2', 'C7', 'C6']))
    e, l, s = cross_lists('A1:3700,E1:2400,Z3:600', 12000, {'Z3': ['E1']}, {'E1': 12900, 'A1': 3000})
    out.append(('cross_lists: booked at the measured peaks (E1 12,900 over the cap: late, and Z3 with it); the early spec at the peak MB', e == ['A1'] and l == ['E1', 'Z3'] and s == 'A1:3000'))
    bk, bw = cross_book(('/nonexistent/x.tsv', 'ffff'))
    out.append(('cross_book: a missing table books at the plan\'s MB', bk == {} and 'plan' in bw))
    out.append(('cross_cap: budget 45,312 less FIFTHS 29,300 less 4,000 = 12,012; 30,000 leaves 0', cross_cap(45312, {'FIFTHS': 29300}) == 12012 and cross_cap(30000, {'FIFTHS': 29300}) == 0))
    _t26 = _tf.mkdtemp(prefix='cut26_'); _b26 = _t26 + '/O.txt'; open(_b26, 'w').write('# x\nA1\nPREP_LVF_A2\nFIFTHS\nPREP_LVF_E1\n')
    _o26 = late_order(['PREP_LVF_A2', 'FIFTHS', 'PREP_LVF_E1', 'PREP_WORDS_KEEPS'], _b26, _t26 + '/L.txt')
    _s26 = [x.strip() for x in open(_o26) if x.strip() and not x.startswith('#')]
    out.append(('cut 26: the late order puts FIFTHS first, then the base order, then the late members it lacks', _s26 == ['FIFTHS', 'A1', 'PREP_LVF_A2', 'PREP_LVF_E1', 'PREP_WORDS_KEEPS']
                and late_order(['PREP_LVF_A2'], _b26, _t26 + '/N.txt') is None))
    shutil.rmtree(_t26, ignore_errors=True)
    out.append(('cut 24: the 10 day-before readers are early, FIFTHS, the preps and PREP_WORDS_KEEPS are not', set(CROSS_DM1) <= set(CROSS_EARLY) and not set(CROSS_EARLY) & {'FIFTHS', 'PREP_WORDS_KEEPS', 'PREP_LVF_A2', 'PREP_LVF_E1'}))
    _t24 = _tf.mkdtemp(prefix='cut24_'); _dd = _t24 + '/drivers_yD/r2_l0b/20251218'; os.makedirs(_dd + '/parts'); os.makedirs(_t24 + '/drivers_yDn/r2_l0b/20251219')
    open(_dd + '/C13.tsv.gz', 'w').write('x'); open(_dd + '/parts/C13.manifest.tsv', 'w').write('x')
    os.symlink(_dd, _t24 + '/drivers_yDn/r2_l0b/20251218'); _wr = _t24 + '/drivers_yDn/r2_l0b'; _c = os.path.join(_wr, '20251218', 'C13.tsv.gz')
    out.append(('cut 24: the link <D> in the next day\'s test root serves part_path\'s first candidate (the part and its manifest beside it)',
                os.path.exists(_c) and os.path.exists(os.path.join(os.path.dirname(_c), 'parts', 'C13.manifest.tsv'))))
    shutil.rmtree(_t24, ignore_errors=True)
    plan = ''.join('MEMBER PLAN %s %s: 600 MB\n' % (D, P) for P in ('A1', 'C1', 'FIFTHS'))
    end = lambda P, rc=0: 'MEMBER %s %s START 05:10:35 (600 MB, est 40 s, 1 running)\nMEMBER %s %s END 05:11:10 rc %d in 35.7 s, cpu 9.0 s, 3 running, peak 900 MB\n' % (P, D, P, D, rc)
    f5 = 'MEMBER FIFTHS %s START 05:19:47 (29300 MB, est 240 s, 1 running)\n' % D
    out.append(('cross_state: no plan -> wait', cross_state('', [''], D)[0] == 'wait'))
    out.append(('cross_state: a member still running -> wait', cross_state(plan, [end('A1')], D)[0] == 'wait'))
    out.append(('cross_state: every member but FIFTHS ended rc 0, FIFTHS not started yet -> wait (ARCH R7)', cross_state(plan, [end('A1') + end('C1')], D)[0] == 'wait'))
    out.append(('cross_state: every member started, every one but FIFTHS ended rc 0 -> go', cross_state(plan, [end('A1') + end('C1') + f5], D)[0] == 'go'))
    out.append(('cross_state: the lines of two logs (the early and the late pool) -> go', cross_state(plan, [end('A1'), end('C1') + f5], D)[0] == 'go'))
    out.append(('cross_state: a member ended rc 1 -> stop', cross_state(plan, [end('A1', 1) + end('C1')], D)[0] == 'stop'))
    out.append(('cross_state: another day\'s lines count for nothing', cross_state(plan, [end('A1').replace(D, '20251218') + end('C1') + f5], D)[0] == 'wait'))
    t = _tf.mkdtemp(prefix='cut22_'); S_ = t + '/S'; Y_ = t + '/Y'; nm = 'y7251219'
    for d_ in ('/work_DB2/drivers_' + nm + '/r2_l0b/' + D, '/work_DB2/%s_%s' % (D, nm), '/work_DB2/drivers_y7251218'):
        os.makedirs(S_ + d_)
    for d_ in ('packs_7_A1_' + D, 'packs_7_A1_20251218', 'packs_8_A1_' + D):
        os.makedirs(Y_ + '/work/work_DB2/links/' + d_)
    mv = cross_aside(S_, D, nm, 7, Y_)
    left = sorted(os.listdir(S_ + '/work_DB2')); lk = sorted(os.listdir(Y_ + '/work/work_DB2/links'))
    out.append(('cross_aside: the day\'s drivers, work folder and its job\'s links renamed .void_early_, nothing else, nothing deleted',
                len(mv) == 3 and 'drivers_y7251218' in left and not os.path.exists(S_ + '/work_DB2/drivers_' + nm)
                and any(x.startswith('drivers_%s.void_early_' % nm) and os.path.isdir(S_ + '/work_DB2/' + x + '/r2_l0b/' + D) for x in left)
                and 'packs_7_A1_20251218' in lk and 'packs_8_A1_' + D in lk and not os.path.exists(Y_ + '/work/work_DB2/links/packs_7_A1_' + D)))
    out.append(('cross_aside: a second call finds nothing', cross_aside(S_, D, nm, 7, Y_) == []))
    shutil.rmtree(t, ignore_errors=True)

    class _A(object):
        pass
    a_ = _A(); a_.year_cross = True; a_.year_add = False; a_.year_roll = ('t', 'r', 'f'); a_.print = False; a_.year_last = D; a_.out = '/nonexistent/' + D
    n1 = cross_watch(None, a_, D, '/nonexistent', 'python3') is None
    a_.year_last = '20251220'; a_.year_cross = False
    n2 = cross_watch(None, a_, D, '/nonexistent', 'python3') is None
    out.append(('cross_watch: none on the run\'s last day, none with --no-year-cross', n1 and n2))
    class _B(object):
        pass
    b_ = _B(); b_.l0_home = '/H'
    c_ = year_order_cmd(b_, '20260101', '/o', 'py')
    out.append(('cut 23: year_order_v1 called on the year runs before the pass start, the home view, into <out>/ORDER_Y.txt',
                c_ == ['py', '-B', YEAR_ORDER_TOOL, '--runs', S + '/work_LAYERS/year_v1', '--before', '20260101', '--view', '/H/value_audit/registers/PRODUCER_EDITIONS.tsv', '--order', '/o/ORDER_Y.txt']))
    src_ = open(ME).read()
    out.append(('cut 23: the year mode unsets the July DB2_ORDER_FILE before --order-file sets one', src_.count("penv['DB2_ORDER_FILE'] = " + "None") == 1
                and src_.index("penv['DB2_ORDER_FILE'] = " + "None") < src_.index("penv['DB2_ORDER_FILE'] = a.order_file")))
    h = R + '/testbed/value_audit/code/L0_y52f11'
    if os.path.isfile(L(h + '/value_audit/registers/PRODUCER_EDITIONS.tsv')):
        nd = dict((r_['producer'], (r_.get('needs') or '-').strip()) for r_ in newest_rows(h))
        bad = [P for P in CROSS_EARLY if P not in nd or (nd[P] not in ('-', '') and any((('@' in x) and P not in CROSS_DM1) or (x.split('@')[0] not in CROSS_EARLY) for x in nd[P].split(',')))]   # cut 24: '@' only for the day-before readers
        out.append(('the home L0_y52f11: every early member there, its needs inside the early list, none of another day (%s)' % (','.join(bad) or 'none bad'), not bad))
    return out
def main_year(a):
    """edition 7 (Y): the year's layer 0 days A..B in order (ARCH 11:42:18Z way (B))"""
    import copy
    sys.path.insert(0, os.path.dirname(ME))
    import year_l0_v2 as YL
    A, B = a.D, a.to
    layers, only = parse_args_layers(a)
    why = None
    if layers != ['0']:
        why = 'the year mode builds layer 0 only (--layers 0)'
    elif not B or not re.match(r'^\d{8}$', B) or B < A:
        why = '--to <B>, a day not before %s' % A
    elif not re.match(r'^r\d+$', a.year_tag or ''):
        why = '--year-tag r<n>'
    elif a.base or a.ref or a.real or a.tag or a.print:
        why = 'not with --base, --ref, --real, --tag or --print'
    elif a.store != 'raw' or getattr(a, 'store_dir', None) or getattr(a, 'l05_recipe', None):
        why = 'not with --store, --store-dir or --l05-recipe (the year\'s raw store is --year-env VOLAT_STORE)'
    elif getattr(a, 'split', None) or getattr(a, 'l0_swap', None) or getattr(a, 'equiv', None):
        why = 'not with --split, --l0-swap or --equiv (edition 9: a test day\'s)'
    elif not re.match(r'^[a-z][a-z0-9_]{0,30}$', a.year_l0b or ''):
        why = '--year-l0b <a folder name> (ARCH\'s: l0b)'
    if why:
        raise SystemExit('STOP: --year: ' + why)
    yenv = {}                                                                            # cut 2: the year's store and packs
    for x in a.year_env or []:
        k, _, v = x.partition('=')
        if k not in ('VOLAT_STORE', 'VOLAT_PACKS', 'DB2_PACKS_ROOT') or not v.startswith('/') or k in yenv:
            raise SystemExit('STOP: --year: --year-env %s: VOLAT_STORE, VOLAT_PACKS or DB2_PACKS_ROOT, each once, an absolute path' % x)
        yenv[k] = v.rstrip('/')
    miss = [k for k in ('VOLAT_STORE', 'VOLAT_PACKS', 'DB2_PACKS_ROOT') if k not in yenv]
    if miss:
        raise SystemExit('STOP: --year: --year-env %s missing (the year\'s own raw store and packs)' % ','.join(miss))
    pe = dict(POOL_ENV)
    for k, v in sorted(yenv.items()):
        for k2 in ('VOLAT_STORE', 'VOLAT_PACKS', 'DB2_PACKS_ROOT'):
            q = pe[k2].rstrip('/')
            if v == q or v.startswith(q + '/'):
                raise SystemExit('STOP: --year: --year-env %s=%s is the 80-coin line\'s %s (%s) or inside it' % (k, v, k2, q))
    yallow = []                                                                          # cut 3: folders the members may write in
    for x in a.year_allow or []:
        v = x.rstrip('/')
        if not v.startswith('/') or os.path.normpath(v) != v or v in yallow:
            raise SystemExit('STOP: --year: --year-allow %s: an absolute folder, written plainly, once' % x)
        for q in tuple(YL.FORBIDDEN) + tuple(roots_in_force()) + (pe['VOLAT_STORE'], pe['VOLAT_PACKS'], pe['DB2_PACKS_ROOT'], S + '/cache_l0b',
                                                                  yenv['VOLAT_STORE']):
            q = L(q.rstrip('/'))
            if L(v) == q or L(v).startswith(q + '/') or q.startswith(L(v) + '/'):
                raise SystemExit('STOP: --year: --year-allow %s is, is inside or holds %s (a root in force, the 80-coin line\'s packs, raw store '
                                 'or cache_l0b, or the year\'s raw store)' % (x, q))
        yallow.append(v)
    yroll = None                                                                         # cut 4: the raw roll
    if a.year_tardis or a.year_rosters or a.first_day:
        if not (a.year_tardis and a.year_rosters and a.first_day):
            raise SystemExit('STOP: --year: --year-tardis, --year-rosters and --first-day go together')
        if not (a.year_tardis.startswith('/') and a.year_rosters.startswith('/')) or not re.match(r'^\d{8}$', a.first_day):
            raise SystemExit('STOP: --year: --year-tardis and --year-rosters absolute, --first-day YYYYMMDD')
        if os.path.basename(yenv['VOLAT_STORE']) != 'binance-futures':
            raise SystemExit('STOP: --year: the raw roll keeps <root>/binance-futures: --year-env VOLAT_STORE must end in binance-futures')
        if not os.path.isfile(L(rawroll_path())) or sha16(rawroll_path()) != RAWROLL_PIN:
            raise SystemExit('STOP: --year: %s is not raw_roll_year_v6.py %s' % (rawroll_path(), RAWROLL_PIN))
        for n_, w_ in PKY_PINS:                                                          # cut 13 (a)
            if not os.path.isfile(L(PKY + '/' + n_)) or sha16(PKY + '/' + n_) != w_:
                raise SystemExit('STOP: --year: %s/%s is not the year packer %s' % (PKY, n_, w_))
        yroll = (a.year_tardis.rstrip('/'), a.year_rosters.rstrip('/'), a.first_day)
    ygaps = yready = None                                                                # cut 5
    if a.year_raw_gaps:
        f_, sep_, w_ = a.year_raw_gaps.rpartition('@')
        if not yroll or not sep_ or not os.path.isfile(L(f_)) or sha16(f_) != w_:
            raise SystemExit('STOP: --year: --year-raw-gaps <file>@<its sha16>, with the raw roll')
        ygaps = a.year_raw_gaps
    if a.year_ready or a.year_reader_map:
        pins = []
        for nm, x in (('--year-ready', a.year_ready), ('--year-reader-map', a.year_reader_map)):
            f_, sep_, w_ = (x or '').rpartition('@')
            if not sep_ or not f_.startswith('/') or not os.path.isfile(L(f_)) or sha16(f_) != w_:
                raise SystemExit('STOP: --year: %s <file>@<its sha16>' % nm)
            pins.append(f_)
        if not yroll:
            raise SystemExit('STOP: --year: --year-ready needs the raw roll (--year-tardis, --year-rosters, --first-day)')
        if a.year_ready_mode not in ('make', 'check') or not re.match(r'^[a-z]+(,[a-z]+)*$', a.year_fire_kinds or ''):
            raise SystemExit('STOP: --year: --year-ready-mode make or check, --year-fire-kinds <kind>[,<kind>]')
        yready = (pins[0], pins[1], a.year_ready_mode, a.year_fire_kinds)
    Y = a.year.rstrip('/'); out = a.out
    if os.path.lexists(L(out)):
        raise SystemExit('STOP: %s exists' % out)
    expect = None
    if a.expect:
        expect = [x.strip() for x in open(L(a.expect)) if x.strip() and not x.lstrip().startswith('#')]
        if len(set(expect)) != len(expect):
            raise SystemExit('STOP: --expect %s names a member twice' % a.expect)
    days = days_between(A, B)
    os.makedirs(L(out)); rr = Run(a); rr.log = out + '/RUN.log'
    rr.say('ONE COMMAND YEAR %s..%s (%d days): layer 0 into %s/%s as <D>_%s; the year\'s %s%s; home %s (pin %s); expected %s; %s; out %s' % (
        A, B, len(days), Y, a.year_l0b, a.year_tag, ', '.join('%s=%s' % kv for kv in sorted(yenv.items())),
        ('; the members may write in %s (--year-allow)' % ', '.join(yallow)) if yallow else '', a.l0_home or L0H, a.l0_pin,
        ('%d members of %s (%s)' % (len(expect), a.expect, sha16(a.expect))) if expect is not None else 'the plan\'s members without the preps',
        'the first day of the year (traced)' if a.first else 'the day before %s must be published' % A, out))
    rows, rc = [], 0
    try:
        YL.check_root(L(Y), a.job, tuple(L(x) for x in tuple(YL.FORBIDDEN) + tuple(roots_in_force())), l0=a.year_l0b)
    except YL.YearStop as e:
        rr.say('STOP: %s' % e); rc = 6
    obs = onboard_dates(yroll[1]) if yroll else None                                     # cut 13 (e): NEW COIN
    if obs and not rc and yready:
        late = sorted('%s %s' % (s, ob) for s, (c, ob) in obs.items() if ob > yroll[2])
        rr.say('NEW COINS of the year (onboard after the first day %s): %s' % (yroll[2], ', '.join(late) or 'none'))
        mv = aside_before_onboard(yenv['VOLAT_PACKS'], yenv['DB2_PACKS_ROOT'], obs, yroll[2], Y + '/aside/before_onboard_%d' % a.job, out + '/ASIDE_BEFORE_ONBOARD.tsv')
        rr.say('ASIDE BEFORE ONBOARD: %d moved (%s) to %s/aside/before_onboard_%d, receipt %s/ASIDE_BEFORE_ONBOARD.tsv' % (
            len(mv), ', '.join('%d %s' % (sum(1 for x in mv if x[0] == k), k) for k in ('marker', 'link', 'pack', 'gone') if any(x[0] == k for x in mv)) or 'nothing',
            Y, a.job, out))
    proll = bool(yready) and not getattr(a, 'no_year_pack_roll', False)                 # cut 14
    if proll and not rc:
        if not os.path.isfile(L(packroll_path())) or sha16(packroll_path()) != PACKROLL_PIN:
            raise SystemExit('STOP: --year: %s is not pack_roll_year_v1.py %s' % (packroll_path(), PACKROLL_PIN))
        pack_roll(rr, A, yenv['VOLAT_PACKS'], yenv['DB2_PACKS_ROOT'], yready[1], Y, getattr(a, 'year_pack_keep_min', 0), sys.executable,
                  out + '/PACK_ROLL_START.txt')                                          # cut 14 (a): the backlog, before anything is built
    fks = fill_keys_read(a.year_fill_keys) if getattr(a, 'year_fill_keys', None) else None   # cut 16 (a)
    if fks and not rc:
        mk, th = fill_keys_init(Y, fks)
        rr.say('FILL KEYS: %d families\' window folders in %s/fill: %d made (%s), %d there (--year-fill-keys %s, sha16 %s)' % (
            len(fks), Y, len(mk), ','.join(mk) or 'none', th, a.year_fill_keys, sha16(a.year_fill_keys)))
    if not rc:
        sk_, sn_, sb_ = release_sweep(rr.say, S, Y)                                       # cut 20 (a): the leftovers of the days published before this run
        rr.say('RELEASE SWEEP: %d published days looked at, %d folders removed (day check caches, members packs links), %.2f GiB held only there' % (sk_, sn_, sb_ / 1073741824.0))
    if not rc and not getattr(a, 'order_file', None) and not getattr(a, 'no_year_order', False):   # cut 23 (WP-Y2): the order by the chain
        a.order_file = year_order(rr, a, A, out)
    for i, D in enumerate(days if not rc else []):
        if getattr(a, 'year_add', False) and not getattr(a, 'year_remake', False):         # cut 19: an add is a re-make of a published day
            rr.say('STOP: --year-add needs --year-remake (the day is published; the added members go into a new version under a new tag)'); rc = 6; break
        if getattr(a, 'year_remake', False):                                             # cut 18: only a published day is re-made, under a new tag
            if not YL.published(L(Y), D, a.year_l0b):
                rr.say('STOP: --year-remake: %s is not published in %s: nothing to re-make' % (D, Y)); rc = 6; break
            if os.path.lexists(L('%s/%s/%s_%s' % (Y, a.year_l0b, D, a.year_tag))):
                rr.say('STOP: --year-remake: %s/%s/%s_%s is there already: the re-make takes a new tag' % (Y, a.year_l0b, D, a.year_tag)); rc = 6; break
            rr.say('REMAKE %s: in force %s; the re-make %s_%s%s' % (D, YL.published(L(Y), D, a.year_l0b), D, a.year_tag,
                                                               ', TEST (compared, never published)' if getattr(a, 'year_remake_test', False) else ''))
        elif YL.published(L(Y), D, a.year_l0b):
            rr.say('STOP: %s is published in %s already: nothing is built over it' % (D, Y)); rc = 6; break
        if not (i == 0 and a.first):
            try:
                YL.previous_ok(L(Y), D, a.year_l0b)
            except YL.YearStop as e:
                rr.say('STOP: %s' % e); rc = 6; break
        a1 = copy.copy(a); a1.D = D; a1.out = out + '/' + D; a1.name = (a.name or 'y%d' % a.job) + D[2:]; a1.tag = a.year_tag; a1.year_env_d = yenv
        a1.year_allow_l = yallow                                                         # cut 3
        a1.year_roll = yroll                                                             # cut 4
        a1.year_gaps = ygaps; a1.year_ready = yready                                     # cut 5
        a1.year_last = B; a1.year_ahead = not a.no_year_ahead                            # cut 9
        a1.year_prep_to = getattr(a, 'year_prep_to', None)                               # cut 15
        a1.year_fill_keys_l = fks                                                        # cut 16
        a1.year_obs = obs                                                                # cut 13 (e)
        a1.year_only_all = only; a1.year_expect_all = expect                             # cut 22
        a1.year_cross = not getattr(a, 'no_year_cross', False); a1.year_cross_cap = getattr(a, 'year_cross_mb', None)
        a1.year_pack_roll = proll; a1.year_pack_keep_min = getattr(a, 'year_pack_keep_min', 0)   # cut 14
        a1.trace = bool(a.trace) or (i == 0 and a.first)                                 # ARCH (3): the year's first day is traced
        rr.say('DAY %s START (%d of %d): its run %s%s' % (D, i + 1, len(days), a1.out, ', traced' if a1.trace else ''))
        only_d, expect_d, a1.first_skip = first_day_members(a, D, only, expect, yroll)          # cut 10
        if a1.first_skip:
            rr.say('FIRST DAY %s: %s not run on the year\'s first day (they read the day before it, which the year has not: --year-first-skip %s, sha16 %s); every other day runs them' % (
                D, ','.join(a1.first_skip), a.year_first_skip, sha16(a.year_first_skip)))
        r, row = year_day(a1, D, only_d, expect_d, Y, YL)
        rows.append(row)
        rr.say('DAY %s END rc %d: %s' % (D, r, ', '.join('%s %s' % (k, row[k]) for k in ('verdict', 'note', 'files', 'bytes', 'seal_sha16'))))
        if r:
            rc = r; break
    for Dn in sorted(CROSS):                                                             # cut 22: no early part outlives the command
        t_ = time.time(); c_ = CROSS.pop(Dn); c_['thread'].join()
        rr.say('CROSS %s JOINED at the end in %.0f s: its early part %s (%s), kept, never published' % (Dn, time.time() - t_, 'OK' if c_.get('ok') else 'NOT OK', c_.get('why', '-')))
    for Dn in sorted(AHEAD):                                                             # cut 13 (d): no maker outlives the command
        t_ = time.time(); AHEAD.pop(Dn).join()
        rr.say('AHEAD %s JOINED at the end in %.0f s (its preparation stays for the next run)' % (Dn, time.time() - t_))
    with open(L(out + '/YEAR_RUN.json'), 'x') as f:
        json.dump({'A': A, 'B': B, 'year': Y, 'l0b': a.year_l0b, 'year_env': yenv, 'year_allow': yallow, 'raw_roll': list(yroll) if yroll else None, 'raw_gaps': ygaps, 'ready': list(yready) if yready else None, 'tag': a.year_tag, 'rc': rc, 'days': rows, 'expect': [a.expect, sha16(a.expect)] if a.expect else None,
                   'lookahead_wait': [x['day'] for x in rows if x.get('note') == 'LOOKAHEAD_WAIT'], 'ended': utc()}, f, indent=1, sort_keys=True)
    rr.say('ONE COMMAND YEAR END rc %d: %d of %d days published (%s)' % (rc, sum(1 for x in rows if x['verdict'] == 'PASS'), len(days),
                                                                          ', '.join('%s %s' % (x['day'], x['verdict']) for x in rows) or 'none'))
    return rc


def dispatch(a):
    """edition 2: --real runs main_real; the options of the real mode are refused in a test run; edition 7: --year runs main_year"""
    if a.year:
        return main_year(a)
    if (a.year_tag or a.first or a.expect or a.year_l0b or a.year_env or a.year_allow or a.year_tardis or a.year_rosters or a.first_day or a.year_raw_gaps
            or a.year_ready or a.year_reader_map):
        raise SystemExit('STOP: --year-tag, --year-l0b, --year-env, --year-allow, --year-tardis, --year-rosters, --first-day, --year-raw-gaps, --year-ready, '
                         '--year-reader-map, --first and --expect are for --year')
    if not a.real and (a.to or a.homes or a.state or a.make_twin_home or a.settings1 or a.settings5 or a.l0b):
        raise SystemExit('STOP: --to, --homes, --state, --make-twin-home, --settings1, --settings5 and --l0b are for --real')
    return main_real(a) if a.real else main(a)


def cli(argv):
    ap = argparse.ArgumentParser()
    ap.add_argument('D'); ap.add_argument('--job', type=int, required=True); ap.add_argument('--out', required=True)
    ap.add_argument('--layers'); ap.add_argument('--only', action='append'); ap.add_argument('--base'); ap.add_argument('--l05-resume'); ap.add_argument('--ref', action='append')
    ap.add_argument('--name'); ap.add_argument('--tag'); ap.add_argument('--tag05'); ap.add_argument('--engine')
    ap.add_argument('--l0-home'); ap.add_argument('--l0-pin'); ap.add_argument('--l05-home'); ap.add_argument('--l05-pin')
    ap.add_argument('--l05-mb', type=int, default=40000); ap.add_argument('--l05-k', type=int, default=10)
    ap.add_argument('--budget', type=int); ap.add_argument('--maxpar', type=int); ap.add_argument('--heavy', type=int); ap.add_argument('--cores', type=int)
    ap.add_argument('--workers', type=int, default=4)
    ap.add_argument('--pack-caps', help='edition 5: P:MB,.. layer 0.5 members register copy with these pack caps')
    ap.add_argument('--l05-members', help='edition 6 (M): <file>@<sha16>, a test copy of layer 0.5\'s members register')
    ap.add_argument('--year', help='edition 7 (Y): the year root Y (its volat_l0b): the days D..--to into it, in order')
    ap.add_argument('--year-tag'); ap.add_argument('--first', action='store_true'); ap.add_argument('--expect')
    ap.add_argument('--year-l0b'); ap.add_argument('--year-env', action='append')                          # cut 2
    ap.add_argument('--year-allow', action='append')                                                       # cut 3
    ap.add_argument('--year-tardis'); ap.add_argument('--year-rosters'); ap.add_argument('--first-day')      # cut 4
    ap.add_argument('--year-raw-gaps'); ap.add_argument('--year-ready'); ap.add_argument('--year-reader-map')  # cut 5
    ap.add_argument('--year-for')                                                                              # cut 8
    ap.add_argument('--no-year-ahead', action='store_true')                                                    # cut 9
    ap.add_argument('--no-year-cross', action='store_true'); ap.add_argument('--year-cross-mb', type=int)   # cut 22
    ap.add_argument('--year-mem-reread', action='store_true', help='cut 28: the pool budget read again before each day\'s plan')
    ap.add_argument('--no-year-order', action='store_true')                                                  # cut 23
    ap.add_argument('--no-year-pack-roll', action='store_true'); ap.add_argument('--year-pack-keep-min', type=int, default=0)   # cut 14
    ap.add_argument('--year-prep-to')                                                                          # cut 15
    ap.add_argument('--year-fill-keys')                                                                        # cut 16
    ap.add_argument('--year-ahead-depth', type=int, default=3); ap.add_argument('--year-ready-workers', type=int, default=12)   # cut 12: the command prepares 3 days ahead itself
    ap.add_argument('--year-first-skip')                                                                       # cut 10
    ap.add_argument('--year-ready-mode', default='make'); ap.add_argument('--year-fire-kinds', default='engine')
    ap.add_argument('--year-remake', action='store_true'); ap.add_argument('--year-remake-test', action='store_true')   # cut 18
    ap.add_argument('--year-remake-lax', default='D1')                                                                 # cut 18
    ap.add_argument('--year-add', action='store_true')                                                                 # cut 19
    ap.add_argument('--fill-aside'); ap.add_argument('--fill-view'); ap.add_argument('--trace', action='store_true'); ap.add_argument('--print', action='store_true')
    ap.add_argument('--pool-env', action='append', help='NAME=VALUE for layer 0\'s pool (edition 2), repeatable')
    ap.add_argument('--mem-table', help='edition 3 (2): member and mb columns; layer 0\'s pool counts each member it names at its mb')
    ap.add_argument('--order-file', help='edition 3 (3): the pool\'s DB2_ORDER_FILE, one member a line')
    ap.add_argument('--store', choices=('raw', 'archive'), default='raw')
    ap.add_argument('--store-dir', help='edition 8 (S): the test\'s own raw store, an absolute folder ending in binance-futures')
    ap.add_argument('--l05-recipe', help='edition 8 (R): <ONE_COMMAND_L05_V1.tsv>@<sha16>: layer 0.5 by ARCH\'s 80-coin recipe')
    ap.add_argument('--split', help='edition 9 (P): <layer 0 list>@<sha16>,<layer 0.5 day-build list>@<sha16>: two pools')
    ap.add_argument('--l0-swap', action='append', help='edition 9 (W): <day>=<version folder>@<its SEAL sha16> in the l0 root')
    ap.add_argument('--equiv', help='edition 9 (Q): <file>@<sha16>: banner fields proven equal (DB2_EQUIV)')
    ap.add_argument('--overlap', help='edition 12 (O): P,P,..: layer 0.5\'s engine beside the second pool; these parts wait for the SEAL')
    ap.add_argument('--l05-env', action='append', help='edition 14 (E): NAME=VALUE into layer 0.5\'s engine\'s environment, last; repeatable')
    ap.add_argument('--early-second', type=float, help='edition 15 (Y): the second pool beside the first, at most N cores until the first ends')
    ap.add_argument('--early-mb', type=int, help='edition 15 (Y): the second pool\'s budget until the first ends')
    ap.add_argument('--mark-only', help='edition 15 (Y): the first pool\'s members whose waits for memory put its mark up (default A6,COIN_C1B,C6)')
    ap.add_argument('--l05-check-k', help='edition 16 (C): FIRE,SPOT: the workers of ARCH\'s fire check and spot raw, run side by side (unset: 3,3)')
    ap.add_argument('--l05-gate', help='edition 17 (G): the engine starts only when this file says GO (STOP: the run stops)')
    ap.add_argument('--l05-gate-s', type=int, help='edition 17 (G): the most seconds the engine waits for GO (default 7200)')
    ap.add_argument('--l05-recipe-late', action='store_true', help='edition 18 (L): --l05-recipe is the base; the day\'s recipe comes with the gate\'s GO')
    ap.add_argument('--to'); ap.add_argument('--real', action='store_true'); ap.add_argument('--homes'); ap.add_argument('--l0b')
    ap.add_argument('--settings1'); ap.add_argument('--settings5'); ap.add_argument('--state', action='store_true'); ap.add_argument('--make-twin-home')
    a = ap.parse_args(argv)
    a.ref = dict(x.split('=', 1) for x in (a.ref or []))
    return a


# ------------------------------------------------------------------------------------------------ the selftest (fake tools, planted roots)
FAKE_DB = r"""import os, sys
POOL_CORES = 10
WORK = os.environ['FAKE_WORK']
EDITIONS = os.environ.get('DB2_EDITIONS') or ''                     # edition 3: as the real day build: the view's name, set by main
REG = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'registers')


def table(path):
    rows = [l.rstrip('\n').split('\t') for l in open(path) if l.strip() and not l.startswith('#')]
    return [dict(zip(rows[0], r)) for r in rows[1:]]


def editions():
    return {r['producer']: r for r in table(EDITIONS)}               # the real one: no view named before main -> FileNotFoundError


def pe_newest():
    out = {}
    for r in table(os.path.join(REG, 'PRODUCER_EDITIONS.tsv')):      # the last row of each producer
        out[r['producer']] = r
    return out


def envpfx():
    return 'DB2_EDITIONS=%s/VIEW_x.tsv DB2_NEW_X=1 FAKE_PP=/aud${FAKE_BASE:+:$FAKE_BASE} ' % os.environ['DB2_VIEWS']


def file_pool2(days, tag, do_file, test, plans, xs, notes, checks, budget, maxpar, heavy, E, csha, eds, SDRV, cores=POOL_CORES, here=None):
    cmd = envpfx() + 'DB2_POOL_CORES=%g ' % float(cores) + '$PY day_build_v%d.py poolrun %d %d %d %d %s >> "$L" 2>&1; r=$?' % (E, 900000, budget, maxpar, heavy, ' '.join("'%s'" % x for x in xs))
    for p in plans:
        for y in p['spec'].split(','):
            P, mb = y.split(':')
            print('MEMBER PLAN %s %s: %s MB (register 1, edition 25 estimate 1), 1.0 cores (x)' % (p['D'], P, mb))
    print('# DB2 (the JUDGE lane): THE POOL: %d days in one job; %s. PAPER F258.' % (len(days), '; '.join('%s %d members' % (p['D'], len(p['members'])) for p in plans)))
    print('CMD ' + cmd[:1500])
    return 0


def opt(a, k):
    return a[a.index(k) + 1] if k in a else None


def main():
    global EDITIONS
    a = sys.argv[1:]
    EDITIONS = os.environ['DB2_VIEWS'] + '/VIEW_x.tsv'
    if a[0] == 'pool':
        ms = opt(a, '--only').split(','); test = opt(a, '--test'); tag = opt(a, '--tag')
        p = dict(D=a[1], members=ms, reuse=[], spec=','.join('%s:%d' % (P, 100 + i) for i, P in enumerate(ms)))
        print('IMPORT GUARD %s: %d members, 0 stops' % (a[1], len(ms)))
        open(os.environ['DB2_VIEWS'] + '/VIEW_x.tsv', 'w').write('v\n')
        return file_pool2([a[1]], tag, '--print' not in a, test, [p], ['|'.join([a[1], tag, test or '-', p['spec'], '-'])], [], [], 30000, 14, 3, 58, 'abc', {}, None, POOL_CORES, None)
    if a[0] == 'poolrun':
        D, tag, test, spec = a[5].split('|')[:4]; day = WORK + '/drivers_%s/r2_l0b/%s' % (test, D)
        assert os.path.isfile(day + '/BUILD_PLAN.tsv') and os.environ['DB2_NEW_X'] == '1'
        sp = os.environ.get('DB2_SPLIT') or ''                                           # edition 9 (P): the split's two pools
        os.makedirs(WORK + '/%s_%s' % (D, test), exist_ok=sp == 'second')
        if sp == 'first' and os.environ.get('FAKE_POOL1_SLOW'):                          # edition 15 (Y): as the real pool, its record before its members
            open(WORK + '/drivers_%s/L0B_EDITIONS_BUILT_%s.tsv' % (test, D), 'w').write('# BUILT\n')
        for y in spec.split(','):
            if not y.startswith('PREP'):
                open(day + '/%s.tsv.gz' % y.split(':')[0], 'w').write('a')
        if sp:
            open(day + '/ARGS_%s.txt' % sp, 'w').write('%s\n%s\n%s\n%s\n' % (a[5], os.environ.get('DB2_EQUIV', '-'), os.environ.get('DB2_DONE_DIR', '-'),
                                                                             os.environ.get('DB2_BARRIER_MARK', '-')))
            if os.environ.get('DB2_DONE_DIR'):                                              # edition 13 (D): as the home's edit (D) would
                open(os.path.join(os.environ['DB2_DONE_DIR'], 'DONE_FAKE_%s' % sp), 'w').write('x\n')
        if sp == 'second':                                                               # edition 15 (Y): what the early second pool got
            ef = os.environ.get('DB2_EARLY_FILE', '-')
            open(day + '/ARGS_second_early.txt', 'w').write('\n'.join([os.environ.get('DB2_EXT_MEMBERS', '-'), ef, '1' if os.path.exists(ef) else '0',
                                                                        os.environ.get('DB2_EARLY_CORES', '-'), os.environ.get('DB2_MARK_READ', '-'),
                                                                        os.environ.get('DB2_EARLY_MB', '-'), os.environ.get('DB2_BARRIER_MARK', '-')]) + '\n')
        if sp == 'first':
            open(day + '/ARGS_first_early.txt', 'w').write('%s\n%s\n' % (os.environ.get('DB2_MARK_ONLY', '-'), os.environ.get('DB2_BARRIER_MARK', '-')))
            if os.environ.get('FAKE_POOL1_SLOW'):
                import time
                time.sleep(float(os.environ['FAKE_POOL1_SLOW']))
        if sp == 'second' and os.environ.get('FAKE_POOL2_SLOW'):                         # edition 12 (O): a second pool that takes its time
            import time
            time.sleep(float(os.environ['FAKE_POOL2_SLOW']))
        if sp == 'second' and os.environ.get('FAKE_POOL2_RC'):                           # edition 18 (L1): a second pool failing before any seal
            return int(os.environ['FAKE_POOL2_RC'])
        if sp == 'first':
            if os.environ.get('FAKE_SPLIT1_DROP'):
                os.remove(day + '/%s.tsv.gz' % os.environ['FAKE_SPLIT1_DROP'])
            print('POOL first done')
            return int(os.environ.get('FAKE_SPLIT1_RC') or 0)
        open(day + '/ARGS.txt', 'w').write('%s\n%s\n%s\n%s\n%s\n' % (a[5], os.environ.get('VOLAT_STORE', 'UNSET'), os.environ.get('FAKE_PE', '-'), os.environ.get('DB2_ORDER_FILE', '-'), os.environ.get('FAKE_PP', '-')))
        if os.environ.get('FAKE_FULL') == '1':                                           # edition 7: a whole test day, its close's log, its trace
            import datetime, hashlib
            ms = [y.split(':')[0] for y in spec.split(',') if not y.startswith('PREP')]
            os.makedirs(day + '/parts'); os.makedirs(day + '/by_coin')
            for P in ms:
                for k in ('manifest', 'inputs'):
                    open(day + '/parts/%s.%s.tsv' % (P, k), 'w').write(k)
                print('MEMBER %s %s END 10:00:00 rc %s in 1.0 s, cpu 1.0 s' % (P, D, os.environ.get('FAKE_RC_' + P, '0')))
            open(day + '/by_coin/BTC.tsv.gz', 'w').write('b')
            ex = [x for x in os.environ.get('FAKE_EXTRA', '').split(',') if x]
            open(day + '/MANIFEST_%s.tsv' % D, 'w').write('# m\nproducer\tedition\n' + ''.join('%s\te\n' % P for P in ms + ex))
            l0b = os.environ.get('DB2_L0B', '-'); prev = (datetime.date(int(D[:4]), int(D[4:6]), int(D[6:])) - datetime.timedelta(1)).strftime('%Y%m%d')
            seen = os.path.exists(os.path.join(l0b, prev, 'SEAL_%s.tsv' % prev))
            open(day + '/YEAR.txt', 'w').write('%s\n%s\n%s\n%s\n%s\n' % (l0b, 'yes' if seen else 'no', os.environ.get('VOLAT_L0B', '-'),
                                                                os.environ.get('VOLAT_STORE', '-'), os.environ.get('VOLAT_PACKS', '-')))
            fs = []
            for dp, ds, ff in os.walk(day):
                fs += [os.path.relpath(os.path.join(dp, f), day) for f in ff]
            sh = lambda p: hashlib.sha256(open(p, 'rb').read()).hexdigest()[:16]
            open(day + '/SEAL_%s.tsv' % D, 'w').write('# era TARDIS; l0b seal x; day %s\npath\tsize\tsha16\n' % D + ''.join(
                '%s\t%d\t%s\n' % (f, os.path.getsize(os.path.join(day, f)), sh(os.path.join(day, f))) for f in sorted(fs)))
            dc = os.environ.get('FAKE_DC', 'pass'); cl = []                               # the close's log as closeday writes it
            for s in ('assemble', 'by coin', 'editions', 'seal', 'seal check', 'day complete', 'compare'):
                r = 1 if s == 'compare' else 0                                           # the compare: no version in force in a year root
                if s == 'day complete':
                    cv, lv, sv = {'pass': ('PASS', 'PASS', 'PASS'), 'lookahead': ('PASS', 'WAIT', 'WAIT'), 'fail': ('FAIL', 'PASS', 'FAIL')}[dc]
                    cl += ['DAY %s: parts 1, rows 9, scanned 1, cached 0; COVERAGE %s (0) STAMPS PASS (0) STREAMS PASS (0)' % (D, cv),
                           'DAY %s: LOOKAHEAD %s (0) IDENTITY PASS (0)' % (D, lv), 'V28 SEAL %s' % sv]
                    r = 0 if dc == 'pass' else 5
                cl.append('CLOSE %s %s rc %d in 0.1 s' % (D, s, r))
                if r:
                    break
            open(WORK + '/%s_%s/JOB%s_CLOSE.log' % (D, test, a[1]), 'w').write('\n'.join(cl) + '\n')
            ad = os.environ.get('DB2_AUDIT_DIR')
            if ad:                                                                       # the trace as db2_audit_v1 writes it
                with open(os.path.join(ad, 'open_%d.tsv' % os.getpid()), 'a') as f:
                    for P in ms:
                        f.write('%s_%s\t%d\tw\t%s/%s.tsv.gz\n' % (P, D, os.getpid(), day, P))
                        if seen:
                            f.write('%s_%s\t%d\tr\t%s/%s/SEAL_%s.tsv\n' % (P, D, os.getpid(), l0b, prev, prev))
                        if os.environ.get('FAKE_TRACE_BAD'):
                            f.write('%s_%s\t%d\tr\t%s/%s/A1.tsv.gz\n' % (P, D, os.getpid(), os.environ['FAKE_TRACE_BAD'], prev))
                        if os.environ.get('FAKE_TRACE_W'):                               # cut 3: a write in a cache folder
                            f.write('%s_%s\t%d\tw\t%s/A1day_%s_x.pkl.gz\n' % (P, D, os.getpid(), os.environ['FAKE_TRACE_W'], D))
        elif os.environ.get('FAKE_NOSEAL') != '1':
            open(day + '/SEAL_%s.tsv' % D, 'w').write('s')
            if sp == 'second' and os.environ.get('FAKE_CLOSE_SLOW'):                       # edition 11 (S2): a close whose checks go on after the seal
                import time
                open(WORK + '/%s_%s/JOB%s_CLOSE.log' % (D, test, a[1]), 'a').write('CLOSE %s seal check rc 0 in 0.1 s\n' % D)
                time.sleep(float(os.environ['FAKE_CLOSE_SLOW']))
                open(day + '/CLOSE_ENDED.txt', 'w').write('%.3f' % time.time())
                return int(os.environ.get('FAKE_CLOSE_RC') or 0)
        reg = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'registers'); os.makedirs(reg, exist_ok=True)
        open(os.path.join(reg, 'DAY_COMPLETE_%s_%s.tsv' % (D, test)), 'x').write('dc')
        print('POOL done')
        return 0
    return 2


if __name__ == '__main__':
    sys.exit(main())
"""
FAKE_SEAL = r"""import hashlib, os, sys
a = sys.argv[1:]; D = a[1]; root = a[a.index('--root') + 1]; d = os.path.join(root, D)
rows = [l.rstrip('\n').split('\t') for l in open(os.path.join(d, 'SEAL_%s.tsv' % D)) if l.strip() and not l.startswith('#') and not l.startswith('path\t')]
bad = [r[0] for r in rows if not os.path.isfile(os.path.join(d, r[0])) or hashlib.sha256(open(os.path.join(d, r[0]), 'rb').read()).hexdigest()[:16] != r[2]]
print('SEAL OK' if not bad else 'CHANGED ' + ' '.join(bad)); sys.exit(1 if bad else 0)
"""
FAKE_READER = r"""import os
PACK_DIR = 'book_ticker_v2'; STREAM = 'book_ticker'
STORE = os.environ.get('VOLAT_STORE') or os.environ['FAKE_ARCHIVE']


def path_of(store, symbol, D):
    return '%s/%s_%s_%s-%s-%s.csv.gz' % (store, STREAM, symbol, D[:4], D[4:6], D[6:])


def pack_fresh(out, p):
    return os.path.exists(out) and open(out).read() == os.path.basename(p)
"""
FAKE_OK = "import sys\nprint('FAKE OK', sys.argv[1:])\nprint('ROWS COMPARE x: 1 SAME, 0 DIFFERENT, 0 MISSING')\nprint('L05 COMPARE x: 1 SAME, 0 DIFFERENT, 0 MISSING, 0 EXTRA of 1')\n"
FAKE_WORDS = "import sys\nopen(sys.argv[4], 'w').write('pkl')\nprint('WORDS PRE', sys.argv[1:])\n"
FAKE_FILL = r"""import os, sys
a = sys.argv[1:]
if a[0] == 'view':
    os.makedirs(a[3])
else:
    open(a[4], 'x').write(open(a[1]).read().replace(a[2], a[3]))
"""
FAKE_ENG = r"""import os, re, sys
a = sys.argv[1:]; D, tag = a[1], a[2]
day = os.path.realpath(os.path.join(os.environ['L05_L0B'], D)); pin = os.path.join(os.environ['L05_RUNS'], '%s_%s' % (D, tag), 'l0pin', D)
if not re.match(r'%s_r\d+$' % D, os.path.basename(day)) or not os.path.exists(day + '/SEAL_%s.tsv' % D):
    print('FAIL L0B_FINAL %s is not a pointer to a sealed version' % day); sys.exit(3)
v = os.path.join(os.environ['L05_HOME'], '%s_%s' % (D, tag)); os.makedirs(v)
open(v + '/SAW.txt', 'w').write('%s\n%s\n%s\n%s\n%s\n' % (day, os.path.realpath(pin), a[a.index('--only') + 1], os.environ['L05_VIEWS'], a[a.index('--members') + 1]))
open(v + '/SEAL_%s.tsv' % D, 'w').write('s')
print('ENGINE', a)
"""
FAKE_LYR = r"""import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); CODE = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(CODE, 'lyr_parts_v1'))
import lyr_parts as LP
import numpy as np


def opt(a, k, d=None):
    return a[a.index(k) + 1] if k in a else d


def val(D, fam):
    return np.arange(6, dtype=np.int64) * 3 + int(D) % 97 + sum(map(ord, fam))


def version(home, D, layer, rows, carry):
    os.makedirs(home, exist_ok=True)
    tag = LP.next_version(home, D); tmp = os.path.join(home, '%s_%s.tmp' % (D, tag)); os.makedirs(tmp); out = []
    for fam, meta in rows:
        ps, k = LP.write_part(tmp, layer, fam, {'v': val(D, fam)}, dict(meta, family=fam), 'fake', 'ed', 'st', 's16', [('x', D, '-')])
        out.append((fam, ps, k, '%s_%s/parts/%s' % (D, tag, fam), 6))
    prev = LP.day_final(home, D)
    if carry and prev:
        have = {r[0] for r in out}
        out += [(f, r['seal16'], r['key16'], r['where'], r['rows']) for f, r in LP.read_manifest(prev, D).items() if f not in have]
    LP.write_manifest(tmp, layer, D, out); LP.write_health(tmp, layer, D, [('H', 'X', 'PASS', 0, '', '')])
    fin = tmp[:-4]; os.rename(tmp, fin); LP.seal_day(fin, layer, D, 'fake'); LP.check_day(home, D, fin); LP.set_pointer(home, D, os.path.basename(fin))
    return fin


def sealed(root, D):
    assert os.path.exists(os.path.join(root, D, 'SEAL_%s.tsv' % D)), 'no sealed %s in %s' % (D, root)
    return os.path.realpath(os.path.join(root, D))


def days_of(A, B):
    import datetime as dt
    x = dt.date(int(A[:4]), int(A[4:6]), int(A[6:])); y = dt.date(int(B[:4]), int(B[4:6]), int(B[6:]))
    return [(x + dt.timedelta(i)).strftime('%Y%m%d') for i in range((y - x).days + 1)]


def main(prog, a):
    cmd, A = a[0], a[1]; B = a[2] if len(a) > 2 and not a[2].startswith('--') else A
    print('FAKE_RUN ' + json.dumps({'prog': prog, 'argv': a, 'v7': os.environ.get('L1_V7_DIR')}), flush=True)
    if os.environ.get('FAKE_FAIL') == prog:
        return 1
    if os.environ.get('FAKE_SKIP') == prog:
        return 0
    for D in days_of(A, B):
        if os.environ.get('FAKE_SKIP_DAY') != prog + ':' + D:
            one(prog, cmd, D, a)
    return 0


def one(prog, cmd, D, a):
    if prog == 'L1_twin' and cmd == 'prove':
        sealed(opt(a, '--home'), D); sealed(opt(a, '--old'), D); print('TWIN %s SAME' % D); print('TWIN PROVE %s..%s: 1 of 1 days SAME in 0 s' % (D, D)); return 0
    home = opt(a, '--home'); fams = [f for f in (opt(a, '--families') or '').split(',') if f]
    if prog == 'L1_v9':
        l0 = sealed(opt(a, '--l0b'), D)
        i33 = [l.split('\t')[10] for l in open(opt(a, '--settings')) if l.startswith('I33\t')][0]
        rows = [('FIRE', {'l0': l0, 'i33': i33})]
        for f in fams or ['A1', 'C1']:
            rows += [('READ.' + f, {}), ('EDGE.' + f, {}), ('WORD.' + f, {})]
        version(home, D, 'L1', rows, bool(fams))
    elif prog == 'L1_notes':
        version(home, D, 'L1', [('NOTE', {})], True)
    elif prog == 'L1_win':
        sealed(opt(a, '--l0b'), D); fin = LP.day_final(home, D)
        fs = fams or sorted(m[5:] for m in LP.read_manifest(fin, D) if m.startswith('READ.'))
        version(home, D, 'L1', [('WIN.' + f, {}) for f in fs], True)
    elif prog == 'L1_twin':
        fin = LP.day_final(opt(a, '--l1'), D); assert fin
        tag = LP.next_version(home, D); v = os.path.join(home, '%s_%s' % (D, tag)); os.makedirs(v)
        open(v + '/FROM.txt', 'w').write(fin); open(v + '/SEAL_%s.tsv' % D, 'w').write('s'); LP.set_pointer(home, D, os.path.basename(v))
    elif prog == 'L2_v4':
        t = sealed(opt(a, '--l1'), D)
        version(home, D, 'L2', [('FIRE', {'from': open(t + '/FROM.txt').read()}), ('MEMB', {})], False)
    elif prog == 'L4_v4':
        l0 = sealed(opt(a, '--l0b'), D)
        version(home, D, 'L4', [('FRAME', {'l0': l0})] + [(f, {}) for f in fams or ['Q', 'CP']], bool(fams))
    elif prog == 'L5_v4':
        sealed(opt(a, '--l2'), D); sealed(opt(a, '--l4'), D)
        version(home, D, 'L5', [(f, {}) for f in ('DP', 'DC', 'TC', 'REC')], False)
    elif prog == 'L5_slice':
        sealed(opt(a, '--l1'), D); sealed(opt(a, '--l1w'), D); sealed(opt(a, '--l4'), D); sealed(home, D)
        version(home, D, 'L5', [('SLP', {}), ('SLC', {})], True)
    return 0
"""


def fake_progs(code):
    """the fake programs at the PROGS paths (each FAKE_LYR with its name) and the real lyr_parts; -> {key: (rel, sha16)}"""
    lp = next((p for p in (L(CODE) + '/lyr_parts_v1/lyr_parts.py', os.path.join(os.path.dirname(ME), '..', 'code', 'lyr_parts_v1', 'lyr_parts.py'),
                           os.path.join(os.path.dirname(ME), 'lyr_parts.py')) if os.path.isfile(p)), None)
    if not lp:
        raise SystemExit('SELFTEST: no lyr_parts.py to plant')
    os.makedirs(code + '/lyr_parts_v1'); shutil.copy(lp, code + '/lyr_parts_v1/lyr_parts.py')
    os.makedirs(code + '/fake_lyr'); open(code + '/fake_lyr/fake_lyr.py', 'w').write(FAKE_LYR)
    pins = {'lyr_parts': (PROGS['lyr_parts'][0], sha16(code + '/lyr_parts_v1/lyr_parts.py'))}
    for k, (rel, _) in PROGS.items():
        if k == 'lyr_parts':
            continue
        p = code + '/' + rel; os.makedirs(os.path.dirname(p), exist_ok=True)
        open(p, 'w').write("import os, sys\nsys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'fake_lyr'))\n"
                           "import fake_lyr\nsys.exit(fake_lyr.main(%r, sys.argv[1:]))\n" % k)
        pins[k] = (rel, sha16(p))
    return pins


def planted(t):
    """the planted world: roots, homes in force (built by the fakes), the layer 0 and 0.5 homes; -> (constants, D, pins)"""
    s = t + '/wd/judge_scratch'; v0 = t + '/wd/volat_l0b'; v5 = t + '/wd/volat_l05'; r = t + '/repo'; w = t + '/wd'
    W = lambda p, x: (os.makedirs(os.path.dirname(p), exist_ok=True), open(p, 'w').write(x))
    c = dict(S=s, R=r, VOLAT_L0B=v0, VOLAT_L05=v5, L0H=r + '/L0_v1', L05H=r + '/L05_v3', T=r + '/tools', CODE=r + '/code',
             SETTINGS_L1=r + '/registers/SETTINGS_L1_V6.tsv', V7_DIR=r + '/v7', ARCHIVE=t + '/archive', VIEWS=s + '/work_DB2/editions/views',
             LYR={'L1': w + '/mod/L1', 'L1T': w + '/old/L1', 'L2': w + '/mod/L2', 'L4': w + '/mod/L4', 'L5': w + '/mod/L5'},
             SB_REUSE=(s + '/sb1', s + '/sb2', s + '/RANGE.txt'), CACHES=((s + '/cache1', 'srccache'),), CLONE=['cp', '-R'],
             POOL_ENV=[(k, v.replace(S, s)) for k, v in POOL_ENV])
    D = '20261005'
    for d in ('20261004', D):
        dd = '%s-%s-%s' % (d[:4], d[4:6], d[6:])
        for k in ('book_ticker', 'quotes', 'trades'):
            W(s + '/build/raw/binance-futures/%s_ETHUSDT_%s.csv.gz' % (k, dd), 'x'); W(t + '/archive/%s_ETHUSDT_%s.csv.gz' % (k, dd), 'x')
        W(s + '/packs_l0b/book_ticker_v2/ETHUSDT/%s.npz' % d, 'book_ticker_ETHUSDT_%s.csv.gz' % dd)
        W(v0 + '/%s_r8/SEAL_%s.tsv' % (d, d), 's'); W(v0 + '/%s_r8/A1.tsv.gz' % d, 'a'); os.symlink('%s_r8' % d, v0 + '/' + d)
        W(v5 + '/%s_v13/SEAL_%s.tsv' % (d, d), 's'); os.symlink('%s_v13' % d, v5 + '/' + d)
    os.makedirs(v0 + '/_r2roots/%s_r8' % D); os.symlink('../../%s_r8' % D, v0 + '/_r2roots/%s_r8/%s' % (D, D))
    W(s + '/RANGE.txt', '20260721 20261006\n'); os.makedirs(s + '/sb1'); os.makedirs(s + '/sb2'); W(s + '/cache1/x', 'c')
    W(s + '/work_LV5/fill/E1_k/20260925.pkl.gz', 'live'); W(s + '/aside/E1_k/20261004.pkl.gz', 'old')
    os.makedirs(s + '/work_DB2')
    for h in (c['L0H'], c['L05H']):
        W(h + '/MANIFEST.tsv', 'm %s\n' % h); W(h + '/ENV.tsv', 'name\tvalue\twhy\nX_CODE\t%s/value_audit/code\tx\n' % h)
    c0 = c['L0H'] + '/value_audit/code'; W(c0 + '/day_build_v58.py', FAKE_DB); W(c0 + '/compare_rows_v1.py', FAKE_OK)
    W(c0 + '/prod_reader_book_ticker_v2.py', FAKE_READER); os.makedirs(c['L0H'] + '/value_audit/registers')
    W(c['L0H'] + '/value_audit/registers/PRODUCER_EDITIONS.tsv', '# reg\ninstall_no\tproducer\tstatus\tkind\n1\tA1\tIN\t-\n2\tB9\tIN\t-\n3\tPREP_X\tIN\tprep\n4\tB9\tOUT\t-\n')
    W(c['L0H'] + '/value_audit/code/l0b_seal_v1.py', FAKE_SEAL)                           # edition 7
    h5 = c['L05H']; os.makedirs(h5 + '/value_audit/code')
    W(h5 + '/drivers/work_ARCH/registers/L05_MEMBERS_V13P_ARCH.tsv', '# x\nproducer\tpath\tmem_mb\tcap_s\tserve\tnote\test_s\tpack_cap_mb\n'
      'A1\tPASS\t1\t1\ta\t-\t1\t-\nLEVELS\tPASS\t1\t1\tb fill=%s/work_LV5/fill ro=/y\t-\t1\t-\n' % s)   # edition 5: the register's 8 columns
    for f in ('drivers/work_ARCH/L05_SCHEDULE_V9.tsv', 'drivers/work_BED/l05/PRODUCER_EDITIONS_VIEW_TO_328.tsv', 'value_audit/registers/L05_DELAYS_V4.tsv'):
        W(h5 + '/' + f, 'x\n')
    W(h5 + '/drivers/work_ARCH/DAYS_CHAIN_V1.tsv', 'day\tx\troot\n%s\t-\t/for/root\n' % D)
    W(h5 + '/' + ENGINE_REL, FAKE_ENG); W(h5 + '/team/ARCH/tools/bed_words_arch_v3.py', FAKE_WORDS)
    W(c['T'] + '/sandbox_copies_v1.py', FAKE_OK); W(c['T'] + '/compare_l05_v1.py', FAKE_OK); W(c['T'] + '/fill_view_v1.py', FAKE_FILL)
    W(c['SETTINGS_L1'], '# settings\nsetting\tpart\tone_row_per\tvalue\tvariants\told_names\tnote\tinput\tproducer\tmatch\tkey\targ\n'
      'S01\tL1_READ\tx\tx\t\t\t\t-\t-\t-\t-\t-\nI33\tINPUT\tinput\tthe fire view\t\t\t\tFIRE_VIEW\t-\tROOT\t%s\tFIRES_{D}.tsv\n' % v5)
    W(c['V7_DIR'] + '/prod_L1_v7_arch.py', '# v7\n')
    os.environ['FAKE_WORK'] = s + '/work_DB2'; os.environ['FAKE_ARCHIVE'] = t + '/archive'
    pins = fake_progs(c['CODE'])
    env = dict(os.environ, L1_V7_DIR=c['V7_DIR'])
    P = lambda k, *x: subprocess.run([sys.executable, '-B', c['CODE'] + '/' + pins[k][0]] + list(x), env=env, stdout=subprocess.DEVNULL, check=True)
    for d in ('20261004', D):                                                             # the homes in force, built by the fakes
        P('L1_v9', 'range', d, '--l0b', v0, '--home', c['LYR']['L1'], '--settings', c['SETTINGS_L1'])
        P('L1_notes', 'range', d, '--home', c['LYR']['L1']); P('L1_win', 'range', d, '--l0b', v0, '--home', c['LYR']['L1'])
        P('L1_twin', 'range', d, '--l1', c['LYR']['L1'], '--home', c['LYR']['L1T'])
        P('L2_v4', 'range', d, '--l1', c['LYR']['L1T'], '--home', c['LYR']['L2'], '--no-state')
        P('L4_v4', 'range', d, '--l0b', v0, '--home', c['LYR']['L4'])
        P('L5_v4', 'range', d, '--l2', c['LYR']['L2'], '--l4', c['LYR']['L4'], '--home', c['LYR']['L5'])
        P('L5_slice', 'range', d, '--home', c['LYR']['L5'], '--l1', c['LYR']['L1T'], '--l1w', c['LYR']['L1'], '--l4', c['LYR']['L4'])
    os.makedirs(c['LYR']['L5'] + '/%s_r9.tmp' % D)                                        # a failed build's folder in force: left out
    return c, D, pins


def year_units(t, c, ok):
    """edition 7 (Y): the year mode on the planted world (its fake day build, FAKE_FULL=1: whole test days, the close's log, the trace)"""
    import year_l0_v2 as YL
    W = lambda p, x: (os.makedirs(os.path.dirname(p), exist_ok=True), open(p, 'w').write(x))
    pin0 = sha16(c['L0H'] + '/MANIFEST.tsv'); D1, D2, D3 = '20261004', '20261005', '20261006'
    for d in ('20261003', D1, D2, D3):                                                    # cut 2: the year's store is its own, every day planted
        dd = '%s-%s-%s' % (d[:4], d[4:6], d[6:])
        for k in ('book_ticker', 'quotes', 'trades'):
            p = c['S'] + '/year52/build_raw/binance-futures/%s_ETHUSDT_%s.csv.gz' % (k, dd)                   # cut 2: the year's store
            if not os.path.exists(p):
                W(p, 'x')
        q = c['S'] + '/year52/packs/book_ticker_v2/ETHUSDT/%s.npz' % d
        if not os.path.exists(q):
            W(q, 'book_ticker_ETHUSDT_%s.csv.gz' % dd)
    Y = c['S'] + '/work_LAYERS/year52'; l0b0 = listing(c['VOLAT_L0B'])
    YS = c['S'] + '/year52/build_raw/binance-futures'; YP = c['S'] + '/year52/packs'
    YE = ['--year-l0b', 'l0b', '--year-env', 'VOLAT_STORE=' + YS, '--year-env', 'VOLAT_PACKS=' + YP, '--year-env', 'DB2_PACKS_ROOT=' + YP]
    Yc = lambda *x: cli([D1, '--job', '11200', '--l0-pin', pin0, '--layers', '0'] + YE + list(x))
    one = lambda job, Y_, o, *x: dispatch(cli([D1, '--job', job, '--l0-pin', pin0, '--layers', '0', '--to', D1, '--year', Y_, '--year-tag', 'r52', '--first',
                                               '--out', o] + YE + list(x)))
    pub = lambda Y_, d: YL.published(Y_, d, 'l0b')
    lg = lambda o: open(o + '/RUN.log').read()
    os.environ['FAKE_FULL'] = '1'
    try:
        o = t + '/y_a'
        rc = dispatch(Yc('--to', D3, '--year', Y, '--year-tag', 'r52', '--first', '--out', o)); x = lg(o)
        y1 = open(c['S'] + '/work_DB2/drivers_y11200261004/r2_l0b/%s/YEAR.txt' % D1).read().split('\n')
        y2 = open(c['S'] + '/work_DB2/drivers_y11200261005/r2_l0b/%s/YEAR.txt' % D2).read().split('\n')
        ok.append(('edition 7 (Y): three year days in order: each built by the test path with DB2_L0B and VOLAT_L0B = the year root, '
                   'published as <D>_r52 with its pointer, its row PASS; day 2 saw day 1 published in the year root, day 1 saw none; volat_l0b untouched',
                   rc == 0 and [pub(Y, d) for d in (D1, D2, D3)] == [os.path.realpath(Y + '/l0b/%s_r52' % d) for d in (D1, D2, D3)]
                   and [r['verdict'] for r in YL.rows(Y)] == ['PASS', 'PASS', 'PASS'] and y1[0] == Y + '/l0b' and y1[1] == 'no' and y2[1] == 'yes'
                   and y1[2] == Y + '/l0b' and listing(c['VOLAT_L0B']) == l0b0 and 'ONE COMMAND YEAR END rc 0: 3 of 3 days published' in x
                   and not os.path.exists(Y + '/volat_l0b')))
        ok.append(('cut 2: the pool and its members had the year\'s raw store and packs (VOLAT_STORE, VOLAT_PACKS), the preflight found the raw files there',
                   y1[3] == YS and y1[4] == YP and 'the year\'s store and packs DB2_PACKS_ROOT=%s, VOLAT_PACKS=%s, VOLAT_STORE=%s' % (YP, YP, YS) in lg(o + '/' + D1)))
        x1 = lg(o + '/' + D1)
        ok.append(('edition 7 (Y): the verdict expects the plan\'s members without the prep (PREP_X): A1; the close\'s six steps rc 0, its compare '
                   'said and not judged; both seal checks run; no compare with a day in force',
                   'VERDICT %s PASS: 1 expected members' % D1 in x1 and 'CLOSE %s PASS: assemble rc 0' % D1 in x1 and 'compare rc 1: not judged' in x1
                   and 'STEP seal check in the year root' in x1 and 'SEAL OK' in open(o + '/%s/SEAL_CHECK_Y.txt' % D1).read() and 'STEP compare layer 0' not in x1))
        ok.append(('edition 7 (Y): the year\'s first day traced (ARCH (3)): its isolation PASS; the next days (no --trace) not traced',
                   'TRACED (ARCH (3))' in x1 and last_line(o + '/%s/ISOLATION.txt' % D1, 'ISOLATION').endswith(': PASS')
                   and 'ISOLATION %s/%s/audit_l0' % (o, D1) in x1 and 'STEP isolation' not in lg(o + '/' + D2) and 'STEP isolation' not in lg(o + '/' + D3)))
        rc = dispatch(Yc('--to', D1, '--year', Y, '--year-tag', 'r53', '--first', '--out', t + '/y_b'))
        ok.append(('edition 7 (Y): a day already published is not built again (rc 6, nothing new)', rc == 6
                   and 'is published in %s already' % Y in lg(t + '/y_b') and len(YL.rows(Y)) == 3))
        Y2 = c['S'] + '/work_LAYERS/year52b'
        rc = dispatch(cli([D2, '--job', '11201', '--l0-pin', pin0, '--layers', '0', '--to', D2, '--year', Y2, '--year-tag', 'r52', '--out', t + '/y_c'] + YE))
        ok.append(('edition 7 (Y): a day whose day before is not published STOPS before anything is built', rc == 6
                   and 'the day before, %s, is not published' % D1 in lg(t + '/y_c') and not os.path.exists(c['S'] + '/work_DB2/drivers_y11201261005')))
        os.environ['FAKE_RC_A1'] = '1'
        try:
            Y3 = c['S'] + '/work_LAYERS/year52c'
            rc = dispatch(cli([D1, '--job', '11202', '--l0-pin', pin0, '--layers', '0', '--to', D2, '--year', Y3, '--year-tag', 'r52', '--first', '--out', t + '/y_d'] + YE))
        finally:
            os.environ.pop('FAKE_RC_A1', None)
        ok.append(('edition 7 (Y): a member rc 1: the verdict FAILS, nothing published, the row FAIL, the range stops at that day', rc == 5
                   and pub(Y3, D1) is None and [r['verdict'] for r in YL.rows(Y3)] == ['FAIL'] and 'MEMBER A1: rc 1' in lg(t + '/y_d/' + D1)
                   and not os.path.exists(t + '/y_d/' + D2)))
        os.environ['FAKE_EXTRA'] = 'Z9'
        try:
            rc = one('11203', c['S'] + '/work_LAYERS/year52d', t + '/y_e')
        finally:
            os.environ.pop('FAKE_EXTRA', None)
        ok.append(('edition 7 (Y): a manifest naming a member more than expected FAILS the verdict', rc == 5 and 'Z9 more' in lg(t + '/y_e/' + D1)))
        open(t + '/EXPECT.txt', 'w').write('# the warm-up list\nA1\nB9\n')
        Y5 = c['S'] + '/work_LAYERS/year52e'
        rc = one('11204', Y5, t + '/y_f', '--expect', t + '/EXPECT.txt')
        ok.append(('edition 7 (Y): --expect names a member the day did not build (B9): FAIL, not published', rc == 5 and pub(Y5, D1) is None
                   and 'FILE B9.tsv.gz: missing' in lg(t + '/y_f/' + D1)))
        os.environ['FAKE_DC'] = 'fail'
        try:
            Y6 = c['S'] + '/work_LAYERS/year52f'
            rc = one('11206', Y6, t + '/y_g')
        finally:
            os.environ.pop('FAKE_DC', None)
        ok.append(('edition 7 (Y): the day sealed, its day check FAIL (COVERAGE, as job 11130\'s close): the close FAILS, nothing published, the row FAIL',
                   rc == 5 and pub(Y6, D1) is None and 'CLOSE %s day complete: rc 5' % D1 in lg(t + '/y_g/' + D1)
                   and [r['verdict'] for r in YL.rows(Y6)] == ['FAIL'] and 'its close' in lg(t + '/y_g/' + D1)))
        os.environ['FAKE_DC'] = 'lookahead'
        try:
            Y7 = c['S'] + '/work_LAYERS/year52g'
            rc = one('11207', Y7, t + '/y_h')
        finally:
            os.environ.pop('FAKE_DC', None)
        ok.append(('edition 7 (Y): the day check\'s only verdict not PASS LOOKAHEAD WAIT: published as the real close passes it, the note '
                   'LOOKAHEAD_WAIT in its row and YEAR_RUN.json', rc == 0 and pub(Y7, D1) is not None and YL.rows(Y7)[0]['note'] == 'LOOKAHEAD_WAIT'
                   and 'LOOKAHEAD WAIT (PART W needs D+1)' in lg(t + '/y_h/' + D1) and json.load(open(t + '/y_h/YEAR_RUN.json'))['lookahead_wait'] == [D1]))
        os.environ['FAKE_TRACE_BAD'] = c['VOLAT_L0B']
        try:
            Y8 = c['S'] + '/work_LAYERS/year52h'
            rc = one('11208', Y8, t + '/y_i')
        finally:
            os.environ.pop('FAKE_TRACE_BAD', None)
        ok.append(('edition 7 (Y): the first day\'s trace shows a read of the root in force: the isolation FAILS, nothing published, the row FAIL',
                   rc == 5 and pub(Y8, D1) is None and ('READ %s/20261003/A1.tsv.gz by A1_%s' % (c['VOLAT_L0B'], D1)) in open(t + '/y_i/%s/ISOLATION.txt' % D1).read()
                   and [r['verdict'] for r in YL.rows(Y8)] == ['FAIL']))
        YC = '/y52_unit_%d/cache_l0b' % os.getpid()                                      # cut 3: a path outside the planted world (never made: the
                                                                                         # fake only traces the write), as the planted world under /tmp or
                                                                                         # /var/folders is always allowed by year_isolation_v2 (ALWAYS)
        os.environ['FAKE_TRACE_W'] = YC + '/levels_v4_inputs'
        try:
            Y9 = c['S'] + '/work_LAYERS/year52i'; rc9 = one('11209', Y9, t + '/y_j')
            Y10 = c['S'] + '/work_LAYERS/year52j'; rc10 = one('11210', Y10, t + '/y_k', '--year-allow', YC)
        finally:
            os.environ.pop('FAKE_TRACE_W', None)
        ok.append(('cut 3: a member\'s write in the year\'s cache folder: without --year-allow the isolation FAILS, nothing published; with '
                   '--year-allow <the year\'s cache_l0b> the day passes, is published, the folder in the log and YEAR_RUN.json',
                   rc9 == 5 and pub(Y9, D1) is None and ('WRITE (w) %s/levels_v4_inputs/A1day_%s_x.pkl.gz by A1_%s' % (YC, D1, D1)) in open(t + '/y_j/%s/ISOLATION.txt' % D1).read()
                   and rc10 == 0 and pub(Y10, D1) is not None and json.load(open(t + '/y_k/YEAR_RUN.json'))['year_allow'] == [YC]
                   and last_line(t + '/y_k/%s/ISOLATION.txt' % D1, 'ISOLATION').endswith(': PASS')
                   and 'the members may write in %s (--year-allow)' % YC in lg(t + '/y_k')))
        import shutil                                                                    # cut 4: the raw roll, the real tool beside
        rt = os.path.normpath(os.path.join(os.path.dirname(ME), '..', 'raw_v2'))   # v45
        TA = t + '/tardis4'; RO = t + '/for4/knowledge/roster'; S4 = c['S'] + '/year52d'; YS4 = S4 + '/build_raw/binance-futures'; YP4 = S4 + '/packs_l0b'
        for v_ in ('binance-futures', 'hyperliquid'):
            os.makedirs(TA + '/' + v_, exist_ok=True)
        hd = 'rank,coin,binance_symbol,cg_id,name,market_cap_usd,cap_stamp,vol_rank_prev_week,onboard_date\n'
        for wk in ('20260928', '20261005'):
            W(RO + '/ROSTER_%s.csv' % wk, '# planted\n' + hd + '1,ETH,ETHUSDT,e,E,1,s,1,2019-11-27\n')
        import gzip as _gz
        for k_ in range(0, 5):
            d_ = shift('20261003', k_); dd_ = '%s-%s-%s' % (d_[:4], d_[4:6], d_[6:])
            for s_ in ('book_snapshot_25', 'book_ticker', 'quotes', 'trades', 'liquidations', 'derivative_ticker'):
                if (s_, d_) == ('quotes', '20261005') and os.environ.get('FAKE_RAW_HOLE'):
                    continue
                open(TA + '/binance-futures/%s_ETHUSDT_%s.csv.gz' % (s_, dd_), 'wb').write(_gz.compress(('%s %s' % (s_, d_)).encode(), mtime=0))
            open(TA + '/hyperliquid/derivative_ticker_ETH_%s.csv.gz' % dd_, 'wb').write(_gz.compress(b'hl', mtime=0))
            W(YP4 + '/book_ticker_v2/ETHUSDT/%s.npz' % d_, 'book_ticker_ETHUSDT_%s.csv.gz' % dd_)
        YE4 = ['--year-l0b', 'l0b', '--year-env', 'VOLAT_STORE=' + YS4, '--year-env', 'VOLAT_PACKS=' + YP4, '--year-env', 'DB2_PACKS_ROOT=' + YP4]
        R4 = ['--year-tardis', TA, '--year-rosters', RO, '--first-day', '20261003']
        Y12 = c['S'] + '/work_LAYERS/year52l'
        rc12 = dispatch(cli([D1, '--job', '11212', '--l0-pin', pin0, '--layers', '0', '--to', D2, '--year', Y12, '--year-tag', 'r52', '--first', '--out', t + '/y_l'] + YE4 + R4))
        x12 = lg(t + '/y_l/' + D1); x12b = lg(t + '/y_l/' + D2)
        ok.append(('cut 4: the raw roll as each day\'s step (0): two days built from a store that held nothing, the real tool (%s, whose own units '
                   'plant a source that can not be listed) named every file, RAWROLL and RAWCHECK PASS in each day\'s log before its preflight, YEAR_RUN.json names it'
                   % sha16(rawroll_path()), rc12 == 0 and 'RAWCHECK %s PASS' % D1 in x12 and 'RAWCHECK %s PASS' % D2 in x12b
                   and x12.index('STEP raw roll') < x12.index('STEP pack probe') and os.path.isfile(YS4 + '/book_ticker_ETHUSDT_2026-10-05.csv.gz')
                   and json.load(open(t + '/y_l/YEAR_RUN.json'))['raw_roll'] == [TA, RO, '20261003'] and pub(Y12, D2) is not None))
        os.environ['FAKE_RAW_HOLE'] = '1'
        try:
            for f_ in os.listdir(TA + '/binance-futures'):
                if f_.startswith('quotes_ETHUSDT_2026-10-05'):
                    os.rename(TA + '/binance-futures/' + f_, TA + '/' + f_ + '.aside')
            S5 = c['S'] + '/year52e'; YE5 = [z.replace(S4, S5) for z in YE4]
            for k_ in range(0, 5):
                d_ = shift('20261003', k_); W(S5 + '/packs_l0b/book_ticker_v2/ETHUSDT/%s.npz' % d_, 'book_ticker_ETHUSDT_%s-%s-%s.csv.gz' % (d_[:4], d_[4:6], d_[6:]))
            Y13 = c['S'] + '/work_LAYERS/year52m'
            rc13 = dispatch(cli([D1, '--job', '11213', '--l0-pin', pin0, '--layers', '0', '--to', D1, '--year', Y13, '--year-tag', 'r52', '--first', '--out', t + '/y_m'] + YE5 + R4))
            for f_ in os.listdir(TA + '/binance-futures'):                               # v45: then a hole on D itself (quotes of 4 Oct)
                if f_.startswith('quotes_ETHUSDT_2026-10-04'):
                    os.rename(TA + '/binance-futures/' + f_, TA + '/' + f_ + '.aside')
            S45 = c['S'] + '/year52v45'; YE45 = [z.replace(S4, S45) for z in YE4]
            for k_ in range(0, 5):
                d_ = shift('20261003', k_); W(S45 + '/packs_l0b/book_ticker_v2/ETHUSDT/%s.npz' % d_, 'book_ticker_ETHUSDT_%s-%s-%s.csv.gz' % (d_[:4], d_[4:6], d_[6:]))
            Y45 = c['S'] + '/work_LAYERS/year52v45y'
            rc45 = dispatch(cli([D1, '--job', '11299', '--l0-pin', pin0, '--layers', '0', '--to', D1, '--year', Y45, '--year-tag', 'r52', '--first', '--out', t + '/y_v45'] + YE45 + R4))
        finally:
            os.environ.pop('FAKE_RAW_HOLE', None)
            for f_ in os.listdir(TA):                                                    # cut 5: the hole put back for the next units
                if f_.endswith('.aside'):
                    os.rename(TA + '/' + f_, TA + '/binance-futures/' + f_[:-6])
        ok.append(('v45 (the owner 10:49 Berlin: a day only needs past data): the source lacks quotes of 5 Oct (D+1): the raw check of 4 Oct PASSES '
                   '(STREAM_WINDOWS_V2 asks no D+1), the day is built and published', rc13 == 0 and pub(Y13, D1) is not None and 'RAWCHECK %s PASS' % D1 in lg(t + '/y_m/' + D1)))
        ok.append(('cut 4 (v45: the hole on D itself): the source lacks quotes of 4 Oct (D): the raw check FAILS, the day stops before anything is built, '
                   'its row FAIL with the note RAW, nothing published', rc45 == 6 and pub(Y45, D1) is None and [r_['note'] for r_ in YL.rows(Y45)] == ['RAW']
                   and 'STOP: the raw check of %s' % D1 in lg(t + '/y_v45/' + D1) and 'STEP pack probe' not in lg(t + '/y_v45/' + D1)))
        RS = t + '/ready_stub.py'                                                        # cut 5: step (0b), a planted stub of year_ready_v1
        W(RS, 'import os, sys\nopen(os.environ["FAKE_READY_LOG"], "a").write(" ".join(sys.argv[1:]) + "\\n")\n'
              'print("READY %s %s rc %s: planted" % (sys.argv[sys.argv.index("--day") + 1], sys.argv[1], os.environ.get("FAKE_READY_RC", "0")))\n'
              'sys.exit(int(os.environ.get("FAKE_READY_RC", "0")))\n')
        RM = t + '/READER_MAP.tsv'; W(RM, 'producer\treader\tfirst_back\tlast_back\tkind\tstatus\nA1\tliquidations_v6\t-2\t0\tpacks\tIN\n')
        RE5 = ['--year-ready', RS + '@' + sha16(RS), '--year-reader-map', RM + '@' + sha16(RM)]
        S6 = c['S'] + '/year52f'; YE6 = [z.replace(S4, S6) for z in YE4]
        for k_ in range(0, 5):
            d_ = shift('20261003', k_); W(S6 + '/packs_l0b/book_ticker_v2/ETHUSDT/%s.npz' % d_, 'book_ticker_ETHUSDT_%s-%s-%s.csv.gz' % (d_[:4], d_[4:6], d_[6:]))
        os.environ['FAKE_READY_LOG'] = t + '/ready_calls.txt'
        Y14 = c['S'] + '/work_LAYERS/year52n'
        rc14 = dispatch(cli([D1, '--job', '11214', '--l0-pin', pin0, '--layers', '0', '--to', D1, '--year', Y14, '--year-tag', 'r52', '--first', '--out', t + '/y_n'] + YE6 + R4 + RE5))
        calls = open(t + '/ready_calls.txt').read().split('\n')[0].split(); x14 = lg(t + '/y_n/' + D1)
        ok.append(('cut 5: step (0b) after the raw roll and before the pack probe: the ready tool (pinned) called "make" for the day with the year\'s K, KF, '
                   'the root above the rosters, the archive\'s binance-futures, the first day, the home\'s code, the fire kinds "engine" and the producers '
                   'file of the home\'s IN members (A1, PREP_X; B9 OUT); the day built',
                   rc14 == 0 and calls[0] == 'make' and calls[calls.index('--k') + 1] == S6 + '/packs_l0b' and calls[calls.index('--kf') + 1] == S6 + '/packs_l0b'
                   and calls[calls.index('--for') + 1] == t + '/for4' and calls[calls.index('--tardis') + 1] == TA + '/binance-futures'
                   and calls[calls.index('--fire-kinds') + 1] == 'engine' and calls[calls.index('--day-build') + 1].endswith('/value_audit/code/day_build_v58.py')
                   and [l_.strip() for l_ in open(t + '/y_n/%s/READY_PRODUCERS.txt' % D1) if l_.strip() and not l_.startswith('#')] == ['A1', 'PREP_X']
                   and x14.index('STEP raw check') < x14.index('STEP ready make') < x14.index('STEP pack probe') and pub(Y14, D1) is not None))
        os.environ['FAKE_READY_RC'] = '3'
        try:
            S7 = c['S'] + '/year52g'; YE7 = [z.replace(S4, S7) for z in YE4]
            Y15 = c['S'] + '/work_LAYERS/year52o'
            rc15 = dispatch(cli([D1, '--job', '11215', '--l0-pin', pin0, '--layers', '0', '--to', D1, '--year', Y15, '--year-tag', 'r52', '--first', '--out', t + '/y_o'] + YE7 + R4 + RE5))
        finally:
            os.environ.pop('FAKE_READY_RC', None); os.environ.pop('FAKE_READY_LOG', None)
        ok.append(('cut 5: the ready tool fails (rc 3, an item MISSING): the day stops before the pack probe, its row FAIL with the note READY, nothing published',
                   rc15 == 6 and pub(Y15, D1) is None and [r_['note'] for r_ in YL.rows(Y15)] == ['READY'] and 'STEP pack probe' not in lg(t + '/y_o/' + D1)))
        bad = []
        YE2 = lambda drop=None, **kv: [z for k_, v_ in (('--year-l0b', kv.get('l0b', 'l0b')), ('VOLAT_STORE', kv.get('VOLAT_STORE', YS)),
                                                        ('VOLAT_PACKS', kv.get('VOLAT_PACKS', YP)), ('DB2_PACKS_ROOT', kv.get('DB2_PACKS_ROOT', YP))) if k_ != drop
                                       for z in ((k_, v_) if k_.startswith('--') else ('--year-env', '%s=%s' % (k_, v_)))]
        for i_, (why, x_, msg) in enumerate((('the root in force', ['--year', c['VOLAT_L0B'], '--year-tag', 'r52', '--first'] + YE2(), None),
                                             ('no r<n> tag', ['--year', Y + 'x', '--year-tag', 'y1', '--first'] + YE2(), '--year-tag r<n>'),
                                             ('--to before A', ['--year', Y + 'x', '--year-tag', 'r52', '--first', '--to', '20261001'] + YE2(), '--to <B>'),
                                             ('a later layer', ['--year', Y + 'x', '--year-tag', 'r52', '--first', '--layers', '0,05'] + YE2(), 'layer 0 only'),
                                             ('--tag', ['--year', Y + 'x', '--year-tag', 'r52', '--first', '--tag', 'r8'] + YE2(), 'not with'),
                                             ('cut 2: no VOLAT_PACKS', ['--year', Y + 'x', '--year-tag', 'r52', '--first'] + YE2(drop='VOLAT_PACKS'), 'VOLAT_PACKS missing'),
                                             ('cut 2: the 80-coin packs', ['--year', Y + 'x', '--year-tag', 'r52', '--first'] + YE2(VOLAT_PACKS=c['S'] + '/packs_l0b/sub'), 'the 80-coin line'),
                                             ('cut 2: the 80-coin raw store', ['--year', Y + 'x', '--year-tag', 'r52', '--first'] + YE2(VOLAT_STORE=c['S'] + '/build/raw/binance-futures'), 'the 80-coin line'),
                                             ('cut 2: a folder name with a slash', ['--year', Y + 'x', '--year-tag', 'r52', '--first'] + YE2(l0b='../l0b'), '--year-l0b'),
                                             ('cut 2: --store archive', ['--year', Y + 'x', '--year-tag', 'r52', '--first', '--store', 'archive'] + YE2(), 'not with --store'),
                                             ('cut 3: --year-allow relative', ['--year', Y + 'x', '--year-tag', 'r52', '--first', '--year-allow', 'year52/cache_l0b'] + YE2(), 'an absolute folder'),
                                             ('cut 3: --year-allow the 80-coin cache', ['--year', Y + 'x', '--year-tag', 'r52', '--first', '--year-allow', c['S'] + '/cache_l0b/levels_v4_inputs'] + YE2(), 'is, is inside or holds'),
                                             ('cut 3: --year-allow holding a root in force', ['--year', Y + 'x', '--year-tag', 'r52', '--first', '--year-allow', os.path.dirname(c['VOLAT_L0B'])] + YE2(), 'is, is inside or holds'),
                                             ('cut 3: --year-allow the year\'s raw store', ['--year', Y + 'x', '--year-tag', 'r52', '--first', '--year-allow', YS] + YE2(), 'is, is inside or holds'),
                                             ('cut 4: --year-tardis alone', ['--year', Y + 'x', '--year-tag', 'r52', '--first', '--year-tardis', '/t'] + YE2(), 'go together'),
                                             ('cut 4: a first day not YYYYMMDD', ['--year', Y + 'x', '--year-tag', 'r52', '--first', '--year-tardis', '/t', '--year-rosters', '/r', '--first-day', '2025-09-10'] + YE2(), 'YYYYMMDD'),
                                             ('cut 4: a store not ending in binance-futures', ['--year', Y + 'x', '--year-tag', 'r52', '--first', '--year-tardis', '/t', '--year-rosters', '/r', '--first-day', '20250910'] + YE2(VOLAT_STORE=c['S'] + '/year52/build_raw'), 'binance-futures'),
                                             ('cut 5: --year-ready with a wrong pin', ['--year', Y + 'x', '--year-tag', 'r52', '--first', '--year-ready', '/bin/sh@' + '0' * 16, '--year-reader-map', '/bin/sh@' + '0' * 16] + YE2(), '--year-ready <file>'),
                                             ('cut 5: --year-ready without the raw roll', ['--year', Y + 'x', '--year-tag', 'r52', '--first', '--year-ready', ME + '@' + sha16(ME), '--year-reader-map', ME + '@' + sha16(ME)] + YE2(), 'needs the raw roll'))):
            a_ = cli([D1, '--job', '11205', '--l0-pin', pin0, '--out', t + '/y_x_%d' % i_] + (['--to', D1] if '--to' not in x_ else [])
                     + (['--layers', '0'] if '--layers' not in x_ else []) + x_)
            try:
                r_ = dispatch(a_)
                if not (why == 'the root in force' and r_ == 6 and 'is or holds a root in force' in open(a_.out + '/RUN.log').read()):
                    bad.append(why)
            except SystemExit as e:
                if msg is None or msg not in str(e):
                    bad.append(why + ': ' + str(e)[:80])
        try:
            dispatch(cli([D1, '--job', '11211', '--l0-pin', pin0, '--layers', '0', '--year-allow', c['S'] + '/year52/cache_l0b', '--out', t + '/y_x_n']))
            bad.append('cut 3: --year-allow without --year')
        except SystemExit as e:
            if 'are for --year' not in str(e):
                bad.append('cut 3: --year-allow without --year: ' + str(e)[:80])
        ok.append(('edition 7 (Y): refused: the root in force as the year root, a tag not r<n>, --to before A, a layer other than 0, --tag; cut 2: '
                   'a missing --year-env, the 80-coin packs or raw store, a folder name with a slash, --store archive; cut 3: --year-allow '
                   'relative, the 80-coin cache, holding a root in force, the year\'s raw store, without --year; cut 4: --year-tardis alone, '
                   'a first day not YYYYMMDD, a store not ending in binance-futures; cut 5: --year-ready with a wrong pin, without the raw roll (20 cases)', not bad))
        if bad:
            print('YEAR REFUSALS NOT MADE: %s' % bad)
    finally:
        os.environ.pop('FAKE_FULL', None)


FAKE_ENG8 = r"""import json, os, re, sys, time
a = sys.argv[1:]; D, tag = a[1], a[2]
ov = os.environ.get('L05_OVERLAP_DIR'); sealed_at_start = None                     # edition 12 (O): as v67, L05_OVERLAP_DIR
if ov:
    sealed_at_start = os.path.exists(os.path.join(ov, 'SEAL_%s.tsv' % D)); t0 = time.time()
    while not os.path.exists(os.path.join(ov, 'SEAL_%s.tsv' % D)):
        if time.time() - t0 > 60:
            print('FAIL L0B_SEAL %s' % ov); sys.exit(3)
        time.sleep(0.2)
    day = os.path.realpath(ov)
else:
    day = os.path.realpath(os.path.join(os.environ['L05_L0B'], D))
    if not re.match(r'%s_r\d+$' % D, os.path.basename(day)) or not os.path.exists(day + '/SEAL_%s.tsv' % D):
        print('FAIL L0B_FINAL %s' % day); sys.exit(3)
v = os.path.join(os.environ['L05_HOME'], '%s_%s' % (D, tag)); os.makedirs(v)
keys = ('VOLAT_FOR', 'L05_SLOW', 'L05_CODE', 'L05_REG', 'VOLAT_CODE', 'LV5_CODE', 'LV4_CODE', 'WRD_CODE', 'L05_FOOTPRINT_CAP_MB', 'L05_SLOTS', 'WRD_SD',
        'L05_SRC_CACHE', 'L05_LEVELS_CACHE', 'L05_SANDBOX', 'L05_PACKS', 'L05_PACKS_FILL', 'L05_DELAYS_FILE', 'L05_L0B', 'L05_RUNS', 'L05_HOME')
json.dump({'argv': a, 'env': dict((k, os.environ.get(k)) for k in keys + ('L05_OVERLAP_DIR', 'L05_OVERLAP_SEAL', 'L05_DONE_DIR', 'L05_BARRIER_MARK',
           'L05_DAYBUILD_MEMBERS', 'L05_OVERLAP_PROVISIONAL', 'L05_OVERLAP_NEEDS')), 'cwd': os.getcwd(),
           'sealed_at_start': sealed_at_start}, open(v + '/SAW8.json', 'w'))
open(v + '/SEAL_%s.tsv' % D, 'w').write('s')
print('ENGINE8', a)
"""
FAKE_FIRE8 = "import sys\nprint('FIRE_CHECK PASS: 2 of 2 parts', sys.argv[1:])\n"
FAKE_SPOT8 = "import sys\nprint('SPOT_RAW PASS', sys.argv[1:])\n"
FAKE_VERDICT8 = "import os, sys\nprint('VERDICT OK', sys.argv[1:])\nsys.exit(int(os.environ.get('FAKE_VERDICT_RC', '0')))\n"
FAKE_SBX8 = "import sys\nprint('SANDBOX VERIFY PASS', sys.argv[1:])\n"


def v8_units(t, c, D, A, lg, ok):
    """edition 8: (S) --store-dir and (R) --l05-recipe on the planted world"""
    g = globals(); names8 = ('L05_FIRE', 'L05_SPOT', 'L05_VERDICT', 'L05_KNOWN', 'L05_SBX_PIN')
    keep8 = dict((k, g[k]) for k in names8)
    W = lambda p, x: (os.makedirs(os.path.dirname(p), exist_ok=True), open(p, 'w').write(x))
    try:
        s = c['S']; st = s + '/raw7/binance-futures'
        for d in (shift(D, -1), D):
            dd = '%s-%s-%s' % (d[:4], d[4:6], d[6:])
            for k in ('book_ticker', 'quotes', 'trades'):
                W(st + '/%s_ETHUSDT_%s.csv.gz' % (k, dd), 'x')
        bad = []
        for i, (why, sd) in enumerate((('relative', 'raw7/binance-futures'), ('not ending in binance-futures', s + '/raw7'),
                                       ('not there', s + '/raw8/binance-futures'), ('the line\'s own store', s + '/build/raw/binance-futures'))):
            try:
                main(A('--out', t + '/o8s%d' % i, '--name', 'tsx%d' % i, '--layers', '0', '--store-dir', sd)); bad.append(why + ' (no STOP)')
            except SystemExit as e:
                if '--store-dir' not in str(e) or os.path.exists(t + '/o8s%d' % i):
                    bad.append('%s (%s)' % (why, str(e)[:100]))
        try:
            main(A('--out', t + '/o8sa', '--name', 'tsxa', '--layers', '0', '--store-dir', st, '--store', 'archive')); bad.append('with --store archive (no STOP)')
        except SystemExit as e:
            if '--store-dir' not in str(e):
                bad.append('with --store archive (%s)' % str(e)[:100])
        ok.append(('edition 8 (S): --store-dir relative, not ending in binance-futures, not there, the line\'s own store, or with --store archive STOPS '
                   'before anything (5 cases)', not bad))
        if bad:
            print('V8 STORE REFUSALS NOT MADE: %s' % bad)
        o = t + '/o8_store'
        rc = main(A('--out', o, '--name', 'tsd', '--layers', '0', '--store-dir', st))
        ap = s + '/work_DB2/drivers_tsd/r2_l0b/%s/ARGS.txt' % D
        args = open(ap).read().split('\n') if os.path.isfile(ap) else []
        ok.append(('edition 8 (S): --store-dir: the pool and its members read the test\'s store (VOLAT_STORE), named in the log and RUN.json',
                   rc == 0 and args[1:2] == [st] and 'STORE %s' % st in lg(o) and json.load(open(o + '/RUN.json'))['store_dir'] == st))
        ar = t + '/arch'; h5 = c['L05H']
        eng8 = ar + '/l05_day_v65_arch.py'; W(eng8, FAKE_ENG8)
        regh = h5 + '/drivers/work_ARCH/registers/L05_MEMBERS_V13P_ARCH.tsv'
        reg80 = ar + '/L05_MEMBERS_V13R80_ARCH.tsv'; W(reg80, open(regh).read().replace('\tb fill=', '\tb80 fill='))
        cp80 = t + '/MEMBERS_R80_HOME.tsv'; W(cp80, open(regh).read().replace('\tb fill=', '\tb80 fill='))
        zz = t + '/MEMBERS_ZZ.tsv'; W(zz, open(cp80).read() + 'ZZ\tPASS\t1\t1\tz\t-\t1\t-\n')
        sch = h5 + '/drivers/work_ARCH/L05_SCHEDULE_V9.tsv'; dly = h5 + '/value_audit/registers/L05_DELAYS_V4.tsv'
        view = ar + '/VIEW_586.tsv'; W(view, 'v586\n'); parts = ar + '/PARTS.txt'; W(parts, 'A1\nLEVELS\n')
        sbA, sbB = s + '/sbA', s + '/sbB'; os.makedirs(sbA); os.makedirs(sbB)
        vf = t + '/root_live80r'; os.makedirs(vf); key = 'abcd1234abcd1234'
        for d in (shift(D, -1), D):
            W(s + '/work_L05/roots/C13D_v1/prod_C13_v3.day_%s_%s.pkl' % (d, key), 'k')
        W(ar + '/A6D_v3_80/A6D_%s/E2_S02.pkl' % D, 'a6')
        W(ar + '/keeps_11205/k.txt', 'keeps'); W(ar + '/srccache_v13/s.txt', 'sc'); W(ar + '/levels_rw_v13/l.txt', 'lv')
        days = ar + '/DAYS_CHAIN_80_V1.tsv'; W(days, '# d\nday\tl0_version\tvolat_for\tfires\tc13d_key\n%s\t%s_r8\t%s\t852\t%s\n' % (D, D, vf, key))
        sbx = h5 + '/' + L05_SBX_REL; W(sbx, FAKE_SBX8)
        tl = t + '/arch_tools'; W(tl + '/fire_check_v3.py', FAKE_FIRE8); W(tl + '/spot_raw_v4.py', FAKE_SPOT8); W(tl + '/day_verdict_v2.py', FAKE_VERDICT8)
        kn = ar + '/KNOWN_FAILS_V1.tsv'; W(kn, 'part\ttests\n')
        g['L05_FIRE'] = (tl + '/fire_check_v3.py', sha16(tl + '/fire_check_v3.py')); g['L05_SPOT'] = (tl + '/spot_raw_v4.py', sha16(tl + '/spot_raw_v4.py'))
        g['L05_VERDICT'] = (tl + '/day_verdict_v2.py', sha16(tl + '/day_verdict_v2.py')); g['L05_KNOWN'] = (kn, sha16(kn)); g['L05_SBX_PIN'] = sha16(sbx)

        def recipe(path, **over):
            rows = dict(engine='%s@%s' % (eng8, sha16(eng8)), members='%s@%s' % (reg80, sha16(reg80)), schedule='%s@%s' % (sch, sha16(sch)),
                        editions='%s@%s' % (view, sha16(view)), only=parts, L05_SANDBOX=sbA + ':' + sbB, L05_PACKS=sbB, L05_PACKS_FILL=sbA,
                        VOLAT_FOR=vf, C13_day_key=key, A6D=ar + '/A6D_v3_80', WRD_SD=ar + '/keeps_11205', L05_SRC_CACHE=ar + '/srccache_v13',
                        L05_LEVELS_CACHE=ar + '/levels_rw_v13', L05_DELAYS='%s@%s' % (dly, sha16(dly)), env='L05_SLOTS=A1R:1,C6:4',
                        args='--k 13 --day-workers 4 --mem-mb 60000 --check 0', days=days)
            rows.update(over)
            W(path, '# ONE_COMMAND_L05_V1 (planted)\nwhat\tvalue\tnote\n' + ''.join('%s\t%s\tn\n' % kv for kv in rows.items()))
            return '%s@%s' % (path, sha16(path))
        rec = recipe(ar + '/ONE_COMMAND_L05_V1.tsv'); M80 = '%s@%s' % (cp80, sha16(cp80))
        o = t + '/o8_rcp'
        rc = main(A('--out', o, '--name', 'trc', '--layers', '0,05', '--store-dir', st, '--l05-recipe', rec, '--l05-members', M80))
        x = lg(o); v = o + '/l05/%s_htrc' % D
        saw = json.load(open(v + '/SAW8.json')) if os.path.isfile(v + '/SAW8.json') else {'argv': [], 'env': {}}
        av, ev = saw['argv'], saw['env']; opt = lambda k: av[av.index(k) + 1] if k in av else None
        ok.append(('edition 8 (R): the engine is the recipe\'s, with its editions view, --k 13 --day-workers 4 --mem-mb 60000 --check 0, and the members '
                   'carried onto the home\'s copy', rc == 0 and opt('--editions') == '%s@%s' % (view, sha16(view)) and (opt('--k'), opt('--day-workers'),
                   opt('--mem-mb'), opt('--check')) == ('13', '4', '60000', '0') and opt('--members') == cp80 and ('L05 RECIPE %s' % rec.split('@')[0]) in x))
        ok.append(('edition 8 (R): ARCH\'s exports reach the engine: VOLAT_FOR the recipe\'s, L05_SLOW, the code and registers in force, the footprint '
                   '60000, the slots, the sandboxes, the delays; layer 0 read through the run\'s l0 root; its folder the code in force',
                   ev.get('VOLAT_FOR') == vf and ev.get('L05_SLOW') == L05_SLOW and ev.get('L05_CODE') == CODE and ev.get('VOLAT_CODE') == CODE
                   and ev.get('WRD_CODE') == CODE and ev.get('L05_REG') == os.path.join(os.path.dirname(CODE), 'registers')
                   and ev.get('L05_FOOTPRINT_CAP_MB') == '60000' and ev.get('L05_SLOTS') == 'A1R:1,C6:4' and ev.get('L05_SANDBOX') == sbA + ':' + sbB
                   and ev.get('L05_PACKS') == sbB and ev.get('L05_PACKS_FILL') == sbA and ev.get('L05_DELAYS_FILE') == dly
                   and ev.get('L05_L0B') == o + '/l0root' and saw.get('cwd') == os.path.realpath(CODE)))
        ok.append(('edition 8 (R): the recipe\'s caches and keeps cloned into the run (WRD_SD the clone); WORDS\' pre step beside the engine, its file made',
                   os.path.isfile(o + '/keeps/k.txt') and open(o + '/keeps/k.txt').read() == 'keeps' and open(o + '/srccache/s.txt').read() == 'sc'
                   and open(o + '/levels_rw/l.txt').read() == 'lv' and ev.get('WRD_SD') == o + '/keeps' and 'STEP words pre (beside the next steps)' in x
                   and 'STEP words pre: rc 0' in x and os.path.isfile(o + '/runs/words_pre_%s.pkl' % D)))
        ok.append(('edition 8 (R): ARCH\'s checks ran on the day (the fire check on the l0 root\'s day, the spot raw on the test\'s store, the verdict, '
                   'both sandboxes verified): COMPARE 05 L05 CHECKS PASS; RUN.json names the recipe', 'COMPARE 05: L05 CHECKS %s: PASS' % D in x
                   and (o + '/l0root/' + D) in open(o + '/L05_FIRE.txt').read() and st in open(o + '/L05_SPOT.txt').read()
                   and open(o + '/L05_SANDBOX_VERIFY.log').read().count('SANDBOX VERIFY PASS') == 2
                   and json.load(open(o + '/RUN.json'))['l05_recipe'] == rec.split('@')))
        os.environ['FAKE_VERDICT_RC'] = '3'
        try:
            o = t + '/o8_rcp3'; rc = main(A('--out', o, '--name', 'trd', '--layers', '0,05', '--store-dir', st, '--l05-recipe', rec, '--l05-members', M80))
        finally:
            os.environ.pop('FAKE_VERDICT_RC', None)
        ok.append(('edition 8 (R): a day verdict STOP (rc 3) fails the run (rc 5), said', rc == 5 and 'STOP: L05 CHECKS %s: FAIL' % D in lg(o)))
        bad = []
        cases = (('a wrong sha16 of the recipe', rec.split('@')[0] + '@' + '0' * 16, M80, 'is not <file>@<its sha16>'),
                 ('the engine at another sha16', recipe(ar + '/R2.tsv', engine='%s@%s' % (eng8, '1' * 16)), M80, 'the engine'),
                 ('the home\'s delays not the recipe\'s', recipe(ar + '/R4.tsv', L05_DELAYS='%s@%s' % (view, sha16(view))), M80, 'of the L05_DELAYS'),
                 ('the days row naming another VOLAT_FOR', recipe(ar + '/R5.tsv', VOLAT_FOR=sbA), M80, 'the days file'),
                 ('no A6D day root of D', recipe(ar + '/R6.tsv', A6D=ar + '/keeps_11205'), M80, 'no A6D day root'),
                 ('no C13.day root under the key', recipe(ar + '/R7.tsv', C13_day_key='0' * 16), M80, 'no C13.day root'),
                 ('the args not of the form', recipe(ar + '/R8.tsv', args='--k 13 --mem-mb 60000'), M80, 'the args'),
                 ('no --l05-members', rec, None, 'needs --l05-members'),
                 ('members not the recipe\'s', rec, '%s@%s' % (zz, sha16(zz)), 'not the recipe\'s parts'))
        for i, (why, rp, mm, msg) in enumerate(cases):
            o = t + '/o8_bad%d' % i
            try:
                main(A(*(['--out', o, '--name', 'tb8x%d' % i, '--layers', '0,05', '--store-dir', st, '--l05-recipe', rp] + (['--l05-members', mm] if mm else []))))
                bad.append(why + ' (no STOP)')
            except SystemExit as e:
                if msg not in str(e) or os.path.exists(o):
                    bad.append('%s (%s)' % (why, str(e)[:120]))
        ok.append(('edition 8 (R), 10 (R2): the recipe refused before anything: a wrong sha16, the engine at another sha16, the home\'s delays not the '
                   'recipe\'s, the days row\'s VOLAT_FOR, no A6D day root, no C13.day root, the args, no --l05-members, members not the recipe\'s (9 cases)', not bad))
        if bad:
            print('V8 RECIPE REFUSALS NOT MADE: %s' % bad)
        sch10 = ar + '/L05_SCHEDULE_V10.tsv'; W(sch10, open(sch).read() + '# V10: A1D\n')                              # edition 10 (R2)
        cp10 = t + '/MEMBERS_V2_HOME.tsv'; W(cp10, open(cp80).read() + 'A1D\tPASS\t1\t1\troot\t-\t1\t-\n')
        reg10 = ar + '/L05_MEMBERS_V2.tsv'; W(reg10, open(cp10).read()); parts10 = ar + '/PARTS_V2.txt'; W(parts10, 'A1D\nA1\nLEVELS\n')
        rec10 = recipe(ar + '/ONE_COMMAND_L05_V3.tsv', schedule='%s@%s' % (sch10, sha16(sch10)), members='%s@%s' % (reg10, sha16(reg10)), only=parts10)
        o = t + '/o10_rcp'
        rc = main(A('--out', o, '--name', 'tr10', '--layers', '0,05', '--store-dir', st, '--l05-recipe', rec10, '--l05-members', '%s@%s' % (cp10, sha16(cp10))))
        x = lg(o); v = o + '/l05/%s_htr10' % D
        saw = json.load(open(v + '/SAW8.json')) if os.path.isfile(v + '/SAW8.json') else {'argv': []}
        av = saw['argv']; opt = lambda k: av[av.index(k) + 1] if k in av else None
        ok.append(('edition 10 (R2): a recipe with its own schedule (not the home\'s copy) and a member more (A1D): accepted, the engine gets the '
                   'recipe\'s schedule at its sha16 and the members file, the log names the new member', rc == 0 and opt('--schedule') == '%s@%s' % (sch10, sha16(sch10))
                   and opt('--members') == cp10 and 'new: A1D' in x and sorted((opt('--only') or '').split(',')) == ['A1', 'A1D', 'LEVELS']))
        cpH = t + '/MEMBERS_V2_HDR.tsv'; W(cpH, open(cp10).read().replace('producer\t', 'producer\tx\t', 1).replace('\nA1D\tPASS', '\nA1D\t-\tPASS'))
        o = t + '/o10_hdr'
        rc = main(A('--out', o, '--name', 'tr10h', '--layers', '0,05', '--store-dir', st, '--l05-recipe', rec10, '--l05-members', '%s@%s' % (cpH, sha16(cpH))))
        ok.append(('edition 10 (R2): a members file with another header than the home register\'s STOPS (rc 6, said)', rc == 6 and 'its header or its members' in lg(o)))
        l1o = t + '/OV_L0.txt'; W(l1o, 'A1\n'); l2o = t + '/OV_L05.txt'; W(l2o, 'PREP_X\n')                                  # edition 12 (O)
        spo = '%s@%s,%s@%s' % (l1o, sha16(l1o), l2o, sha16(l2o))
        os.environ['FAKE_POOL2_SLOW'] = '2'
        try:
            o = t + '/o12'
            rc = main(A('--out', o, '--name', 'tov', '--layers', '0,05', '--store-dir', st, '--l05-recipe', rec, '--l05-members', M80, '--split', spo,
                        '--overlap', 'LEVELS,WORDS,MOVE', '--l05-env', 'L05_OVERLAP_PROVISIONAL=1', '--l05-env', 'L05_OVERLAP_NEEDS=MOVE:SIDE;WORDS:*,-WORDS'))
        finally:
            os.environ.pop('FAKE_POOL2_SLOW', None)
        x = lg(o); v = o + '/l05/%s_htov' % D; tday12 = s + '/work_DB2/drivers_tov/r2_l0b/' + D
        saw = json.load(open(v + '/SAW8.json')) if os.path.isfile(v + '/SAW8.json') else {'env': {}}
        ok.append(('edition 12 (O): the engine starts beside the second pool on the OPEN test day (not sealed when it starts; L05_OVERLAP_DIR the test '
                   'day, L05_OVERLAP_SEAL the parts given), waits for the seal; no WORDS pre; the l0 root made before it; the checks after both; rc 0',
                   rc == 0 and saw.get('sealed_at_start') is False and saw['env'].get('L05_OVERLAP_DIR') == tday12
                   and saw['env'].get('L05_OVERLAP_SEAL') == 'LEVELS,WORDS,MOVE' and 'L0 ROOT %s/l0root (overlap)' % o in x and 'STEP words pre' not in x
                   and x.index('STEP layer 0.5 engine') < x.index('SPLIT LAYER 0.5 DAY-BUILD') and 'COMPARE 05: L05 CHECKS %s: PASS' % D in x
                   and os.path.realpath(o + '/l0root/' + D) == os.path.realpath(tday12)))
        a1 = open(tday12 + '/ARGS_first.txt').read().split('\n') if os.path.isfile(tday12 + '/ARGS_first.txt') else []           # edition 13 (D)
        a2 = open(tday12 + '/ARGS_second.txt').read().split('\n') if os.path.isfile(tday12 + '/ARGS_second.txt') else []
        j13 = json.load(open(o + '/RUN.json')) if os.path.isfile(o + '/RUN.json') else {}
        ok.append(('edition 13 (D): <out>/done made; both pools got DB2_DONE_DIR and wrote there; the engine got L05_DONE_DIR; said in the log '
                   'and RUN.json', os.path.isdir(o + '/done') and a1[2:3] == [o + '/done'] and a2[2:3] == [o + '/done']
                   and sorted(os.listdir(o + '/done')) == ['DONE_FAKE_first', 'DONE_FAKE_second'] and saw['env'].get('L05_DONE_DIR') == o + '/done'
                   and 'DONE MARKERS %s/done' % o in x and j13.get('done_dir') == o + '/done'))
        ok.append(('edition 14 (E), (K): the engine got --l05-env\'s two (last), L05_DAYBUILD_MEMBERS = the second list, L05_BARRIER_MARK = '
                   '<out>/BARRIER_MARK; both pools got DB2_BARRIER_MARK = the same; said in the log and RUN.json',
                   saw['env'].get('L05_OVERLAP_PROVISIONAL') == '1' and saw['env'].get('L05_OVERLAP_NEEDS') == 'MOVE:SIDE;WORDS:*,-WORDS'
                   and saw['env'].get('L05_DAYBUILD_MEMBERS') == 'PREP_X' and saw['env'].get('L05_BARRIER_MARK') == o + '/BARRIER_MARK'
                   and a1[3:4] == [o + '/BARRIER_MARK'] and a2[3:4] == [o + '/BARRIER_MARK'] and 'BARRIER MARK %s/BARRIER_MARK' % o in x
                   and 'L05 ENV --l05-env: L05_OVERLAP_PROVISIONAL=1, L05_OVERLAP_NEEDS=MOVE:SIDE;WORDS:*,-WORDS' in x
                   and j13.get('barrier_mark') == o + '/BARRIER_MARK' and j13.get('l05_env') == ['L05_OVERLAP_PROVISIONAL=1', 'L05_OVERLAP_NEEDS=MOVE:SIDE;WORDS:*,-WORDS']))
        bad14 = []
        for i, (why, extra) in enumerate((('a lower-case name', ['--l05-env', 'l05_x=1']), ('no =', ['--l05-env', 'L05_X']), ('without layer 05', ['--l05-env', 'L05_X=1']))):
            o14 = t + '/o14_bad%d' % i
            args = ['--out', o14, '--name', 'te14x%d' % i, '--layers', '0' if why == 'without layer 05' else '0,05'] + extra
            try:
                main(A(*args)); bad14.append(why + ' (no STOP)')
            except SystemExit as e:
                if '--l05-env NAME=VALUE' not in str(e) or os.path.exists(o14):
                    bad14.append('%s (%s)' % (why, str(e)[:160]))
        ok.append(('edition 14 (E): --l05-env refused before anything: a lower-case name, no =, without layer 05 (3 cases)', not bad14))
        if bad14:
            print('V14 REFUSALS NOT MADE: %s' % bad14)
        os.environ['FAKE_POOL1_SLOW'] = '1.5'; os.environ['FAKE_POOL2_SLOW'] = '3'                   # edition 15 (Y)
        try:
            o = t + '/o15'
            rc = main(A('--out', o, '--name', 'tev', '--layers', '0,05', '--store-dir', st, '--l05-recipe', rec, '--l05-members', M80, '--split', spo,
                        '--overlap', 'LEVELS,WORDS,MOVE', '--early-second', '3', '--early-mb', '16000'))
        finally:
            os.environ.pop('FAKE_POOL1_SLOW', None); os.environ.pop('FAKE_POOL2_SLOW', None)
        x = lg(o); tday15 = s + '/work_DB2/drivers_tev/r2_l0b/' + D; v15 = o + '/l05/%s_htev' % D
        e2 = open(tday15 + '/ARGS_second_early.txt').read().split('\n') if os.path.isfile(tday15 + '/ARGS_second_early.txt') else []
        e1 = open(tday15 + '/ARGS_first_early.txt').read().split('\n') if os.path.isfile(tday15 + '/ARGS_first_early.txt') else []
        saw15 = json.load(open(v15 + '/SAW8.json')) if os.path.isfile(v15 + '/SAW8.json') else {'env': {}}
        j15 = json.load(open(o + '/RUN.json')) if os.path.isfile(o + '/RUN.json') else {}
        ok.append(('edition 15 (Y): --early-second 3 --early-mb 16000: the second pool started while the first ran (its early file there), with '
                   'DB2_EXT_MEMBERS = the first list, DB2_EARLY_FILE, DB2_EARLY_CORES 3, DB2_EARLY_MB 16000, DB2_MARK_READ <out>/BARRIER_MARK_L0 '
                   'and its own mark <out>/BARRIER_MARK; the first pool DB2_MARK_ONLY A6,COIN_C1B,C6 and its mark <out>/BARRIER_MARK_L0; the early '
                   'file moved aside after (never deleted); the engine after layer 0 with L05_BARRIER_MARK <out>/BARRIER_MARK; said; RUN.json; rc 0',
                   rc == 0 and e2[:7] == ['A1', o + '/L0_RUNNING', '1', '3', o + '/BARRIER_MARK_L0', '16000', o + '/BARRIER_MARK']
                   and e1[:2] == ['A6,COIN_C1B,C6', o + '/BARRIER_MARK_L0'] and not os.path.exists(o + '/L0_RUNNING')
                   and any(n.startswith('L0_RUNNING.ended_') for n in os.listdir(o)) and saw15['env'].get('L05_BARRIER_MARK') == o + '/BARRIER_MARK'
                   and 'EARLY SECOND POOL (edition 15 (Y))' in x and 'the first pool\'s record there' in x
                   and x.index('EARLY SECOND POOL: layer 0 ended rc 0') < x.index('STEP layer 0.5 engine') < x.index('SPLIT LAYER 0.5 DAY-BUILD')
                   and j15.get('early_second') == {'cores': 3.0, 'mb': 16000, 'mark_only': 'A6,COIN_C1B,C6'} and saw15.get('sealed_at_start') is False))
        os.environ['FAKE_POOL1_SLOW'] = '1'; os.environ['FAKE_POOL2_SLOW'] = '30'; os.environ['FAKE_SPLIT1_RC'] = '3'
        try:
            o = t + '/o15f'; t15 = time.time()
            rc = main(A('--out', o, '--name', 'tevf', '--layers', '0,05', '--store-dir', st, '--l05-recipe', rec, '--l05-members', M80, '--split', spo,
                        '--overlap', 'LEVELS,WORDS,MOVE', '--early-second', '2'))
            d15 = time.time() - t15
        finally:
            for k in ('FAKE_POOL1_SLOW', 'FAKE_POOL2_SLOW', 'FAKE_SPLIT1_RC'):
                os.environ.pop(k, None)
        x = lg(o)
        ok.append(('edition 15 (Y): the first pool failing (rc 3) stops the early second pool at once (SIGTERM, not its 30 s), says it, the run '
                   'stops; the early file moved aside', rc != 0 and d15 < 25 and 'EARLY SECOND POOL STOPPED: the first pool failed' in x
                   and 'STOP: the split\'s first pool' in x and not os.path.exists(o + '/L0_RUNNING')))
        bad15 = []
        for i, (why, extra) in enumerate((('without --overlap', ['--split', spo, '--early-second', '2']), ('N 0', ['--split', spo, '--overlap', 'WORDS', '--early-second', '0']),
                                          ('a lower-case --mark-only', ['--split', spo, '--overlap', 'WORDS', '--early-second', '2', '--mark-only', 'a6']))):
            o15 = t + '/o15_bad%d' % i
            try:
                main(A(*(['--out', o15, '--name', 'tevx%d' % i, '--layers', '0,05', '--store-dir', st, '--l05-recipe', rec, '--l05-members', M80] + extra)))
                bad15.append(why + ' (no STOP)')
            except SystemExit as e:
                if '--early-second N' not in str(e) or os.path.exists(o15):
                    bad15.append('%s (%s)' % (why, str(e)[:160]))
        ok.append(('edition 15 (Y): --early-second refused before anything: without --overlap, N 0, a lower-case --mark-only (3 cases)', not bad15))
        if bad15:
            print('V15 REFUSALS NOT MADE: %s' % bad15)
        x15 = lg(t + '/o15'); f15 = open(t + '/o15/L05_FIRE.txt').read() if os.path.isfile(t + '/o15/L05_FIRE.txt') else ''
        s15 = open(t + '/o15/L05_SPOT.txt').read() if os.path.isfile(t + '/o15/L05_SPOT.txt') else ''
        ok.append(('edition 16 (C): unset --l05-check-k: the fire check on 3 workers BESIDE the spot raw on 3 (started before it, joined after it), '
                   'the verdict after both; said; RUN.json l05_check_k None', f15.rstrip().endswith("'3']") and s15.rstrip().endswith("'3']")
                   and 'L05 CHECKS SIDE BY SIDE (edition 16 (C)): the fire check on 3 workers beside the spot raw on 3 workers' in x15
                   and 0 <= x15.find('STEP l05 fire check (beside the next steps)') < x15.find('STEP l05 spot raw: ') < x15.find('STEP l05 spot raw: rc 0')
                   < x15.find('STEP l05 fire check: rc 0') < x15.find('STEP l05 day verdict')
                   and 'it ran beside' in x15[x15.find('STEP l05 fire check: rc 0'):][:80]
                   and json.load(open(t + '/o15/RUN.json')).get('l05_check_k') is None))
        o = t + '/o16'
        rc = main(A('--out', o, '--name', 'tck16', '--layers', '0,05', '--store-dir', st, '--l05-recipe', rec, '--l05-members', M80,
                    '--l05-check-k', '12,8'))
        x = lg(o); f16 = open(o + '/L05_FIRE.txt').read() if os.path.isfile(o + '/L05_FIRE.txt') else ''
        s16 = open(o + '/L05_SPOT.txt').read() if os.path.isfile(o + '/L05_SPOT.txt') else ''
        j16 = json.load(open(o + '/RUN.json')) if os.path.isfile(o + '/RUN.json') else {}
        ok.append(('edition 16 (C): --l05-check-k 12,8: the fire check got K 12 (on the l0 root\'s day) beside the spot raw\'s K 8 (24 fires, the '
                   'test\'s store); COMPARE 05 L05 CHECKS PASS; said; RUN.json l05_check_k [12, 8]; rc 0', rc == 0 and f16.rstrip().endswith("'12']")
                   and (o + '/l0root/' + D) in f16 and s16.rstrip().endswith("'8']") and st in s16 and "'24'" in s16
                   and 'COMPARE 05: L05 CHECKS %s: PASS' % D in x and 'the fire check on 12 workers beside the spot raw on 8 workers' in x
                   and 'STEP l05 fire check (beside the next steps)' in x and j16.get('l05_check_k') == ['12', '8']))
        bad16 = []
        for i, (why, k_, lay) in enumerate((('one number', '3', '0,05'), ('a zero', '0,3', '0,05'), ('17 workers', '17,8', '0,05'), ('a letter', 'x,3', '0,05'),
                                            ('without layer 05', '12,8', '0'))):
            o16 = t + '/o16_bad%d' % i
            try:
                main(A('--out', o16, '--name', 'tck16x%d' % i, '--layers', lay, '--store-dir', st, '--l05-check-k', k_)); bad16.append(why + ' (no STOP)')
            except SystemExit as e:
                if '--l05-check-k FIRE,SPOT' not in str(e) or os.path.exists(o16):
                    bad16.append('%s (%s)' % (why, str(e)[:160]))
        ok.append(('edition 16 (C): --l05-check-k refused before anything: one number, a zero, 17 workers, a letter, without layer 05 (5 cases)', not bad16))
        if bad16:
            print('V16 REFUSALS NOT MADE: %s' % bad16)
        import threading as _th                                                          # edition 17 (G): the gate
        def gate_run(o, nm, gate, write_after, text, gate_s=None):
            if write_after is not None:
                _th.Timer(write_after, lambda: W(gate, text)).start()
            os.environ['FAKE_POOL1_SLOW'] = '1.5'; os.environ['FAKE_POOL2_SLOW'] = '3'
            try:
                extra = ['--l05-gate-s', str(gate_s)] if gate_s else []
                rc_ = main(A(*(['--out', o, '--name', nm, '--layers', '0,05', '--store-dir', st, '--l05-recipe', rec, '--l05-members', M80, '--split', spo,
                                '--overlap', 'LEVELS,WORDS,MOVE', '--early-second', '3', '--l05-gate', gate] + extra)))
            finally:
                os.environ.pop('FAKE_POOL1_SLOW', None); os.environ.pop('FAKE_POOL2_SLOW', None)
            j_ = json.load(open(o + '/RUN.json')) if os.path.isfile(o + '/RUN.json') else {}
            return rc_, lg(o), j_
        g17 = t + '/gate17_go'; rc, x, j17 = gate_run(t + '/o17go', 'tg17go', g17, 4.0, 'GO 20261006 flawless\n')
        ok.append(('edition 17 (G): --l05-gate: layer 0 ended, the engine waited for the file (GO written 4 s after the start), then started; the '
                   'second pool went on meanwhile; said; RUN.json l05_gate (file, waited, verdict); rc 0', rc == 0
                   and 0 <= x.find('L05 GATE %s: layer 0 ended rc 0' % g17) < x.find('L05 GATE %s: GO after' % g17) < x.find('STEP layer 0.5 engine')
                   and x.find('EARLY SECOND POOL: layer 0 ended rc 0') < x.find('L05 GATE %s: layer 0 ended' % g17)
                   and (j17.get('l05_gate') or {}).get('verdict') == 'GO 20261006 flawless' and (j17.get('l05_gate') or {}).get('file') == g17
                   and (j17.get('l05_gate') or {}).get('waited', 0) >= 1.0))
        g17s = t + '/gate17_stop'; W(g17s, 'STOP 20261006 failed: its compare\n'); rc, x, j17 = gate_run(t + '/o17stop', 'tg17stop', g17s, None, None)
        ok.append(('edition 17 (G): a gate saying STOP: the engine never started, the second pool stopped, the run failed (rc not 0), said',
                   rc != 0 and 'STOP: L05 GATE %s: STOP 20261006 failed: its compare' % g17s in x and 'STEP layer 0.5 engine' not in x
                   and (j17.get('l05_gate') or {}).get('verdict', '').startswith('STOP')))
        rc, x, j17 = gate_run(t + '/o17none', 'tg17none', t + '/gate17_never', None, None, gate_s=3)
        ok.append(('edition 17 (G): no GO within --l05-gate-s 3: the run stops after about 3 s, the engine never started', rc != 0
                   and 'STOP: L05 GATE %s: NO GO in 3 s' % (t + '/gate17_never') in x and 'STEP layer 0.5 engine' not in x))
        bad17 = []
        for i, (why, extra) in enumerate((('without --overlap', ['--split', spo, '--l05-gate', t + '/g']), ('a relative file', ['--split', spo, '--overlap', 'WORDS', '--l05-gate', 'g']),
                                          ('N 0', ['--split', spo, '--overlap', 'WORDS', '--l05-gate', t + '/g', '--l05-gate-s', '0']))):
            o17 = t + '/o17_bad%d' % i
            try:
                main(A(*(['--out', o17, '--name', 'tg17x%d' % i, '--layers', '0,05', '--store-dir', st, '--l05-recipe', rec, '--l05-members', M80] + extra)))
                bad17.append(why + ' (no STOP)')
            except SystemExit as e:
                if '--l05-gate <absolute file>' not in str(e) or os.path.exists(o17):
                    bad17.append('%s (%s)' % (why, str(e)[:160]))
        ok.append(('edition 17 (G): --l05-gate refused before anything: without --overlap, a relative file, N 0 (3 cases)', not bad17))
        if bad17:
            print('V17 REFUSALS NOT MADE: %s' % bad17)
        days18 = ar + '/DAYS_NONE18.tsv'; W(days18, '# d\nday\tl0_version\tvolat_for\tfires\tc13d_key\n')    # edition 18 (L): the late recipe
        recB = recipe(ar + '/RB18.tsv', A6D=ar + '/keeps_11205', C13_day_key='0' * 16, days=days18)   # a base: no A6D root of D, no C13 of D, no row of D
        sch18 = ar + '/SCH18.tsv'; W(sch18, open(sch).read() + '# another schedule\n')
        recS = recipe(ar + '/RS18.tsv', schedule='%s@%s' % (sch18, sha16(sch18)))

        def gate_run18(o, nm, gate, write_after, text, base, env=None, late=True):
            if write_after is not None:
                _th.Timer(write_after, lambda: W(gate, text)).start()
            env = dict({'FAKE_POOL1_SLOW': '1.5', 'FAKE_POOL2_SLOW': '3'}, **(env or {}))
            os.environ.update(env)
            try:
                rc_ = main(A(*(['--out', o, '--name', nm, '--layers', '0,05', '--store-dir', st, '--l05-recipe', base, '--l05-members', M80, '--split', spo,
                                '--overlap', 'LEVELS,WORDS,MOVE', '--early-second', '3', '--l05-gate', gate] + (['--l05-recipe-late'] if late else []))))
            finally:
                for k_ in env:
                    os.environ.pop(k_, None)
            j_ = json.load(open(o + '/RUN.json')) if os.path.isfile(o + '/RUN.json') else {}
            return rc_, lg(o), j_
        g18 = t + '/gate18_go'; rc, x, j18 = gate_run18(t + '/o18go', 'tg18go', g18, 4.0, 'GO 20261006 flawless\nRECIPE %s\n' % rec, recB)
        ok.append(('edition 18 (L): --l05-recipe-late: the base (no A6D root, no C13.day root, no days row of D) passed the start; the gate\'s GO '
                   'named the day\'s recipe; it was checked, said, and layer 0.5 ran on it (its L05 RECIPE line); RUN.json l05_recipe the day\'s, '
                   'l05_recipe_late base and late; the verdict the first line; rc 0', rc == 0
                   and 0 <= x.find('L05 GATE %s: layer 0 ended rc 0' % g18) < x.find('L05 RECIPE LATE %s (sha16 %s)' % tuple(rec.split('@')))
                   < x.find('L05 GATE %s: GO after' % g18) < x.find('STEP layer 0.5 engine')
                   and ('L05 RECIPE %s (sha16 %s)' % tuple(rec.split('@'))) in x and ('L05 RECIPE %s (sha16' % recB.split('@')[0]) not in x
                   and j18.get('l05_recipe') == rec.split('@') and j18.get('l05_recipe_late') == {'base': recB.split('@'), 'late': rec.split('@')}
                   and (j18.get('l05_gate') or {}).get('verdict') == 'GO 20261006 flawless'))
        bad18 = []
        for i, (why, text, base, msg) in enumerate((
                ('GO without a RECIPE line', 'GO 20261006 flawless\n', recB, 'GO without one RECIPE <file>@<sha16> line (0 of them)'),
                ('a late recipe at a wrong sha16', 'GO x\nRECIPE %s@%s\n' % (rec.split('@')[0], '0' * 16), recB, 'is not <file>@<its sha16>'),
                ('a late recipe with another schedule', 'GO x\nRECIPE %s\n' % recS, recB, 'changes the base\'s schedule'),
                ('a late recipe without the day\'s A6D root', 'GO x\nRECIPE %s\n' % recB, recB, 'no A6D day root'))):
            g_ = t + '/gate18_bad%d' % i; W(g_, text)
            rc, x, j_ = gate_run18(t + '/o18bad%d' % i, 'tg18b%d' % i, g_, None, None, base)
            if rc == 0 or ('STOP: L05 GATE %s: ' % g_) not in x or msg not in x or 'STEP layer 0.5 engine' in x or \
                    not (j_.get('l05_gate') or {}).get('verdict', '').startswith('STOP'):
                bad18.append('%s (rc %s; %s)' % (why, rc, [l for l in x.splitlines() if 'L05 GATE' in l][-1:]))
        ok.append(('edition 18 (L): the gate STOPS the run, the engine never started, when its GO has no RECIPE line, a recipe at a wrong '
                   'sha16, one changing the base\'s schedule, one without the day\'s A6D root (4 cases)', not bad18))
        if bad18:
            print('V18 LATE STOPS NOT MADE: %s' % bad18)
        m22 = t + '/M80_DAY.tsv'; W(m22, open(cp80).read() + '# the day copy (edition 22 (N))\n'); M22 = '%s@%s' % (m22, sha16(m22))   # edition 22 (N)
        g22 = t + '/gate22_go'; rc, x, j22 = gate_run18(t + '/o22go', 'tg22go', g22, 4.0, 'GO 20261006 flawless\nRECIPE %s\nMEMBERS %s\n' % (rec, M22), recB)
        ok.append(('edition 22 (N): the gate\'s MEMBERS line (the day\'s members file) replaced --l05-members: said, used by layer 0.5 (its L05 MEMBERS line), '
                   'RUN.json l05_members_late; rc 0', rc == 0 and ('L05 MEMBERS LATE %s' % M22) in x and ('L05 MEMBERS %s (sha16 %s)' % (m22, sha16(m22))) in x
                   and (j22.get('l05_members_late') or {}).get('late') == M22.split('@')))
        first22 = next(l.split('\t')[0] for l in open(cp80) if l.strip() and not l.startswith(('#', 'producer\t')))
        m22o = t + '/M80_OTHER.tsv'; W(m22o, ''.join(l for l in open(cp80) if l.split('\t')[0] != first22)); M22O = '%s@%s' % (m22o, sha16(m22o))
        bad22 = []
        for i, (why, text, msg) in enumerate((
                ('a members file at a wrong sha16', 'GO x\nRECIPE %s\nMEMBERS %s@%s\n' % (rec, m22, '0' * 16), 'is not <file>@<its sha16>'),
                ('a members file with another member set', 'GO x\nRECIPE %s\nMEMBERS %s\n' % (rec, M22O), 'its members are not the recipe\'s parts'),
                ('two MEMBERS lines', 'GO x\nRECIPE %s\nMEMBERS %s\nMEMBERS %s\n' % (rec, M22, M22), 'GO with 2 MEMBERS lines'))):
            g_ = t + '/gate22_bad%d' % i; W(g_, text)
            rc, x, j_ = gate_run18(t + '/o22bad%d' % i, 'tg22b%d' % i, g_, None, None, recB)
            if rc == 0 or ('STOP: L05 GATE %s: ' % g_) not in x or msg not in x or 'STEP layer 0.5 engine' in x:
                bad22.append('%s (rc %s; %s)' % (why, rc, [l for l in x.splitlines() if 'L05 GATE' in l][-1:]))
        ok.append(('edition 22 (N): the gate STOPS the run, the engine never started, on a members file at a wrong sha16, with another member set, '
                   'or two MEMBERS lines (3 cases)', not bad22))
        if bad22:
            print('V22 MEMBERS STOPS NOT MADE: %s' % bad22)
        g18s = t + '/gate18_sealed'
        rc, x, j_ = gate_run18(t + '/o18sealed', 'tg18s', g18s, 6.0, 'GO 20261006 flawless\n', rec, env={'FAKE_CLOSE_SLOW': '0.2', 'FAKE_CLOSE_RC': '5'}, late=False)
        ok.append(('edition 18 (L1): the second pool ended rc 5 AFTER the seal while the engine waited: no STOP, said once; GO 6 s after the '
                   'start, then the engine ran; rc 0', rc == 0 and x.count('AFTER the seal') == 1
                   and 0 <= x.find('the second pool ended rc 5 AFTER the seal') < x.find('L05 GATE %s: GO after' % g18s) < x.find('STEP layer 0.5 engine')))
        g18n = t + '/gate18_noseal'
        rc, x, j_ = gate_run18(t + '/o18noseal', 'tg18n', g18n, 6.0, 'GO 20261006 flawless\n', rec, env={'FAKE_POOL2_RC': '5'}, late=False)
        ok.append(('edition 18 (L1): the second pool ended rc 5 with the day NOT sealed: the gate STOPS as edition 17 (the engine never started)',
                   rc != 0 and 'STOP: L05 GATE %s: STOP the second pool ended rc 5 while the engine waited' % g18n in x and 'STEP layer 0.5 engine' not in x))
        bad18r = []
        for i, (why, extra) in enumerate((('without --l05-gate', ['--split', spo, '--overlap', 'WORDS', '--l05-recipe', rec, '--l05-recipe-late']),
                                          ('without --l05-recipe', ['--split', spo, '--overlap', 'WORDS', '--l05-gate', t + '/g', '--l05-recipe-late']))):
            o18 = t + '/o18_ref%d' % i
            try:
                main(A(*(['--out', o18, '--name', 'tg18r%d' % i, '--layers', '0,05', '--store-dir', st, '--l05-members', M80] + extra)))
                bad18r.append(why + ' (no STOP)')
            except SystemExit as e:
                if ('--l05-recipe-late needs --l05-gate and --l05-recipe' not in str(e) and 'needs --split, --l05-recipe' not in str(e)) or os.path.exists(o18):
                    bad18r.append('%s (%s)' % (why, str(e)[:160]))
        ok.append(('edition 18 (L): --l05-recipe-late refused before anything: without --l05-gate, without --l05-recipe (2 cases; the second by '
                   'edition 12\'s own check: --overlap needs --l05-recipe)', not bad18r))
        if bad18r:
            print('V18 REFUSALS NOT MADE: %s' % bad18r)
        bad = []; W(ar + '/eng_old.py', 'print(1)\n')
        for why, extra, msg in (('without --split', ['--overlap', 'WORDS'], 'needs --split'),
                                ('an engine without L05_OVERLAP_DIR', ['--split', spo, '--overlap', 'WORDS', '--l05-recipe',
                                                                       recipe(ar + '/R12.tsv', engine='%s@%s' % (ar + '/eng_old.py', sha16(ar + '/eng_old.py')))],
                                 'does not read L05_OVERLAP_DIR')):
            o = t + '/o12_bad_%d' % len(bad + [0])
            args = ['--out', o, '--name', 'tovx', '--layers', '0,05', '--store-dir', st, '--l05-members', M80] + (['--l05-recipe', rec] if '--l05-recipe' not in extra else []) + extra
            try:
                main(A(*args)); bad.append(why + ' (no STOP)')
            except SystemExit as e:
                if msg not in str(e) or os.path.exists(o):
                    bad.append('%s (%s)' % (why, str(e)[:160]))
        ok.append(('edition 12 (O): --overlap refused before anything without --split, or with an engine that does not read L05_OVERLAP_DIR (2 cases)', not bad))
        if bad:
            print('V12 OVERLAP REFUSALS NOT MADE: %s' % bad)
    finally:
        g.update(keep8)


def v9_units(t, c, D, A, lg, ok):
    """edition 9: (P) --split, (W) --l0-swap, (Q) --equiv and the PATHS line on the planted world (its plan: A1 and PREP_X)"""
    W = lambda p, x: (os.makedirs(os.path.dirname(p), exist_ok=True), open(p, 'w').write(x), p)[2]
    sp = lambda p: '%s@%s' % (p, sha16(p))
    keep = dict(os.environ)
    try:
        s = c['S']; l1 = W(t + '/v9/L0.txt', '# layer 0\nA1\n'); l2 = W(t + '/v9/L05.txt', 'PREP_X\n')
        Dm = shift(D, -1); vf = t + '/v9/volat/%s_r11' % Dm; seal = W(vf + '/SEAL_%s.tsv' % Dm, '# seal\n')
        eq = W(t + '/v9/EQUIV.tsv', '# pairs\nproducer C2 prod_C2_v8.py b867df41fc3927c4\tproducer C2 prod_C2_v7.py 416a7ceb83d2d1fd\n')
        o = t + '/o9'
        rc = main(A('--out', o, '--name', 'tsp', '--layers', '0', '--split', '%s,%s' % (sp(l1), sp(l2)), '--l0-swap', '%s=%s@%s' % (Dm, vf, sha16(seal)),
                    '--equiv', sp(eq)))
        day = s + '/work_DB2/drivers_tsp/r2_l0b/' + D
        a1 = open(day + '/ARGS_first.txt').read().split('\n') if os.path.isfile(day + '/ARGS_first.txt') else []
        a2 = open(day + '/ARGS_second.txt').read().split('\n') if os.path.isfile(day + '/ARGS_second.txt') else []
        x = lg(o) if os.path.isfile(o + '/RUN.log') else ''; j = json.load(open(o + '/RUN.json')) if os.path.isfile(o + '/RUN.json') else {}
        ok.append(('edition 9 (P): two pools of the one test day: the first with layer 0\'s list (no close: not sealed after it), the second with layer '
                   '0.5\'s day-build list and the first list as its earlier parts, then sealed; both timed; RUN.json names the lists and the times',
                   rc == 0 and a1[:1] == ['%s|r8|tsp|A1:100|-' % D] and a2[:1] == ['%s|r8|tsp|PREP_X:101|A1' % D] and os.path.isfile(day + '/SEAL_%s.tsv' % D)
                   and 'SPLIT LAYER 0 %s: 1 members in' % D in x and 'SPLIT LAYER 0.5 DAY-BUILD %s: 1 members' % D in x
                   and os.path.isfile(o + '/L0_POOL.log') and os.path.isfile(o + '/L05DB_POOL.log')
                   and j.get('split', {}).get('files') == [[l1, sha16(l1)], [l2, sha16(l2)]] and len(j.get('split', {}).get('times') or []) == 2))
        ok.append(('edition 9 (W): the l0 root holds the swapped day\'s version folder; said in the log and RUN.json',
                   os.path.realpath(o + '/l0root/' + Dm) == os.path.realpath(vf) and 'L0 SWAP %s -> %s' % (Dm, vf) in x
                   and j.get('swaps') == {Dm: [vf, sha16(seal)]}
               and os.path.islink(s + '/work_DB2/drivers_tsp/r2_l0b/' + Dm) and os.path.realpath(s + '/work_DB2/drivers_tsp/r2_l0b/' + Dm) == os.path.realpath(vf)
               and 'TEST ROOT LINK %s/work_DB2/drivers_tsp/r2_l0b/%s -> %s' % (s, Dm, vf) in x))   # edition 19 (Y)
        ok.append(('edition 9 (Q): DB2_EQUIV set for the pools (both saw the file); said in the log and RUN.json; the PATHS line',
                   a1[1:2] == [L(eq)] and a2[1:2] == [L(eq)] and 'EQUIV %s (sha16 %s)' % (eq, sha16(eq)) in x and j.get('equiv') == [eq, sha16(eq)]
                   and 'PATHS: out %s; layer 0 home' % o in x and 'swap %s %s' % (Dm, vf) in x))
        os.environ.pop('DB2_EQUIV', None)
        bad = []
        l3 = W(t + '/v9/L05b.txt', 'A1\nPREP_X\n'); l4 = W(t + '/v9/L05c.txt', 'PREP_Y\n'); l5 = W(t + '/v9/L0b.txt', 'A1\nA1\n')
        cases = (('a wrong sha16', ['--split', '%s@%s,%s' % (l1, '0' * 16, sp(l2))], '--split'),
                 ('one list', ['--split', sp(l1)], '--split'),
                 ('a member in both lists', ['--split', '%s,%s' % (sp(l1), sp(l3))], 'in both'),
                 ('a member twice', ['--split', '%s,%s' % (sp(l5), sp(l2))], 'twice'),
                 ('without layer 0', ['--split', '%s,%s' % (sp(l1), sp(l2)), '--layers', '1'], 'layers with 0'),
                 ('the swap of D', ['--l0-swap', '%s=%s@%s' % (D, vf, sha16(seal))], '--l0-swap'),
                 ('a swap folder not <day>_r<n>', ['--l0-swap', '%s=%s@%s' % (Dm, t + '/v9/volat', sha16(seal))], '--l0-swap'),
                 ('a swap SEAL at another sha16', ['--l0-swap', '%s=%s@%s' % (Dm, vf, '0' * 16)], 'not 0000'),
                 ('a swap folder without its SEAL', ['--l0-swap', '%s=%s@%s' % (Dm, t + '/v9/volat2/%s_r12' % Dm, sha16(seal))], 'no SEAL'),
                 ('an equiv at another sha16', ['--equiv', '%s@%s' % (eq, '0' * 16)], '--equiv'),
                 ('an equiv line of two producers', ['--equiv', sp(W(t + '/v9/EQ2.tsv', 'producer C2 a.py 0123456789abcdef\tproducer A6 b.py 0123456789abcdef\n'))], 'not \'producer'))
        os.makedirs(t + '/v9/volat2/%s_r12' % Dm)
        for i, (why, extra, msg) in enumerate(cases):
            o = t + '/o9_bad%d' % i
            args = ['--out', o, '--name', 'tb9x%d' % i] + (['--layers', '0'] if '--layers' not in extra else []) + extra
            try:
                main(A(*args)); bad.append(why + ' (no STOP)')
            except SystemExit as e:
                if msg not in str(e) or os.path.exists(o):
                    bad.append('%s (%s)' % (why, str(e)[:160]))
        ok.append(('edition 9: refused before anything: a wrong sha16, one list, a member in both lists, a member twice, without layer 0, the swap of '
                   'D, a swap folder not <day>_r<n>, a swap SEAL at another sha16, a swap without its SEAL, an equiv at another sha16, an equiv '
                   'line of two producers (11 cases)', not bad))
        if bad:
            print('V9 REFUSALS NOT MADE: %s' % bad)
        bad = []
        for i, (why, lists, env, msg) in enumerate((
                ('the lists miss a member of the plan', (l1, l4), {}, 'in the plan, in no list: PREP_X'),
                ('the first pool fails', (l1, l2), {'FAKE_SPLIT1_RC': '3'}, 'first pool (layer 0, 1 members) rc 3'),
                ('the first pool leaves a part unwritten', (l1, l2), {'FAKE_SPLIT1_DROP': 'A1'}, 'no part of A1'))):
            o = t + '/o9_run%d' % i; os.environ.update(env)
            try:
                rc = main(A('--out', o, '--name', 'tr9x%d' % i, '--layers', '0', '--split', '%s,%s' % (sp(lists[0]), sp(lists[1]))))
            finally:
                for k in env:
                    os.environ.pop(k, None)
            d9 = s + '/work_DB2/drivers_tr9x%d/r2_l0b/%s' % (i, D)
            if rc != 5 or msg not in lg(o) or os.path.exists(d9 + '/ARGS_second.txt') or os.path.exists(d9 + '/SEAL_%s.tsv' % D):
                bad.append('%s (rc %s)' % (why, rc))
        ok.append(('edition 9 (P): STOP with layer 0.5\'s day-build pool not started and the day not sealed when the lists miss a member of the '
                   'plan, the first pool fails, or it leaves a part unwritten (3 cases)', not bad))
        if bad:
            print('V9 SPLIT STOPS NOT MADE: %s' % bad)
        os.environ.update(FAKE_CLOSE_SLOW='3', FAKE_CLOSE_RC='5')                                                     # edition 11 (S2)
        try:
            o = t + '/o11'
            rc = main(A('--out', o, '--name', 'ts11', '--layers', '0,05', '--split', '%s,%s' % (sp(l1), sp(l2))))
        finally:
            for k in ('FAKE_CLOSE_SLOW', 'FAKE_CLOSE_RC'):
                os.environ.pop(k, None)
        x = lg(o) if os.path.isfile(o + '/RUN.log') else ''; j = json.load(open(o + '/RUN.json')) if os.path.isfile(o + '/RUN.json') else {}
        d11 = s + '/work_DB2/drivers_ts11/r2_l0b/' + D
        ended = float(open(d11 + '/CLOSE_ENDED.txt').read()) if os.path.isfile(d11 + '/CLOSE_ENDED.txt') else 0.0
        ok.append(('edition 11 (S2): at the close\'s seal check the command goes on (layer 0.5\'s engine starts while the close still runs: its end '
                   'after the engine\'s start), the pool is waited for at the end and its rc 5 said and in RUN.json; the run itself rc 0',
                   rc == 0 and 'go on BESIDE' in x and 'SPLIT LAYER 0.5 DAY-BUILD CLOSE %s: the close\'s day check and compare ended rc 5' % D in x
                   and x.index('STEP layer 0.5 engine') < x.index('SPLIT LAYER 0.5 DAY-BUILD CLOSE') and ended > 0
                   and j.get('split', {}).get('close_rc') == 5))
    finally:
        os.environ.clear(); os.environ.update(keep)


def flow_test(t, ok):
    g = globals(); names = ('S', 'R', 'VOLAT_L0B', 'VOLAT_L05', 'L0H', 'L05H', 'T', 'CODE', 'SETTINGS_L1', 'V7_DIR', 'LYR', 'PROGS', 'SB_REUSE',
                            'CACHES', 'CLONE', 'ARCHIVE', 'POOL_ENV', 'V7_PIN', 'ENGINE_PIN', 'VIEWS')
    keep = dict((k, g[k]) for k in names)
    try:
        c, D, pins = planted(t)
        g.update(c); g['PROGS'] = pins; g['V7_PIN'] = sha16(c['V7_DIR'] + '/prod_L1_v7_arch.py'); g['ENGINE_PIN'] = sha16(c['L05H'] + '/' + ENGINE_REL)
        pin0, pin5 = sha16(c['L0H'] + '/MANIFEST.tsv'), sha16(c['L05H'] + '/MANIFEST.tsv')
        inforce = dict((k, listing(v)) for k, v in c['LYR'].items()); l0b0 = listing(c['VOLAT_L0B'])
        A = lambda *x: cli([D, '--job', '10999', '--l0-pin', pin0, '--l05-pin', pin5] + list(x))
        lg = lambda o: open(o + '/RUN.log').read()
        old = CAPTURE.replace('DB.pe_newest()', 'DB.editions()')                            # edition 3 (1): the planted break = edition 2's capture
        c0 = c['L0H'] + '/value_audit/code'; os.makedirs(t + '/views_cap')
        r1 = subprocess.run([sys.executable, '-B', '-c', old, t + '/cap_old.json', 'day_build_v58.py', 'pool', D, '--test', 'tc', '--tag', 'r8', '--only', 'IN', '--print'],
                            cwd=c0, env=dict(os.environ, DB2_VIEWS=t + '/views_cap'), capture_output=True, text=True)
        r2 = subprocess.run([sys.executable, '-B', '-c', CAPTURE, t + '/cap_new.json', 'day_build_v58.py', 'pool', D, '--test', 'tc', '--tag', 'r8', '--only', 'IN', '--print'],
                            cwd=c0, env=dict(os.environ, DB2_VIEWS=t + '/views_cap'), capture_output=True, text=True)
        ok.append(('edition 3 (1), job 10994: edition 2\'s capture stops on the view main makes (planted, as the real one); edition 3\'s reads the register\'s '
                   'newest rows (B9: IN, then OUT: left out)', r1.returncode != 0 and 'FileNotFoundError' in r1.stderr and r2.returncode == 0
                   and json.load(open(t + '/cap_new.json'))['xs'][0].split('|')[3] == 'A1:100,PREP_X:101'))
        o = t + '/out_p'
        rc = main(A('--out', o, '--print', '--name', 'tp'))
        x = lg(o)
        ok.append(('print: the plan made for real (IN = the IN members, preps too), every later step printed, nothing built', rc == 0
                   and 'PLAN %s TEST tp against r8: 2 members (A1,PREP_X)' % D in x and 'STEP L5 slice' in x and 'STEP L2 v4' in x
                   and not os.path.exists(o + '/homes') and not os.path.exists(o + '/l0root') and not os.path.exists(c['S'] + '/work_DB2/drivers_tp')))
        o = t + '/out_f'
        rc = main(A('--out', o, '--name', 'tf'))
        x = lg(o); j = json.load(open(o + '/RUN.json'))
        tday = c['S'] + '/work_DB2/drivers_tf/r2_l0b/' + D; view = os.path.realpath(o + '/l0v/%s_r10999' % D)
        ok.append(('full: layer 0 in TEST mode, sealed in work_DB2/drivers_tf, the pool got the whole plan, volat_l0b untouched; the l0 root\'s day '
                   'is the test day as a version folder <D>_r<job> (hard links)', os.path.isfile(tday + '/SEAL_%s.tsv' % D)
                   and open(tday + '/ARGS.txt').read().startswith('%s|r8|tf|A1:100,PREP_X:101|-' % D) and listing(c['VOLAT_L0B']) == l0b0
                   and os.path.realpath(o + '/l0root/' + D) == view and listing(view) == listing(tday)
                   and os.stat(view + '/A1.tsv.gz').st_ino == os.stat(tday + '/A1.tsv.gz').st_ino))
        saw = open(o + '/l05/%s_htf/SAW.txt' % D).read().split('\n')
        ok.append(('full: layer 0.5 passes its gate on the test day (a <D>_r<n> folder), through the l0 root and its pin, with the run\'s views; '
                   'layer 1 reads the l0 root and the l05 view (I33)',
                   saw[0] == view and saw[1] == saw[0] and saw[3] == o + '/views' and os.path.realpath(o + '/l05view/' + D) == os.path.realpath(o + '/l05/%s_htf' % D)
                   and '"--l0b", "%s/l0root"' % o in open(o + '/L1_v9.log').read() and '--settings %s/settings/SETTINGS_L1_V6.tsv' % o in x))
        fire = json.load(open(o + '/homes/L1/%s_r1/parts/FIRE/part.json' % D))
        ok.append(('full: L1\'s FIRE saw the test day and the settings copy\'s I33 root = the l05 view', fire['l0'] == view
                   and fire['i33'] == o + '/l05view'))
        tw = open(final_of(o + '/homes/L1T', D) + '/FROM.txt').read()
        l2 = json.load(open(final_of(o + '/homes/L2', D) + '/parts/FIRE/part.json'))
        ok.append(('full: the twin exports the test L1 day, L2 reads the twin, L5 reads the test L2 and L4, the slices the twin, L1 and L4',
                   tw == final_of(o + '/homes/L1', D) and l2['from'] == tw and '"--l2", "%s/homes/L2", "--l4", "%s/homes/L4"' % (o, o) in open(o + '/L5_v4.log').read()
                   and '"--no-state"' in open(o + '/L2_v4.log').read()
                   and '"--l1", "%s/homes/L1T", "--l1w", "%s/homes/L1"' % (o, o) in open(o + '/L5_slice.log').read()))
        ok.append(('full: every test home a mirror (the day left out, built whole here; the failed .tmp left out), the homes in force untouched',
                   all(listing(v) == inforce[k] for k, v in c['LYR'].items()) and os.path.islink(o + '/homes/L1/20261004')
                   and os.path.dirname(final_of(o + '/homes/L5', D)) == os.path.realpath(o + '/homes/L5') and not os.path.lexists(o + '/homes/L5/%s_r9.tmp' % D)
                   and os.path.basename(final_of(o + '/homes/L1', D)) == '%s_r3' % D))
        ok.append(('full: the compares (layer 0 rows, 0.5, L1 SAME_ARRAYS: FIRE saw another l0 day, L2, L4, L5, the twin), rc 0, RUN.json',
                   rc == 0 and 'COMPARE L1: PARTS COMPARE %s: 9 SAME, 1 SAME_ARRAYS, 0 DIFFERENT, 0 MISSING, 0 EXTRA of 10' % D in x
                   and 'COMPARE L5: PARTS COMPARE %s: 6 SAME' % D in x and 'COMPARE L1T: TWIN %s SAME' % D in x and 'COMPARE 0: ROWS COMPARE' in x
                   and j['built'] == ['0', '05', '1', '1T', '2', '4', '5'] and j['roots']['L5'] == o + '/homes/L5'))
        ok.append(('full: every program got the Mac\'s copy of prod_L1_v7_arch.py (L1_V7_DIR), the homes as made (the register moved out)',
                   all(('"v7": "%s"' % c['V7_DIR']) in open(o + '/%s.log' % n).read() for n in ('L1_v9', 'L1_win', 'L2_v4', 'L5_slice'))
                   and os.path.isfile(o + '/home_outputs/L0_v1/value_audit/registers/DAY_COMPLETE_%s_tf.tsv' % D)
                   and os.listdir(c['L0H'] + '/value_audit/registers') == ['PRODUCER_EDITIONS.tsv'] and 'HOMES: ' in x and 'as made' in x))   # edition 3: the planted register stays
        o2 = t + '/out_1'
        rc = main(A('--out', o2, '--layers', '1'))
        x = lg(o2); fire = json.load(open(o2 + '/homes/L1/%s_r1/parts/FIRE/part.json' % D))
        ok.append(('--layers 1 alone: layer 0 and the settings in force, compared SAME with the home in force', rc == 0 and fire['l0'] == os.path.realpath(c['VOLAT_L0B'] + '/' + D)
                   and fire['i33'] == c['VOLAT_L05'] and 'COMPARE L1: PARTS COMPARE %s: 10 SAME, 0 SAME_ARRAYS' % D in x and 'STEP L1 twin' not in x
                   and 'STEP plan l0' not in x and 'STEP L2' not in x))
        o3 = t + '/out_a1'
        rc = main(A('--out', o3, '--only', '1=A1', '--base', o))
        x = lg(o3); fin = final_of(o3 + '/homes/L1', D); man = open(fin + '/MANIFEST_%s.tsv' % D).read()
        ok.append(('--only 1=A1 --base: one family rebuilt on the full run\'s day, the rest carried by reference, all SAME as the full run',
                   rc == 0 and '"--families", "A1"' in open(o3 + '/L1_v9.log').read() and '%s_r1/parts/READ.C1' % D in man and '%s_r4/parts/READ.A1' % D in man
                   and 'COMPARE L1: PARTS COMPARE %s: 10 SAME, 0 SAME_ARRAYS, 0 DIFFERENT' % D in x and 'STEP L4' not in x
                   and json.load(open(o3 + '/homes/L1/%s_r4/parts/FIRE/part.json' % D))['l0'] == view))
        o4 = t + '/out_cp'
        rc = main(A('--out', o4, '--only', '4=CP', '--base', o)); x = lg(o4)
        ok.append(('--only 4=CP --base: --families CP --force, the other families carried, all SAME', rc == 0
                   and '"--families", "CP", "--force"' in open(o4 + '/L4_v4.log').read() and 'COMPARE L4: PARTS COMPARE %s: 3 SAME, 0 SAME_ARRAYS, 0 DIFFERENT' % D in x))
        o5 = t + '/out_sl'
        rc = main(A('--out', o5, '--only', '5=slice', '--base', o)); x = lg(o5)
        ok.append(('--only 5=slice --base: the slices alone on the full run\'s L5 day (the twin made), all SAME', rc == 0 and 'STEP L5 v4' not in x
                   and 'STEP L1 twin' in x and 'COMPARE L5: PARTS COMPARE %s: 6 SAME, 0 SAME_ARRAYS, 0 DIFFERENT' % D in x))
        o6 = t + '/out_v4'
        rc = main(A('--out', o6, '--only', '5=v4', '--base', o)); x = lg(o6)
        ok.append(('--only 5=v4 --base: DP to REC built whole, compared on those 4', rc == 0 and 'STEP L5 slice' not in x
                   and 'COMPARE L5: PARTS COMPARE %s: 4 SAME, 0 SAME_ARRAYS, 0 DIFFERENT, 0 MISSING, 0 EXTRA of 4' % D in x))
        o7 = t + '/out_l0'
        rc = main(A('--out', o7, '--only', '0=A1', '--base', o, '--name', 'ta')); x = lg(o7)
        ok.append(('--only 0=A1 --base: one member in its own test, compared with the full run\'s layer 0, no later layer', rc == 0
                   and 'PLAN %s TEST ta against r8: 1 members (A1)' % D in x and ('compare_rows_v1.py %s %s/l0root ' % (D, o)) in x and 'STEP L1' not in x
                   and 'STEP words pre' not in x))
        o8 = t + '/out_x'
        os.environ['FAKE_FAIL'] = 'L2_v4'
        try:
            rc = main(A('--out', o8, '--layers', '2,4,5')); x = lg(o8)
        finally:
            os.environ.pop('FAKE_FAIL')
        ok.append(('a failed step stops: L2 rc 1, no layer 4 or 5, RUN.json says rc 5', rc == 5 and 'STOP: L2 v4 rc 1' in x and 'STEP L4' not in x
                   and json.load(open(o8 + '/RUN.json'))['rc'] == 5))
        o9 = t + '/out_s'
        os.environ['FAKE_SKIP'] = 'L4_v4'
        try:
            rc = main(A('--out', o9, '--layers', '4')); x = lg(o9)
        finally:
            os.environ.pop('FAKE_SKIP')
        ok.append(('a program that ends rc 0 with no new day (a silent skip) stops', rc == 5 and 'STOP: L4 v4 made no new sealed day' in x))
        o10 = t + '/out_n'
        os.environ['FAKE_NOSEAL'] = '1'
        try:
            rc = main(A('--out', o10, '--name', 'tn')); x = lg(o10)
        finally:
            os.environ.pop('FAKE_NOSEAL')
        ok.append(('layer 0 not sealed: no later layer', rc == 5 and 'is not sealed' in x and 'STEP words pre' not in x))
        os.rename(c['S'] + '/packs_l0b/book_ticker_v2/ETHUSDT/%s.npz' % D, c['S'] + '/aside.npz')
        try:
            rc = main(A('--out', t + '/out_k', '--name', 'tk')); x = lg(t + '/out_k')
        finally:
            os.rename(c['S'] + '/aside.npz', c['S'] + '/packs_l0b/book_ticker_v2/ETHUSDT/%s.npz' % D)
        ok.append(('a pack that is not fresh stops before the plan (job 10969)', rc == 5 and 'NOT FRESH' in x and 'STEP plan l0' not in x))
        rc = main(A('--out', t + '/out_pe', '--name', 'tpe', '--layers', '0', '--pool-env', 'FAKE_PE=42'))
        ok.append(('--pool-env: the variable reaches layer 0\'s pool', rc == 0 and 'POOL ENV --pool-env: FAKE_PE=42' in lg(t + '/out_pe')
                   and open(c['S'] + '/work_DB2/drivers_tpe/r2_l0b/%s/ARGS.txt' % D).read().split('\n')[2] == '42'))
        open(t + '/MEM.tsv', 'w').write('# a table\nmember\tmb\tpeak_max_mb\nA1\t2500\t2000\nPREP_X\t700\t500\nZ9\t900\t700\n')
        open(t + '/ORDER.txt', 'w').write('# order\nPREP_X\nA1\n')
        rc = main(A('--out', t + '/out_mt', '--name', 'tm', '--layers', '0', '--mem-table', t + '/MEM.tsv', '--order-file', t + '/ORDER.txt')); x = lg(t + '/out_mt')
        args = open(c['S'] + '/work_DB2/drivers_tm/r2_l0b/%s/ARGS.txt' % D).read().split('\n')
        bp = open(c['S'] + '/work_DB2/drivers_tm/r2_l0b/%s/BUILD_PLAN.tsv' % D).read(); j = json.load(open(t + '/out_mt/RUN.json'))
        ok.append(('edition 3 (2): --mem-table: the pool counts A1 at the table\'s 2,500 MB and PREP_X at 700; BUILD_PLAN the same; '
                   'said in the log; RUN.json names it', rc == 0 and args[0].startswith('%s|r8|tm|A1:2500,PREP_X:700|-' % D) and 'A1:2500,PREP_X:700' in bp
                   and '2 changed (A1 100->2500, PREP_X 101->700); 0 kept at the plan\'s MB (none)' in x and j['mem_table'] == [t + '/MEM.tsv', sha16(t + '/MEM.tsv')]))
        open(t + '/MEMS.tsv', 'w').write('member\tmb\nA1\t2500\n')
        try:
            main(A('--out', t + '/out_ms', '--name', 'ts', '--layers', '0', '--mem-table', t + '/MEMS.tsv')); stopped = False
        except (SystemExit, Exception) as e:                                             # any other exception is this unit's FAIL
            stopped = isinstance(e, SystemExit) and 'does not name 1 member(s) of the plan: PREP_X' in str(e)
        ok.append(('edition 4 (F1): a memory table that does not name a member of the plan (PREP_X) stops; nothing is counted at the plan\'s MB', stopped
                   and not os.path.exists(c['S'] + '/work_DB2/drivers_ts')))
        ok.append(('edition 3 (3): --order-file: the pool\'s DB2_ORDER_FILE, said in the log, in RUN.json', args[3] == t + '/ORDER.txt'
                   and 'ORDER FILE %s (sha16 %s): 2 names, first PREP_X, A1' % (t + '/ORDER.txt', sha16(t + '/ORDER.txt')) in x
                   and j['order_file'] == [t + '/ORDER.txt', sha16(t + '/ORDER.txt')]))
        bad = []
        for why, txt, msg in (('a member twice', 'member\tmb\nA1\t900\nA1\t800\n', 'names A1 twice'), ('no mb column', 'member\tpeak\nA1\t900\n', 'no member and mb columns'),
                              ('under 600 MB', 'member\tmb\nA1\t500\n', 'at 500 MB (at least 600)')):
            open(t + '/MEMB.tsv', 'w').write(txt)
            try:
                mem_spec('A1:100', read_mem_table(t + '/MEMB.tsv')); bad.append(why)
            except SystemExit as e:
                if msg not in str(e):
                    bad.append(why + ': ' + str(e))
        ok.append(('edition 3 (2): a memory table with a member twice, no mb column or under 600 MB stops (3 cases)', not bad))
        rc = main(A('--out', t + '/out_ar', '--name', 'tr', '--store', 'archive', '--layers', '0'))
        ok.append(('--store archive: VOLAT_STORE unset for the pool', rc == 0 and open(c['S'] + '/work_DB2/drivers_tr/r2_l0b/%s/ARGS.txt' % D).read().split('\n')[1] == 'UNSET'))
        rc = main(A('--out', t + '/out_fa', '--name', 'tq', '--layers', '0,05', '--fill-aside', c['S'] + '/aside'))
        ok.append(('--fill-aside: the register copy reaches the engine', rc == 0 and os.path.isfile(t + '/out_fa/L05_MEMBERS_V13P_ARCH_FILLVIEW.tsv')
                   and 'L05_MEMBERS_V13P_ARCH_FILLVIEW.tsv' in lg(t + '/out_fa')))
        rc = main(A('--out', t + '/out_pc', '--name', 'tk', '--layers', '0,05', '--pack-caps', 'A1:12000')); x = lg(t + '/out_pc')
        pcm = t + '/out_pc/L05_MEMBERS_V13P_ARCH_PACKCAPS.tsv'
        saw5 = open(t + '/out_pc/l05/%s_htk/SAW.txt' % D).read().split('\n') if os.path.isfile(t + '/out_pc/l05/%s_htk/SAW.txt' % D) else []
        ok.append(('edition 5: --pack-caps: a register copy with A1 at 12000 MB in the 8th column reaches the engine, named in RUN.json', rc == 0
                   and os.path.isfile(pcm) and [l.rstrip('\n').split('\t')[7] for l in open(pcm) if l.startswith('A1\t')] == ['12000'] and len(saw5) > 4 and saw5[4] == pcm
                   and json.load(open(t + '/out_pc/RUN.json'))['pack_caps'][0] == pcm))
        os.environ['FAKE_BASE'] = '/base'
        try:
            rc = main(A('--out', t + '/out_ex', '--name', 'tx', '--layers', '0')); x = lg(t + '/out_ex')
        finally:
            os.environ.pop('FAKE_BASE', None)
        rc2 = main(A('--out', t + '/out_ey', '--name', 'ty', '--layers', '0'))
        ex1 = open(c['S'] + '/work_DB2/drivers_tx/r2_l0b/%s/ARGS.txt' % D).read().split('\n')[4]; ex2 = open(c['S'] + '/work_DB2/drivers_ty/r2_l0b/%s/ARGS.txt' % D).read().split('\n')[4]
        ok.append(('edition 6 (E): the prefix\'s FAKE_PP=/aud${FAKE_BASE:+:$FAKE_BASE} reaches the pool expanded (/aud:/base with FAKE_BASE set, /aud without), said',
                   rc == 0 and rc2 == 0 and ex1 == '/aud:/base' and ex2 == '/aud' and 'POOL ENV EXPANDED as the job\'s shell would: FAKE_PP=/aud:/base' in x))
        reg5 = c['L05H'] + '/drivers/work_ARCH/registers/L05_MEMBERS_V13P_ARCH.tsv'; cp5 = t + '/MEMBERS_C.tsv'
        open(cp5, 'w').write(open(reg5).read().replace('A1\tPASS\t1\t1\ta\t', 'A1\tPASS\t1\t1\ta2\t'))
        rc = main(A('--out', t + '/out_lm', '--name', 'tl', '--layers', '0,05', '--l05-members', '%s@%s' % (cp5, sha16(cp5)), '--pack-caps', 'A1:12000')); x = lg(t + '/out_lm')
        saw6 = open(t + '/out_lm/l05/%s_htl/SAW.txt' % D).read().split('\n') if os.path.isfile(t + '/out_lm/l05/%s_htl/SAW.txt' % D) else []
        pc6 = t + '/out_lm/MEMBERS_C_PACKCAPS.tsv'
        ok.append(('edition 6 (M): --l05-members: the copy (A1\'s row changed) in place of the home\'s, named in the log and RUN.json; the pack caps applied on it '
                   'reach the engine', rc == 0 and 'L05 MEMBERS %s (sha16 %s) in place of the home\'s: 1 rows differ: A1' % (cp5, sha16(cp5)) in x
                   and len(saw6) > 4 and saw6[4] == pc6 and '\ta2\t' in open(pc6).read() and json.load(open(t + '/out_lm/RUN.json'))['l05_members'] == [cp5, sha16(cp5), ['A1']]))
        bad6 = []
        open(t + '/MEMBERS_D.tsv', 'w').write(open(reg5).read() + 'ZZ\tPASS\t1\t1\tz\t-\t1\t-\n')
        for why, arg, msg in (('a wrong sha16', '%s@%s' % (cp5, '0' * 16), 'is not <file>@<its sha16>'), ('no file', t + '/nofile.tsv@' + '0' * 16, 'no file'),
                              ('another member set', '%s@%s' % (t + '/MEMBERS_D.tsv', sha16(t + '/MEMBERS_D.tsv')), 'its header or its members')):
            r6 = main(A('--out', t + '/out_lb_%d' % len(bad6 + [0]) + why[:2].replace(' ', ''), '--name', 'tb%d' % len(why), '--layers', '0,05', '--l05-members', arg))
            if r6 == 0 or msg not in lg(t + '/out_lb_%d' % len(bad6 + [0]) + why[:2].replace(' ', '')):
                bad6.append(why)
        ok.append(('edition 6 (M): --l05-members with a wrong sha16, no file, or another member set STOPS (3 cases)', not bad6))
        year_units(t, c, ok)
        v8_units(t, c, D, A, lg, ok)                                                     # edition 8
        v9_units(t, c, D, A, lg, ok)                                                     # edition 9
        rc = main(A('--out', t + '/out_pb', '--name', 'tj', '--layers', '0,05', '--pack-caps', 'NOPE:12000')); x = lg(t + '/out_pb')
        ok.append(('edition 5: --pack-caps naming a member the register lacks STOPS (planted)', rc != 0 and 'STOP: --pack-caps names NOPE' in x))
        os.makedirs(c['S'] + '/fv_ready/E1_k')
        rc = main(A('--out', t + '/out_fv', '--name', 'tv', '--layers', '0,05', '--fill-view', c['S'] + '/fv_ready')); x = lg(t + '/out_fv')
        ok.append(('--fill-view: a ready view (job 10949), only the register copy made', rc == 0 and 'STEP fill view' not in x and 'STEP fill register' in x
                   and ('fill=%s/fv_ready' % c['S']) in open(t + '/out_fv/L05_MEMBERS_V13P_ARCH_FILLVIEW.tsv').read()))
        bad = []
        for why, x_ in (('an existing out', ['--out', o]), ('both fill options', ['--out', t + '/o_ff', '--layers', '05', '--fill-view', c['S'] + '/fv_ready',
                                                                                  '--fill-aside', c['S'] + '/aside']), ('a test name in use', ['--out', t + '/o_n', '--name', 'tf']),
                        ('a wrong pin', ['--out', t + '/o_p', '--layers', '05', '--l05-pin', 'x']),
                        ('--only 0 with a later layer', ['--out', t + '/o_o', '--only', '0=A1', '--layers', '0,1']),
                        ('--only 2', ['--out', t + '/o_2', '--only', '2=FIRE']), ('--only 5=x', ['--out', t + '/o_5', '--only', '5=x']),
                        ('--only on a layer not run', ['--out', t + '/o_l', '--only', '4=CP', '--layers', '1']),
                        ('--only 05 with layer 1', ['--out', t + '/o_05', '--only', '05=A1', '--layers', '05,1']),
                        ('a base of another day', ['--out', t + '/o_b', '--layers', '1', '--base', t + '/fakebase'])):
            if why == 'a base of another day':
                os.makedirs(t + '/fakebase'); json.dump({'D': '20261004', 'roots': {}}, open(t + '/fakebase/RUN.json', 'w'))
            try:
                main(A(*x_)); bad.append(why)
            except SystemExit as e:
                if not str(e).startswith('STOP'):
                    bad.append(why + ': ' + str(e))
        ok.append(('refused before anything (10 cases: out, both fill options, name, pin, --only 0 or 05 with later layers, --only 2, 5=x, a layer not run, a base)', not bad))
        if bad:
            print('REFUSALS NOT MADE: %s' % bad)
        real_test(t, ok, c, D, pin0, pin5)
    finally:
        g.update(keep)
        for k in ('FAKE_WORK', 'FAKE_ARCHIVE'):
            os.environ.pop(k, None)


def real_test(t, ok, c, D, pin0, pin5):
    """edition 2: the REAL mode on planted homes (layers 1 to 5 over a range, straight into the homes)"""
    W = lambda p, x: (os.makedirs(os.path.dirname(p), exist_ok=True), open(p, 'w').write(x))
    v0, v5, D1, D3 = c['VOLAT_L0B'], c['VOLAT_L05'], '20261004', '20261006'
    R = lambda *x: cli([x[0], '--job', '10998', '--real', '--l0-pin', pin0, '--l05-pin', pin5] + list(x[1:]))
    lg = lambda o: open(o + '/RUN.log').read()
    live = t + '/wd/live'
    o = t + '/real_a'
    rc = dispatch(R(D1, '--to', D, '--out', o, '--homes', live)); x = lg(o); j = json.load(open(o + '/RUN.json'))
    fins = dict((k, [final_of(live + '/' + k, d) for d in (D1, D)]) for k in ('L1', 'L1T', 'L2', 'L4', 'L5'))
    ok.append(('real: 2 days of layers 1 to 5 straight into new homes, in order, every day sealed by every producer, RUN.json', rc == 0
               and all(all(f and os.path.dirname(f) == os.path.realpath(live + '/' + k) for f in fs) for k, fs in fins.items())
               and j['built'] == ['L1 v9', 'L1 notes', 'L1 win', 'L1 twin', 'L2 v4', 'L4 v4', 'L5 v4', 'L5 slice'] and j['real'] and j['to'] == D
               and os.path.basename(fins['L1'][1]) == '%s_r3' % D and '"range", "%s", "%s"' % (D1, D) in open(o + '/L2_v4.log').read()
               and '"--no-state"' in open(o + '/L2_v4.log').read() and 'ONE COMMAND REAL %s..%s (2 days)' % (D1, D) in x))
    tw = open(fins['L1T'][1] + '/FROM.txt').read()
    l2 = json.load(open(fins['L2'][1] + '/parts/FIRE/part.json'))
    ok.append(('real: the twin exports the new L1 days, L2 reads the twin home, the slices the homes', tw == fins['L1'][1] and l2['from'] == tw
               and '"--l1", "%s/L1T", "--l1w", "%s/L1"' % (live, live) in open(o + '/L5_slice.log').read()))
    W(v0 + '/%s_r8/SEAL_%s.tsv' % (D3, D3), 's'); W(v0 + '/%s_r8/A1.tsv.gz' % D3, 'a'); os.symlink('%s_r8' % D3, v0 + '/' + D3)
    W(v5 + '/%s_v13/SEAL_%s.tsv' % (D3, D3), 's'); os.symlink('%s_v13' % D3, v5 + '/' + D3)
    before = dict((k, listing(live + '/' + k)) for k in ('L1', 'L2', 'L4', 'L5'))
    o = t + '/real_b'
    rc = dispatch(R(D3, '--out', o, '--homes', live, '--state')); x = lg(o)
    kept = all(listing(live + '/' + k) >= before[k] for k in before)
    ok.append(('real: the next day continues the homes, the days before untouched; --state keeps L2\'s state', rc == 0 and kept
               and all(final_of(live + '/' + k, D3) for k in ('L1', 'L1T', 'L2', 'L4', 'L5')) and '"--no-state"' not in open(o + '/L2_v4.log').read()
               and 'already have a final' not in x))
    o = t + '/real_c'
    rc = dispatch(R(D1, '--to', D, '--out', o, '--homes', live, '--only', '1=A1')); x = lg(o)
    man = open(final_of(live + '/L1', D) + '/MANIFEST_%s.tsv' % D).read()
    ok.append(('real --only 1=A1 on days already built: one family rebuilt, a new version a day, said in the log', rc == 0
               and 'L1 v9: 2 of 2 days already have a final' in x and '%s_r4/parts/READ.A1' % D in man and '%s_r1/parts/READ.C1' % D in man
               and 'STEP L1 twin' not in x and 'STEP L2' not in x))
    os.environ['FAKE_SKIP_DAY'] = 'L4_v4:' + D
    try:
        o = t + '/real_d'; rc = dispatch(R(D1, '--to', D, '--out', o, '--homes', live, '--layers', '4')); x = lg(o)
    finally:
        os.environ.pop('FAKE_SKIP_DAY')
    ok.append(('real: a producer that skips one day of the range stops the run', rc == 5 and ('STOP: L4 v4 made no new sealed day in %s/L4 for 1 of 2 days (%s)' % (live, D)) in x))
    prod = t + '/wd/prodhomes'; os.makedirs(prod)
    for k in ('L1', 'L2', 'L4', 'L5'):
        os.symlink(c['LYR'][k], prod + '/' + k)
    D4 = '20261007'
    W(v0 + '/%s_r8/SEAL_%s.tsv' % (D4, D4), 's'); os.symlink('%s_r8' % D4, v0 + '/' + D4); W(v5 + '/%s_v13/SEAL_%s.tsv' % (D4, D4), 's'); os.symlink('%s_v13' % D4, v5 + '/' + D4)
    o = t + '/real_e'
    rc = dispatch(R(D3, '--to', D4, '--out', o, '--homes', prod, '--make-twin-home', c['LYR']['L1T'])); x = lg(o)
    th = prod + '/L1T'
    ok.append(('real --make-twin-home: the twin home made as links to the old L1 days, the new days exported beside them, the era continued',
               rc == 0 and os.path.islink(th + '/' + D) and os.path.realpath(th + '/' + D) == os.path.realpath(c['LYR']['L1T'] + '/' + D)
               and os.path.dirname(final_of(th, D4)) == os.path.realpath(th) and 'TWIN HOME %s made: 4 links' % th in x
               and os.path.dirname(final_of(prod + '/L2', D4)) == os.path.realpath(c['LYR']['L2'])))
    o = t + '/real_p'
    rc = dispatch(R(D1, '--to', D, '--out', o, '--homes', t + '/wd/nohomes', '--print')); x = lg(o)
    ok.append(('real --print: every step printed, nothing built', rc == 0 and 'STEP L5 slice' in x and not os.path.exists(t + '/wd/nohomes')))
    bad = []
    os.makedirs(t + '/wd/volat_lyr', exist_ok=True)
    for why, x_ in (('layer 0 in real', [D, '--out', t + '/r_0', '--homes', live, '--layers', '0,1']),
                    ('the old homes', [D, '--out', t + '/r_o', '--homes', t + '/wd/volat_lyr']),
                    ('--only 5=v4', [D, '--out', t + '/r_v', '--homes', live, '--only', '5=v4']),
                    ('--base', [D, '--out', t + '/r_b', '--homes', live, '--base', t + '/out_f']),
                    ('no --homes', [D, '--out', t + '/r_h']),
                    ('a day without layer 0', ['20261009', '--out', t + '/r_m', '--homes', live]),
                    ('B before A', [D, '--to', D1, '--out', t + '/r_r', '--homes', live])):
        try:
            dispatch(R(*x_)); bad.append(why)
        except SystemExit as e:
            if not str(e).startswith('STOP') or os.path.exists(x_[2]):
                bad.append(why + ': ' + str(e))
    try:
        dispatch(cli([D, '--job', '1', '--out', t + '/r_t', '--to', D])); bad.append('--to in a test run')
    except SystemExit as e:
        if not str(e).startswith('STOP'):
            bad.append('--to in a test run: ' + str(e))
    ok.append(('real: refused before anything (8 cases: layer 0, the old homes, --only 5=v4, --base, no homes, a day without layer 0, B before A, '
               '--to in a test run)', not bad))
    if bad:
        print('REAL REFUSALS NOT MADE: %s' % bad)


def unit_compare(t, ok):
    g = globals(); keep = (g['CODE'], g['PROGS'])
    try:
        code = t + '/c_code'; pins = fake_progs(code); g['CODE'] = code; g['PROGS'] = pins
        LP = load_lp()
        import numpy as np

        def day(home, D, parts):
            tmp = home + '/%s_r1.tmp' % D; os.makedirs(tmp); rows = []
            for fam, arr, meta in parts:
                ps, k = LP.write_part(tmp, 'L9', fam, arr, meta, 'e', 'e16', 's', 's16', [('i', fam, '-')])
                rows.append((fam, ps, k, '%s_r1/parts/%s' % (D, fam), 1))
            LP.write_manifest(tmp, 'L9', D, rows); LP.write_health(tmp, 'L9', D, [('H', 'X', 'PASS', 0, '', '')])
            os.rename(tmp, tmp[:-4]); LP.seal_day(tmp[:-4], 'L9', D, 'u'); LP.set_pointer(home, D, os.path.basename(tmp[:-4]))
        a1 = np.arange(10.0); a1[3] = np.nan
        day(t + '/ca', '20261005', [('A', {'x': a1, 's': np.array(['a', 'b'])}, {'m': 1}), ('B', {'x': np.arange(4)}, {'m': 1, 'k': 2}),
                                    ('C', {'x': np.arange(4)}, {}), ('D', {'x': np.zeros(3)}, {}), ('E', {'x': np.arange(3)}, {})])
        a2 = a1.copy()
        day(t + '/cb', '20261005', [('A', {'x': a2, 's': np.array(['a', 'b'])}, {'m': 1}), ('B', {'x': np.arange(4)}, {'m': 1, 'k': 3}),
                                    ('C', {'x': np.arange(4) + (np.arange(4) == 2)}, {}), ('D', {'x': np.zeros(3, np.float32)}, {}), ('F', {'x': np.arange(3)}, {})])
        r = dict((f, (s, w)) for f, s, w in compare_parts(t + '/cb', t + '/ca', '20261005'))
        ok.append(('compare: NaN = NaN and text arrays SAME; a meta key SAME_ARRAYS (named); a value or a dtype DIFFERENT; MISSING; EXTRA',
                   r['A'][0] == 'SAME' and r['B'] == ('SAME_ARRAYS', 'arrays 1 the same; meta keys differ: k') and r['C'][0] == 'DIFFERENT'
                   and 'x values' in r['C'][1] and r['D'][0] == 'DIFFERENT' and 'float32' in r['D'][1] and r['E'][0] == 'MISSING' and r['F'][0] == 'EXTRA'))
        r2 = compare_parts(t + '/cb', t + '/ca', '20261005', ['A', 'B'])
        ok.append(('compare --families: only those', [f for f, _, _ in r2] == ['A', 'B']))
        os.makedirs(t + '/cm'); n, left = mirror(t + '/cm/h', t + '/ca', '20261005', True)
        r3 = compare_parts(t + '/cm/h', t + '/ca', '20261005')
        ok.append(('compare through a mirror: the same parts by reference', all(s == 'SAME' and 'by reference' in w for _, s, w in r3) and len(r3) == 5))
    finally:
        g['CODE'], g['PROGS'] = keep
        sys.modules.pop('lyr_parts', None)


def selftest_cut14():
    src = open(ME).read()
    return [('the pack roll tool there and pinned', os.path.isfile(L(packroll_path())) and sha16(packroll_path()) == PACKROLL_PIN),
            ('(a) one roll at the start (F = the first day) and (b) one after each published day (F = D+1), both through pack_roll',
             src.count("pack_roll(rr, A, yenv['VOLAT_" + "PACKS']") == 1 and src.count("pack_roll(run, shift(D, 1), a1.year_" + "env_d['VOLAT_PACKS']") == 1
             and src.index("pack_roll(run, shift(D, 1)") > src.index("row.update(verdict='PASS'")),
            ('a failed roll is said and never stops the pass', src.count("'PACKROLL FAIL rc %d for F %s: not a " + "stop") == 1),
            ('--no-year-pack-roll and --year-pack-keep-min parsed', src.count("'--no-year-pack-" + "roll'") == 1 and src.count("'--year-pack-keep-" + "min'") == 1)]


def selftest_cut17():
    import tempfile as _tf
    t = _tf.mkdtemp(prefix='cut17_'); D = '20250924'; out = []
    def plant(name, faults, verdicts, steps=None, extra=''):
        dc = os.path.join(t, name + '_DC.tsv'); cl = os.path.join(t, name + '_CLOSE.log')
        with open(dc, 'w') as f:
            f.write('# DAY_COMPLETE\n# verdicts: %s\nSUMMARY\tCOVERAGE\t-\t\t\tFAIL\t%d FAULT\tFAIL\n' % (verdicts, len(faults)))
            for r in faults:
                f.write('\t'.join(r) + '\n')
            f.write('COVERAGE\tA1\tLEVELS\t\t\tproducer absent: no part on the day\t\tNOTE\n')
        dcn = os.path.join(t, name, 'DAY_COMPLETE_%s_V1.tsv' % D); os.makedirs(os.path.dirname(dcn)); shutil.copy(dc, dcn)
        st = dict(('assemble', 'by coin', 'editions', 'seal', 'seal check'), **{}) if False else {}
        st = dict((x, 0) for x in ('assemble', 'by coin', 'editions', 'seal', 'seal check')); st['day complete'] = 5; st.update(steps or {})
        with open(cl, 'w') as f:
            for x in ('assemble', 'by coin', 'editions', 'seal', 'seal check'):
                f.write('CLOSE %s %s rc %d in 0.1 s\n' % (D, x, st[x]))
            f.write('WROTE %s 3ef5ba9b77e8c9ab\nDONE in 54.7 s\nV22 SEAL FAIL\n%sCLOSE %s day complete rc %d in 55.0 s\n' % (dcn, extra, D, st['day complete']))
        return cl
    k = lambda s_: ['COVERAGE', 'A2', 'FIFTHS', s_, '', 'MISSING: setting of SETTINGS_FIFTHS_V9.tsv (ede04319e989965e) with no name in the part', '', 'FAULT']
    seven = [k(x) for x in FIFTHS_A2_KNOWN]
    okv = 'COVERAGE FAIL (7 FAULT) STAMPS PASS (0 FAULT) STREAMS PASS (0 FAULT) LOOKAHEAD PASS (0 FAULT) IDENTITY PASS (0 FAULT) FIFTHS PASS (0 FAULT) HEALTH PASS (0 FAULT) EDITION PASS (0 FAULT) CLOCK PASS (0 FAULT)'
    out.append(('24 Sep as job 12254 closed it: the 7 FIFTHS A2 rows only, every other verdict PASS: PASSED', fifths_a2_only(plant('a', seven, okv), D)[0] is True))
    out.append(('the 7 and LOOKAHEAD WAIT: PASSED', fifths_a2_only(plant('b', seven, okv.replace('LOOKAHEAD PASS', 'LOOKAHEAD WAIT')), D)[0] is True))
    out.append(('one more FAULT row (C3 A2 MISSING): FAIL', fifths_a2_only(plant('c', seven + [['COVERAGE', 'A2', 'C3', 'S01', '', 'MISSING: catalogue name not in the part', '', 'FAULT']],
                                                                                 okv.replace('COVERAGE FAIL (7', 'COVERAGE FAIL (8')), D)[0] is False))
    out.append(('a FIFTHS setting outside the 7 (F02): FAIL', fifths_a2_only(plant('d', seven[:6] + [k('F02')], okv), D)[0] is False))
    out.append(('STAMPS FAIL beside: FAIL', fifths_a2_only(plant('e', seven, okv.replace('STAMPS PASS (0', 'STAMPS FAIL (3')), D)[0] is False))
    out.append(('the seal check rc 1: FAIL', fifths_a2_only(plant('f', seven, okv, {'seal check': 1}), D)[0] is False))
    out.append(('a Traceback in the close log: FAIL', fifths_a2_only(plant('g', seven, okv, extra='Traceback (most recent call last):\n'), D)[0] is False))
    out.append(('the count disagrees (COVERAGE 9, 7 rows): FAIL', fifths_a2_only(plant('h', seven, okv.replace('COVERAGE FAIL (7', 'COVERAGE FAIL (9')), D)[0] is False))
    src_ = open(ME).read()
    out.append(('the hook: after year_l0_v2.close_ok, only when it failed, the note FIFTHS_A2_SETTINGS', src_.count("k17, why17 = fifths_a2_" + "only(") == 1
                and src_.index("k17, why17 = fifths_a2_" + "only(") > src_.index("okc, linesc, note = YL.close_" + "ok(")))
    shutil.rmtree(t, ignore_errors=True)
    return out


def selftest_cut16():
    import tempfile as _tf
    t = _tf.mkdtemp(prefix='cut16_'); out = []
    kf = os.path.join(t, 'K.tsv'); open(kf, 'w').write('# x\nA2_924b28011a4f2ba4\tPREP_LVF_A2\nC4_4d8108b192d8b741\tPREP_LVF_C4C6\n')
    bf = os.path.join(t, 'B.tsv'); open(bf, 'w').write('A2_924b28011a4f2ba4\nA2_short\n')
    df = os.path.join(t, 'D.tsv'); open(df, 'w').write('A2_924b28011a4f2ba4\nA2_924b28011a4f2ba4\n')
    ks = fill_keys_read(kf); stops = 0
    for f in (bf, df):
        try:
            fill_keys_read(f)
        except SystemExit:
            stops += 1
    out.append(('fill_keys_read: two keys read (comment and second column skipped); a malformed key and a key twice STOP', ks == ['A2_924b28011a4f2ba4', 'C4_4d8108b192d8b741'] and stops == 2))
    Y = os.path.join(t, 'Y'); os.makedirs(Y)
    m1, th1 = fill_keys_init(Y, ks); m2, th2 = fill_keys_init(Y, ks)
    out.append(('fill_keys_init: both folders made once, the second call makes none', m1 == ks and th1 == 0 and m2 == [] and th2 == 2 and all(os.path.isdir(os.path.join(Y, 'fill', k)) for k in ks)))
    src = os.path.join(t, 'pickles', 'lvfill'); D = '20250924'
    os.makedirs(os.path.join(src, ks[0])); os.makedirs(os.path.join(src, ks[1]))
    open(os.path.join(src, ks[0], D + '.pkl.gz'), 'w').write('fillA2'); open(os.path.join(src, ks[0], 'KEY.txt'), 'w').write('key')
    os.symlink(os.path.join(Y, 'fill', ks[1], '20250923.pkl.gz'), os.path.join(src, ks[1], D + '.pkl.gz'))    # a link (a window day) is not D's fill
    lk, th, ms = fill_promote(Y, src, D, ks)
    tgt = os.path.join(Y, 'fill', ks[0], D + '.pkl.gz')
    out.append(('fill_promote: A2\'s D file hard-linked (same inode), its KEY.txt copied; C4 (only a link) named MISSING', lk == [ks[0]] and th == [] and ms == [ks[1]]
                and os.path.isfile(tgt) and os.stat(tgt).st_ino == os.stat(os.path.join(src, ks[0], D + '.pkl.gz')).st_ino
                and open(os.path.join(Y, 'fill', ks[0], 'KEY.txt')).read() == 'key'))
    lk2, th2_, ms2 = fill_promote(Y, src, D, ks)
    out.append(('fill_promote again: A2 there already (never over a file), C4 still missing', lk2 == [] and th2_ == [ks[0]] and ms2 == [ks[1]]))
    src_ = open(ME).read()
    out.append(('the hooks: keys made once before the days, D\'s fill linked after its PASS row and before the pack roll, --year-fill-keys parsed',
                src_.count("mk, th = fill_keys_" + "init(Y, fks)") == 1 and src_.count("a1.year_fill_keys_l = " + "fks") == 1 and src_.count("'--year-fill-" + "keys'") == 1
                and src_.index("lk, th, ms = fill_" + "promote(Y,") > src_.index("row.update(verdict='PASS', seal_sha16") and
                src_.index("lk, th, ms = fill_" + "promote(Y,") < src_.index("pack_roll(run, shift(D, 1)")
                and src_.index("mk, th = fill_keys_" + "init(Y, fks)") < src_.index("for i, D in enumerate(days if not rc else [])")))
    shutil.rmtree(t, ignore_errors=True)
    return out


def selftest_cut15():
    class _A: pass
    a = _A(); a.year_last = '20251008'; a.year_prep_to = '20251011'; a.year_ahead = True; a.year_ahead_depth = 3
    b = _A(); b.year_last = '20251008'; b.year_prep_to = None; b.year_ahead = True; b.year_ahead_depth = 3
    c = _A(); c.year_last = '20251008'; c.year_prep_to = '20251001'; c.year_ahead = True; c.year_ahead_depth = 3
    src = open(ME).read()
    return [('prep_last: --year-prep-to past --to; none or before --to: --to', prep_last(a, '20251007') == '20251011' and prep_last(b, '20251007') == '20251008'
             and prep_last(c, '20251007') == '20251008'),
            ('ahead_plan reaches past the last day built: at 7 Oct 8, 9, 10 Oct; at 8 Oct (the last) 9, 10, 11 Oct; without it nothing past 8 Oct',
             ahead_plan('20251007', 3, prep_last(a, '20251007'), {}) == [('20251008', '20251007'), ('20251009', '20251008'), ('20251010', '20251009')]
             and [x[0] for x in ahead_plan('20251008', 3, prep_last(a, '20251008'), {'20251009': 1, '20251010': 1})] == ['20251011']
             and ahead_plan('20251008', 3, prep_last(b, '20251008'), {}) == []),
            ('keep_to keeps the raw of the prepared days past --to (8 Oct: 11 Oct; without: none)', keep_to(a, '20251008') == '20251011' and keep_to(b, '20251008') is None),
            ('the days built stop at --to (the loop is days_between(A, B)); --year-prep-to parsed', src.count("days = days_between(A, " + "B)") == 1 and src.count("'--year-prep-" + "to'") == 1),
            ('(b) FIFTHS reads the test root then the year l0b, set in the year pool only', (lambda r_: (setattr(r_, 'name', 'y1250924') or setattr(r_, 'year_env', {'DB2_L0B': '/Y/l0b'}) or fifths_roots(r_)))(_A())
             == S + '/work_DB2/drivers_y1250924/r2_l0b:/Y/l0b' and src.count("penv['FIF14_ROOTS'] = fifths_" + "roots(run)") == 1)]


def mem_reread(J, vmtext=None, pstext=None):
    """cut 28: -> (available MB, this job's own MB, budget MB) or None when a read fails"""
    import subprocess as _sp
    try:
        vt = vmtext if vmtext is not None else _sp.run(['vm_stat'], capture_output=True, text=True, timeout=20).stdout
        pt = pstext if pstext is not None else _sp.run(['ps', '-axo', 'pid=,ppid=,rss=,command='], capture_output=True, text=True, timeout=20).stdout
    except (OSError, _sp.SubprocessError):
        return None
    m = re.search(r'page size of (\d+) bytes', vt)
    if not m:
        return None
    pg = int(m.group(1)); pages = 0
    for k in ('Pages free', 'Pages inactive', 'Pages speculative', 'Pages purgeable'):
        q = re.search(r'^%s:\s+(\d+)\.' % k, vt, re.M)
        if q:
            pages += int(q.group(1))
        elif k in ('Pages free', 'Pages inactive'):
            return None
    avail = pages * pg // 1048576
    pat = re.compile(r'day_build_v\d+\.py (?:run \S+ \d{8} %s(?:\s|$)|poolrun %s(?:\s|$)|closeday %s(?:\s|$))' % (J, J, J))
    procs = {}; kids = {}
    for ln in pt.splitlines():
        f = ln.split(None, 3)
        if len(f) < 4 or not (f[0].isdigit() and f[1].isdigit() and f[2].isdigit()):
            continue
        procs[int(f[0])] = (int(f[2]), f[3]); kids.setdefault(int(f[1]), []).append(int(f[0]))
    seen = set(); todo = [p for p, (_, c) in procs.items() if pat.search(c)]
    while todo:
        p = todo.pop()
        if p in seen:
            continue
        seen.add(p); todo += kids.get(p, [])
    own = sum(procs[p][0] for p in seen if p in procs) // 1024
    return avail, own, avail + own


def selftest_cut28():
    out = []
    vt = 'Mach Virtual Memory Statistics: (page size of 16384 bytes)\nPages free:                               100000.\nPages active:                             900000.\nPages inactive:                           200000.\nPages speculative:                         50000.\nPages purgeable:                           10000.\n'
    pt = ('  101     1 2097152 python3 -B day_build_v58.py poolrun 13956 31540 14 3 x\n'
          '  102   101 1048576 python3 day_build_v58.py run A6 20260405 13956\n'
          '  103   102  524288 python3 drive_l0b_A6.py\n'
          '  201     1 4194304 python3 day_build_v58.py run A6 20260405 13957\n'
          '  301     1 8388608 python3 pct24_build.py\n'
          '  401     1  262144 python3 day_build_v58.py closeday 13956 x\n')
    r = mem_reread(13956, vt, pt)
    out.append(('available = (free+inactive+speculative+purgeable) x page: 360,000 x 16 KiB = 5,625 MB', r is not None and r[0] == 5625))
    out.append(('own = the poolrun, its member and the member\'s child, and the close: 2,048+1,024+512+256 = 3,840 MB; another job (13957) and a lab job not counted', r is not None and r[1] == 3840))
    out.append(('budget = available + own = 9,465 MB', r is not None and r[2] == 9465))
    out.append(('no job processes: own 0, budget = available (the template\'s rule at a job start)', mem_reread(99999, vt, pt) == (5625, 0, 5625)))
    out.append(('a vm_stat without its page size: None (the budget kept)', mem_reread(13956, 'Pages free: 1.', pt) is None))
    out.append(('a vm_stat without Pages inactive: None', mem_reread(13956, 'page size of 16384 bytes\nPages free:  5.\n', pt) is None))
    out.append(('job 1395 does not match 13956\'s processes', mem_reread(1395, vt, pt)[1] == 0))
    return out



HOLE48_RE = re.compile(r"^FAULT: RANGE ([0-9]+); values \S+ to \S+ outside its unit '[^']*': (\S+) to ([^;\s]+);")   # cut 48


def hole48_coin(sym):
    """cut 48: a recorder symbol as the l0b coin name: 1000BONKUSDT -> BONK, OPUSDT -> OP; any other name as it is"""
    return re.sub(r'^[0-9]+', '', sym[:-4]) if sym.endswith('USDT') and len(sym) > 4 else sym


def not_recorded48(tardis, D):
    """cut 48: {coin: set of streams} our feed did not record on D (<tardis>/NOT_RECORDED_<D>.tsv) -> (dict or None, why)"""
    p = os.path.join(tardis or '', 'NOT_RECORDED_%s.tsv' % D)
    if not tardis or not os.path.isfile(L(p)):
        return None, 'no NOT_RECORDED file %s (a Tardis day: cut 48 does not apply)' % p
    out = {}
    for l in open(L(p), errors='replace'):
        r = l.rstrip('\n').split('\t')
        if l.startswith('#') or len(r) < 2 or r[0] in ('symbol', ''):
            continue
        out.setdefault(hole48_coin(r[0]), set()).add(r[1])
    if not out:
        return None, 'the NOT_RECORDED file %s names no coin' % p
    return out, '%s (%s)' % (os.path.basename(p), ', '.join(sorted(out)))


def close_hole_v48(close_log, D, troot, tardis):
    """cut 48: the close of D passes when its only faults are HEALTH H RANGE rows whose out-of-unit values all belong to coins our feed did
    not record on D (NOT_RECORDED_<D>.tsv), every other verdict PASS -> (True or False, why, note)"""
    if not os.path.isfile(L(close_log)):
        return False, 'no close log %s' % close_log, '-'
    text = open(L(close_log), errors='replace').read()
    if re.search(r'\b(STOP|ERROR|Traceback)\b', text):
        return False, 'STOP, ERROR or Traceback in the close log', '-'
    got = dict((m.group(1), int(m.group(2))) for m in re.finditer(r'^CLOSE %s (.+?) rc (-?\d+) in ' % D, text, re.M))
    if 'day complete' not in got or any(got.get(x) != 0 for x in CLOSE_STEPS17 if x != 'day complete'):
        return False, 'a close step other than the day check is not rc 0 (%s)' % ', '.join('%s %s' % (x, got.get(x, '-')) for x in CLOSE_STEPS17), '-'
    m = re.search(r'^WROTE (\S+/DAY_COMPLETE_%s_V\d+\.tsv) ' % D, text, re.M)
    if not m or not os.path.isfile(L(m.group(1))):
        return False, 'the close log names no DAY_COMPLETE file of %s' % D, '-'
    rows = [l.rstrip('\n').split('\t') for l in open(L(m.group(1)), errors='replace')]
    vl = next((r[0] for r in rows if r and r[0].startswith('# verdicts:')), '')
    v = dict((a, (b, int(c))) for a, b, c in re.findall(r'\b([A-Z][A-Z0-9_]*) ([A-Z]+) \((\d+) FAULT\)', vl))
    if len(v) < 3:
        return False, 'no verdicts line: %s' % vl[:200], '-'
    bad = sorted(a for a, (b, c) in v.items() if a != 'HEALTH' and not (b == 'PASS' or (a == 'LOOKAHEAD' and b == 'WAIT')))
    if bad:
        return False, 'verdicts not PASS beside HEALTH: %s' % ', '.join('%s %s' % (a, v[a][0]) for a in bad), '-'
    faults = [r for r in rows if r and not r[0].startswith('#') and r[0] != 'SUMMARY' and r[-1] == 'FAULT']
    hr = [r for r in faults if len(r) >= 6 and r[:2] == ['HEALTH', 'H'] and HOLE48_RE.match(r[5])
          and r[5].split(';')[0] == 'FAULT: RANGE %s' % HOLE48_RE.match(r[5]).group(1)]
    if not faults or len(hr) != len(faults):
        return False, '%d FAULT rows, %d of them HEALTH RANGE rows alone: not HOLE rows alone' % (len(faults), len(hr)), '-'
    if v.get('HEALTH') != ('FAIL', len(faults)):
        return False, 'verdict HEALTH %s against %d HEALTH RANGE rows' % (v.get('HEALTH'), len(faults)), '-'
    nr, nwhy = not_recorded48(tardis, D)
    if nr is None:
        return False, nwhy, '-'
    import gzip as _gz, math as _m
    seen = []
    for r in hr:
        g, s_, mm = r[2], r[3], HOLE48_RE.match(r[5])
        n, lo, hi = int(mm.group(1)), mm.group(2), mm.group(3)
        try:
            lo = None if lo == 'any' else float(lo); hi = None if hi == 'any' else float(hi)
        except ValueError:
            return False, 'the bounds of %s %s are not numbers: %s to %s' % (g, s_, mm.group(2), mm.group(3)), '-'
        f = os.path.join(troot, D, '%s.tsv.gz' % g)
        if not os.path.isfile(L(f)):
            return False, 'no test day file %s' % f, '-'
        ix = None; out = []
        for l in _gz.open(L(f), 'rt', errors='replace'):
            if l.startswith('#'):
                continue
            c = l.rstrip('\n').split('\t')
            if ix is None:
                ix = dict((k, i) for i, k in enumerate(c))
                if not all(k in ix for k in ('name', 'coin', 'as_of_us', 'value')):
                    return False, '%s has no name, coin, as_of_us, value header' % f, '-'
                continue
            if len(c) <= ix['value'] or c[ix['name']] != s_ or c[ix['value']] == '':
                continue
            try:
                x = float(c[ix['value']])
            except ValueError:
                return False, 'a %s %s value not a number: %s' % (g, s_, c[ix['value']][:20]), '-'
            if not _m.isfinite(x) or (lo is not None and x < lo) or (hi is not None and x > hi):
                out.append((c[ix['coin']], c[ix['as_of_us']], c[ix['value']]))
        if len(out) != n:
            return False, '%s %s: RANGE %d but %d values outside its unit in %s' % (g, s_, n, len(out), f), '-'
        other = sorted(set(c for c, _, _ in out) - set(nr))
        if other:
            return False, '%s %s: values outside its unit on coins our feed recorded: %s' % (g, s_, ', '.join(other)), '-'
        seen += ['%s %s %s %s %s' % (g, s_, c, a_, x_) for c, a_, x_ in out]
    return True, '%d FAULT rows, all HEALTH RANGE rows of coins our feed did not record (%s): %s; every other verdict PASS; %s' % (
        len(faults), nwhy, '; '.join(seen[:12]) + (' ...' if len(seen) > 12 else ''), m.group(1)), 'HOLE_COIN'


def selftest_cut48():
    import gzip as _gz, tempfile as _tf
    t = _tf.mkdtemp(prefix='cut48_'); D = '20261028'; out = []
    fu = os.path.join(t, 'fu'); os.makedirs(fu)
    with open(os.path.join(fu, 'NOT_RECORDED_%s.tsv' % D), 'w') as f:
        f.write('symbol\tkind\tfile\n1000BONKUSDT\tderivative_ticker\theader only\n1000BONKUSDT\ttrades\theader only\nOPUSDT\ttrades\theader only\n')
    def tday(name, files):
        d = os.path.join(t, name, 'r2_l0b', D); os.makedirs(d)
        for g, vals in files.items():
            with _gz.open(os.path.join(d, '%s.tsv.gz' % g), 'wt') as f:
                f.write('# era FEED\nname\tcoin\tas_of_us\tvalue\tknown_at_us\tstale\tempty_reason\tflags\n')
                for s_, c_, a_, v_ in vals:
                    f.write('%s\t%s\t%s\t%s\t1\t0\t\t\n' % (s_, c_, a_, v_))
        return os.path.join(t, name, 'r2_l0b')
    def plant(name, faults, verdicts, steps=None, extra=''):
        dcn = os.path.join(t, name, 'DAY_COMPLETE_%s_V1.tsv' % D); os.makedirs(os.path.dirname(dcn), exist_ok=True); cl = os.path.join(t, name + '_CLOSE.log')
        with open(dcn, 'w') as f:
            f.write('# DAY_COMPLETE\n# verdicts: %s\nSUMMARY\tHEALTH\t-\t\t\tFAIL\t1 FAULT\tFAIL\n' % verdicts)
            for r in faults:
                f.write('\t'.join(r) + '\n')
        st = dict((x, 0) for x in CLOSE_STEPS17); st['day complete'] = 5; st.update(steps or {})
        with open(cl, 'w') as f:
            for x in CLOSE_STEPS17:
                if x != 'day complete':
                    f.write('CLOSE %s %s rc %d in 0.1 s\n' % (D, x, st[x]))
            f.write('WROTE %s f8cffe24a9a53f50\n%sCLOSE %s day complete rc %d in 55.0 s\n' % (dcn, extra, D, st['day complete']))
        return cl
    h = lambda n=1, g='Z3', s_='S01', w='', lo='0', hi='any': ['HEALTH', 'H', g, s_, '', "FAULT: RANGE %d%s; values -1 to 479 outside its unit 'minutes': %s to %s; rows 74880 on 52 coins" % (n, w, lo, hi),
                                                             'names: %s' % s_, 'FAULT']
    okv = lambda he=1, st='PASS': ('COVERAGE PASS (0 FAULT) STAMPS %s (0 FAULT) STREAMS PASS (0 FAULT) LOOKAHEAD PASS (0 FAULT) IDENTITY PASS (0 FAULT) '
                                   'FIFTHS PASS (0 FAULT) HEALTH %s (%d FAULT) EDITION PASS (0 FAULT) CLOCK PASS (0 FAULT)') % (st, 'FAIL' if he else 'PASS', he)
    z3 = [('S01', 'BONK', '1793145660000000', '-1.0000'), ('S01', 'BTC', '1793145660000000', '479.0000'), ('S01', 'BONK', '1793145600000000', ''),
          ('S01.clock_8h_off', 'ETH', '1793145660000000', '-5.0000'), ('S02', 'MARKET', '1793145660000000', '3.0000')]
    def c(name, faults=None, verdicts=None, files=None, tardis=fu, **kw):
        return close_hole_v48(plant(name, [h()] if faults is None else faults, okv() if verdicts is None else verdicts, **kw), D,
                              tday(name, {'Z3': z3} if files is None else files), tardis)
    r_ = c('a')
    out.append(('28 Oct: Z3 S01 BONK -1 (1000BONKUSDT not recorded): PASSED, note HOLE_COIN, the row named', r_[0] is True and r_[2] == 'HOLE_COIN' and 'Z3 S01 BONK 1793145660000000 -1.0000' in r_[1]))
    out.append(('the same value on a coin our feed recorded (SOL): FAIL', c('b', files={'Z3': z3 + [('S01', 'SOL', '1793145660000000', '-2.0000')]}, faults=[h(n=2)])[0] is False))
    out.append(('no NOT_RECORDED file (a Tardis day): FAIL as v47', c('c', tardis=os.path.join(t, 'none'))[0] is False))
    out.append(('no tardis root given: FAIL as v47', c('c2', tardis='')[0] is False))
    out.append(('two HOLE rows (Z3 S01 BONK, A1 S02 OP above its bound 10): PASSED', c('d', faults=[h(), h(g='A1', s_='S02', lo='0', hi='10')], verdicts=okv(2),
                files={'Z3': z3, 'A1': [('S02', 'OP', '1793145660000000', '11.5'), ('S02', 'BTC', '1793145660000000', '9.0')]})[0] is True))
    out.append(('RANGE 2 against one value outside: FAIL', c('e', faults=[h(n=2)])[0] is False))
    out.append(('a HEALTH row with a second fault kind (RANGE 1, FIFTHS 1): FAIL', c('f', faults=[h(w=', FIFTHS 1')])[0] is False))
    out.append(('a COVERAGE FAULT row beside: FAIL', c('g', faults=[h(), ['COVERAGE', 'A2', 'X', 'S01', '', 'MISSING', '', 'FAULT']], verdicts=okv(1).replace('COVERAGE PASS (0', 'COVERAGE FAIL (1'))[0] is False))
    out.append(('STAMPS FAIL beside: FAIL', c('h', verdicts=okv(st='FAIL'))[0] is False))
    out.append(('the seal check rc 1: FAIL', c('i', steps={'seal check': 1})[0] is False))
    out.append(('a Traceback in the close log: FAIL', c('j', extra='Traceback (most recent call last):\n')[0] is False))
    out.append(('HEALTH FAIL count not the rows (2 against 1 row): FAIL', c('k', verdicts=okv(2))[0] is False))
    out.append(('the producer test day file absent: FAIL', c('l', files={'A1': []})[0] is False))
    out.append(('the same close read as another day (27 Oct): FAIL', close_hole_v48(plant('m', [h()], okv()), '20261027', tday('m', {'Z3': z3}), fu)[0] is False))
    out.append(('a NaN value on a recorded coin is outside: FAIL', c('n', files={'Z3': z3 + [('S01', 'ETH', '1793145660000000', 'nan')]}, faults=[h(n=2)])[0] is False))
    out.append(('symbols: 1000BONKUSDT BONK, OPUSDT OP, 1000000MOGUSDT MOG, BTC BTC', [hole48_coin(x) for x in ('1000BONKUSDT', 'OPUSDT', '1000000MOGUSDT', 'BTC')] == ['BONK', 'OP', 'MOG', 'BTC']))
    src_ = open(ME).read()
    out.append(('the hook: after cut 30, only when the close still failed, before the lines are said', src_.count("k48, why48, n48 = close_hole_" + "v48(") == 1
                and src_.index("k48, why48, n48 = close_hole_" + "v48(") > src_.index("k30, why30, n30 = close_known_" + "v30(")
                and src_.index("k48, why48, n48 = close_hole_" + "v48(") < src_.index("    for x in lines + lines" + "c:\n")))
    shutil.rmtree(t, ignore_errors=True)
    return out


def selftest():
    _c46 = selftest_cut46()                                                              # v46: CUT 46 first
    print('CUT 46 no READY item of D+1: %d of %d PASS' % (sum(v for _, v in _c46), len(_c46)), flush=True)
    for w_, v_ in _c46:
        print('  %s %s' % ('PASS' if v_ else 'FAIL', w_), flush=True)
    if not all(v for _, v in _c46):
        raise SystemExit('CUT 46 UNITS FAIL')
    _c48 = selftest_cut48()                                                              # v48: CUT 48 first
    print('CUT 48 a HOLE coin never stops the close: %d of %d PASS' % (sum(v for _, v in _c48), len(_c48)), flush=True)
    for w_, v_ in _c48:
        print('  %s %s' % ('PASS' if v_ else 'FAIL', w_), flush=True)
    if not all(v for _, v in _c48):
        raise SystemExit('CUT 48 UNITS FAIL')
    _c30 = selftest_cut30()                                                              # cut 30 first
    print('CUT 30 a known fault row of the day check: %d of %d PASS' % (sum(v for _, v in _c30), len(_c30)), flush=True)
    for w_, v_ in _c30:
        print('  %s %s' % ('PASS' if v_ else 'FAIL', w_), flush=True)
    if not all(v for _, v in _c30):
        raise SystemExit('CUT 30 UNITS FAIL')
    _c28 = selftest_cut28()                                                              # cut 28 first
    print('CUT 28 the budget re-read each day: %d of %d PASS' % (sum(v for _, v in _c28), len(_c28)), flush=True)
    for w_, v_ in _c28:
        print('  %s %s' % ('PASS' if v_ else 'FAIL', w_), flush=True)
    if not all(v for _, v in _c28):
        raise SystemExit('CUT 28 UNITS FAIL')
    _c22 = selftest_cut22()                                                              # cut 22 first
    print('CUT 22 the overlap across days (and CUT 23 the order, CUT 24 the day-before readers): %d of %d PASS' % (sum(v for _, v in _c22), len(_c22)), flush=True)
    for w_, v_ in _c22:
        print('  %s %s' % ('PASS' if v_ else 'FAIL', w_), flush=True)
    if not all(v for _, v in _c22):
        raise SystemExit('CUT 22 UNITS FAIL')
    _c25 = selftest_cut25()                                                              # cut 25 first
    print('CUT 25 a metric\'s variants under its base metric (cut 21): %d of %d PASS' % (sum(v for _, v in _c25), len(_c25)), flush=True)
    for w_, v_ in _c25:
        print('  %s %s' % ('PASS' if v_ else 'FAIL', w_), flush=True)
    if not all(v for _, v in _c25):
        raise SystemExit('CUT 25 UNITS FAIL')
    _c21 = selftest_cut21()                                                              # cut 21 first
    print('CUT 21 the FIFTHS cut at the none value of a -none size: %d of %d PASS' % (sum(v for _, v in _c21), len(_c21)), flush=True)
    for w_, v_ in _c21:
        print('  %s %s' % ('PASS' if v_ else 'FAIL', w_), flush=True)
    if not all(v for _, v in _c21):
        raise SystemExit('CUT 21 UNITS FAIL')
    _c20 = selftest_cut20()                                                              # cut 20 first
    print('CUT 20 the command clears what a published day leaves: %d of %d PASS' % (sum(v for _, v in _c20), len(_c20)), flush=True)
    for w_, v_ in _c20:
        print('  %s %s' % ('PASS' if v_ else 'FAIL', w_), flush=True)
    if not all(v for _, v in _c20):
        raise SystemExit('CUT 20 UNITS FAIL')
    _c19 = selftest_cut19()                                                              # cut 19 first
    print('CUT 19 add members to a published year day: %d of %d PASS' % (sum(v for _, v in _c19), len(_c19)), flush=True)
    for w_, v_ in _c19:
        print('  %s %s' % ('PASS' if v_ else 'FAIL', w_), flush=True)
    if not all(v for _, v in _c19):
        raise SystemExit('CUT 19 UNITS FAIL')
    _c17 = selftest_cut17()                                                              # cut 17 first
    print('CUT 17 the day check\'s FIFTHS A2 false fault: %d of %d PASS' % (sum(v for _, v in _c17), len(_c17)), flush=True)
    for w_, v_ in _c17:
        print('  %s %s' % ('PASS' if v_ else 'FAIL', w_), flush=True)
    if not all(v for _, v in _c17):
        raise SystemExit('CUT 17 UNITS FAIL')
    _c16 = selftest_cut16()                                                              # cut 16
    print('CUT 16 the PREP_LVF fill window in the year: %d of %d PASS' % (sum(v for _, v in _c16), len(_c16)), flush=True)
    for w_, v_ in _c16:
        print('  %s %s' % ('PASS' if v_ else 'FAIL', w_), flush=True)
    if not all(v for _, v in _c16):
        raise SystemExit('CUT 16 UNITS FAIL')
    _c15 = selftest_cut15()                                                              # cut 15
    print('CUT 15 the next pass prepared too: %d of %d PASS' % (sum(v for _, v in _c15), len(_c15)), flush=True)
    for w_, v_ in _c15:
        print('  %s %s' % ('PASS' if v_ else 'FAIL', w_), flush=True)
    if not all(v for _, v in _c15):
        raise SystemExit('CUT 15 UNITS FAIL')
    _c14 = selftest_cut14()                                                              # cut 14 first
    print('CUT 14 the pack roll: %d of %d PASS' % (sum(v for _, v in _c14), len(_c14)), flush=True)
    for w_, v_ in _c14:
        print('  %s %s' % ('PASS' if v_ else 'FAIL', w_), flush=True)
    if not all(v for _, v in _c14):
        raise SystemExit('CUT 14 UNITS FAIL')
    _c13 = selftest_cut13()                                                              # cut 13 first
    print('CUT 13 the year packer, one raw writer, the days ahead keep their raw, the end joins, NEW COIN: %d of %d PASS' % (sum(v for _, v in _c13), len(_c13)), flush=True)
    for w_, v_ in _c13:
        print('  %s %s' % ('PASS' if v_ else 'FAIL', w_), flush=True)
    if not all(v for _, v in _c13):
        raise SystemExit('CUT 13 UNITS FAIL')
    class _W: pass
    _w0 = _W(); _w1 = _W(); _w1.year_ready_workers = 12
    _c12 = [ahead_plan('20250910', 2, '20250923', {}) == [('20250911', '20250910'), ('20250912', '20250911')],
            ahead_plan('20250911', 2, '20250923', {'20250912': 1}) == [('20250913', '20250912')],
            ahead_plan('20250922', 2, '20250923', {'20250923': 1}) == [],
            ahead_plan('20250911', 1, '20250923', {}) == [('20250912', '20250911')],
            ahead_plan('20250930', 2, '20251031', {}) == [('20251001', '20250930'), ('20251002', '20251001')],
            ready_workers(_w0) == '12' and ready_workers(_w1) == '12',
            open(ME).read().count("'--workers', ready_" + "workers(a1)") == 2]
    print('CUT 12 ahead_plan and ready_workers: %d of 7 PASS' % sum(_c12), flush=True)
    if not all(_c12):
        raise SystemExit('CUT 12 UNITS FAIL')
    _c11 = [os.path.isfile(L(T + '/l0h_trace_v4/usercustomize.py')), os.path.isfile(L(T + '/l0h_trace_v3/sitecustomize.py')),   # cut 11
            os.path.isfile(os.path.join(os.path.dirname(ME), 'year_isolation_v3.py')),
            open(ME).read().count("'PYTHONPATH': T + '/l0h_trace_v" + "4'") == 3 and open(ME).read().count("'PYTHONPATH': T + '/l0h_trace_v" + "2'") == 0]
    print('CUT 11 the trace l0h_trace_v4 and year_isolation_v3: %d of 4 PASS' % sum(_c11), flush=True)
    if not all(_c11):
        raise SystemExit('CUT 11 UNITS FAIL')
    _ok8 = []                                                                            # cut 8
    import tempfile as _tf10                                                             # cut 10
    _d10 = _tf10.mkdtemp(); _f10 = os.path.join(_d10, 'skip.txt'); open(_f10, 'w').write('# x\nCOIN_C2  # reads D-1\n')
    class _A10: pass
    _z = _A10(); _z.year_first_skip = _f10; _z.l0_home = None
    _yr = ('/t', '/r', '20250910')
    _o1, _e1, _s1 = first_day_members(_z, '20250910', {'0': ['A1', 'COIN_C2', 'C1']}, ['A1', 'COIN_C2', 'C1'], _yr)
    _o2, _e2, _s2 = first_day_members(_z, '20250911', {'0': ['A1', 'COIN_C2', 'C1']}, ['A1', 'COIN_C2', 'C1'], _yr)
    _c10 = [_o1['0'] == ['A1', 'C1'] and _e1 == ['A1', 'C1'] and _s1 == ['COIN_C2'], _o2['0'] == ['A1', 'COIN_C2', 'C1'] and _e2 == ['A1', 'COIN_C2', 'C1'] and _s2 == []]
    print('CUT 10 first_day_members: %d of 2 PASS' % sum(_c10), flush=True)
    if not all(_c10):
        raise SystemExit('CUT 10 UNITS FAIL')
    class _A9: pass
    _y = _A9(); _y.out = '/r/run/20250910'
    _c9 = [ahead_dir(_y, '20250911') == '/r/run/20250911_ahead']
    print('CUT 9 ahead_dir: %d of 1 PASS' % sum(_c9), flush=True)
    if not all(_c9):
        raise SystemExit('CUT 9 UNITS FAIL')
    class _B8: pass
    _x = _B8(); _ok8.append(year_for(_x, '/r/root_year52/volat-agent/forensics/knowledge/roster') == '/r/root_year52/volat-agent/forensics')
    _x.year_for = '/r/root_year52r/volat-agent/forensics/'; _ok8.append(year_for(_x, '/r/root_year52/volat-agent/forensics/knowledge/roster') == '/r/root_year52r/volat-agent/forensics')
    print('CUT 8 year_for: %d of 2 PASS' % sum(_ok8), flush=True)
    if not all(_ok8):
        raise SystemExit('CUT 8 UNITS FAIL')
    _ok7 = []                                                                            # cut 7
    class _A: pass
    _a = _A(); _a.year_roll = ('/t', '/r', '20250910')
    _ok7.append(probe_days(_a, '20250910') == ['20250910'])
    _ok7.append(probe_days(_a, '20250911') == ['20250910', '20250911'])
    _b = _A(); _ok7.append(probe_days(_b, '20261005') == ['20261004', '20261005'])
    print('CUT 7 probe_days: %d of 3 PASS' % sum(_ok7), flush=True)
    if not all(_ok7):
        raise SystemExit('CUT 7 UNITS FAIL')
    t = tempfile.mkdtemp(prefix='run_day_test_'); ok = []

    def plan(ms, reuse=()):
        spec = ','.join('%s:%d' % (P, 3900 + i) for i, P in enumerate(ms)); x = '|'.join(['20261005', 'r5', 'od1', spec, ','.join(reuse) or '-'])
        cmd = "DB2_EDITIONS=/v/VIEW_ab.tsv DB2_PACKS_ROOT=/p DB2_POOL_CORES=10 $PY day_build_v58.py poolrun 900000 40000 14 3 '%s' >> \"$L\" 2>&1; r=$?" % x
        txt = 'IMPORT GUARD 20261005: %d members, 0 stops\n' % len(ms) + ''.join('MEMBER PLAN 20261005 %s: %d MB (register 1)\n' % (P, 3900 + i) for i, P in enumerate(ms))
        txt += '# DB2: THE POOL: 1 days in one job, %d members; 20261005 %d members%s. PAPER F258.\nCMD %s\n' % (len(ms), len(ms), (', %d reused' % len(reuse)) if reuse else '', cmd[:1500])
        return txt, dict(cmd=cmd, xs=[x], days=['20261005'], tag='r5', budget=40000, maxpar=14, heavy=3, E=58, csha='abc', cores=10.0)
    txt, cap = plan(['A1', 'C1'])
    p = parse_plan(txt, cap)
    ok.append(('the plan of a test parsed', p['budget'] == 40000 and p['members'] == ['A1', 'C1'] and p['reuse'] == '' and p['test'] == 'od1'
               and p['tag'] == 'r5' and p['editions'] == '/v/VIEW_ab.tsv' and p['env']['DB2_PACKS_ROOT'] == '/p'))
    big = ['M%03d_LONG_NAME_OF_A_MEMBER' % i for i in range(60)]; txt, cap = plan(big)
    p = parse_plan(txt, cap)
    ok.append(('a long plan (job 10957): the CMD line cut at 1,500, the plan read whole from the capture', len(cap['cmd']) > 1500 and p['members'] == big))
    bad = []
    for why, f in (('no plan', lambda tx, c: ('no plan', c)), ('another command printed', lambda tx, c: (tx.replace('14 3', '14 4'), c)),
                   ('a MEMBER PLAN line missing', lambda tx, c: (re.sub(r'MEMBER PLAN 20261005 M007.*\n', '', tx), c)),
                   ('the summary counts another plan', lambda tx, c: (tx.replace('20261005 60 members', '20261005 61 members'), c)),
                   ('two days', lambda tx, c: (tx, dict(c, xs=c['xs'] * 2)))):
        tx, c = f(*plan(big))
        try:
            parse_plan(tx, c); bad.append(why)
        except SystemExit:
            pass
    ok.append(('a print that does not agree with its capture stops (5 cases)', not bad))
    src = t + '/volat'; os.makedirs(src + '/20261004_r8'); os.makedirs(src + '/20261005_r8'); os.makedirs(src + '/_r2roots')
    os.symlink('20261004_r8', src + '/20261004'); os.symlink('20261005_r8', src + '/20261005')
    n = link_root(t + '/root', src)
    ok.append(('a link root: every pointer resolved, nothing else', n == 2 and os.path.realpath(t + '/root/20261005') == os.path.realpath(src + '/20261005_r8')
               and not os.path.exists(t + '/root/_r2roots')))
    os.makedirs(t + '/new/20261005_x'); os.makedirs(t + '/new/20261006_x')
    n = link_root(t + '/root2', src, swap={'20261005': t + '/new/20261005_x', '20261006': t + '/new/20261006_x'})
    ok.append(('a link root with D swapped, and a day the root does not hold added', n == 3 and os.path.realpath(t + '/root2/20261005') == os.path.realpath(t + '/new/20261005_x')
               and os.path.realpath(t + '/root2/20261006') == os.path.realpath(t + '/new/20261006_x')))
    h = t + '/home'; os.makedirs(h + '/20261004_r1'); os.makedirs(h + '/20261005_r1'); os.makedirs(h + '/20261005_r2'); os.makedirs(h + '/20261005_r3.tmp')
    os.symlink('20261004_r1', h + '/20261004'); os.symlink('20261005_r2', h + '/20261005'); open(h + '/NOTE.txt', 'w').write('n')
    n, left = mirror(t + '/m1', h, '20261005', False)
    ok.append(('a mirror: the day\'s entries left out, the .tmp and other files too, pointers stay pointers', (n, left) == (2, 3)
               and sorted(os.listdir(t + '/m1')) == ['20261004', '20261004_r1'] and os.path.realpath(t + '/m1/20261004') == os.path.realpath(h + '/20261004_r1')))
    n, left = mirror(t + '/m2', h, '20261005', True)
    ok.append(('a mirror keeping the day: its pointer resolves to the final', (n, left) == (5, 0) and os.path.realpath(t + '/m2/20261005') == os.path.realpath(h + '/20261005_r2')))
    st = t + '/S.tsv'
    open(st, 'w').write('# x\nsetting\tpart\tone_row_per\tvalue\tvariants\told_names\tnote\tinput\tproducer\tmatch\tkey\targ\nS01\ta\tb\tc\t\t\t\t-\t-\t-\t-\t-\n'
                        'I33\tINPUT\tinput\tview\t\t\t\tFIRE_VIEW\t-\tROOT\t${DATA_DRIVE}/volat_l05\tFIRES_{D}.tsv\nI34\tINPUT\tinput\tw\t\t\t\tWINDOW_FROM\t-\tDAY\t20260720\t-\n')
    settings_copy(st, t + '/S2.tsv', '/x/l05view')
    a_, b_ = open(st).read().split('\n'), open(t + '/S2.tsv').read().split('\n')
    ok.append(('the settings copy: only I33\'s root changed', [i for i in range(len(a_)) if a_[i] != b_[i]] == [3] and b_[3].split('\t')[10] == '/x/l05view'
               and b_[3].split('\t')[11] == 'FIRES_{D}.tsv'))
    open(t + '/S3.tsv', 'w').write(open(st).read().replace('FIRE_VIEW', 'OTHER'))
    try:
        settings_copy(t + '/S3.tsv', t + '/S4.tsv', '/x'); ok.append(('settings without FIRE_VIEW stop', False))
    except SystemExit:
        ok.append(('settings without FIRE_VIEW stop', True))
    os.makedirs(t + '/vd/20261005/parts'); open(t + '/vd/20261005/A1.tsv.gz', 'w').write('a'); open(t + '/vd/20261005/parts/A1.manifest.tsv', 'w').write('m')
    os.chmod(t + '/vd/20261005/A1.tsv.gz', 0o444)
    nf = view_day(t + '/vd/20261005', t + '/vv/20261005_r10999')
    ok.append(('a day seen as a version folder: the same tree, the same files (hard links), the name <D>_r<n>', nf == 2
               and listing(t + '/vv/20261005_r10999') == listing(t + '/vd/20261005') and os.stat(t + '/vv/20261005_r10999/parts/A1.manifest.tsv').st_ino ==
               os.stat(t + '/vd/20261005/parts/A1.manifest.tsv').st_ino and not os.path.islink(t + '/vv/20261005_r10999/A1.tsv.gz')))
    hm = t + '/home_m'; os.makedirs(hm + '/value_audit/registers'); open(hm + '/value_audit/registers/R.tsv', 'w').write('r')
    b0 = listing(hm); open(hm + '/value_audit/registers/DAY_COMPLETE_20261005_V1.tsv', 'w').write('d')
    new, bad = move_new(hm, b0, t + '/ho')
    ok.append(('the files a run added in a home moved out, nothing else touched', new == ['value_audit/registers/DAY_COMPLETE_20261005_V1.tsv'] and not bad
               and listing(hm) == b0))

    class A(object):
        pass
    cases = [(None, ['1=A1'], (['1'], {'1': ['A1']})), (None, None, (ALL, {})), ('5,1,0.5', None, (['05', '1', '5'], {})),
             (None, ['0=IN'], (['0'], {'0': ['IN']})), ('0,1,2', ['0=IN'], (['0', '1', '2'], {'0': ['IN']})), (None, ['5=slice', '4=CP'], (['4', '5'], {'5': ['slice'], '4': ['CP']}))]
    good = True
    for ls, on, want in cases:
        a = A(); a.layers = ls; a.only = on
        good &= parse_args_layers(a) == want
    ok.append(('--layers and --only: the order of the layers, --only alone runs its layer, 0=IN is the whole layer 0 (6 cases)', good))
    ok.append(('shift', shift('20261001', -1) == '20260930'))
    ok.append(('compare verdicts', cmp_verdict('L1', 'PARTS COMPARE 1: 5 SAME, 1 SAME_ARRAYS, 0 DIFFERENT, 0 MISSING, 0 EXTRA of 6') is True
               and cmp_verdict('L1', 'PARTS COMPARE 1: 5 SAME, 0 SAME_ARRAYS, 1 DIFFERENT, 0 MISSING, 0 EXTRA of 6') is False
               and cmp_verdict('0', 'ROWS COMPARE x: 39 SAME, 0 DIFFERENT, 0 MISSING') is True and cmp_verdict('0', 'ROWS COMPARE x: 33 SAME, 6 DIFFERENT') is False
               and cmp_verdict('L1T', 'TWIN 20261005 SAME') is True and cmp_verdict('L1T', 'TWIN 20261005 DIFFERENT: x') is False))
    unit_compare(t + '/uc', ok)
    bx = []
    for ev, base, want in (({'PYTHONPATH': '/a/db2_audit_v1${PYTHONPATH:+:$PYTHONPATH}'}, {'PYTHONPATH': '/b'}, '/a/db2_audit_v1:/b'),
                           ({'PYTHONPATH': '/a/db2_audit_v1${PYTHONPATH:+:$PYTHONPATH}'}, {}, '/a/db2_audit_v1'),
                           ({'PYTHONPATH': '/a/db2_audit_v1${PYTHONPATH:+:$PYTHONPATH}'}, {'PYTHONPATH': ''}, '/a/db2_audit_v1'),
                           ({'X': '${Y}/z'}, {'Y': 'q'}, 'q/z'), ({'X': '$Y'}, {'Y': 'q'}, 'q'), ({'X': 'plain'}, {}, 'plain')):
        if list(expand_env(ev, base).values()) != [want]:
            bx.append('%r with %r' % (ev, base))
    try:
        expand_env({'X': '${Y:-d}'}, {}); bx.append('${Y:-d} did not stop')
    except SystemExit:
        pass
    ok.append(('edition 6 (E): expand_env as bash: ${X:+WORD} set, unset and empty, ${X}, $X, plain; another form STOPS (7 cases)', not bx))
    try:                                                                                 # edition 4: an exception is a FAIL line of its own
        flow_test(t + '/flow', ok)
    except Exception as e:
        ok.append(('the flow units ran to their end (an exception stopped them: %s: %s)' % (type(e).__name__, str(e)[:300]), False))
    try:                                                                                 # edition 20: the C13.day folder
        cf = t + '/c13_prov'; os.makedirs(cf)
        u1 = c13_folder('') == S + '/work_L05/roots/C13D_v1' and c13_folder('n') == S + '/work_L05/roots/C13D_v1'
        u2 = c13_folder(cf + ' (C13.day of 20261011 made by l05_inputs_day_v1)') == cf
        try:
            c13_folder(t + '/no_such_folder (x)'); u3 = False
        except SystemExit:
            u3 = True
        ok.append(('edition 20: the C13.day roots in the folder the recipe\'s C13_day_key note names (a provisional day\'s own), else the shared '
                   'one; a named path that is no folder STOPS (4 cases)', u1 and u2 and u3))
    except Exception as e:
        ok.append(('edition 20 units (an exception: %s: %s)' % (type(e).__name__, str(e)[:200]), False))
    for name, gd in ok:
        print('%s %s' % ('PASS' if gd else 'FAIL', name))
    n = sum(1 for _, gd in ok if gd)
    print('SELFTEST %s %d of %d (planted in %s)' % ('PASS' if n == len(ok) else 'FAIL', n, len(ok), t))
    return 0 if n == len(ok) else 1


ADDON_DAY = os.environ.get('ADDON_DAY_PATH', os.environ['L0_FX'] + '/team/BED/seats/EDGE1/proposals/addon/addon_day_v1.py')
ADDON_DAY_SHA16 = 'a2d97cfe0fe183a3'                                     # CUT 32: the reviewed edition of the add-on pass (edit 32, 20 Oct: a day joined ahead and skipped keeps its temp, EDGE2 + LAB4 PASS; was 0c482a88, edit 31)


def addon_main(rest):
    """CUT 32: load addon_day_v1 by its pinned path and sha16 and run its main(rest); rc 2 when the file is another one"""
    import hashlib as _h, importlib.util as _iu
    try:
        b = open(ADDON_DAY, 'rb').read()
    except OSError as e:
        print('STOP CUT 32: %s: %s' % (ADDON_DAY, e), flush=True); return 2
    got = _h.sha256(b).hexdigest()[:16]
    if got != ADDON_DAY_SHA16:
        print('STOP CUT 32: %s is %s, not the pinned add-on pass %s' % (ADDON_DAY, got, ADDON_DAY_SHA16), flush=True); return 2
    d = os.path.dirname(ADDON_DAY)
    for p in (d, os.path.join(d, 'readers')):
        if p not in sys.path:
            sys.path.insert(0, p)
    sp = _iu.spec_from_file_location('addon_day_v1', ADDON_DAY); m = _iu.module_from_spec(sp); sys.modules['addon_day_v1'] = m
    sp.loader.exec_module(m)
    return m.main(rest)


def selftest_cut32():
    """CUT 32 units: a wrong sha16 STOPS with rc 2 before anything; the right file is loaded and its main gets the rest of the line"""
    import tempfile, hashlib as _h
    global ADDON_DAY, ADDON_DAY_SHA16
    keep = (ADDON_DAY, ADDON_DAY_SHA16); ok = 0
    t = tempfile.mkdtemp(prefix='cut32_')
    p = os.path.join(t, 'addon_day_v1.py')
    open(p, 'w').write('import sys\ndef main(a):\n    print("CUT32 GOT", a)\n    return 7 if a == ["--from", "x"] else 1\n')
    ADDON_DAY = p; ADDON_DAY_SHA16 = '0' * 16
    ok += addon_main(['--from', 'x']) == 2
    ADDON_DAY_SHA16 = _h.sha256(open(p, 'rb').read()).hexdigest()[:16]
    ok += addon_main(['--from', 'x']) == 7
    ADDON_DAY, ADDON_DAY_SHA16 = keep
    print('CUT 32 units %d of 2' % ok, flush=True)
    return ok == 2


if __name__ == '__main__':
    if sys.argv[1:2] == ['--selftest']:
        sys.exit(0 if (selftest_cut32() and selftest() == 0) else 1)
    if sys.argv[1:2] == ['compare']:
        sys.exit(compare_main(sys.argv[2:]))
    if sys.argv[1:2] == ['--addon']:                                    # CUT 32: the add-on pass (addon_day_v1, pinned)
        sys.exit(addon_main(sys.argv[2:]))
    sys.exit(dispatch(cli(sys.argv[1:])))
