# SCOPE: Live/paper_trading next edition LIVE_PAPER_TRADING_V2_0 (the research referee)
REPLAY for STRATEGY, 22 Nov 2026. Status: DRAFT for review, written before any code. Paper research only: nothing trades, nothing here is called tradable.

## 1. Why (22 Nov 2026)
- The owner asked for an end to look-aheads: one engine that cannot look into the future, with a scope, a design, a review and a proper release, and a second engine to compare its results with.
- The two leaks of 22 Nov in STRATEGY's own counting scripts: picking the top k of a month; picking the best signal of a case. From V2_0 on, no money number of the research is reported unless it comes from this referee.
- The review of V1_4 (REVIEW_paper_trading_V1_4_REPLAY.md, sha16 5619f8f8eef998d6): NOT READY; faults 1 to 9 are the work list below.

## 2. Purpose and user
QUESTION: given a decision file (one row per decision, each with the time it was made and the time its inputs were known), what would each decision have done on the stored 3 s prices, with a stop and targets in units, a time limit, a fixed cost, and the case rules, using nothing that was not known at the decision?
USERS: STRATEGY and every research seat (any brain or rule writes a decision file; no code change); the owner reads the counts; the Nautilus cross-check reads the same file.
NEXT STAGE: the learning system's step 0 (PLAN_LEARNING_SYSTEM_20261122.md 12.8) and every later money count.

## 3. In scope
| # | item | closes |
|---|---|---|
| S1 | Days: replay the research cases of 1 Sep 2025 to 31 Mar 2026 (a list of 1,377 cases of two coins) on the stored 3 s prices, across midnight (day D-1, D, D+1 read for support) | review faults 5, 8; gap a |
| S2 | Decision file as the one entry input; admission refuses a row stamped after its decision, a unit known after its decision, and any selection that needs later rows (declared selection end, and the prefix audit of a brain given as a command, on an opportunity schedule fixed before selection, every cut run). Only a run whose decision bytes carry a PASSED audit receipt (AUDIT.json: decisions sha16, brain command, opportunity schedule sha16) is ELIGIBLE for research money; any other run is EXPLORATORY and its MANIFEST says so (RPV2A F1, F2) | review faults 1, 3; gap b; RPV2A |
| S3 | Exits on the whole curve: targets 1, 1.5 and 2 units, each before 1 unit against, windows 15, 30, 45 and 60 minutes; first touch from the 3 s bins; a stop and a target in the same bin count as the stop | review faults 2, 4; gap c |
| S4 | One definition per quantity (section 5), each with its source | review fault 7 |
| S5 | Prices read only through the one reader (lab3.days.Days(root, 'research') and lab3.bins.read_bins, the pinned copies already in tree/), with a caller window checked before every file open; days on or after 1 Apr 2026 refused | review fault 6 |
| S6 | The S1 live replay of V1_4 stays, output-same, with three fixes: price-exit decisions stamped when the bin is known; the edition written from one place; units writes nothing inside the home | review faults 2, 10, paperwork |
| S7 | NautilusTrader cross-check on the same decision file and the same bins, trade by trade, through the released Strategy/nautilus_recheck pattern | review fault 9; brief step 5 |

## 4. Out of scope
- Finding, ranking or tuning any rule, brain, threshold or exit; the referee reports what a given file does. No best exit is picked.
- Any month from 1 Apr 2026 on (refused, not read).
- Real orders, live sandbox nodes (nt/ntp_node stays as in V1_4, untouched).
- Resting (maker) orders, funding, size and account (size_rule, maker_fill are other tools).
- Computing a unit, a score or any metric: these arrive in the decision file with their own known_at.

## 5. One definition per quantity (each one place in code; source named)
| quantity | definition | source |
|---|---|---|
| minute label | a minute named HH:MM is the minute that ENDS at HH:MM:00 UTC | STRATEGY hand rule (brief "What exists") |
| decision time t_d | the decision_us column of the decision file (whole us, UTC) | this scope |
| inputs known time | known_at_us column: the latest known_at of every input the row used; must be <= t_d | this scope |
| selection end | selection_end_us column: the latest time of any row a ranking, top k or best-of used; must be <= t_d | this scope (the two 22 Nov leaks) |
| fill | the lab's one fill: fill_v2.fill of the released e_fill (pinned path and sha256, never copied) at decision + DELAY_S (6 s), called as the entry ruler calls it: the first 3 s bin whose LAST TRADE is strictly after decision + 6 s + 3 s (fill_v2's own delay), at its close; STALE, NO_FILL (60 s), GAP (40 s), NO_DATA give no fill (STRATEGY 22 Nov 2026; the earlier 'first bin ending after decision + 9 s' was STRATEGY's hand rule, withdrawn) | the lab has one fill; ladder/README.md line 16; entry_ruler_v0_2.py line 245 |
| unit | unit_pct column of the decision row (percent of the fill price), with unit_known_at_us <= t_d; the referee never computes a unit. The case adapter fills it from the unit the case tools wrote at the entry's own minute: an entry at the signal uses SIGNALS unit_pct_at_signal (= TRIES h_conf_unit_pct); an entry at the first minute up uses TRIES h_up_unit_pct; a row whose unit differs from that column is refused (UNIT_MISMATCH). The name entry_unit_pct is dropped | STRATEGY 22 Nov (checked by STRATEGY on SOL_case_20250926_1007: equal on every try) |
| stop | fill px x (1 - side x 1 unit) | brief gap c |
| target k | fill px x (1 + side x k units), k in {1, 1.5, 2} | brief gap c |
| first touch | scan bins with te > fill te in te order (the fill bin itself is never a touch); long: stop touched when lo <= stop, target when hi >= target (short mirrored); both in one bin = STOP | brief gap c: "a tie goes against us" |
| exit price (RPV2A F4) | the ideal preplaced-level model: STOP exit_px = the stop level, TARGET exit_px = the target level, exactly, even when the bin's close or low is beyond it (a gap through a level inside a 3 s bin is not modelled: an approximation, named); TIME exit_px = that bin's px | this scope, after review RPV2A |
| time exit | window W in {15, 30, 45, 60} min from the fill te: if neither level is touched by the last bin with te <= fill te + W, exit at that bin's px | brief gap c |
| cost | cost_pct of the coin = cost_bp / 100 of the row hour_utc ALL of COSTS_PER_COIN_V4.tsv (volat_release Alarm/alarm/current/01_Detection/tree/team/RESEARCH/QUANT/receipts, sha16 906f6d3b3403944c; an approximation by its own header), read with read_costs (here: tree/tools/costs/cost_table.py); in units: cost_pct / unit_pct, subtracted once per trade. | the lab's one cost table |
| net | side x (exit px / fill px - 1) x 100 / unit_pct - cost_pct / unit_pct, in units | this scope |
| case rules | one position per case; a win (that grid point's target reached before its stop inside its window) stops the case; a second failed try stops the case; a decision while a trade is open is not a further trade (SKIPPED_CASE BUSY); applied at the exit's known time, separately inside each of the 12 grid points (each grid point is its own replay of the same decision file) | a rule of the owner: stop trying after one successful trade, after a failed one may enter again, 2 failed tries at most; 21 Nov 08:30 Berlin: while a trade is open, entering the same move again a minute later is not counted as a further trade; per grid point: STRATEGY 22 Nov |
| bin known time | te + KNOWN_LAG_US (5,000,000, the live layer's w cap) | V1_4 A2 |
| outcome known time (RPV2A F3) | TARGET, STOP, PATH_HOLE: the resolving bin's end + KNOWN_LAG_US; TIME: the horizon (fill te + window) + KNOWN_LAG_US, never the last bin's own known time; NO_FILL: decision + latency + MAX_FILL_WAIT_S + KNOWN_LAG_US (the last eligible bin could still arrive until then); PATH_END: horizon + lag; SUPPORT_UNAVAILABLE: never known (the case stays held) | research-tool-design 0d(f); review RPV2A |
| case hold (RPV2A B2) | every admitted decision holds its case from its decision time until its outcome or absence is known (a pending fill, NO_FILL and unknown paths included); a trade known at t frees the case for a decision at t; only TARGET is a win, only STOP and TIME are failed tries | two rules of the owner; STRATEGY 22 Nov |

## 6. Inputs and their clocks
| input | reader | clock (known_at) |
|---|---|---|
| decision file (TSV) | L1 decision loader (new) | per row known_at_us, unit_known_at_us, selection_end_us |
| 3 s PRICE bins, research store ${HOME_DIR}/volat_store/lab_days | lab3.days.Days(root, 'research') + lab3.bins.read_bins (pinned copies in tree/, the same reader move_table_v3.price_view uses) | te + KNOWN_LAG_US |
| case list (ALL_SET_V1.tsv, filtered day < 2026-04-01 at read) | L1 case loader | not an input to any decision; names case_id, coin, start and end |
| 3 s path pickles (tmp_tests/strategy_hand/paths/paths_YYYYMM.pkl) | NOT read by the referee (a hand-count cache of the same reader); used once as an outside cross-check in the tests | - |

## 7. Outputs
Run folder under OUT, one per run, never overwritten: ADMITTED.parquet, REFUSED.parquet (row, code, detail), TRADES.parquet (one row per admitted decision x grid point: fill te and px, exit reason STOP / TARGET / TIME / NO_FILL / PATH_HOLE / SKIPPED_CASE, exit te and px, net units, every known time), SUMMARY.parquet (counts by reason per grid point; no ranking), MANIFEST.json (sha16 of every output, every module, the settings, the decision file and every PRICE index read; written last; a run without it is not complete).

## 8. Tests and pass rules (fixed now, before any result; a failure means redesign, never tuning)
| # | test | pass rule |
|---|---|---|
| T1 | 8 classes of planted look-ahead x 5 templates = 40 plants | 40 of 40 refused with their code |
| T2 | the 40 legal twins (same rows, honest stamps) | 0 of 40 refused, and their trades equal the hand answers |
| T3 | no-signal run: random decisions on a planted driftless walk with symmetric levels | mean net within 2 standard errors of minus the cost in units |
| T4 | 20 shuffled-label runs (sides and times shuffled across cases, planted walk) against the bar "mean net > 0 with its 95% lower bound > 0" | at most 1 of 20 passes |
| T5 | one mutant per guard (each refusal code, the tie rule, the latency, the lag, the window, the case rules) | every mutant killed |
| T6 | exact hand answers: first touch, tie, time exit, midnight crossing, hole, no fill | every value equal |
| T7 | S1 live replay output-same on the planted day (synthetic: no live day is read for this edition, RPV2A B6) | byte-equal outputs except the edition field; the intended difference (rows known before their as_of refused) frozen as its own test |
| T8 | Nautilus on the same file and bins | same number of trades and same exit reasons; prices within one tick or a written convention |
The 8 classes: (1) input stamp after the decision; (2) row known_at before its own as_of; (3) top k of a period that ends after the decision; (4) best of a case using later rows; (5) unit known after the decision; (6) fill bin ending before t_d + latency; (7) exit decided on a bin before that bin is known; (8) a read outside the caller window (April 2026). The 5 templates: a HYPE case, a SOL case, two decisions in one case, a decision 2 minutes before midnight, a decision next to a price hole.

## 9. Open points
- Review RPV2A (FAULTS 4): F1 to F4 answered in this edition (sections 3 and 5, tests test_referee_rpv2a_v2.py); B1 to B7 and the residual of F2 in KNOWN_GAPS_REFEREE_V2.md.
- Unit and case rules: answered by STRATEGY 22 Nov (section 5).
- Cost: reconciled (section 5); COSTS_PER_COIN_V4 is an approximation by its own header: a better cost table is a new input, not a second rule.

## 10. Speed and memory budget (written before measuring)
The full research population (1,377 cases, every decision, 12 grid points) through the public command in at most 600 s wall time and 2 GB peak (2 coins; the V1_4 live day of 84 coins measured 7 s and 1.84 GB). A miss blocks the release.

## 11. The provider
A brain whose run counts for research money reads its data ONLY through the engine's provider, which cuts every table at the decision time (rows known at or before t; nothing else reachable): today CutView (code/pt_l2_research_v2.py) for the 3 s prices, used by audit_with_view (code/pt_l5_referee_v2.py). Only that path writes an audit receipt with provider CUT_VIEW; check_receipt refuses any other (AUDIT_NO_PROVIDER), so a brain that read files by itself is EXPLORATORY and never counts. The cut-and-rerun audit stays as the second line. Tests: test_referee_rpv2a_v2.py Provider (a brain asking for later rows gets none) and F1Receipt (test_receipt_without_the_provider_refused); mutants G24, G25. Other tables (metric rows) get their provider cut the same way when a brain needs them.

## 12. File formats: Parquet, binary or agent.json, never text (a rule of the owner)
- anything the engine takes in or hands to a tool or an agent is Parquet, binary or an agent.json file. Documents and reports a person reads (README, SCOPE, the compare report, logs) stay as they are.
- One function writes and reads every V2_0 table: code/pt_l0_tables_v2.py (fixed column types str, int64, float64; zstd; dictionary strings; written to a .tmp then moved; a file with other columns or types, or a text file, refuses BAD_SCHEMA). The decision file has its own writer on top of it (pt_l1_decisions_v2.write_decisions), used by the case adapter, the tests and any brain.
- V2_0 tables in Parquet: the decision file (input; a text decision file refuses BAD_HEADER), the unit reference, the opportunity schedule; the referee's ADMITTED, REFUSED, TRADES, SUMMARY; the audit differences; the Nautilus cross-check NT_TRADES and the compare rows. Receipts and manifests stay JSON (agent.json form).
- Not moved in this edition: the stage S1 live replay files of V1 (read by LIVE4's tools); listed in KNOWN_GAPS_REFEREE_V2.md (P2), owner LIVE4. The shared reader and writer of agent PARQUET replaces pt_l0_tables_v2 when it lands (P1).
- Pass rule (fixed before the change): the planted suites and the Nautilus comparison give the same counts from Parquet as from the text files before.

## 13. The one fill (STRATEGY 22 Nov 2026; added by REPLAY2)
- The lab has one fill, used by every tool, at the minute end + DELAY_S (6 s). Two definitions of the fill cannot both live, so the engine's own first rule is withdrawn.
- The engine imports fill_v2 by path when its bytes have the pinned sha256 (load_fill; FILL_CHANGED otherwise), never a copy; DELAY_S is the one setting; fill_v2's own delay, wait, stale and gap rules are read from it. The Nautilus cross-check enters at the same fill_v2 bin.
- The first touch stays one function (pt_l3_units_v2.walk) that other tools import (agent CURVE).
- Proof: planted tests failed first (J20275355); 3 real cases equal the entry ruler's own run to the bin and price (20 signals, J20275362); the reference rule's 113,640 rows did not change (same reasons, same fill and exit bins).
