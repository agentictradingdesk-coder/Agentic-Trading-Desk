# ARCHITECTURE hl_live_day V1 (QUANT, 2026-10-28). Code hl_live_day_v1.py, settings settings/hl_live_day_v1.json. NOT REVIEWED.

## 1. Shape
One process builds one UTC day D. No HL arithmetic lives here: the tool calls the team's reader and producers as they are, and only
decides WHERE they may write and WHICH days they may touch.

    raw  SEAGATE8/hl_node_data/{node_fills_by_block, misc_events_by_block}/D/0..23.lz4  (+ D+1/0.lz4)
      -> hl_node_read.convert_many(D-1 if needed, D; fills, positions)  -> SEAGATE8/hl_live_cols/<stream>/day=<D>/
      -> build_hl_period_v2.execute(first=last=D, producers=5, validation=full, workers=1, store_root=live)
      -> ${HOME_DIR}/volat_store/live_hl/days/day=<D>/X1.{HLPX,HLLIQX,HLFLOWX,HLPOSM,HLPOSX}
      -> receipts: live_hl/days/receipts/RECEIPT_HL_LIVE_<D>.json and SEAGATE8/hl_live_runs/run_<D>_<stamp>/LIVE_RECEIPT.json
    intel_day_v3 (LiveOverlaySource) reads X1.HL* of D from live_hl/days when present, else lab_days.

## 2. The swap (live_policy, a context manager)
| Released name | Research rule | Live rule (inside the swap only) |
|---|---|---|
| hl_node_read.preflight | A45 window, BLIND law, no output under volat_store or volat_archive | real day, not LOCKED; output = the live cols root or inside a test root; raw folder present; lz4 present; BACKFILL_GATE = RUN |
| hl_node_read.read | law purpose 'research' (BLIND refused) | purpose 'live'; the day must not be LOCKED; the part sha16 check is the reader's own, unchanged |
| input_policy_v2.check_day, build_hl_day_v2.check_day | BLIND law + Sep 2025 to Feb 2026 only | real day, not LOCKED |
| input_policy_v2.check_output, build_hl_day_v2.check_output | no output under any store | the run folder only under the live runs root or a test root, never in the columns root, never existing |
| store_policy_v2.preflight | the store must be lab_days | the store must be the live store or inside a test root; FORMAT.json present; HL families only; an existing part is never overwritten |
| build_hl_period_v2.check, build_hl_day_v2.check_release | release identity must match the pins, else stop | run it; record IDENTITY_OK or the drift text in the receipt; never a stop |
Every replacement is put back in a finally block (also on error). workers = 1, because worker processes would load the research rules.
Research stores (lab_days, research_days, candidate_days, hl_node_cols, hl_cols_rebuild_78fa56c5, hl_cols_extension_20261025, hl_node_data)
are refused as an output, and so is any folder that holds one (settings blocked_roots).

## 3. One day (run)
1. D must be a real day outside locked_ranges (Mar to May 2026), else exit 3.
2. Raw: 24 hour files of both folders for D and hour 0 of D+1, else exit 4 WAIT (--allow-holes builds anyway and names the holes; the reader turns them into HOLE, never 0).
3. Store: all 5 parts there = EXISTS (exit 0, nothing done); some = exit 5 PARTIAL; --rebuild moves them to <store>_aside/day=<D>_<stamp>/ (never deleted).
4. Columns: D-1 (when its raw is complete) and D are converted only when missing, made by another reader version, or with an open tail.
5. Build: build_hl_period_v2.execute for D; then the receipt (parts and their index sha16, conversions, release record, code sha16s).

## 3b. Coins
settings coins = LAB_PART: the coins of lab_days day=D/PRICE (the dashboard's coins; the nearest earlier day within 7 if D's PRICE is not
there yet, else exit 4), written as ROSTER_<D>.csv in the run's rosters folder and passed as ROSTER:<D>, so the producers' own roster
reader and alias map (BONK -> kBONK, ...) apply. The research HL parts use the same 52 lab coins. 'ROSTER:AUTO' (the week's roster) also works.

## 4. Proof (gate)
gate --day D --test-root T --compare-root lab_days [--cols-root C]: builds D into T/days (converting into T/cols unless C is given, read
only), then compares, part by part, every reading's k, o, e and v (w for the Q01 word) with lab_days, NaN equal to NaN; codes or coins
present on one side only count as different. A reason-code difference between two EMPTY reasons is reported as a relabel (VALUES_EQUAL, exit 0), anything else DIFFERS (exit 6); --coins REF
builds on the reference's own coins. RESULT 28 Oct (J20263235): A and B both EQUAL, all 5 parts, every array, 52 coins (A 65 s build;
B conversion of 2 days about 2 min, build 93 s). Gate A: 10 Feb 2026 from hl_cols_rebuild_78fa56c5 (build only).
Gate B: 22 Oct 2026 from raw (convert + build; lab_days was built 26 Oct from the extension columns of an older reader version).

## 5. Run
Runner jobs only. Daily (LAYERS): hl_node_sync_v1 --day D and --day D+1 (hour 0), then
  cd team/RESEARCH/tools/hl_live_day && python3 -B hl_live_day_v1.py run --day D
then intel_day_v3 for D. Exit: 0 BUILT/EXISTS, 1 FAILED, 3 REFUSED, 4 WAIT (retry next tick), 5 PARTIAL.

## 6. Known limits
The release identity of the HL producers drifts from today's lab3 (recorded, proved by the gates, re-pin is LAB1's). Validation full every
day (no weekly trust). One worker. The live store is not reviewed and not for research. D needs D+1 hour 0, so D is ready after about 01:00Z.
