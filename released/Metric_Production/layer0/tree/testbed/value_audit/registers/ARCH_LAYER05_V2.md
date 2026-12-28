# ARCH_LAYER05_V2: layer 0.5, the fire layer: inputs, outputs, implementation, tests (edition 2)

L05 for the JUDGE, 8 Oct 2026, PAPER F258. Edition 2 = edition 1 (registers/ARCH_LAYER05_V1.md 7cc1e3d89b597186, kept) laid out as the owner asked (13:4xZ: "Everything has to be described from inputs, to outputs, to implementation, to tests"), with the JUDGE's rulings of 14:02:54Z and 14:05:59Z (BED's review R1 to R7 and N1 to N4 agreed; choices C1 A, C2 as R2, C3 A, C4 A, C5 as R4, C6 A) and the speed plan (SPEED_PLAN_L05_V1 8b5eb3614c2f0d83). The owner's words it serves are in edition 1, section 0.

## 0. One page for the owner
- WHAT IT IS: a new layer between the day's basic numbers (layer 0) and the analysis layers. For every trigger of the day it recomputes every number as it stood one second before the trigger, the way the live system will see it. Layer 0 and its built days are not touched.
- WHAT GOES IN: the day's basic numbers as already built and sealed; the market recordings of that day and of the days before that each number needs; the list of the day's triggers (the engine's to 24 Sep, the replayed ones from 25 Sep); how late each live stream arrives.
- WHAT COMES OUT: one sealed folder per day. For each trigger: every number at that second for the trigger's coin, the market and Bitcoin; and the move's own story (where the run started, how much of it was the market, how much happened in the liquidation seconds, the buying and selling pressure, and its path point by point).
- HOW IT IS BUILT: one command, for one day or for the whole range. Each number is made by its own producer's code, unchanged, at each trigger's second. Days do not depend on each other, so several days are built at once.
- HOW IT IS PROVED: (1) a trigger exactly on a minute gives the minute numbers layer 0 already holds; (2) nothing received after the trigger second can change a number (tested by removing it); (3) the same input gives the same bytes; (4) every day, a few triggers are recomputed the slow, plain way and must give exactly the same numbers as the fast way.
- WHAT IS LEFT IN LAYER 0: the grades of what happened after the trigger and the day's own checks (they are not readings at the trigger). Seven producers whose own rule is "the last full minute" give that minute with its age until you decide a rule for part of a minute.
- TIME AND DISK: the target is about 54 core minutes a day, so the 80 days take about 6 hours on 12 cores once layer 0 is finished; about 30 MB a day, 2 to 3 GB for the range. Both measured on 4 Aug before the range starts.

## A. INPUTS
Every input, where it is, what it is, the days it reaches (D = the day built; a producer's own window, never D+1), who makes it, how it is checked, and its cut (what of it a value at the trigger may use). The cut everywhere: at a trigger t, e = t - d_fast (section C3); a row counts only when its as_of and its known_at (or for raw rows its arrival) are at or before e; a slow stream's row counts only when its known_at plus its own d is at or before t.
| # | input | path | what | days reached | made by | check | cut |
|---|---|---|---|---|---|---|---|
| A1 | layer 0's sealed day D | ${DATA_DRIVE}/volat_l0b/<D> (pointer to <D>_r<n>) | the 61 parts, by_coin, parts/<P>.manifest.tsv (each name list), SEAL_<D>.tsv | D | DAYS (the chain, the one command of layer 0) | each part read against SEAL_<D>.tsv (sha16); the pointer's folder sealed | rows used (COPY_MINUTE, COPY_FIRE, the inputs between producers) only with as_of and known_at at or before e |
| A2 | layer 0's window days | volat_l0b/<D-k> | the parts a producer reads as its input: E2 D-14..D (A6, COIN_C1B), C13 D-1..D (C8 C9 C10 C11 COIN_C1 COIN_C3), D2 and D3 D-1..D (D5), C1 D (C2), C7 D (C6), COIN_C1 D (COIN_C1B, COIN_C3) | as listed | DAYS | SEAL of each day | as A1 |
| A3 | the fires | volat_l0b/<D>/Y3.tsv.gz (rows with fid=), SIDE.tsv.gz S01, registers/RULED_FIRES_V<newest>.tsv | one fire per fid at its earliest as_of t; its coin, its side (SIDE S01), its kind by the fid's end | D | layer 0 (Y3, SIDE), the JUDGE (RULED) | Y3's fids = SIDE S01's fids = the RULED count (4 Aug 178 = 178 = 178), else the day stops before any member | the fire's identity is known at t (d = 0) |
| A4 | the fire's engine or replay row | prod_reader_fire_list_v1 packs: packs_l0b/fire_list_v1/engine/<D>_<key>.npz (to 24 Sep); the REPLAYED list from 25 Sep (REPLAY's switch, root_phase1r) | the trigger's own numbers: last_move_pct, sigma_gate, h_gate (MOVE S01 to S03; R7) | D | REPLAY (made ahead), the fire-list reader | the reader's own key and the pack marker | the fire's own row at t |
| A5 | the raw packs, per stream | ${DATA_DRIVE}/judge_scratch/packs_l0b/<stream>/<coin or symbol>/<D>.npz (streams: trades_v1, reader_v6 and reader_v7 (liquidations), book_ticker_v2, quotes_v2, book_snapshot_25_v1, derivative_ticker_v2, hl_derivative_ticker_v1, news_v1, fire_list_v1) | the recordings each producer reads through its own reader | by producer, read from 4 Aug's parts/<P>.inputs.tsv markers: liquidations D-3..D; trades D-2..D; book ticker and quotes D-2..D; book snapshot D-2..D; derivative ticker D-2..D; Hyperliquid derivative D-2..D, but D-23..D for E1 and Z3; A6 every stream D-15..D; news D-7..D (Z1) | BLD's pack jobs (KEEP_LIST_V2: 20 Jul to today, every stream) | packs_l0b/DONE/<stream>_<D> markers (sha16); the reader's own freshness rule; a pack never written by layer 0.5 (the memo refuses a build: the member stops, PackMissing) | the readers' rows received at or before e (arrival), the producers' own rule (STEP2 rule 4) |
| A5 gap | packs before 5 Jul | packs_l0b (removed 8 Oct morning, DSK's PRE0705 plan) | Hyperliquid derivative D-23 for E1 and Z3 on 20 to 27 Jul reaches 27 Jun to 4 Jul; derivative_ticker_v2 likewise for any longer window | 27 Jun to 4 Jul | the JUDGE files the makers from the Tardis archive on the Expansion | the gate lists every missing pack by day and stream before any member | as A5 |
| A6 | LEVELS' fills and A1 seconds | ${DATA_DRIVE}/judge_scratch/work_LV5/fill, work_LV4/cache_a1 | what LEVELS reads besides its parts | D-1 and D (20 Jul's D-1 is a fill day, 6 to 19 Jul, not a layer 0 day) | the chain, one day ahead | the keys LEVELS checks itself | LEVELS' own at(e) |
| A7 | WORDS' keeps | work_WRD7/keeps_chain (C1btc D-28..D+1, A1mkt D-15..D+1, C4btc and Y3 D-14..D-1, FS and TP D-21..D-1) | WORDS' history tables | up to D only at a trigger: the D+1 keeps feed WORDS' hindsight families, which are not readings at the trigger | the chain (PREP_WORDS_KEEPS) | their own table keys | the WORDS member edition (N2) reads up to e |
| A8 | the editions in force | registers/PRODUCER_EDITIONS.tsv (newest row per producer, status IN), code/ (each edition's file, sha16 checked by code/edition_loader_v1.py) | the 61 producers' code and settings | - | the JUDGE's installs | the loader's sha16 check; each part's manifest pins edition and sha16 | - |
| A9 | the delays | registers/L05_DELAYS_V<n>.tsv (to be made from LIVE4's numbers) | d per stream: fast (trades, book ticker, quotes, depth, liquidations, derivative ticker) and slow (news, DVOL, polled open interest, any other) | - | LIVE4 measures, L05 writes the register | its sha16 in each manifest | until it lands: d_fast = 1 s, PROVISIONAL, flagged in every manifest |
| A10 | MOVE's design and rules | work_BED/DESIGN_MOVE_V3.md (BED, to come; V2 1d7efe12171567b0 plus R7 until then), work_BED/bed_step1_v5.py b5e6abc47f1d88ac | the move's 36 settings and its path | D and D-1 (its last 4 hours) | BED | sha16 pinned | its 5 s steps closed at or before e (TAIL_S flagged) |
| A11 | the coins | VOLAT_FOR = work_BLD/root_phase1 (ROSTER_PHASE1_V1, 37 coins); from 25 Sep root_phase1r (REPLAY's switch) | each day's roster, as layer 0 used it | the week of D | BLD, REPLAY | the root as layer 0's own day manifest names it | a fire on a coin off the roster: listed OFF_ROSTER, no rows |

## B. OUTPUTS
- THE HOME: ${DATA_DRIVE}/volat_l05/<D>, a pointer to the sealed version <D>_r<n> (as volat_l0b/<D>; an unsealed folder is never pointed to; a sealed one never changes; a new build or a one-producer remake is a new r<n>).
- THE FILES of <D>_r<n>:
  - FIRES_<D>.tsv: one row per fire: fid, coin, t_us, kind, side, e_us, d_us, status (BUILT, OFF_ROSTER).
  - <P>.tsv.gz for each carried producer (52) and MOVE.tsv.gz: banner '# era TARDIS; l05 member <sha16>; producer <P> <edition> <sha16>; day <D>; cut <d> us; path <PATH>', layer 0's header line, then the rows sorted by the fire's t, fid, name, coin; gzip with mtime 0.
  - by_coin/<COIN>.tsv.gz, by_coin/MARKET.tsv.gz, by_coin/BTC.tsv.gz: the same rows by who (layer 1's scopes C, M and B).
  - parts/<P>.manifest.tsv: producer, edition and sha16, path, d, fires, rows, the names given, NOT_AT_FIRE (names the producer's own at(e) does not give), AT_ONLY (its at(e) names that are not in layer 0's part: left out), STEP_INTERIM (names given at their last full step, R4), file and text sha16, seconds, call seconds (median, max), peak MB, memo and pack counts, the check (MEMO=FRESH or COPY=FRESH: k of k SAME), known_after_e (must be 0), the member's sha16, UTC; and per name (N3): LIVE_DATA (YES: by the cut every value is computed from data known at the trigger), LIVE_COST_S (seconds per fire, measured), LIVE_FIT (YES when within the live budget of ARCH_LIVE_LAYER_V3, else NO with the reason).
  - parts/<P>.inputs.tsv: every layer 0 part and pack marker read, with sha16 and its day's SEAL sha16; the delays register and its sha16.
  - LIVE_<D>.tsv (N3): per producer and name, LIVE_DATA, LIVE_COST_S, LIVE_FIT.
  - MANIFEST_<D>.tsv, HEALTH_<D>.tsv (section D4), SEAL_<D>.tsv (every file, size, sha16; the one command's sha16; sealed UTC). Read only once sealed.
- THE ROW: layer 0's 8 columns (name, coin, as_of_us, value, known_at_us, stale, empty_reason, flags), written by layer 0's own row rules (code/l0b_write_v1._row). name: exactly layer 0's name of that producer; '<name>.fire_second_off' at e is written as <name>. coin: the fire's coin, MARKET or BTC. as_of: e (or, for a name the producer's own at(e) gives at its last full step, that step's moment). known_at: the producer's own, at or before e. flags: 'fid=<fid>' first, then the producer's own; STEP_AGE_S=<s> for a STEP_INTERIM name (R4: the last full step's value, stale by the producer's own rule; never an empty value with a value's reason).
- SIZE A DAY: 52 producers, 3,643 names on 4 Aug; at most about 5,000 rows a fire; 4 Aug (178 fires) under 0.9 million rows, about 30 MB with by_coin (to be measured on 4 Aug: T2); a replayed day (229 to 483 fires) up to about 80 MB.
- WHAT LAYER 1 CALLS (LAYERS writes that edition, FOR LAYERS 14:02:54Z): its reading AT THE FIRE reads volat_l05/<D>/by_coin/<COIN>.tsv.gz, MARKET.tsv.gz and BTC.tsv.gz (every row carries fid=, so its rule 4 reads the fire's own row), each file checked against layer 0.5's SEAL; its reading AT THE MINUTE stays on volat_l0b/<D>; its fire list stays Y3 of layer 0 (FIRES_<D>.tsv names the same fids); MOVE's S01 to S36 are new axes, S40 to S44 one NOT_AXIS row (NAME_PART MOVE.S4).

## C. IMPLEMENTATION
### C1. The one command (work_L05/code/l05_day_v<n>.py, in the day build's form; every run a runner job)
- 'gate <D>': the fires (A3: Y3 = SIDE S01 = RULED, else STOP); layer 0's final of D (and of each window day a carried producer reads, A2) sealed and pointed, every part read against its SEAL; the packs of each carried producer's window (A5) present by their DONE markers, every missing pack listed by day and stream (A5 gap: the JUDGE files the makers; the day waits); the editions in force read once and pinned (A8); the delays register (A9) or the provisional d; WDBLACK free over 300 GB; free memory for the members (the builder's mac_avail_mb measure). Writes GATE_<D>.tsv only.
- 'day <D> --tag r<n>': the gate, then the members (C2) as a pool in the order of C2 (inputs before readers; MOVE beside), each member one process writing its part straight into the new folder <D>_r<n>.tmp; then the close: by_coin split, LIVE_<D>.tsv, MANIFEST, HEALTH (D4), SEAL, the folder renamed <D>_r<n> and made read only, the pointer volat_l05/<D> moved to it. A day whose HEALTH has a FAIL is not sealed and not pointed (STOP, named).
- 'range <D1> <D2> --tag r<n>': writes and files the runner jobs, K days at once (the days are independent: each reads only layer 0's sealed days and the packs), K from the measured peak of a day against the free memory beside layer 0's pool and the live day's 32 GB and 3 cores; each job under 4 hours (the watchdog kills at 14,400 s); a day enters only once its layer 0 final is sealed. The range never stops on a value finding (it is listed and fixed once at its cause); it stops a day on a build fault (C7).
- 'one <P> <D1> <D2>' (the owner's modular rule, 8 Oct: 'If you rebuild 1 producer, then just the producer'): for each day a new version <D>_r<n+1> with that producer's part made again and every other part copied byte for byte from the final, then the close as above (its HEALTH checks the copies). A part is removed only when the owner names it.
- RESUME (D61): a day that stops resumes at the first member without a manifest in its .tmp folder; the parts already written there are kept (a part is written only after its check, so a part on disk is whole).

### C2. The members: order, path, cost (4 Aug; the order is the topological order of each producer's inputs, ties in layer 0's admission order ORDER_20260722_V1; computed by the command from the registers, never typed)
- MEMO: the producer's own at(e), unchanged, in one process per day with the day's packs read once and its inputs' own day() and at() served once per arguments (code: work_L05/code/l05_memo_v5.py, l05_member_v5.py). Every input at e is computed for every roster coin in memory inside the member (R1); the stored rows are the 3 scopes.
- PASS (where MEMO stays above the night's budget, section C9): the producer's own point function over all the day's e at once, then its at(e) served from it; written per producer, proven equal to a fresh at(e) on the check fires.
- STEP_INTERIM (R4): A6, A7, COIN_C1B, C6 (its S09 to S12), Z2, SHAPE_SLOPE, SHAPE_TURN: their own at(e) is the last full step by their cards: the value of the newest step whose known_at + d is at or before t (layer 0's row, copied), flag STEP_AGE_S=<e - step>, stale by the producer's own rule, the names listed STEP_INTERIM. The part step per producer is the owner's question (the JUDGE asks it).
- COPY_FIRE: SIDE S01 (the engine's side at t: exempt from the cut, R6).
- FIRE: Y3, Y2, BOOKLEAN, COIN_C5, COIN_C10 by their own at(e) with the fire's coin and side; SHAPE_BURST, SHAPE_PCTL24H, SHAPE_TENURE by their own at(e, coin, input, rows, rows_prev, fire) with fire = their input's own read at e; layer 0's SHAPE rows at the fires copied where their known_at is at or before e (JUDGE 14:02:54Z (d)), else computed at e.
- SPECIAL: LEVELS (its fills and A1 seconds through its own at()), STREAM_HEALTH (its digest; its at(e) is 'the moment e itself'), WORDS (N2: the member edition L05 writes after MOVE's proof; never WORDS' at() as 9955 called it: TypeError 'store'; it joins by 'one WORDS' if not ready when the range starts), MOVE (C5).
- THE ORDER, in fact: every MEMO and FIRE member computes its own inputs at e inside its process (R1), so they do not wait for each other; MOVE reads only layer 0; WORDS (N2) reads MOVE's rows, so it runs after MOVE. The pool starts MOVE and every member at once (largest first), WORDS last.
| producer | path | fresh at(e) s a fire, cold / warm | MEMO s a fire | inputs it computes at e inside |
|---|---|---|---|---|
| A1 | MEMO | 0.13 / 0.10 | 9978 | - |
| A2 | MEMO | 102 / 57 to 111 | 9978 | A1 every coin at e; A1's day of D-1 and D |
| A4 | MEMO | 100 / 146 | 9978 | A1 at e, e - 1 min ... |
| A5 | MEMO | 9972 | 9978 | A1 every coin at e, the takers |
| A6 | STEP_INTERIM | 258 / 248 | copy | - |
| A7 | STEP_INTERIM | 102 / 98 | copy | - |
| B1, B2, B3 | MEMO | 3.4 / 3.6; 5.1 / 4.8; 9972 | 9978 | - |
| C1 | MEMO (PASS if over budget) | 81 / 19.5 | 9978 | - |
| C2 | MEMO | 45 / 20 | 9978 | C1 points |
| C3, C4, C7, C12, C13 | MEMO | 0.6 / 1.5; 9972; 9972; 0.3 / 2; 9972 | 9978 | - |
| C5 | MEMO | 9972 | 9978 | C1 points |
| C6 | MEMO (S09 to S12 STEP_INTERIM by its own at) | 59 / 47 | 9978 | C7 at e |
| C8, C9, C10, C11 | MEMO (C10 INPUTS or PASS if over budget) | 23 / 22; 6.3 / 3.3; 11 / 25; 0.08 / 0.24 | 9978 | C13 every coin at e and its steps |
| D1, D2, D3, D4 | MEMO | 0.2 / 1.1; 18 / 18; 25 / 26; 29 / 36 | 9978 | - |
| D5 | MEMO | 9972 | 9978 | D2, D3 |
| E1, E2, E3 | MEMO | 29 / 17; 2.8 / 1.3; 9972 | 9978 | - |
| NAUTILUS | MEMO | 0.6 / 1.4 | 9978 | - |
| Z1 | MEMO | 0.01 / 0.01 | 9978 | - |
| Z2 | STEP_INTERIM by its own at (cheap: MEMO) | 1.7 / 0.02 | 9978 | - |
| Z3 | MEMO | 25 / 24 | 9978 | E1 |
| COIN_C1 | MEMO | 41 / 41 | 9978 | C13 of D-1, D and at e |
| COIN_C1B | STEP_INTERIM | 110 / 108 | copy | - |
| COIN_C2 | MEMO | over 900 s (9972: TIMEOUT) | 9978 | A1, E2, C13, LEVELS |
| COIN_C3 | MEMO | 55 / 54.5 | 9978 | C13, COIN_C1 |
| COIN_C5, COIN_C10, BOOKLEAN, Y2, Y3 | FIRE | 9972 | 9978 | their preps, COIN_C1 |
| SHAPE_BURST, SHAPE_PCTL24H, SHAPE_TENURE | FIRE (copy where known by e) | - | step 3 | A1 at e |
| SHAPE_SLOPE, SHAPE_TURN | STEP_INTERIM | - | copy | - |
| SIDE | COPY_FIRE | - | copy | - |
| LEVELS, STREAM_HEALTH | SPECIAL | 9972 | step 3 | their own |
| WORDS | SPECIAL (N2 edition) | - | after MOVE | MOVE, its keeps up to e |
| MOVE | MOVE | - | about 8 s a day (BED's 9941) | layer 0's rows |
- Fresh at(e) per fire summed over the 29 measured: about 1,030 s a fire (51 core hours for 4 Aug): never the path. 9978 (running) gives the MEMO column; the next edition holds it, and each member over budget gets its PASS.

### C3. The cut (R2)
- e = the whole second at or before t - d_fast; d_fast = the largest delay over the fast market streams (trades, book ticker, quotes, depth, liquidations, derivative ticker), from registers/L05_DELAYS_V<n>.tsv (LIVE4's measures); until it lands d_fast = 1 s, PROVISIONAL, written in every manifest.
- Every producer's own function runs at e: its windows end at e; its readers take only rows received at or before e; its built inputs only rows with as_of and known_at at or before e.
- A slow stream (news, DVOL, polled open interest, any other the register names slow) counts only when its known_at plus its own d is at or before t: its producers (Z1, Z2, E1's open interest ...) are checked row by row against the register at the close (NO LOOK-AHEAD by stream); until the register lands every stream is taken as fast (d = 1 s), said in the manifest.
- SIDE S01's copy is the one row at t (the engine's side, d = 0: R6).

### C4. The inputs between producers (R1)
- A producer built on others computes its inputs at e for every roster coin inside its own process, by the input producers' own day() and at() (served once per arguments by the memo); its stored rows are the 3 scopes. One computation per quantity: the input's code is the input producer's own, never copied.
- A producer that takes its inputs as an argument (inputs=, a1=, c1=, e1=, e2=, a4=) gets them computed the same way; where the argument is the faster form (C10's C13 points), the member fills it once a day from the input's own function (its PASS).

### C5. MOVE (N1, R7)
- The member prod_MOVE_v1 (L05 writes it): it imports BED's rule functions unchanged (bed_step1_v5.py b5e6abc47f1d88ac, or DESIGN_MOVE_V3's edition when it lands) and adds only the cut (its 5 s steps closed at or before e; TAIL_S flagged), the stamps and the rows; its trigger numbers S01 to S03 from the engine row to 24 Sep and from the replayed list's last_move_pct, sigma_gate and h_gate from 25 Sep (R7); a REPLAY side table of the run's start (N4, a design for REPLAY) read when present, else its anchored start. BED's T3 (MOVE against bed_step1 on 4 Aug, fire by fire, d = 0 for the comparison) is its proof.

### C6. WORDS at e (N2)
- A WORDS member edition (L05 writes it after MOVE's proof): WORDS' rules unchanged except WHY-SCOPE and WHY-DRIVER-W reading MOVE over the run (S16, S17 the scope; S24, S29 the liquidation seconds; S32, S34 the pressure) and HOW-BIG reading the fire's own move (S01, S07, S09); its card new; run only in layer 0.5, at e, its keeps read up to e; its hindsight families (BESTPLAN, EXIT, PATH-BTC, SEQUENCE, SHAPE) empty NOT_AT_FIRE. Not ready when the range starts: it joins by 'one WORDS'.

### C7. What stops a day, what is only listed
- STOPS the day (no seal, no pointer; the range goes on with the next day; named in hb): a gate fault (the fires disagree; a layer 0 day not sealed; a part not its SEAL; a pack missing; a pack write asked: PackMissing); a member that fails or runs over its cap; a check DIFFERENT (MEMO = FRESH, COPY = FRESH); a row known after e (not SIDE's); HEALTH FAIL.
- ONLY LISTED (the day seals): NOT_AT_FIRE names, AT_ONLY names, STEP_INTERIM names, OFF_ROSTER fires, empty values with the producers' own reasons, layer 0's STALE parts read as built (20 and 21 Jul carry 3 each: EDITIONS_STATUS_V236), PROVISIONAL d.

### C8. Memory, cores, disk
- One member is one process; its packs held in memory are capped (L05_PACK_CAP_MB, 3,000 to 6,000 MB, least recently used let go); its peak is measured on 4 Aug (T2) and MEM_MB = the peak plus 10 percent.
- While a layer 0 pool runs (to 6 Oct's seal): nice -n 10, at most 4 cores, a new member only when the Mac's free memory (mac_avail_mb) is over its MEM_MB plus 8,000; after 6 Oct's seal up to 12 cores (the JUDGE, 14:05:59Z).
- Disk: the day's folder only (about 30 MB, measured on 4 Aug); the members write straight into it; no scratch is kept; no pack is ever written; the gate stops a day when WDBLACK is under 300 GB free (the chain's own rule stops layer 0 under 200).

### C9. Speed (the owner: 'as fast as possible'; the JUDGE's budget, 14:05:59Z)
- The 80 days in at most 6 hours on 12 cores once layer 0's last day is sealed: about 54 core minutes a day, checks included.
- Measured first on 4 Aug (T2): the core seconds of each member with MEMO; a member over its share gets its PASS (C2); then the range at K days at once.
- The checks' cost (the JUDGE): MEMO = FRESH and COPY = FRESH on 3 fires a producer on 4 Aug and on the first day of each week, 1 fire on the other days (the first, the middle and the last fire in turn, by day).

### C10. LIVE (R5, N3: history = live)
- Live runs the same code at the fire: each producer's own at(e) at e = t - d, from the journal read live, as the backtest reads the packs (ARCH_LIVE_LAYER_V3 section 4: the same readers, the cut by arrival).
- What live needs that is not built yet: the fire watcher (ARCH_LIVE_LAYER_V3 10.1: a fire's producers run the moment the fire lands), the 5 s steps computed when they end (10.2: MOVE and the fast readings), and the 1 s budget, chosen after the backtest (the owner: 'first we do the whole backtest from July 20 to today and then we decide which ones to keep live').
- Every part's manifest says, per name, LIVE_DATA (YES by the cut), LIVE_COST_S (the member's seconds a fire, measured) and LIVE_FIT (YES within the live budget, else NO with the reason); the day's LIVE_<D>.tsv gathers them. LIVE4 takes what the backtest keeps.

## D. TESTS (the smallest first; each a runner job; each with its pass rule in numbers)
### D1. T1, the tools (planted, before any real day)
- The memo: 12 of 12 planted checks (served loads, read-only arrays, a pack write refused, a lookup answered once, day() and at() once per arguments, long arguments never keyed, a changed file loaded again, the cap): work_L05/code/test_l05_memo_v3.py b43f84e73c0c9425, PASS.
- The member: 17 of 17 planted checks (the 3 scopes and BTC's call, e, the twin rule, minute-only names as given, fid first, empty values as layer 0 writes them, NOT_AT_FIRE and AT_ONLY listed, MEMO = FRESH SAME and a non-pure plant caught (rc 4, no part), the same bytes twice, a row known after e counted, a pack write refused, COPY_MINUTE and COPY_FIRE, d = 2 s): test_l05_member_v5.py 9ad685367caa63d9, PASS.
### D2. T1, per producer, on real data (4 Aug)
- MINUTE: 10 planted fires per producer whose e is exactly a minute end (t = m + d): every name the producer's own at(e) gives at e equals layer 0's row at that minute (value, known_at, stale, reason): 100 percent, else the producer's member is not used.
- THE CUT (R3): 3 fires per producer computed twice in new processes: once on the packs as they are, once on the packs cut at e (every row received after e removed, up to 23:59:59 of D): the same rows, 100 percent. Pack tables that are counts, not rows (the liquidation pack's per-minute trade counts) cannot be cut row by row: named as the test's limit for the producers that read them.
- BYTES: the member twice on the same input: the same file sha16.
- MEMO = FRESH and COPY = FRESH: 3 fires per producer: SAME.
### D3. T2, one coin one hour, then 4 Aug whole
- One coin, one hour: the fires of one coin in one hour of 4 Aug through every member: HEALTH all PASS.
- 4 Aug whole (178 fires): HEALTH all PASS; each member's core seconds, peak MB and the day's size measured; the cost table of C2 filled; the paths chosen against C9's budget.
### D4. HEALTH_<D> (every day, before the seal; any FAIL: no seal, no pointer)
| check | rule |
|---|---|
| FIRES | FIRES_<D> = Y3's fids = SIDE S01's = RULED's count |
| COMPLETE | every fire x carried producer x name the producer gives x who (the fire's coin, MARKET, BTC) has exactly one row; NOT_AT_FIRE, AT_ONLY and STEP_INTERIM listed per producer |
| NO LOOK-AHEAD | every row's known_at at or before e (SIDE S01's copy: at t); a slow stream's row: known_at + its d at or before t |
| STAMPS | 8 fields; whole numbers; stale 0 or 1; a value empty if and only if a reason; fid= first in flags; STEP_AGE_S on every STEP_INTERIM row |
| INPUT SEALS | every layer 0 part read is the one its day's SEAL names; every pack marker present |
| CHECKS | every member's MEMO = FRESH or COPY = FRESH: SAME |
| COPIES | by_coin = the producers' files, row for row |
| LIVE | LIVE_<D>.tsv names every carried producer's names |
### D5. T3, the range
- 20 Jul to 24 Sep, then each day of 25 Sep to 6 Oct as its layer 0 final seals (7 Oct after 8 Oct's data): every day HEALTH PASS; the gate's list of missing packs empty before a day starts; the run's line 'L05 DONE 20260720..<newest day> PASS <register sha16>' in hb/L05.txt, then layer 1 reads it.

## E. Gaps, said plainly
- d per stream not measured yet (LIVE4): d_fast = 1 s provisional.
- The part step for the 7 STEP_INTERIM producers: the owner's question.
- MOVE (C5) and WORDS (N2) are written after the members; MOVE waits for DESIGN_MOVE_V3 or uses V2 plus R7.
- The packs of 27 Jun to 4 Jul for 20 to 27 Jul's Hyperliquid derivative window: to be made again (the JUDGE files the makers).
- LEVELS, STREAM_HEALTH and the SHAPE fire inputs: their call forms read before their members.

## F. Files
- This file: registers/ARCH_LAYER05_V2.md (sha16 in hb/L05.txt); edition 1 kept: registers/ARCH_LAYER05_V1.md 7cc1e3d89b597186; the speed plan work_L05/docs/SPEED_PLAN_L05_V1.md 8b5eb3614c2f0d83.
- Code (work_L05/code): l05_memo_v5.py 33fc0660a9afeb90, l05_member_v5.py 28d1e2f446591100, their tests above; the probe l05_probe_v1.py 557861f7e75dcc58; earlier editions kept (memo v1 to v4, member v1 to v4: each one change, named in its own text).
