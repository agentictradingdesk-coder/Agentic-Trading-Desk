# ARCHITECTURE: paper_trading LIVE_PAPER_TRADING_V2_0 (the research referee); status: CANDIDATE after review RPV2A (FAULTS 4, answered)

From ~/volat_release/Templates/ARCHITECTURE_TEMPLATE_V1.md. Replaces the V1.0 architecture of this home (twin ARCHITECTURE.md.pre_REPLAY_<UTC>); every V1_4 part not named here stays as it is. Scope: SCOPE.md (same folder). Review it answers: REVIEW_paper_trading_V1_4_REPLAY.md (5619f8f8eef998d6).

## 1. Identity
| field | value |
|---|---|
| tool | paper_trading (volat_release/Live/paper_trading) |
| edition | LIVE_PAPER_TRADING_V2_0 (parent LIVE_PAPER_TRADING_V1_4) |
| owner seat | LIVE4; next edition built by REPLAY for STRATEGY on the owner's order |
| reviewers | REPLAY's review of V1_4 (done); ChatGPT on the Claude side's review board (brief step 6); a second seat named by STRATEGY |
| status | DRAFT; no code yet |
| closest released tools | Live/paper_trading V1_4 (this one: engine, fills, track); Strategy/nautilus_recheck V2C.2.3 (Nautilus trade-by-trade pattern); playground exit_replay V0.1 (stop, target, time in units; not released) |

## 2. Purpose and scope
SCOPE.md sections 2 to 4. In one line: a decision file plus the stored 3 s prices in, one row per decision and grid point out, with every clock written and every look-ahead refused.

## 3. Requirements
### 3.1 Functional
| id | must | test |
|---|---|---|
| F1 | admit a decision row only when known_at_us, unit_known_at_us and selection_end_us are all <= decision_us, and the row is integral, unique, in window | T1, T2 |
| F2 | refuse a metric row whose known_at is before its own as_of (S1 path and referee) | T1 class 2 |
| F3 | prefix audit: for a brain given as a command, the decisions with t <= c are identical when the brain runs on data cut at c, for every cut c | T1 classes 3, 4 |
| F4 | fill, unit, stop, target, first touch, time exit, cost, net, case rules exactly as SCOPE 5 | T6 |
| F5 | read prices only through lab3.days and lab3.bins with purpose research, inside the caller window, D-1 to D+1 for support | T1 class 8, T6 midnight |
| F6 | S1 live replay output-same as V1_4 except the edition field | T7 |
| F7 | price-exit decisions stamped at the bin's known time | T1 class 7 |
### 3.2 Non-functional
| id | need | target |
|---|---|---|
| N1 | full research population | <= 600 s, <= 2 GB peak (SCOPE 10) |
| N2 | units | <= 120 s, nothing written inside the home |
| N3 | same output | same inputs, same bytes (MANIFEST excluded fields: run stamp only) |

## 4. Context
```
 decision file (any brain) --+                                   +--> run folder (ADMITTED, REFUSED, TRADES, SUMMARY, MANIFEST)
                             +--> [ L1 admit -> L5 referee ] ----+
 lab_days PRICE (research) --+        (L2 lab3 reader)           +--> nt/ cross-check (same file, same bins) -> NAUTILUS_COMPARE
```

## 5. Data
### 5.1 Inputs
| input | format | reader | months | checked |
|---|---|---|---|---|
| decision file | Parquet (pt_l0_tables_v2 schema: times int64, unit_pct float64, rest strings; a text file refuses BAD_HEADER), columns: decision_id case_id coin decision_us known_at_us unit_pct unit_known_at_us selection_end_us side score source | L1 pt_l1_decisions (new) | Sep 2025 to Mar 2026 | every column typed; refusals section 6.5 |
| PRICE bins | lab3 edition 3 BIN part (te, px, hi, lo; one frame a coin), ${HOME_DIR}/volat_store/lab_days/day=<D>/PRICE | lab3.days.Days(root, 'research') and lab3.bins.read_bins, pinned copies tree/team/LAB3/code/lab3 (days d394a80cc0c896db, bins f5c0f9a5f9cb8537) | 10 Sep 2025 on; window setting stops at 20260331 | block sha16 by lab3; coins_missing typed NOT_LISTED |
| case list | ALL_SET_V1.tsv (n, case_id, coin, start_utc, end_utc, ...) | L1 case loader, rows with start day < 20260401 only | Sep 2025 to Mar 2026 | unknown case_id refused |
### 5.2 Outputs
SCOPE 7 and 12 (Parquet: ADMITTED, REFUSED, TRADES, SUMMARY; MANIFEST.json). Every TRADES row carries decision_us, known_at_us, fill_te_us, fill_known_us, exit_te_us, exit_known_us, reason, net_units.
### 5.3 Time (one clock)
Events in time order: a PRICE bin at te + KNOWN_LAG_US; a decision at decision_us. A decision fills by the lab's one fill: fill_v2.fill of the released e_fill (pinned path and sha256, never copied) at decision + DELAY_S (6 s), called as the entry ruler calls it: the first 3 s bin whose LAST TRADE is strictly after decision + 6 s + 3 s (fill_v2's own delay), at its close; STALE, NO_FILL (60 s), GAP (40 s), NO_DATA give no fill (STRATEGY 22 Nov 2026; the earlier 'first bin ending after decision + 9 s' was STRATEGY's hand rule, withdrawn). An exit is resolved by a bin and known at that bin's known time. The case rules act at an exit's known time, never earlier.
### 5.4 Empty values
| case | row |
|---|---|
| fill_v2 gives STALE, NO_FILL, GAP or NO_DATA | that reason, no trade; known_at = t_d + DELAY_S + fill_v2's own delay (3 s) + its wait (60 s) + KNOWN_LAG_US |
| a gap between bins longer than HOLE_S before resolution | reason PATH_HOLE, net empty, known_at = the bin after the gap |
| a support day outside the window or not built | reason SUPPORT_UNAVAILABLE, net empty |
| a decision while the case holds a position or is stopped | reason SKIPPED_CASE (BUSY, WON, TWO_LOSSES), net empty |
EMPTY is never 0.

## 6. Design
### 6.1 Layers (calls go down only; S01 structure test extended)
| layer | module | holds | new or changed |
|---|---|---|---|
| L0 | pt_l0_base | types, Refused, event_key, clock; EDITION read from RELEASE name in one place | changed (EDITION) |
| L0 | pt_l0_tables_v2 | the one Parquet writer and reader of every V2_0 table (fixed types, zstd, dictionary strings; BAD_SCHEMA) | new (REPLAY2) |
| L1 | pt_l1_decisions_v2 | decision file loader and admission (F1); case loader | new |
| L2 | pt_l2_inputs | V1_4 SealedDaySource (live) with the STAMP_BEFORE_ASOF refusal per row | changed |
| L2 | pt_l2_research_v2 | ResearchPriceSource over lab3.days / lab3.bins; window before every open; NOT_LISTED, HOLE | new |
| L3 | pt_l3_fills | V1_4 fill model (live) unchanged | - |
| L3 | pt_l3_rules | V1_4; Slot.on_bin exit stamped at b.known_us | changed (F7) |
| L3 | pt_l3_units_v2 | fill_at (calls the lab's fill_v2.fill), levels, walk (THE first touch, importable by other tools: agent CURVE), net_units (one definition each, SCOPE 5) | new |
| L3 | pt_l3_case_v2 | case rules per grid point (held from decision until known) | new |
| L1 | pt_l1_cases_v2 | the case adapter: reference decision file and UNIT_REF from the case homes | new |
| L5 | (in pt_l5_referee_v2) | table writers through pt_l0_tables_v2, MANIFEST (sha16 of outputs, modules, settings, inputs) written last | new (no separate L4 module) |
| L5 | pt_l5_referee_v2 | Referee(decisions, source, grid).run(); CLI referee and audit | new |
| L5 | pt_l5_engine | V1_4 live engine, VERSION from L0 | changed |
### 6.2 The prefix audit (F3)
audit (pt_l5_referee_v2.py audit --brain-cmd --decisions --opportunities --window --seal-day --out): the referee runs the brain once with all data, then once per cut c of the OPPORTUNITY schedule (every moment the brain could decide, fixed before selection, every cut, no cap; RPV2A F2), each time with the price window ending at c; any decision with t <= c that differs (added, removed, changed side, unit or time) refuses the whole file: SELECTION_NEEDS_LATER_ROWS, with the first differing row. This catches "top k of a month" and "best of a case" without trusting any column. The audit writes AUDIT.json (verdict, decisions sha16, brain command, opportunities sha16); referee --audit-receipt checks it against the decision bytes (AUDIT_MISMATCH, AUDIT_FAILED) and only then marks the run eligible_for_research_money (RPV2A F1). Residual: KNOWN_GAPS_REFEREE_V2.md F2-residual.
### 6.3 Quantity register
SCOPE 5 is the register; each line names the one function that computes it (pt_l3_units_v2 and pt_l3_case_v2); a structure test asserts no second definition (grep for the formulas outside those modules).
### 6.5 Refusals (REFUSED <CODE>, exit 2 for the run; per row in REFUSED.parquet)
Run level: AUDIT_MISMATCH, AUDIT_FAILED, BAD_SETTINGS, OUTSIDE_WINDOW (a window end on or after 20260401 or after law.py), BAD_HEADER, AUDIT_FAILED (SELECTION_NEEDS_LATER_ROWS). Row level: UNIT_MISMATCH, NO_COST, STAMP_AFTER_DECISION, UNIT_AFTER_DECISION, SELECTION_AFTER_DECISION, STAMP_BEFORE_ASOF, NONINTEGRAL_TIME, BAD_SIDE, BAD_UNIT (not finite or <= 0), DUP_ID, UNKNOWN_CASE, COIN_MISMATCH, DAY_OUTSIDE_WINDOW.
### 6.7 Same output every time
No wall clock in outputs except the run folder name and MANIFEST's stamp; rows sorted by (decision_us, decision_id, target, window); floats as repr.
### 6.8 Extension
A new exit grid point: a settings value (TARGETS_U, STOP_U, WINDOWS_MIN), no code. A new entry kind: none needed; every brain writes a decision file.

## 7. Interfaces
`bash paper_trading.sh referee <settings> <decisions.parquet>`; `bash paper_trading.sh audit <settings> <brain command file> <first> <last>`; check, units, replay, release as V1_4. TOOL.json lists every argument and code.

## 8. Implementation
Python 3.11 (/Library/Frameworks/Python.framework/Versions/3.11/bin/python3) with numpy and pyarrow; nt/ on ${HOME_DIR}/volat_env/nautilus_v1/bin/python (version read from the venv, not memory). lab3 pinned copies already in tree/ (VENDOR.tsv); law.py copy c54e24bdd9b0debe is the seal inside lab3.days.

## 9. Where everything is placed
Dev home team/LIVE4/homes/paper_trading: code/ new modules with _v2 names; tests/ new suites test_referee_plants_v2.py, test_referee_hand_v2.py, test_referee_null_v2.py, run_mutants_v2.py; nt/ referee strategy (section 12 T8). Outputs only under OUT (for REPLAY: ${DATA_DRIVE}/playground/PG20261113_situations/CASES/0_running/PLAYBOOK/REPLAY_ENGINE/runs).

## 10. Settings (new keys; V1_4 keys unchanged)
| key | meaning | default in the example |
|---|---|---|
| RESEARCH_DAYS | the research lab_days root | ${HOME_DIR}/volat_store/lab_days |
| WINDOW_FIRST, WINDOW_LAST | the caller window, YYYYMMDD; LAST must be < 20260401 (refused otherwise) | 20250901, 20260331 |
| DELAY_S, FILL_CODE, FILL_SHA256 | the lab's one fill: decision + DELAY_S into fill_v2.fill (pinned path and sha256; STRATEGY 22 Nov) | 6, the released fill_v2.py, 8d166ddc...2151 |
| HOLE_S | a hole is a gap longer than (bins exist only where trades happened) | 60, 300 |
| TARGETS_U, STOP_U, WINDOWS_MIN | the grid | 1,1.5,2 / 1 / 15,30,45,60 |
| COSTS | the cost table (cost_bp of row hour_utc ALL, read with read_costs, here tree/tools/costs/cost_table.py) | COSTS_PER_COIN_V4.tsv of Alarm/alarm/ALARM_V1_22_1 (906f6d3b3403944c) |
| CASES_DIR, CASE_LIST | the case homes and ALL_SET_V1.tsv for the cases command | WDBLACK PG20261113_situations |
| CASES | the case list | ALL_SET_V1.tsv |

## 11. Running it on the Mac
Runner jobs (Q_FAST for units and audits, one job for the full population by the checker), nice 10, TMPDIR under OUT/tmp, normal disk priority (runs under 10 minutes), declared WRITES_MB and MEM_MB from a measured small run.

## 12. Tests
SCOPE 8 (T1 to T8), written before the code, planted data in seconds; T7 and the full population as runner jobs; mutants on changed files only. T8: nt/ referee strategy on NautilusTrader's BacktestEngine fed with bars made from the same PRICE bins (one 3 s bar a bin, close = px, high = hi, low = lo, open = the previous px), a market order at the bar of the lab's one fill (fill_v2.fill at t_d + DELAY_S, the same bin as the referee), a bracket stop and target; conventions compared and written: Nautilus fill price on bars, its intrabar path, tie handling. Reuses the released Strategy/nautilus_recheck structure (P1 to P5 diff lines) rather than a new compare.

## 13. Release and install
volat-release procedure; the install and the move of current wait for the owner's yes. Not done by REPLAY.

## 14. Operations
Finite command; terminal line REFEREE DONE with counts or REFUSED <CODE>; a home ledger line per run (V1_4 ledger kept).

## 15. Safety
Paper only. No keys read. No month from April 2026 opened (window refused before any open; law.py inside lab3 is the seal behind it).

## 16. Documents of the tool
README, TOOL_CARD, TOOL.json, DATA_DICTIONARY (new outputs), CHANGELOG (newest first, V2_0 line), SCOPE, ARCHITECTURE, REGISTER (P12: referee a brain), Live/AGENTS.md row updated through its owner.

## 17. Decisions
| id | decision | why |
|---|---|---|
| D6 | the referee reads prices only through lab3.days and lab3.bins (pinned), not the home decoder and not the path pickles | one reader per store; the seal; review fault 6 |
| D7 | the unit comes in the decision file, never computed here | one definition per quantity; the unit is the brain's |
| D8 | a tie in one bin is a stop | brief gap c |
| D9 | the prefix audit is the guard against selection leaks; the selection_end column is the cheap first line | a column can lie; a rerun on cut data cannot |
| D10 | the S1 live path stays (output-same) | LIVE4's live users; replay and live parity of V1_4 |
| D11 | outcomes per grid point, case rules per grid point | no grid point borrows another's outcome |

## 18. Words used
decision time, inputs known time, selection end, fill, unit, stop, target, first touch, time exit, cost, net, grid point, case rules: SCOPE 5.

## 19. Risks, open questions
| id | item |
|---|---|
| Q6 | unit source: answered (SCOPE 5), adapter refuses UNIT_MISMATCH |
| Q7 | case rules per grid point: answered (SCOPE 5) |
| R1 | a brain that is a file, not a command, can only be checked by its columns: such a file is marked AUDIT_NOT_RUN in MANIFEST and SUMMARY |
| R2 | the fill is fill_v2's: the first close whose last trade is after t_d + DELAY_S + 3 s, so no trade at or before that instant fills (STRATEGY 22 Nov) |
| R3 | bins of the research store are known at te + KNOWN_LAG_US like live bins: the live cap, not a measured research clock |

## 20. Release checklist (ticked with evidence before current moves)
- [ ] T1 to T8 pass (receipts) - [ ] full population within N1 - [ ] two reviews on the same sha16s - [ ] documents recut (volat-release gate) - [ ] the owner's yes

V2_1 (REPLAY2, 22 Nov 2026): the compare nt/ntp_compare_v2_1.py grants each Nautilus convention class only with a witness read from the same bins (pt_l2_research_v2) and names each CASCADE root (review RPV2B B1, B2).
