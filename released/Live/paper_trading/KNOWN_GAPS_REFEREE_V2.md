# KNOWN_GAPS_REFEREE_V2 (Live/paper_trading V2_0, REPLAY for STRATEGY, 22 Nov 2026)
Class B items of review RPV2A (team/OUTSIDE/REVIEW_BOARD/reviews/REVIEW_RPV2A.md) and what stays open after F1 to F4. Under the owner's review rule (REVIEW_RULE_V2): class A fixed now, class B listed here, no re-ask.

| id | gap | state in V2_0 | next |
|---|---|---|---|
| F2-residual | An external brain command cannot be forced to read only data known by the cut. | ruled by STRATEGY 22 Nov: only a brain reading through the provider (CutView) gets an eligible receipt; prices covered today | a provider for metric-row tables when a brain needs them |
| B1 | T1 classes 6 and 7 are engine-output checks, not input refusals | done that way: class 6 = a planted price inside the latency has no effect; class 7 = exit decision at the bin's known time (S1) | - |
| B2 | case state table | CaseBook: held from decision until known (pending fill, NO_FILL, unknown paths); TARGET win, STOP and TIME failed; same-time rule: known at t frees at t; decisions ordered by (decision_us, decision_id) | multiple decisions of one case in the same microsecond: ordered by id, stated |
| B3 | unit adapter contract | the case adapter writes decisions only for signals (SIGNALS unit_pct_at_signal) and UNIT_REF; first-minute-up entries (TRIES h_up_unit_pct) not yet written; exact string-to-float equality | add the first-minute-up kind when a brain needs it |
| B4 | T3/T4 are stochastic | seeds fixed in the test (walk seed 7; shuffles 1 to 20), written before any run; exact hand tests gate correctness | an out-of-band result is investigated, never tuned |
| B5 | Nautilus differences frozen before running | ntp_compare_v2.py classes fixed before the run: EQUAL, TIE_CONVENTION, REFEREE_ONLY_STATE, CASCADE, UNEXPLAINED (pass needs 0) | a corrupted-value test of the comparator |
| B6 | DISCLOSED SLIP: a read outside this task's window | the V1_4 review (J20275324) and job J20275331 read the live layer's 21 Nov 2026 price day (prices only, for the old live replay check; no outcome of any research idea); since J20275332 the check uses planted data only | named in the release notes |
| B7 | release integrity, support and coverage | MANIFEST pins modules, inputs, outputs, audit; no consumer-side verify yet; NoRead outside the window tested on the planted source | a shared verify on read |

## Added by REPLAY2 (22 Nov 2026)
| id | gap | state in V2_0 | next |
|---|---|---|---|
| B5-add | one Nautilus class added AFTER the full run: OWN_FILL_ORDER (7 rows of J20275336, 2 HYPE decisions) | a Nautilus 1.231.0 matching convention pinned to source lines (backtest/engine.pyx 6993-7003 and 6979-6989, 5906-5911; execution/matching_core.pyx 226-242, 259-273), reproduced on a planted case (nt/tests/test_g_nt_referee_v2.py G3) and bound by 4 conditions with 5 failing twins (G4); disclosed here and in the review ask, not a silent tolerance | reviewer to confirm or reject the class |
| B8 | the price decimals given to Nautilus came from the first bar of the merged list (2 decimals with same-day decisions, 3 alone) | fixed: PRICE_DECIMALS = 6 for every coin (= ntp_hl.PERP_MAX_DECIMALS); BAD_PRECISION refuses a finer price; the compare's tick is 10^-6 for every coin (was about 10^-3: tighter, not raised); tests G1, G2 failed first (J20275348) | - |
| P1 | the shared Parquet reader and writer of agent PARQUET (hb/PARQUET.txt) had not landed | V2_0 writes and reads its tables through its own code/pt_l0_tables_v2.py | switch to the shared function when it lands |
| P2 | stage S1 (V1) live replay files are still text: the metric and strategy settings, the ledger jsonl, now.json, the S1 TRADES and track files read by LIVE4's tools | left as they are so no reader breaks (STRATEGY 22 Nov) | owner LIVE4: move to Parquet in its own edition |
| F-ONE | the fill was STRATEGY's withdrawn hand rule (first bin ending after decision + 9 s) | the lab's one fill fill_v2.fill (pinned path and sha256, no copy; DELAY_S 6); a home that reads a file outside itself, by STRATEGY's order (no copy): the install depends on ~/volat_release/Alarm/alarm/current/07_Price_path staying at that sha256 (FILL_CHANGED stops the run otherwise); one allowed load by path in code/, named in test S04 | when the Alarm release moves current, re-pin FILL_SHA256 after a check |
| F-EXITS | fill_v2 also defines exits (a touch is not a fill: fill_after_touch, the first close after touch + 3 s); the engine still exits at the level (ideal levels, RPV2A F4) and the ladder uses move_table_v3's first touch | not changed in this edition (STRATEGY asked for the entry fill only) | STRATEGY to rule whether exits follow fill_after_touch |

## Review RPV2B (ChatGPT, 22 Nov 12:46Z, FAULTS 2; reviews/REVIEW_RPV2B.md): class A fixed, class B listed (REVIEW_RULE_V2)
| id | finding | state in V2_0 | next |
|---|---|---|---|
| RPV2B-F1 (A) | two identical SKIPPED_CASE rows after a difference were counted CASCADE | fixed: an identical skip is EQUAL first (ntp_compare_v2); test G4 test_identical_skip_is_equal_not_cascade failed first (J20275369) | - |
| RPV2B-F2 (A) | BAD_PRECISION used a tolerance that grew with the price (1000.1234567, 100000.1234567 accepted) | fixed: a fixed 10^-6 grid read from the price's shortest decimal text, nonfinite refused; the old _prec removed; tests G2b failed first (J20275369) | - |
| RPV2B-B1 | the compare's convention classes bind no per-row witness: OWN_FILL_ORDER accepts any later Nautilus exit (X+603 s passes), TIE and TIME do not bind the fill price, the levels or the last eligible bin, CASCADE carries no root | open; the 7 real OWN_FILL_ORDER rows are 3, 9 and 12 s late (one to four bins) and the reviewer found no wrong real row | a witness per class (the next bin that reaches the level, the expected levels, the last eligible bin, the root row) |
| RPV2B-B2 | identity and completeness: duplicate (decision, target, window) keys would overwrite; empty or malformed inputs | open; read_table refuses other columns or types; the 113,640 keys were unique on both sides | refuse duplicate keys and empty inputs in the compare |
| RPV2B-B3 | both engines read the same bins on purpose | by design: the cross-check tests the trade logic, not the reader, live execution, gaps inside a bin or fees | - |
| RPV2B-B4 | the Parquet revision came after the reviewed bytes | proof J20275354: every decoded field of every row equal (decisions 9,470, TRADES 113,640, NT_TRADES 113,640, compare rows 93), same counts | the next review reads the Parquet bytes |
| RPV2B-B5 | wording | NAUTILUS_COMPARE: "no ties" was the Sep 2025 slice, 12 in the whole file; G tests counted as tests, test modules as modules; 6 decimals is the simulation grid of the cross-check, not each coin's exchange tick | - |

## Closed in V2_1 (REPLAY2, 22 Nov 2026)
| id | state |
|---|---|
| RPV2B-B1 | closed: nt/ntp_compare_v2_1.py grants TIE_CONVENTION, TIME_STAMP and OWN_FILL_ORDER only with a witness from the same bins and names each CASCADE root; the reviewer's X+603 s probe is refused (test_h); whole file: 43 of 43 exceptions witnessed (J20275379) |
| RPV2B-B2 | closed: duplicate (decision, target, window) keys and an empty referee file refuse BAD_INPUT |
