# Hyperliquid producer successors: owner-authorized development, 24 October 2026

## Scope and delivery contract

Purpose: produce correctly timed, interpretable Hyperliquid price, liquidation, flow and position measurements from the existing converter tables. OX-DATA implements the owner's requested repairs and useful additions; it is not its own independent release approver.

In scope: the 41 carded outputs; HLR-03..09 and HPR-01..03; complete hourly position computation; actual manifest-tail intervals; explicit reconstruction diagnostics; account liquidation concentration, counterparty risk transfer, prior exposure of hit accounts and fixed-cohort change. Reuse the converter reader, existing vectorized kernels and lab3 writer. Preserve old versions. New outputs extend existing families, with explicit new cards.

Out of scope: changing the running converter, rebuilding producer months during conversion, trading/value claims, live receipt latency calibration, new margin/order-book measurements, changes to shared law or global registry, and pretending unavailable independent reviewers approved the release.

Inputs: `hl_node_read.read` on the corrected root named by `--cols-root`; fills use block_time_us, positions require both funding_time_us and containing block_time_us. Snapshot availability is max(event, block)+1 second (MODEL_AVAILABLE_AT). Full position snapshots must be read across coins before selecting a coin: absence of one coin in a complete snapshot means no position; absence of the snapshot does not. Unknown input coverage is never zero. Position and price units remain the native mapped coin unit; dollars are px*sz.

The existing contracts and raw rows define the calculations. New metric formulas are frozen in DATA/producer_review_20261024/PROPOSED_METRICS.tsv before implementation. Q1 is a reconciliation receipt known only at the next snapshot, not an earlier feature. N1/N2 are 60-second delayed fills readings; N3/N4 freeze the prior minute's accounts/positions and need complete state at both ends.

## Smallest acceptance cases

| Requirement | Check | Budget / evidence |
| --- | --- | --- |
| Actual input workflow | One BTC window on 28 September 2025 through the existing reader; independently recompute price/flow/liquidation aggregates | First run capped at 60 seconds; DATA/producer_build_20261024 |
| Known failures | Replay independent failing fixtures against successors; wrong clocks/tails and large balanced errors must be refused | Small synthetic suite, one thread |
| Missing hourly producer | Literal two-snapshot answers, missing funding, stale/carry/future cases; bounded real snapshot | No outcomes, BUILD dates only |
| New questions | Actual input-schema fixtures; N1 same pieces/different accounts, N2 flips, N3 turnover versus hit exposure, N4 price-only threshold crossing | Separate expected arithmetic, not imported from implementation |
| Output compatibility | Canonical writer/reader roundtrip in isolated proof output; preserve quality as declared companion codes | Never publish shared candidate store before release review |
| Version integrity | Runtime/files pinned; labcore.release.check before exact frozen suite; same-input replay | Hash-bound receipt; no blanket release claim |

Done means implementation, cards/interfaces, targeted tests, bounded actual-input agreement, documented command, scoped runtime and final-version integrity are evidenced. Independent design/release approval and global registry adoption remain separately pending if reviewers are unavailable. No extra testing framework or outcome study is required. Extend tests only for changed behavior or a demonstrated failure.

## Architecture

The converter remains unchanged. New `_v2` producer modules replace the affected candidate behavior explicitly, with old `_v1` modules retained. HLPX supplies observed trade prices, not executable quotes; HLLIQX and HLFLOWX consume fills; HLPOSX supplies hourly stock; HLPOSM replays fills from snapshots. The runner binds these versions once and uses the canonical I/O APIs. Quality outputs must travel through the canonical value format, not a separate hand-maintained value table. A single producer part can carry its companion quality codes atomically. Cross-producer publication is not claimed to be transactional; consumers require all named successful dependency receipts.

Run bounded numerical checks serially under taskpolicy/nice and one numeric thread, briefly suspending our own converter process group and resuming it afterward. Gate PAUSE stops work. No other team's processes are touched. No March-or-later producer values or outcomes are read.

## Owner-requested command and data-flow extension,24Oct2026

Scope: extend LAYERS chains_v8 through opt-in candidate chains_v9. Legacy CLI requests execute v8 unchanged; HL requests select --only producer(s) or --metric exact code(s), with inclusive --from/--to, coin list and fresh proof output root. Default live scheduler remains v8. Reuse the existing day adapter, canonical reader/writer and checks; no new numeric engine. Internal shared kernels calculate all dependencies, but publication contains only selected metrics/families plus quality companions.

Existing source architecture inspected: team/PRODUCERS/code/addon_raw_v1.py, team/LAYERS/notes/DAY_BUILD_FLOW_V1.md and team/YEARBUILD/ARCH_YEAR_V3.md. The old raw roll is Tardis-specific; its naming is not reused for HL. stage_hl_v2 adds only the converted-bundle binding with the same prepare/verify/build/readback/release lifecycle. It stages D/D-1 manifests and parts; the reader applies the7261s preceding-history window. D is retained for D+1, then released; end-of-range clears verified copies. Optional direct archive reads avoid an unnecessary copy. No parallel prefetch under the one-process budget.

Fresh owned staging roots only; roots cannot overlap source. Full SHA256 proves source, copy and later deletion eligibility. Failed builds/readback or changed/missing originals retain staging; only verified owned copies are deleted. Original raw and converted archives never deleted. Provenance paths point back to reverified archive originals and remain usable after cleanup. Readback checks every emitted metric/quality array through lab3 before cleanup. Period and per-day failure/completion receipts retain partial work honestly. Retry uses new roots.

Acceptance: exact selection and rejection cases; old launcher argument forwarding; rolling retention and independent-original checks; corrupt copy/missing original/changed original/same-inode refusal; actual one-metric and one-family CLI builds, final canonical readback and raw comparison. Staging performance measured separately from producer computation. Catalogue is a generated unsigned-candidate supplement read by existing where_v2; frozen METRICS_V1 stays pinned until an approved labcore adoption cycle.


## Performance successor24Oct2026

P8 bounded experiment: assign complete calculation dependencies per coin group to the same four-process scheduler. The parent authenticates inputs once and prepares common position indexes; workers receive disjoint coin source subsets with global snapshot representatives and shared account ordering. Prior-day carry is calculated within each group. All whole-input admission checks, including trade-id checks, remain in the parent before any canonical output. Selected families retain dependency pruning. No nested pool or new reader. Acceptance is exact current/prior field agreement on synthetic missing-history/missing-coin cases, then one full-roster day including all output/readback costs against P7. Keep a slower experiment as failed evidence rather than declaring parallelism automatically faster.

Owner resource update24Oct: multiple cores and several processes are explicitly authorized. The next bounded experiment supports1..4 total compute processes (caller plus at most3 spawned children), one numeric thread each. Split independent coin calculations using the already prepared position state; workers receive per-coin prepared arrays and filtered liquidation hits, never archive paths or a new raw read. Existing canonical part ownership and all admission checks remain. Compare exact stored results and total time/RSS against the preserved P6 reference; one-minute target is not a completion claim. The original converter is paused during capacity trials to isolate resource usage. This supersedes the earlier two-process cap for this owner task only.

Common preparation and dependency planning live in metric_runtime, documented by its README. A period retains bounded authenticated source windows for reuse; each day shares Arrow columns/dictionaries and compatible position preparation. Admission arithmetic and independent LAB4 checks are retained. Output jobs own disjoint canonical lab3 parts; the parent initializes root metadata and may use up to three spawned workers, with one numeric thread each, gate/deadline checks and joined cleanup. Worker serialization is part of measured runtime. No source-reading workers, fork of Arrow state, new output format or research-store adoption. Receipts separate parent/worker RSS and phase timing; cache budgets do not bound total process memory.

Measured evidence and remaining target: ${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/team/OUTSIDE/DATA/performance_20261024/REVIEW_PERFORMANCE.md. The frozen lab3.write remains unchanged. The current candidate uses the explicit lab3.write_v2 successor: validated dense CLOCK encoding with fallback to the frozen general encoder, preserving the same canonical format and publication contract.

P8c measured acceptance: ${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/team/OUTSIDE/DATA/performance_20261024/REVIEW_PERFORMANCE.md. Numeric partition routing avoids repeated string scans; workers return only the prior-row boundary already used by the writer after all carry calculations finish. Whole-input admission and global snapshot representatives are retained. Four total processes; default one.


Current reusable runtime (P12): ${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/team/PRODUCERS/code/producer_runtime. Generic preparation, grouping, authenticated window retention, bounded spawn, measured admission and canonical writing have one implementation. All five HL families use it through the existing launcher. Other frozen producers require explicit successor adoption and their affected checks; they are not silently migrated. The period retains only the declared7261s lookback from the completed day, reauthenticates earlier windows, and clears its cache at completion. Failed transport compaction was removed. See ${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/team/OUTSIDE/DATA/performance_20261024/REVIEW_PACKAGES.md for all attempts and limits.


## Weekly validation policy (owner,25Oct2026)

Scope: change validation cadence only; metric arithmetic, input authentication,
canonical format and release/adoption gates remain unchanged. The public range
launcher defaults to `--validation weekly`. The first requested day in each ISO
calendar week runs all existing independent producer admission checks. Remaining
days run basic family/coin/reading completeness, full grid, shape, EMPTY, finite
value and count checks. Every day authenticates inputs and retains producer
refusals, coverage diagnostics, canonical writer checks and range readback/hash.
Basic checks do not prove arithmetic. Full admission is the existing converted-
source check suite, not a fresh exhaustive raw-archive or human meaning review.

A partial week validates its first requested day; a Sunday-to-Saturday range
crosses two calendar weeks and therefore has two full days. Each new invocation
starts fresh; one-day calls conservatively run full validation. No pass is reused
across releases, selections or separate invocations. `--validation full` checks
every day, and is required for release/correctness benchmarks that claim this.
A failed check stops the range; there is no automatic downgrade or skipped full
day. Retry uses a fresh output root. The first day also checks every new release
before later basic days in that invocation.

`VALIDATION.json` and `COMPLETE.json.validation` name BASIC/FULL via `level`, the
policy version and weekly full-day receipt. Skipped arithmetic in ADMISSION.json
has `ok: null`, `status: NOT_RUN_WEEKLY_POLICY`, never PASS. PERIOD_COMPLETE.json
and public `--dry` contain the exact per-day validation plan. Production approval
remains separate. This owner-authorized schedule supersedes the earlier wording
that every day must execute all arithmetic admission checks. Cards remain
unchanged pending STRATEGY adoption of this operational-policy proposal.
