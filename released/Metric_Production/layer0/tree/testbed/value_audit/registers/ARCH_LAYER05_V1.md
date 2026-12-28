# ARCH_LAYER05_V1: layer 0.5, the fire layer (design only, edition 1)

L05 for the JUDGE, 8 Oct 2026, PAPER F258. A design: no code, no job. Its steps 2 and 3 (the speed plan, the code and its tests) follow it.

## 0. The owner's words (8 Oct, through BED, verbatim)
- 12:4xZ: "recompute everything at each fire second then making sure we get the last value 1-5 seconds prior the fire, like we will do it live once the live layer works as intended".
- 12:5xZ: "first we do the whole backtest from July 20 to today and then we decide which ones to keep live".
- 13:1xZ: "We keep the whole day + each fire all producers + the trajectory build up ... when the move starts".
- 13:1xZ: "include a new fire layer after layer 0, named layer 0.5 ... takes the fires and the producers from layer 0 and does what we need per fire. This way we do not change anything on layer 0. We keep it as it is and we keep the days built as they are. Then layer 0.5 adds everything we need per fire"; "that is what is fed to layer 1".
- 13:2xZ: "stop layers 1-5 ... we need to build layer 0.5 first".

## 1. In short
- Layer 0 stays as it is: no producer, part or built day of layer 0 changes; its sealed days are layer 0.5's inputs.
- Layer 0.5 is one sealed folder a day. For every fire of the day it holds:
  (1) every producer of layer 0 that reads the market up to the fire, computed by its own function at the fire's cut moment e = t - d (the data 1 to 5 s before the fire, the same moment the live layer will have);
  (2) MOVE, the move and its build-up from the run's start to the fire (BED's DESIGN_MOVE_V2 1d7efe12171567b0).
- The rows are layer 0's rows (the same 8 columns), each carrying the fire's fid. Layer 1's reading at the fire reads layer 0.5; its reading at the minute ('|MINUTE_off') stays on layer 0.
- Nothing is recomputed downstream: the layers above and the test bed only read and filter.

## 2. The home and the form
- ${DATA_DRIVE}/volat_l05/<D>: a pointer to the sealed version <D>_r<n>, exactly as volat_l0b/<D> (UI_DATA_INTERFACE_V2 sections 1 to 4). A sealed folder never changes; a new build is a new r<n>.
- Inside <D>_r<n>:
  - FIRES_<D>.tsv: one row per fire: fid, coin, t_us, kind (CUSUM, W30, W40), side (SIDE S01), e_us (the cut), d_ms, status (BUILT, OFF_ROSTER).
  - <P>.tsv.gz, one per producer carried: every fire's rows; the banner '# era TARDIS; l05 builder <sha16>; producer <P> <edition> <sha16>; day <D>; cut <d_ms> ms', then layer 0's header line.
  - MOVE.tsv.gz: MOVE's 36 settings and its path (S40 to S44) for every fire.
  - by_coin/<COIN>.tsv.gz, by_coin/MARKET.tsv.gz, by_coin/BTC.tsv.gz: the same rows split by who (layer 1's scopes C, M, B), as layer 0's by_coin.
  - parts/<P>.manifest.tsv (edition and sha16, path (section 5), d, rows, fires, names, file and text sha16, seconds, cores, peak MB, UTC) and parts/<P>.inputs.tsv (every layer 0 part and pack read, with its sha16 and its day's SEAL sha16).
  - MANIFEST_<D>.tsv, HEALTH_<D>.tsv (section 9), SEAL_<D>.tsv (every file, size, sha16; the builder's sha16; sealed UTC). Read only once sealed.
- THE ROW (layer 0's 8 columns): name, coin, as_of_us, value, known_at_us, stale, empty_reason, flags.
  - name: exactly the name of layer 0's part (its manifest name_list), every variant beside ('_off' names); no new names except MOVE's.
  - coin: the fire's coin, MARKET or BTC (the three scopes layer 1 reads; choice C4).
  - as_of_us = e (the moment the value describes: the window ends at e).
  - known_at_us: the producer's own (at or before e, by the cut).
  - stale, empty_reason: the producer's own; a name the producer cannot give at e: empty, reason NOT_AT_FIRE (listed in its manifest).
  - flags: 'fid=<fid>' first, then the producer's own flags.
- One fire, one producer, one name, one who: one row. Rows sorted by (fid's t, fid, name, coin).

## 3. The fires (which, and why)
- THE FIRES ARE LAYER 1'S: the rows of the day's final volat_l0b/<D>/Y3.tsv.gz that carry fid=<fid>, one fire per fid, t = its earliest as_of (SETTINGS_L1_V4 row I23; kinds by the fid's end, I24 to I26). Why: layer 0.5 is what layer 1 reads at each fire, so its fires must be layer 1's to the fid; a second list would let the two disagree.
- THE CHECK before a day is built: Y3's fids = SIDE S01's fids = the day's RULED count (registers/RULED_FIRES_V<newest>.tsv: the engine's CUSUM, CUSUM_W30 and CUSUM_W40 exhaustion fires, no bad row, no repeated fid). 4 Aug: Y3 178 = SIDE S01 178 = RULED 178. A day where they differ STOPS before any member (named; no partial day).
- Engine fires to 24 Sep; from 25 Sep the REPLAYED fires (REPLAY's switch, SWITCH_INSTALL_PLAN_V2): layer 0's Y3 then carries them; nothing in layer 0.5 changes.
- A fire on a coin with no layer 0 rows that day (off the build's coins, ROSTER_PHASE1_V1): listed in FIRES_<D>.tsv as OFF_ROSTER, no rows (as layer 1's OFF_ROSTER).
- Not every row of the engine's file is a fire here: IGNITION rows and other modes are not (the same rule as RULED: 4 Aug's file holds 2,274 rows, 178 fires).

## 4. THE CUT (one rule for history and live)
- At a fire t, every value is computed at the moment e = t - d: the producer's own window ends at e; its readers take only the rows received at or before e (the readers' cut by arrival, ARCH_LIVE_LAYER_V3 section 4: the same rule as the live layer); its built inputs only rows with as_of and known_at at or before e.
- So a value counts at the fire only when its known_at plus d is at or before t: never a row the live layer could not have had at the fire.
- d is the live delay: the journal written every 1 s, the proof and flush after it, the read (ARCH_LIVE_LAYER_V3 sections 4 and 10.5). MEASURED by LIVE4 from the live timings, one number per stream (asked: 'FOR LIVE4').
- Edition 1: ONE d for every producer of a day = the largest stream d measured; until LIVE4's numbers land, d = 1 s for every stream (BED's O9 A, provisional, flagged in each manifest as d_source PROVISIONAL). Why one d: every input of a producer is then cut at the same e, and a producer built on another reads the other's value at that same e (choice C2).
- A new d is a new version of the day (a new r<n> by the one command), never a patch.
- The fire's own identity (fid, t, kind, the side the engine took) is known at t by definition (the engine stream: d = 0): SIDE S01 is carried as layer 0 has it.
- Stamps: as_of = e; known_at at or before e; no row of layer 0.5 has known_at after e. Checked on every row before the seal (NO LOOK-AHEAD, section 9).

## 5. The producers: which, in what order, by which path
- THE SET: the 61 producers that write a part into each layer 0 day (PRODUCER_EDITIONS.tsv, the newest row of each, status IN: 34 basic, 27 above); each at its edition in force, loaded by code/edition_loader_v1.py and its sha16 pinned in the part's manifest. The 17 prep steps (20 prep rows less the 3 OUT) run only inside a carried producer that needs them, at the same e.
- CARRIED (52): every producer whose value is a reading of the market up to the fire: the 34 basic (A1 A2 A4 A5 A6 A7 B1 B2 B3 C1 to C13 D1 to D5 E1 E2 E3 NAUTILUS Z1 Z2 Z3) and 18 above (BOOKLEAN COIN_C1 COIN_C1B COIN_C2 COIN_C3 COIN_C5 COIN_C10 LEVELS SHAPE_BURST SHAPE_PCTL24H SHAPE_SLOPE SHAPE_TENURE SHAPE_TURN SIDE STREAM_HEALTH WORDS Y2 Y3).
- NOT CARRIED (9), read from layer 0 as today, named in MANIFEST_<D>.tsv with the reason (choice C3): after the fire by definition: TRUTH_PATH TRUTH_GRADE TRUTH_NET TRUTH_TRAIL TRUTH_MINUTE (the grades of what came after), TRUTH_COPIES (its copies are the COIN_C* rows, which layer 0.5 recomputes at e), Y1 (grades after the fire); fixed for the whole day: FIFTHS (the cuts of the days before D, as_of D 00:00), HEALTH (the day's check, as_of 23:59). WORDS' hindsight names (BESTPLAN, EXIT, PATH-BTC, SEQUENCE, SHAPE families: known at the fire plus 240 minutes) are written empty, NOT_AT_FIRE.
- THE ORDER: inputs before their readers. The builder reads each producer's inputs from its PRODUCER_EDITIONS row ('needs') and from the inputs its own day() and at() take (a1=, a4=, e1=, e2=, c1=, inputs=, the C13 and C7 parts...), and sorts them (ties in layer 0's admission order ORDER_20260722_V1); never a list typed by hand.
- INPUTS BETWEEN PRODUCERS (one computation per quantity, STEP2_BUILD_SKILL_V3 rule 5): a producer built on another is handed the other's rows, never recomputes it: the input's layer 0 day rows of the days it reads (from the sealed parts of D, D-1 ...), cut at e (rows after e left out), plus the input's own layer 0.5 row of that fire at e. So a reader at e sees its input's value at e, not its last minute.
- THE PATHS (which one per producer: the speed plan, step 2, measured on 4 Aug):
  - AT: the edition's own at(e) once per fire. Its '<setting>.fire_second_off' value is written under the setting's name (the window ending at e); its fire-second settings as they are. Only where at(e) gives every name at e and is cheap.
  - PASS (the FIRE PASS): one walk through the day per producer: the edition's own value function (the one day() and at() call, STEP2 rule 2: a setting's value at any moment P) at every fire's e of the day in one call, the inputs read once; the rows assembled as at() assembles them. A small module per producer (l05_<P>_v1.py) that imports the edition in force unchanged and holds no rule line of its own; its test: equal to at(e) on sampled fires, and to layer 0's row where e is a minute end.
  - STEP: a producer whose value is a chain on its clock (A6's ladders minute by minute, NAUTILUS's candles, A2, D2, C6, STREAM_HEALTH's kept state ...): the chain as the edition leaves it at its last step at or before e, then one part step from that step to e. A part step is a rule the card does not hold yet: it is the card's own step rule on the shorter interval, written as a new card rule by the producer's lane, one producer at a time (choice C5); until then the producer is carried with its last full step and NOT_AT_FIRE on its names, its age in the manifest.
  - COPY: SIDE S01 (the engine's side at t, d = 0): layer 0's row with as_of t, carried as it is.

## 6. MOVE, the move and its build-up (BED's design, built here)
- The design: work_BED/DESIGN_MOVE_V2.md 1d7efe12171567b0 (V1 e073b5cef47e89aa kept): per fire 36 numbers (the run S01 to S11, the split S12 to S21, the liquidation seconds S22 to S31, the orders and leverage S32 to S36) and the run's path from its start to the cut (S40 to S44 on the trigger's own grid).
- It reads only layer 0's sealed rows of D and D-1 (SIDE; C1 S01; A1 S01, S02; B1 S09, S01, S02, S10, S11; E2 S02) and the engine row of the fire (the fire-list reader), each cut at e as in section 4 (its 5 s steps: the last step closed at or before e; the gap flagged TAIL_S).
- Its code (choice C6): prod_MOVE_v1.py, a producer with day(D, inputs) and at(e, coin, fid) that imports BED's rule functions unchanged (work_BED/bed_step1_v5.py b5e6abc47f1d88ac: one computation of each quantity) and adds only the cut, the stamps and the rows; its card CARD_MOVE_V1 and settings from BED's design. BED's T3 (MOVE against bed_step1_v5 on 4 Aug, fire by fire) is the proof.
- In layer 0.5 MOVE is one member like the others; it needs no producer of layer 0.5, so it can be built and tested first.

## 7. How layer 1 reads layer 0.5 (the contract; layer 1's change is LAYERS' work after this)
- The fire list stays layer 1's own (volat_l0b/<D>/Y3.tsv.gz, I23); FIRES_<D>.tsv of layer 0.5 names the same fids (checked at the gate).
- Layer 1's reading AT THE FIRE (its setting L1.S04 AT = FIRE) takes, for each fire, the fire's own rows from volat_l05/<D>/by_coin/<COIN>.tsv.gz (scope C), MARKET.tsv.gz (M) and BTC.tsv.gz (B): every row there carries fid=<fid>, so layer 1's rule 4 ('plain or carrying f's own fid=') reads exactly one row per name and who. Each file is checked against layer 0.5's SEAL_<D>.tsv, as layer 1 checks layer 0's today.
- Layer 1's reading AT THE MINUTE ('|MINUTE_off', L1.S04 AT = MINUTE) stays on volat_l0b/<D> as it is.
- The producers not carried (section 5) stay read from layer 0 (TRUTH_*, Y1, FIFTHS and HEALTH are not axes of layer 1 already: rows I06 to I11).
- MOVE's names are new axes (S01 to S36: a new producer is new axes with no code change, ARCH_REDESIGN_L1_V4 line 71); its path S40 to S44 is one NOT_AXIS row (match NAME_PART, key MOVE.S4).
- What layer 1 needs (FOR LAYERS): a second root for the FIRE view (volat_l05); whether that is a settings row or a code change is LAYERS' to say (ARCH_REDESIGN_L1_V4 line 73 lists 'a new kind of fire list' and 'a new row form' as code; this is neither: the same row form, the same fid flag, another root).

## 8. The one command (one day, a range), in the day build's form
- work_L05/code/l05_day_v1.py (to be written in step 3):
  - 'gate <D>': the fires checked (section 3); volat_l0b/<D> and <D-1> FINAL, sealed, each part read against its SEAL; the raw packs of D-1 and D present (packs_l0b, KEEP_LIST_V2: 20 Jul to today, every stream); the editions in force read once and pinned (sha16); d read from its register (registers/L05_DELAYS_V<n>.tsv, LIVE4's numbers; until then the provisional row); WDBLACK free over 300 GB.
  - 'day <D> --tag r<n>': the gate, then the members in order (a pool of worker processes, each member one process, inputs before readers, MOVE beside), then the close: by_coin split, manifests, HEALTH_<D>.tsv, SEAL_<D>.tsv, read only, then the pointer volat_l05/<D> (an unsealed folder is never pointed to).
  - 'range <D1> <D2> --tag r<n>': the days one after another, each needing the day before sealed in layer 0; a day that stops stops the range (named); it resumes at the first member that did not finish (D61), never from the beginning; a whole day again only by this command (DAY_BUILD_PROCESS_V12 rule H).
- Every run is a runner job (ids from tools/job_alloc.py; the job form of RUNNER_JOB_SKILL_V2; every tool's sha16 pinned and checked; MEM_MB from the measured peak plus 10 percent; CORES honest; no git, rm, rmdir, sudo or dd).

## 9. The tests (the smallest first) and the day's health
- T1, per producer, planted, before any real day (each in a runner job; STEP3 form):
  - MINUTE: a fire whose e sits exactly on a minute end gives layer 0's minute row for every name (value, known_at, stale, reason; flags with fid= in front).
  - THE CUT: planted raw rows received after e (and up to t) are never read: removing them changes no byte; a row received at e is read.
  - BYTES: two runs, the same bytes (gzip written with mtime 0).
  - PASS = AT: where a producer has both, its PASS rows equal its own at(e) on sampled fires.
  - STEP: where a part step exists, the part step at e equals the full step when e is the step's end.
  - INPUTS: a reader handed its input's rows gives the same rows as when it computes the input itself (where it can).
- T2: one coin for one hour of 4 Aug, then 4 Aug whole (178 fires): HEALTH all PASS; the MINUTE agreement on every fire whose e is a minute end; seconds, cores and peak per member.
- T3: 20 Jul to 24 Sep in order, then 25 Sep on as layer 0 lands (each day after its layer 0 final is sealed).
- HEALTH_<D>.tsv before the seal (any FAIL: no seal, no pointer):
  - FIRES: FIRES_<D> = Y3's fids = SIDE S01's = RULED's count.
  - COMPLETE: every fire x carried producer x name x who has one row (the names from layer 0's manifest of D).
  - NO LOOK-AHEAD: every row's known_at at or before its as_of = e = t - d (SIDE's copy: at t); no input row read with as_of or known_at after e.
  - STAMPS: 8 fields, whole numbers, stale 0 or 1, a value empty if and only if a reason, fid= first in flags.
  - INPUT SEALS: every layer 0 part and pack read is the one its SEAL names (sha16).
  - MINUTE AGREEMENT: fires whose e is a minute end equal layer 0's rows.
  - COPIES: by_coin = the producers' files, row for row.

## 10. Cost and size (from the speed plan, step 2)
- Measured so far (LAYERS' job 9955, 4 Aug, each producer's own at(e), seconds a call, cold then warm): A6 258 / 238, 258; A7 102 / 101, 95; COIN_C1B 110 / 107, 109; COIN_C3 55 / 54, 55; C6 59 / 47, 47; COIN_C1 41 / 40, 42; D4 29 / 29, 43; D3 25 / 27, 25; C8 23 / 22, 23; C2 45 / 20, 20; D2 18 / 19, 17; C10 11 / 17, 33; C9 6.3 / 3.6, 3.1; C12 0.3 / 2.5, 1.4; Z2 1.7 / 0.02, 0.02; C11 0.08 / 0.25, 0.23. At(e) once per fire would cost A6 alone about 44,000 s a day: hence the FIRE PASS.
- Step 2 gives, per producer: its path, its seconds and cores on 4 Aug, and the size a day (for DSK) before any range.

## 11. The choices (each to the owner through the JUDGE, one at a time; L05's recommendation first)
- C1 THE FIRES. A: layer 1's list (Y3's fids, checked against RULED). B: every engine fire row of the day's raw file.
- C2 THE DELAY. A: one d for every producer of a day (the largest stream's; 1 s until LIVE4 measures). B: a d per stream (each producer cut at its own e; its inputs then computed at that e too).
- C3 NOT AT THE FIRE. A: the 9 (5 TRUTH grades, TRUTH_COPIES, Y1, FIFTHS, HEALTH) stay on layer 0, named. B: carried as empty rows, NOT_AT_FIRE.
- C4 THE SCOPES. A: the fire's coin, MARKET and BTC (layer 1's three). B: every roster coin at every fire (about 13 times the rows).
- C5 THE CHAINS (A6, NAUTILUS ...). A: a part step to e by the card's own step rule, a new card rule per producer by its lane. B: the last full step with its age, flagged NOT_AT_FIRE.
- C6 MOVE'S CODE. A: prod_MOVE_v1 imports BED's rules unchanged, L05 adds the cut, stamps and rows, BED proves it. B: BED writes it.

## 12. Gaps (said plainly)
- d per stream is not measured yet (LIVE4).
- 23 producers have no fire-second read in their at(e) today (BED 12:46:07Z: A6 A7 C2 C6 C8 C9 C10 C11 C12 COIN_C1 COIN_C1B COIN_C3 D2 D3 D4 D5 Z2 WORDS and the 5 SHAPE). For each, step 2 says whether its own value function takes any moment (then the PASS gives e by the same function, no new rule) or whether it is a chain that needs a part step (C5).
- D5's at(e) raised an error in 9955's call form ('str' object has no attribute 'get'): its own call form to be read in step 2.
- Layer 1's reading of a second root (section 7): LAYERS.
- The prep steps' own cut: each prep step a carried producer runs inside is cut at the same e (step 2 lists them per producer).

## 13. Files
- This file: registers/ARCH_LAYER05_V1.md (sha16 in hb/L05.txt). Work folder: ${DATA_DRIVE}/judge_scratch/work_L05/ (docs, code, jobs).
- Read for it: _common_part.txt (RELAUNCH_20261007), HANDOVER_20261008_JUDGE4_V1, hb/BED.txt 12:30Z to 13:26Z, DESIGN_MOVE_V1 e073b5cef47e89aa and V2 1d7efe12171567b0, VERDICT_20260804.tsv 64827c2d68cc7f32, VERDICT_7D.tsv ad34824b68a03c74, work_LAYERS/g13r (9955), STEP2_BUILD_SKILL_V3, PRODUCER_EDITIONS.tsv, DAY_BUILD_PROCESS_V12 c47f668310e94d67, ARCH_LIVE_LAYER_V3 sections 4 and 10, ARCH_REDESIGN_L1_V4, SETTINGS_L1_V4.
- The sha16 of what it was read against (8 Oct 13:4xZ): _common_part.txt 3362bf72bf3a8411; HANDOVER_20261008_JUDGE4_V1.md 71062b63975cddbe; DESIGN_MOVE_V2.md 1d7efe12171567b0; bed_step1_v5.py b5e6abc47f1d88ac; VERDICT_20260804.tsv 64827c2d68cc7f32; VERDICT_7D.tsv ad34824b68a03c74; STEP2_BUILD_SKILL_V3.md 9db6da973e88fd52; PRODUCER_EDITIONS.tsv 18abb55a19a9a57a (81 rows in force at 13:30:19Z); DAY_BUILD_PROCESS_V12.md c47f668310e94d67; ARCH_LIVE_LAYER_V3.md 6e1181aeeaf89e00; ARCH_REDESIGN_L1_V4.md 4ef201e74d87d124; SETTINGS_L1_V4.tsv f5565d2293a58682; RULED_FIRES_V3.tsv 58c2bde8d2e8fd5d.
