# ARCHITECTURE: live_inputs V0.14 (LIVE4 lane KIT2, 6-7 Nov 2026; status: BUILT, proof job pending review; V0_13 text below, corrected where V0_14 changes it)

## V0_14 in one page (design B, LIVE4 judge 6 Nov 22:4xZ)
**Correction of V0_13 6.2:** V0_13's row "ll_state_v1: checkpoint slots A/B by a forked child, tmp + os.replace; load WARM" was FALSE: ll_state_v1 wrote no slot and restored no state (start_kind, mark and guard only); every V0_13 start rebuilt everything (job A J20270225: main about 25 min, ctxm about 12 min, coin 56 s, flush 3 s).
**What V0_14 does:** each process keeps, in its own folder STATE_DIR/<proc>/, (1) the kit's two slots (<proc>_slot_A|B.pkl, tree/live_kit_LIVE_LIVE_KIT_V1_0_1 lk_l4_slots.Slots) written every SLOT_S (60 s) by a FORKED child from its frozen copy (the loop never waits; a minute whose child still runs is SKIPPED and counted), holding only the live, unsealed state; (2) SEALED PARTS (ll_parts_v1, <proc>_parts/run=<lineage>/), each written ONCE by that same child: main's hours (each coin's C4 samples and blocks, the held tops, today's context input columns of the hour) and main's day (the market sheet's 31 past days mdays, mhist and the context caches of past days), coin's and ctxm's day (the context caches that depend only on days before today, ll_ctx_live_v4.day_part). A WARM start loads the sealed parts and the newest slot, then reads only the rows since it; main's first tick fills the minutes between (as V0_13 did after its start's read); the minute that ended while down is ticked at once (late, not a gap).
**What a slot may hold:** only objects whose classes live in modules (a start reads its slot before the running script defines its own classes): main turns its Tails and A1Live's roster into plain data in the slot child and back after load (to_plain, from_plain); ll_warm_v1 refuses a slot holding a class of __main__ on its first 3 writes, named MAIN CLASS IN SLOT (J20270411; test W9).
**Start numbers:** READY <proc> <kind> <s> = the load done; FIRST TICK = the first published minute: at once for a minute that ended while the process was down (catch-up), else at its minute end + WAIT_S. The WARM gate is READY under 60 s and no minute missed.
**A part's maps:** a day part keeps whole memory maps as file names; they must lie under the process's MM_DIR (a setting that does not change between restarts); an entry whose map is elsewhere, or that fails to load, is skipped, named 'DAY PART entries not put back', and rebuilt as a COLD start would (J20270522; W7).
**Lineage:** a COLD start begins a lineage (its start ns); a WARM start carries it from the slot. A part holds the values AS USED by its lineage, so a WARM start holds exactly what the process held, never a part of an earlier COLD start made from other rows.
**Start kind:** the kit's rule (Slots.newest): a whole slot of this edition not older than MAX_GAP_S 120 s, or PLANNED_GAP_S 7,200 s after a planned-stop note (lk_l4_slots.downtime_begin); a torn or foreign slot is skipped and named; the downtime row and the warm-up mark by the kit (STATE_DIR/<proc>/downtime/DOWNTIME_V1.tsv, warm_up/).
**Kit adoption (REGISTER LK-R0):** the day clock (lk_l4_dayclock.DayClock, its 'roll', 'gap', 'seal' events; it rides in the slot so a seal due before a stop is still due after), the seal child (lk_l4_child.SpawnTask running ll_ownday_v2 seal: a fresh process, pid file and lock, retried once, named), the own-day writer (lk_l4_ownday.OwnDays inside ll_ownday_v2; the parse stays here, LK-R5), the guard (lk_l1_settings on settings/data/ROOTS.tsv = V0_13 FORBID), the clock words (lk_l0_time). V0_13's ll_dayroll_v2, ll_state_v1 and ll_ownday_v1 stay in code/ only for the way back; no V0_14 runner imports them (test W5). NOT adopted, with the reason: (a) main's COLD start children keep V0_13's in_child (fork, one read to EOF): the kit's ForkChild gathers its answer by `buf += chunk` of 1 MB, quadratic on the 4-5 GB answer of the first-feed child, and nices the child to 10 (kit V1.1 ask: a list join, a nice argument); (b) lk_l3_recorder (targets, trade_times): no live_inputs caller (the copies in ll_dayroll_v2 were fdaoi's, unused here).
| module (V0_14) | layer | job | contract test |
|---|---|---|---|
| code/ll_parts_v1.py | L4 | sealed-part store: written once (O_EXCL temp, fsync, kit publish_once), a torn part read as absent and named | W2 |
| code/ll_warm_v1.py | L4 | Warm: start kind, slot every SLOT_S by a fork, lineage, per-process folder; guard; hour words | W3, W8 |
| code/ll_c4_parts_v1.py | L3 pure | C4 split into sealed hours + tail and exact restore (also after a rebase) | W4 |
| code/ll_ctx_live_v4.py | L3/L4 | v3 + day_part / put_day_part; reads own days by ll_ownday_v2 | W7 |
| code/ll_ownday_v2.py | L4 | v1 with the kit's writer; CLI 'SEALED <D>' for SpawnTask | W6 |
| code/ll_inputs_run_v4.py, ll_coin_run_v5.py, ll_ctxm_run_v5.py, ll_flush_run_v3.py | L5 | the four runners on Warm | W5, proof job |
**Main's depth books:** about 40 M python items (V0_12 COUNTS, J20267817: depth 39.6 M objects), too big for a 60 s slot: they ride in their own kit slots main_depth_A|B.pkl every DEPTH_S (300 s) with the two recorder positions they were read to; a WARM start takes the newest depth slot (not older than DEPTH_S + 120 s, or the planned limit) and replays the depth rows since (the recorder keeps its live parts about 3 h after sealing, seen 6 Nov 23:2xZ); with no depth slot the books are read from the recorder as a COLD start, named.
**What each slot holds:** main: the live tickers, books, depth, trades, liquidations, A1, the recorder positions (STATE of V0_13's first child), the minute-held dicts (TA, TN, seen, recent, c1hist), the held tops and C4 samples after the last whole hour, the context columns of the current hour, today's market marks (mtoday), RETX's grid, the 24 h market values, E1's hours, the clock and the last minute. coin: the clock, the carry, the last minute (today's inputs are read again from the published exports, about 7 s: the transport of the values as used). ctxm: the clock, the last minute (same). flush: the clock, the fires and refractory clocks, the day before when rolled in RAM, the last minute (today's columns and prices read again from the exports; J20270333 measured a slot holding them at 38 MB a minute, refused).
**Named differences against V0_13 (each in CHANGELOG):** dW1 a WARM start (V0_13: always COLD); dW2 the minute that ended while a process was down is published at the start (late known_at) instead of being a gap; dW3 warm-up marks and downtime rows under STATE_DIR/<proc>/ (were STATE_DIR/warm_up/); dW4 the seal child is a fresh process (SpawnTask) with a pid file, lock and log STATE_DIR/main/seal/ (was a fork of main); dW5 the kit's day clock seals the HELD day after a jump over more than one midnight and names the days never held ('DAY GAP'), V0_13 sealed the day before (kit D21).

# ARCHITECTURE: live_inputs V0.13 (LIVE4, 6 Nov 2026; status: DRAFT, built in team/LIVE4/wip/G7_LIVE_INPUTS_ROLL, not reviewed)

**As built (step 7), where it differs from the draft below:** (1) O1: the seed is a ONE-TIME byte copy of the lab_days parts read (SEED_DAYS, 42 days to 20261105) and of the coin store's first-known parts of 20261031 (COIN_STORE), history/SEED_MANIFEST.tsv; (2) OWN_DAYS holds a day as ARRAYS.npz (the parse of ll_ctx_live_v2.CtxLive.exported, moved to ll_ownday_v1), not lab3 parts: the readers of own days are this tool's own (CtxLive.exported, Past), so lab3.write is not needed; (3) no A/B checkpoint slots: the own export is the transport of the values as used and every start re-reads today from it (ll_state_v1 names WARM/COLD by live_layer's 120 s rule); (4) R5 not done: the first-known carry is the frozen 20261031 copy, as V0_12_7 used it; (5) R9 by O2: the roster is settings/data/ROSTER_LIVE.tsv, a new week = a new release, no roll in code; (6) C4 samples rebased at each roll (ll_c4_live_v2), found while building: the 52 h arrays would have run out 26 h after a start.

OWNER LAW -11-06T14:10Z ( A learned state made from the backtest replay is not the plan unless the owner picks it (decision card open).

Template: volat_release/Templates/ARCHITECTURE_TEMPLATE_V1.md (87a291abad6aca53). Replaces REL/ARCHITECTURE.md (86cc5f6aa367ce78, 5 lines);
its three facts are kept in 4 and 5.1 below (separate process; reader constructors re-made; deviations from the daily build).
Every fact names its source; T4 receipts: STEP1_READ.md, STEP2_CLOSEST.md, STEP3_INPUTS.md, STEP6_TESTS.md in this folder.

## 1. Identity
| field | value |
|---|---|
| tool | live_inputs (volat_release/Live/live_inputs) |
| version | V0.13 (draft); current V0.12.7 (INDEX.md line 87) |
| area | Live |
| owner seat | LIVE4 |
| reviewers | STRATEGY (rules, inputs), GPT (code): PROCESS_V2 step 12, not asked yet |
| status | DRAFT |
| asked by | the owner D202611060548_live 2026-11-06T05:48:41Z; D202611060502_f5a6 05:02:31Z; T4 relayed ~13:52Z |
| related | reads feed (recorder), live_layer (export, lab_days_live); read by fdaoi (export_inputs, export_flush, export_ctxm: fdaoi SETTINGS_service.json), UI |

## 2. Purpose and scope
### 2.1 The question it answers
The classification inputs and context readings of every roster coin, live, each at its cadence, every minute of every day (SCOPE.md).
### 2.2 What it does NOT do
Orders; claims that a metric pays; any read of research data or another tool's `current` (SCOPE.md Out).
### 2.3 Users and how they use it
fdaoi (paper decisions from E2.S04, A1.S04, FDAOIV fires, ctxm), UI (exports), LAB4/LAYERS compare with the build.
### 2.4 Done means
Four processes that never exit at 00:00Z; every minute 23:30-01:00Z has its rows (M9 0 missing); zero OUTSIDE opens (test G1); a start is WARM in under 2 min or COLD and named.

## 3. Requirements
### 3.1 Functional (each tested, section 12)
- R1 no process leaves its loop at the UTC day end (U1, M2); the service settings carry no daily restart (U2: RUN_MIN 0 = forever).
- R2 each process rolls its day in place at 00:00:00Z (U3): new day arrays opened, D-1 kept in RAM until its seal is read back, D-2 freed.
- R3 a past day is read from OWN_DAYS (own seal) first, never from lab_days (U4, G1).
- R4 the day seal: at D+1 00:02Z (settled, as fdaoi carry: fd_live_source.py:111-113) a child at nice 10 writes OWN_DAYS/day=<D>/ from the day's own export rows by lab3.write.write_part (live_layer's seal path); the loop never waits (LESSONS 7).
- R5 the first-known carry (coin) rolls forward one day in the same child: carry(D) from carry(D-1) and day D, OWN_DAYS/carry/<D>.npz (fdaoi carry pattern).
- R6 every minute index asked of a producer is in 0..1439, at any start second (M1; V0_12_7 asks -1 at 00:00:xx).
- R7 a start is WARM from STATE_DIR slots A/B (<= 120 s old, 7,200 s after a planned stop, live_layer v14/v1 rules) or COLD and named in STATE_DIR/warm_up/warm_up_<ns>.json (S2). V0_14: true at last (V0_13 named the kind but always rebuilt): the kit slots and the sealed parts, section "V0_14 in one page".
- R8 GAPS.tsv names every minute of the day with no minute row, counted on minute ticks only (M3).
- R9 the roster rolls on Monday 00:00Z from settings/data/ROSTER_<monday>.csv (RELEASE); a coin added mid-day waits for the next roll (O2).
### 3.2 Non-functional
| id | number | measured by |
|---|---|---|
| N1 tick | under 1 s, each part; target 100 ms main (README line 14) | TICKS_HH.tsv compute_ms |
| N2 memory | 11 GB flat for the four processes (CHANGELOG V0_12_4) | footprint (ll_rss_log_v1 mem_<D>.tsv), never rss |
| N3 roll | the 00:00 roll in the loop under 1 s (frees and opens arrays only); the seal in a child | TICKS of minute 00:00, 00:01, 00:02 |
| N4 WARM start | under 120 s to the first tick (today COLD: 21 min main, 6 Nov TICKS_00) | first minute row after a start |
### 3.3 Constraints
Python 3.11, numpy, pyarrow (REQUIREMENTS.md); macOS user LaunchAgents, no root; nice 0 services, children at nice 10 with the os.nice guard (LESSONS 9).
### 3.4 Owner laws that apply
- D202611060548_live 2026-11-06T05:48:41Z "Live is independent from backtest and live should compute everything it needs live and be on 24/7".
- D202611060502_f5a6 2026-11-06T05:02:31Z "Live shouldn't wait for anything from layers ... transitions between days should be smooth with no missing values".
- (CHANGELOG V0_11, V0_12): memory and "a busy moment must not take a tick over 1 s"; 15:57Z: 11 GB fine if flat.

## 4. Context
Separate process from live_layer: it costs about 450 ms a minute and reads past days; the live layer's 250 ms loop must stay byte equal (REL/ARCHITECTURE.md line 2, plan PLAN_LIVE_CLASSIFICATION_METRICS_20261102 decision 1). Four processes: main (minute and 5 s readings), coin (859 coin context readings), ctxm (857 market context names), flush (FDAOIV, FLUSH14). Data flow: recorder -> main -> export_inputs -> coin, ctxm, flush, fdaoi; live_layer export -> coin, ctxm, flush.

## 5. Data
### 5.1 Inputs (full table: STEP3_INPUTS.md; one line per key here)
| key | kind V0_12_7 | kind V0.13 |
|---|---|---|
| FEED_ROOT (recorder) | LIVE | LIVE |
| LAYER_EXPORT, OUT (export_inputs) | LIVE / OWN | LIVE / OWN |
| lab_days_live (live_layer's sealed PRICE for flush) | not read | LIVE (new key LAYER_DAYS) |
| FEED_UNION | OUTSIDE (S) | removed: RAM tail across the roll; COLD: recorder sealed hours |
| ROSTER_ROOT (dev tree) | OUTSIDE (S, and every minute by E3) | removed: settings/data/ROSTER_<monday>.csv (RELEASE) |
| LAB_DAYS | OUTSIDE (S, T) | removed: OWN_DAYS (new key) |
| COIN_STORE, COIN_STORE_LAST | OUTSIDE (S) | removed: OWN_DAYS/carry/<D>.npz |
| MM_DIR | OWN (copies of lab_days) | OWN (copies of OWN_DAYS parts) |
| STATE_DIR | none | OWN (new: checkpoint slots, warm_up marks) |
| 14 code keys into other tools' current | OUTSIDE (code) | tree/ + VENDOR.tsv (bin/home_v1.py vendor) |
| seed (days before the first own day, first carry) | n/a | RELEASE: a frozen, sha16-listed copy in history/ made once by a runner job (O1; as T3 for fdaoi) |
### 5.2 Outputs
Unchanged files: OUT/day=<D>/export_HH.tsv, TICKS_HH.tsv, GAPS.tsv; COIN_OUT, CTXM_OUT, FLUSH_OUT (DATA_DICTIONARY.tsv). New: OWN_DAYS/day=<D>/<part>/ (lab3 format, index.json with sources), OWN_DAYS/carry/<D>.npz, STATE_DIR/<proc>_ckpt_{A,B}.pkl, STATE_DIR/warm_up/*.json, STATE_DIR/seal/seal_<D>.log.
### 5.3 Time
UTC; a minute value at as_of = minute end, known_at = publish time; the day D of a tick = the day of its minute u (not the start day).
### 5.4 Empty values and refusals
NaN with a reason (DATA_DICTIONARY). A past day not yet sealed (00:00-00:02Z + the child's time): read from RAM (D-1 held), never empty; a day before the seed: NO_HISTORY as the producer says.

## 6. Design
### 6.1 Layers (calls go down only)
L0 base (time, paths from settings) -> L1 settings -> L2 readers (recorder Tail/Follower, own export follow, Days(OWN_DAYS)) -> L3 producer calls (unchanged released producers) -> L4 stores (ll_ownday_v1 seal, ll_state_v1 checkpoint, ll_dayroll_v2 clock and child) -> L5 the four runners.
### 6.2 Components (new or changed)
| module | layer | job |
|---|---|---|
| code/ll_dayroll_v2.py (new; MOVE_TO_SHARED candidate) | L4 | targets/live_days (= fdaoi ll_dayroll_v1), DayClock.due(now) -> roll at 00:00:00, seal at 00:02:00; child(fn, nice=10) |
| code/ll_ownday_v1.py (new) | L4 | seal_day(D, export roots, OWN_DAYS): export rows -> lab3.write.write_part parts; carry(D) |
| code/ll_state_v1.py (new) | L4 | ~~checkpoint slots A/B by a forked child, tmp + os.replace; load WARM / mark COLD (live_layer v11 pattern)~~ CORRECTED in V0_14: start_kind, mark and guard only, no slot was written or loaded; V0_14: ll_warm_v1 on the kit |
| code/ll_ctx_live_v3.py (= v2 + roll_day + own-first) | L3/L4 | CtxLive.roll_day(D+1): day, v/e/rv/re to new arrays, pday/nof caches cleared for the new day, D-1 arrays moved to the past-day map |
| runners ll_inputs_run_v3, ll_coin_run_v4, ll_ctxm_run_v4, ll_flush_run_v2 | L5 | no day-end end; D, d0 per tick; roll_day at the clock's 'roll'; seal child at 'seal'; checkpoint every 60 s |
### 6.3 The quantity register
No new metric; every value keeps its producer's single definition (REGISTER LI01 never: "write a second definition of a value").
### 6.4 Processes, threads and limits: the day change and the restart
| moment | main | coin / ctxm | flush |
|---|---|---|---|
| 23:59:xx tick | as now | as now | as now |
| 00:00:00 roll (in the loop, under 1 s) | D, d0 = new day; held tops, C4 samples, depth, books keep running (they are time-keyed, cut by age: held.cut, x.trim); zs D2/D3 keep 24 h by time; RS25 and retx.val shift one day (D-1 = today's column); E1 s05b shifts one day; RAM tail of derivative tickers kept | CtxLive.roll_day: today's arrays become D-1's, kept in RAM; D-2 dropped from RAM (its memmap stays on disk); k reset to 0 asking minute 0 of the new day (never -1); follow() positions reset to the new day's files | Pb, Ab = yesterday's P, A (in RAM); new P, A, OI, V; fired list kept 300 s back |
| 00:02:00 seal | child at nice 10: seal D-1 of export_inputs into OWN_DAYS; parent loads nothing until the child's rc 0 | coin's child: carry(D-1) from carry(D-2) + D-1 -> OWN_DAYS/carry; ctxm: none | none (its D-1 is in RAM) |
| after rc 0 | Days(OWN_DAYS) sees D-1; RAM copy of D-1 dropped when D-2 rolls out | D-1 memmaps made from OWN_DAYS parts at the first read | the 16 days of lines read from OWN_DAYS (A1.S08, C4.S01) and lab_days_live (PRICE) |
| seal fails | one retry from the same rows (live_layer v2 rule), then SEAL FAILED named in the log and a GAPS-like row in OWN_DAYS/SEAL_FAILED.tsv; values continue from RAM | same | same |
Restart (crash, release): WARM from the newer slot (<= 120 s; <= 7,200 s with a planned downtime note), then the minutes since the slot from the recorder's sealed and live rows (main) and the exports (coin, ctxm, flush); else COLD from OWN_DAYS + recorder, named in warm_up_<ns>.json and in GAPS.tsv. Cached absences (CtxLive.pday None, nof, RS25 None, flush lastb) are keyed by day and cleared at the roll (Q14).
### 6.5 Errors, refusals and exit codes
A settings key of kind OUTSIDE refuses the start (exit 2, the open-path guard of 12.3); a minute outside 0..1439 is never asked (R6).
### 6.6 Speed and memory design
The roll moves references, it does not copy arrays; the seal and the checkpoint are forked children (copy-on-write). D-1 held in RAM adds one day of the coin/market arrays (to be measured by footprint in SMOKE_LIVE).
### 6.7 Same output every time
A planted midnight on a test root gives the same rows as a fresh start at the same minutes (ARCH_LIVE_INPUTS_NO_GAP_V1 pass rules).
### 6.8 Extension
REGISTER LI02 (day roll), LI03 (past-day input), LI04 (start state); ll_dayroll_v2 is written to be vendored into fdaoi and the next live tool.

## 7. Interfaces
### 7.1 The one command
`live_inputs.sh check|units|run|coin|ctxm|flush|keep|startcheck <settings>`; new: `seal <settings> <D>` (the seal child's entry, also usable by hand) and `equal <old edition>` (planted-clock compare, compare_exports_v1).
### 7.2 Files other tools read
export_inputs, export_coin, export_ctxm, export_flush (unchanged columns); OWN_DAYS is read only by this tool.
### 7.3 TOOL.json
runs_as: "4 launchd services, 24/7, day roll in place" (was "a runner job that files its successor").

## 8. Implementation
### 8.1 Python 3.11 (/Library/Frameworks/Python.framework/Versions/3.11), numpy, pyarrow.
### 8.2 Code rules: dev home only, twins first (<file>.pre_LIVE4_<utc>), no machine path outside settings/, path scan.
### 8.3 Shared code and copies: tree/ + VENDOR.tsv for all 14 code keys (bin/home_v1.py vendor); lab3.write from layer0's tree copy.

## 9. Where everything is placed
### 9.1 Home: F/team/LIVE4/homes/live_inputs (code/, tests/, settings/, settings/data/, tree/, history/ seed, launchd/, bin/).
### 9.2 Outside: OUT, COIN_OUT, CTXM_OUT, FLUSH_OUT, MM_DIR, OWN_DAYS, STATE_DIR under ${HOME_DIR}/volat_store/livelayer_shadow/.

## 10. Settings
SETTINGS_service.env: removed LAB_DAYS, ROSTER_ROOT, COIN_STORE, COIN_STORE_LAST, FEED_UNION and the 14 code keys; RUN_MIN 0; new OWN_DAYS, STATE_DIR, LAYER_DAYS (= ${HOME_DIR}/volat_store/lab_days_live), ROSTER_DIR (= <home>/settings/data).

## 11. Running it on the Mac
### 11.1 Runner jobs: units, smoke, release on queue Q_V18 (as J20270029); headers as job_g5_units_smoke15.sh.
### 11.2 Live services: com.volat.live_inputs_{main,coin,ctxm,flush}, KeepAlive (crash only), RunAtLoad; WorkingDirectory the release folder.

## 12. Tests (written first: tests/test_t4_live_inputs_roll.py, fa2326f82a78817c; 11 FAIL on V0_12_7, STEP6_TESTS.md)
### 12.1 Unit: U1 no day-end end; U2 no daily restart setting; U3 a day roll in each runner; U4 own-first past day.
### 12.2 Proof of meaning: the planted midnight equals a fresh start at the same minutes (step 9).
### 12.3 Guards: G1 open-path guard (audit hook on 'open': no OUTSIDE root at a start); G2 settings kinds; M1 minute index 0..1439 at every start second 23:58-00:03Z; M2 loop across midnight; M3 GAPS row after a midnight start; S1 no OUTSIDE key to any process; S2 WARM state and COLD mark. Mutants (step 8): put back the day-end `end`; put back `- 1` in k0; let CtxLive ask B.Source before own; add LAB_DAYS to the coin line of live_inputs.sh; let gap_record count C1_fine stamps; skip clearing pday at the roll.
### 12.4 Change gate: behaviour edition (D202611060548_live). Named differences against V0_12_7: (d1) minutes 00:00-00:21Z now have rows; (d2) past days read from OWN_DAYS: values may differ from lab_days where the live export differs from the build (J20267295: 1,060,313 of 1,128,464 cells equal or both empty); (d3) first-known carry rolled by live instead of CTXPROD's store of 31 Oct; (d4) GAPS.tsv rows after a start. Everything else EQUAL on a planted clock.
### 12.5 Performance: footprint and TICKS across 23:30-01:00Z (SMOKE_LIVE).

## 13. Release and install: skill volat-release; HELD install, one runner job proves units, equal, a run; GitHub (the owner commits); current forward with the way back first; the four LaunchAgents switched by that job, never 23:50-00:40Z.

## 14. Operations
### 14.1 Watching: TICKS minute 00:00-00:05, seal log, warm_up marks, mem_<D>.tsv.
### 14.2 Failure modes: seal child fails (retry once, named); roll over 1 s (TICKS); OWN_DAYS disk (~855 MB a day of export_inputs, `du` of day=20261105; the seal stores fewer codes); memmap open files (ulimit, V0_12_2).
### 14.3 Runbook: way back = previous plists and `current.prev_*`; a COLD start is safe (OWN_DAYS + recorder).

## 15. Safety: paper only; writes only its own folders; no order path.

## 16. Documents of the tool: README, TOOL_CARD, TOOL.json, REGISTER (LI02-LI04), DATA_DICTIONARY (OWN_DAYS, STATE_DIR rows; MM_DIR row source), CHANGELOG, SCOPE, this file; Live/AGENTS.md line 20.

## 17. Decisions
| id | decision | why | source |
|---|---|---|---|
| A1 | roll in place, no restart | owner law | D202611060548_live |
| A2 | own day store in lab3 format via live_layer's write path | producers unchanged; reuse | STEP2_CLOSEST.md |
| A3 | seal at 00:02 in a child | settled rows; never in the loop | fd_live_source.py:111-113, LESSONS 7 |
| A4 | roster as a release file | no live publisher exists | STEP1 surprise 6 |

## 18. Words: roll (the in-loop day change), seal (the child's write of day D into OWN_DAYS), OWN_DAYS (live_inputs' own day store), WARM/COLD (START_V2 sec 4).

## 19. Risks, open questions
- O1 seed: the context families need 39 past days (ctxp_windows_v1.py:17) and the coin carry all history; own exports start 2 Nov. A one-time frozen copy (RELEASE, history/) of the needed lab_days parts and the 31 Oct carry, or 39 days of NO_HISTORY? the owner/STRATEGY.
- O2 roster: who places next week's ROSTER_<monday>.csv in a live location before Monday 00:00Z (today only F/knowledge/roster, also used by live_layer)?
- O3 is CTXPROD's first-known carry rollable one day at a time with its released functions (no such call found yet)? CTXPROD owner.
- O4 where a shared Live library lives (ll_dayroll_v2). STRATEGY.
- O5 the equal gate window for a live_inputs behaviour edition (GATES allowed window ends 2026-07-31; live exports exist from 2 Nov).
- O6 keep archives into ${DATA_DRIVE}/research/current/live_exports (a research-named path for live's own data).
- Risk: holding D-1 in RAM may exceed N2 (measure).

## 20. Release checklist: not started (step 13).

## V0_14_1: restart self-fill and typed storage
Each runner starts its loop at the minute after its own newest published row of the day (ll_selffill_v1), so a restart leaves no hole: the missed minutes are ticked by the same code, known late. Each fh() is ll_store_v1.TeeFile: the lines go to the text file (until LL_TEXT=0) and to an Arrow IPC part of the hour, sealed into one parquet when the hour has moved on (the recorder's live-part pattern). Inputs unchanged: OWN only (the tool's own export folders).
