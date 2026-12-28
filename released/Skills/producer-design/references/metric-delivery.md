# Metric delivery contract and tested lessons

Owner requirement,24 October2026. Applies when building or changing metrics, including metrics produced by a lab tool. This supplements producer-design and research-tool-design; it does not grant data access, shared-store publication or independent approval.

## The per-metric TSV is a delivery requirement

Keep one UTF-8 TSV, one row per exact metric code. Generate factual fields from the existing card JSONL and evidence receipts. It is a compliance view, not a competing metric registry. Preserve full definitions and warnings. Use PASS, FAIL, OPEN, or justified N/A separately for each obligation; an unexecuted test is OPEN. A family-wide success cannot fill every row with PASS. Every PASS names the sample, executable/release identity and actual receipt.

| Obligation | Required fields/evidence |
|---|---|
| Card | YAML, generated Markdown and agent.jsonl paths; structural/index validation; exact card hash |
| Meaning | Population/entity, unit/sign, interval, formula, intended and forbidden interpretations; worked examples; automatic checks and independent interpretation approval separately |
| Computation | Expected-answer method, counts compared, exact/float tolerance fixed before execution, clocks/EMPTY/staleness agreement, receipt path |
| Traceability | Raw source location and exact names/manifest, required fields and schemas, canonical reader, converted/intermediate inputs and hashes, required history/carry, dependencies, coverage limitations |
| Reusable checks | LAB4 computation, meaning and raw routes; callable checker; correct-answer control and deliberately wrong-answer controls |
| Executed tests | Links to actual runs, input dates/coins/window, positive compared counts, release hashes, failures and superseding evidence; never a test filename alone as proof it ran |
| Producer home | Maintained implementation directory and exact producer file/version |
| Build interface | One copyable command accepting a selected period, producer or metric, coins and output root; disclose required substitutions and dependency work |
| Output location | Actual root and day/part template, metric code within the part, storage format and canonical reader; distinguish intended production home from isolated proof output |
| Discovery | Shared registry/catalogue entry and a successful lookup through the standard discovery command; candidate/adopted state explicit |
| Readiness | Separate code/test status, source availability, independent review, research adoption and live suitability; current limitations and next action |

Use the existing producer launcher. Inspect the in-force command/table and architecture before extending it: the highest version filename is not necessarily adopted. Preserve legacy behavior and make unsupported selectors fail. Per-metric publication must retain its required quality fields and dependencies; disclose family-level internal work rather than promise proportional speed. Do not build another reader, engine or command for each metric.

For input staging, resolve exact required dates/files rather than assume a fixed three-day window. Use the established prepare/authenticate/build/readback/release flow. Keep source originals separate from owned staging copies. Delete only eligible copies whose originals still exist and match; reject source/stage overlap, same inode, missing/changed originals and corrupt copies. Retain staging on build/readback failure. Provenance must use stable authenticated source paths, not temporary paths deleted after success. A partial day is not a complete range. Define retry behavior and test it.

Publish discoverable candidate catalogue entries without claiming approval. If the in-force registry is frozen into releases, use an explicitly named candidate supplement in standard discovery until the coordinated registry/dependency release cycle can land it. Do not silently break existing pins or present the supplement as an adopted production registry. Verify discovery of every new code.

## Lessons turned into checks

The Hyperliquid successor work is the concrete evidence, not a universal guarantee for other sources. F below is `${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics`; P is `F/team/RESEARCH/tools/hl_node_read/producers`; B is `F/team/OUTSIDE/DATA/producer_build_20261024`.

| Observed trap | Rule for the next design | Demonstrated check |
|---|---|---|
| A correct part hash could authenticate output from the known-flawed converter | Bind accepted converter generation as well as input bytes. Validate both current and preceding-day manifests before using their rows; do not silently accept an older implementation. | day-workflow old_or_unknown_converter_generation_refused; revision7 full real-input replay |
| Event time preceded the containing block | State event, containing/publication and modeled available-at clocks separately; eligibility uses actual declared availability. Never label modeled lag as observed receipt time. | `P/tests/test_successors_v2.py`: no_snapshot_before_containing_block, exact_snapshot_age_and_next_minute, absent_block_clock_refused |
| Midnight carry and truncated last intervals looked like zero | Use manifest coverage and actual tail boundary; test missing D-1, exact stale limit and one point beyond it. A row count alone cannot prove complete coverage. | successor tail_30_seconds/null_tail cases; legacy producer boundary suites |
| Filtering a snapshot to one coin erased the global snapshot | Preserve evidence that a complete snapshot occurred. An absent coin within a complete snapshot differs from a missing snapshot. | `P/tests/test_day_workflow_v2.py`: projection_keeps_global_empty_coin_snapshot, projection_preserves_different_availability_in_same_block |
| Missing arrays/funding were treated as numerical zero | Handle absent, present-but-empty, known zero and unavailable value explicitly, with carded reasons. | successor empty_price_arrays_unknown, hourly_funding_null_is_not_zero |
| Opposite position errors cancelled in a net check | Reconcile per account and exposure, not just net residual/headcount. Trade size must not set a permissive error tolerance. | successor large_balanced_error_refused_with_exposure_diagnostics, fill_size_is_not_error_tolerance |
| Split pieces or paired accounts changed the interpretation | Aggregate by the named entity before concentration; prove pairing population and split flips. Ambiguous/missing pairs stay unknown; two forced sides are not an ordinary counterparty. | successor one_tid_two_liquidated_accounts, account_concentration_and_counterparty_flip, missing_counterparty_is_unknown |
| Price moved accounts across a size threshold | Freeze the comparison cohort before the measurement interval; use position quantity changes for flow, not price-driven classification changes. | successor new_position_readings_freeze_prior_accounts, price_only_reclassification_not_fixed_cohort_flow |
| Trade prints were confused with executable prices or other populations | Name the exact venue/entity/row population. Exclude nontrade settlement/spot rows by the real schema; preserve native coin units. A fill price is not an executable quote; opening quantity is not deposits. | raw checker price_reference_excludes_nontrade_rows, raw_coin_kind_is_not_guessed_from_requested_coin; per-code card restrictions |
| Funding amount signs differed from rate-times-position | Define payer/receiver convention in the card and compare source fields on a nonzero real example; never infer signs from a field name. | hourly_all_twelve_literal_answers and final raw receipts' funding_sign counts |
| Continuous diagnostic values overflowed the WORD dictionary | Use numeric fields for ages/counts; bounded categories only in WORD. Preserve every quality alias and EMPTY reason through canonical storage. | day-workflow unique_ages_do_not_expand_word_dictionary, price_unmapped_count_preserved, writer_invalid_count_refused; `B/final_output.json` |
| In-memory fields were assumed to be canonical storage fields | Test the actual writer/reader contract, including per-code storage kind, clocks, staleness and reason decoding. | LAB4 stored_clock_number_kind_and_reason_stale_contract; canonical roundtrip |
| An all-empty sample appeared to prove a meaning branch | Require positive valued comparisons per reading; select necessary active cases from inputs/mechanism without viewing outcomes. Preserve NOT_CHECKED when no comparisons exist. | LAB4 no_comparisons_is_not_pass, failed_attempt_has_every_planned_check; final long/short/ETH raw receipts |
| Correct arithmetic concealed a broken checker | Inject wrong value, clock, EMPTY-as-zero, late input, missing day and missing row; require each to fail. The raw reference must not import producer/converter arithmetic. | `F/team/LAB3/LAB4/proposals/weekly_routes/code/test_hl_candidate_checker_v2.py`: positive_control, six_faults |
| Partial writes or lost originals could be deleted/declared complete | Require completion markers after readback; preserve failed attempts and verify originals before cleanup. Check the frozen release before work and before cleanup/completion. | `P/tests/test_day_workflow_v2.py`: partial_day_never_gets_completion; `test_period_v2.py`: failure_preserves_staging; `test_selection_stage_v2.py`: cleanup refusal cases |

## Develop and test quickly without weakening the claim

Start with one real supported coin/window, independent expected answers and the required preceding history. Add small literal boundary/fault fixtures for uncovered behavior, then a different supported input through the same executable. Inspect actual schemas before coding adapters. Measure preparation, compute, write and check time separately; vectorize only demonstrated bottlenecks. Do not turn a small trial into a full history rebuild, duplicate framework or speculative optimization.

Freeze the final interface and dependencies before its acceptance run. Do not edit pinned files while a run is active. Read the resource gate before every script, obey it throughout, use the permitted priority/thread limits, and do not overlap another seat process. Keep old failed attempts. Rerun affected checks when behavior changes; carry forward unchanged evidence only with its original identity and an explicit equivalence claim. Independent code written by the same author is not independent-person approval.

Evidence for these lessons: `B/final_suite_7.json` and `.log` (152 passing tests); `B/final_raw_R6_long/`, `final_raw_R6_short/`, `final_raw_R6_eth/`, `final_raw_R7_long/` (bounded raw-to-stored checks); `B/integrated_all_R7/PERIOD_COMPLETE.json`; `B/selected_output_validation.json`; `B/final_output.json`; `B/metadata_validation.json`. `B/final_equivalence.json` proves the earlier raw evidence remains applicable: unchanged arithmetic/reference/writer hashes and identical canonical data bytes in revisions6/7 on both days and coins. Scope:52 readings,12 quality companions, two BUILD days and two coins; no whole-history, profitability or independent approval claim.

## Shared preparation and measured throughput

For HL metric generation, reuse `F/team/PRODUCERS/code/producer_runtime/` through the existing builder (`P/metric_runtime/` is a compatibility adapter) rather than add another loader or worker launcher. Its README names the APIs and current limits. Resolve stream/family dependencies before reading; retain mandatory admission inputs even when they are not published. Immutable source bindings may share columns, dictionaries, grouping and prepared snapshot state. Mutable fixtures must not hit an identity cache. Preserve source identity checks, bounded memory and eviction/read counters; a cache is not permission to skip authentication of changed inputs.

Consecutive-day reuse needs windows clipped to each source day's actual bounds. Prove reuse on two adjacent actual days, not just a mocked cache hit. The HL proof `F/team/OUTSIDE/DATA/performance_20261024/reuse_P6_check.json` records three reads and one reuse for BTC/ETH HLPX instead of four reads, with no unrelated stream/family work. This is not a guarantee that every roster fits a configured cache.

Use allowed parallelism only for disjoint jobs after shared input preparation. Include spawn, copying, memory, output writing and readback in the measurement. Use the machine's current process/thread budget and gate; never fork a running Arrow/numeric runtime. Join or terminate owned workers on parent failure, worker failure, deadline and gate interruption. Initialize shared store metadata once before disjoint part writes. Do not add another metric output format: retain the canonical lab3 writer/reader and compare every stored field, including dictionary text, clocks, EMPTY and quality fields.

The P5c full52-universe same-day comparison measured154.501s serial versus135.204s with two processes; all64codes and52coins were exactly equal (`performance_20261024/fast_P5c_parallel_vs_fast_P5c_serial.json`). Its179-test suite includes child/parent failures and deadline cleanup. These are bounded BUILD capacity observations, not year throughput, all-coin source availability, independent approval or a30/60-second guarantee. Report parent and worker memory separately; parent RSS alone is not aggregate parallel memory. Independent admission and final readback are intentional work, distinct from redundant loading.


Whole-chain coin parallelism must be measured after input partitioning and result transfer. The HL P8b attempt was slower than P7 (102.368s versus94.844s) despite exact equality: repeated string partitioning and transferring unused full previous-day results erased the gain. P8c uses one numeric dictionary routing per table and returns only the canonical writer's already-supported prior boundary after full-history carry calculations. Tests must preserve global snapshot evidence, missing coins, unequal available history and all stored clocks/reasons; whole-input admission stays global. Evidence: `F/team/OUTSIDE/DATA/performance_20261024/REVIEW_PERFORMANCE.md` and `P/tests/test_calculation_jobs_v2.py`. Never trim calculation lookback merely because output publication needs fewer rows, and never infer that more processes means faster end-to-end execution.


### Reusable performance package: measured P9–P12 lessons

Use `F/team/PRODUCERS/code/producer_runtime/README.md` and its candidate manifest for generic preparation, stable grouping, authenticated converted windows, bounded spawn, admission timing and the versioned canonical writer. All five HL families share it; other frozen producers opt in through a successor and affected proofs. Keep producer-specific formulas and dependency plans in their adapters. Pin the shared release as a dependency instead of copying helpers.

Preserve old frozen writer versions. A dense-grid encoder may accelerate the SAME canonical format only after validating the complete clock/value contract; delayed, tied, irregular and unsupported inputs keep the general encoder. Prove decoded values, clocks, reasons, WORD dictionaries and ROWS against the canonical implementation, including refusal cases. P9 writer time fell30.270s to10.805s;25 original LAB4 writer cases plus generic dense/fallback tests passed.

Measure worker transport in the whole-day job before retaining a new encoding layer. P10 compacted text-array transport did not demonstrate a gain and was removed; later uncompacted67–68s runs also show host/run variance. Do not attribute the full timing difference to a single change or select only the fastest run.

For admission, map distinct labels once and preserve source row order and floating-point reduction order. Never change tolerances to make a faster reduction pass. Nullable text, unknown keys and separate label bindings need discriminating fixtures. P11b's same real FLOW check fell5.801s to4.993s; full admission remained required.

For consecutive days retain only the explicitly required next-day lookback, count bytes after trimming, and reread/authenticate if an earlier window is requested. Preserve source identity checks on a cache hit. P12's two full52-name capacity days recorded6reads,2reuses,0evictions,6679455trimmed rows and127.077s total (63.538s/day). Its205-test suite proves trimming, earlier-window fallback and changed-source refusal; stored overlap equality covers64codes/52names. The54.067s best single-day observation does not establish sustained under60s, a full-year duration, all-name source availability or independent approval. See `F/team/OUTSIDE/DATA/performance_20261024/REVIEW_PACKAGES.md` and original receipts.


### Wider-range performance checks: P13 lessons

Inspect each source manifest's positive rows, hole hours and tail status before selecting a throughput week. File existence alone can select entirely missing inputs and understate the workload. Keep per-coin availability separate. Normalize optional empty tables before dispatch and report unavailable reconciliation as NOT_CHECKED while retaining required checks. Derive rolling-buffer input bounds from the first carded window; test exactly at the exclusive bound and one microsecond inside. Weighted NumPy bincount with empty inputs returns integer dtype: explicitly type accumulators that later accept fractional quantities; pair a correct empty-to-fractional opening with an incorrect balance that must fail.

Measure day-call latency, between-day readback/hash/retention overhead and initial/final cost separately. Preserve failed attempts; only an uninterrupted range on one version proves that version's range throughput. Evidence: `F/team/OUTSIDE/DATA/performance_20261024/REVIEW_WEEK_P13d.md`,214tests,three retained failures and the completed seven-day receipt. No changes to tolerances or empty semantics are justified by a speed target.
