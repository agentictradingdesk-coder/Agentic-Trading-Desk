---
name: research-tool-testing
description: Test and close reusable volat-agent lab tools with the smallest real-input checks, independent expected answers, representative user trials, measured full-workload performance, gap repair and final review. Use for tool acceptance, regression, release testing and capability trials; routine use of an unchanged proven release reuses its evidence.
---

# Testing reusable lab tools — V1.12

V1.12 (STRATEGY/LEAD, 25 Oct 2026 12:36Z) adds "Lessons from the 25 Oct 2026 reviews: the 25 Oct test kit" after the small test plan below, on the owner's rule of that day: one side builds, the other reviews, and both sign off. Nothing earlier was removed.

Claude and Codex use this same authoritative file through the shared skill links. Scope, current owner instructions and data/resource permissions govern every test. This skill grants no data access or production authority.

## What success means

A tool correctly performs its declared job, through its documented executable, on actual supported inputs. Software correctness, real-world meaning, useful research results and production approval are separate verdicts. An unattractive alarm is a valid grading result. Never demand profitable alarms to pass software acceptance.

Start from the tool's agreed scope/architecture, current release, README, existing tests and actual registered inputs. Use `everything-we-have` and `reading-metrics`; discover by exact paths or `where_v2 --safe` under the outside team's rules. Check the learning loop before a costly run. Reuse existing readers, stores, measurement functions and checker evidence.

## A small test plan before implementation

For each promised behavior name: real input, expected output, smallest discriminating check, author, independent reviewer, execution budget, evidence path and done condition. Map each feature and test to a requirement or observed failure. Defer work without that mapping. Do not build a new framework for one comparison. State exactly which output fields each reference independently reconstructs: row counts/status, individual measurements, weighted aggregates and quantiles are different coverage. A large count of checked cells cannot imply that unchecked calculations or original source meaning passed. Keep oracle self-tests, candidate comparisons, adapter checks and actual operator trials separately counted; one category cannot substitute for another.

Prepare the checker and release record while implementation proceeds. Before booking a real-data slot verify the actual interpreter, priority controls, permissions, output/temp paths, dependency identities and command arguments. Test the checker on one equal answer and one deliberately wrong answer in the real schema. Preserve a reference as soon as computed so a formatting error does not force another data read. A checker that imports the implementation's calculation cannot independently prove that calculation. Apply independence to the changed layer: when optimizing a reader or cache, the reference must use the original reader or a frozen independent artifact. Two different calculations sharing the newly changed reader prove agreement under that reader, not its correctness. Preserve such narrower evidence and add only the missing layer check.

Use this order when it fits the tool:

1. One complete real input through the actual public API/CLI, with an independently derived expected answer.
2. Focused unit/boundary checks for the promises that the real example does not distinguish. Literal synthetic fixtures must use the real schema and mean something concrete; they supplement real-input evidence.
3. One small integrated real sample, full output agreement and an altered-value/knownness case that must fail.
4. Same final executable/input/settings replay, excluding operational telemetry from result equality.
5. Representative user trials, if required for the agreed reusable capability, followed by the improvement and closure loop below.

Run the smallest sample that answers the question. Report its limits. Preserve complete required control/edge sets: reduce parent cases, never truncate weights to fit a budget. Batch small checks under existing resource limits; no hidden retries, parallel run-policy bypass, raw archive rebuild or unchanged full-suite rerun. A job budget and a delivery deadline are different measures.

## Lessons from the 25 Oct 2026 reviews: the 25 Oct test kit

Why: on 25 Oct every reviewed tool (Context, Profile, Cause, Situations, Decisions, Outcomes, Exits) agreed with an independent arithmetic oracle, and every one still failed review. Reviewers broke admission, run integrity, run identity and clocks with tiny planted cases in seconds. These tests catch those faults. The builder runs the kit on the candidate BEFORE handing it to review and attaches the receipts; the tester and the outside reviewer rerun it on the exact candidate sha16s.

How: each row is one small test in the tool's own test file, in the real schema (planted fixture or one real day, a few events). Keep two receipts per fix: failing-before (on the parent release, or on a planted mutant when the feature is new) and passing-after (on the candidate). Reuse the reviewers' tests named below instead of writing new ones; copy and adapt them, never edit the reviewer's file. Row numbers match research-tool-design "25Oct R1-R19"; checklist ids are in brackets. A row is NOT_APPLICABLE only with a reason tied to the tool's scope (for example, the tool writes no WORDS files).

Reviewer tests (F = forensics/team): CODE1 = F/OUTSIDE/CODE1/ctxprof_rereview_v1/test_residual_contract.py; A49R = F/OUTSIDE/A49_RECHECK/situations_review_v2/test_recheck.py; OXC = F/OUTSIDE/OXCODE1/cause_review_v1/rereview_v3/test_remaining.py; A51R = F/OUTSIDE/A51/outcomes_rereview_v2/test_rereview.py; A52 = F/OUTSIDE/A52/exits_review_v1/defects.py (+ PROPOSED_FIXES.diff); A50 = F/OUTSIDE/A50/decisions_recheck_v2/probes.py; OXC consumer receipt = F/OUTSIDE/OXCODE1/cause_review_v1/rereview_v3/CONSUMER_ADMISSION_V3.json; L53 = F/RESEARCH/tools/event_profile/test_event_profile.py; DECT = ${DATA_DRIVE}/judge_scratch/work_LEAD/dec_test/newtests/test_dec_tester_findings.py; SITT = ${DATA_DRIVE}/judge_scratch/work_LEAD/sit_test/scripts/.

| # | Plant (the fault) | Must happen | Reuse |
|---|---|---|---|
| 1 | An existing part with its required `v` field removed; and a truly absent part | The first raises the canonical integrity error (not built=False); the second is typed NOT_BUILT | CODE1 `test_missing_required_v_field_is_integrity_failure` [G5] |
| 2 | A REBUILD card and a PARKED card offered through EVERY input path (settings series, trigger, list, unit source, registry) | Each refuses before any reader or writer call (NoRead/NoWrite stubs armed); an admitted card still runs | CODE1 `test_rebuild_card_cannot_be_admitted_as_trigger` [B4] |
| 3 | After a valid commit: edit one WORDS file; edit REASONS.txt; flip one byte of one payload block; add a stray file; remove one file | Consumer read, `verify` and identical rerun all refuse with a code (RUN_CHANGED_AFTER_COMMIT / CORRUPT_RUN); never VERIFY PASS, UP TO DATE or a JSON traceback | A49R `test_changed_word_dictionary_refused_by_consumer`, `test_verify_checks_actual_payload_bytes`, `test_identical_rerun_rejects_corrupted_words`; DECT `test_N2_words_file_changed_after_commit_is_refused`; SITT `tamper.sh` [K4] |
| 4 | In a copied tree, change one imported module (e.g. the event loader); separately, change a configured file (custom cost table) in a before_commit hook | Rerun gives OUTPUT_EXISTS or refuses, never UP TO DATE with the same run id; the mid-run change refuses the commit; the unchanged case still commits | SITT `f3_demo.py`; A51R `test_custom_cost_mutation_before_commit_must_refuse` [K5] |
| 5 | No entry fill inside the entry window; a missing deadline bar at F+69 | NO_ENTRY known_at = entry-window end; unresolved known_at = required horizon end (F+69); neither is F | A52 `noentry_clock`, `noprice_clock` [H3] |
| 6 | One source value first known after the declared cutoff (EPI known F+3 with delay 6) | Refused (NO_UNIT/UNKNOWN) for that source exactly as for every other source; its real known_at is kept | A52 `late_epi_unit` [H4] |
| 6b | A reader of year-table columns | Column j is at D0 + j x step, the same as lab3/asof.py; on one real day every stored known_at <= that time | LEAD L53 `test_column_time_is_lab3_asof_time` [H5] |
| 7 | Month 20251301; last < first; an empty selection in a sealed month; list with wrong columns but a correct hash; step_s=60.5; nonfinite size; duplicate or conflicting coin rows; a bad day with `--admitted-last` | Each refuses with its code before any data read and before any plan/catalog/staging file is written; CLI prints `REFUSED <CODE>`, exit 2; valid 60 is admitted | A52 `invalid_dates`, `reversed_dates`, `sealed_empty`; OXC `test_preflight_validates_dated_list_columns`, `test_slow_duration_must_be_whole_seconds`; DECT `test_N1_invalid_date_with_admitted_last_is_a_clean_refusal` [K6] |
| 8 | A trade above the cost table's maximum size ($20,000 vs $10,000) | Money outputs empty with SIZE_REFUSED; no finite net anywhere | A52 `size_refusal` [G6] |
| 9 | A coin override longer than the base (BTC time exit 1 -> 30 min) | That coin's path is read to its effective horizon, not NOPRICE | A52 `coin_horizon` [C7] |
| 10 | Same coin/time/side with onset_t changed (F-60 s -> F-600 s), or trigger changed; fire time 1760529600.5; side 1.5 | Refused (EVENT_IDENTITY_MISMATCH or a coded refusal) before any read; an identical subset still passes; blank vs present metadata both tested | A49R `test_bridge_preserves_event_defining_metadata`; A50 probes `changed_onset_bridge`, `fractional_t`, `fractional_side` [B5] |
| 11 | A real small upstream run with its COMMIT withheld, read through the ACTUAL downstream command | Refused before any row is returned; the completed run gives the same values and UNKNOWNs | OXC `CONSUMER_ADMISSION_V3.json` procedure [L2] |
| 12 | Change one metric part (BASE) while the proxy token (PRICE roster) stays the same; also missing -> built | The cache invalidates or refuses | OXC `test_metric_partition_change_invalidates_not_just_price_roster` [F4] |
| 13 | A finite MARKET value with a nonzero reason; the same at coin scope | Unavailable in both scopes; valid values kept | OXC `test_market_driver_rejects_finite_reasoned_values` [G7] |
| 14 | AST scan of the tool's code for 8-digit day literals, date/datetime constants and `*_FIRST` / `*_LAST` constants; a caller window ending on day D whose last bar or forward support needs D+1, with a NoRead stub on every file outside the window | The scan finds none (a name check is not enough: a renamed constant passes it); no file outside the window is opened; edge rows are kept with a support-unavailable status; a day law.py refuses is refused (the test reads law.py) | SITT `test_tester_window.py`; A51 S5 NoRead stub [N3, N4] |
| 15 | (timing) | Budget written before measuring; measured at normal disk priority, nice 10, by phase; warm or cold stated; bytes plus GB or GiB named | the receipt fields, see below [E6] |
| 16 | Each mutant that survived the suite | A new discriminating test kills it (e.g. a sealed earlier event vs no event in the covered interval give different typed reasons) | mutation tally receipt [G8] |
| 17 | Every sha16 and run id in the README and release notes | Each equals a pin in the current release graph; the quick-start run id reproduces (index reads only) | DECT README grep check; SITT `quickstart.sh` [M5] |

Copies drift: when two components compute the same thing (fingerprints, exec_us = int(delay*1e6) vs int(round(...))), the test asserts both use the one shared function (`assert ED._fps is ES._fps`), and one admitted setting is run through both (Decisions tester N3, F1).

**Timing that sets or checks a budget (25Oct R15).** Write the budget before measuring, from the best measured time of the whole job on the real workload plus a stated margin; never relax it after a result. Measure at normal disk priority, not `taskpolicy -b` (background mode slowed disk about 5.7x on 25 Oct), still nice 10, through slots_v1.py and outside the quiet window (every run expected to finish within 10 minutes uses normal priority; `taskpolicy -b` only for longer jobs, LEAD 25 Oct 12:14Z). Record wall time per phase (admission, read, compute, write), cold or warm cache as actually known, peak memory in bytes and named GB (1e9) or GiB (2^30): 9,364,960 KiB is 9.59 GB and 8.93 GiB. Times measured under `taskpolicy -b` are labelled and never compared with a normal-priority budget.

**Who runs what (25Oct R18).** Prove each fix with its failing-before / passing-after small test plus one or two small real cases. No agent runs a full-population job; the assigned checker runs the one final full set (LEAD's combined run: census, semantic serial/parallel equality, phases, cache state, bounds) and reviewers read its receipts. Builder and checker are different agents. Numeric work goes through `team/RESEARCH/LEAD/tools/slots_v1.py run <agent> <n> -- <command>` (at most 8 numeric workers team-wide); the wrapper does not set nice, threads or the run gate.

**Test report (25Oct R19).** Verdict first. Then real faults, worst first, each with its failing test and smallest fix; then paperwork (stale docs, pins, briefs) separately; then NOT_PROVEN gates with their owner. Re-derive every checklist item and add a table where you disagree with the builder's checklist. The owner's loop is: we code -> outside review -> we fix -> outside re-review -> both teams sign off on the same sha16s.

## Pick checks by the tool's actual job

These are choices tied to claims, not a universal suite that every tool must implement.

| Tool/job | Smallest real check | Targeted checks that matter |
|---|---|---|
| Reader/converter | One stored record and its independent source equivalent | Exact keys/units, decimal/time precision, schema, missing/duplicate rows, side/entity preservation, incomplete input; original-source comparison when conversion fidelity is claimed |
| Producer/metric | One registered metric/window independently recomputed | Card meaning, event/publication clocks, window edges, units, EMPTY reasons, prefix invariance, missing history; independent raw check only for claims requiring raw provenance |
| Alarm/event detector | One real event, one comparable non-event and an independently labelled missed event | Rule boundary, clock availability, duplicate/rearm/state, UNKNOWN; distinguish rule replay from evidence that the named phenomenon occurred; report precision/recall only with a valid independent reference |
| Cause labeller/situations | Independently supported real cases plus an ambiguous case | Alternative explanations, abstention, unavailable evidence, timing and leakage; a plausible label is not causal proof |
| Context/profile/as-of join | One event joined to its correct preceding record | Entity, unit, sign, event vs known-at time, future exclusion, stale/empty handling, overlapping episodes; the label's later outcome time must not become a feature clock |
| Opportunity/alarm grading | A few real fires with their complete comparable controls, independently measured reach/heat/time | Both directions, heat-before-offer and ties, horizon edges, fill/decision timing, nonreach vs UNKNOWN, conditional denominators, original/eligible/observed mass, frozen waves, exact weighted-quantile boundary and genuinely-below boundary, missing delayed controls |
| Matching/fairness/statistical aggregation | A small weighted real population with a hand-worked aggregate | Population provenance, duplicate/shared controls, weight normalization, unchanged wave IDs before filters, empty groups, dependence, supported uncertainty, multiple tries; no tolerance that hides a genuine boundary defect |
| Fill/cost/entry/exit execution | One stored path with independently known event ordering/cost | Signs, fee units, spread/slippage/funding, executable delay, ambiguous intrabar ordering, stop/target/trail arm/giveback if supported; do not infer paths from unavailable extrema ordering |
| Pipeline/freeze/factory orchestration | One real producer output through the actual consumer | Compatible schema/clock/provenance, release drift refusal, output ownership, interruption/partial commit, gate changes, deterministic resume if promised, truthful completion status |

Before repairing a reported defect, identify the exact source bytes and failing path. Confirm it with the smallest discriminating inspection or permitted reproduction; an alleged error that is disproved does not justify another implementation/checker variant or acceptance run.

For source-based labels, compare event/source identity, observation and availability cuts, timing, support intervals and state. UNKNOWN diagnostics are not positive supporting evidence. Exercise ambiguous required-input refusal and optional-input retention through the actual admission path when those branches exist. An all-negative sample cannot demonstrate positive detection: predeclare a bounded alternative window/selection rule, freeze the predicate, retain every attempted case and stop at the bound. This is coverage selection, not independent prevalence or predictive evidence.

For arithmetic comparisons, select exact versus approximate equality from the mathematical contract before outputs. Test equality and a value genuinely just below/above a decision boundary. Do not make the oracle agree by adding an arbitrary epsilon. Known nonreach, UNKNOWN, NOT_APPLICABLE and invalid input are distinct states.

## Check the comparison helper's own contract

When claiming exact typed output equivalence, ordinary Python equality is insufficient: it accepts booleans as integers and merges integer/float values and signed zero. Use strict types/float-bit comparison or canonical JSON with nonfinite values refused when that matches the declared schema. Plant one relevant type or sign corruption before relying on the verdict. For large JSON outputs, compare bounded records instead of decoding two complete trees together. An incremental decoder must handle tokens split across chunks, including decimal points and exponents; test the affected boundary. A checker defect reopens its affected verdicts until the corrected checker reruns; it does not by itself establish an engine defect.

## Performance acceptance on the intended real workload

Apply the design skill's section 0d to the actual public workflow. A tiny arithmetic check is useful early evidence; it cannot establish the runtime or memory of the requested full population.

- Freeze the benchmark's real coins/dates, complete event/control population, requested output combinations, exact versions, cache state and resource limits. Test one small real use and the intended full workload; preserve the required population when the speed target fails.
- Record end-to-end wall time and peak memory, with available preparation, source-read, calculation, serialization and worker-launch/IPC timings. Distinguish cold preparation, warm computation and reuse of an identical saved result. Report projections as projections; do not present an inner-loop timing as public-command runtime.
- Before accepting an optimization, compare every declared semantic output against the saved correct reference and the relevant independent oracle. Exclude only named operational telemetry. Exercise affected exact-boundary, missing/UNKNOWN, grouping and cache-invalidation paths; don't rerun unrelated suites. If batching or multiprocessing changes execution, check deterministic serial/batched/parallel agreement and retained global weights/groups when those modes are supported.
- Measure process count, native threads and aggregate memory against the shared resource budget. Parallel execution must demonstrate a useful gain including launch/copy/merge costs. It cannot bypass a serial-only assignment or change the estimand.
- Link the measured small/full workload results and permitted runtime envelope in the README/release. Required speed or memory failures are delivery blockers. A faster bounded example, a cache hit, or more worker processes alone does not close them.

For batched readers/caches, include mutation between batch admission and deferred reader creation when callers retain mutable input objects. A later reader must retain the original admitted requirements. Before an expensive benchmark, measure actual hit/miss/eviction counts and retained charges on the smallest real repeat; include cache bookkeeping cost. Reject a performance regression without repeating the full workload. Keep failed candidate bytes and the discriminating failure/pass evidence.

## Population selectors and complete-chain acceptance

For tools with population inputs, check the documented public interface with a single coin, a multi-coin set and all roster coins, plus a changed date range. Use the smallest real selections to distinguish these paths, then run the requested complete population. Reuse unchanged selector evidence across tools that import the same pinned implementation; each consumer still needs one actual integration check.

Check range endpoints/timezone, warmup/lookback, forward support, valid zero-event selections, invalid coins, missing coverage and prohibited dates. Compare actual event identities/counts against the declared selection; a correct summary of a silently reduced sample fails. Verify that changing only coins/dates requires no code edits or newly authored adapter/approval file. Preserve the frozen global reference/group identities when that is the contract, rather than expecting independently regrouped subsets to match.

For named coin groups, check the same public selection path against explicit members, date-effective membership, missing coverage, unknown names/members and group-version cache invalidation. Record the canonical roster and group hashes. Reuse the shared selector tests, then check consumer propagation once.

For a chain delivery, run the actual public chain command on the real requested population. Record stage inputs/outputs, retained/dropped/UNKNOWN identities, dependency versions, preparation and total time, peak memory and cache state. Individual tool timings cannot substitute for the chain's end-to-end measurement. Keep live, causal and profitability claims separate from software and performance acceptance.

For a reusable research-chain delivery, freeze a diversity matrix before outcomes: at least three genuinely different ideas spanning metric families and native clocks, different permitted date ranges and single/subset/named-group/all-roster selections. An owner-requested baseline plus three new ideas means four cases. Use one unchanged release across the matrix; run each declared real population with complete required controls, not a sampled population labelled as full. Cover the intended maximum workload separately from small selection checks. Varying a threshold or renaming the same metric is not idea diversity. Record unsupported/data-gap/refused cases without counting them as completed runs. Reuse correct saved evidence where the exact unchanged behavior is applicable; do not create a Cartesian product or demand new agents per case.


For resource-controlled public workflows, distinguish component success, completed intermediate files, and accepted command completion. Exercise the actual public import/phase path on the required workload. When terminal acceptance changes, use a small child that writes a candidate COMMIT then exits unsuccessfully: the parent must refuse it. Also check that a brief over-budget peak cannot be accepted merely because the polling watcher missed it. Reuse existing guards and budgets; these checks do not authorize policy changes.

## Shared-library acceptance

Test the library against its own API and real input contract, then its actual consumers. Use small independent answers and affected boundary/UNKNOWN/clock/cache checks, saved-reference equivalence for optimized behavior, and a measured complete real workload through the public consumer commands. For a multi-tool reuse claim, require at least two actual consumers to import the same pinned implementation. Confirm version compatibility, documented configuration, function registry and independent review. Reuse library checks in consumer releases; add consumer-specific wiring checks instead of copying the suite. Library acceptance, consumer acceptance and complete-chain acceptance remain separate.

## Trials must use the tool without recoding it

The README must let an agent or operator prepare supported inputs, execute the existing command and interpret results without implementation edits or manual intermediate calculations. Alarm definitions, canonical data bindings and documented settings may vary. The executable and shared dependencies stay fixed across a trial round; record their hashes.

Schedule an independent operator check at the first runnable public workflow. The operator starts from a different supported real input using only the README and public preparation interface, in their own authorized output folder, without reusing a developer-prepared manifest as a substitute. Exercise the actual executable and destination contract; copied engines or coordinator permission overrides do not establish portability. Record every undocumented preparation step and source edit. A successful replay of the original example does not pass this new-input workflow check.

No per-alarm engine fork, disguised replacement algorithm, ad-hoc raw reader or bespoke calculation script counts as a successful trial. Existing supported preparation tools are allowed. If preparing each new valid input requires writing code, record an input-workflow gap even if the numerical engine works. Output interpretation by an agent is allowed; computing the tool's missing output by hand is not successful execution.

Classify each attempt as CONFIGURATION_ONLY, INPUT_WORKFLOW_GAP, READER_OR_CLOCK_GAP, ENGINE_CAPABILITY_GAP, DATA_GAP, CORRECTNESS_DEFECT, PERFORMANCE_DEFECT, DOCUMENTATION_GAP or EXECUTION_BLOCKER. Record the smallest remedy and measured adaptation effort where available; estimates remain estimates. A gap is not a passed run. A missing source must not be replaced by invented data or a renamed unrelated field.

### Name the precise missing evidence

An unlocated registry entry, definition or source file is an unresolved discovery/binding issue, not evidence that a metric is absent or failed verification. Record the existing table/index and named source hash, the missing link and the next lookup owner. Reuse valid verification once identity is established; request only the check needed for the actual claim. Do not turn a failed search into a new producer, engine or full validation project.

## Multi-agent trial and improvement loop

When the owner requests independent idea trials, assign distinct mechanism/input/clock families to existing agents and one shared executable version. Reviewers can operate the tool and write definitions/reports, but do not implement the engine when roles are separated. Coordinate scarce execution slots centrally; agents own their ideas and interpretations even when an authorized shared runner executes their exact commands.

Use the current owner-agreed trial count and diversity. Each operator first uses a supported real input, interprets its output, then chooses a justified refinement or different input before the next run. Exercise a different supported family early. Repeated cohorts/settings can test robustness when explicitly labelled; they are not distinct mechanisms or independent confirmation. The completed five-agents-by-five grading exercise must not become an automatic requirement for Context/Profile or another tool.

For every iteration record before execution: ID, parent iteration, hypothesis/mechanism, metric/card and source bindings, clocks, exact input/definition/settings hashes, expected qualitative behavior, chosen sample/control population, executable hash and permitted command. Freeze changes before reading that iteration's outcomes. Record after execution: output/receipt paths, elapsed runtime and preparation/wait time if measured, actual coverage and counts, independent spot check, plain reading, anomalies, gap category and the reason for the next change.

Improvement is an exploratory BUILD search. Preserve all attempts and count them; do not hide weak or negative results. Do not choose a subset of outcomes and call it an independently confirmed better alarm. Later changes may be informed by earlier outcomes, but state that adaptation and avoid holdout/generalization claims. Meaningful improvement may be clearer detection, usable timing, better coverage, fairer comparison or a more useful opportunity profile; a larger favourable number alone is not a software pass or a strategy. Keep the owner-protected months sealed.

After the required iterations:

1. Each agent reports all its attempts, readings, learnings, gaps and its best-supported next idea, including failures and non-improvements.
2. Coordinator consolidates a capability/gap table with counts of executed, refused, blocked and unsupported attempts. Do not relabel a blocked attempt as a run or silently reduce a requested run count.
3. Developers fix confirmed in-scope defects and reusable input/manual gaps once in the shared tool. A supported input needs no source change. A new capability uses the tool-design modification procedure: architecture delta, version, baseline, focused checks and independent review. Unavailable data remains a data gap rather than an invented feature.
4. Rerun affected failed trials and affected regressions on the successor; keep unchanged evidence tied to its original version. If a change affects common behavior, rerun representative formerly passing cases through the same final executable. No per-case fork.
5. Perform the final gap review: what works unchanged, what needs a small supported adaptation, what needs new data/capability, remaining limits and any blocking defect. Update README, lessons and the skill when a demonstrated lesson changes the procedure.
6. Close the agreed tool scope only after the requested trial/report/improvement/final-gap loop is complete, remaining in-scope defects are resolved, required final-version reproducibility and release checks pass, and an independent reviewer binds the exact delivered version. A functioning baseline can be recorded as accepted while this wider acceptance exercise remains open.

## Release and learning discipline

Keep one main delivery record linking requirements, actual evidence, code/dependencies/settings, reviewer verdicts, manual and limitations. Prepare its skeleton early; finalize checks before announcing delivery. Preserve historical failures and prior scoped acceptances. Do not create a second truth by silently overwriting a passed receipt.

For a narrowly scoped implementation successor, bind reused evidence to its actually executed version and document why the reviewed delta leaves that behavior unchanged. Run the affected checks and a final public workflow/replay where determinism is promised; do not repeat an unchanged full trial matrix for destination-only plumbing. Compare all declared semantic fields and exclude only named operational telemetry. Test evidence and independent reviewer approvals remain distinct artifacts.

For a documentation-only successor, review the exact diff for effects on invocation, data admission, clocks, interpretation and promised behavior. If none change, bind the corrected documentation or explicit erratum to the release and reuse unchanged numerical evidence; perform only the applicable identity/release check. Record the actual check sequence. A correction is not proof that an unexecuted before/after pair ran, and does not require another data run merely to rearrange evidence chronology. Behavior-changing instructions use affected acceptance instead.

Record actual first-real-result time, final independent-pass time, release completion, runtime and known waiting causes. Unknown effort is not zero. A missed target stays missed. Reuse valid exact-version evidence and stop when the agreed scope closes; activity, message volume and test count do not measure delivery.

Use `research-learning-loop` for lessons. A lesson stays OPEN until its preventive check exists and has been demonstrated; prose alone does not prove prevention. Link the concrete failing/passing evidence. Check that the next agent can run the documented example with the tool unchanged.
