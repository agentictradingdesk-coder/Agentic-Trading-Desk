# CHANGELOG: Live/paper_trading (newest first; reordered in V2_0)

## V2_1 (22 Nov 2026, REPLAY2 for STRATEGY)
- Each exception of the second engine now checks its row's evidence (RPV2B-B1). nt/ntp_compare_v2_1.py (a new file; ntp_compare_v2.py kept): every convention class is granted only with a witness read from the same bins (pt_l2_research_v2); CASCADE names its root; duplicate keys or an empty referee file refuse (BAD_INPUT, RPV2B-B2). Tests nt/tests/test_h_witness_v2_1.py (10; failed first J20275378). Whole file on the J20275362 receipts (J20275379): PASS, the same counts, all 43 exceptions witnessed (TIME_STAMP 24, TIE 12, OWN_FILL_ORDER 7), 48 CASCADE with their root, 0 UNEXPLAINED.

## V2_0 (22 Nov 2026, REPLAY for STRATEGY; installed 22 Nov 2026 with the owner's yes, J20275374)
- Why: an end to look-aheads. The owner asked for one engine with a scope, a design, a review and a proper release, and a second engine to compare it with.
- The research referee (SCOPE.md, ARCHITECTURE.md): a decision file in (pt_l1_decisions_v2: refuses a row stamped after its decision, a unit known after it, a selection that ends after it, a day outside the window, a unit that differs from the case tools); the research 3 s prices through lab3 (pt_l2_research_v2, window before every open); fill at the first bin ending after decision + 9 s; targets 1, 1.5, 2 units before 1 unit against, windows 15 to 60 minutes, first touch, a tie = the stop, exit at the level (pt_l3_units_v2); cost = COSTS_PER_COIN_V4 hour ALL via read_costs; case rules per grid point (pt_l3_case_v2); the prefix audit on an opportunity schedule and its receipt (pt_l5_referee_v2); the case adapter (pt_l1_cases_v2). Commands: cases, referee.
- S1 fixes from the V1_4 review: a metric row known before its own as_of is refused (STAMP_BEFORE_ASOF, counted); a price exit is decided when its bin is known, not at its end; now.json names the edition (pt_l0_base.EDITION); units leaves nothing in the home (-p no:benchmark).
- Reviews: REPLAY review of V1_4 (REVIEW_paper_trading_V1_4_REPLAY.md); ChatGPT RPV2A on the design (FAULTS 4, answered; KNOWN_GAPS_REFEREE_V2.md).
- Nautilus cross-check: nt/ntp_referee_v2.py and nt/ntp_compare_v2.py (pattern of Strategy/nautilus_recheck).
- REPLAY2 (22 Nov): step 5 closed, whole file PASS, 0 UNEXPLAINED (J20275349): price decimals 6 for every coin (was the first merged bar; BAD_PRECISION), compare tick 10^-6 (tighter); class OWN_FILL_ORDER, a NautilusTrader 1.231.0 matching convention pinned to source lines, with a planted case and 5 twins (nt/tests/test_g_nt_referee_v2.py, in nt/tests/run_units_v1.sh). Disclosed: the class was added after the J20275336 run (KNOWN_GAPS B5-add).
- REPLAY2 (22 Nov), review RPV2B (ChatGPT, FAULTS 2) fixed: an identical skip is EQUAL, never CASCADE (F1); the six-decimal guard is a fixed 10^-6 grid at every price scale, nonfinite refused (F2); tests failed first (J20275369); class B items in KNOWN_GAPS.
- REPLAY2 (22 Nov), STRATEGY: "Two definitions of the fill cannot both live": the fill is the lab's one fill, fill_v2.fill of the released e_fill (pinned path and sha256, no copy; DELAY_S 6 s; settings DELAY_S, FILL_CODE, FILL_SHA256 replace LATENCY_US and MAX_FILL_WAIT_S); new reasons STALE, GAP, NO_DATA; tests/test_referee_fill_v2.py, mutants G06 (rewritten), G28; Nautilus enters at the same fill_v2 bin. Reference rule: 0 rows changed; 3 real cases equal the entry ruler run (20 of 20).
- REPLAY2 (22 Nov), a rule of the owner (what tools and agents read is never text): every V2_0 table is Parquet through code/pt_l0_tables_v2.py (decision file in, unit ref, opportunities, ADMITTED, REFUSED, TRADES, SUMMARY, AUDIT_DIFFS, NT_TRADES, COMPARE_ROWS; COMPARE_SUMMARY.json); a text decision file refuses BAD_HEADER; tests/test_tables_v2.py, mutants G26, G27. S1 (V1) live replay files stay text (KNOWN_GAPS P2, owner LIVE4).

## V1.2 (1 Nov 2026, LIVE4 V72; TEST)
- The paper node's price: Hyperliquid's l2Book pushes every 5.4 s, 1 coin or 74 (J20265765); bbo about 0.13 s (J20265772). Nautilus still walks the book for size; the track moves the walk's cost onto the bbo at the order (ntp_track.on_fresh). Nautilus' own PnL stays on the old book: the track is the record. Filling on bbo alone left orders half filled in the sandbox (J20265795, J20265799), so not used.
- Reader: metric codes of the METRICS file (for example A01.S.side+1) and bad lines counted, never fatal.
- A partial IOC: an entry keeps its part, an exit sends the rest at the next touch.

## V1.1 (1 Nov 2026, LIVE4 V72; TEST)
- nt/: the Nautilus engine on Python 3.13 (first build V71), the live reader ntp_l2_export + ntp_l2_client on the live export of Live/live_layer, the paper node ntp_node (mode sandbox only: simulated fills on Hyperliquid's public book, no key). Why: team/RESEARCH/plans/PLAN_LIVE_TRADING_LAYER_20261101.md.
- S1 rule A: a coin is free at the exit fill: an entry cross while exiting is decided at once and opens at the exit fill. 36 decisions = Nautilus on 20261031.
- Sandbox fills: fee = the settings' taker rate on both legs (the live instruments carry 0); fill known time never before its decision.

## V1.0 (1 Nov 2026, a LIVE4 helper in the workspace; TEST, NOT REVIEWED; stage S1)
- New tool home (replaces nothing; dec.md "replaces: nothing (new tool)"). Asked by the owner on 1 Nov 2026: paper trading
  with any live metric, built so that new metrics can be added; stages decided 1 Nov 09:28 Berlin (dec.md): S1 here, S2 (sl, tp) and S3 (trail, giveback) as named exit slots.
- code/ by layer, prefix pt_: pt_l0_base, pt_l0_metrics (the metric registry, METRICS.tsv: 16 rows), pt_l1_settings (strategies),
  pt_l2_inputs (one reader interface: sealed day, planted, cut, live stub), pt_l3_rules (cross, the exit registry, the slot),
  pt_l3_fills (fill, fee, slippage, PnL), pt_l4_ledger (jsonl + now.json), pt_l4_track (the strategy track), pt_l5_engine.
- Scope add (asked for by the owner): every row carries strategy_id and strategy_type; the strategy track
  trades_closed.tsv (append-only, deduplicated by trade_id), trades_open.tsv, strategy_summary.tsv; tests T1-T4 (tests/test_track_v1.py).
- Proof: tests/ (planted path exact by hand; planted null within 2 SE of minus the costs; no look-ahead at every cut; registry; round
  trip through the live layer's own lab3 writers; the track; mutants all killed; structure and agent-files guards; path scan);
  `units` replays a planted day twice byte-identical. pyright 0 errors on code/ (Python 3.11 env; docs/receipts/PYRIGHT_code.txt).
- Fixes before ship (LIVE4, 1 Nov, same edition): (a) KNOWN_LAG_US, a required setting: a PRICE bin (and PRICE.* as a metric) is
  known at te + KNOWN_LAG_US in replay and live; the engine steps bins at that time and books fills then; the fill bin stays the
  first whose exchange end is after the decision (ARCHITECTURE.md A2). (b) stale rows are not traded; stale_skipped per strategy in
  now.json and RESULT.txt. Tests: LagByHand, Stale, round-trip stale flags (ROWS and CLOCK); mutants L1-L4, S1, S2.
- Copies: the home kit (Live/feed V1.7's exact copies) and lab3's writer with its imports (Live/live_layer V1.2.2's exact copies):
  VENDOR.tsv, 13 rows, no patch.
