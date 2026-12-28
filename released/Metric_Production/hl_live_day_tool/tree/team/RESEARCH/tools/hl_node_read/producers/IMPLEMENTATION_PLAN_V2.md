# Hyperliquid producer implementation packages

Owner confirmed 24 October 2026: implement changes using tool-design, tool-testing and producer-design; prove meaning, computation and raw traceability per metric; integrate checks in LAB4's existing lab tool.

Author: OX-DATA. Independent reviewers are not yet assigned; no self-approval. Architecture: ARCH_SUCCESSOR_V2.md. Original converter remains pinned and running separately.

## Delivery commitment, recorded 2026-10-24T14:24:05Z

Owner requests tight explicit package deadlines and correct completion. Candidate-ready target: **2026-10-24 15:40 UTC / 17:40 Europe/Berlin**. This is the engineering forecast, not an invented independent approval. OX-DATA owns every implementation package. Independent reviewer for each remains UNASSIGNED. Critical path: definition cleanup -> complete public workflow -> raw/stored checks -> LAB4 integration -> final-version acceptance -> pinned delivery. One numerical job at a time; briefly stop and reliably resume our conversion for bounded tests. No monthly producer build in this delivery.

| Package | Deliverable / done when | Dependencies | Next action | Due UTC (Berlin) / ETA | Current state | Evidence |
|---|---|---|---|---|---|---|
| WP1 | Existing41 and11 additions enumerated; scope fixed | none | Reuse inventory; no new features | COMPLETE | DONE | DATA/producer_review_20261024/METRIC_COVERAGE.tsv; PROPOSED_METRICS.tsv |
| WP2 | Every meaning, input, clock, empty rule and output path agrees with implementation; validators pass | WP1 | Remove obsolete reader/card claims; distinguish unsigned from untested | 14:40 (16:40) | ACTIVE;23 structurally valid cards, semantic cleanup pending | DATA/producer_build_20261024/cards_final.json |
| WP3+WP4 | Repairs and additions exposed through one reusable producer workflow, no per-input edits | WP2 | Complete input preparation/day adapter and remaining quality contract | 15:00 (17:00) | Candidate kernels implemented; workflow incomplete | tests/test_successors_v2.py; ARCH_SUCCESSOR_V2.md |
| WP5 | Per-reading computation/raw/meaning evidence with limits and positive comparisons; second supported input | WP3+WP4 | Run different day/coin through same command; finish explicit meaning checks | 15:10 (17:10) | Two BTC raw windows and stored/raw comparison PASS; full closure pending | DATA/producer_build_20261024/raw_first, raw_active, raw_stored |
| WP6 | Existing LAB4 planner consumes routes; actual store checker and required faults proven | WP5 | Add route supplement and demonstrate one generated job; preserve NOT_CHECKED states | 15:20 (17:20) | Checker implemented;26 regression tests PASS; routes pending | DATA/producer_build_20261024/checker_regressions.txt |
| WP7 | Final public workflow preserves values/quality/clocks; bounded runtime and affected regressions pass | WP6 | Final executable replay, carry/boundary and performance checks | 15:30 (17:30) |52 values+5 quality companions roundtrip PASS; final version pending | DATA/producer_build_20261024/roundtrip_v2.json |
| WP8 | Pinned candidate manifest, release check, manual and gap/reviewer handoff | WP7 | Check dependency releases early; finalize exact hashes and honest readiness | 15:40 (17:40) | PENDING; approval unavailable, never self-granted | Candidate release/manual to be linked here |

Checkpoint no later than 14:29 UTC, then at most five minutes during critical work. Report a threatened/missed target with the observed cause, corrective action and revised forecast; preserve this original target. Completion requires all in-scope MUSTs resolved. External review is separately pending and cannot be assigned a fabricated completion time.

### Actual checkpoint, 14:59 UTC / 16:59 Berlin

The tables above retain the original forecasts and earlier states. Current authoritative status:

- WP2 missed14:40 because inherited descriptions still named the old reader, mappings and algorithms. Revised14:59 evidence:23 current unsigned cards validated,52 explicit definition/clock/empty/source bindings in CARD_BINDINGS_V2.json. Historical stress/thin-coin trial plans retained as unrun, never relabeled PASS. Structural and author semantic checks complete; independent interpretation approval remains open.
- WP3+WP4 public workflow implemented before15:00. Full BTC day17.47s; BTC+ETH day33.59s, peak2.69GB. Earlier60s timeout and WORD overflow are retained failed attempts. Continuous numeric ages/counts now use numeric companions; a new price diagnostic alias preservation regression is being closed before final freeze.
- WP5 ACTIVE, still due15:10. Raw comparisons cover all52 on BTC ordinary/active and ETH second-day windows. Two short-side concentration readings have only empty raw cases so far; selecting the first eligible short-side forced event without outcomes to close that gap. Final card hashes are now bound in checker receipts.
- WP6 route supplement is consumed by the existing planner successor:156 code/check rows, one job, no unrelated archive lookup. Final-version regression still due15:20.
- WP7 latest completed canonical roundtrip11.81s; final-version replay and affected regression remain due15:30.
- WP8 manual, candidate manifest and honest handoff remain due15:40. No independent approval deadline is invented.

### Actual checkpoint, 15:10 UTC / 17:10 Berlin

- WP5 development raw proof is complete within its deadline: all52 readings now have a valued raw example across the declared ordinary, long-liquidation, short-liquidation and second-input cases. `raw_short_stored_v3` passed11.21s;39,480 nonzero funding rows have the expected amount sign against position times rate. Domain checks are not independent-person semantic approval. Exact final-release replays remain WP7.
- WP6 integrated routes and discrimination tests are implemented;134 tests passed7.30s at release revision2. Two additional orchestration tests now plant write failure/interruption, preserve partial attempts and require a fresh retry root. Final suite revision3 is running. Revision changes are confined to tests; runtime hashes are unchanged and earlier manifest identities are preserved.
- WP7 final public BTC day passed17.54s. Final two-coin input, deterministic replay, quality roundtrip and raw-to-store checks are next. Due15:30 unchanged.
- WP8 manual is written and the101-file candidate manifest passes release.check. Final evidence/handoff due15:40 unchanged. No shared-store adoption or independent approval is claimed.

| WP | Deliverable and acceptance | Status at plan checkpoint |
| --- | --- | --- |
| 1 | Inventory all41 existing outputs and proposed additions; classify overlap and distinct questions; bind real inputs | Existing coverage complete; extension codes provisional |
| 2 | Current architecture/interface and new card editions; producer/card index validator zero problems; explicit scopes, clocks, missingness and limitations |23 cards validate; semantic cleanup pending |
| 3 | Repair HLR-03..09/HPR-01..03; add missing hourly positions; discriminate every known failure with regression | Successor code drafted, not accepted |
| 4 | Account liquidation concentration; counterparty opening/closing; starting exposure of hit accounts; fixed-cohort change; separate reconstruction quality receipt | Code drafted; contract/tests pending |
| 5 | Per-code meaning, independent arithmetic, raw provenance and time/coverage checks; exact hashes, counts, planned population and receipts |52 readings agree in two raw windows and one canonical stored/raw sample; other acceptance still pending |
| 6 | Reusable checker under LAB4; routes consumed by existing weekly_build; selected day/coin; deliberate value/clock/EMPTY/late-input/missing-day/missing-row faults all prevent RELIABLE | Existing ARCH_DAYCHECK_V3 and route schema inspected; integration pending |
| 7 | One documented input workflow; canonical writer/reader and quality roundtrip; determinism; small actual-input acceptance; runtime; scoped recovery semantics | Canonical52reading+5quality roundtrip PASS10.94s; stored/raw PASS9.59s; full workflow still pending |
| 8 | Exact candidate release manifest; release.check; affected final suite; README, gap table and handover; separate independent approval | Pending |

Per-metric proof is not satisfied by a family-wide PASS. Every code has its own computation, meaning and raw/coverage verdict. ROUTED means callable, not proven. Positive compared counts and full declared sample coverage are required; no data, missing history or unavailable reference is NOT_CHECKED. Independent raw projection must not import converter/producer arithmetic. Existing exact-vintage converter receipts can be linked as provenance, but are not a substitute for a raw-to-metric spot check where that is the claim.

Bounded checks run serially, one numeric thread, under priority and the strict gate. Start with one real coin/window, then add only cases needed to cover the contract (including an active liquidation case, position snapshot, missingness and day edge). No outcomes; no March-or-later producer values. Candidate code may be developed with unavailable reviewers, but no shared candidate-store publication, global register change or trading adoption is claimed before the required release approvals.

Final report must identify completed packages, unresolved in-scope defects and unavailable external approvals separately. Do not call this delivery complete from synthetic tests or the first six-aggregate check alone.

### Owner scope additions, 2026-10-24T15:29:33.547610+00:00

Original15:40UTC candidate target retained above; revised16:10UTC/18:10Berlin. New scope:52-row compliance TSV with input/output locations; individual producer/metric commands through existing launcher; verified staging lifecycle; candidate catalogue discovery; skills updated from test evidence. OX-DATA owns all.

| Package | Due UTC (Berlin) | Acceptance |
|---|---|---|
| Command/dataflow |15:45 (17:45)|Selection, rolling staging, readback, cleanup and failed-attempt retention tested|
| Checklist/discovery |15:50 (17:50)|52 complete rows;11 additions discoverable; paths/commands verified|
| Final acceptance |16:00 (18:00)|New exact freeze, full affected suite and actual input trials|
| Skills/handoff |16:10 (18:10)|Evidence-backed lessons and skill requirements; honest unsigned handoff|

Independent research/LAB1/outside review remains UNASSIGNED, separate from engineering deadlines. No shared-store promotion.

### Engineering closure 2026-10-24T15:51:50.934077+00:00

All four added engineering packages complete before the revised16:10UTC/18:10Berlin target. Final revision7 `5471fc7fc77f7468` passes152 tests and final two-day/two-coin CLI build.52 rows/11 additions/156 routes validated. Authoritative delivery/evidence and remaining independent-review/operator-trial/adoption gates: ${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/team/RESEARCH/tools/hl_node_read/producers/DELIVERY_V2.md. Original forecasts and failed attempts above are retained.
